"""Central configuration shared by ALL modules (owner: Abhishek).
Every script imports paths and constants from here so names never drift."""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
ROOT = Path(__file__).resolve().parent

RAW_CSV = ROOT / "data" / "raw" / "Amazon.csv"
CLEAN_CSV = ROOT / "data" / "interim" / "clean_orders.csv"
RFM_CSV = ROOT / "data" / "processed" / "rfm_segments.csv"
CHURN_FEATURES_CSV = ROOT / "data" / "processed" / "churn_features.csv"
CHURN_PREDICTIONS_CSV = ROOT / "data" / "processed" / "churn_predictions.csv"
MODELS_DIR = ROOT / "models"
REPORTS_DIR = ROOT / "reports"

# Orders with these statuses are not real revenue
EXCLUDED_STATUSES = ["Cancelled", "Returned"]

# Churn definition (see DATASET_MAPPING.md)
CHURN_CUTOFF_DATE = "2023-12-29"   # features use orders <= this date
CHURN_LOOKBACK_DAYS = 365          # customer must be active in this window
CHURN_HORIZON_DAYS = 365           # churn = no valid order in next 365 days
RANDOM_STATE = 42

DB = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5432"),
    "name": os.getenv("DB_NAME", "retail_churn"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", ""),
}
