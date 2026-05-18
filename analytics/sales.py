from __future__ import annotations

import pandas as pd

from analytics.db import completed_sales, load_sales_data


def monthly_revenue(df: pd.DataFrame | None = None) -> pd.DataFrame:
    sales = completed_sales(df if df is not None else load_sales_data())
    result = sales.groupby("month", as_index=False)["revenue"].sum()
    result["mom_growth_pct"] = result["revenue"].pct_change().mul(100).round(2)
    return result.round({"revenue": 2})


def top_products(df: pd.DataFrame | None = None, limit: int = 10) -> pd.DataFrame:
    sales = completed_sales(df if df is not None else load_sales_data())
    result = (
        sales.groupby(["product_name", "category"], as_index=False)
        .agg(units_sold=("quantity", "sum"), revenue=("revenue", "sum"))
        .sort_values("revenue", ascending=False)
        .head(limit)
    )
    return result.round({"revenue": 2})


def category_sales(df: pd.DataFrame | None = None) -> pd.DataFrame:
    sales = completed_sales(df if df is not None else load_sales_data())
    result = (
        sales.groupby("category", as_index=False)
        .agg(orders=("order_id", "count"), units_sold=("quantity", "sum"), revenue=("revenue", "sum"))
        .sort_values("revenue", ascending=False)
    )
    return result.round({"revenue": 2})


def status_conversion(df: pd.DataFrame | None = None) -> pd.DataFrame:
    data = df if df is not None else load_sales_data()
    result = data["status"].value_counts().rename_axis("status").reset_index(name="orders")
    result["share_pct"] = (result["orders"] / result["orders"].sum() * 100).round(2)
    return result


def average_order_value_by_city(df: pd.DataFrame | None = None) -> pd.DataFrame:
    sales = completed_sales(df if df is not None else load_sales_data())
    result = (
        sales.groupby("city", as_index=False)
        .agg(completed_orders=("order_id", "count"), average_order_value=("revenue", "mean"))
        .sort_values("average_order_value", ascending=False)
    )
    return result.round({"average_order_value": 2})


def daily_activity(df: pd.DataFrame | None = None) -> pd.DataFrame:
    data = df if df is not None else load_sales_data()
    if data.empty:
        return pd.DataFrame()

    activity = (
        data.groupby(["month", "weekday"], as_index=False)
        .agg(orders=("order_id", "count"))
    )
    weekday_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    return (
        activity.pivot_table(index="weekday", columns="month", values="orders", fill_value=0)
        .reindex(weekday_order)
        .fillna(0)
    )


def kpis(df: pd.DataFrame | None = None) -> dict[str, float | int]:
    data = df if df is not None else load_sales_data()
    sales = completed_sales(data)
    return {
        "revenue": round(float(sales["revenue"].sum()), 2),
        "orders": int(len(sales)),
        "customers": int(sales["user_id"].nunique()),
        "aov": round(float(sales["revenue"].mean()), 2) if len(sales) else 0,
        "cancel_rate_pct": round(float((data["status"].eq("cancelled").mean()) * 100), 2),
    }
