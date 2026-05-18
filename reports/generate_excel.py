from __future__ import annotations

from pathlib import Path

import pandas as pd

from analytics.customers import city_distribution, cohort_retention, customer_ltv, new_vs_repeat_customers
from analytics.db import load_sales_data
from analytics.products import price_quantity, stock_risk
from analytics.sales import average_order_value_by_city, category_sales, daily_activity, kpis, monthly_revenue, status_conversion, top_products


ROOT_DIR = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT_DIR / "reports" / "output"
REPORT_PATH = OUTPUT_DIR / "sales_report.xlsx"


def write_sheet(writer: pd.ExcelWriter, sheet_name: str, df: pd.DataFrame) -> None:
    df.to_excel(writer, sheet_name=sheet_name, index=True if df.index.name else False)
    worksheet = writer.sheets[sheet_name]
    workbook = writer.book
    header_format = workbook.add_format({"bold": True, "bg_color": "#D9EAF7", "border": 1})
    money_format = workbook.add_format({"num_format": "$#,##0.00"})
    percent_format = workbook.add_format({"num_format": "0.00%"})

    for col_num, value in enumerate(df.reset_index().columns if df.index.name else df.columns):
        worksheet.write(0, col_num, value, header_format)
        worksheet.set_column(col_num, col_num, 16)

    for col_num, column in enumerate(df.reset_index().columns if df.index.name else df.columns):
        name = str(column).lower()
        if "revenue" in name or "ltv" in name or "value" in name or "price" in name:
            worksheet.set_column(col_num, col_num, 16, money_format)
        if "pct" in name or "retention" in name:
            worksheet.set_column(col_num, col_num, 14, percent_format)


def generate_report(path: Path = REPORT_PATH) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df = load_sales_data()
    summary = pd.DataFrame([kpis(df)])

    sheets = {
        "KPI": summary,
        "Monthly Revenue": monthly_revenue(df),
        "Top Products": top_products(df),
        "Categories": category_sales(df),
        "Statuses": status_conversion(df),
        "Daily Activity": daily_activity(df),
        "AOV by City": average_order_value_by_city(df),
        "Customer LTV": customer_ltv(df),
        "New vs Repeat": new_vs_repeat_customers(df),
        "City Distribution": city_distribution(df),
        "Stock Risk": stock_risk(df),
        "Price Quantity": price_quantity(df),
        "Retention": cohort_retention(df),
    }

    with pd.ExcelWriter(path, engine="xlsxwriter") as writer:
        for sheet_name, sheet_df in sheets.items():
            write_sheet(writer, sheet_name, sheet_df)

        workbook = writer.book
        revenue_sheet = writer.sheets["Monthly Revenue"]
        chart = workbook.add_chart({"type": "line"})
        rows = len(sheets["Monthly Revenue"])
        chart.add_series(
            {
                "name": "Revenue",
                "categories": ["Monthly Revenue", 1, 0, rows, 0],
                "values": ["Monthly Revenue", 1, 1, rows, 1],
            }
        )
        chart.set_title({"name": "Monthly revenue"})
        chart.set_x_axis({"name": "Month"})
        chart.set_y_axis({"name": "Revenue"})
        revenue_sheet.insert_chart("E2", chart)

        category_sheet = writer.sheets["Categories"]
        chart = workbook.add_chart({"type": "column"})
        rows = len(sheets["Categories"])
        chart.add_series(
            {
                "name": "Revenue",
                "categories": ["Categories", 1, 0, rows, 0],
                "values": ["Categories", 1, 3, rows, 3],
            }
        )
        chart.set_title({"name": "Revenue by category"})
        category_sheet.insert_chart("F2", chart)

    return path


if __name__ == "__main__":
    print(generate_report())
