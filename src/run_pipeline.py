"""Run the whole project end to end:  python src/run_pipeline.py"""
import pandas as pd

import pipeline as p
from config import *

for d in (FIG_DIR, DATA_DIR):
    d.mkdir(parents=True, exist_ok=True)

# ---- Module 1: INPUT -----------------------------------------------------
raw = p.load_data(RAW_CSV)
print(f"Loaded {raw.shape[0]} rows x {raw.shape[1]} cols")

rep = p.missing_report(raw)
print("\nMissing-value report:\n", rep[rep.missing_pct > 0])
rep.to_csv(DATA_DIR / "missing_report.csv")

clean, log = p.handle_missing(raw)
print("\nMissing-value actions:", *log, sep="\n  - ")

before_z = p.zscore_outlier_count(clean, NUMERIC_COLS)
capped, out_rep = p.cap_outliers_iqr(clean, NUMERIC_COLS)
print("\nIQR outlier report:\n", out_rep.to_string(index=False))
print("\nZ-score (|z|>3) cross-check:\n", before_z.to_string())
out_rep.to_csv(DATA_DIR / "outlier_report.csv", index=False)

# ---- Module 2: PROCESS ---------------------------------------------------
fe = p.engineer_features(capped)
new_feats = ["order_month", "order_quarter", "order_dayofweek", "is_weekend", "days_since_start",
             "has_coupon", "cart_items_per_unit", "prior_orders_by_customer", "price_tier"]
print(f"\nEngineered {len(new_feats)} new features: {new_feats}")
fe.to_csv(DATA_DIR / "cleaned_with_features.csv", index=False)

enc = p.one_hot_encode(fe, ["Product", "PaymentMethod", "OrderStatus", "CouponCode",
                            "ReferralSource", "price_tier"])
keys = enc[["OrderID", "Date"]]
X = enc.drop(columns=ID_COLS + ["Date", TARGET])
X, dropped, pairs = p.remove_collinear(X, enc[TARGET])
print("\nCorrelated pairs > 0.80:", pairs)
print("Dropped for collinearity:", dropped)

final = pd.concat([keys, X, enc[[TARGET]]], axis=1)
final.to_csv(DATA_DIR / "model_ready.csv", index=False)

# ---- Module 3: OUTPUT ----------------------------------------------------
ok, failures = p.validate_schema(fe)   # contract checked on the cleaned + engineered table
print("\nPandera validation:", "PASSED" if ok else f"FAILED\n{failures}")
print(f"Final model-ready shape: {final.shape}  -> {DATA_DIR/'model_ready.csv'}")
