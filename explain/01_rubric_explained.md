# What is a "rubric"?

A **rubric** is the *marking checklist* the reviewer uses to decide whether your project is
approved. Instead of "is it good?", it lists specific things and what counts as meeting each one.
Your task list says: *"Complete all Project 1 requirements and **self-verify against the rubric**."*
So before you submit, you tick each rubric line yourself.

The PDF does not print the official rubric (it is behind the "Open Project Task" link on your
portal – **open it and compare**). The PDF's "Key Requirements" slide is almost certainly its
skeleton, so here is the likely rubric and where this project meets each line:

| Likely rubric item | Where it is done | Evidence |
|---|---|---|
| Python scripts handle missing data with statistical imputation (mean / median / KNN) | `handle_missing()` in `src/pipeline.py`; experiment in `src/imputation_comparison.py` | `outputs/data/missing_report.csv`, `imputation_comparison.csv` |
| Outliers identified & neutralised with Z-score or IQR | `cap_outliers_iqr()`, `zscore_outlier_count()` | `outputs/data/outlier_report.csv`, fig `02_*` |
| ≥ 3 new predictive features engineered | `engineer_features()` – **9** features | `outputs/data/cleaned_with_features.csv` |
| Uses Pandas / NumPy, vectorised (no loops over rows) | whole `pipeline.py` | – |
| Data cleaning + feature extraction documented | this `explain/` folder, README | – |
| Code is reproducible & on GitHub | `requirements.txt`, `run_pipeline.py` | see file 11 |
| (Stretch from slides) collinearity removal, one-hot encoding, Pandera validation | `remove_collinear()`, `one_hot_encode()`, `validate_schema()` | printed in pipeline output |
| (Stretch) Feast feature store | **Not implemented** – `model_ready.csv` has `OrderID` + `Date` keys so it can be loaded into Feast later | – |

**Self-verification** = you run the scripts, open the outputs, and honestly tick every row.
If the portal's rubric has an item not in this table, tell me and I'll add it.
