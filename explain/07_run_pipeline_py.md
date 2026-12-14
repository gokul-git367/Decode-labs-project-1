# `src/run_pipeline.py` – the conductor

It imports the functions and calls them in IPO order, printing what it did.

1. `FIG_DIR.mkdir(parents=True, exist_ok=True)` – create output folders if missing.
2. **Input:** `load_data` → `missing_report` (saved to CSV) → `handle_missing` (log printed) →
   `zscore_outlier_count` + `cap_outliers_iqr` (report saved).
3. **Process:** `engineer_features` → save `cleaned_with_features.csv` (human-readable, un-encoded) →
   `one_hot_encode` → drop ID columns, Date and target from `X` → `remove_collinear`.
4. Rebuild `final = keys + X + target` and save `model_ready.csv` (36 columns, all numeric + keys).
5. **Output:** `validate_schema(fe)` prints PASSED / FAILED.

`from config import *` pulls in all constants; `import pipeline as p` gives `p.function_name`.
