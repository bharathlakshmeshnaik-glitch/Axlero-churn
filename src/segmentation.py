"""RFM + K-Means customer segmentation (Sony's role - built for Abhishek).
Input : data/interim/clean_orders.csv
Output: data/processed/rfm_segments.csv, charts, reports/customer_segments.md
Run   : python src/segmentation.py
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

sys.path.append(str(Path(__file__).resolve().parents[1]))
import config

OUT = config.REPORTS_DIR / "segmentation_visualizations"
MIN_SEGMENTS = 4          # project requirement: at least 4 segments
K_RANGE = range(2, 9)

ACTIONS = {
    "High-Value Loyal": "Reward them: loyalty tiers, early access to sales, referral bonuses. Do not discount heavily; they already buy.",
    "Recent Active": "Keep momentum: welcome series, cross-sell related products, encourage a second or third order soon.",
    "At-Risk": "Win back before they leave: personalised reminders, limited-time offers, ask for feedback.",
    "Low-Value Lapsed": "Low-cost reactivation only: a single email or a discount-coupon campaign; stop spending if they do not respond.",
}


def load_valid_orders():
    df = pd.read_csv(config.CLEAN_CSV, parse_dates=["order_date"])
    return df[~df.order_status.isin(config.EXCLUDED_STATUSES)].copy()


def compute_rfm(orders, reference_date=None):
    """Recency (days since last order), Frequency (orders), Monetary (total spend)."""
    ref = reference_date or (orders.order_date.max() + pd.Timedelta(days=1))
    rfm = orders.groupby("customer_id").agg(
        recency=("order_date", lambda s: (ref - s.max()).days),
        frequency=("order_id", "nunique"),
        monetary=("total_amount", "sum"),
    )
    return rfm


def scale(rfm):
    """log1p reduces skew, then StandardScaler gives each feature equal weight."""
    return StandardScaler().fit_transform(np.log1p(rfm[["recency", "frequency", "monetary"]]))


def evaluate_k(X):
    """Inertia (elbow) and silhouette score for each k."""
    rows = []
    for k in K_RANGE:
        km = KMeans(n_clusters=k, n_init=10, random_state=config.RANDOM_STATE).fit(X)
        sil = silhouette_score(X, km.labels_, sample_size=10000, random_state=config.RANDOM_STATE)
        rows.append({"k": k, "inertia": km.inertia_, "silhouette": sil})
    return pd.DataFrame(rows)


def choose_k(scores):
    """Among k >= MIN_SEGMENTS, take the SMALLEST k whose silhouette is within
    0.01 of the best (simpler segmentation when scores are practically tied)."""
    eligible = scores[scores.k >= MIN_SEGMENTS]
    near_best = eligible[eligible.silhouette >= eligible.silhouette.max() - 0.01]
    return int(near_best.k.min())


def name_segments(rfm):
    """Give each cluster a business name from its average R, F, M (rule based)."""
    prof = rfm.groupby("cluster")[["recency", "frequency", "monetary"]].mean()
    names, left = {}, set(prof.index)
    top = prof.loc[list(left)].monetary.idxmax(); names[top] = "High-Value Loyal"; left.discard(top)
    if left:
        rec = prof.loc[list(left)].recency.idxmin(); names[rec] = "Recent Active"; left.discard(rec)
    if left:
        low = prof.loc[list(left)].monetary.idxmin(); names[low] = "Low-Value Lapsed"; left.discard(low)
    for c in sorted(left):
        names[c] = "At-Risk" if "At-Risk" not in names.values() else f"Regular {c}"
    return names


def charts(rfm, scores, k):
    OUT.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    ax[0].plot(scores.k, scores.inertia, marker="o"); ax[0].set(title="Elbow method", xlabel="k", ylabel="Inertia")
    ax[1].plot(scores.k, scores.silhouette, marker="o", color="green")
    ax[1].axvline(k, ls="--", color="red"); ax[1].set(title="Silhouette score", xlabel="k")
    fig.tight_layout(); fig.savefig(OUT / "01_elbow_silhouette.png", dpi=130); plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 4))
    rfm.segment_name.value_counts().plot.barh(ax=ax); ax.set(title="Customers per segment", xlabel="Customers")
    fig.tight_layout(); fig.savefig(OUT / "02_segment_sizes.png", dpi=130); plt.close(fig)

    fig, axs = plt.subplots(1, 3, figsize=(14, 4))
    for a, col in zip(axs, ["recency", "frequency", "monetary"]):
        sns.boxplot(data=rfm, x="segment_name", y=col, ax=a, showfliers=False)
        a.set(title=col.title(), xlabel=""); a.tick_params(axis="x", rotation=30)
    fig.tight_layout(); fig.savefig(OUT / "03_rfm_by_segment.png", dpi=130); plt.close(fig)

    s = rfm.sample(min(6000, len(rfm)), random_state=config.RANDOM_STATE)
    fig, ax = plt.subplots(figsize=(7, 5))
    sns.scatterplot(data=s, x="recency", y="monetary", hue="segment_name", s=12, ax=ax)
    ax.set(title="Segments: recency vs monetary")
    fig.tight_layout(); fig.savefig(OUT / "04_scatter_recency_monetary.png", dpi=130); plt.close(fig)


def write_report(rfm, scores, k):
    prof = rfm.groupby("segment_name").agg(
        customers=("recency", "size"), avg_recency_days=("recency", "mean"),
        avg_orders=("frequency", "mean"), avg_spend=("monetary", "mean"),
        total_revenue=("monetary", "sum")).sort_values("avg_spend", ascending=False)
    prof["share_customers"] = prof.customers / prof.customers.sum()
    prof["share_revenue"] = prof.total_revenue / prof.total_revenue.sum()
    best_overall = scores.loc[scores.silhouette.idxmax()]
    sc = "\n".join(f"| {int(r.k)} | {r.inertia:,.0f} | {r.silhouette:.3f} |" for r in scores.itertuples())
    seg_rows = "\n".join(
        f"| {n} | {int(r.customers):,} | {r.share_customers:.1%} | {r.avg_recency_days:.0f} | {r.avg_orders:.2f} | {r.avg_spend:,.0f} | {r.share_revenue:.1%} |"
        for n, r in prof.iterrows())
    recs = "\n".join(f"### {n}\n{ACTIONS.get(n, 'Monitor and test targeted offers.')}\n" for n in prof.index)
    txt = f"""# Customer Segments

Generated by `src/segmentation.py` from the real data. Valid orders only. Reference date = day after last order.

## Method
1. RFM per customer: Recency (days since last order), Frequency (number of orders), Monetary (total spend).
2. `log1p` transform (RFM is right-skewed), then `StandardScaler`.
3. K-Means for k = 2..8, compared with inertia (elbow) and silhouette score.

| k | Inertia | Silhouette |
|---|---|---|
{sc}

**Choice of k = {k}.** The highest silhouette overall is k = {int(best_overall.k)} ({best_overall.silhouette:.3f}), but two groups are too coarse for marketing and the project needs at least {MIN_SEGMENTS} segments. Among k >= {MIN_SEGMENTS}, silhouette scores are nearly tied, so the smallest k within 0.01 of the best ({k}) was chosen because fewer segments are easier to act on. Silhouette values around 0.3 mean the clusters overlap: the segments are useful groupings, not sharply separated natural groups.

## Segment profiles
| Segment | Customers | % customers | Avg recency (days) | Avg orders | Avg spend | % revenue |
|---|---|---|---|---|---|---|
{seg_rows}

## Marketing recommendations
{recs}
## Limitations
- Data appears synthetic, so segments reflect spend and timing patterns, not real behaviour.
- Segment names are assigned by rules on cluster averages; always read them with the table above.
- Customers with one order have no frequency variation.

Charts: `reports/segmentation_visualizations/`.
"""
    (config.REPORTS_DIR / "customer_segments.md").write_text(txt, encoding="utf-8")


def run():
    orders = load_valid_orders()
    rfm = compute_rfm(orders)
    X = scale(rfm)
    scores = evaluate_k(X)
    k = choose_k(scores)
    km = KMeans(n_clusters=k, n_init=10, random_state=config.RANDOM_STATE).fit(X)
    rfm["cluster"] = km.labels_
    rfm["segment_name"] = rfm.cluster.map(name_segments(rfm))
    charts(rfm, scores, k)
    write_report(rfm, scores, k)
    config.RFM_CSV.parent.mkdir(parents=True, exist_ok=True)
    rfm.reset_index().to_csv(config.RFM_CSV, index=False)
    print(f"Segmented {len(rfm):,} customers into k={k}. Saved {config.RFM_CSV}")
    return rfm


if __name__ == "__main__":
    run()
