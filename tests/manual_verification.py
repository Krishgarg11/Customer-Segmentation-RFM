"""Independent verification of RFM for 20 customers.
Uses ONLY the standard library + the raw CSV (no src/ code, no pandas), applying the documented
cleaning rules by hand, then compares with dataset/processed/customer_rfm.csv.
Usage: python tests/manual_verification.py [raw_csv]
Writes reports/manual_verification_20_customers.csv and prints a PASS/FAIL summary."""
import csv
import random
import sys
from collections import defaultdict
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dataset" / "sample_online_retail.csv"
NONPROD = {"POST", "D", "DOT", "M", "BANK CHARGES", "CRUK", "PADS", "AMAZONFEE", "B", "S", "C2"}

# ---- 1. independent cleaning (set-based dedupe on the full raw row) ----
seen, purchases, refunds = set(), defaultdict(list), defaultdict(list)
with open(RAW, newline="", encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        key = tuple(r.values())
        if key in seen:
            continue
        seen.add(key)
        if not r["CustomerID"].strip():
            continue
        cid = int(float(r["CustomerID"]))
        code, inv = r["StockCode"].strip().upper(), r["InvoiceNo"].strip()
        qty, price = int(r["Quantity"]), Decimal(r["UnitPrice"])
        ts = datetime.strptime(r["InvoiceDate"], "%Y-%m-%d %H:%M:%S")
        if code in NONPROD or price <= 0:
            continue
        total = (Decimal(qty) * price).quantize(Decimal("0.01"))
        if inv.upper().startswith("C"):
            if qty < 0:
                refunds[cid].append(total)
        elif qty > 0:
            purchases[cid].append((inv, ts, total))

all_last = max(ts for rows in purchases.values() for _, ts, _ in rows)
snapshot = datetime(all_last.year, all_last.month, all_last.day) + timedelta(days=1)

metrics = {}
for cid, rows in purchases.items():
    last = max(ts for _, ts, _ in rows)
    gross = sum(t for _, _, t in rows)
    ref = sum(refunds.get(cid, []), Decimal("0"))
    metrics[cid] = dict(
        R=(snapshot - datetime(last.year, last.month, last.day)).days,
        F=len({i for i, _, _ in rows}), M=gross + ref, has_refund=bool(refunds.get(cid)))

# ---- 2. independent NTILE(5): position-based, tie-break CustomerID ascending ----
def ntile(order_ids):
    n = len(order_ids); base, extra = divmod(n, 5); out, pos = {}, 0
    for b in range(5):
        size = base + (1 if b < extra else 0)
        for cid in order_ids[pos:pos + size]:
            out[cid] = b + 1
        pos += size
    return out

ids = sorted(metrics)
rs = ntile(sorted(ids, key=lambda c: (-metrics[c]["R"], c)))
fs = ntile(sorted(ids, key=lambda c: (metrics[c]["F"], c)))
ms = ntile(sorted(ids, key=lambda c: (metrics[c]["M"], c)))

# ---- 3. pick 20 customers deterministically: 5 single-order, 5 with refunds, 10 others ----
rng = random.Random(7)
single = [c for c in ids if metrics[c]["F"] == 1]
refd = [c for c in ids if metrics[c]["has_refund"] and c not in single]
chosen = rng.sample(single, 5) + rng.sample(refd, 5)
rest = [c for c in ids if c not in chosen]
chosen += rng.sample(rest, 10)

# ---- 4. compare with the pipeline output ----
out = {}
with open(ROOT / "dataset" / "processed" / "customer_rfm.csv", newline="") as fh:
    for r in csv.DictReader(fh):
        out[int(r["CustomerID"])] = r

def check(cid):
    p, m = out[cid], metrics[cid]
    ok = (int(p["Recency"]) == m["R"] and int(p["Frequency"]) == m["F"]
          and abs(Decimal(p["Monetary"]) - m["M"]) <= Decimal("0.005")
          and int(p["R_Score"]) == rs[cid] and int(p["F_Score"]) == fs[cid]
          and int(p["M_Score"]) == ms[cid])
    return ok

rows = []
for cid in chosen:
    p, m = out[cid], metrics[cid]
    rows.append(dict(CustomerID=cid,
        Category="single-order" if m["F"] == 1 else ("has-refund" if m["has_refund"] else "other"),
        Manual_R=m["R"], Pipeline_R=p["Recency"], Manual_F=m["F"], Pipeline_F=p["Frequency"],
        Manual_M=str(m["M"]), Pipeline_M=p["Monetary"],
        Manual_RFM=f"{rs[cid]}{fs[cid]}{ms[cid]}", Pipeline_RFM=p["RFM_Score"],
        Match="PASS" if check(cid) else "FAIL"))
dest = ROOT / "reports" / "manual_verification_20_customers.csv"
with open(dest, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

n_pass = sum(r["Match"] == "PASS" for r in rows)
all_pass = sum(check(c) for c in ids)
print(f"Input: {RAW.name} | customers (manual cleaning): {len(ids)} | pipeline customers: {len(out)}")
print(f"20-customer sample: {n_pass}/20 match (R, F, M and R/F/M scores)")
print(f"Bonus - all customers independently recomputed: {all_pass}/{len(ids)} match")
print(f"Customer set identical: {set(ids) == set(out)}")
print("Wrote", dest.relative_to(ROOT))
for r in rows[:20]:
    print(r["CustomerID"], r["Category"], r["Manual_R"], r["Manual_F"], r["Manual_M"], r["Manual_RFM"], r["Match"])
