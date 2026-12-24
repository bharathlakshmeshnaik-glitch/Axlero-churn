# Retail & E-commerce – Customer Segmentation and Churn Prediction

BTech team project: RFM analysis, K-Means segmentation and churn prediction on `Amazon.csv`
(100,000 orders, 43,233 customers, 2020–2024).

## Quick start
```bash
git clone <repo-url> && cd retail-customer-churn
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                  # then edit DB_PASSWORD
# place Amazon.csv in data/raw/ (not committed)
```

## Pipeline order
1. Validate and clean (`src/data_cleaning.py`) – Bharath
2. Load to PostgreSQL (`src/database.py`, `database/schema.sql`) – Abhishek
3. EDA (`src/eda.py`) – Laxmi
4. RFM and K-Means (`src/segmentation.py`) – Sony
5. Churn model (`src/churn_model.py`, `src/model_evaluation.py`) – Palvika
6. Dashboard export and reports – Diya
(`src/data_integration.py` runs everything, written by Abhishek in Week 1–4)

## Important: churn definition
The brief's 60-day rule is not valid for this data. See `DATASET_MAPPING.md`.

## Status
Done so far: architecture, cleaning, EDA, RFM segmentation. Remaining: churn model, dashboard data, final reports.
