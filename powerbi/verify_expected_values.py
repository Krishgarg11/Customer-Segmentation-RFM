"""Independent pandas calculation of every number the Power BI dashboard must show.
Run from project root: python powerbi/verify_expected_values.py
Writes powerbi/expected_values.txt. Compare these against the dashboard after building it."""
from pathlib import Path
import pandas as pd

P = Path(__file__).resolve().parents[1] / "dataset" / "processed"
t = pd.read_csv(P / "cleaned_transactions.csv", parse_dates=["InvoiceDate"])
r = pd.read_csv(P / "customer_rfm.csv")
s = pd.read_csv(P / "customer_segments.csv")
py = pd.read_csv(P / "segment_summary.csv")
c = s.merge(r[["CustomerID", "GrossSales", "RefundAmount", "FM_Score"]], on="CustomerID")
c = c.merge(t.drop_duplicates("CustomerID")[["CustomerID", "Country"]], on="CustomerID")

def bucket(x, edges, labels):
    for e, l in zip(edges, labels):
        if x <= e: return l
    return labels[-1]
c["RecB"] = c.Recency.map(lambda x: bucket(x, [30, 90, 180, 270], ["0-30 d", "31-90 d", "91-180 d", "181-270 d", "271+ d"]))
c["FreqB"] = c.Frequency.map(lambda x: bucket(x, [1, 3, 6, 10], ["1", "2-3", "4-6", "7-10", "11+"]))
c["MonB"] = c.Monetary.map(lambda x: bucket(x, [500, 1000, 5000, 10000], ["<500", "500-1K", "1K-5K", "5K-10K", "10K+"]))

out, ok = [], True
rev = round(t.LineTotal.sum(), 2)
out += ["== PAGE 1 KPIs",
        f"Total Customers      : {c.CustomerID.nunique()}",
        f"Total Revenue (net)  : {rev:,.2f}",
        f"Total Transactions   : {t[t.TransactionType=='PURCHASE'].InvoiceNo.nunique()}  (= SUM(Frequency) = {r.Frequency.sum()})",
        f"Avg Customer Value   : {rev / c.CustomerID.nunique():,.2f}",
        "", "== Monthly revenue (net of refunds)"]
out += [f"{k}  {v:,.2f}" for k, v in t.groupby(t.InvoiceDate.dt.strftime("%Y-%m")).LineTotal.sum().round(2).items()]
out += ["", "== Revenue by country"]
out += [f"{k:<16}{v:,.2f}" for k, v in c.groupby("Country").Monetary.sum().round(2).sort_values(ascending=False).items()]
g = c.groupby("Segment").agg(Customers=("CustomerID", "count"), Revenue=("Monetary", "sum"),
                             AvgR=("R_Score", "mean"), AvgF=("F_Score", "mean"), AvgM=("M_Score", "mean"))
g["RevPct"] = g.Revenue / g.Revenue.sum() * 100
g["CustPct"] = g.Customers / g.Customers.sum() * 100
g = g.reindex(py.Segment)
out += ["", "== PAGE 2 by segment (Customers, Revenue, Cust %, Rev %, AvgR, AvgF, AvgM)"]
for sg, x in g.iterrows():
    out.append(f"{sg:<20}{int(x.Customers):>4}{x.Revenue:>14,.2f}{x.CustPct:>8.2f}{x.RevPct:>8.2f}{x.AvgR:>6.2f}{x.AvgF:>6.2f}{x.AvgM:>6.2f}")
    p = py.set_index("Segment").loc[sg]
    ok &= (int(x.Customers) == p.Customers and abs(x.Revenue - p.Revenue) < .01
           and abs(round(x.RevPct, 2) - p.PctRevenue) < .01 and abs(round(x.CustPct, 2) - p.PctCustomers) < .01)
out += ["", "== PAGE 3 distributions (customers per bucket)"]
for col, order in [("RecB", ["0-30 d", "31-90 d", "91-180 d", "181-270 d", "271+ d"]),
                   ("FreqB", ["1", "2-3", "4-6", "7-10", "11+"]), ("MonB", ["<500", "500-1K", "1K-5K", "5K-10K", "10K+"])]:
    vc = c[col].value_counts()
    out.append(f"{col}: " + ", ".join(f"{o}={vc.get(o, 0)}" for o in order))
out += ["", "== Top 10 customers by Monetary"]
out += [f"{x.CustomerID}  {x.Monetary:>10,.2f}  {x.RFM_Score}  {x.Segment}" for x in c.nlargest(10, "Monetary").itertuples()]
out += ["", f"Reconciliation with segment_summary.csv: {'PASS' if ok else 'FAIL'}",
        f"Monetary sum == transaction LineTotal sum: {'PASS' if abs(c.Monetary.sum() - rev) < .01 else 'FAIL'}"]
txt = "\n".join(out)
(Path(__file__).parent / "expected_values.txt").write_text(txt + "\n", encoding="utf-8")
print(txt)
