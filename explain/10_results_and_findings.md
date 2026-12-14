# Results

* **Missing data:** CouponCode 25.75 % → treated as explicit `NONE` category (not KNN – it is categorical and informative).
* **Outliers:** IQR bounds for TotalPrice [-1341, 3330]; **8 values capped**; the other three columns have none. Z-score found 0 – IQR is the more sensitive tool here.
* **Features:** 9 engineered (requirement is ≥ 3). Two removed for collinearity (`order_quarter`, `has_coupon`).
* **Validation:** Pandera contract PASSED.
* **Final dataset:** `outputs/data/model_ready.csv`, 1,200 rows × 36 columns.
* **Imputation experiment:** KNN ≫ mean ≈ median (see file 08 for the caveat).

## Honest limitations
* The dataset looks synthetic: dates, statuses and categories are essentially random, so the engineered features show
  almost no correlation with TotalPrice. The pipeline is correct, but don't claim they are strong predictors.
* Capping TotalPrice breaks the identity `TotalPrice = Quantity × UnitPrice` for those 8 rows (by design of winsorization).
* Feast was described in the slides but not built.
