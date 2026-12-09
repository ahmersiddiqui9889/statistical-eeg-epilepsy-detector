# EEG Epilepsy-Detection Project — Brief Report Structure

## 1. Aim
Develop transparent EEG-based methods for distinguishing recordings from healthy participants and participants with an epilepsy diagnosis, while investigating whether signal morphology, spectral features, entropy, synchrony, and IED-like events provide useful information.

## 2. Dataset
The dataset contains approximately 200 EEG recordings from one center, with roughly equal healthy and epilepsy-diagnosis groups. The labels are recording-level diagnostic labels, not seizure-event labels. Original EDF recordings contain mixed technical, behavioral, artifact, stimulation, seizure, and occasional spike/sharp/discharge annotations; coverage is incomplete and inconsistent.

## 3. Preprocessing
Signals were standardized across channels, converted to consistent units, approximately band-limited to 1–40 Hz, resampled to 125 Hz, and cached for later experiments. Recordings were truncated to a common maximum duration where appropriate, and unusable or very short recordings were excluded.

## 4. Experimental progression
The project proceeded from simple interpretable baselines to increasingly specialized methods:

1. Time-domain variance and amplitude features.
2. Channel aggregation and robust recording-level summaries.
3. Handcrafted event and artifact-rejection rules.
4. General feature-family combinations.
5. PSD, band-power, spectral-shape, alpha, and regional spectral methods.
6. Hybrid time-domain and spectral models.
7. Entropy and amplitude-independent features.
8. Synchrony and deterministic spectral-burst rules.
9. Line-length analysis.
10. A Kalman-filtered, morphology-based IED-like detector without relying on annotations.

## 5. Evaluation protocol
A deterministic patient-level split was introduced: development training, development validation, and a held-back final-test partition. Feature and threshold decisions were intended to use training data only. The final test was kept unevaluated after the protocol change, so reported results are development or validation results rather than definitive generalization estimates.

## 6. Main findings
Simple amplitude and variance-related features were consistently among the strongest approaches. A general feature combination and a PSD combination reached validation AUCs near 0.81 and 0.80, respectively. A deterministic synchrony/spectral-burst method reached approximately 0.78 and showed similar training and validation performance. Entropy and line-length features added little independent information. Most specialized spectral branches were weaker. The annotation-free Kalman IED-like detector reached approximately 0.65 validation AUC, with a wide confidence interval, and did not clearly improve over its non-Kalman version.

## 7. Uncertainty and interpretation
Validation sets were small, so confidence intervals were wide. Bootstrap intervals were calculated at the recording level. Several methods and feature combinations were explored, making the observed validation results optimistic and not directly comparable when different scoring implementations or selection procedures were used.

## 8. Limitations
The study uses one-center data and recording-level diagnosis labels rather than expert seizure or IED event labels. Original annotations are heterogeneous and incomplete. Potential confounding by acquisition conditions, recording duration, artifacts, and preprocessing remains. The final test has not been used to provide an unbiased final estimate. No clinical diagnosis should be inferred from these experiments.

## 9. Conclusion and future work
The project demonstrates that transparent EEG amplitude, variance, spectral, and synchrony features can separate the two recording groups in this dataset, but it does not yet establish clinical epilepsy or seizure detection. Future work should preserve and normalize EDF annotations, obtain expert event-level IED labels, evaluate event sensitivity and false positives per hour, use patient-disjoint external validation, and predefine one model before a single final evaluation.
