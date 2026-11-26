"""Visualisations (8 figures) saved as PNG."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from .config import SEGMENT_ORDER

sns.set_theme(style="whitegrid")
PALETTE = dict(zip(SEGMENT_ORDER, sns.color_palette("tab10", len(SEGMENT_ORDER))))


def _save(fig, fig_dir, name):
    fig_dir.mkdir(parents=True, exist_ok=True)
    path = fig_dir / f"{name}.png"
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
    return path


def plot_all(clean, seg, summary, fig_dir):
    paths = []
    colors = [PALETTE[s] for s in summary["Segment"]]

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(summary["Segment"], summary["Customers"], color=colors)
    ax.set(title="Customers per Segment", ylabel="Customers")
    ax.tick_params(axis="x", rotation=35)
    paths.append(_save(fig, fig_dir, "01_segment_customer_count"))

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(summary["Segment"], summary["Revenue"], color=colors)
    ax.set(title="Net Revenue per Segment", ylabel="Net revenue")
    ax.tick_params(axis="x", rotation=35)
    paths.append(_save(fig, fig_dir, "02_segment_revenue"))

    pos = summary[summary["Revenue"] > 0]
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.pie(pos["Revenue"], labels=pos["Segment"], autopct="%1.1f%%", startangle=90,
           colors=[PALETTE[s] for s in pos["Segment"]], wedgeprops=dict(width=0.45))
    ax.set_title("Revenue Contribution by Segment")
    paths.append(_save(fig, fig_dir, "03_revenue_share_donut"))

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))
    sns.histplot(seg["Recency"], bins=30, ax=axes[0], color="#4c72b0")
    axes[0].set_title("Recency (days)")
    sns.histplot(seg["Frequency"].clip(upper=seg["Frequency"].quantile(0.99)), bins=20,
                 ax=axes[1], color="#55a868")
    axes[1].set_title("Frequency (orders, clipped at p99)")
    sns.histplot(seg["Monetary"].clip(upper=seg["Monetary"].quantile(0.99)), bins=30,
                 ax=axes[2], color="#c44e52")
    axes[2].set_title("Monetary (clipped at p99)")
    paths.append(_save(fig, fig_dir, "04_rfm_distributions"))

    monthly = clean.groupby(clean["InvoiceDate"].dt.to_period("M"))["LineTotal"].sum()
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(monthly.index.astype(str), monthly.values, marker="o")
    ax.set(title="Monthly Net Revenue (purchases - refunds)", ylabel="Net revenue")
    ax.tick_params(axis="x", rotation=45)
    paths.append(_save(fig, fig_dir, "05_monthly_revenue_trend"))

    heat = seg.pivot_table(index="R_Score", columns="F_Score", values="Monetary",
                           aggfunc="mean").sort_index(ascending=False)
    fig, ax = plt.subplots(figsize=(7, 5.5))
    sns.heatmap(heat, annot=True, fmt=".0f", cmap="YlGnBu", ax=ax)
    ax.set_title("Average Monetary by R and F Score")
    paths.append(_save(fig, fig_dir, "06_rfm_heatmap"))

    top = seg.sort_values(["Monetary", "CustomerID"], ascending=[False, True]).head(10)
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(top["CustomerID"].astype(str)[::-1], top["Monetary"][::-1], color="#4c72b0")
    ax.set(title="Top 10 Customers by Net Monetary Value", xlabel="Net revenue",
           ylabel="CustomerID")
    paths.append(_save(fig, fig_dir, "07_top10_customers"))

    order = [s for s in SEGMENT_ORDER if s in set(seg["Segment"])]
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.boxplot(data=seg, x="Segment", y="Monetary", order=order, ax=ax,
                palette=PALETTE, hue="Segment", legend=False)
    ax.set_yscale("symlog")
    ax.set_title("Monetary Value by Segment (symlog scale)")
    ax.tick_params(axis="x", rotation=35)
    paths.append(_save(fig, fig_dir, "08_monetary_by_segment_boxplot"))
    return paths
