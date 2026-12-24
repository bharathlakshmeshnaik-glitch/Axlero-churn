# EDA Insights

All numbers below are computed from the real data by `src/eda.py` (valid orders = not Cancelled/Returned).

## Descriptive statistics (order value)
mean 917.71, median 714.05, std 724.44, min 4.27, max 3534.98.
Valid orders: 93,923 of 100,000. Total valid revenue: 86.2 million.

## Findings
1. **Status:** 74.6% of orders are Delivered; cancelled + returned = 6.1%.
2. **Trend:** yearly revenue (millions): 2020: 17.4, 2021: 17.1, 2022: 17.2, 2023: 17.4, 2024: 17.0. Revenue is roughly flat; there is no strong growth trend.
3. **Seasonality:** the strongest month is 1 and the weakest is 2 (month numbers); the gap is only 13.6%, so seasonality is weak.
4. **Customers:** 42,404 customers with valid orders; 34.0% bought only once, 34.3% bought three or more times.
5. **Revenue concentration:** the top 10% of customers generate 26.3% of revenue.
6. **Geography:** revenue share by country: United States 70.0%, India 15.1%, Canada 5.8%, United Kingdom 4.9%, Australia 4.2%.
7. **Payments:** share of valid orders: Credit Card 35.0%, Debit Card 20.0%, UPI 15.1%, Amazon Pay 15.0%, Net Banking 9.9%, Cash on Delivery 4.9%.
8. **Correlation with total amount:** quantity 0.59, unit_price 0.72, discount -0.11, tax 0.78, shipping_cost 0.04. Price and quantity drive order value, as expected from the formula.

## Honest interpretation
Revenue is flat across years and months, and customers' buying patterns look random, which is typical of synthetic data. Business conclusions should be presented as demonstrations of the method, not as real market facts.

## Caveat
`category` and sub-country geography are unreliable (see data quality report), so no category-level insights are drawn.

Charts: `reports/eda_visualizations/`.
