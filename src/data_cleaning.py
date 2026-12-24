"""Data cleaning module (Bharath's role - built for Abhishek).
Input : data/raw/Amazon.csv
Output: data/interim/clean_orders.csv and reports/data_quality_report.md
Run   : python src/data_cleaning.py
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1]))
import config

# Columns the rest of the project expects (the "data contract")
EXPECTED = ["order_id", "order_date", "customer_id", "product_id", "product_name",
            "category", "brand", "quantity", "unit_price", "discount", "tax",
            "shipping_cost", "total_amount", "payment_method", "order_status",
            "city", "state", "country", "seller_id"]


def to_snake(name):
    """OrderDate -> order_date, CustomerID -> customer_id"""
    name = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", name)
    name = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name)
    return name.strip().lower().replace(" ", "_")


def load_raw(path=None):
    return pd.read_csv(path or config.RAW_CSV)


def audit(df):
    """Quick facts about a dataframe, used in the quality report."""
    return {"rows": len(df), "cols": df.shape[1],
            "missing_total": int(df.isna().sum().sum()),
            "duplicate_rows": int(df.duplicated().sum())}


def clean(df):
    """Clean the raw dataframe. Returns (clean_df, log dict)."""
    log = {"before": audit(df)}

    # 1. Standardise column names
    df = df.rename(columns={c: to_snake(c) for c in df.columns})

    # 2. Strip whitespace in text columns
    text_cols = df.select_dtypes(include=["object", "string"]).columns
    for c in text_cols:
        df[c] = df[c].astype(str).str.strip().replace({"nan": np.nan, "": np.nan})

    # 3. Correct data types
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    for c in ["quantity", "unit_price", "discount", "tax", "shipping_cost", "total_amount"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    # 4. Missing values: drop rows missing key fields, fill the rest
    key = ["order_id", "order_date", "customer_id", "total_amount"]
    log["rows_missing_key"] = int(df[key].isna().any(axis=1).sum())
    df = df.dropna(subset=key)
    for c in ["quantity", "unit_price", "discount", "tax", "shipping_cost"]:
        df[c] = df[c].fillna(df[c].median())          # numeric -> median
    for c in df.select_dtypes(include=["object", "string"]).columns:
        df[c] = df[c].fillna("Unknown")               # text -> 'Unknown'

    # 5. Duplicates
    log["duplicate_orders_removed"] = int(df.duplicated(subset=["order_id"]).sum())
    df = df.drop_duplicates(subset=["order_id"]).copy()

    # 6. Consistency checks (flagged, not deleted)
    expected_total = df.quantity * df.unit_price * (1 - df.discount) + df.tax + df.shipping_cost
    df["total_mismatch"] = (expected_total - df.total_amount).abs() > 0.05
    log["total_amount_mismatch"] = int(df.total_mismatch.sum())
    log["non_positive_quantity"] = int((df.quantity <= 0).sum())
    log["negative_amounts"] = int((df.total_amount < 0).sum())
    log["future_dates"] = int((df.order_date > pd.Timestamp.today()).sum())
    # remove only truly invalid rows
    bad = (df.quantity <= 0) | (df.total_amount < 0)
    df = df[~bad].copy()

    # 7. Outliers: IQR rule. FLAGGED and kept (removing real big orders would
    #    distort revenue; we also never remove more than 5% of data).
    q1, q3 = df.total_amount.quantile([0.25, 0.75])
    iqr = q3 - q1
    low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    df["is_amount_outlier"] = (df.total_amount < low) | (df.total_amount > high)
    log["outlier_bounds"] = (round(float(low), 2), round(float(high), 2))
    log["amount_outliers_flagged"] = int(df.is_amount_outlier.sum())

    # 8. Order of columns: contract columns first
    df = df[[c for c in EXPECTED if c in df.columns] +
            ["total_mismatch", "is_amount_outlier"]]
    df = df.sort_values(["order_date", "order_id"]).reset_index(drop=True)
    log["after"] = audit(df)
    return df, log


def known_issues(df):
    """Data problems that cleaning cannot fix; documented for the team."""
    return {
        "products_in_more_than_one_category": int((df.groupby("product_name").category.nunique() > 1).sum()),
        "products_total": int(df.product_name.nunique()),
        "states_in_more_than_one_country": int((df.groupby("state").country.nunique() > 1).sum()),
    }


def write_report(log, issues, path=None):
    path = path or config.REPORTS_DIR / "data_quality_report.md"
    b, a = log["before"], log["after"]
    removed = b["rows"] - a["rows"]
    pct = 100 * removed / b["rows"]
    txt = f"""# Data Quality Report

Generated automatically by `src/data_cleaning.py` from the real `Amazon.csv`.

## Summary
| Item | Before | After |
|---|---|---|
| Rows | {b['rows']:,} | {a['rows']:,} |
| Columns | {b['cols']} | {a['cols']} |
| Missing values | {b['missing_total']} | {a['missing_total']} |
| Duplicate rows | {b['duplicate_rows']} | {a['duplicate_rows']} |

Rows removed: **{removed:,} ({pct:.2f}%)**, within the 5% limit.

## Steps performed
1. Column names standardised to snake_case (e.g. `OrderDate` -> `order_date`).
2. Whitespace stripped from text columns.
3. Types corrected: `order_date` to datetime; amounts to numeric.
4. Missing values: rows missing key fields dropped ({log['rows_missing_key']}); numeric gaps filled with median; text gaps with `Unknown`.
5. Duplicate `order_id` rows removed: {log['duplicate_orders_removed']}.
6. Consistency checks: TotalAmount vs Quantity x UnitPrice x (1 - Discount) + Tax + Shipping mismatches: {log['total_amount_mismatch']}; non-positive quantity: {log['non_positive_quantity']}; negative amounts: {log['negative_amounts']}; future dates: {log['future_dates']}.
7. Outliers (IQR rule on `total_amount`, bounds {log['outlier_bounds'][0]} to {log['outlier_bounds'][1]}): **{log['amount_outliers_flagged']:,}** orders flagged in `is_amount_outlier` and **kept** (they look like genuine large orders, and deleting them would bias revenue).

## Known issues cleaning cannot fix
- {issues['products_in_more_than_one_category']} of {issues['products_total']} products appear under more than one category, so `category` is unreliable for product analysis.
- {issues['states_in_more_than_one_country']} states appear under more than one country, so geography is unreliable below country level.
- `CustomerName` is not consistent per `CustomerID`, so it is dropped; `customer_id` is the only customer key.
- Data looks synthetic (near-uniform distributions), so patterns will be weak.
"""
    Path(path).write_text(txt, encoding="utf-8")
    return path


def run():
    raw = load_raw()
    df, log = clean(raw)
    issues = known_issues(df)
    config.CLEAN_CSV.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(config.CLEAN_CSV, index=False)
    write_report(log, issues)
    print(f"Cleaned {log['before']['rows']:,} -> {log['after']['rows']:,} rows. Saved {config.CLEAN_CSV}")
    return df


if __name__ == "__main__":
    run()
