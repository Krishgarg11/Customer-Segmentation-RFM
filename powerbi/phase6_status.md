# Phase 6 Delivery Status

## Delivered in this package

An executable, interactive three-page dashboard is included at `powerbi/dashboard_app/app.py` as a practical alternative for environments where Power BI Desktop cannot be run. It uses the existing processed CSV outputs and includes Country and Segment filters.

### Run it

On Windows, double-click `powerbi/dashboard_app/run_dashboard.bat`, or from the project root run:

```powershell
python -m pip install -r powerbi/dashboard_app/requirements.txt
python -m streamlit run powerbi/dashboard_app/app.py
```

## What is not delivered

- A native Power BI file (`powerbi/Customer_Segmentation_RFM.pbix`) is **not included**.
- Native Power BI DAX measures have not been executed in Power BI Desktop.
- Power BI Desktop screenshots are **not included** (none exist). The screenshots in `screenshots/dashboard/` are of the Streamlit dashboard, not Power BI.

The Streamlit dashboard is a runnable dashboard implementation, not a PBIX substitute. The existing Power BI guides, theme, data model and DAX documentation remain in place for native Power BI creation.

## Screenshots

Seven real screenshots of the Streamlit dashboard, cropped to remove browser tabs, the browser side bar and the Windows taskbar, are in `screenshots/dashboard/` (described in the README there). They cover all three pages: Executive Overview, Customer Segmentation and RFM Analysis.

## Validation performed

- Python syntax compilation of `powerbi/dashboard_app/app.py`: PASS.
- Project unit tests: 20/20 PASS (`python -m unittest discover -s tests -v`).
- Dashboard run locally with the headline values 400 customers, 1,954,971.01 net revenue, 2,776 transactions and 4,887.43 average customer value (see screenshots).
- Live MySQL 8 verification of the underlying results: PASS (400/400 customers, 0 mismatches). See `reports/mysql_testing_report.md`.
- Source dataset is the project's synthetic 400-customer sample. It is not the real UCI Online Retail dataset.
