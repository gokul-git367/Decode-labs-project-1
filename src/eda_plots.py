"""Make the EDA figures:  python src/eda_plots.py"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from config import *
import pipeline as p

FIG_DIR.mkdir(parents=True, exist_ok=True)
raw = p.load_data(RAW_CSV)
clean, _ = p.handle_missing(raw)
capped, _ = p.cap_outliers_iqr(clean, NUMERIC_COLS)

# 1. missingness
miss = raw.isna().mean().mul(100).sort_values(ascending=False)
ax = miss.plot.barh(figsize=(7, 5), color="#4c78a8")
ax.axvline(5, ls="--", c="g"); ax.axvline(20, ls="--", c="r")
ax.set_xlabel("% missing (green=5%, red=20% thresholds)"); ax.set_title("Missing data per column")
plt.tight_layout(); plt.savefig(FIG_DIR / "01_missingness.png", dpi=130); plt.close()

# 2. outliers before / after (box plots)
fig, axes = plt.subplots(2, 4, figsize=(14, 6))
for i, c in enumerate(NUMERIC_COLS):
    sns.boxplot(y=clean[c], ax=axes[0, i], color="#e45756"); axes[0, i].set_title(f"{c} BEFORE")
    sns.boxplot(y=capped[c], ax=axes[1, i], color="#54a24b"); axes[1, i].set_title(f"{c} AFTER")
plt.tight_layout(); plt.savefig(FIG_DIR / "02_outliers_before_after.png", dpi=130); plt.close()

# 3. distributions
fig, axes = plt.subplots(1, 4, figsize=(15, 3.5))
for ax, c in zip(axes, NUMERIC_COLS):
    sns.histplot(capped[c], kde=True, ax=ax); ax.set_title(c)
plt.tight_layout(); plt.savefig(FIG_DIR / "03_distributions.png", dpi=130); plt.close()

# 4. categorical counts
fig, axes = plt.subplots(1, 4, figsize=(16, 3.8))
for ax, c in zip(axes, ["Product", "PaymentMethod", "OrderStatus", "ReferralSource"]):
    clean[c].value_counts().plot.bar(ax=ax); ax.set_title(c)
plt.tight_layout(); plt.savefig(FIG_DIR / "04_categoricals.png", dpi=130); plt.close()

# 5. correlation heatmaps before / after collinearity removal
final = __import__("pandas").read_csv(DATA_DIR / "model_ready.csv")
fe = __import__("pandas").read_csv(DATA_DIR / "cleaned_with_features.csv")
cols = [c for c in fe.select_dtypes("number").columns]
fig, axes = plt.subplots(1, 2, figsize=(16, 6.5))
sns.heatmap(fe[cols].corr(), annot=True, fmt=".2f", cmap="coolwarm", center=0, ax=axes[0], annot_kws={"size": 6})
axes[0].set_title("Correlation incl. engineered features (before dropping)")
sns.heatmap(final.drop(columns=["OrderID", "Date"]).corr().abs(), cmap="viridis", ax=axes[1], xticklabels=False, yticklabels=False)
axes[1].set_title("|Correlation| of final model-ready features")
plt.tight_layout(); plt.savefig(FIG_DIR / "05_correlation.png", dpi=130); plt.close()
print("figures saved to", FIG_DIR)
