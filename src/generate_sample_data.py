"""Generate a SYNTHETIC dataset with the same schema as UCI Online Retail.

Purpose: pipeline/test development when the real file is unavailable.
It deliberately injects dirty records (missing IDs, duplicates, cancellations,
negative quantities, zero prices, non-product codes). NOT real data.
Usage: python -m src.generate_sample_data
"""
import numpy as np
import pandas as pd
from .config import SAMPLE_FILE, DATE_FMT

PROFILES = {  # name: (share, orders range, window start days, window end days, lines/order)
    "champion":    (0.10, (12, 30), (0, 60),    (340, 373), (3, 8)),
    "loyal":       (0.15, (6, 12),  (0, 120),   (280, 373), (2, 5)),
    "potential":   (0.15, (2, 4),   (150, 300), (300, 373), (1, 4)),
    "new":         (0.15, (1, 1),   (330, 372), (330, 372), (1, 4)),
    "at_risk":     (0.12, (5, 12),  (0, 60),    (130, 240), (2, 5)),
    "cannot_lose": (0.05, (15, 30), (0, 40),    (90, 190),  (3, 8)),
    "hibernating": (0.14, (2, 3),   (0, 120),   (150, 260), (1, 3)),
    "lost":        (0.14, (1, 2),   (0, 100),   (0, 200),   (1, 3)),
}
COUNTRIES = ["United Kingdom"] * 8 + ["Germany", "France"]


def generate(seed: int = 42, n_customers: int = 400) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    start = pd.Timestamp("2010-12-01")
    catalog = pd.DataFrame({
        "StockCode": [str(20000 + i) for i in range(60)],
        "Description": [f"RETAIL ITEM {i:02d}" for i in range(60)],
        "UnitPrice": np.round(rng.uniform(0.5, 25, 60), 2)})
    ids = rng.choice(np.arange(12000, 18000), n_customers, replace=False)
    names = list(PROFILES)
    shares = np.array([PROFILES[k][0] for k in names]); shares /= shares.sum()
    kinds = rng.choice(names, n_customers, p=shares)

    orders = []  # (datetime, customer, country, is_refund, lines[(stock_idx, qty)])
    for cid, kind in zip(ids, kinds):
        _, (o_lo, o_hi), (s_lo, s_hi), (e_lo, e_hi), (l_lo, l_hi) = PROFILES[kind]
        d0 = int(rng.integers(s_lo, s_hi + 1)); d1 = max(d0, int(rng.integers(e_lo, e_hi + 1)))
        n_orders = int(rng.integers(o_lo, o_hi + 1))
        days = np.sort(rng.integers(d0, d1 + 1, n_orders)); days[-1] = d1
        country = str(rng.choice(COUNTRIES))
        cust_orders = []
        for d in days:
            lines = [(int(i), int(rng.integers(1, 25))) for i in
                     rng.choice(60, int(rng.integers(l_lo, l_hi + 1)), replace=False)]
            ts = start + pd.Timedelta(days=int(d), hours=int(rng.integers(8, 19)),
                                      minutes=int(rng.integers(0, 60)))
            cust_orders.append((ts, int(cid), country, False, lines))
        orders += cust_orders
        if rng.random() < 0.08:  # refund of one line from a random order
            ts0, _, _, _, lines0 = cust_orders[int(rng.integers(0, len(cust_orders)))]
            si, q = lines0[0]
            ts = min(ts0 + pd.Timedelta(days=int(rng.integers(1, 10))),
                     start + pd.Timedelta(days=373))
            orders.append((ts, int(cid), country, True, [(si, -max(1, q // 2))]))
    orders.sort(key=lambda o: (o[0], o[1]))

    rows, inv = [], 536365
    for ts, cid, country, refund, lines in orders:
        invoice = f"C{inv}" if refund else str(inv)
        inv += 1
        for si, q in lines:
            c = catalog.iloc[si]
            rows.append([invoice, c.StockCode, c.Description, q, ts, c.UnitPrice, cid, country])
    cols = ["InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate",
            "UnitPrice", "CustomerID", "Country"]
    df = pd.DataFrame(rows, columns=cols)

    # ---- inject dirty data ----
    noise, n = [], 580000
    def row(inv_no, code, desc, q, price, cid, ts):
        return [str(inv_no), code, desc, q, ts, price, cid, "United Kingdom"]
    sample_ts = lambda: start + pd.Timedelta(days=int(rng.integers(0, 370)), hours=10)
    for _ in range(120):  # missing CustomerID
        c = catalog.iloc[int(rng.integers(0, 60))]; n += 1
        noise.append(row(n, c.StockCode, c.Description, int(rng.integers(1, 10)), c.UnitPrice, np.nan, sample_ts()))
    for _ in range(25):   # negative-qty adjustments without customer
        n += 1; noise.append(row(n, "20001", "DAMAGED", -int(rng.integers(1, 20)), 0.0, np.nan, sample_ts()))
    for _ in range(10):   # negative qty, non-C invoice, with customer (invalid)
        c = catalog.iloc[int(rng.integers(0, 60))]; n += 1
        noise.append(row(n, c.StockCode, c.Description, -3, c.UnitPrice, int(rng.choice(ids)), sample_ts()))
    for _ in range(15):   # zero price with customer
        c = catalog.iloc[int(rng.integers(0, 60))]; n += 1
        noise.append(row(n, c.StockCode, c.Description, 2, 0.0, int(rng.choice(ids)), sample_ts()))
    for _ in range(30):   # non-product codes
        n += 1; noise.append(row(n, "POST", "POSTAGE", 1, 18.0, int(rng.choice(ids)), sample_ts()))
    for _ in range(5):    # cancelled invoice with positive quantity
        c = catalog.iloc[int(rng.integers(0, 60))]; n += 1
        noise.append(row(f"C{n}", c.StockCode, c.Description, 4, c.UnitPrice, int(rng.choice(ids)), sample_ts()))
    df = pd.concat([df, pd.DataFrame(noise, columns=cols)], ignore_index=True)
    dups = df.sample(80, random_state=seed)
    df = pd.concat([df, dups], ignore_index=True)
    df["CustomerID"] = df["CustomerID"].astype("Int64")
    return df


def main() -> None:
    df = generate()
    SAMPLE_FILE.parent.mkdir(parents=True, exist_ok=True)
    out = df.copy()
    out["InvoiceDate"] = out["InvoiceDate"].dt.strftime(DATE_FMT)
    out.to_csv(SAMPLE_FILE, index=False)
    print(f"Wrote {len(out):,} synthetic rows to {SAMPLE_FILE}")


if __name__ == "__main__":
    main()
