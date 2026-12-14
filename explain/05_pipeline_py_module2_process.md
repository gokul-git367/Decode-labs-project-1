# `src/pipeline.py` – Module 2: PROCESS (the engine)

## `engineer_features(df)`
Sorts by date first (needed for the "history" feature), then creates **9 new features**:

| Feature | Formula | Why it might predict |
|---|---|---|
| `order_month` | `Date.dt.month` | seasonality |
| `order_quarter` | `Date.dt.quarter` | coarser seasonality |
| `order_dayofweek` | `dt.dayofweek` (0=Mon) | weekday behaviour |
| `is_weekend` | dayofweek ≥ 5 → 1 | weekend shopping |
| `days_since_start` | `Date − first date` | long-term trend |
| `has_coupon` | CouponCode ≠ "NONE" | discount-seeking |
| `cart_items_per_unit` | ItemsInCart ÷ Quantity | browsing vs buying intensity |
| `prior_orders_by_customer` | `groupby(CustomerID).cumcount()` | loyalty; counts only **earlier** orders so it never peeks at the future (point-in-time correctness) |
| `price_tier` | `pd.qcut(UnitPrice, 4)` → budget/mid/upper/premium | product price class |

All are vectorised column operations – no `for` loop over rows.
None uses `TotalPrice`, so there is no target leakage.

## `one_hot_encode(df, cols)`
`pd.get_dummies(..., drop_first=True, dtype=int)` turns each category into 0/1 columns.
Why not label encoding (London=1, Paris=2, Tokyo=3)? It invents a false order/distance.
`drop_first=True` removes one dummy per group, because it is implied by the others
(otherwise the columns add up to 1 → perfect collinearity, the "dummy trap").

## `remove_collinear(X, y, threshold=0.8)` – the 4 steps from the slide
1. `X.corr().abs()` – absolute correlation matrix.
2. `np.triu(..., k=1)` – keep only the upper triangle (each pair once, no diagonal).
3. Find pairs with correlation > 0.80.
4. For each pair, drop the feature that correlates **less with the target** (`X.corrwith(y).abs()`),
   not just the first one found.

**Result on this data:** `order_month` ↔ `order_quarter` = 0.97 → dropped `order_quarter`;
`has_coupon` ↔ `CouponCode_NONE` = 1.00 (same info) → dropped `has_coupon`.
Why collinearity matters: correlated columns make `XᵀX` nearly singular so regression
coefficients become unstable.
