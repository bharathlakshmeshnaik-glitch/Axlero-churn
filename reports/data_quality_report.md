# Data Quality Report

Generated automatically by `src/data_cleaning.py` from the real `Amazon.csv`.

## Summary
| Item | Before | After |
|---|---|---|
| Rows | 100,000 | 100,000 |
| Columns | 20 | 21 |
| Missing values | 0 | 0 |
| Duplicate rows | 0 | 0 |

Rows removed: **0 (0.00%)**, within the 5% limit.

## Steps performed
1. Column names standardised to snake_case (e.g. `OrderDate` -> `order_date`).
2. Whitespace stripped from text columns.
3. Types corrected: `order_date` to datetime; amounts to numeric.
4. Missing values: rows missing key fields dropped (0); numeric gaps filled with median; text gaps with `Unknown`.
5. Duplicate `order_id` rows removed: 0.
6. Consistency checks: TotalAmount vs Quantity x UnitPrice x (1 - Discount) + Tax + Shipping mismatches: 0; non-positive quantity: 0; negative amounts: 0; future dates: 0.
7. Outliers (IQR rule on `total_amount`, bounds -1172.42 to 2863.08): **1,360** orders flagged in `is_amount_outlier` and **kept** (they look like genuine large orders, and deleting them would bias revenue).

## Known issues cleaning cannot fix
- 50 of 50 products appear under more than one category, so `category` is unreliable for product analysis.
- 13 states appear under more than one country, so geography is unreliable below country level.
- `CustomerName` is not consistent per `CustomerID`, so it is dropped; `customer_id` is the only customer key.
- Data looks synthetic (near-uniform distributions), so patterns will be weak.
