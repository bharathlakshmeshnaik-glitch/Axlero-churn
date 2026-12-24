"""PostgreSQL helpers (owner: Abhishek).
Credentials come from .env via config.py - never hard-code passwords."""
import sys
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text

sys.path.append(str(Path(__file__).resolve().parents[1]))
import config


def get_engine():
    """Build a SQLAlchemy engine using the psycopg (v3) driver."""
    d = config.DB
    url = f"postgresql+psycopg://{d['user']}:{d['password']}@{d['host']}:{d['port']}/{d['name']}"
    return create_engine(url)


def create_schema(engine):
    """Run database/schema.sql to create tables and indexes."""
    sql = (config.ROOT / "database" / "schema.sql").read_text()
    with engine.begin() as conn:
        conn.execute(text(sql))


def load_orders(engine, csv_path=None):
    """Load the cleaned CSV into the orders table (replaces existing rows)."""
    csv_path = csv_path or config.CLEAN_CSV
    df = pd.read_csv(csv_path, parse_dates=["order_date"])
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE orders"))
    df.to_sql("orders", engine, if_exists="append", index=False, chunksize=10000)
    return len(df)


def run_query(engine, sql):
    """Run a SELECT and return a DataFrame."""
    return pd.read_sql(text(sql), engine)


def main():
    eng = get_engine()
    create_schema(eng)
    print("Rows loaded:", load_orders(eng))
    print(run_query(eng, "SELECT COUNT(*) AS n, MIN(order_date), MAX(order_date) FROM orders"))


if __name__ == "__main__":
    main()
