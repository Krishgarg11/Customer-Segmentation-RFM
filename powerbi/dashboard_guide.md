# Power BI Dashboard Guide – Phase 4

Build a **3-page, 16:9 (1280 × 720)** dashboard in Power BI Desktop. No PBIX is included; this guide plus `data_model.md` and `dax_measures.md` is everything needed. Save your file as `powerbi/Customer_Segmentation_RFM.pbix`.

## 1. Import the data (exact steps)

1. Home → **Transform data** → **Manage Parameters** → **New**: Name `pDataFolder`, Type *Text*, Current value = absolute path **with trailing backslash**, e.g. `C:\Projects\Customer-Segmentation-RFM\dataset\processed\`
2. **New Source → Blank Query** → Advanced Editor → paste each query below; rename as shown.

**Fact_Transactions**
```m
let
  Source = Csv.Document(File.Contents(pDataFolder & "cleaned_transactions.csv"),[Delimiter=",",Encoding=65001,QuoteStyle=QuoteStyle.Csv]),
  Promoted = Table.PromoteHeaders(Source,[PromoteAllScalars=true]),
  Typed = Table.TransformColumnTypes(Promoted,{{"LineID",Int64.Type},{"InvoiceNo",type text},{"StockCode",type text},{"Description",type text},{"Quantity",Int64.Type},{"InvoiceDate",type datetime},{"UnitPrice",type number},{"CustomerID",Int64.Type},{"Country",type text},{"TransactionType",type text},{"LineTotal",type number}},"en-US"),
  AddDay = Table.AddColumn(Typed,"InvoiceDay",each DateTime.Date([InvoiceDate]),type date)
in AddDay
```

**Dim_Customer**
```m
let
  Seg = Table.PromoteHeaders(Csv.Document(File.Contents(pDataFolder & "customer_segments.csv"),[Delimiter=",",Encoding=65001,QuoteStyle=QuoteStyle.Csv]),[PromoteAllScalars=true]),
  SegT = Table.TransformColumnTypes(Seg,{{"CustomerID",Int64.Type},{"Segment",type text},{"Recency",Int64.Type},{"Frequency",Int64.Type},{"Monetary",type number},{"R_Score",Int64.Type},{"F_Score",Int64.Type},{"M_Score",Int64.Type},{"RFM_Score",type text}},"en-US"),
  Rfm = Table.PromoteHeaders(Csv.Document(File.Contents(pDataFolder & "customer_rfm.csv"),[Delimiter=",",Encoding=65001,QuoteStyle=QuoteStyle.Csv]),[PromoteAllScalars=true]),
  RfmT = Table.TransformColumnTypes(Table.SelectColumns(Rfm,{"CustomerID","LastPurchaseDate","GrossSales","RefundAmount","FM_Score"}),{{"CustomerID",Int64.Type},{"LastPurchaseDate",type date},{"GrossSales",type number},{"RefundAmount",type number},{"FM_Score",Int64.Type}},"en-US"),
  Ctry = Table.Distinct(Table.SelectColumns(Fact_Transactions,{"CustomerID","Country"})),
  J1 = Table.NestedJoin(SegT,{"CustomerID"},RfmT,{"CustomerID"},"R",JoinKind.LeftOuter),
  E1 = Table.ExpandTableColumn(J1,"R",{"LastPurchaseDate","GrossSales","RefundAmount","FM_Score"}),
  J2 = Table.NestedJoin(E1,{"CustomerID"},Ctry,{"CustomerID"},"C",JoinKind.LeftOuter),
  E2 = Table.ExpandTableColumn(J2,"C",{"Country"})
in E2
```

**Segment_Summary_Python**
```m
let
  Src = Table.PromoteHeaders(Csv.Document(File.Contents(pDataFolder & "segment_summary.csv"),[Delimiter=",",Encoding=65001,QuoteStyle=QuoteStyle.Csv]),[PromoteAllScalars=true]),
  T = Table.TransformColumnTypes(Src,{{"Segment",type text},{"Customers",Int64.Type},{"Revenue",type number},{"AvgRecency",type number},{"AvgFrequency",type number},{"AvgMonetary",type number},{"PctCustomers",type number},{"PctRevenue",type number}},"en-US")
in T
```

3. **Close & Apply**. Then follow the order below:
   1. Create `Dim_Segment`, `Dim_Date`, `_Measures`, bucket columns (see `dax_measures.md` §0–1).
   2. Model view → relationships, hidden columns, sort-by, hierarchies, mark date table (`data_model.md`).
   3. Add all measures (`dax_measures.md` §2–5).
   4. **Sanity check before any visual:** a Card with `Total Customers` = 400, `Total Revenue` = 1,954,971.01. If wrong, fix the model first.
4. View → Themes → **Browse for themes** → `powerbi/rfm_theme.json`.

CSV pitfalls: if dates show as text, the locale was not applied – set *File → Options → Regional Settings = English (United States)* or keep `"en-US"` in the M above. `RFM_Score` must stay text.

## 2. Visual identity

| Use | Colour |
|---|---|
| Header band / titles | `#1F3A5F` navy; page background `#F3F5F9`; cards white with 1 px `#E5E7EB` border, radius 6 |
| Segment colours (everywhere) | Champions `#1B7F5C` · Loyal `#4FA67A` · Potential Loyalists `#9BCB8F` · New `#4A90D9` · At Risk `#F2A541` · Cannot Lose Them `#E8743B` · Hibernating `#8E9AAF` · Lost `#C0392B` (set via `Dim_Segment[SegmentColor]`) |
| Single-series (revenue/trend) | `#1F3A5F`; country bars `#4A90D9` |

Font: Segoe UI; titles 12 pt semibold, KPI values 24 pt, axis text 10 pt. Always show data labels on bar charts, hide gridlines, sort bars descending (segments: by `SegmentOrder`). Give every visual a title and Alt text.

## 3. Common header (copy to all 3 pages)
- Top band 0,0 → 1280×56, navy; title text (white, 18 pt) + page navigator (**Insert → Buttons → Navigator → Page navigator**) on the right.
- Row 62–110 (height 48): **Country slicer** (Dim_Customer[Country], *Tile* or *Dropdown*) at x=16 w=300; **Segment slicer** (Dim_Segment[Segment], *Dropdown*, multi-select) at x=332 w=300; a card with `[Selected Country Label]` / `[Selected Segment Label]` at x=650.
- **Sync slicers** (View → Sync slicers): sync both slicers across all 3 pages.
- Footer 700–720: small text "Source: dataset/processed (Python pipeline, snapshot 2011-12-10). Revenue is net of refunds."

## 4. Page 1 – Executive Overview (1280×720)

| # | Visual | Position (x,y,w,h) | Fields |
|---|---|---|---|
| 1–4 | 4 KPI **Cards** | y=120, h=90, w=294 each, x = 16 / 322 / 628 / 934 | `Total Customers`, `Total Revenue`, `Total Transactions`, `Average Customer Value` |
| 5 | **Line chart** – Monthly Revenue Trend | 16,222,620,230 | X `Dim_Date[Date Hierarchy]` (Year→Quarter→Month Name) *or* `Month Year`; Y `Total Revenue` |
| 6 | **Donut** – Customer Distribution by Segment | 652,222,612,230 | Legend `Dim_Segment[Segment]`; Values `Total Customers` |
| 7 | **Clustered bar** – Revenue by Segment | 16,460,620,230 | Y `Dim_Segment[Segment]`; X `Total Revenue` |
| 8 | **Clustered bar** (or filled map if desired) – Country-wise Revenue | 652,460,612,230 | Y `Dim_Customer[Country]`; X `Total Revenue` |

Notes: Show Dec-2011 as partial (add a text annotation "partial month – data ends 9 Dec"). Format KPI values: revenue as `#,##0`, display units *None*.
Drill: enable Drill mode on the line chart (↓ icon) to go Year → Quarter → Month.

## 5. Page 2 – Customer Segmentation

| # | Visual | Position (x,y,w,h) | Fields |
|---|---|---|---|
| 1–8 | 8 segment **Cards** in two rows of 4 (w=294, h=56, y=120 and y=182) | x = 16 / 322 / 628 / 934 | the eight `… Customers` measures in order: Champions, Loyal, Potential Loyalists, New, At Risk, Cannot Lose Them, Hibernating, Lost. Colour each card's accent bar/label with its segment colour. |
| 9 | **Column chart** – Segment-wise Customer Count | 16,250,620,220 | X `Dim_Segment[Segment]`; Y `Total Customers` |
| 10 | **Column chart** – Segment-wise Revenue | 652,250,612,220 | X `Dim_Segment[Segment]`; Y `Total Revenue` |
| 11 | **Bar chart** – Revenue Contribution % | 16,480,620,220 | Y `Dim_Segment[Segment]`; X `Revenue Contribution %` (format 0.00%) |
| 12 | **Treemap** (or donut) – Customer Segment Distribution | 652,480,612,220 | Group `Dim_Segment[Segment]`; Values `Total Customers`; tooltip `Customer Share %` |

All bars coloured by **Field value → Dim_Segment[SegmentColor]**. Add tooltip fields `Avg Revenue per Customer`, `Customer Share %`.
Drill-down: on visual 10 add `Dim_Customer[CustomerID]` below Segment in the axis well (Segment → Customer) and use the drill-down arrows. Also create a **Drill-through** target (Page 3, §6).

## 6. Page 3 – RFM Analysis

| # | Visual | Position (x,y,w,h) | Fields |
|---|---|---|---|
| 1 | **Column** – Recency Distribution | 16,120,410,250 | X `Recency Bucket`; Y `Total Customers` |
| 2 | **Column** – Frequency Distribution | 435,120,410,250 | X `Frequency Bucket`; Y `Total Customers` |
| 3 | **Column** – Monetary Distribution | 854,120,410,250 | X `Monetary Bucket`; Y `Total Customers` |
| 4 | **Table** – Top 10 Customers | 16,380,620,310 | `CustomerID, Segment, Recency, Frequency, RFM_Score, Total Monetary`; filter pane: *Top N → Top 10 → By value `Total Monetary`* |
| 5 | **Clustered column** – RFM Score Comparison | 652,380,612,310 | X `Dim_Segment[Segment]`; Y `Avg R Score`, `Avg F Score`, `Avg M Score` (colours navy / green / orange) |

Top 10 table: conditional-format `Segment` text colour from `SegmentColor`; data bars on `Total Monetary`.
**Drill-through:** on Page 3 drag `Dim_Segment[Segment]` into *Drill-through → Add drill-through fields here*; right-click a segment bar on Page 2 → *Drill through → Page 3* to see that segment's R/F/M distribution and its top customers.

## 7. Interactivity checklist
- **Slicers**: Country + Segment, synced across pages; add *Clear all slicers* bookmark button in the header.
- **Cross-filtering**: default on; clicking a segment bar filters all other visuals.
- **Edit interactions** (Format → Edit interactions) – *important*: RFM/customer metrics are snapshot values and `Dim_Customer` has no date relationship. On Page 1, select the Monthly Revenue line chart and set the **Customer-count donut** and **Total Customers / Avg Customer Value cards** to *None* so a month click does not show misleading customer numbers. Revenue visuals still respond to month selection.
- **Drill-down**: Date Hierarchy (Page 1), Segment → CustomerID (Page 2), drill-through to Page 3.
- **Tooltips**: default tooltips with extra fields as listed above.
- **Bookmarks (optional)**: "All data", "Champions only", "Revenue at risk (At Risk + Cannot Lose Them)".

## 8. Validation – dashboard must match Python
Run `python powerbi/verify_expected_values.py` (writes `powerbi/expected_values.txt`; already includes a PASS/FAIL check vs `segment_summary.csv`). With **no slicers**:

| Check | Expected |
|---|---|
| Total Customers / Revenue / Transactions / Avg Customer Value | 400 / 1,954,971.01 / 2,776 / 4,887.43 |
| Country revenue | UK 1,593,466.70 · France 240,329.58 · Germany 121,174.73 |
| Segment customers & revenue | table in `dax_measures.md` §3 |
| Revenue Contribution % | Champions 46.13 % … Lost 0.65 % (sums to 100 %) |
| Bucket counts | each distribution sums to 400 |
| Top 10 | starts 13353 (30,685.96), 15108 (30,251.51) |
| Parity Check measure | PASS on every segment row |

Slicer test: select *France* → Total Customers and revenue must equal `Dim_Customer`/transactions filtered to France (verify with pandas: `customer_rfm` joined to country).

## 9. Screenshots
`screenshots/dashboard/` already holds seven cropped screenshots of the **Streamlit** dashboard (`powerbi/dashboard_app/`); they are not Power BI screenshots. If you build the Power BI version, export each page at 1280×720 (File → Export → PDF, or Windows snipping tool) and save the images there with a `pbi_` prefix (for example `pbi_page1_executive_overview.png`) so they are not confused with the Streamlit ones. No Power BI screenshots exist yet.

## 10. Layout guidance summary
- Left → right, top → bottom: filters → KPIs → trend → breakdowns.
- 16 px outer margin and 8 px gutter; align all edges (use Format → Align / Distribute).
- Max ~6 colours per page; segment colours always identical.
- One message per visual; title states what and unit (e.g. "Revenue by Segment (net of refunds)").
