# Testing Report

**Data status:** all packaged outputs use the seeded synthetic sample, not the real UCI Online Retail dataset. Results are illustrative. The cleaned sample has **11,855 transaction rows** and **2,776 distinct purchase invoices**. These are different measures: a transaction row is a line item, while a purchase invoice can contain multiple rows.

## Summary

| Check | Status |
|---|---|
| Python unit tests (`python -m unittest discover -s tests -v`) | **PASS: 20/20** |
| Manual verification: 20 sampled customers / all 400 customers | **PASS: 20/20 and 400/400** |
| **Live MySQL 8 verification (Windows)** | **PASS**: 400/400 customers, 8 segments, 0 mismatches, net revenue 1,954,971.01 |
| Oracle SQL scripts on a live Oracle instance | **Not executed** |
| Streamlit dashboard | Runs locally; 7 cropped screenshots in `screenshots/dashboard/` |
| Power BI `.pbix` | Not built (guides only) |

The offline tests, the live MySQL 8 run and the Oracle status are separate checks and are reported separately below. The detailed live MySQL results are in `reports/mysql_testing_report.md`.

## 1. Python unit tests: 20/20 pass

Command: `python -m unittest discover -s tests -v`

Result: **Ran 20 tests, OK** (`reports/test_run_output.txt`).

| File | Tests | Covers |
|---|---:|---|
| `tests/test_rfm_pipeline.py` | 16 | Cleaning rules, RFM metrics, NTILE behaviour and ties, segment rules, end-to-end sample checks, static Oracle SQL text check, SQLite window-logic cross-check |
| `tests/test_mysql_phase7.py` | 4 | MySQL script structure (independent NTILE and full reconciliation), SQL statement parsing, Python reference of 400 customers / 8 segments, row vs invoice grain |

The SQLite check independently recomputes the SQL window logic against the Python CSV. It is not a MySQL or Oracle execution test, and the MySQL tests above are offline checks of the scripts and reference data rather than a database run.

## 2. Manual verification

`tests/manual_verification.py` recomputes RFM using only the standard library: 20 sampled customers (5 single-order, 5 with refunds, 10 others; seed 7) match 20/20, and all 400 customers match 400/400 (`reports/manual_verification_output.txt`, `reports/manual_verification_20_customers.csv`).

## 3. Live MySQL 8 verification: PASS

`python -m src.mysql_automation` and direct MySQL SQL verification were run successfully on the author's Windows PC against MySQL 8 (full results in `reports/mysql_testing_report.md`).

| Check | MySQL result | Expected | Status |
|---|---:|---:|---|
| Transaction rows (line items) | 11,855 | 11,855 | PASS |
| Distinct purchase invoices | 2,776 | 2,776 | PASS |
| Python customers / MySQL customers | 400 / 400 | 400 / 400 | PASS |
| Populated segments | 8 | 8 | PASS |
| Net revenue | 1,954,971.01 | 1,954,971.01 | PASS |
| Mismatched customer records | 0 | 0 | PASS |
| Customers only in Python / only in MySQL | 0 / 0 | 0 / 0 | PASS |

This run was performed on the author's own machine and reported to the packaging workspace, which has no MySQL server or credentials; it was not re-run in the packaging environment. The MySQL scoring is independent of Python (`NTILE(5)` and the segment `CASE` are re-implemented in `sql/mysql/rfm_analysis.sql`) and is compared customer by customer with the Python results.

## 4. Oracle SQL scripts: not executed

The Oracle scripts in `sql/` (`create_tables.sql`, `load_data.sql`, `rfm_analysis.sql`, `create_views.sql`, `analysis_queries.sql`, `run_all.sql`, two `.ctl` files) were **not executed on a live Oracle instance**. The only checks are the static Oracle SQL text test and the SQLite logic cross-check above; neither validates Oracle execution. Reconciliation query Q12 (expected 0, 0, 0) has therefore not been run on Oracle, and Python-to-Oracle parity is unverified. The equivalent parity check was executed and passed on MySQL 8.

## 5. Dashboard status

The Streamlit dashboard (`powerbi/dashboard_app/`) runs locally and shows the expected headline values (400 customers, 1,954,971.01 net revenue, 2,776 transactions, 4,887.43 average customer value). Seven cropped screenshots are in `screenshots/dashboard/`. No native Power BI `.pbix` or Power BI Desktop execution exists, so DAX measures are untested.

## 6. Other known limitations

- All results use the synthetic sample; the real UCI dataset was not processed.
- Offline tests, manual verification and the live MySQL run all share the same synthetic data, so they confirm implementation consistency, not real-world validity.
