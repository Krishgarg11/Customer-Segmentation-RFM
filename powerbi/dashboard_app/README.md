# Interactive RFM Dashboard (Runnable Alternative)

This folder contains a working Python/Streamlit dashboard that implements the three dashboard views specified in the Power BI guide. It reads the project's processed CSV outputs directly and supports Country and Segment filters.

## Run on Windows

1. Install Python 3.10+.
2. From the project root, double-click `powerbi/dashboard_app/run_dashboard.bat`, or run:

```powershell
python -m pip install -r powerbi/dashboard_app/requirements.txt
python -m streamlit run powerbi/dashboard_app/app.py
```

3. Streamlit opens the dashboard in your browser (normally `http://localhost:8501`).

## Pages

- Executive Overview: KPIs, monthly net revenue, segment distribution, revenue by segment and country.
- Customer Segmentation: segment KPI cards, customer/revenue comparisons, revenue contribution and treemap.
- RFM Analysis: recency/frequency/monetary buckets, top 10 customers and average R/F/M scores.

## Important distinction

This is an executable interactive dashboard alternative, **not a Power BI `.pbix` file**. The existing Power BI model/DAX guide is retained for a native Power BI implementation. No Power BI Desktop execution or PBIX validation is claimed. The included dataset is synthetic.
