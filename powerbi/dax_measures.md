# DAX Measures

Prerequisites: tables and relationships from `data_model.md`. Create a blank table **`_Measures`** (Home → Enter data → name it `_Measures`, load), then add every measure below to it (right-click `_Measures` → *New measure*). Expected values come from `powerbi/verify_expected_values.py` (output saved in `powerbi/expected_values.txt`).

> DAX below was written against the verified column names but **not executed** (no Power BI Desktop in this environment). Validate each measure against the "Expected" values.

## 0. Calculated tables

```dax
Dim_Segment =
DATATABLE (
    "Segment", STRING, "SegmentOrder", INTEGER, "SegmentColor", STRING,
    {
        { "Champions",           1, "#1B7F5C" },
        { "Loyal Customers",     2, "#4FA67A" },
        { "Potential Loyalists", 3, "#9BCB8F" },
        { "New Customers",       4, "#4A90D9" },
        { "At Risk",             5, "#F2A541" },
        { "Cannot Lose Them",    6, "#E8743B" },
        { "Hibernating",         7, "#8E9AAF" },
        { "Lost Customers",      8, "#C0392B" }
    }
)
```

```dax
Dim_Date =
ADDCOLUMNS (
    CALENDAR (
        EOMONTH ( MIN ( Fact_Transactions[InvoiceDay] ), -1 ) + 1,
        EOMONTH ( MAX ( Fact_Transactions[InvoiceDay] ), 0 )
    ),
    "Year",       YEAR ( [Date] ),
    "Quarter",    "Q" & ROUNDUP ( MONTH ( [Date] ) / 3, 0 ),
    "MonthNo",    MONTH ( [Date] ),
    "Month Name", FORMAT ( [Date], "mmm" ),
    "MonthSort",  YEAR ( [Date] ) * 100 + MONTH ( [Date] ),
    "Month Year", FORMAT ( [Date], "mmm yyyy" )
)
```

## 1. Calculated columns on `Dim_Customer` (bucket the CSV values; edges match the Python verifier)

```dax
Recency Bucket =
SWITCH ( TRUE (),
    Dim_Customer[Recency] <= 30,  "0-30 d",
    Dim_Customer[Recency] <= 90,  "31-90 d",
    Dim_Customer[Recency] <= 180, "91-180 d",
    Dim_Customer[Recency] <= 270, "181-270 d",
    "271+ d" )

Recency Bucket Sort =
SWITCH ( Dim_Customer[Recency Bucket], "0-30 d",1, "31-90 d",2, "91-180 d",3, "181-270 d",4, 5 )

Frequency Bucket =
SWITCH ( TRUE (),
    Dim_Customer[Frequency] = 1,   "1",
    Dim_Customer[Frequency] <= 3,  "2-3",
    Dim_Customer[Frequency] <= 6,  "4-6",
    Dim_Customer[Frequency] <= 10, "7-10",
    "11+" )

Frequency Bucket Sort =
SWITCH ( Dim_Customer[Frequency Bucket], "1",1, "2-3",2, "4-6",3, "7-10",4, 5 )

Monetary Bucket =
SWITCH ( TRUE (),
    Dim_Customer[Monetary] <= 500,   "<500",
    Dim_Customer[Monetary] <= 1000,  "500-1K",
    Dim_Customer[Monetary] <= 5000,  "1K-5K",
    Dim_Customer[Monetary] <= 10000, "5K-10K",
    "10K+" )

Monetary Bucket Sort =
SWITCH ( Dim_Customer[Monetary Bucket], "<500",1, "500-1K",2, "1K-5K",3, "5K-10K",4, 5 )
```
Set each bucket column's **Sort by column** to its `… Sort` column.
Expected customers per bucket – Recency: 146 / 73 / 60 / 98 / 23 · Frequency: 87 / 121 / 40 / 62 / 90 · Monetary: 95 / 67 / 118 / 58 / 62 (each sums to 400).

## 2. Page 1 – Executive Overview

```dax
Total Customers = DISTINCTCOUNT ( Dim_Customer[CustomerID] )

Total Revenue = SUM ( Fact_Transactions[LineTotal] )          -- net of refunds

Total Transactions =
CALCULATE ( DISTINCTCOUNT ( Fact_Transactions[InvoiceNo] ),
            Fact_Transactions[TransactionType] = "PURCHASE" )

Average Customer Value = DIVIDE ( [Total Revenue], [Total Customers] )

Gross Sales =
CALCULATE ( [Total Revenue], Fact_Transactions[TransactionType] = "PURCHASE" )

Refund Amount =
CALCULATE ( [Total Revenue], Fact_Transactions[TransactionType] = "REFUND" )

Revenue per Transaction = DIVIDE ( [Gross Sales], [Total Transactions] )
```

| Measure | Expected (no slicers) | Format |
|---|---|---|
| Total Customers | **400** | `#,##0` |
| Total Revenue | **1,954,971.01** | `#,##0` (display) / 2 dp in tooltips |
| Total Transactions | **2,776** (= SUM of Frequency) | `#,##0` |
| Average Customer Value | **4,887.43** | `#,##0.00` |
| Gross Sales / Refund Amount | 1,957,440.75 / −2,469.74 | `#,##0.00` |

Monthly Revenue Trend uses `[Total Revenue]` on `Dim_Date[Month Year]` (or the Date Hierarchy). Expected: Dec-10 76,155.35 · Jan-11 258,590.15 · Feb 254,143.53 · Mar 261,914.99 · Apr 205,810.82 · May 172,717.98 · Jun 161,644.71 · Jul 128,433.12 · Aug 122,990.41 · Sep 101,254.10 · Oct 102,757.46 · Nov 87,199.23 · Dec-11 21,359.16 (partial month: data ends 9-Dec-2011).
Country-wise revenue (`Dim_Customer[Country]` + `[Total Revenue]`): UK 1,593,466.70 · France 240,329.58 · Germany 121,174.73.

```dax
Revenue Share % =
DIVIDE ( [Total Revenue], CALCULATE ( [Total Revenue], ALLSELECTED () ) )

Selected Country Label =
IF ( ISFILTERED ( Dim_Customer[Country] ),
     CONCATENATEX ( VALUES ( Dim_Customer[Country] ), Dim_Customer[Country], ", " ),
     "All Countries" )

Selected Segment Label =
IF ( ISFILTERED ( Dim_Segment[Segment] ),
     CONCATENATEX ( VALUES ( Dim_Segment[Segment] ), Dim_Segment[Segment], ", ", Dim_Segment[Segment], ASC ),
     "All Segments" )
```
Use the two label measures in card/title subtitles, e.g. *"Showing: "* & label.

## 3. Page 2 – Customer Segmentation

```dax
Customer Share % =
DIVIDE ( [Total Customers],
         CALCULATE ( [Total Customers], ALLSELECTED ( Dim_Segment ) ) )

Revenue Contribution % =
DIVIDE ( [Total Revenue],
         CALCULATE ( [Total Revenue], ALLSELECTED ( Dim_Segment ) ) )

Avg Revenue per Customer = DIVIDE ( [Total Revenue], [Total Customers] )
```

Eight segment cards. `KEEPFILTERS` makes each card respect the Segment slicer instead of overriding it:

```dax
Champions Customers =
CALCULATE ( [Total Customers], KEEPFILTERS ( Dim_Segment[Segment] = "Champions" ) )
Loyal Customers Count =
CALCULATE ( [Total Customers], KEEPFILTERS ( Dim_Segment[Segment] = "Loyal Customers" ) )
Potential Loyalists Customers =
CALCULATE ( [Total Customers], KEEPFILTERS ( Dim_Segment[Segment] = "Potential Loyalists" ) )
New Customers Count =
CALCULATE ( [Total Customers], KEEPFILTERS ( Dim_Segment[Segment] = "New Customers" ) )
At Risk Customers =
CALCULATE ( [Total Customers], KEEPFILTERS ( Dim_Segment[Segment] = "At Risk" ) )
Cannot Lose Them Customers =
CALCULATE ( [Total Customers], KEEPFILTERS ( Dim_Segment[Segment] = "Cannot Lose Them" ) )
Hibernating Customers =
CALCULATE ( [Total Customers], KEEPFILTERS ( Dim_Segment[Segment] = "Hibernating" ) )
Lost Customers Count =
CALCULATE ( [Total Customers], KEEPFILTERS ( Dim_Segment[Segment] = "Lost Customers" ) )
```

Segment bar/pie colours: conditional formatting → *Format style: Field value* → `Dim_Segment[SegmentColor]`.

Expected (no slicers) – must equal `segment_summary.csv`:

| Segment | Customers | Customer % | Revenue | Revenue % |
|---|---:|---:|---:|---:|
| Champions | 61 | 15.25 | 901,842.29 | 46.13 |
| Loyal Customers | 80 | 20.00 | 271,693.28 | 13.90 |
| Potential Loyalists | 38 | 9.50 | 31,088.04 | 1.59 |
| New Customers | 61 | 15.25 | 21,941.57 | 1.12 |
| At Risk | 50 | 12.50 | 296,914.85 | 15.19 |
| Cannot Lose Them | 28 | 7.00 | 385,166.37 | 19.70 |
| Hibernating | 43 | 10.75 | 33,541.02 | 1.72 |
| Lost Customers | 39 | 9.75 | 12,783.59 | 0.65 |

## 4. Page 3 – RFM Analysis

Snapshot measures read the CSV values (not time-filtered):

```dax
Total Monetary = SUM ( Dim_Customer[Monetary] )
Avg Recency (days) = AVERAGE ( Dim_Customer[Recency] )
Avg Frequency = AVERAGE ( Dim_Customer[Frequency] )
Avg Monetary = AVERAGE ( Dim_Customer[Monetary] )

Avg R Score = AVERAGE ( Dim_Customer[R_Score] )
Avg F Score = AVERAGE ( Dim_Customer[F_Score] )
Avg M Score = AVERAGE ( Dim_Customer[M_Score] )

Customers Count = COUNTROWS ( Dim_Customer )   -- optional alias for bucket charts
```

| Visual | Axis | Value |
|---|---|---|
| Recency Distribution | `Dim_Customer[Recency Bucket]` | `[Total Customers]` |
| Frequency Distribution | `Dim_Customer[Frequency Bucket]` | `[Total Customers]` |
| Monetary Distribution | `Dim_Customer[Monetary Bucket]` | `[Total Customers]` |
| Top 10 Customers (table) | `CustomerID`, `Segment`, `Recency`, `Frequency`, `RFM_Score` | `[Total Monetary]` ; **visual filter: Top N = 10 by `[Total Monetary]`** |
| RFM Score Comparison | `Dim_Segment[Segment]` | `[Avg R Score]`, `[Avg F Score]`, `[Avg M Score]` |

Expected Top 10 (Monetary): 13353 · 30,685.96 · 155 · Cannot Lose Them | 15108 · 30,251.51 · 555 · Champions | 12508 · 28,475.92 | 14813 · 28,270.78 | 12928 · 27,887.97 | 17204 · 27,701.35 | 13584 · 26,972.22 | 12498 · 25,842.39 | 17656 · 25,763.01 | 13722 · 25,731.86 (full list with scores in `expected_values.txt`).
Expected average scores (R / F / M): Champions 4.44/4.74/4.74 · Loyal 3.49/3.56/3.51 · Potential 3.39/2.21/2.16 · New 4.61/1.11/1.33 · At Risk 1.92/3.90/3.98 · Cannot Lose 1.00/4.57/4.57 · Hibernating 1.58/2.30/2.09 · Lost 1.23/1.33/1.28.

## 5. Reconciliation measures (hide from report view; place on a scratch check page or use in a temporary table visual)

```dax
Python Revenue  = SUM ( Segment_Summary_Python[Revenue] )
Python Customers = SUM ( Segment_Summary_Python[Customers] )

Revenue Diff vs Python   = [Total Revenue]   - [Python Revenue]
Customer Diff vs Python  = [Total Customers] - [Python Customers]

Parity Check =
IF ( ISFILTERED ( Dim_Customer[Country] ) || ISFILTERED ( Dim_Date[Date] ),
     "n/a (filtered)",
     IF ( ABS ( [Revenue Diff vs Python] ) < 0.01 && [Customer Diff vs Python] = 0, "PASS", "FAIL" ) )
```
Put `Segment` + `Total Revenue` + `Python Revenue` + `Revenue Diff vs Python` + `Parity Check` in a table with no slicers: every row and the Total row must be 0.00 / PASS. (The Python summary is not country- or date-aware, so the check is only valid unfiltered.)

## 6. Formatting conventions
- Currency: the dataset has no currency field. Use `#,##0` with a plain header such as "Revenue" and label the currency in the dashboard footer once you confirm it (the original UCI dataset is in GBP).
- Percentages `0.00%`, so values equal Python's `PctRevenue` / `PctCustomers`.
- Keep all measures in `_Measures`; hide the foreign-key columns.
