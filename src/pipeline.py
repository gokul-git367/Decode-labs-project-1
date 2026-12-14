"""Reusable pipeline functions: Input -> Process -> Output (IPO) blueprint.

Module 1 (Input)   : load, handle missing values, neutralise outliers
Module 2 (Process) : feature engineering, one-hot encoding, collinearity removal
Module 3 (Output)  : Pandera schema contract
All maths is vectorised (no row-by-row Python loops).
"""
import numpy as np
import pandas as pd
from sklearn.impute import KNNImputer
from sklearn.preprocessing import StandardScaler

from config import (CORR_THRESHOLD, DROP_BELOW, IMPUTE_BELOW, IQR_MULTIPLIER,
                    RANDOM_STATE, TARGET)


# ----------------------------------------------------------------- MODULE 1
def load_data(path) -> pd.DataFrame:
    """Read the CSV, strip stray spaces, parse dates, remove exact duplicates."""
    df = pd.read_csv(path)
    str_cols = df.select_dtypes(include=["object", "string"]).columns
    df[str_cols] = df[str_cols].apply(lambda s: s.str.strip())
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    return df.drop_duplicates().reset_index(drop=True)


def missing_report(df: pd.DataFrame) -> pd.DataFrame:
    """Missingness proportion per column + which decision-matrix rule applies."""
    prop = df.isna().mean()
    rule = pd.cut(prop, [-1, 0, DROP_BELOW, IMPUTE_BELOW, 1.01],
                  labels=["none", "drop rows (<5%)", "median / group-wise (5-20%)", "KNN / flag (>20%)"])
    return pd.DataFrame({"missing_pct": (prop * 100).round(2), "rule": rule})


def handle_missing(df: pd.DataFrame, group_col: str = "Product"):
    """Apply the Missing-Data Decision Matrix column by column.

    numeric     : <5% drop | 5-20% median (skewed) | >20% KNN
    categorical : <5% drop | 5-20% mode within group | >20% 'NONE' category
                  (KNN cannot predict free categories, and here NaN means
                  'no coupon used', which is itself information).
    Returns the cleaned frame and a log (list of strings) describing every action.
    """
    df = df.copy()
    log = []
    prop = df.isna().mean()
    num_cols = df.select_dtypes("number").columns

    for col in prop[prop > 0].index:
        p = prop[col]
        is_num = col in num_cols
        if p < DROP_BELOW:
            df = df.dropna(subset=[col])
            log.append(f"{col}: {p:.1%} missing -> dropped rows")
        elif p <= IMPUTE_BELOW:
            if is_num:
                df[col] = df[col].fillna(df[col].median())
                log.append(f"{col}: {p:.1%} missing -> global median")
            else:
                mode = df.groupby(group_col)[col].transform(
                    lambda s: s.mode().iloc[0] if not s.mode().empty else np.nan)
                df[col] = df[col].fillna(mode)
                log.append(f"{col}: {p:.1%} missing -> mode within {group_col}")
        else:
            if is_num:
                others = [c for c in num_cols if c != col]
                scaled = StandardScaler().fit_transform(df[[col] + others])
                imputed = KNNImputer(n_neighbors=5).fit_transform(scaled)
                scaler = StandardScaler().fit(df[[col] + others])
                df[col] = scaler.inverse_transform(imputed)[:, 0]
                log.append(f"{col}: {p:.1%} missing -> KNN (k=5)")
            else:
                df[col] = df[col].fillna("NONE")   # missingness itself is the signal
                log.append(f"{col}: {p:.1%} missing -> explicit 'NONE' category")
    return df.reset_index(drop=True), log


def iqr_bounds(s: pd.Series, k: float = IQR_MULTIPLIER):
    q1, q3 = s.quantile([0.25, 0.75])
    iqr = q3 - q1
    return q1 - k * iqr, q3 + k * iqr


def cap_outliers_iqr(df: pd.DataFrame, cols):
    """Winsorise: clip values to [Q1-1.5*IQR, Q3+1.5*IQR]. Row count is preserved."""
    df = df.copy()
    rows = []
    for col in cols:
        lo, hi = iqr_bounds(df[col])
        n_out = int(((df[col] < lo) | (df[col] > hi)).sum())
        df[col] = np.clip(df[col], lo, hi)
        rows.append({"column": col, "lower": round(lo, 2), "upper": round(hi, 2), "capped": n_out})
    return df, pd.DataFrame(rows)


def zscore_outlier_count(df: pd.DataFrame, cols, thr: float = 3.0) -> pd.Series:
    """Alternative detector (|z|>3) used only to cross-check the IQR result."""
    z = (df[cols] - df[cols].mean()) / df[cols].std(ddof=0)
    return (z.abs() > thr).sum()


# ----------------------------------------------------------------- MODULE 2
def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Create new predictive features. None of them uses TotalPrice (no leakage)."""
    df = df.sort_values(["Date", "OrderID"]).reset_index(drop=True)
    df["order_month"] = df["Date"].dt.month
    df["order_quarter"] = df["Date"].dt.quarter
    df["order_dayofweek"] = df["Date"].dt.dayofweek
    df["is_weekend"] = (df["order_dayofweek"] >= 5).astype(int)
    df["days_since_start"] = (df["Date"] - df["Date"].min()).dt.days
    df["has_coupon"] = (df["CouponCode"] != "NONE").astype(int)
    df["cart_items_per_unit"] = df["ItemsInCart"] / df["Quantity"]
    # orders the customer placed BEFORE this one (point-in-time safe)
    df["prior_orders_by_customer"] = df.groupby("CustomerID").cumcount()
    df["price_tier"] = pd.qcut(df["UnitPrice"], 4, labels=["budget", "mid", "upper", "premium"]).astype(str)
    return df


def one_hot_encode(df: pd.DataFrame, cols) -> pd.DataFrame:
    """One-hot encode nominal columns; drop_first avoids the dummy-variable trap."""
    return pd.get_dummies(df, columns=list(cols), drop_first=True, dtype=int)


def remove_collinear(X: pd.DataFrame, y: pd.Series, threshold: float = CORR_THRESHOLD):
    """Collinearity eradication algorithm.

    1 absolute correlation matrix -> 2 keep upper triangle -> 3 pairs > threshold
    -> 4 drop the member that correlates LESS with the target y.
    """
    corr = X.corr().abs()
    upper = corr.where(np.triu(np.ones(corr.shape), k=1).astype(bool))
    target_corr = X.corrwith(y).abs()
    dropped = []
    pairs = upper.stack()
    for (a, b), r in pairs[pairs > threshold].sort_values(ascending=False).items():
        if a in dropped or b in dropped:
            continue
        loser = a if target_corr[a] < target_corr[b] else b
        dropped.append(loser)
    pair_log = [(a, b, round(r, 3)) for (a, b), r in pairs[pairs > threshold].items()]
    return X.drop(columns=dropped), dropped, pair_log


# ----------------------------------------------------------------- MODULE 3
def validate_schema(df: pd.DataFrame):
    """Pandera contract with lazy=True: collect ALL failures instead of stopping at the first."""
    import pandera.pandas as pa
    schema = pa.DataFrameSchema({
        "OrderID": pa.Column(str, unique=True),
        "Quantity": pa.Column(float, pa.Check.in_range(1, 5), coerce=True),
        "UnitPrice": pa.Column(float, pa.Check.gt(0), coerce=True),
        "ItemsInCart": pa.Column(float, pa.Check.ge(1), coerce=True),
        "TotalPrice": pa.Column(float, pa.Check.gt(0), coerce=True),
        "order_month": pa.Column(int, pa.Check.in_range(1, 12), coerce=True),
        "order_dayofweek": pa.Column(int, pa.Check.in_range(0, 6), coerce=True),
        "is_weekend": pa.Column(int, pa.Check.isin([0, 1]), coerce=True),
        "has_coupon": pa.Column(int, pa.Check.isin([0, 1]), coerce=True),
        "cart_items_per_unit": pa.Column(float, pa.Check.gt(0)),
        "prior_orders_by_customer": pa.Column(int, pa.Check.ge(0), coerce=True),
    }, strict=False)
    try:
        schema.validate(df, lazy=True)
        return True, None
    except pa.errors.SchemaErrors as exc:
        return False, exc.failure_cases
