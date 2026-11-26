# Dataset

**UCI Online Retail** (UK online gift retailer, 01-Dec-2010 to 09-Dec-2011, ~541,909 rows).
Columns: InvoiceNo, StockCode, Description, Quantity, InvoiceDate, UnitPrice, CustomerID, Country.

## Download
1. Automatic: `python -m src.download_dataset`
2. Manual: https://archive.ics.uci.edu/dataset/352/online+retail -> download -> place `Online Retail.xlsx` in this folder.

## Synthetic sample (for development/tests only)
`python -m src.generate_sample_data` creates `sample_online_retail.csv` (seeded, includes injected dirty rows). It is NOT real data; never report its numbers as findings.

## Cleaning decisions (applied in `src/cleaning.py`, logged in `processed/data_quality_report.csv`)
| Issue | Decision |
|---|---|
| Missing CustomerID | Drop - cannot be attributed to a customer |
| Exact duplicates | Drop, keep first |
| Non-product codes (POST, D, M, BANK CHARGES...) | Drop - not merchandise |
| UnitPrice <= 0 | Drop |
| `C` invoices with Quantity < 0, price > 0 | **Keep as REFUND**: reduce Monetary; excluded from Recency/Frequency |
| `C` invoices with Quantity >= 0 | Drop - inconsistent |
| Non-`C` invoices with Quantity <= 0 | Drop - stock adjustments |
| Customers with only refunds | Excluded from RFM |
