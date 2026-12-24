"""Exploratory Data Analysis (Laxmi's role - built for Abhishek).
Input : data/interim/clean_orders.csv
Output: charts in reports/eda_visualizations/ and reports/eda_insights.md
Run   : python src/eda.py
Only valid orders (not Cancelled/Returned) are used for revenue figures.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")                      # draw charts without a screen
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

sys.path.append(str(Path(__file__).resolve().parents[1]))
import config

OUT = config.REPORTS_DIR / "eda_visualizations"
sns.set_theme(style="whitegrid")


def load():
    df = pd.read_csv(config.CLEAN_CSV, parse_dates=["order_date"])
    valid = df[~df.order_status.isin(config.EXCLUDED_STATUSES)].copy()
    return df, valid


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=130)
    plt.close(fig)


def make_charts(df, valid):
    # 1. Monthly revenue trend
    m = valid.groupby(valid.order_date.dt.to_period("M")).total_amount.sum()
    fig, ax = plt.subplots(figsize=(10, 4))
    m.index = m.index.to_timestamp()
    ax.plot(m.index, m.values / 1e6)
    ax.set(title="Monthly revenue (valid orders)", ylabel="Revenue (millions)", xlabel="")
    save(fig, "01_monthly_revenue.png")

    # 2. Order status
    fig, ax = plt.subplots(figsize=(6, 4))
    df.order_status.value_counts().plot.bar(ax=ax)
    ax.set(title="Orders by status", xlabel="", ylabel="Orders")
    save(fig, "02_order_status.png")

    # 3. Payment method
    fig, ax = plt.subplots(figsize=(8, 4))
    valid.payment_method.value_counts().plot.bar(ax=ax)
    ax.set(title="Orders by payment method", xlabel="", ylabel="Orders")
    save(fig, "03_payment_methods.png")

    # 4. Orders per customer
    opc = valid.groupby("customer_id").size()
    fig, ax = plt.subplots(figsize=(7, 4))
    opc.value_counts().sort_index().plot.bar(ax=ax)
    ax.set(title="How many orders each customer made", xlabel="Orders", ylabel="Customers")
    save(fig, "04_orders_per_customer.png")

    # 5. Order value distribution
    fig, ax = plt.subplots(figsize=(8, 4))
    sns.histplot(valid.total_amount, bins=50, ax=ax)
    ax.set(title="Order value distribution", xlabel="Total amount")
    save(fig, "05_order_value_distribution.png")

    # 6. Revenue by country
    fig, ax = plt.subplots(figsize=(8, 4))
    (valid.groupby("country").total_amount.sum().sort_values() / 1e6).plot.barh(ax=ax)
    ax.set(title="Revenue by country (millions)", ylabel="")
    save(fig, "06_revenue_by_country.png")

    # 7. Yearly orders
    fig, ax = plt.subplots(figsize=(6, 4))
    valid.groupby(valid.order_date.dt.year).size().plot.bar(ax=ax)
    ax.set(title="Valid orders per year", xlabel="", ylabel="Orders")
    save(fig, "07_orders_per_year.png")

    # 8. Correlation heatmap of numeric columns
    num = valid[["quantity", "unit_price", "discount", "tax", "shipping_cost", "total_amount"]]
    fig, ax = plt.subplots(figsize=(6, 5))
    sns.heatmap(num.corr(), annot=True, fmt=".2f", cmap="coolwarm", ax=ax)
    ax.set(title="Correlation of numeric columns")
    save(fig, "08_correlation_heatmap.png")


def insights(df, valid):
    """Compute facts from the data and write them to eda_insights.md."""
    opc = valid.groupby("customer_id").size()
    rev_c = valid.groupby("customer_id").total_amount.sum().sort_values(ascending=False)
    top10 = rev_c.head(int(len(rev_c) * 0.1)).sum() / rev_c.sum()
    yearly = valid.groupby(valid.order_date.dt.year).total_amount.sum()
    country = valid.groupby("country").total_amount.sum().sort_values(ascending=False)
    pay = valid.payment_method.value_counts(normalize=True)
    status = df.order_status.value_counts(normalize=True)
    mon = valid.groupby(valid.order_date.dt.month).total_amount.sum()
    corr = valid[["quantity", "unit_price", "discount", "tax", "shipping_cost", "total_amount"]].corr()["total_amount"].drop("total_amount")
    stats = valid.total_amount.describe()

    txt = f"""# EDA Insights

All numbers below are computed from the real data by `src/eda.py` (valid orders = not Cancelled/Returned).

## Descriptive statistics (order value)
mean {stats['mean']:.2f}, median {stats['50%']:.2f}, std {stats['std']:.2f}, min {stats['min']:.2f}, max {stats['max']:.2f}.
Valid orders: {len(valid):,} of {len(df):,}. Total valid revenue: {valid.total_amount.sum()/1e6:,.1f} million.

## Findings
1. **Status:** {status.get('Delivered',0):.1%} of orders are Delivered; cancelled + returned = {(status.get('Cancelled',0)+status.get('Returned',0)):.1%}.
2. **Trend:** yearly revenue (millions): {', '.join(f'{y}: {v/1e6:.1f}' for y, v in yearly.items())}. Revenue is roughly flat; there is no strong growth trend.
3. **Seasonality:** the strongest month is {int(mon.idxmax())} and the weakest is {int(mon.idxmin())} (month numbers); the gap is only {(mon.max()/mon.min()-1):.1%}, so seasonality is weak.
4. **Customers:** {len(opc):,} customers with valid orders; {(opc==1).mean():.1%} bought only once, {(opc>=3).mean():.1%} bought three or more times.
5. **Revenue concentration:** the top 10% of customers generate {top10:.1%} of revenue.
6. **Geography:** revenue share by country: {', '.join(f'{k} {v:.1%}' for k, v in (country/country.sum()).items())}.
7. **Payments:** share of valid orders: {', '.join(f'{k} {v:.1%}' for k, v in pay.items())}.
8. **Correlation with total amount:** {', '.join(f'{k} {v:.2f}' for k, v in corr.items())}. Price and quantity drive order value, as expected from the formula.

## Honest interpretation
Revenue is flat across years and months, and customers' buying patterns look random, which is typical of synthetic data. Business conclusions should be presented as demonstrations of the method, not as real market facts.

## Caveat
`category` and sub-country geography are unreliable (see data quality report), so no category-level insights are drawn.

Charts: `reports/eda_visualizations/`.
"""
    (config.REPORTS_DIR / "eda_insights.md").write_text(txt, encoding="utf-8")


def run():
    df, valid = load()
    make_charts(df, valid)
    insights(df, valid)
    print("EDA charts and insights written to reports/")


if __name__ == "__main__":
    run()
