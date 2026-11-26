"""Rule-based segmentation, summary table and generated business insights."""
import numpy as np
import pandas as pd
from .config import SEGMENT_ORDER

# FM = FLOOR((F_Score + M_Score) / 2). Rules are evaluated top-down, first match wins.
SEGMENT_RULES = [
    ("Champions",           "R >= 4 AND FM >= 4"),
    ("Cannot Lose Them",    "R = 1  AND FM >= 4"),
    ("New Customers",       "R >= 4 AND Frequency = 1 (raw)"),
    ("Loyal Customers",     "R >= 3 AND FM >= 3"),
    ("Potential Loyalists", "R >= 3 AND FM <= 2"),
    ("At Risk",             "R <= 2 AND FM >= 3"),
    ("Hibernating",         "R <= 2 AND FM = 2"),
    ("Lost Customers",      "R <= 2 AND FM <= 1"),
]


def assign_segments(rfm: pd.DataFrame) -> pd.DataFrame:
    r, f, fm = rfm["R_Score"], rfm["Frequency"], (rfm["F_Score"] + rfm["M_Score"]) // 2
    conds = [(r >= 4) & (fm >= 4), (r == 1) & (fm >= 4), (r >= 4) & (f == 1),
             (r >= 3) & (fm >= 3), (r >= 3) & (fm <= 2), (r <= 2) & (fm >= 3),
             (r <= 2) & (fm == 2), (r <= 2) & (fm <= 1)]
    names = [n for n, _ in SEGMENT_RULES]
    out = rfm.copy()
    out["Segment"] = np.select(conds, names, default="UNASSIGNED")
    return out


def validate_segments(seg: pd.DataFrame, min_segments: int = 4) -> None:
    if (seg["Segment"] == "UNASSIGNED").any():
        raise ValueError("Some customers were not assigned a segment.")
    if seg["CustomerID"].duplicated().any():
        raise ValueError("A customer appears in more than one segment row.")
    if seg["Segment"].nunique() < min_segments:
        raise ValueError(f"Fewer than {min_segments} segments populated.")


def segment_summary(seg: pd.DataFrame) -> pd.DataFrame:
    g = seg.groupby("Segment")
    s = pd.DataFrame({
        "Customers": g.size(), "Revenue": g["Monetary"].sum().round(2),
        "AvgRecency": g["Recency"].mean().round(1),
        "AvgFrequency": g["Frequency"].mean().round(2),
        "AvgMonetary": g["Monetary"].mean().round(2)})
    s = s.reindex(SEGMENT_ORDER)  # empty segments stay visible with zero customers
    s[["Customers", "Revenue"]] = s[["Customers", "Revenue"]].fillna(0)
    s["Customers"] = s["Customers"].astype(int)
    s["PctCustomers"] = (100 * s["Customers"] / s["Customers"].sum()).round(2)
    s["PctRevenue"] = (100 * s["Revenue"] / s["Revenue"].sum()).round(2)
    return s.reset_index(names="Segment")


def build_insights(seg: pd.DataFrame, summary: pd.DataFrame, is_sample: bool) -> str:
    total = seg["Monetary"].sum()
    s = summary.set_index("Segment")
    ranked = seg.sort_values(["Monetary", "CustomerID"], ascending=[False, True])
    top20 = ranked.head(max(1, int(round(0.2 * len(seg)))))["Monetary"].sum()
    at_risk = s.loc[["At Risk", "Cannot Lose Them"]]
    best = s["Revenue"].idxmax()
    lines = ["# Business Insights (auto-generated from the computed results)", ""]
    if is_sample:
        lines += ["> **SYNTHETIC SAMPLE DATA - illustrative only. Re-run on the real "
                  "UCI dataset for genuine findings.**", ""]
    lines += [
        f"- Customers analysed: **{len(seg):,}**; net revenue: **{total:,.2f}**.",
        f"- Top 20% of customers generate **{100*top20/total:.1f}%** of net revenue.",
        f"- Highest-revenue segment: **{best}** ({s.loc[best,'PctRevenue']:.1f}% of revenue, "
        f"{s.loc[best,'PctCustomers']:.1f}% of customers).",
        f"- Champions: {int(s.loc['Champions','Customers'])} customers, "
        f"{s.loc['Champions','PctRevenue']:.1f}% of revenue -> reward and retain.",
        f"- At Risk + Cannot Lose Them: {int(at_risk['Customers'].sum())} customers holding "
        f"{at_risk['Revenue'].sum():,.2f} revenue -> prioritise win-back campaigns.",
        f"- New Customers: {int(s.loc['New Customers','Customers'])} -> onboarding offers to "
        f"drive a second purchase.",
        f"- Lost + Hibernating: {int(s.loc[['Lost Customers','Hibernating'],'Customers'].sum())} "
        f"customers -> low-cost reactivation only.",
    ]
    return "\n".join(lines) + "\n"
