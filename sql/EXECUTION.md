# Oracle execution order (Oracle 12c+; needs FETCH FIRST support)

> These Oracle scripts have not been executed on a live Oracle instance. The MySQL 8 scripts in `sql/mysql/` are the live-verified implementation (see `reports/mysql_testing_report.md`).

From the project root, after `python -m src.pipeline` has produced `dataset/processed/*.csv`:

| # | Command | Purpose |
|---|---|---|
| 1 | `sqlplus USER/PWD@//HOST:1521/SERVICE @sql/create_tables.sql` | tables, PK/FK, checks |
| 2 | `sqlldr userid=USER/PWD@//HOST:1521/SERVICE control=sql/load_cleaned_transactions.ctl` | load cleaned CSV to staging |
| 3 | `@sql/load_data.sql` | staging -> CUSTOMERS, PRODUCTS, TRANSACTIONS |
| 4 | `@sql/rfm_analysis.sql` | NTILE(5) scoring + segments |
| 5 | `@sql/create_views.sql` | views for Power BI |
| 6 | `sqlldr ... control=sql/load_python_segments.ctl` | load Python results for reconciliation |
| 7 | `@sql/analysis_queries.sql` | all analysis + reconciliation (Q12 must return 0, 0, 0) |

SQL Developer alternative to `sqlldr`: right-click the staging table > Import Data.

Identical-logic notes (Python = Oracle): tie-break `customer_id ASC` in every NTILE ORDER BY; snapshot = last purchase date + 1;
Frequency counts PURCHASE invoices only; Monetary = purchases + refunds; same segment rule order.
STATUS: these scripts have NOT been executed against a live Oracle database by the author (none was available).
