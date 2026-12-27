# Data and checkpoints

Raw data and checkpoints are too large for the repository and are excluded by `.gitignore`. Place every file **next to the notebook**; all paths in the code are relative to that folder.

## What you need

| Goal | Files |
|---|---|
| Read the study | Only the notebook |
| Reproduce the stored results | UCI text file and the four required checkpoints |
| Recompute phase 5 from raw data | The above and REFIT |
| Recompute phase 7 from raw data | The above and IDEAL (about 85 minutes on an RTX 4050) |

## Data sets

### UCI Individual Household Electric Power Consumption

- Download: <https://archive.ics.uci.edu/dataset/235/individual+household+electric+power+consumption>
- Extract `household_power_consumption.txt` (133 MB) next to the notebook. Do not edit it.
- Licence: CC BY 4.0.
- Cite: Hebrail, G., & Berard, A. (2006). *Individual Household Electric Power Consumption*. UCI Machine Learning Repository. <https://doi.org/10.24432/C58K54>

### REFIT Electrical Load Measurements (Cleaned)

- Download: <https://pureportal.strath.ac.uk/en/datasets/refit-electrical-load-measurements-cleaned/>
- Extract to `CLEAN_REFIT_081116/` (about 6 GB). Needed only to recompute phase 5.
- Licence: CC BY 4.0.
- Cite: Murray, D., Stankovic, L., & Stankovic, V. (2017). An electrical load measurements dataset of United Kingdom households from a two-year longitudinal study. *Scientific Data*, 4, 160122. <https://doi.org/10.1038/sdata.2016.122>

### IDEAL Household Energy Dataset

- Download: <https://doi.org/10.7488/ds/2836>
- Expected layout (6.2 GB for the files used), needed only to recompute phase 7:

```text
IDEAL/R/         32 files, real power (electric-subcircuit_mains)
IDEAL/S/         60 files, apparent power
IDEAL/RA/        8 files, apparent power of the cohort R homes
IDEAL/belgeler/  the data set's own documentation
```

- The selection rules and file handling are in sections 94 and 95 of the notebook.
- Licence: CC BY 4.0.
- Cite: Goddard, N., et al. (2021). *IDEAL Household Energy Dataset*. University of Edinburgh. <https://doi.org/10.7488/ds/2836>; and Pullinger, M., et al. (2021). The IDEAL household energy dataset, electricity, gas, contextual sensor data and survey data for 255 UK homes. *Scientific Data*, 8, 146. <https://doi.org/10.1038/s41597-021-00921-y>

**Changes made to the data in this project:** cleaning, averaging to 1 and 15 minutes, and conversion to local time. The checkpoints contain derived data from these sources.

## Checkpoints

> **The checkpoints are not published yet.** They are planned for Zenodo, and the link will be added here. Without these files the notebook can be read with all of its outputs, but it stops at the first missing checkpoint. Retraining from scratch is not a practical substitute: it takes many hours and does not give bit-identical weights.

| File | Size | Content | Needed |
|---|---|---|---|
| `checkpoint.pt` | 342 MB | Phases 1–4: weights, searches, sealed-test record | Yes |
| `checkpoint_refit.pt` | 86 MB | Phase 5 records | Yes |
| `checkpoint_phase6.pt` | 133 MB | Phase 6 records | Yes |
| `checkpoint_phase7.pt` | 58 MB | Phase 7 lock and approved results | Yes |
| `checkpoint_phase7_tekrar.pt` | 9 MB | Second computation of phase 7, compared in section 111 | Optional |

Check your copies with `python scripts/verify_files.py`. The expected hashes are in [`SHA256SUMS`](../SHA256SUMS).

> **Security.** These files contain Python pickles, which can run code when loaded. Open them only if they come from the source linked here and the hashes match.

The record names inside the checkpoints, the file name `checkpoint_phase7_tekrar.pt` ("repeat") and the folder name `IDEAL/belgeler` ("documents") are in Turkish and are kept so that the stored hashes and paths stay valid. The notebook translates the record names on loading with [`compat/checkpoint_strings.json`](../compat/checkpoint_strings.json).

If a checkpoint is missing or incomplete, the notebook stops instead of retraining.
