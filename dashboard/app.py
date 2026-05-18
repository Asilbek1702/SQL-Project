from __future__ import annotations

import sys
from pathlib import Path

import plotly.express as px
import streamlit as st


ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from analytics.customers import city_distribution, cohort_retention, customer_ltv, new_vs_repeat_customers
from analytics.db import completed_sales, load_sales_data
from analytics.products import price_quantity, stock_risk
from analytics.sales import category_sales, daily_activity, kpis, monthly_revenue, status_conversion, top_products


st.set_page_config(page_title="Sales Analytics", layout="wide")


@st.cache_data
def cached_sales_data():
    return load_sales_data()


df = cached_sales_data()

st.sidebar.header("Filters")
date_range = st.sidebar.date_input(
    "Order date",
    value=(df["order_date"].min().date(), df["order_date"].max().date()),
    min_value=df["order_date"].min().date(),
    max_value=df["order_date"].max().date(),
)
selected_cities = st.sidebar.multiselect("City", sorted(df["city"].unique()), default=sorted(df["city"].unique()))
selected_categories = st.sidebar.multiselect(
    "Category",
    sorted(df["category"].unique()),
    default=sorted(df["category"].unique()),
)
selected_statuses = st.sidebar.multiselect("Status", sorted(df["status"].unique()), default=sorted(df["status"].unique()))

filtered = df.copy()
if len(date_range) == 2:
    start_date, end_date = date_range
    filtered = filtered[
        filtered["order_date"].dt.date.between(start_date, end_date)
    ]
filtered = filtered[
    filtered["city"].isin(selected_cities)
    & filtered["category"].isin(selected_categories)
    & filtered["status"].isin(selected_statuses)
]

st.title("Sales Analytics")

metrics = kpis(filtered)
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Revenue", f"${metrics['revenue']:,.0f}")
col2.metric("Completed orders", f"{metrics['orders']:,}")
col3.metric("Customers", f"{metrics['customers']:,}")
col4.metric("AOV", f"${metrics['aov']:,.2f}")
col5.metric("Cancel rate", f"{metrics['cancel_rate_pct']}%")

tab_sales, tab_customers, tab_products, tab_orders = st.tabs(["Sales", "Customers", "Products", "Orders"])

with tab_sales:
    left, right = st.columns([1.3, 1])
    monthly = monthly_revenue(filtered)
    left.plotly_chart(
        px.line(monthly, x="month", y="revenue", markers=True, title="Monthly revenue"),
        use_container_width=True,
    )
    categories = category_sales(filtered)
    right.plotly_chart(
        px.bar(categories, x="revenue", y="category", orientation="h", title="Revenue by category"),
        use_container_width=True,
    )

    left, right = st.columns([1, 1])
    statuses = status_conversion(filtered)
    left.plotly_chart(px.pie(statuses, names="status", values="orders", title="Order statuses"), use_container_width=True)
    city_aov = city_distribution(filtered)
    right.plotly_chart(px.bar(city_aov, x="city", y="revenue", title="Revenue by city"), use_container_width=True)

with tab_customers:
    left, right = st.columns([1.2, 1])
    repeat = new_vs_repeat_customers(filtered)
    left.plotly_chart(
        px.bar(repeat, x="month", y=["new_customers", "repeat_orders"], barmode="group", title="New vs repeat"),
        use_container_width=True,
    )
    ltv = customer_ltv(filtered, limit=10)
    right.plotly_chart(
        px.bar(ltv, x="ltv", y="customer_name", color="city", orientation="h", title="Top customers by LTV"),
        use_container_width=True,
    )
    retention = cohort_retention(filtered)
    if retention.empty:
        st.info("No completed orders for cohort retention in the selected filters.")
    else:
        st.plotly_chart(
            px.imshow(retention, text_auto=True, aspect="auto", color_continuous_scale="YlGnBu", title="Cohort retention, %"),
            use_container_width=True,
        )

with tab_products:
    left, right = st.columns([1.1, 1])
    products = top_products(filtered, limit=10)
    left.plotly_chart(
        px.bar(products, x="revenue", y="product_name", color="category", orientation="h", title="Top products"),
        use_container_width=True,
    )
    scatter = price_quantity(filtered)
    right.plotly_chart(
        px.scatter(scatter, x="price", y="total_quantity", color="category", size="total_quantity", title="Price vs quantity"),
        use_container_width=True,
    )
    st.dataframe(stock_risk(filtered), use_container_width=True, hide_index=True)

with tab_orders:
    activity = daily_activity(filtered)
    if not activity.empty:
        st.plotly_chart(
            px.imshow(activity, text_auto=True, aspect="auto", color_continuous_scale="YlGnBu", title="Order activity by weekday"),
            use_container_width=True,
        )
    sales = completed_sales(filtered)
    top_orders = sales.sort_values("revenue", ascending=False)[
        ["order_id", "order_date", "customer_name", "city", "product_name", "category", "quantity", "revenue", "status"]
    ].head(100)
    st.dataframe(top_orders, use_container_width=True, hide_index=True)
