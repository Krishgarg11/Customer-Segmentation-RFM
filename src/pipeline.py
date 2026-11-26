"""End-to-end pipeline: load -> clean -> RFM -> segments -> CSVs, figures, insights.

Usage:
  python -m src.pipeline                 # real UCI file in dataset/
  python -m src.pipeline --sample        # synthetic test file
  python -m src.pipeline --input path.xlsx
"""
import argparse
import pandas as pd
from .config import PROCESSED_DIR, REPORT_DIR, FIG_DIR, DATE_FMT, SAMPLE_FILE
from .data_loader import load_raw
from .cleaning import clean_transactions
from .rfm import compute_rfm
from .segmentation import (assign_segments, validate_segments, segment_summary,
                           build_insights)
from .eda import plot_all


def run(input_path=None, use_sample=False, out_dir=PROCESSED_DIR, fig_dir=FIG_DIR,
        report_dir=REPORT_DIR, make_figures=True):
    raw = load_raw(input_path, use_sample)
    clean, dq = clean_transactions(raw)
    rfm, snapshot = compute_rfm(clean)

    refund_only = (set(clean.loc[clean.TransactionType == "REFUND", "CustomerID"])
                   - set(rfm["CustomerID"]))
    extra = [
        dict(Check="Customers with refunds but no valid purchase", RowsAffected=len(refund_only),
             RowsRemaining=len(rfm), Decision="Excluded from RFM (no purchase to score)"),
        dict(Check="Customers scored", RowsAffected=len(rfm), RowsRemaining=len(rfm),
             Decision=f"Snapshot date = {snapshot.date()} (last purchase date + 1 day)"),
    ]
    dq = pd.concat([dq, pd.DataFrame(extra)], ignore_index=True)

    seg = assign_segments(rfm)
    validate_segments(seg)
    summary = segment_summary(seg)

    out_dir.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)
    c = clean.copy()
    c["InvoiceDate"] = c["InvoiceDate"].dt.strftime(DATE_FMT)
    c.to_csv(out_dir / "cleaned_transactions.csv", index=False)
    r = rfm.copy()
    r["LastPurchaseDate"] = r["LastPurchaseDate"].dt.strftime("%Y-%m-%d")
    r.to_csv(out_dir / "customer_rfm.csv", index=False)
    s = seg[["CustomerID", "Segment", "Recency", "Frequency", "Monetary",
             "R_Score", "F_Score", "M_Score", "RFM_Score"]]
    s.to_csv(out_dir / "customer_segments.csv", index=False)
    dq.to_csv(out_dir / "data_quality_report.csv", index=False)
    summary.to_csv(out_dir / "segment_summary.csv", index=False)

    is_sample = bool(use_sample) or (input_path is not None and str(input_path) == str(SAMPLE_FILE))
    (report_dir / "business_insights.md").write_text(
        build_insights(seg, summary, is_sample), encoding="utf-8")
    figs = plot_all(clean, seg, summary, fig_dir) if make_figures else []
    return dict(clean=clean, dq=dq, rfm=rfm, seg=seg, summary=summary,
                snapshot=snapshot, figures=figs)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--input", help="Path to Online Retail .xlsx/.csv")
    ap.add_argument("--sample", action="store_true", help="Use synthetic sample file")
    a = ap.parse_args()
    res = run(a.input, a.sample)
    print(res["dq"].to_string(index=False))
    print("\nSnapshot date:", res["snapshot"].date())
    print("\nSegment summary:")
    print(res["summary"][["Segment", "Customers", "Revenue", "PctCustomers", "PctRevenue"]]
          .to_string(index=False))
    print(f"\nTotal customers: {len(res['seg']):,} | Figures: {len(res['figures'])}")


if __name__ == "__main__":
    main()
