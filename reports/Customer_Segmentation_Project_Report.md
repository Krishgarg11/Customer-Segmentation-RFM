# Customer Segmentation Using RFM Analysis

**B.Tech Mini Project Report**

| | |
|---|---|
| Student Name | Krish Garg |
| Roll Number | 2500320100637 |
| Branch / Section | B.Tech Computer Science and Engineering (CSE 21) |
| Institution | ABES Engineering College, Ghaziabad |
| Academic Year | 2026 |
| GitHub Repository | [https://github.com/Krishgarg11/Customer-Segmentation-RFM.git](https://github.com/Krishgarg11/Customer-Segmentation-RFM.git) |

> **Important note on data.** All numerical results in this report come from a **SYNTHETIC sample dataset** (`dataset/sample_online_retail.csv`) that was generated with the project's own script (`src/generate_sample_data.py`). It is **not** the real UCI Online Retail dataset. The results demonstrate the method; they are **not** findings about real customers. The pipeline is designed to be re-run unchanged on the real UCI file.
>
> **Verification status.** The Python pipeline was executed and **20/20 unit tests pass**. The MySQL 8 implementation was **live-verified on a Windows PC** (400/400 customers matched, 8 segments, 0 mismatches, net revenue 1,954,971.01). The Oracle SQL scripts were written but **not executed on a live Oracle instance**. The interactive dashboard was built and verified as a **Streamlit** application with real screenshots; **no native Power BI `.pbix` file was built**, only Power BI guides.


---


## Table of Contents
1. Abstract · 2. Introduction · 3. Problem Statement · 4. Objectives · 5. Existing and Proposed System · 6. Technologies Used · 7. Dataset Description · 8. System Architecture · 9. Data Preprocessing · 10. Exploratory Data Analysis · 11. RFM Methodology · 12. Customer Segmentation · 13. Python Implementation · 14. Database Implementation (MySQL 8 and Oracle SQL) · 15. Interactive Dashboard (Streamlit and Power BI) · 16. Testing and Validation · 17. Results · 18. Business Insights · 19. Limitations · 20. Future Scope · 21. Conclusion · 22. References · Appendix


---


## 1. Abstract
Retailers hold large volumes of transaction data but often treat all customers alike. This project applies **RFM (Recency, Frequency, Monetary) analysis** to segment customers into eight business-meaningful groups. A Python pipeline cleans transaction data, computes RFM metrics, scores customers with quintiles (NTILE(5)), assigns segments by explicit rules and exports results. The same logic is re-implemented independently in **MySQL 8**, where a live run on Windows reconciled all 400 customers with the Python results with zero mismatches; an equivalent Oracle SQL version is provided but was not executed on Oracle. Results are presented in a three-page interactive **Streamlit** dashboard (verified, with screenshots), and Power BI build guides are supplied although no `.pbix` file was built. On the synthetic sample of 400 customers (11,855 cleaned transaction lines, net revenue 1,954,971.01), all eight segments were populated; the Champions segment (15.25% of customers) contributed 46.13% of revenue. All 20 automated tests pass, and an independent manual re-computation matches all 400 customers.

## 2. Introduction
RFM analysis is a long-established marketing technique that describes a customer using three behavioural measures: how recently they bought, how often they buy and how much they spend (Hughes, 1994; Chen, Sain and Guo, 2012). Because the inputs are available in any transaction log, RFM is a practical starting point for customer analytics. This project builds an end-to-end, reproducible implementation across Python (pandas), SQL (MySQL 8, with an Oracle SQL version) and an interactive dashboard (Streamlit, with Power BI guides).

## 3. Problem Statement
Mass marketing treats high-value, at-risk and inactive customers in the same way, wasting budget and missing retention opportunities. The problem addressed is: *given raw online-retail transactions, identify distinct customer groups from purchase behaviour, quantify each group's size and revenue contribution, and present the results so that targeted actions can be chosen.*

## 4. Objectives
1. Clean raw transactions with a documented, auditable set of rules.
2. Compute Recency, Frequency and Monetary values per customer, with refunds handled explicitly.
3. Score customers 1-5 on each metric and assign them to eight segments.
4. Re-implement the logic in SQL (MySQL 8, plus Oracle SQL scripts) so that Python and SQL results can be reconciled.
5. Build an interactive three-page dashboard with Country and Segment filtering, and document how to build the equivalent in Power BI.
6. Validate the implementation with automated tests, independent manual checks and a live database run.
7. Translate the results into business recommendations (using clearly labelled synthetic results).

## 5. Existing and Proposed System

| Aspect | Existing approach | Proposed system |
|---|---|---|
| Customer treatment | Same offers for everyone / simple total-sales ranking | Eight behavioural segments |
| Data preparation | Manual spreadsheet filtering | Scripted cleaning with an audit log (`data_quality_report.csv`) |
| Refunds | Often ignored | Kept as `REFUND` lines; reduce Monetary, excluded from Recency/Frequency |
| Reproducibility | Hard to repeat | Deterministic scoring (tie-break by CustomerID) |
| Cross-checking | None | Python vs MySQL 8 (live-verified, 0 mismatches); independent manual check; Oracle SQL version provided |
| Reporting | Static tables | Figures plus an interactive Streamlit dashboard with filters; Power BI guides |

## 6. Technologies Used

| Technology | Use in this project |
|---|---|
| Python 3 (3.12.3 in the packaging environment) | Pipeline, tests |
| pandas, NumPy | Data handling and scoring |
| matplotlib, seaborn | Eight EDA figures |
| openpyxl | Reading the UCI `.xlsx` file |
| unittest (standard library; `pytest` is also listed in `requirements.txt`) | Test suite (20 tests) |
| MySQL 8 and `mysql-connector-python` | Schema, loading, independent NTILE scoring and reconciliation (`sql/mysql/`, `src/mysql_automation.py`) |
| Oracle SQL (12c or later, uses `FETCH FIRST`) and SQL*Loader | Star schema, NTILE scoring, views, analysis queries (`sql/`); not executed |
| Streamlit and Plotly | Interactive three-page dashboard (`powerbi/dashboard_app/`) |
| Power BI Desktop (Windows), Power Query (M), DAX | Build guides in `powerbi/`; no `.pbix` built |
| Jupyter notebook | `notebooks/01_rfm_analysis.ipynb` (stores no outputs) |

**Hardware and software requirements (recommended, not measured):** a PC with at least 8 GB RAM and a multi-core CPU. Software: Python 3.10+ with the packages in `requirements.txt`, a MySQL 8 server for the database step, and a modern web browser for the dashboard. Oracle Database 12c+ and Power BI Desktop (Windows only) are needed only to run the Oracle scripts or build the optional Power BI file.

## 7. Dataset Description
> **Synthetic dataset disclaimer.** The dataset used in this report is a **synthetic sample** generated by the project's own seeded script. It is **not** real retail data and **not** the UCI Online Retail file. All figures, tables and charts in this report describe this synthetic sample and are illustrative only.

The intended real-world source is the public **UCI Online Retail** dataset (UK-based online gift retailer, 1 Dec 2010 - 9 Dec 2011, about 541,909 rows; https://archive.ics.uci.edu/dataset/352/online+retail). The **synthetic dataset follows the same schema** (`src/generate_sample_data.py`, seeded) and deliberately includes dirty records (missing IDs, duplicates, invalid prices, cancellations) so that every cleaning rule is exercised.

| Property | Synthetic sample |
|---|---|
| Raw rows | 12,140 |
| Cleaned lines | 11,855 (11,823 purchases, 32 refunds) |
| Distinct purchase invoices | 2,776 |
| Unique customers scored | 400 |
| Products (stock codes) | 60 |
| Countries | 3 (United Kingdom, France, Germany) |
| Cleaned date range | 2010-12-08 to 2011-12-09 |
| Snapshot date | 2011-12-10 |

Column-level descriptions, including the MySQL 8 and Oracle schemas, are in `reports/data_dictionary.md`.

## 8. System Architecture
![System architecture](../diagrams/system_architecture.png)

The system is a one-directional pipeline: the data source feeds the Python modules, which write five CSV files to `dataset/processed/`. These files are the interface to the other components. MySQL 8 (live-verified) and the Streamlit dashboard (verified) consume them directly; the Oracle SQL scripts (not executed) and the Power BI guides (no `.pbix`) are provided as additional implementations. Solid boxes were run; dashed boxes were not executed or built.

![Data flow diagram, Level 0 and Level 1](../diagrams/data_flow_diagram.png)

## 9. Data Preprocessing
`src/cleaning.py` applies seven rules in order and logs the effect of each step.

| Step | Rows affected | Rows remaining | Decision |
|---|---:|---:|---|
| Raw rows loaded | 12,140 | 12,140 | Start |
| Unparseable date / non-numeric quantity or price | 0 | 12,140 | Drop |
| Missing CustomerID | 145 | 11,995 | Drop (cannot be attributed) |
| Duplicate rows | 80 | 11,915 | Drop, keep first |
| Non-product stock codes | 30 | 11,885 | Drop (postage, fees, manual) |
| UnitPrice <= 0 | 15 | 11,870 | Drop |
| Cancelled invoice with quantity >= 0 | 5 | 11,865 | Drop (inconsistent) |
| Non-cancelled invoice with quantity <= 0 | 10 | 11,855 | Drop (stock adjustments) |

Remaining lines are classified as `PURCHASE` (11,823) or `REFUND` (32); `LineTotal = Quantity x UnitPrice`. The step-by-step log is saved as `dataset/processed/data_quality_report.csv`.

## 10. Exploratory Data Analysis
`src/eda.py` produces eight figures in `reports/figures/` (reused here without regeneration). Observations are from the synthetic data.

| Figure | Content |
|---|---|
| `01_segment_customer_count.png` | Customers per segment |
| `02_segment_revenue.png` | Net revenue per segment |
| `03_revenue_share_donut.png` | Revenue contribution by segment |
| `04_rfm_distributions.png` | Recency, Frequency, Monetary histograms (Frequency and Monetary clipped at p99) |
| `05_monthly_revenue_trend.png` | Monthly net revenue |
| `06_rfm_heatmap.png` | Average Monetary by R and F score |
| `07_top10_customers.png` | Top 10 customers by net monetary value |
| `08_monetary_by_segment_boxplot.png` | Monetary spread per segment (symlog scale) |

![Revenue contribution by segment (donut chart)](figures/03_revenue_share_donut.png)
![Monthly net revenue trend](figures/05_monthly_revenue_trend.png)
![Recency, Frequency and Monetary distributions](figures/04_rfm_distributions.png)

Key descriptive statistics (400 customers, computed from `customer_rfm.csv`):

| Statistic | Recency (days) | Frequency (orders) | Monetary |
|---|---:|---:|---:|
| Mean | 109.2 | 6.9 | 4,887.43 |
| Median | 70.5 | 3 | 1,436.76 |
| Maximum | 356 | 30 | 30,685.96 |

Mean Monetary is more than three times the median, i.e. spending is strongly right-skewed. Of 400 customers, 87 bought only once and 32 have at least one refund. Monthly net revenue was highest in Jan-Mar 2011 (about 254,000-262,000) and fell to 87,199 in Nov 2011; Dec 2011 (21,359) is a partial month because data ends on 9 Dec. This pattern is a property of the synthetic generator.

## 11. RFM Methodology
![RFM workflow](../diagrams/rfm_workflow.png)

| Metric | Definition |
|---|---|
| Recency | Snapshot date (last purchase date in data + 1 day) minus the customer's last purchase date, in days |
| Frequency | Number of distinct `PURCHASE` invoices |
| Monetary | Sum of `LineTotal` over purchases and refunds (net of refunds) |

Each metric is converted to a 1-5 score using `NTILE(5)` with `CustomerID` as a deterministic tie-breaker (recent = 5 for Recency; larger = 5 for Frequency and Monetary). `RFM_Score` joins the three digits (e.g. `555`), and `FM = FLOOR((F + M) / 2)` is used in segment rules. Details, including tie handling, are in `reports/methodology.md`.

## 12. Customer Segmentation
Rules are evaluated top-down; the first match wins.

| Segment | Rule |
|---|---|
| Champions | R >= 4 and FM >= 4 |
| Cannot Lose Them | R = 1 and FM >= 4 |
| New Customers | R >= 4 and Frequency = 1 |
| Loyal Customers | R >= 3 and FM >= 3 |
| Potential Loyalists | R >= 3 and FM <= 2 |
| At Risk | R <= 2 and FM >= 3 |
| Hibernating | R <= 2 and FM = 2 |
| Lost Customers | R <= 2 and FM <= 1 |

Validation requires one segment per customer and at least four populated segments. Because ties are broken by `CustomerID`, single-order customers can receive different F scores, so the New Customers rule uses the raw frequency instead of `F_Score`.

## 13. Python Implementation

| Module (`src/`) | Responsibility |
|---|---|
| `config.py` | Paths, constants, segment order, non-product stock codes |
| `data_loader.py` | Reads `.xlsx`/`.csv`, validates required columns |
| `cleaning.py` | Seven cleaning rules and audit log |
| `rfm.py` | RFM metrics; `ntile_scores()` reproduces Oracle's NTILE |
| `segmentation.py` | Rules, validation, segment summary, generated insights |
| `eda.py` | Eight figures |
| `pipeline.py` | Orchestration and CSV/report output |
| `mysql_automation.py` | MySQL 8 setup, loading, independent SQL scoring and reconciliation (Section 14) |
| `generate_sample_data.py`, `download_dataset.py` | Synthetic data generator; UCI downloader (downloader not run, no network) |

Run: `python -m src.pipeline` (real file in `dataset/`), `python -m src.pipeline --sample` (synthetic file) or `--input path`. Outputs: five CSVs in `dataset/processed/`, figures in `reports/figures/` and `reports/business_insights.md`.

## 14. Database Implementation (MySQL 8 and Oracle SQL)
The RFM logic was re-implemented in SQL twice: for **MySQL 8**, which was executed and verified, and for **Oracle**, which was written but not executed.

### 14.1 MySQL 8: live-verified
> **Status: PASS.** `python -m src.mysql_automation` and direct MySQL SQL verification were executed successfully on the author's Windows PC against MySQL 8 (`reports/mysql_testing_report.md`).

The scripts are in `sql/mysql/` (`create_tables.sql`, `rfm_analysis.sql`, `analysis_queries.sql`). The automation creates the database and schema (InnoDB tables `customers`, `products`, `transactions`, `python_customer_rfm`, `mysql_customer_rfm`), loads the cleaned transactions and the Python results, computes RFM **independently in SQL** (`NTILE(5) OVER (ORDER BY ..., customer_id)` and a segment `CASE` expression) and then compares every customer. The run fails on any missing customer, value mismatch, wrong row count or a segment count other than eight. The password is read only from the `MYSQL_PASSWORD` environment variable.

| Check | MySQL 8 result | Expected | Status |
|---|---:|---:|---|
| Transaction rows (line items) | 11,855 | 11,855 | PASS |
| Distinct purchase invoices | 2,776 | 2,776 | PASS |
| Python customers / MySQL customers | 400 / 400 | 400 / 400 | PASS |
| Populated segments | 8 | 8 | PASS |
| Net revenue | 1,954,971.01 | 1,954,971.01 | PASS |
| Mismatched customer records | 0 | 0 | PASS |
| Customers only in Python / only in MySQL | 0 / 0 | 0 / 0 | PASS |

The live run was performed on the author's own machine; the packaging environment has no MySQL server and the run was not repeated there.

### 14.2 Oracle SQL: written, not executed
> **Status: written, statically checked and logic-checked in SQLite only. Not executed on a live Oracle instance.** Python-to-Oracle agreement is therefore **not verified**.

![ER diagram (Oracle schema design)](../diagrams/er_diagram.png)

Execution order (`sql/EXECUTION.md`, `sql/run_all.sql`):

| Step | Script | Purpose |
|---|---|---|
| 1 | `create_tables.sql` | Tables, keys, constraints, indexes |
| 2 | `load_cleaned_transactions.ctl` (SQL*Loader) | Load cleaned CSV into staging |
| 3 | `load_data.sql` | Staging to CUSTOMERS, PRODUCTS, TRANSACTIONS |
| 4 | `rfm_analysis.sql` | Snapshot date, metrics, `NTILE(5)`, segment `CASE`, acceptance checks |
| 5 | `create_views.sql` | Five views for reporting |
| 6 | `load_python_segments.ctl` | Load Python results for reconciliation |
| 7 | `analysis_queries.sql` | Twelve queries (GROUP BY, HAVING, subqueries, joins, RANK/DENSE_RANK, NTILE recheck, monthly trend, reconciliation Q12) |

Q12 is expected to return 0, 0, 0 when Oracle and Python agree; this has not been run on Oracle. The ER diagram above shows the Oracle schema design; the MySQL 8 schema has the same customers, products and transactions tables (lower-case names) plus the `python_customer_rfm` and `mysql_customer_rfm` comparison tables.

## 15. Interactive Dashboard (Streamlit and Power BI)

### 15.1 Streamlit dashboard: built and verified
> **Status: runs locally; verified against the processed CSVs; real screenshots included.** It is an interactive Python dashboard, **not** a native Power BI `.pbix` file.

The dashboard is in `powerbi/dashboard_app/` (`python -m streamlit run powerbi/dashboard_app/app.py`, or `run_dashboard.bat` on Windows). It reads `dataset/processed/*.csv` and offers Country and Segment filters.

| Page | Content |
|---|---|
| 1. Executive Overview | KPI cards (Total Customers 400, Net Revenue 1,954,971.01, Transactions 2,776, Average Customer Value 4,887.43); monthly net revenue trend; customer distribution by segment; net revenue by segment; country-wise net revenue |
| 2. Customer Segmentation | Eight segment cards; customer count and net revenue by segment; revenue contribution %; segment treemap; segment summary table |
| 3. RFM Analysis | Recency, Frequency and Monetary bucket distributions; Top 10 customers by monetary value; average R/F/M scores by segment |

The following screenshots were captured from the running dashboard on the author's Windows PC and cropped to the dashboard area (browser tabs and taskbar removed). They show the synthetic sample.

![Executive Overview, KPI cards and monthly net revenue trend](../screenshots/dashboard/01_executive_overview_kpis_trend.png)

![Executive Overview, net revenue by segment and by country](../screenshots/dashboard/02_executive_overview_revenue_country.png)

![Customer Segmentation, segment cards, customer count and net revenue](../screenshots/dashboard/03_customer_segmentation_top.png)

![Customer Segmentation, revenue contribution, treemap and summary table](../screenshots/dashboard/04_customer_segmentation_revenue_table.png)

![RFM Analysis, Recency, Frequency and Monetary distributions](../screenshots/dashboard/06_rfm_analysis_distributions.png)

![RFM Analysis, Top 10 customers and average R/F/M scores by segment](../screenshots/dashboard/07_rfm_analysis_heatmap_customers.png)

### 15.2 Power BI: guides only, no `.pbix`
> **Status: fully specified in `powerbi/dashboard_guide.md`, `dax_measures.md` and `data_model.md`. The `.pbix` file has not been created, and no Power BI Desktop screenshots exist.** The screenshots above are Streamlit screenshots, not Power BI.

The guides describe a star schema with `Fact_Transactions`, `Dim_Customer`, `Dim_Segment` and `Dim_Date`, three report pages equivalent to the Streamlit pages, synced Country and Segment slicers, a date drill-down hierarchy and drill-through to the RFM page. Power BI would reuse Python's scores and segments rather than recompute them. The values a finished Power BI report must show (400 customers, 1,954,971.01 revenue, 2,776 transactions, 4,887.43 average customer value) are listed in `powerbi/expected_values.txt`, generated and reconciled with `segment_summary.csv` by `powerbi/verify_expected_values.py`. The DAX was written against the verified column names but has not been executed in Power BI Desktop.

## 16. Testing and Validation
Evidence is kept in `reports/testing_report.md`, `reports/mysql_testing_report.md`, `reports/test_run_output.txt` and `reports/manual_verification_output.txt`.

| Check | Result |
|---|---|
| Automated tests (`python -m unittest discover -s tests -v`) | **20/20 pass** (16 pipeline/SQL-logic tests + 4 offline MySQL Phase 7 tests) |
| Cleaning (missing IDs, duplicates, invalid price/quantity, cancellations) | Pass |
| RFM (single-order customer, refunds, snapshot date, ties, uneven NTILE sizes) | Pass |
| Segmentation (every R/F/M combination maps to exactly one segment; empty segments stay visible; fewer than 4 segments rejected) | Pass |
| End-to-end on sample (one segment per customer, >= 4 segments, revenue reconciles) | Pass |
| MySQL script structure, statement parsing and Python reference counts (offline tests) | Pass |
| SQL window logic vs Python (run in **SQLite**) | Pass |
| Oracle script constructs (static text check only) | Pass |
| Manual verification, 20 sampled customers (5 single-order, 5 with refunds, 10 others) | 20/20 match |
| Independent re-computation of all customers | 400/400 match |
| **Live MySQL 8 reconciliation (Windows)** | **PASS**: 400/400 customers, 8 segments, 0 mismatches, net revenue 1,954,971.01 |
| Python vs Oracle result agreement | **Not verified** (Oracle scripts not executed) |
| Streamlit dashboard | Runs; headline values match; 7 screenshots |
| Power BI dashboard values vs Python | **Not applicable** (no `.pbix` built) |

The unit tests, manual verification and live MySQL run all use the same synthetic data, so they confirm implementation consistency rather than real-world validity.

## 17. Results
Segment results (**synthetic data**; identical to `segment_summary.csv`):

| Segment | Customers | % Customers | Revenue | % Revenue | Avg Recency (days) | Avg Frequency | Avg Monetary |
|---|---:|---:|---:|---:|---:|---:|---:|
| Champions | 61 | 15.25 | 901,842.29 | 46.13 | 18.3 | 17.36 | 14,784.30 |
| Loyal Customers | 80 | 20.00 | 271,693.28 | 13.90 | 57.0 | 6.26 | 3,396.17 |
| Potential Loyalists | 38 | 9.50 | 31,088.04 | 1.59 | 69.3 | 2.21 | 818.11 |
| New Customers | 61 | 15.25 | 21,941.57 | 1.12 | 15.8 | 1.00 | 359.70 |
| At Risk | 50 | 12.50 | 296,914.85 | 15.19 | 181.3 | 8.96 | 5,938.30 |
| Cannot Lose Them | 28 | 7.00 | 385,166.37 | 19.70 | 236.9 | 16.79 | 13,755.94 |
| Hibernating | 43 | 10.75 | 33,541.02 | 1.72 | 210.7 | 2.35 | 780.02 |
| Lost Customers | 39 | 9.75 | 12,783.59 | 0.65 | 247.1 | 1.33 | 327.78 |
| **Total** | **400** | **100** | **1,954,971.01** | **100** | | | |

Headline figures: 400 customers; net revenue 1,954,971.01 (gross purchases 1,957,440.75 less refunds 2,469.74); 2,776 purchase invoices; average customer value 4,887.43; average purchase value per invoice 705.13 (gross purchases / invoices).

Country-wise results:

| Country | Customers | Net revenue | % of revenue | Avg revenue per customer | Avg Frequency | Avg Recency (days) |
|---|---:|---:|---:|---:|---:|---:|
| United Kingdom | 319 | 1,593,466.70 | 81.51 | 4,995.19 | 7.03 | 107.9 |
| France | 41 | 240,329.58 | 12.29 | 5,861.70 | 8.05 | 103.1 |
| Germany | 40 | 121,174.73 | 6.20 | 3,029.37 | 5.08 | 126.1 |

Top 10 customers by net Monetary: 13353 (30,685.96, Cannot Lose Them), 15108 (30,251.51, Champions), 12508 (28,475.92), 14813 (28,270.78, Cannot Lose Them), 12928 (27,887.97), 17204 (27,701.35), 13584 (26,972.22, Cannot Lose Them), 12498 (25,842.39), 17656 (25,763.01), 13722 (25,731.86); the remaining customers in this list are Champions.

## 18. Business Insights
**All findings in this section are SYNTHETIC DATA results and illustrate how the analysis would be read; they must be re-derived on real data before any decision is taken.**

**Segment distribution.** Customers are spread fairly evenly: Loyal Customers is the largest segment (20.00%), then Champions and New Customers (15.25% each); Cannot Lose Them is the smallest (7.00%).

**Revenue contribution.** Revenue is concentrated. Champions provide 46.13% of revenue from 15.25% of customers; the top 20% of customers by Monetary provide 69.2% of revenue and the top 10 alone 14.2%. Champions and Loyal Customers together hold 141 customers (35.25%) and 60.03% of revenue. New, Hibernating and Lost customers together are 143 customers (35.75%) but only 3.49% of revenue.

**High-value customer identification.** Seven of the top 10 customers are Champions and three are Cannot Lose Them. A Champion averages 14,784.30 against 359.70 for a New Customer, a ratio of roughly 41 to 1.

**At-risk customer analysis.** At Risk (50 customers, average recency 181.3 days, minimum 146) and Cannot Lose Them (28 customers, average recency 236.9 days, minimum 207) together hold 78 customers and 682,081.22 revenue, i.e. 34.89% of total revenue. Cannot Lose Them averages 16.79 orders and 13,755.94 per customer, similar to Champions in value but inactive for about 8 months. By country, 19.1% of UK, 22.0% of French and 20.0% of German customers are in these two segments.

**Country-wise performance.** The UK is the largest market (81.51% of revenue, 319 customers). French customers have the highest average value (5,861.70) and frequency (8.05) among the three countries; German customers have the lowest value (3,029.37) and the longest average recency (126.1 days). Champions are 16.3% of UK customers, 17.1% of French and only 5.0% of German customers (2 of 40). Country sample sizes for France and Germany are small (41 and 40 customers).

**Recommendations (conditional on confirming the pattern in real data).**

| Segment / area | Suggested action |
|---|---|
| Champions | Reward and retain: early access, loyalty benefits, referral requests |
| Cannot Lose Them, At Risk | Highest-priority win-back: personalised outreach, tailored offers, feedback survey; they hold about one third of revenue |
| Loyal Customers | Cross-sell and upsell to move them towards Champions |
| New Customers | Onboarding sequence to prompt a second purchase |
| Potential Loyalists | Reminders and bundles to raise order frequency |
| Hibernating, Lost | Low-cost automated reactivation only |
| Germany | Investigate why value and Champion share are low before investing |

## 19. Limitations
- **Data is synthetic**; results cannot be generalised and the real UCI dataset has not been processed.
- **Oracle scripts have not been run on Oracle**; Python-Oracle parity is unverified (SQLite cross-check only). Only MySQL 8 was live-verified, and that run was performed once on the author's Windows PC.
- **The Power BI `.pbix` has not been created**; DAX and layout are untested in Power BI Desktop. The delivered dashboard is a Streamlit application.
- Quintile scores are relative to this customer base; segment thresholds are a design choice and were not tuned or validated against business outcomes.
- Single-snapshot analysis: no churn prediction, customer lifetime value or seasonality modelling.
- No currency field; revenue is shown without a currency label (the original UCI data is in GBP).
- Tie-breaking by `CustomerID` is arbitrary for equal values (documented, but it can split customers with identical behaviour across score buckets).
- Rows with missing `CustomerID` (145 in the sample) are discarded, which understates total sales.

## 20. Future Scope
- Run the pipeline on the real UCI dataset and report genuine findings.
- Execute the Oracle scripts on an Oracle instance and confirm that reconciliation query Q12 returns 0, 0, 0.
- Build the native Power BI dashboard from the guides and compare its values with `expected_values.txt`; add Power BI screenshots.
- Compare rule-based segments with K-Means clustering on scaled RFM values.
- Add customer lifetime value, churn prediction and product-affinity (market-basket) analysis.
- Schedule data refresh and automate the pipeline; connect the dashboard directly to MySQL.
- Test alternative score cut-offs and run campaign experiments to measure segment response.

## 21. Conclusion
The project delivers a complete, documented RFM segmentation workflow: an auditable cleaning step, deterministic quintile scoring, eight rule-based segments, an independent MySQL 8 re-implementation that was live-verified against Python for all 400 customers, an Oracle SQL version, and an interactive Streamlit dashboard with screenshots. On the synthetic sample, all 400 customers receive exactly one segment, all eight segments are populated, and a small group of customers (Champions) accounts for nearly half of net revenue. Twenty automated tests, an independent re-computation of all 400 customers and the live MySQL 8 reconciliation (0 mismatches) confirm the implementation. Remaining work is environment-dependent: executing the Oracle scripts, building a native Power BI file and re-running everything on the real dataset.

## 22. References
1. Hughes, A. M. (1994). *Strategic Database Marketing*. Probus Publishing, Chicago.
2. Chen, D., Sain, S. L. and Guo, K. (2012). Data mining for the online retail industry: A case study of RFM model-based customer segmentation using data mining. *Journal of Database Marketing & Customer Strategy Management*, 19(3), 197-208.
3. Chen, D. (2015). *Online Retail* dataset. UCI Machine Learning Repository. https://archive.ics.uci.edu/dataset/352/online+retail
4. McKinney, W. (2010). Data structures for statistical computing in Python. *Proceedings of the 9th Python in Science Conference*, 56-61.
5. Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering*, 9(3), 90-95.
6. Oracle Corporation. *Oracle Database SQL Language Reference* (NTILE and analytic functions). Oracle Documentation.
7. Oracle Corporation. *MySQL 8.0 Reference Manual* (window functions, NTILE). MySQL Documentation. https://dev.mysql.com/doc/refman/8.0/en/
8. Streamlit Inc. *Streamlit documentation*. https://docs.streamlit.io
9. Plotly Technologies Inc. *Plotly Python graphing library*. https://plotly.com/python/
10. Microsoft. *Power BI Desktop and DAX documentation*. Microsoft Learn.

## Appendix: Project files used in this report
`src/*.py` (including `mysql_automation.py`), `sql/mysql/*.sql`, `sql/*.sql`, `sql/*.ctl`, `tests/*.py`, `dataset/processed/*.csv`, `reports/testing_report.md`, `reports/mysql_testing_report.md`, `reports/business_insights.md`, `reports/figures/*.png`, `powerbi/dashboard_app/*`, `powerbi/*.md`, `screenshots/dashboard/*.png`, `diagrams/*.png`, `reports/data_dictionary.md`, `reports/methodology.md`.

**Reproducing the results.**

```text
python -m pip install -r requirements.txt
python -m src.pipeline --sample
python -m unittest discover -s tests -v
python -m src.mysql_automation          # needs MYSQL_* environment variables
python -m streamlit run powerbi/dashboard_app/app.py
```
