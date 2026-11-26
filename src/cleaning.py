"""Data cleaning with a step-by-step audit log (data_quality_report)."""
import pandas as pd
from .config import NON_PRODUCT_CODES

OUT_COLS = ["LineID", "InvoiceNo", "StockCode", "Description", "Quantity",
            "InvoiceDate", "UnitPrice", "CustomerID", "Country",
            "TransactionType", "LineTotal"]


def clean_transactions(raw: pd.DataFrame):
    """Return (clean_df, dq_report_df).

    Rules (applied in this order; counts are rows removed at each step):
      1 Unparseable InvoiceDate / non-numeric Quantity or UnitPrice -> drop
      2 Missing CustomerID                -> drop (cannot attribute to a customer)
      3 Exact duplicate rows (all 8 cols) -> keep first occurrence
      4 Non-product stock codes           -> drop (postage, fees, manual)
      5 UnitPrice <= 0                    -> drop (invalid / free adjustments)
      6 Invoice 'C*' with Quantity >= 0   -> drop (inconsistent cancellation)
      7 Non-'C' invoice with Quantity <=0 -> drop (stock adjustments)
    Kept: PURCHASE (non-C, qty>0, price>0) and REFUND (C, qty<0, price>0).
    """
    log = []
    df = raw.copy()
    df["InvoiceNo"] = df["InvoiceNo"].astype(str).str.strip()
    df["StockCode"] = df["StockCode"].astype(str).str.strip().str.upper()
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
    df["UnitPrice"] = pd.to_numeric(df["UnitPrice"], errors="coerce")

    log.append(dict(Check="Raw rows loaded", RowsAffected=len(df),
                    RowsRemaining=len(df), Decision="Starting point"))

    def drop(frame, mask, check, decision):
        mask = mask.fillna(False).astype(bool)
        out = frame.loc[~mask]
        log.append(dict(Check=check, RowsAffected=int(mask.sum()),
                        RowsRemaining=len(out), Decision=decision))
        return out

    df = drop(df, df["InvoiceDate"].isna() | df["Quantity"].isna() | df["UnitPrice"].isna(),
              "Unparseable date / non-numeric quantity or price", "Dropped")
    df = drop(df, df["CustomerID"].isna(), "Missing CustomerID",
              "Dropped: transaction cannot be assigned to a customer")
    df = drop(df, df.duplicated(keep="first"), "Duplicate transactions (all columns)",
              "Dropped: first occurrence kept")
    df = drop(df, df["StockCode"].isin(NON_PRODUCT_CODES), "Non-product stock codes",
              "Dropped: postage/fees/manual entries are not merchandise sales")
    df = drop(df, df["UnitPrice"] <= 0, "Invalid price (<= 0)", "Dropped")
    is_c = df["InvoiceNo"].str.upper().str.startswith("C")
    df = drop(df, is_c & (df["Quantity"] >= 0),
              "Cancelled invoice with non-negative quantity", "Dropped: inconsistent record")
    is_c = df["InvoiceNo"].str.upper().str.startswith("C")
    df = drop(df, ~is_c & (df["Quantity"] <= 0),
              "Non-cancelled invoice with quantity <= 0 (negative qty)",
              "Dropped: stock adjustments, not customer purchases")

    df = df.copy()
    is_c = df["InvoiceNo"].str.upper().str.startswith("C")
    df["TransactionType"] = pd.Series(["REFUND" if c else "PURCHASE" for c in is_c],
                                      index=df.index)
    df["CustomerID"] = df["CustomerID"].astype(int)
    df["LineTotal"] = (df["Quantity"] * df["UnitPrice"]).round(2)
    df["Quantity"] = df["Quantity"].astype(int)
    df = df.sort_values(["InvoiceDate", "InvoiceNo", "StockCode", "CustomerID"],
                        kind="mergesort").reset_index(drop=True)
    df.insert(0, "LineID", range(1, len(df) + 1))

    n_ref = int((df["TransactionType"] == "REFUND").sum())
    log.append(dict(Check="Refund (cancellation) lines retained", RowsAffected=n_ref,
                    RowsRemaining=len(df),
                    Decision="Kept for monetary reconciliation; excluded from Recency/Frequency"))
    log.append(dict(Check="Purchase lines retained", RowsAffected=len(df) - n_ref,
                    RowsRemaining=len(df), Decision="Used for R, F and M"))
    return df[OUT_COLS], pd.DataFrame(log)
