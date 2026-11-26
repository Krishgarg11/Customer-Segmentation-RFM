"""Draws the four project diagrams with matplotlib. Run from project root:
    python diagrams/generate_diagrams.py
Content mirrors the actual files in src/, sql/, powerbi/ and tests/."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Ellipse, Rectangle

OUT = Path(__file__).resolve().parent
NAVY, BLUE, GREEN, ORANGE, GREY, LIGHT = "#1F3A5F", "#4A90D9", "#1B7F5C", "#F2A541", "#8E9AAF", "#EEF2F8"
plt.rcParams["font.family"] = "DejaVu Sans"


def canvas(w, h, title, sub=None):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, 100); ax.set_ylim(0, 100 * h / w); ax.axis("off")
    ax.text(50, 100 * h / w - 2.2, title, ha="center", va="center", fontsize=15, fontweight="bold", color=NAVY)
    if sub:
        ax.text(50, 100 * h / w - 5.2, sub, ha="center", va="center", fontsize=8.5, color="#555", style="italic")
    return fig, ax


def box(ax, x, y, w, h, text, fc=LIGHT, ec=NAVY, fs=8.5, bold=False, ls="-", tc="#111", r=0.8):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=1.4, ls=ls))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            fontweight="bold" if bold else "normal", color=tc, linespacing=1.35)


def arrow(ax, p, q, label=None, color=NAVY, ls="-", off=(0, 0.9), fs=7.5, rad=0.0):
    ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="-|>", color=color, lw=1.5, ls=ls,
                                                      connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0))
    if label:
        ax.text((p[0] + q[0]) / 2 + off[0], (p[1] + q[1]) / 2 + off[1], label, ha="center", fontsize=fs, color="#333")


def header(ax, x, y, w, text, color=NAVY):
    ax.add_patch(Rectangle((x, y), w, 3, fc=color, ec=color))
    ax.text(x + w / 2, y + 1.5, text, ha="center", va="center", color="white", fontsize=9, fontweight="bold")


# ---------------------------------------------------------------- 1. system architecture
def architecture():
    fig, ax = canvas(16, 11.5, "System Architecture", "Solid = implemented and run  |  Dashed = scripts/guides provided, not executed (Oracle) or not built (Power BI .pbix)")
    d = 9  # vertical offset for the left/middle columns
    header(ax, 2, 41 + d, 15, "1. DATA SOURCE")
    box(ax, 2, 27 + d, 15, 14, "UCI Online Retail\n(.xlsx / .csv)\n\nsample_online_retail.csv\n(SYNTHETIC, 12,140 rows)", fs=7.8)
    header(ax, 22, 41 + d, 30, "2. PYTHON PIPELINE  (src/)")
    mods = ["data_loader.py - load + schema check", "cleaning.py - 7 rules + audit log", "rfm.py - R, F, M + NTILE(5)",
            "segmentation.py - 8 rules + summary", "eda.py - 8 figures", "pipeline.py - orchestrates all steps"]
    for i_, m in enumerate(mods):
        box(ax, 22.5, 36.4 + d - i_ * 4.8, 29, 4.1, m, fs=7.6, fc="white")
    ax.add_patch(Rectangle((22, 11.5 + d), 30, 29.5, fc="none", ec=NAVY, lw=1.4))
    header(ax, 57, 41 + d, 16, "3. PROCESSED CSVs")
    box(ax, 57, 21 + d, 16, 20, "dataset/processed/\n\ncleaned_transactions\ncustomer_rfm\ncustomer_segments\nsegment_summary\ndata_quality_report", fs=7.8)
    box(ax, 57, 8 + d, 16, 10, "reports/\nfigures (8 PNG)\nbusiness_insights.md", fs=7.6, ec=GREEN)
    # consumers of the processed CSVs
    header(ax, 79, 60, 19, "4a. MYSQL 8  (sql/mysql/)", GREEN)
    box(ax, 79, 49, 19, 11, "schema + load + independent\nNTILE scoring in SQL;\nreconciles 400 customers\nLIVE-VERIFIED: 0 mismatches", fs=7.2, ec=GREEN, fc="#E8F5EE")
    header(ax, 79, 46, 19, "4b. ORACLE SQL  (sql/)", GREY)
    box(ax, 79, 35, 19, 11, "SQL*Loader staging, star\nschema, NTILE scoring,\nviews, analysis queries, Q12\n(NOT executed on Oracle)", fs=7.2, ec=GREY, ls="--")
    header(ax, 79, 32, 19, "4c. STREAMLIT DASHBOARD", NAVY)
    box(ax, 79, 21, 19, 11, "powerbi/dashboard_app/\n3 pages, Country + Segment\nfilters; 7 screenshots in\nscreenshots/dashboard/", fs=7.2)
    header(ax, 79, 18, 19, "4d. POWER BI  (powerbi/)", GREY)
    box(ax, 79, 7, 19, 11, "Power Query import (M),\nstar-schema model + DAX\nguides only; no .pbix built", fs=7.2, ec=GREY, ls="--")
    # testing
    box(ax, 22, 2.0, 30, 8.5, "TESTING: 20 unittest cases (20/20 pass)\nmanual check (20 + 400 customers)  |  SQLite window-logic cross-check\nlive MySQL 8 reconciliation (PASS)", fs=7.0, ec=GREEN, fc="#E8F5EE")
    arrow(ax, (17, 34 + d), (22, 34 + d)); arrow(ax, (52, 31 + d), (57, 31 + d)); arrow(ax, (52, 15 + d), (57, 13 + d))
    arrow(ax, (73, 49), (79, 54.5), color=GREEN)
    arrow(ax, (73, 45), (79, 40.5), ls="--", color=GREY)
    arrow(ax, (73, 40), (79, 26.5))
    arrow(ax, (73, 34), (79, 12.5), ls="--", color=GREY)
    arrow(ax, (37, 10), (37, 11.5 + d), color=GREEN)
    fig.savefig(OUT / "system_architecture.png", dpi=170, bbox_inches="tight", facecolor="white"); plt.close(fig)


# ---------------------------------------------------------------- 2. data flow diagram (L0 + L1)
def dfd():
    fig, ax = canvas(16, 13, "Data Flow Diagram - Level 0 and Level 1")
    H = 100 * 13 / 16
    ax.text(2, H - 6.5, "LEVEL 0 (context diagram)", fontsize=10, fontweight="bold", color=BLUE)
    box(ax, 3, H - 20, 17, 8, "External entity:\nData source\n(Online Retail file)", fc="white", fs=8)
    ax.add_patch(Ellipse((50, H - 16), 26, 12, fc=LIGHT, ec=NAVY, lw=1.6))
    ax.text(50, H - 16, "0\nCustomer Segmentation\nSystem", ha="center", va="center", fontsize=9, fontweight="bold")
    box(ax, 80, H - 20, 17, 8, "External entity:\nAnalyst / Business\nuser", fc="white", fs=8)
    arrow(ax, (20, H - 16), (37, H - 16), "raw transactions", off=(0, 1))
    arrow(ax, (63, H - 16), (80, H - 16), "segments, KPIs,\ninsights, dashboard data", off=(0, 1.3))
    ax.plot([2, 98], [H - 28, H - 28], color=GREY, ls=":", lw=1)
    y0 = H - 33
    ax.text(2, y0, "LEVEL 1 (decomposition of process 0)", fontsize=10, fontweight="bold", color=BLUE)
    yc = y0 - 12
    box(ax, 2, yc - 3.5, 10, 7, "Data source\n(raw file)", fc="white", fs=7.4)
    cx = [22, 40, 58, 76]
    names = [("1.0", "Load &\nvalidate"), ("2.0", "Clean\ntransactions"), ("3.0", "Compute RFM\n+ NTILE(5)"), ("4.0", "Assign\nsegments")]
    for x, (n, t) in zip(cx, names):
        ax.add_patch(Ellipse((x, yc), 12, 10, fc=LIGHT, ec=NAVY, lw=1.5))
        ax.text(x, yc, f"{n}\n{t}", ha="center", va="center", fontsize=7.4, fontweight="bold")
    arrow(ax, (12, yc), (16, yc), "raw", off=(0, 1.1), fs=7)
    for i, l in enumerate(["valid rows", "clean lines", "R, F, M"]):
        arrow(ax, (cx[i] + 6, yc), (cx[i + 1] - 6, yc), l, off=(0, 1.1), fs=6.8)
    # data stores
    sy = yc - 22
    stores = [(30, 20, "D1  cleaned_transactions.csv\n+ data_quality_report.csv"), (52, 16, "D2  customer_rfm.csv"),
              (70, 28, "D3  customer_segments.csv\n+ segment_summary.csv")]
    for x, w, t in stores:
        ax.add_patch(Rectangle((x, sy), w, 6, fc="white", ec=NAVY, lw=1.4))
        ax.text(x + w / 2, sy + 3, t, ha="center", va="center", fontsize=7)
    arrow(ax, (40, yc - 5), (40, sy + 6), color=GREEN); arrow(ax, (58, yc - 5), (58, sy + 6), color=GREEN)
    arrow(ax, (76, yc - 5), (80, sy + 6), color=GREEN)
    ax.add_patch(Ellipse((14, sy + 3), 20, 9, fc=LIGHT, ec=NAVY, lw=1.5))
    ax.text(14, sy + 3, "5.0 Generate\nfigures + insights", ha="center", va="center", fontsize=7.4, fontweight="bold")
    arrow(ax, (30, sy + 3), (24, sy + 3), "reads D1-D3", color=GREEN, off=(0, 1.1), fs=6.8)
    box(ax, 2, sy - 12, 24, 6.5, "Analyst: 8 figures (PNG),\nbusiness_insights.md", fc="white", fs=7.2)
    arrow(ax, (14, sy - 1.5), (14, sy - 5.5))
    box(ax, 50, sy - 12, 47, 6.5, "MySQL 8 (live-verified), Oracle SQL (not executed), Streamlit and\nPower BI guides read the processed CSVs", fc="white", ec=GREY, ls="--", fs=7.2)
    arrow(ax, (80, sy), (80, sy - 5.5), ls="--", color=GREY, label="CSV import", off=(5, 0), fs=6.8)
    fig.savefig(OUT / "data_flow_diagram.png", dpi=170, bbox_inches="tight", facecolor="white"); plt.close(fig)


# ---------------------------------------------------------------- 3. ER diagram
def entity(ax, x, y, w, name, attrs):
    rh = 2.7
    h = 3.4 + rh * len(attrs)
    ax.add_patch(Rectangle((x, y - h), w, h, fc="white", ec=NAVY, lw=1.5))
    header(ax, x, y - 3.4, w, name)
    for i, (a, tag) in enumerate(attrs):
        yy = y - 3.4 - rh * (i + 0.55)
        ax.text(x + 1, yy, a, fontsize=7.6, va="center", fontweight="bold" if tag == "PK" else "normal")
        ax.text(x + w - 1, yy, tag, fontsize=7, va="center", ha="right", color=ORANGE if "FK" in tag else GREEN)
    return h


def er():
    fig, ax = canvas(16, 10.5, "Entity-Relationship Diagram (Oracle schema in sql/create_tables.sql)",
                     "Logical design only - script not executed on an Oracle instance in the build environment")
    H = 100 * 10.5 / 16
    entity(ax, 4, H - 10, 24, "CUSTOMERS", [("customer_id  NUMBER(10)", "PK"), ("country  VARCHAR2(60)", "")])
    entity(ax, 4, H - 36, 24, "PRODUCTS", [("stock_code  VARCHAR2(30)", "PK"), ("description  VARCHAR2(400)", "")])
    entity(ax, 38, H - 10, 28, "TRANSACTIONS", [("line_id  NUMBER(10)", "PK"), ("invoice_no  VARCHAR2(20)", ""), ("stock_code  VARCHAR2(30)", "FK"),
        ("customer_id  NUMBER(10)", "FK"), ("quantity  NUMBER(10)", ""), ("invoice_date  DATE", ""), ("unit_price  NUMBER(12,4)", ""),
        ("line_total  NUMBER(14,2)", ""), ("transaction_type  PURCHASE|REFUND", "")])
    entity(ax, 74, H - 10, 24, "CUSTOMER_RFM", [("customer_id  NUMBER(10)", "PK,FK"), ("last_purchase_date  DATE", ""), ("recency  NUMBER(6)", ""),
        ("frequency  NUMBER(6)", ""), ("gross_sales  NUMBER(14,2)", ""), ("refund_amount  NUMBER(14,2)", ""), ("monetary  NUMBER(14,2)", ""),
        ("r_score, f_score, m_score  1-5", ""), ("rfm_score  VARCHAR2(3)", ""), ("fm_score  NUMBER(1)", ""), ("segment  (8 allowed values)", "")])
    entity(ax, 74, H - 50, 24, "RFM_PARAMS", [("snapshot_date  DATE", "")])
    ax.text(86, H - 61, "stand-alone parameter table\n(one row: snapshot date)", ha="center", fontsize=7, color="#555")
    # relationships
    arrow(ax, (28, H - 14), (38, H - 22), color=NAVY); ax.text(29, H - 15, "1", fontsize=9, fontweight="bold"); ax.text(35.5, H - 21.5, "N", fontsize=9, fontweight="bold")
    ax.text(30.2, H - 19.2, "places", fontsize=7.5, style="italic", rotation=-38)
    arrow(ax, (28, H - 40), (38, H - 27), color=NAVY); ax.text(29, H - 39, "1", fontsize=9, fontweight="bold"); ax.text(35.5, H - 27.8, "N", fontsize=9, fontweight="bold")
    ax.text(30.6, H - 33.5, "appears in", fontsize=7.5, style="italic", rotation=42)
    ax.plot([16, 16, 86, 86], [H - 10, H - 7.6, H - 7.6, H - 10], color=NAVY, lw=1.5)
    ax.text(51, H - 9.0, "is scored as  (1 : 1)", fontsize=7.5, style="italic", ha="center", color=NAVY)
    ax.text(14.6, H - 9.6, "1", fontsize=9, fontweight="bold"); ax.text(87, H - 9.6, "1", fontsize=9, fontweight="bold")
    # staging note
    box(ax, 38, H - 58, 28, 12, "Staging tables (load only):\nSTG_CLEANED_TRANSACTIONS\nSTG_PY_SEGMENTS (Python results,\nused for reconciliation query Q12)", fs=7.3, ec=GREY, ls="--")
    ax.text(51, H - 61.5, "Views for Power BI: v_customer_segments, v_segment_summary, v_transactions_enriched,\nv_monthly_revenue, v_top10_customers", ha="center", fontsize=7, color="#444")
    ax.text(4, H - 49, "Constraints: PURCHASE => quantity > 0; REFUND => quantity < 0;\nunit_price > 0; scores between 1 and 5.", fontsize=7.2, color="#444", va="top")
    fig.savefig(OUT / "er_diagram.png", dpi=170, bbox_inches="tight", facecolor="white"); plt.close(fig)


# ---------------------------------------------------------------- 4. RFM workflow
def workflow():
    fig, ax = canvas(16, 11.5, "RFM Analysis Workflow", "Logic identical in src/rfm.py + src/segmentation.py and sql/rfm_analysis.sql")
    H = 100 * 11.5 / 16
    steps = [("cleaned_transactions\n(PURCHASE + REFUND lines)", LIGHT), ("Split: PURCHASE lines / REFUND lines", LIGHT),
             ("Snapshot date =\nmax purchase date + 1 day", LIGHT),
             ("Recency = snapshot - last purchase\nFrequency = distinct PURCHASE invoices\nMonetary = SUM(LineTotal), purchases + refunds", "#E3EEFA"),
             ("NTILE(5) scores, ties broken by CustomerID ASC\nR: Recency DESC (recent = 5) | F: Frequency ASC | M: Monetary ASC", "#E3EEFA"),
             ("RFM_Score = R||F||M      FM = FLOOR((F + M) / 2)", "#E3EEFA"),
             ("Assign segment: 8 rules, evaluated top-down, first match wins", "#E8F5EE"),
             ("Validate: 1 segment per customer, >= 4 segments populated\nOutputs: customer_rfm.csv, customer_segments.csv, segment_summary.csv", "#E8F5EE")]
    y = H - 9; bh = 5.6
    for i, (t, fc) in enumerate(steps):
        box(ax, 4, y - bh, 54, bh, f"{i + 1}.  " + t, fc=fc, fs=7.8, bold=(i in (0, 7)))
        if i < len(steps) - 1:
            arrow(ax, (31, y - bh), (31, y - bh - 1.9))
        y -= bh + 1.9
    # rules panel
    header(ax, 62, H - 12, 36, "SEGMENT RULES (priority order)")
    rules = [("1 Champions", "R >= 4 and FM >= 4", "#1B7F5C"), ("2 Cannot Lose Them", "R = 1 and FM >= 4", "#E8743B"),
             ("3 New Customers", "R >= 4 and Frequency = 1", "#4A90D9"), ("4 Loyal Customers", "R >= 3 and FM >= 3", "#4FA67A"),
             ("5 Potential Loyalists", "R >= 3 and FM <= 2", "#9BCB8F"), ("6 At Risk", "R <= 2 and FM >= 3", "#F2A541"),
             ("7 Hibernating", "R <= 2 and FM = 2", "#8E9AAF"), ("8 Lost Customers", "R <= 2 and FM <= 1", "#C0392B")]
    for i, (n, r, c) in enumerate(rules):
        yy = H - 12 - 4.9 * (i + 1)
        ax.add_patch(Rectangle((62, yy), 36, 4.5, fc="white", ec=c, lw=1.5))
        ax.add_patch(Rectangle((62, yy), 1.6, 4.5, fc=c, ec=c))
        ax.text(65, yy + 2.25, n, fontsize=8, va="center", fontweight="bold")
        ax.text(97, yy + 2.25, r, fontsize=7.6, va="center", ha="right", color="#333")
    ax.text(80, H - 12 - 4.9 * 9 - 1, "R = R_Score, FM = FLOOR((F_Score + M_Score)/2)", ha="center", fontsize=7.2, color="#555")
    fig.savefig(OUT / "rfm_workflow.png", dpi=170, bbox_inches="tight", facecolor="white"); plt.close(fig)


if __name__ == "__main__":
    architecture(); dfd(); er(); workflow()
    print("diagrams written to", OUT)
