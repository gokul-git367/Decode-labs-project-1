"""Central settings so every script uses the same paths, thresholds and column lists."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_CSV = ROOT / "Dataset for Data Analytics - Sheet1.csv"
OUT_DIR = ROOT / "outputs"
FIG_DIR = OUT_DIR / "figures"
DATA_DIR = OUT_DIR / "data"

# Missing-data decision matrix (from the project slides)
DROP_BELOW = 0.05      # < 5 %   -> drop rows
IMPUTE_BELOW = 0.20    # 5-20 %  -> median / group-wise ; > 20 % -> KNN (numeric)

# Outliers
IQR_MULTIPLIER = 1.5

# Collinearity
CORR_THRESHOLD = 0.80

TARGET = "TotalPrice"
NUMERIC_COLS = ["Quantity", "UnitPrice", "ItemsInCart", "TotalPrice"]
CATEGORICAL_COLS = ["Product", "PaymentMethod", "OrderStatus", "CouponCode", "ReferralSource"]
ID_COLS = ["OrderID", "CustomerID", "TrackingNumber", "ShippingAddress"]
RANDOM_STATE = 42
