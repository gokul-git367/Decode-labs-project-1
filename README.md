# Project 1 – Advanced EDA & Feature Engineering

DecodeLabs Data Science internship (Batch 2026).
**Goal:** turn a raw e-commerce orders table into a mathematically clean, validated, machine-learning-ready dataset.

| Requirement (from the brief) | Done in this repo |
|---|---|
| Handle missing data with statistical imputation (mean / median / KNN) | `handle_missing()` + `src/imputation_comparison.py` |
| Identify and neutralise outliers with Z-score or IQR | `cap_outliers_iqr()` (IQR) + `zscore_outlier_count()` (cross-check) |
| Engineer at least 3 new predictive features | 9 features in `engineer_features()` |
| Pandas / NumPy, vectorised, no row loops | all of `src/pipeline.py` |
| Stretch (from the slides) | one-hot encoding, collinearity removal, Pandera schema validation |
| Not implemented | Feast feature store (see *Limitations*) |

---

## 1. Project structure

```
Intern/
├── Dataset for Data Analytics - Sheet1.csv   # raw input (1,200 orders x 14 columns)
├── src/
│   ├── config.py                 # paths, thresholds, column groups
│   ├── pipeline.py               # all reusable functions (Input -> Process -> Output)
│   ├── run_pipeline.py           # runs the whole pipeline
│   ├── imputation_comparison.py  # Mean vs Median vs KNN experiment
│   └── eda_plots.py              # charts
├── outputs/
│   ├── data/                     # reports + cleaned / model-ready CSVs
│   └── figures/                  # PNG charts
├── explain/                      # line-by-line explanation of every script (start at 00_START_HERE.md)
├── requirements.txt
└── README.md
```

## 2. How to run it

> **Data is not included in this repo.** Put the DecodeLabs file `Dataset for Data Analytics - Sheet1.csv` in the project root first. All CSV outputs are regenerated when you run the scripts; the PNG figures are included.

```bash
git clone <this-repo-url> && cd <repo>
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python src/run_pipeline.py           # full pipeline  -> outputs/data/
python src/imputation_comparison.py  # imputation experiment
python src/eda_plots.py              # figures        -> outputs/figures/
```

## 3. Implementation, step by step

The pipeline follows the Input → Process → Output (IPO) blueprint from the project slides.

### Step 0 – Understand the data
1,200 orders; columns: `OrderID, Date, CustomerID, Product, Quantity, UnitPrice, ShippingAddress, PaymentMethod, OrderStatus, TrackingNumber, ItemsInCart, CouponCode, ReferralSource, TotalPrice`.
Profiling showed: only `CouponCode` has missing values (25.75 %), no duplicates, `ShippingAddress` carries no information (always "<n> Main St"), and `TotalPrice = Quantity × UnitPrice`.
The target is `TotalPrice`. Because it is derived from two other columns, **no engineered feature uses it** (avoids target leakage).

### Step 1 – Load and tidy (`load_data`)
Read the CSV, strip whitespace from text columns, parse `Date` to real datetimes, drop exact duplicates.

### Step 2 – Missing values (`missing_report`, `handle_missing`)
The **Missing-Data Decision Matrix** is applied per column:

| Missing share | Numeric column | Categorical column |
|---|---|---|
| < 5 % | drop rows | drop rows |
| 5 – 20 % | global median | mode within a group (group-wise) |
| > 20 % | KNN imputation (k = 5, on scaled data) | explicit `"NONE"` category |

`CouponCode` (25.75 %) is categorical and a blank really means *no coupon used*, so it becomes the category `NONE` rather than a guessed coupon. The function also returns a log of every decision.

### Step 3 – Outliers (`cap_outliers_iqr`, `zscore_outlier_count`)
Bounds are `Q1 − 1.5·IQR` and `Q3 + 1.5·IQR`. Values outside are **clipped** with `numpy.clip` (winsorization) so the row count never changes.
Result: 8 `TotalPrice` values capped (upper bound 3330.41); `Quantity`, `UnitPrice`, `ItemsInCart` have none. A |z| > 3 check found none, so IQR is the more sensitive detector here.

### Step 4 – Feature engineering (`engineer_features`)
| Feature | Definition |
|---|---|
| `order_month`, `order_quarter` | from the date (seasonality) |
| `order_dayofweek`, `is_weekend` | weekday behaviour |
| `days_since_start` | long-term trend |
| `has_coupon` | coupon used or not |
| `cart_items_per_unit` | `ItemsInCart / Quantity` |
| `prior_orders_by_customer` | number of **earlier** orders by that customer (point-in-time safe) |
| `price_tier` | quartile bin of `UnitPrice` (budget / mid / upper / premium) |

### Step 5 – Encoding (`one_hot_encode`)
Nominal columns (`Product, PaymentMethod, OrderStatus, CouponCode, ReferralSource, price_tier`) are one-hot encoded with `drop_first=True`.
Label encoding was avoided because it invents a false numeric order between categories.

### Step 6 – Collinearity removal (`remove_collinear`)
1. absolute correlation matrix → 2. keep the upper triangle → 3. find pairs with correlation > 0.80 → 4. from each pair drop the feature **less correlated with the target**.
Dropped: `order_quarter` (0.97 with `order_month`) and `has_coupon` (1.00 with `CouponCode_NONE`).

### Step 7 – Validation (`validate_schema`)
A Pandera `DataFrameSchema` checks types and ranges (e.g. `Quantity` 1–5, `UnitPrice > 0`, flags ∈ {0,1}, unique `OrderID`). `lazy=True` reports **all** failures at once instead of stopping at the first. The final table passes.

### Step 8 – Mean vs Median vs KNN experiment (`imputation_comparison.py`)
The numeric columns have no gaps, so values are hidden at random (5 / 10 / 25 %), imputed, and compared with the known truth using RMSE, standard deviation and the Kolmogorov–Smirnov statistic.

| Hidden | Column | Mean RMSE | KNN RMSE |
|---|---|---|---|
| 10 % | UnitPrice | 187.8 | 19.2 |
| 10 % | ItemsInCart | 2.37 | 1.96 |
| 25 % | UnitPrice | 203.1 | 24.8 |

KNN is better and keeps the spread of the data (mean/median shrink it). **Caveat:** the large `UnitPrice` gain exists because `TotalPrice / Quantity` reveals the price; for `ItemsInCart`, where no such shortcut exists, the gain is small.

## 4. Outputs

| File | Content |
|---|---|
| `outputs/data/missing_report.csv` | missingness % and rule per column |
| `outputs/data/outlier_report.csv` | IQR bounds and number capped |
| `outputs/data/cleaned_with_features.csv` | cleaned table + new features (readable, not encoded) |
| `outputs/data/model_ready.csv` | final ML-ready matrix: 1,200 rows × 36 columns (`OrderID`, `Date` kept as keys) |
| `outputs/data/imputation_comparison.csv` | experiment results |
| `outputs/figures/*.png` | missingness, outliers before/after, distributions, categoricals, correlation, imputation error |

## 5. Limitations (honest notes)
- The dataset looks synthetic: dates and categories are close to random, so the engineered features show almost no correlation with `TotalPrice`. The pipeline is sound; the features are not claimed to be strong predictors.
- Capping `TotalPrice` breaks `TotalPrice = Quantity × UnitPrice` for the 8 capped rows (inherent to winsorization).
- **Feast** (feature store, point-in-time joins) is described in the slides but not implemented. `model_ready.csv` keeps `OrderID` (entity) and `Date` (event timestamp) so it can be loaded into Feast later.

## 6. Further reading
Every script is explained line by line in [`explain/`](explain/00_START_HERE.md), including what a *rubric* is and how this project maps to it.

## Tech
Python · pandas · NumPy · scikit-learn (KNNImputer) · SciPy · Pandera · Matplotlib · Seaborn
