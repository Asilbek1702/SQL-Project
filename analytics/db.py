from __future__ import annotations

from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine


ROOT_DIR = Path(__file__).resolve().parents[1]
DB_PATH = ROOT_DIR / "data" / "db.sqlite3"


def get_engine(db_path: Path = DB_PATH):
    return create_engine(f"sqlite:///{db_path}")


def load_table(table_name: str, db_path: Path = DB_PATH) -> pd.DataFrame:
    return pd.read_sql_table(table_name, get_engine(db_path))


def load_sales_data(db_path: Path = DB_PATH) -> pd.DataFrame:
    query = """
    SELECT
      o.id AS order_id,
      o.user_id,
      o.product_id,
      o.quantity,
      o.order_date,
      o.status,
      u.name AS customer_name,
      u.age,
      u.city,
      u.registration_date,
      p.name AS product_name,
      p.category,
      p.price,
      p.stock,
      o.quantity * p.price AS revenue
    FROM orders o
    JOIN users u ON u.id = o.user_id
    JOIN products p ON p.id = o.product_id
    """
    df = pd.read_sql_query(query, get_engine(db_path), parse_dates=["order_date", "registration_date"])
    df["month"] = df["order_date"].dt.to_period("M").astype(str)
    df["weekday"] = df["order_date"].dt.day_name()
    return df


def completed_sales(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["status"].eq("completed")].copy()
