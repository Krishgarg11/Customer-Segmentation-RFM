# Methodology

All rules below are taken from the implemented code (`src/cleaning.py`, `src/rfm.py`, `src/segmentation.py`), the MySQL 8 scripts (`sql/mysql/rfm_analysis.sql`, live-verified) and the Oracle scripts (`sql/rfm_analysis.sql`, not executed). Numbers quoted come from the **synthetic sample** and are illustrative only.

## 1. Pipeline overview
Load raw file -> clean with an audit log -> compute RFM metrics and scores -> assign segments -> validate -> export CSVs, figures and insights (`python -m src.pipeline`). See `diagrams/rfm_workflow.png`.

## 2. Data cleaning rules (applied in this order)

| # | Rule | Rows removed (sample) |
|---|---|---:|
| 1 | Unparseable date or non-numeric quantity/price | 0 |
| 2 | Missing `CustomerID` | 145 |
| 3 | Exact duplicates (all columns), first kept | 80 |
| 4 | Non-product stock codes (postage, fees, manual entries) | 30 |
| 5 | `UnitPrice <= 0` | 15 |
| 6 | Cancelled (`C`) invoice with quantity >= 0 | 5 |
| 7 | Non-cancelled invoice with quantity <= 0 | 10 |

Result: 12,140 -> 11,855 lines (11,823 `PURCHASE`, 32 `REFUND`). Cancellation lines are kept as `REFUND` so that Monetary is net of refunds, but they are excluded from Recency and Frequency.

## 3. RFM metrics

| Metric | Definition | Rationale |
|---|---|---|
| Snapshot date | Last purchase date in the data + 1 day (2011-12-10 in the sample) | Fixed reference point; no dependence on the run date. |
| Recency | Snapshot date - customer's last purchase date (days) | Recent buyers are more likely to respond again. |
| Frequency | Distinct `PURCHASE` invoices | Counts orders rather than lines. |
| Monetary | `SUM(LineTotal)` over purchases and refunds | Net value actually retained. |

Customers with refunds but no valid purchase would be excluded (none in the sample).

## 4. Scoring with NTILE(5)
Each metric is ranked and split into five equal-sized groups (`NTILE(5)`):

| Score | Ordering | Meaning of 5 |
|---|---|---|
| R | Recency DESC, CustomerID ASC | Most recent customers |
| F | Frequency ASC, CustomerID ASC | Most frequent |
| M | Monetary ASC, CustomerID ASC | Highest net spend |

- If n is not divisible by 5, the first `n mod 5` buckets receive one extra row (Oracle and MySQL 8 behaviour, reproduced in `ntile_scores()`). With 400 customers each bucket holds exactly 80.
- **Tie handling:** `CustomerID ASC` is always the last sort key so results are deterministic and identical in Python, MySQL 8 and Oracle SQL. Consequence: customers with identical values (e.g. all single-order customers) can fall into different buckets. For this reason the New Customers rule uses raw `Frequency = 1` instead of `F_Score = 1`.
- `RFM_Score` = R, F, M digits concatenated; `FM = FLOOR((F + M) / 2)`.

## 5. Segment rules (first match wins)

| Priority | Segment | Condition | Business meaning |
|---:|---|---|---|
| 1 | Champions | R >= 4 and FM >= 4 | Recent, frequent, high-spending |
| 2 | Cannot Lose Them | R = 1 and FM >= 4 | Previously top customers, now inactive |
| 3 | New Customers | R >= 4 and Frequency = 1 | Recent first-time buyers |
| 4 | Loyal Customers | R >= 3 and FM >= 3 | Regular, good value |
| 5 | Potential Loyalists | R >= 3 and FM <= 2 | Recent, lower value so far |
| 6 | At Risk | R <= 2 and FM >= 3 | Valuable but drifting away |
| 7 | Hibernating | R <= 2 and FM = 2 | Low activity |
| 8 | Lost Customers | R <= 2 and FM <= 1 | Inactive, low value |

The rules cover every R/FM combination; `UNASSIGNED` is rejected by `validate_segments()` (also at least 4 populated segments and no duplicate customer rows). The thresholds are a design choice of this project, not a universal standard.

## 6. Python-SQL parity (MySQL 8 verified, Oracle not executed)

**MySQL 8 (live-verified).** `sql/mysql/rfm_analysis.sql` repeats the same formulas independently of Python: `NTILE(5) OVER (ORDER BY ..., customer_id)` for the three scores, `FLOOR((f_score + m_score) / 2)` for FM, and a `CASE` expression with the same rule order. `python -m src.mysql_automation` loads the Python outputs into `python_customer_rfm`, computes `mysql_customer_rfm` from the transactions and compares every customer. On the author's Windows PC with MySQL 8 this **passed**: 400 customers on each side, 8 populated segments, 0 mismatched records, 0 customers missing from either side, net revenue 1,954,971.01 (`reports/mysql_testing_report.md`).

**Oracle SQL (not executed).** `sql/rfm_analysis.sql` implements the same formulas for Oracle. Query Q12 in `sql/analysis_queries.sql` compares the Oracle result with Python's `customer_segments.csv` and is expected to return 0, 0, 0. **This comparison has not been run on Oracle** (no instance available); the window logic was cross-checked in SQLite only.

## 7. Validation approach
1. 20 automated unit/integration tests (`python -m unittest discover -s tests -v`): 16 pipeline/SQL-logic tests plus 4 offline MySQL Phase 7 tests. All pass.
2. Independent re-computation using only the standard library (`tests/manual_verification.py`): 20 sampled customers (seed 7) and all 400 match.
3. Live MySQL 8 reconciliation of all 400 customers (see section 6).
4. The Streamlit dashboard reads the processed CSVs and shows the expected headline values; Power BI measures are specified to reproduce the same outputs, and `powerbi/verify_expected_values.py` computes the expected dashboard values and reconciles with `segment_summary.csv`. A native Power BI file has not been built, so the DAX is untested.

## 8. Assumptions and limits of the method
- Revenue is net of refunds; no currency field exists in the data.
- Quintile scoring is relative: scores describe rank within this customer base, not absolute behaviour.
- Single snapshot, no time-series or predictive modelling.
