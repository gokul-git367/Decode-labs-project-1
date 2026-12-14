# The big picture

## Dataset
`Dataset for Data Analytics - Sheet1.csv` – 1,200 e-commerce orders, 14 columns:

| Column | Type | Meaning |
|---|---|---|
| OrderID, CustomerID, TrackingNumber | ID | identifiers (not useful as model inputs) |
| Date | date | order date, 2023–2024 |
| Product | category | 7 products |
| Quantity, UnitPrice, ItemsInCart | numeric | what was bought |
| ShippingAddress | text | always "<number> Main St" – no information |
| PaymentMethod, OrderStatus, ReferralSource | category | 5 values each |
| CouponCode | category | **25.8 % missing** = customer used no coupon |
| TotalPrice | numeric | = Quantity × UnitPrice (**our target `y`**) |

## What we found while profiling
* Only **one** column has missing values (CouponCode).
* No duplicate rows / IDs.
* IQR flags **8** TotalPrice outliers; no column breaches |z| > 3.
* `TotalPrice` is exactly `Quantity × UnitPrice`, so I did **not** build features from it (leakage).

## The IPO blueprint (from your slides)
```
INPUT (secure fidelity)  ->  PROCESS (the engine)            ->  OUTPUT (contracts)
 missing values              features, one-hot, collinearity       Pandera schema
 outlier caps                (vectorised, no loops)                model_ready.csv
```
