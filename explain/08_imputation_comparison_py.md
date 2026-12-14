# `src/imputation_comparison.py`

Answers the conclusion slide: *"compare Mean vs KNN imputation to see which preserves the distribution better."*

**Problem:** our numeric columns have no gaps, so there is nothing to compare. **Trick:** hide some
values ourselves (random = MCAR), impute, and compare against the **known truth**.

Line by line:
* `rng = np.random.default_rng(42)`; `mask = rng.random(n) < frac` – randomly pick 5 / 10 / 25 % of rows.
* `damaged.loc[mask, col] = np.nan` – make them missing; `truth` keeps the real values.
* `SimpleImputer(strategy="mean"/"median")` – fill with the column mean/median.
* `StandardScaler` + `KNNImputer(n_neighbors=5)` – scale first (otherwise big-number columns dominate
  distances), fill from the 5 nearest rows, un-scale.
* Metrics: **RMSE** (average error vs truth, lower = better), **std_after vs std_true** (does it keep the spread?),
  **KS statistic** (distance between the new and original distribution, lower = better).
* Saves `imputation_comparison.csv` and a bar chart `imputation_rmse.png`.

**Result:** KNN wins everywhere (UnitPrice RMSE ≈ 17–25 vs ≈ 200 for mean/median) and keeps the standard
deviation almost intact, whereas mean/median shrink it (167 vs 197 at 25 % missing).
**Caveat (be honest in your LinkedIn post):** the big UnitPrice win exists because `TotalPrice ÷ Quantity`
reveals the price, and KNN can use TotalPrice as a neighbour feature. For ItemsInCart (no such shortcut) the gain is small.
