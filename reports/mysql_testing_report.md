# Live MySQL 8 Testing Report

## Execution status

**PASS — live MySQL 8 verification was executed successfully on the user's Windows PC.** The live results below were supplied after running `python -m src.mysql_automation` and direct MySQL SQL verification. The workspace used to prepare this package does not currently have the user's MySQL credentials set, so this report records that completed Windows run rather than claiming a new database connection from this workspace.

Dataset: the project's seeded **synthetic sample**. These results are illustrative and are not real UCI Online Retail findings.

## Live acceptance results

| Check | MySQL result | Expected | Status |
|---|---:|---:|---|
| Transaction rows (line items) | 11,855 | 11,855 | PASS |
| Distinct purchase invoices | 2,776 | 2,776 | PASS |
| Python customers | 400 | 400 | PASS |
| MySQL customers | 400 | 400 | PASS |
| Populated MySQL segments | 8 | 8 | PASS |
| Net revenue | 1,954,971.01 | 1,954,971.01 | PASS |
| Mismatched customer records | 0 | 0 | PASS |
| Customers only in Python | 0 | 0 | PASS |
| Customers only in MySQL | 0 | 0 | PASS |

Transaction rows are line items. Distinct purchase invoices are invoice numbers counted only on purchase rows; they are not the transaction-row count.

## Segment counts and revenue

The live automation reported zero mismatches across customer-level segment and monetary values, with no IDs missing from either side. That full customer-level agreement means the MySQL segment groups reconcile to the Python segment summary below. The values match `dataset/processed/segment_summary.csv`.

| Segment | Customers | Net revenue |
|---|---:|---:|
| At Risk | 50 | 296,914.85 |
| Champions | 61 | 901,842.29 |
| Cannot Lose Them | 28 | 385,166.37 |
| Hibernating | 43 | 33,541.02 |
| Lost Customers | 39 | 12,783.59 |
| Loyal Customers | 80 | 271,693.28 |
| New Customers | 61 | 21,941.57 |
| Potential Loyalists | 38 | 31,088.04 |
| **Total** | **400** | **1,954,971.01** |

## Interpretation

The user-reported live automation completed successfully, and direct MySQL SQL verification confirmed the expected headline counts and net revenue. The zero mismatches and zero missing IDs establish customer-by-customer agreement with the Python results. Segment totals above are cross-checked against the Python segment summary and reconcile to those matched MySQL customer records.

The overall test summary is in `reports/testing_report.md`, which reflects this PASS result. For the final package, `python -m unittest discover -s tests -v` was also rerun successfully: **20 tests passed**. Offline tests and the live Windows MySQL verification are separate checks. Oracle SQL scripts were not executed on a live Oracle instance.
