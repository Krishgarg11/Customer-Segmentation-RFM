"""Automated tests. Run from project root:  python -m unittest discover -s tests -v"""
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.cleaning import clean_transactions          # noqa: E402
from src.config import SEGMENT_ORDER                 # noqa: E402
from src.pipeline import run                         # noqa: E402
from src.rfm import compute_rfm, ntile_scores        # noqa: E402
from src.segmentation import assign_segments, segment_summary, validate_segments  # noqa: E402

COLS = ["InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate",
        "UnitPrice", "CustomerID", "Country"]


def raw(rows):
    df = pd.DataFrame(rows, columns=COLS)
    df["CustomerID"] = pd.to_numeric(df["CustomerID"]).astype("Int64")
    return df


def row(inv, qty, price, cid, date, code="10001"):
    return [inv, code, "ITEM", qty, date, price, cid, "United Kingdom"]


def ten_customers():
    """10 customers; customer 1 = single recent order; customer 2 has a later refund."""
    rows = [row("1001", 1, 10.0, 1, "2011-12-01 10:00:00")]                    # single-order, newest
    rows += [row("2001", 2, 50.0, 2, "2011-06-01 10:00:00"),
             row("2002", 1, 50.0, 2, "2011-06-10 10:00:00"),
             row("C2003", -1, 50.0, 2, "2011-08-01 10:00:00")]                  # refund after last buy
    for cid in range(3, 11):
        rows.append(row(f"30{cid:02d}", cid, 5.0, cid, f"2011-0{(cid % 8) + 1}-15 09:00:00"))
    return raw(rows)


class CleaningTests(unittest.TestCase):
    def test_missing_customer_ids_dropped(self):
        r = raw([row("1", 1, 2.0, 5, "2011-01-01 10:00:00"), row("2", 1, 2.0, np.nan, "2011-01-01 10:00:00")])
        clean, dq = clean_transactions(r)
        self.assertEqual(len(clean), 1)
        self.assertEqual(int(dq.loc[dq.Check == "Missing CustomerID", "RowsAffected"].iloc[0]), 1)

    def test_duplicates_invalid_price_negative_qty_dropped(self):
        d = row("1", 1, 2.0, 5, "2011-01-01 10:00:00")
        r = raw([d, d, row("2", 1, 0.0, 5, "2011-01-02 10:00:00"),
                 row("3", -4, 2.0, 5, "2011-01-03 10:00:00"),     # negative qty, not 'C'
                 row("C4", 3, 2.0, 5, "2011-01-04 10:00:00"),     # 'C' with positive qty
                 row("5", 1, 9.0, 5, "2011-01-05 10:00:00", code="POST")])
        clean, _ = clean_transactions(r)
        self.assertEqual(list(clean.InvoiceNo), ["1"])

    def test_cancelled_invoice_kept_only_as_refund(self):
        r = raw([row("1", 2, 10.0, 5, "2011-01-01 10:00:00"), row("C2", -1, 10.0, 5, "2011-01-02 10:00:00")])
        clean, _ = clean_transactions(r)
        self.assertEqual(sorted(clean.TransactionType), ["PURCHASE", "REFUND"])
        self.assertEqual(clean.loc[clean.TransactionType == "REFUND", "LineTotal"].iloc[0], -10.0)


class RfmTests(unittest.TestCase):
    def setUp(self):
        self.clean, _ = clean_transactions(ten_customers())
        self.rfm, self.snap = compute_rfm(self.clean)
        self.by = self.rfm.set_index("CustomerID")

    def test_single_order_customer(self):
        self.assertEqual(self.by.loc[1, "Frequency"], 1)
        self.assertEqual(self.by.loc[1, "R_Score"], 5)
        seg = assign_segments(self.rfm).set_index("CustomerID")
        self.assertEqual(seg.loc[1, "Segment"], "New Customers")

    def test_refund_reduces_monetary_but_not_frequency_or_recency(self):
        c2 = self.by.loc[2]
        self.assertEqual(c2.GrossSales, 150.0)
        self.assertEqual(c2.RefundAmount, -50.0)
        self.assertEqual(c2.Monetary, 100.0)
        self.assertEqual(c2.Frequency, 2)                         # refund invoice not counted
        self.assertEqual(c2.LastPurchaseDate, pd.Timestamp("2011-06-10"))  # not the refund date
        self.assertEqual(c2.Recency, (self.snap - pd.Timestamp("2011-06-10")).days)

    def test_snapshot_is_last_purchase_plus_one_day(self):
        self.assertEqual(self.snap, pd.Timestamp("2011-12-02"))

    def test_tied_scores_are_deterministic(self):
        df = pd.DataFrame({"CustomerID": list(range(10, 0, -1)), "Recency": 7})
        a = ntile_scores(df, ["Recency", "CustomerID"], [False, True]).sort_index()
        shuffled = df.sample(frac=1, random_state=3)
        b = ntile_scores(shuffled, ["Recency", "CustomerID"], [False, True]).reindex(df.index)
        pd.testing.assert_series_equal(a, b)
        by_id = pd.Series(a.values, index=df.CustomerID.values).sort_index()
        self.assertEqual(list(by_id), [1, 1, 2, 2, 3, 3, 4, 4, 5, 5])

    def test_ntile_uneven_sizes_match_oracle_rule(self):
        df = pd.DataFrame({"CustomerID": range(1, 8), "v": 1})        # 7 rows -> bucket sizes 2,2,1,1,1
        s = ntile_scores(df, ["v", "CustomerID"], [True, True])
        self.assertEqual(list(s), [1, 1, 2, 2, 3, 4, 5])


class SegmentTests(unittest.TestCase):
    def test_every_score_combination_gets_exactly_one_segment(self):
        combos = [(r, f, m, fr) for r in range(1, 6) for f in range(1, 6)
                  for m in range(1, 6) for fr in (1, 2)]
        df = pd.DataFrame(combos, columns=["R_Score", "F_Score", "M_Score", "Frequency"])
        df["CustomerID"] = range(len(df))
        out = assign_segments(df)
        self.assertFalse((out.Segment == "UNASSIGNED").any())
        self.assertTrue(set(out.Segment) <= set(SEGMENT_ORDER))

    def test_empty_segments_stay_in_summary_with_zero(self):
        seg = pd.DataFrame({"CustomerID": [1, 2], "Segment": ["Champions", "Lost Customers"],
                            "Monetary": [100.0, 5.0], "Recency": [1, 300], "Frequency": [9, 1]})
        s = segment_summary(seg).set_index("Segment")
        self.assertEqual(len(s), 8)
        self.assertEqual(int(s.loc["At Risk", "Customers"]), 0)
        self.assertEqual(float(s.loc["At Risk", "Revenue"]), 0.0)
        self.assertEqual(int(s.Customers.sum()), 2)

    def test_validation_rejects_fewer_than_four_segments(self):
        seg = pd.DataFrame({"CustomerID": [1, 2], "Segment": ["Champions", "Lost Customers"]})
        with self.assertRaises(ValueError):
            validate_segments(seg)


class EndToEndOnSampleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        t = Path(cls.tmp.name)
        cls.res = run(use_sample=True, out_dir=t / "p", fig_dir=t / "f", report_dir=t / "r",
                      make_figures=False)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_one_segment_per_valid_customer_and_at_least_four_segments(self):
        seg = self.res["seg"]
        self.assertTrue(seg.CustomerID.is_unique)
        self.assertEqual(seg.Segment.notna().sum(), len(seg))
        self.assertGreaterEqual(seg.Segment.nunique(), 4)

    def test_customer_count_and_revenue_per_segment_reconcile(self):
        s, clean, seg = self.res["summary"], self.res["clean"], self.res["seg"]
        print("\n" + s[["Segment", "Customers", "Revenue"]].to_string(index=False))
        self.assertEqual(int(s.Customers.sum()), len(seg))
        scored = clean[clean.CustomerID.isin(seg.CustomerID)]
        self.assertAlmostEqual(float(s.Revenue.sum()), float(scored.LineTotal.sum()), places=1)

    def test_no_missing_ids_or_cancelled_in_purchases(self):
        c = self.res["clean"]
        self.assertTrue(c.CustomerID.notna().all())
        p = c[c.TransactionType == "PURCHASE"]
        self.assertFalse(p.InvoiceNo.str.startswith("C").any())
        self.assertTrue((p.Quantity > 0).all() and (c.UnitPrice > 0).all())


class OracleScriptStaticTests(unittest.TestCase):
    def test_required_sql_constructs_present(self):
        text = {f: (ROOT / "sql" / f).read_text().upper() for f in
                ["create_tables.sql", "load_data.sql", "rfm_analysis.sql",
                 "analysis_queries.sql", "create_views.sql"]}
        allsql = " ".join(" ".join(text.values()).split())   # collapse whitespace
        for token in ["CREATE TABLE", "PRIMARY KEY", "FOREIGN KEY", "INSERT INTO", "JOIN",
                      "GROUP BY", "HAVING", "NTILE(5)", "RANK()", "DENSE_RANK()", "CASE",
                      "FETCH FIRST 10 ROWS ONLY"]:
            self.assertTrue(token in allsql, f'missing SQL construct: {token}')
        self.assertIn("CUSTOMER_ID ASC", text["rfm_analysis.sql"])    # deterministic tie-break


class SqlLogicCrossCheck(unittest.TestCase):
    """Runs the same window-function logic as sql/rfm_analysis.sql in SQLite (NOT Oracle)
    on the generated CSV and compares to the Python output."""
    SQL = """
    WITH purchases AS (SELECT customer_id, date(MAX(invoice_date)) last_d,
           COUNT(DISTINCT invoice_no) frequency, ROUND(SUM(line_total),2) gross
         FROM txn WHERE transaction_type='PURCHASE' GROUP BY customer_id),
    refunds AS (SELECT customer_id, ROUND(SUM(line_total),2) refund FROM txn
         WHERE transaction_type='REFUND' GROUP BY customer_id),
    base AS (SELECT p.customer_id,
           CAST(julianday((SELECT date(MAX(invoice_date),'+1 day') FROM txn WHERE transaction_type='PURCHASE'))
                - julianday(p.last_d) AS INTEGER) recency,
           p.frequency, ROUND(p.gross + COALESCE(r.refund,0),2) monetary
         FROM purchases p LEFT JOIN refunds r ON r.customer_id=p.customer_id),
    scored AS (SELECT b.*,
           NTILE(5) OVER (ORDER BY recency DESC, customer_id ASC) r_score,
           NTILE(5) OVER (ORDER BY frequency ASC, customer_id ASC) f_score,
           NTILE(5) OVER (ORDER BY monetary ASC, customer_id ASC) m_score FROM base b),
    fm AS (SELECT s.*, (f_score + m_score)/2 fm_score FROM scored s)
    SELECT customer_id, recency, frequency, monetary, r_score, f_score, m_score,
      CASE WHEN r_score>=4 AND fm_score>=4 THEN 'Champions'
           WHEN r_score=1 AND fm_score>=4 THEN 'Cannot Lose Them'
           WHEN r_score>=4 AND frequency=1 THEN 'New Customers'
           WHEN r_score>=3 AND fm_score>=3 THEN 'Loyal Customers'
           WHEN r_score>=3 AND fm_score<=2 THEN 'Potential Loyalists'
           WHEN r_score<=2 AND fm_score>=3 THEN 'At Risk'
           WHEN r_score<=2 AND fm_score=2 THEN 'Hibernating'
           WHEN r_score<=2 AND fm_score<=1 THEN 'Lost Customers' END segment
    FROM fm ORDER BY customer_id"""

    def test_sqlite_window_logic_matches_python_csv(self):
        p = ROOT / "dataset" / "processed"
        if not (p / "customer_segments.csv").exists():
            self.skipTest("run python -m src.pipeline --sample first")
        txn = pd.read_csv(p / "cleaned_transactions.csv").rename(columns={
            "InvoiceNo": "invoice_no", "InvoiceDate": "invoice_date", "CustomerID": "customer_id",
            "LineTotal": "line_total", "TransactionType": "transaction_type"})
        con = sqlite3.connect(":memory:")
        txn[["invoice_no", "invoice_date", "customer_id", "line_total", "transaction_type"]].to_sql("txn", con)
        sql_df = pd.read_sql_query(self.SQL, con).rename(columns=str.lower)
        py = pd.read_csv(p / "customer_segments.csv").rename(columns=str.lower).sort_values("customerid")
        self.assertEqual(len(sql_df), len(py))
        self.assertEqual(list(sql_df.customer_id), list(py.customerid))
        for a, b in [("recency", "recency"), ("frequency", "frequency"), ("r_score", "r_score"),
                     ("f_score", "f_score"), ("m_score", "m_score"), ("segment", "segment")]:
            self.assertEqual(list(sql_df[a]), list(py[b]), a)
        self.assertTrue(np.allclose(sql_df.monetary, py.monetary, atol=0.005))


if __name__ == "__main__":
    unittest.main(verbosity=2)
