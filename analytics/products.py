from __future__ import annotations

import pandas as pd

from analytics.db import completed_sales, load_sales_data


def stock_risk(df: pd.DataFrame | None = None) -> pd.DataFrame:
    sales = completed_sales(df if df is not None else load_sales_data())
    result = (
        sales.groupby(["product_id", "product_name", "category", "stock"], as_index=False)
        .agg(units_sold=("quantity", "sum"), revenue=("revenue", "sum"))
    )
    result["sold_to_stock_ratio"] = (result["units_sold"] / result["stock"]).round(2)
    return result.sort_values("sold_to_stock_ratio", ascending=False).round({"revenue": 2})


def price_quantity(df: pd.DataFrame | None = None) -> pd.DataFrame:
    sales = completed_sales(df if df is not None else load_sales_data())
    return (
        sales.groupby(["product_name", "category", "price"], as_index=False)["quantity"]
        .sum()
        .rename(columns={"quantity": "total_quantity"})
        .sort_values("total_quantity", ascending=False)
    )
