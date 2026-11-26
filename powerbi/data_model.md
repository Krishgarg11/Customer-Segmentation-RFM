# Power BI Data Model

Built from the **existing** Phase 1–3 outputs in `dataset/processed/` (no new data is generated).
Verified column names (header rows inspected):

| File | Rows | Columns |
|---|---|---|
| `cleaned_transactions.csv` | 11,855 | LineID, InvoiceNo, StockCode, Description, Quantity, InvoiceDate, UnitPrice, CustomerID, Country, TransactionType (`PURCHASE`/`REFUND`), LineTotal |
| `customer_segments.csv` | 400 | CustomerID, Segment, Recency, Frequency, Monetary, R_Score, F_Score, M_Score, RFM_Score |
| `customer_rfm.csv` | 400 | CustomerID, LastPurchaseDate, Recency, Frequency, GrossSales, RefundAmount, Monetary, R_Score, F_Score, M_Score, RFM_Score, FM_Score |
| `segment_summary.csv` | 8 | Segment, Customers, Revenue, AvgRecency, AvgFrequency, AvgMonetary, PctCustomers, PctRevenue |

> The data currently in the project is the **synthetic sample** (400 customers, 3 countries, Dec-2010 → Dec-2011). The model works unchanged on the real UCI file once `python -m src.pipeline` is re-run.

## Business definitions (inherited from Python – do not redefine in DAX)
- **Revenue / Monetary** = net of refunds: `SUM(LineTotal)` over `PURCHASE` **and** `REFUND` lines (refund lines are negative).
- **Frequency / Transactions** = distinct `PURCHASE` invoices (refunds excluded). Total = 2,776.
- **Recency** = days from last purchase to snapshot date **2011-12-10**. Read from the CSV, never recomputed in DAX.
- **Scores and segments** are read from the CSV (Python = Oracle SQL, reconciled in Phase 3). Power BI must not re-score.

## Star schema

```
                Dim_Date (calc table)            Dim_Segment (calc table)
                   [Date] 1                           [Segment] 1
                        │                                  │
                        *                                  *
               Fact_Transactions *───────1 Dim_Customer *───(Segment)
                 [InvoiceDay]   [CustomerID]  [CustomerID]
                                                  │ Segment
                         Segment_Summary_Python 1───1 Dim_Segment   (reconciliation only)
```

## Tables

| Table | Type | Grain | Source |
|---|---|---|---|
| `Fact_Transactions` | Import | 1 row per invoice line | `cleaned_transactions.csv` + `InvoiceDay` |
| `Dim_Customer` | Import | 1 row per customer (400) | `customer_segments.csv` ⟕ `customer_rfm.csv` ⟕ Country |
| `Dim_Segment` | DAX `DATATABLE` | 1 row per segment (8) | typed in (guarantees all 8 segments + order + colour) |
| `Dim_Date` | DAX calculated | 1 row per day | generated from Fact date range |
| `Segment_Summary_Python` | Import | 1 row per segment | `segment_summary.csv` (parity checks only) |
| `_Measures` | Blank table | – | holds all DAX measures |

## Relationships

| From (many) | To (one) | Cardinality | Filter direction | Active |
|---|---|---|---|---|
| `Fact_Transactions[CustomerID]` | `Dim_Customer[CustomerID]` | Many → One | Single (Dim → Fact) | Yes |
| `Fact_Transactions[InvoiceDay]` | `Dim_Date[Date]` | Many → One | Single | Yes |
| `Dim_Customer[Segment]` | `Dim_Segment[Segment]` | Many → One | Single | Yes |
| `Segment_Summary_Python[Segment]` | `Dim_Segment[Segment]` | One → One | Single (Dim_Segment → Summary) | Yes |

Why this works:
- A **Country** slicer (`Dim_Customer[Country]`) and a **Segment** slicer (`Dim_Segment[Segment]`) both flow down to `Dim_Customer` and on to `Fact_Transactions`, so revenue, customer and RFM visuals all respond.
- Country is stored once per customer (verified: every customer has exactly one country), so it is safe on the customer dimension.
- Keep all filters **single direction**; no bi-directional filters are needed.
- **Dim_Customer is not related to Dim_Date.** RFM metrics are snapshot values as of 2011-12-10, not time-sliced. See "Edit interactions" in `dashboard_guide.md`.

## Column settings

| Table | Column | Setting |
|---|---|---|
| Fact_Transactions | LineTotal, UnitPrice | Decimal, format `#,##0.00` |
| Fact_Transactions | Country, LineID, StockCode, Description | **Hide** (use `Dim_Customer[Country]` for slicing) |
| Fact_Transactions | CustomerID | Whole number; hide in report view; Summarise by: None |
| Dim_Customer | CustomerID | Whole number, Summarise by: None |
| Dim_Customer | Recency, Frequency, Monetary, scores | Summarise by: None (use measures); Monetary `#,##0.00` |
| Dim_Customer | RFM_Score | **Text** (keeps `155`, `555` as labels) |
| Dim_Customer | Recency/Frequency/Monetary Bucket | Sort by the matching `… Sort` column (created in `dax_measures.md`); hide sort columns |
| Dim_Segment | Segment | Sort by `SegmentOrder`; hide `SegmentOrder`; keep `SegmentColor` for conditional formatting |
| Dim_Date | Month Year | Sort by `MonthSort`; Month Name sort by `MonthNo` |
| Dim_Date | – | Table tools → **Mark as date table** → `Date` |

## Hierarchies (for drill-down)

| Table | Hierarchy | Levels |
|---|---|---|
| Dim_Date | `Date Hierarchy` | Year → Quarter → Month Name |
| Dim_Customer | `Customer Drill` | Country → Segment → CustomerID |

Create via Model view → right-click column → *Create hierarchy*, then drag the lower levels in.

## Folder / parameter convention
All queries read from one Power Query text parameter `pDataFolder` (e.g. `C:\Projects\Customer-Segmentation-RFM\dataset\processed\`, **trailing backslash**). Re-pointing the whole model to a new folder is a single change.
