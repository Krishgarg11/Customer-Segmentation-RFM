"""RFM metrics and deterministic NTILE(5) scoring (mirrors Oracle NTILE)."""
import numpy as np
import pandas as pd
from .config import N_BUCKETS


def ntile_scores(df: pd.DataFrame, sort_cols, ascending, buckets=N_BUCKETS) -> pd.Series:
    """Replicates Oracle NTILE(buckets) OVER (ORDER BY sort_cols).

    Rows are ordered by sort_cols (CustomerID is always the last key, so ties
    are broken deterministically). The first n % buckets buckets receive one
    extra row, exactly as in Oracle. Bucket 1 = first rows in the ordering.
    """
    ordered = df.sort_values(sort_cols, ascending=ascending, kind="mergesort")
    n = len(ordered)
    base, extra = divmod(n, buckets)
    sizes = [base + 1 if i < extra else base for i in range(buckets)]
    values = np.repeat(np.arange(1, buckets + 1), sizes)
    return pd.Series(values, index=ordered.index).reindex(df.index)


def compute_rfm(clean: pd.DataFrame):
    """Return (rfm_df, snapshot_date).

    Recency   = days from last valid purchase to snapshot (max purchase date + 1 day)
    Frequency = distinct PURCHASE invoices
    Monetary  = sum of LineTotal over purchases AND refunds (net of refunds)
    Scores    : R = NTILE(5) ORDER BY Recency DESC, CustomerID  (recent -> 5)
                F = NTILE(5) ORDER BY Frequency ASC, CustomerID
                M = NTILE(5) ORDER BY Monetary ASC,  CustomerID
    Customers with refunds but no purchase are excluded (no valid purchase).
    """
    purchases = clean[clean["TransactionType"] == "PURCHASE"]
    refunds = clean[clean["TransactionType"] == "REFUND"]
    if purchases.empty:
        raise ValueError("No valid purchase transactions after cleaning.")
    snapshot = purchases["InvoiceDate"].max().normalize() + pd.Timedelta(days=1)

    g = purchases.groupby("CustomerID")
    rfm = pd.DataFrame({
        "LastPurchaseDate": g["InvoiceDate"].max().dt.normalize(),
        "Frequency": g["InvoiceNo"].nunique(),
        "GrossSales": g["LineTotal"].sum().round(2),
    })
    rfm["RefundAmount"] = (refunds.groupby("CustomerID")["LineTotal"].sum()
                           .reindex(rfm.index).fillna(0.0).round(2))
    rfm["Monetary"] = (rfm["GrossSales"] + rfm["RefundAmount"]).round(2)
    rfm["Recency"] = (snapshot - rfm["LastPurchaseDate"]).dt.days.astype(int)
    rfm = rfm.reset_index()

    rfm["R_Score"] = ntile_scores(rfm, ["Recency", "CustomerID"], [False, True])
    rfm["F_Score"] = ntile_scores(rfm, ["Frequency", "CustomerID"], [True, True])
    rfm["M_Score"] = ntile_scores(rfm, ["Monetary", "CustomerID"], [True, True])
    rfm["RFM_Score"] = (rfm["R_Score"].astype(str) + rfm["F_Score"].astype(str)
                        + rfm["M_Score"].astype(str))
    rfm["FM_Score"] = (rfm["F_Score"] + rfm["M_Score"]) // 2
    cols = ["CustomerID", "LastPurchaseDate", "Recency", "Frequency", "GrossSales",
            "RefundAmount", "Monetary", "R_Score", "F_Score", "M_Score", "RFM_Score", "FM_Score"]
    return rfm[cols].sort_values("CustomerID").reset_index(drop=True), snapshot
