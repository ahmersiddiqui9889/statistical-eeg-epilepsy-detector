"""Shared evaluation protocol for the EEG notebook series.

Protocol v1:
- patient-level, stratified and deterministic splits;
- 20% final test set, selected once and never used by development notebooks;
- remaining 80% split into development training and validation partitions;
- feature/model selection must use training-only cross-validation within development.

The final test set is intentionally exposed only as indices/IDs so a dedicated
locked evaluation notebook can use it after the method has been frozen.
"""
from __future__ import annotations

from pathlib import Path
import json
import numpy as np

PROTOCOL_VERSION = "patient-level-dev-validation-final-test-v1"
FINAL_TEST_FRACTION = 0.20
DEVELOPMENT_VALIDATION_FRACTION = 0.20
FINAL_TEST_SEED = 20261208
DEVELOPMENT_VALIDATION_SEED = 20261209


def _stratified_holdout(keys, labels, fraction, seed):
    keys = np.asarray(keys, dtype=object)
    labels = np.asarray(labels)
    if len(keys) != len(labels):
        raise ValueError("keys and labels must have the same length")
    chosen = []
    for cls in (0, 1):
        cls_idx = np.flatnonzero(labels == cls)
        if len(cls_idx) < 2:
            raise ValueError(f"Need at least two samples in class {cls}")
        order = np.argsort(keys[cls_idx].astype(str), kind="mergesort")
        cls_idx = cls_idx[order]
        rng = np.random.default_rng(seed + cls)
        cls_idx = cls_idx[rng.permutation(len(cls_idx))]
        n = min(max(1, int(round(fraction * len(cls_idx)))), len(cls_idx) - 1)
        chosen.extend(cls_idx[:n].tolist())
    return np.asarray(sorted(chosen), dtype=int)


def make_array_splits(keys, labels):
    """Return train, validation, and final-test row indices.

    ``keys`` are patient identifiers, so duplicate recording rows belonging to
    one patient are kept in the same partition. With one recording per patient
    this reduces to the usual array split.
    """
    keys = np.asarray(keys, dtype=object)
    labels = np.asarray(labels)
    if len(keys) != len(labels):
        raise ValueError("keys and labels must have the same length")
    unique_keys, first = np.unique(keys.astype(str), return_index=True)
    patient_labels = labels[first]
    for key in unique_keys:
        vals = np.unique(labels[keys.astype(str) == key])
        if len(vals) != 1:
            raise ValueError(f"Conflicting labels for patient key {key!r}")
    final_pat = _stratified_holdout(unique_keys, patient_labels, FINAL_TEST_FRACTION, FINAL_TEST_SEED)
    final_test = np.flatnonzero(np.isin(keys.astype(str), unique_keys[final_pat]))
    development = np.flatnonzero(~np.isin(keys.astype(str), unique_keys[final_pat]))
    val_pat = _stratified_holdout(unique_keys[np.setdiff1d(np.arange(len(unique_keys)), final_pat)],
                                   patient_labels[np.setdiff1d(np.arange(len(unique_keys)), final_pat)],
                                   DEVELOPMENT_VALIDATION_FRACTION, DEVELOPMENT_VALIDATION_SEED)
    dev_pat = np.setdiff1d(np.arange(len(unique_keys)), final_pat)
    validation_keys = unique_keys[dev_pat[val_pat]]
    validation = np.flatnonzero(np.isin(keys.astype(str), validation_keys))
    train = np.flatnonzero(~np.isin(keys.astype(str), np.concatenate([unique_keys[final_pat], validation_keys])))
    return np.asarray(sorted(train)), np.asarray(sorted(validation)), np.asarray(sorted(final_test))


def make_patient_splits(patient_ids, labels):
    """Return train, validation, and final-test patient-ID sets."""
    patient_ids = np.asarray(patient_ids, dtype=object)
    labels = np.asarray(labels)
    if len(set(map(str, patient_ids))) != len(patient_ids):
        raise ValueError("patient_ids must be unique before splitting")
    train, validation, final_test = make_array_splits(patient_ids, labels)
    return ({str(patient_ids[i]) for i in train},
            {str(patient_ids[i]) for i in validation},
            {str(patient_ids[i]) for i in final_test})


def protocol_summary(train, validation, final_test, labels):
    labels = np.asarray(labels)
    def counts(ix):
        ix = np.asarray(ix, dtype=int)
        return {"n": int(len(ix)), "healthy": int(np.sum(labels[ix] == 0)), "epileptic": int(np.sum(labels[ix] == 1))}
    return {
        "protocol": PROTOCOL_VERSION,
        "final_test_fraction": FINAL_TEST_FRACTION,
        "development_validation_fraction": DEVELOPMENT_VALIDATION_FRACTION,
        "final_test_seed": FINAL_TEST_SEED,
        "development_validation_seed": DEVELOPMENT_VALIDATION_SEED,
        "train": counts(train), "validation": counts(validation), "final_test": counts(final_test),
    }


def write_protocol_manifest(path, keys, labels):
    """Write the deterministic split manifest for audit/reuse."""
    keys = np.asarray(keys, dtype=object)
    labels = np.asarray(labels)
    train, validation, final_test = make_array_splits(keys, labels)
    split = np.full(len(keys), "train", dtype=object)
    split[validation] = "validation"
    split[final_test] = "final_test"
    rows = [{"key": str(k), "label": int(y), "split": str(s)} for k, y, s in zip(keys, labels, split)]
    out = {"summary": protocol_summary(train, validation, final_test, labels), "rows": rows}
    Path(path).write_text(json.dumps(out, indent=2), encoding="utf-8")
    return out
