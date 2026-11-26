"""Central configuration: paths, constants and the segment catalogue."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATASET_DIR = ROOT / "dataset"
PROCESSED_DIR = DATASET_DIR / "processed"
REPORT_DIR = ROOT / "reports"
FIG_DIR = REPORT_DIR / "figures"

RAW_CANDIDATES = [
    DATASET_DIR / "Online Retail.xlsx",
    DATASET_DIR / "Online_Retail.xlsx",
    DATASET_DIR / "online_retail.csv",
]
SAMPLE_FILE = DATASET_DIR / "sample_online_retail.csv"

REQUIRED_COLUMNS = ["InvoiceNo", "StockCode", "Description", "Quantity",
                    "InvoiceDate", "UnitPrice", "CustomerID", "Country"]

# Non-merchandise stock codes (postage, fees, manual adjustments, etc.)
NON_PRODUCT_CODES = {"POST", "D", "DOT", "M", "BANK CHARGES", "CRUK",
                     "PADS", "AMAZONFEE", "B", "S", "C2"}

N_BUCKETS = 5
DATE_FMT = "%Y-%m-%d %H:%M:%S"

SEGMENT_ORDER = ["Champions", "Loyal Customers", "Potential Loyalists",
                 "New Customers", "At Risk", "Cannot Lose Them",
                 "Hibernating", "Lost Customers"]
