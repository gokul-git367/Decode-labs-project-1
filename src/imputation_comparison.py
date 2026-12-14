"""Experiment from the conclusion slide: does Mean, Median or KNN imputation preserve the data better?

The real dataset has no missing numbers, so we hide values on purpose (MCAR) in clean
columns, impute them, and compare with the TRUE hidden values.
Run:  python src/imputation_comparison.py
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import ks_2samp
from sklearn.impute import KNNImputer, SimpleImputer
from sklearn.preprocessing import StandardScaler

from config import *
import pipeline as p

df = p.load_data(RAW_CSV)
num = df[["Quantity", "UnitPrice", "ItemsInCart", "TotalPrice"]].astype(float)
rng = np.random.default_rng(RANDOM_STATE)
rows = []

for frac in (0.05, 0.10, 0.25):
    for col in ("UnitPrice", "ItemsInCart"):
        mask = rng.random(len(num)) < frac
        damaged = num.copy()
        damaged.loc[mask, col] = np.nan
        truth = num.loc[mask, col]

        scaler = StandardScaler().fit(num)                       # scale so no column dominates distance
        methods = {
            "Mean": SimpleImputer(strategy="mean").fit_transform(damaged),
            "Median": SimpleImputer(strategy="median").fit_transform(damaged),
        }
        knn = KNNImputer(n_neighbors=5).fit_transform(scaler.transform(damaged))
        methods["KNN(k=5)"] = scaler.inverse_transform(knn)

        j = list(num.columns).index(col)
        for name, arr in methods.items():
            imp = pd.Series(arr[:, j], index=num.index)
            rows.append({
                "missing_pct": int(frac * 100), "column": col, "method": name,
                "RMSE": round(float(np.sqrt(((imp[mask] - truth) ** 2).mean())), 2),
                "std_after": round(float(imp.std()), 2), "std_true": round(float(num[col].std()), 2),
                "KS_stat": round(float(ks_2samp(imp, num[col]).statistic), 4),
            })

res = pd.DataFrame(rows)
res.to_csv(DATA_DIR / "imputation_comparison.csv", index=False)
print(res.to_string(index=False))

# --- chart: RMSE per method
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
for ax, col in zip(axes, ("UnitPrice", "ItemsInCart")):
    piv = res[res.column == col].pivot(index="missing_pct", columns="method", values="RMSE")
    piv.plot.bar(ax=ax, rot=0); ax.set_title(f"RMSE when imputing {col} (lower = better)")
    ax.set_xlabel("% values hidden")
plt.tight_layout(); plt.savefig(FIG_DIR / "imputation_rmse.png", dpi=130)
