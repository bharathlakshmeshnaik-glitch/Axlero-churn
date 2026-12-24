# Team assignments and dependencies

| Member | Branch | Files owned | Needs input from | Produces for |
|---|---|---|---|---|
| Abhishek (Lead) | feature/abhishek-integration | config.py, database/*, src/database.py, src/data_integration.py, README.md, reports/project_architecture.md | everyone (integration) | everyone |
| Bharath | feature/bharath-cleaning | src/data_cleaning.py, notebooks/01_*, reports/data_quality_report.md | raw CSV | `data/interim/clean_orders.csv` |
| Laxmi | feature/laxmi-eda | src/eda.py, notebooks/03_*, reports/eda_insights.md | Bharath's clean file | insights, charts |
| Sony | feature/sony-segmentation | src/segmentation.py, notebooks/02_*, reports/customer_segments.md | Bharath's clean file | `data/processed/rfm_segments.csv` |
| Palvika | feature/palvika-ml | src/churn_model.py, src/model_evaluation.py, notebooks/04_*, models/, reports/model_evaluation.md | clean file, Sony's RFM (optional features) | `churn_predictions.csv`, model |
| Diya | feature/diya-dashboard | dashboard/*, reports/final_business_report.md, reports/business_recommendations.md | all processed CSVs | dashboard, final report |

## Shared data contract (column names must not change)
- `clean_orders.csv`: order_id, order_date, customer_id, product_id, product_name, category, brand, quantity, unit_price, discount, tax, shipping_cost, total_amount, payment_method, order_status, city, state, country, seller_id
- `rfm_segments.csv`: customer_id, recency, frequency, monetary, cluster, segment_name
- `churn_predictions.csv`: customer_id, churn_probability, churn_actual, risk_band

## Dependency order
Bharath → (Laxmi, Sony, Abhishek DB load) → Palvika → Diya. Abhishek reviews all pull requests.
