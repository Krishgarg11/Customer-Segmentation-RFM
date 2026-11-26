"""Load the raw UCI Online Retail data (xlsx or csv) with schema validation."""
from pathlib import Path
import pandas as pd
from .config import RAW_CANDIDATES, SAMPLE_FILE, REQUIRED_COLUMNS

_DTYPES = {"InvoiceNo": str, "StockCode": str, "Description": str}


def find_raw_file() -> Path:
    for p in RAW_CANDIDATES:
        if p.exists():
            return p
    raise FileNotFoundError(
        "UCI Online Retail file not found in dataset/. Run "
        "`python -m src.download_dataset` or follow dataset/README.md. "
        "Use --sample to run on the synthetic test file instead.")


def load_raw(path=None, use_sample: bool = False) -> pd.DataFrame:
    path = Path(path) if path else (SAMPLE_FILE if use_sample else find_raw_file())
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path}")
    try:
        if path.suffix.lower() in {".xlsx", ".xls"}:
            df = pd.read_excel(path, dtype=_DTYPES)
        else:
            try:
                df = pd.read_csv(path, dtype=_DTYPES)
            except UnicodeDecodeError:
                df = pd.read_csv(path, dtype=_DTYPES, encoding="latin-1")
    except Exception as exc:  # surface a readable error
        raise RuntimeError(f"Could not read {path}: {exc}") from exc
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    df = df[REQUIRED_COLUMNS].copy()
    df["CustomerID"] = pd.to_numeric(df["CustomerID"], errors="coerce").astype("Int64")
    return df
