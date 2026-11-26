"""Offline checks for the MySQL automation contract; these do not execute MySQL."""
import csv
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.mysql_automation import SQL_DIR, _statements  # noqa: E402


class MySQLPhase7Tests(unittest.TestCase):
    def test_cleaned_data_grain_is_not_invoice_count(self):
        with (ROOT / "dataset/processed/cleaned_transactions.csv").open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        purchase_invoices = {r["InvoiceNo"] for r in rows if r["TransactionType"] == "PURCHASE"}
        self.assertEqual(len(rows), 11855)
        self.assertEqual(len(purchase_invoices), 2776)

    def test_python_reference_contains_400_customers_and_8_segments(self):
        with (ROOT / "dataset/processed/customer_segments.csv").open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 400)
        self.assertEqual(len({r["CustomerID"] for r in rows}), 400)
        self.assertEqual(len({r["Segment"] for r in rows}), 8)

    def test_mysql_scripts_include_independent_ntile_and_full_reconciliation(self):
        analysis = " ".join((SQL_DIR / "rfm_analysis.sql").read_text(encoding="utf-8").upper().split())
        checks = (SQL_DIR / "analysis_queries.sql").read_text(encoding="utf-8").upper()
        for expression in ("NTILE(5) OVER (ORDER BY RECENCY DESC,CUSTOMER_ID ASC)",
                           "NTILE(5) OVER (ORDER BY FREQUENCY ASC,CUSTOMER_ID ASC)",
                           "NTILE(5) OVER (ORDER BY MONETARY ASC,CUSTOMER_ID ASC)",
                           "COUNT(DISTINCT INVOICE_NO)"):
            self.assertIn(expression, analysis)
        for field in ("LAST_PURCHASE_DATE", "RECENCY", "FREQUENCY", "GROSS_SALES",
                      "REFUND_AMOUNT", "MONETARY", "R_SCORE", "F_SCORE", "M_SCORE",
                      "RFM_SCORE", "FM_SCORE", "SEGMENT"):
            self.assertIn(f"P.{field}<>M.{field}", checks)
        self.assertIn("ONLY_IN_PYTHON", checks)
        self.assertIn("ONLY_IN_MYSQL", checks)

    def test_mysql_sql_files_parse_into_statements(self):
        for name in ("create_tables.sql", "rfm_analysis.sql", "analysis_queries.sql"):
            statements = _statements(SQL_DIR / name)
            self.assertTrue(statements, name)
            self.assertTrue(all(statement.endswith((")", "RFM", "TRANSACTIONS", "CUSTOMER_ID")) or
                                    len(statement) > 20 for statement in statements))


if __name__ == "__main__":
    unittest.main(verbosity=2)
