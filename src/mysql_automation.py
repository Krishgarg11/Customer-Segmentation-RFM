"""Set up MySQL 8, load Python outputs, independently score in SQL and reconcile.

Credentials are read from MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD,
MYSQL_DATABASE. MYSQL_PASSWORD is optional for passwordless local accounts.
Run from the project root: python -m src.mysql_automation
"""
import csv
import os
import re
import sys
from datetime import datetime
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "dataset" / "processed"
SQL_DIR = ROOT / "sql" / "mysql"


def _statements(path):
    """Split these simple SQL files into statements, dropping full-line comments."""
    source = "\n".join(line for line in path.read_text(encoding="utf-8").splitlines()
                        if not line.lstrip().startswith("--"))
    return [part.strip() for part in source.split(";") if part.strip()]


def _rows(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def connect():
    try:
        import mysql.connector
    except ImportError as exc:
        raise RuntimeError("MySQL driver missing. Install requirements.txt (mysql-connector-python).") from exc
    database = os.environ.get("MYSQL_DATABASE", "rfm_analysis")
    if not re.fullmatch(r"[A-Za-z0-9_]+", database):
        raise RuntimeError("MYSQL_DATABASE may contain only letters, digits and underscores.")
    config = dict(host=os.environ.get("MYSQL_HOST", "127.0.0.1"),
                  port=int(os.environ.get("MYSQL_PORT", "3306")),
                  user=os.environ.get("MYSQL_USER", "root"),
                  password=os.environ.get("MYSQL_PASSWORD", ""), autocommit=False)
    bootstrap = mysql.connector.connect(**config)
    try:
        cur = bootstrap.cursor()
        cur.execute(f"CREATE DATABASE IF NOT EXISTS `{database}` CHARACTER SET utf8mb4")
        bootstrap.commit()
    finally:
        bootstrap.close()
    return mysql.connector.connect(**config, database=database)


def _execute_file(cursor, name):
    for statement in _statements(SQL_DIR / name):
        cursor.execute(statement)
        if cursor.with_rows:
            cursor.fetchall()


def run():
    raw = _rows(PROCESSED / "cleaned_transactions.csv")
    expected_purchase_invoices = len({row["InvoiceNo"] for row in raw
                                      if row["TransactionType"] == "PURCHASE"})
    rfm = _rows(PROCESSED / "customer_rfm.csv")
    segments = {row["CustomerID"]: row for row in _rows(PROCESSED / "customer_segments.csv")}
    if len(rfm) != len(segments) or any(row["CustomerID"] not in segments for row in rfm):
        raise RuntimeError("Python RFM and segment exports do not have the same customer keys.")

    con = connect()
    cur = con.cursor()
    try:
        _execute_file(cur, "create_tables.sql")
        cur.execute("SET FOREIGN_KEY_CHECKS=0")
        for table in ("transactions", "customers", "products", "python_customer_rfm", "mysql_customer_rfm"):
            cur.execute(f"TRUNCATE TABLE {table}")
        cur.execute("SET FOREIGN_KEY_CHECKS=1")

        customer_country = {}
        product_desc = {}
        txn_values = []
        for row in raw:
            cid, stock = int(row["CustomerID"]), row["StockCode"]
            dt = datetime.strptime(row["InvoiceDate"], "%Y-%m-%d %H:%M:%S")
            prev = customer_country.get(cid)
            if prev is None or (dt, int(row["LineID"])) > prev[0]:
                customer_country[cid] = ((dt, int(row["LineID"])), row["Country"])
            if row["Description"] and (stock not in product_desc or row["Description"] < product_desc[stock]):
                product_desc[stock] = row["Description"]
            txn_values.append((int(row["LineID"]), row["InvoiceNo"], stock, cid,
                               int(row["Quantity"]), dt, Decimal(row["UnitPrice"]),
                               Decimal(row["LineTotal"]), row["TransactionType"]))

        cur.executemany("INSERT INTO customers(customer_id,country) VALUES(%s,%s)",
                        [(cid, value[1]) for cid, value in customer_country.items()])
        cur.executemany("INSERT INTO products(stock_code,description) VALUES(%s,%s)",
                        list(product_desc.items()))
        cur.executemany("INSERT INTO transactions(line_id,invoice_no,stock_code,customer_id,quantity,invoice_date,unit_price,line_total,transaction_type) VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s)", txn_values)

        expected = []
        for row in rfm:
            score = segments[row["CustomerID"]]
            expected.append((int(row["CustomerID"]), row["LastPurchaseDate"], int(row["Recency"]),
                int(row["Frequency"]), Decimal(row["GrossSales"]), Decimal(row["RefundAmount"]),
                Decimal(row["Monetary"]), int(row["R_Score"]), int(row["F_Score"]),
                int(row["M_Score"]), row["RFM_Score"], int(row["FM_Score"]), score["Segment"]))
        cur.executemany("INSERT INTO python_customer_rfm VALUES(" + ",".join(["%s"]*13) + ")", expected)
        con.commit()

        _execute_file(cur, "rfm_analysis.sql")
        con.commit()
        cur.execute("""SELECT COUNT(*), COUNT(DISTINCT CASE WHEN transaction_type='PURCHASE' THEN invoice_no END),
                              (SELECT COUNT(*) FROM python_customer_rfm),
                              (SELECT COUNT(*) FROM mysql_customer_rfm) FROM transactions""")
        transaction_rows, purchase_invoices, py_customers, sql_customers = cur.fetchone()
        cur.execute("""SELECT COUNT(*) FROM python_customer_rfm p JOIN mysql_customer_rfm m USING(customer_id)
          WHERE p.last_purchase_date<>m.last_purchase_date OR p.recency<>m.recency OR p.frequency<>m.frequency
          OR p.gross_sales<>m.gross_sales OR p.refund_amount<>m.refund_amount OR p.monetary<>m.monetary
          OR p.r_score<>m.r_score OR p.f_score<>m.f_score OR p.m_score<>m.m_score
          OR p.rfm_score<>m.rfm_score OR p.fm_score<>m.fm_score OR p.segment<>m.segment""")
        mismatches = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM python_customer_rfm p LEFT JOIN mysql_customer_rfm m USING(customer_id) WHERE m.customer_id IS NULL")
        only_python = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM mysql_customer_rfm m LEFT JOIN python_customer_rfm p USING(customer_id) WHERE p.customer_id IS NULL")
        only_mysql = cur.fetchone()[0]
        cur.execute("SELECT segment,COUNT(*) FROM mysql_customer_rfm GROUP BY segment ORDER BY segment")
        distribution = cur.fetchall()
        cur.execute("SELECT COUNT(*) FROM transactions")
        loaded_rows = cur.fetchone()[0]
        report = {"transaction_rows": loaded_rows, "distinct_purchase_invoices": purchase_invoices,
                  "python_customers": py_customers, "mysql_customers": sql_customers,
                  "mismatched_customers": mismatches, "only_in_python": only_python,
                  "only_in_mysql": only_mysql, "mysql_segment_counts": distribution}
        print(report)
        if loaded_rows != len(raw):
            raise RuntimeError(f"Loaded {loaded_rows} transaction rows; expected {len(raw)}.")
        if purchase_invoices != expected_purchase_invoices:
            raise RuntimeError(f"MySQL found {purchase_invoices} distinct purchase invoices; "
                               f"expected {expected_purchase_invoices}.")
        if py_customers != 400 or sql_customers != 400 or mismatches or only_python or only_mysql or len(distribution) != 8:
            raise RuntimeError("MySQL reconciliation did not meet 400 customers / 8 segments / zero differences.")
        _execute_file(cur, "analysis_queries.sql")
        con.commit()
        return report
    finally:
        cur.close()
        con.close()


if __name__ == "__main__":
    try:
        run()
    except Exception as error:
        print(f"MySQL integration FAILED or NOT RUN: {error}", file=sys.stderr)
        sys.exit(1)
