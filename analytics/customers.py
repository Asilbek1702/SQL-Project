from __future__ import annotations

import pandas as pd

from analytics.db import completed_sales, load_sales_data


def customer_ltv(df: pd.DataFrame | None = None, limit: int = 20) -> pd.DataFrame:
    sales = completed_sales(df if df is not None else load_sales_data())
    result = (
        sales.groupby(["user_id", "customer_name", "city"], as_index=False)
        .agg(completed_orders=("order_id", "count"), ltv=("revenue", "sum"))
        .sort_values("ltv", ascending=False)
        .head(limit)
    )
    return result.round({"ltv": 2})


def new_vs_repeat_customers(df: pd.DataFrame | None = None) -> pd.DataFrame:
    sales = completed_sales(df if df is not None else load_sales_data()).sort_values("order_date")
    sales["order_number"] = sales.groupby("user_id").cumcount() + 1
    return (
        sales.groupby("month")
        .agg(
            new_customers=("order_number", lambda s: int((s == 1).sum())),
            repeat_orders=("order_number", lambda s: int((s > 1).sum())),
        )
        .reset_index()
    )


def city_distribution(df: pd.DataFrame | None = None) -> pd.DataFrame:
    sales = completed_sales(df if df is not None else load_sales_data())
    result = (
        sales.groupby("city", as_index=False)
        .agg(customers=("user_id", "nunique"), revenue=("revenue", "sum"))
        .sort_values("revenue", ascending=False)
    )
    return result.round({"revenue": 2})


def cohort_retention(df: pd.DataFrame | None = None) -> pd.DataFrame:
    sales = completed_sales(df if df is not None else load_sales_data()).copy()
    if sales.empty:
        return pd.DataFrame()

    first_month = sales.groupby("user_id")["order_date"].min().dt.to_period("M")
    sales["cohort_month"] = sales["user_id"].map(first_month).astype(str)
    sales["order_month_period"] = sales["order_date"].dt.to_period("M")
    sales["cohort_period"] = pd.PeriodIndex(sales["cohort_month"], freq="M")
    sales["period_number"] = (sales["order_month_period"] - sales["cohort_period"]).apply(lambda x: x.n)

    cohort = (
        sales.groupby(["cohort_month", "period_number"])["user_id"]
        .nunique()
        .reset_index(name="customers")
    )
    sizes = cohort[cohort["period_number"].eq(0)][["cohort_month", "customers"]].rename(
        columns={"customers": "cohort_size"}
    )
    cohort = cohort.merge(sizes, on="cohort_month")
    cohort["retention_pct"] = (cohort["customers"] / cohort["cohort_size"] * 100).round(2)
    return cohort.pivot_table(index="cohort_month", columns="period_number", values="retention_pct", fill_value=0)
