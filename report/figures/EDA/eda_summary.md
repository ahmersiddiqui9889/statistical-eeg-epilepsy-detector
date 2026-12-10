# Exploratory data analysis

- Manifest: `/home/anonymous/EDT_Detection_Project/iitmandieegs_max/manifest.csv`
- Total manifest rows: **200**
- Unique patient IDs: **200**
- Class balance: healthy **100**, epileptic **100**
- Duplicate patient IDs: **0**
- Duplicate SHA-256 hashes: **0**
- Missing files on disk: **0**
- Recordings shorter than 60 s: **1**
- Recordings shorter than 5 min: **1**

## Continuous summaries
- **Duration (min)**: n=200, min=0.03, Q1=24.31, median=25.45, Q3=34.18, max=1485.02
- **EDF channels**: n=200, min=30.00, Q1=31.00, median=31.00, Q3=31.00, max=44.00
- **Sampling rate (Hz)**: n=200, min=125.00, Q1=125.00, median=125.00, Q3=200.00, max=500.00

## Additional manifest findings
- Sex metadata: {'M': 84, 'Unknown': 38, 'F': 78}
- Header-style categories: {'Hospital ID + name': 153, 'Fully blanked': 37, 'Numeric code + name': 10}
- Recording years: {'2021': 1, '2022': 70, '2023': 32, '2024': 47, '2025': 35, '2026': 15}
- Missing DOB values: 44
- Missing/blank sex metadata: 38
- File-size bands: {'10-50 MB': 121, '50-200 MB': 5, '200+ MB': 32, 'under 10 MB': 42}

## Decisions supported by the EDA
- Preserve the class labels but use patient-level splits.
- Standardize to the fixed 19-channel montage because EDF channel counts vary.
- Use 125 Hz as the common analysis sampling rate after preprocessing.
- Exclude recordings below the minimum usable duration and reject contaminated windows.
- Inspect recording properties and metadata as possible confounds rather than treating them as predictive EEG features.
- Use robust window summaries because recording duration and amplitude distributions are heterogeneous.
