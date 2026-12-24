# Project architecture

```
Amazon.csv -> data_cleaning -> clean_orders.csv -> PostgreSQL (orders table)
                                   |                    |
                                   +--> EDA             +--> extract_data.sql
                                   +--> RFM + K-Means -> rfm_segments.csv
                                   +--> Churn features -> model -> churn_predictions.csv
all processed CSVs -> Power BI dashboard -> final business report
```
Stages run in order via `src/data_integration.py`. All paths/constants come from `config.py`.
