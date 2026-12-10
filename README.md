
# EEG-Based Epilepsy Detection

A transparent, signal-processing and statistical likelihood-ratio study investigating whether interpretable scalp EEG features can separate recording-level EEGs of individuals with a documented epilepsy diagnosis from healthy controls—without relying on expert seizure or interictal epileptiform discharge (IED) annotations.


- **Course:** EE-531: Estimation and Detection Theory
- **Authors:** Mohammad Ahmer Siddiqui (S26034), Yash Singh (S26036)
- **Instructor:** Dr. Siddharth Panwar
- **Report:** [`Final Report`](report/main.pdf) (*Statistical Detection of Epilepsy from Scalp EEG Signals*)


---


# EEG-Based Epilepsy Detection

## Notebook naming and chronology

The notebooks were originally named with numbers such as `00`, `01`, `102`, `103`, and so on. The first two notebooks (`00` and `01`) were the initial preprocessing and exploratory stages of the project. Later notebooks continued the investigation chronologically, but their original numbers reflected development steps rather than clear methodological names.

The files have therefore been renamed using names that describe the experiment or method. The chronological order is intentionally preserved in this table so that the development history remains understandable:

| Original notebook name | Current method-based name | Role in the chronological development |
|---|---|---|
| `00_initial_test.ipynb` | `initial_preprocessing_examples.ipynb` | Initial EEG examples and preprocessing checks |
| `Initial_Test.ipynb` | `initial_test_notes.ipynb` | Early exploratory test notes |
| `01_preprocessing.ipynb` | `preprocessing_pipeline.ipynb` | Common preprocessing and cached EEG representation |
| `102_variance_detector_cv.ipynb` | `variance_baseline.ipynb` | Transparent variance-based baseline |
| `103_channel_combinations_cv.ipynb` | `channel_window_aggregation.ipynb` | Channel and temporal aggregation experiments |
| `104_feature_families_cv_combos.ipynb` | `feature_family_combinations.ipynb` | Amplitude, spectral, complexity, and spike-rate feature families |
| `105_ifcn_detector_cv.ipynb` | `ifcn_event_detector.ipynb` | IFCN-inspired interictal event detector |
| `106_combined_06_to_10_cv5.ipynb` | `legacy_detector_comparison.ipynb` | Comparison of earlier detector families |
| `112_entropy_features_cv5.ipynb` | `entropy_feature_combinations.ipynb` | Entropy and amplitude-independent feature experiments |
| `113_combined_13_to_15_cv5.ipynb` | `spectral_burst_spatial_features.ipynb` | Spectral bursts, spatial breadth, and synchrony |
| `116_step16_linelength_and_combos_cv5.ipynb` | `line_spectral_combinations.ipynb` | Unnormalized line length and complementary spectral combinations |
| `117_kalman_ifcn_detector.ipynb` | `kalman_ifcn_comparison.ipynb` | Kalman filtering compared with the IFCN detector |
| `final_epilepsy_detection_5fold_cv.ipynb` | `final_epilepsy_detection_cv.ipynb` | Final five-fold cross-validation comparison |

## Why the names were changed

The names were changed to make the project easier to understand without requiring the reader to remember internal notebook numbers or development step numbers. For example, `variance_baseline.ipynb` immediately identifies the experiment as the variance baseline, while `line_spectral_combinations.ipynb` identifies the line-length and spectral-combination analysis.

The chronological table is retained because the notebooks document the actual process of finding the results. It shows how the work progressed from preprocessing and a simple variance baseline to increasingly broad feature comparisons and finally to the selected detector candidates. The method-based names improve readability, while the original names in this table preserve the project's history and make old references easier to trace.

This renaming does not imply that every notebook is a separate final model or that the later experiments were planned in advance as one fixed benchmark. The notebooks represent an exploratory research sequence. The final report therefore preserves both the chronological development record and the final methodological synthesis.

