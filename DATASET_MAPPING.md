# Dataset Mapping – Amazon.csv

Audit facts (computed from the actual file): 100,000 rows x 20 columns, one row per order,
2020-01-01 to 2024-12-29, 43,233 unique CustomerIDs, no missing values, no duplicate rows.

## Column mapping
| Project need | CSV column | Notes |
|---|---|---|
| Customer identifier | `CustomerID` | Reliable key. `CustomerName` is NOT (29,643 IDs have >1 name). |
| Transaction date | `OrderDate` | Parse as datetime. |
| Order id | `OrderID` | Unique. Used for Frequency (count of orders). |
| Monetary | `TotalAmount` | Sum per customer over valid orders (Delivered, Shipped, Pending). |
| Order validity | `OrderStatus` | Exclude `Cancelled` and `Returned` from RFM/churn. |
| Behaviour features | `Quantity`, `Discount`, `PaymentMethod`, `Country` | Candidate churn features. |
| Product analysis | `ProductName`, `Category`, `Brand` | **Caution:** every product appears under all 6 categories; Category is unreliable. |
| Geography | `City`, `State`, `Country` | State/Country combinations are inconsistent; use Country only with a caveat. |

## Feasibility
| Objective | Status |
|---|---|
| Cleaning, EDA | Feasible |
| RFM and K-Means (4+ segments) | Feasible |
| Churn with 60-day / 30-day horizon | **Not defensible** (median gap between a customer's orders is 339 days; ~93% would be "churned") |
| Churn with adjusted definition below | Feasible; model performance unknown until trained |

## Adjusted churn definition (documented deviation from the brief)
- Observation cutoff: `2023-12-29`. Features use only orders on or before this date.
- Eligible customers: at least one valid order in the 365 days up to the cutoff.
- Label `churn = 1` if the customer has NO valid order in the next 365 days (to 2024-12-28).
- Measured churn rate on this data: about 68%.
- Leakage rule: no feature may use any order after the cutoff.

## Honesty notes
- The data appears synthetic (near-uniform, independent columns). Predictive signal may be weak.
- If ROC-AUC < 0.75, report the true value and explain; never tune on the test set to hit the target.
- No IDs, dates or labels are invented.
