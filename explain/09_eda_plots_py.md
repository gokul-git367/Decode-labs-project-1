# `src/eda_plots.py`

Saves 5 pictures into `outputs/figures/` (`matplotlib.use("Agg")` = draw to files, no window).

| File | Shows | How to read it |
|---|---|---|
| `01_missingness.png` | % missing per column with 5 % and 20 % lines | only CouponCode crosses 20 % |
| `02_outliers_before_after.png` | box plots before (red) / after (green) capping | dots beyond whiskers = outliers; they vanish after |
| `03_distributions.png` | histograms + density of numeric columns | check skew |
| `04_categoricals.png` | bar counts of Product, Payment, Status, Referral | roughly balanced categories |
| `05_correlation.png` | heatmap before dropping (left) and after (right) | bright off-diagonal = collinear pair |
| `imputation_rmse.png` | (from the experiment) error per method | shorter bar wins |

The heatmap uses `seaborn.heatmap(corr, annot=True, cmap="coolwarm")`; red = positive, blue = negative correlation.
