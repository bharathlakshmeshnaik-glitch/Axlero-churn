"""Runs the full pipeline in order (owner: Abhishek).
Usage: python src/data_integration.py [--skip-db]
Stages whose module is not written yet are skipped with a message."""
import sys, argparse, importlib
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))
sys.path.append(str(Path(__file__).resolve().parent))
import config

# (stage name, module, function). Function names are the agreed contract.
STAGES = [
    ("Data cleaning", "data_cleaning", "run"),
    ("PostgreSQL load", "database", "main"),
    ("EDA", "eda", "run"),
    ("RFM + K-Means", "segmentation", "run"),
    ("Churn model", "churn_model", "run"),
    ("Model evaluation", "model_evaluation", "run"),
]


def validate_raw():
    """Stage 0: make sure the raw CSV exists and has required columns."""
    import pandas as pd
    if not config.RAW_CSV.exists():
        sys.exit(f"Missing {config.RAW_CSV}. Place Amazon.csv in data/raw/.")
    cols = set(pd.read_csv(config.RAW_CSV, nrows=1).columns)
    need = {"OrderID", "OrderDate", "CustomerID", "TotalAmount", "OrderStatus"}
    if need - cols:
        sys.exit(f"Raw CSV missing columns: {need - cols}")
    print("Dataset validation: OK")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-db", action="store_true")
    args = ap.parse_args()
    validate_raw()
    for name, mod, fn in STAGES:
        if args.skip_db and mod == "database":
            print(f"[skip] {name}"); continue
        try:
            m = importlib.import_module(mod)
        except ModuleNotFoundError:
            print(f"[skip] {name}: src/{mod}.py not available yet"); continue
        func = getattr(m, fn, None)
        if func is None:
            print(f"[skip] {name}: {mod}.{fn}() not defined yet"); continue
        print(f"[run ] {name}"); func()
    print("Pipeline finished.")


if __name__ == "__main__":
    main()
