from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import seaborn as sns

from analytics.customers import cohort_retention
from analytics.db import load_sales_data
from analytics.products import price_quantity
from analytics.sales import category_sales, daily_activity, monthly_revenue, status_conversion, top_products


ROOT_DIR = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT_DIR / "reports" / "output"


def save_charts() -> list[Path]:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df = load_sales_data()
    chart_paths: list[Path] = []
    sns.set_theme(style="whitegrid")

    monthly = monthly_revenue(df)
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(monthly["month"], monthly["revenue"], marker="o")
    ax.set_title("Monthly revenue")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue")
    ax.tick_params(axis="x", rotation=45)
    path = OUTPUT_DIR / "monthly_revenue.png"
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    chart_paths.append(path)
    plt.close(fig)

    categories = category_sales(df)
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(data=categories, x="revenue", y="category", ax=ax)
    ax.set_title("Revenue by category")
    path = OUTPUT_DIR / "category_sales.png"
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    chart_paths.append(path)
    plt.close(fig)

    statuses = status_conversion(df)
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.pie(statuses["orders"], labels=statuses["status"], autopct="%1.1f%%")
    ax.set_title("Order status share")
    path = OUTPUT_DIR / "status_share.png"
    fig.savefig(path, dpi=160)
    chart_paths.append(path)
    plt.close(fig)

    activity = daily_activity(df)
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.heatmap(activity, annot=True, fmt=".0f", cmap="YlGnBu", ax=ax)
    ax.set_title("Order activity by weekday")
    path = OUTPUT_DIR / "daily_activity.png"
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    chart_paths.append(path)
    plt.close(fig)

    retention = cohort_retention(df)
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.heatmap(retention, annot=True, fmt=".0f", cmap="YlOrRd", ax=ax)
    ax.set_title("Cohort retention, %")
    path = OUTPUT_DIR / "cohort_retention.png"
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    chart_paths.append(path)
    plt.close(fig)

    scatter = price_quantity(df)
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.scatterplot(data=scatter, x="price", y="total_quantity", hue="category", s=90, ax=ax)
    ax.set_title("Price vs quantity sold")
    path = OUTPUT_DIR / "price_quantity.png"
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    chart_paths.append(path)
    plt.close(fig)

    top = top_products(df)
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.barplot(data=top, x="revenue", y="product_name", hue="category", dodge=False, ax=ax)
    ax.set_title("Top products by revenue")
    ax.legend(loc="lower right")
    path = OUTPUT_DIR / "top_products.png"
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    chart_paths.append(path)
    plt.close(fig)

    return chart_paths


if __name__ == "__main__":
    for saved_path in save_charts():
        print(saved_path)
