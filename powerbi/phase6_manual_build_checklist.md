# Phase 6 – Manual Build Checklist (Power BI Desktop)

**Status: NOT DONE in the build environment.** Power BI Desktop is a Windows application and could not be run in the Linux container used for this project. Therefore `powerbi/Customer_Segmentation_RFM.pbix` and any Power BI Desktop screenshots **do not exist yet** (the Streamlit dashboard screenshots in `screenshots/dashboard/` are a separate, real deliverable). Nothing here was fabricated. Complete the steps below on a Windows PC; every detail is already specified in the existing guides.

## Prerequisites
- Windows 10/11, Power BI Desktop (current version), this project folder.
- Optional: run `python powerbi/verify_expected_values.py` to regenerate `powerbi/expected_values.txt`.

## Steps (in order)
| # | Action | Reference |
|---|---|---|
| 1 | Open Power BI Desktop → Transform data → create text parameter `pDataFolder` = `<project path>\dataset\processed\` (trailing backslash) | `dashboard_guide.md` §1 |
| 2 | Add blank queries `Fact_Transactions`, `Dim_Customer`, `Segment_Summary_Python` using the M code; Close & Apply | `dashboard_guide.md` §1 |
| 3 | Create tables `Dim_Segment`, `Dim_Date`, blank table `_Measures`; add the 6 bucket columns on `Dim_Customer` | `dax_measures.md` §0–1 |
| 4 | Model view: 4 relationships (single direction), hide listed columns, sort-by columns, mark `Dim_Date` as date table, create the 2 hierarchies | `data_model.md` |
| 5 | Add all measures to `_Measures` | `dax_measures.md` §2–5 |
| 6 | **Sanity check**: Card `Total Customers` = 400, `Total Revenue` = 1,954,971.01. Fix the model before building visuals | `dashboard_guide.md` §1 |
| 7 | View → Themes → Browse for themes → `powerbi/rfm_theme.json` | `dashboard_guide.md` §2 |
| 8 | Build Page 1 (Executive Overview), Page 2 (Customer Segmentation), Page 3 (RFM Analysis) with the stated positions, fields, header, synced Country + Segment slicers | `dashboard_guide.md` §3–6 |
| 9 | Interactivity: edit interactions, drill-down hierarchies, drill-through to Page 3 | `dashboard_guide.md` §7 |
| 10 | Validate (table below) | `expected_values.txt` |
| 11 | Save as `powerbi/Customer_Segmentation_RFM.pbix` | – |
| 12 | Capture screenshots (below) into `screenshots/dashboard/` | `screenshots/dashboard/README.md` |

## Validation with no slicers (must match `expected_values.txt`)
| Check | Expected |
|---|---|
| Total Customers / Total Revenue / Total Transactions / Average Customer Value | 400 / 1,954,971.01 / 2,776 / 4,887.43 |
| Country revenue | UK 1,593,466.70 · France 240,329.58 · Germany 121,174.73 |
| Segment customers and revenue | Table in `dax_measures.md` §3 (Champions 61 / 901,842.29 … Lost 39 / 12,783.59) |
| Revenue Contribution % | Champions 46.13 % … Lost Customers 0.65 % |
| Bucket distributions | Recency 146/73/60/98/23 · Frequency 87/121/40/62/90 · Monetary 95/67/118/58/62 |
| Top 10 | 13353 (30,685.96), 15108 (30,251.51) … 13722 (25,731.86) |
| `Parity Check` measure (reconciliation table, no slicers) | PASS on every segment row |

DAX has not been executed anywhere yet, so correct any measure that does not match. Do **not** rescore or resegment in Power BI; use the Python columns as imported.

## Screenshots (1280×720 PNG, no slicers unless stated)
`page1_executive_overview.png`, `page2_customer_segmentation.png`, `page3_rfm_analysis.png`, `slicer_country_france.png`, `drillthrough_segment.png`, `model_view.png`.

## Completion check
- [ ] `powerbi/Customer_Segmentation_RFM.pbix` exists and opens; all 3 pages present
- [ ] All validation rows above match
- [ ] Six screenshots exist in `screenshots/dashboard/` and were captured from the real dashboard
- [ ] Update the report (§15 and §19) and testing evidence to say the dashboard was built and checked; until then those sections correctly state that it was not
