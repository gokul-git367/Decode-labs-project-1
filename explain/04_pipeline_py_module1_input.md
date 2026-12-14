# `src/pipeline.py` – Module 1: INPUT (securing data fidelity)

## `load_data(path)`
```python
df = pd.read_csv(path)
str_cols = df.select_dtypes(include=["object","string"]).columns
df[str_cols] = df[str_cols].apply(lambda s: s.str.strip())
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
return df.drop_duplicates().reset_index(drop=True)
```
1. Read the CSV into a DataFrame (a table).
2. Find all text columns and strip leading/trailing spaces (`" Cash"` ≠ `"Cash"` otherwise).
3. Turn the Date text into real dates; unparsable ones become `NaT` instead of crashing.
4. Remove exact duplicate rows, renumber the index.

## `missing_report(df)`
`df.isna().mean()` = fraction of missing cells per column. `pd.cut` puts each fraction into a bucket
(none / <5 % / 5–20 % / >20 %) so you can see which rule applies. Returns a small table.

## `handle_missing(df, group_col="Product")`
Loops over **columns** (not rows – that's fine) that have missing values and applies the decision matrix:

| Missing | Numeric column | Categorical column |
|---|---|---|
| < 5 % | `dropna` that column's rows | same |
| 5–20 % | fill with the **median** (robust to outliers) | fill with the **mode inside each Product group** (group-wise imputation) |
| > 20 % | **KNN**: scale numbers, `KNNImputer(k=5)` fills each gap from the 5 most similar rows, scale back | new category `"NONE"` |

Why `"NONE"` for CouponCode? KNN can only average numbers, and here "missing" truly means
*no coupon was used* – that is information, not an error. Filling with a guessed coupon would invent data.

It returns the cleaned table **and a text log** of every action, so the decisions are auditable.

## `iqr_bounds(s)`
`Q1, Q3 = 25th & 75th percentile`; `IQR = Q3 − Q1`; bounds = `Q1 − 1.5·IQR` and `Q3 + 1.5·IQR`.
Values outside are anomalies.

## `cap_outliers_iqr(df, cols)`
For every column: compute bounds, **count** how many fall outside, then
`np.clip(values, lower, upper)` pulls them back to the boundary (*winsorization*).
Row count stays the same – nothing is deleted. Returns the table + a report.

## `zscore_outlier_count(df, cols, thr=3)`
`z = (x − mean)/std`. Counts |z| > 3. Used as a second opinion; here it found 0 because the
data is spread fairly evenly, while IQR (stricter on the right tail) found 8.
