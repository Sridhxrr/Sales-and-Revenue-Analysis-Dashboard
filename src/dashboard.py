from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


def _apply_theme(theme: str) -> None:
    if theme == "dark":
        st.markdown(
            """
            <style>
            .stApp { background-color: #0e1117; color: #e6edf3; }
            .css-1r6slb0 { background-color: #0e1117; }
            </style>
            """,
            unsafe_allow_html=True,
        )


def _kpi_cards(df: pd.DataFrame):
    total_revenue = df["Sales Amount"].sum()
    total_sales = df["Sales Amount"].sum()  # same as revenue for this dataset
    total_profit = df["Profit"].sum()
    total_orders = df["Order ID"].nunique()
    avg_order_value = total_revenue / max(total_orders, 1)

    kpis = [
        ("Total Revenue", total_revenue, "/"),
        ("Total Sales", total_sales, "/"),
        ("Total Profit", total_profit, "/"),
        ("Total Orders", total_orders, ""),
        ("Average Order Value", avg_order_value, "/"),
    ]

    cols = st.columns(5)
    formats = {
        "Total Revenue": "${:,.2f}",
        "Total Sales": "${:,.2f}",
        "Total Profit": "${:,.2f}",
        "Total Orders": "{:,.0f}",
        "Average Order Value": "${:,.2f}",
    }

    for i, (label, value, _) in enumerate(kpis):
        with cols[i]:
            st.metric(label, formats[label].format(value))


def _download_button(df: pd.DataFrame):
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download filtered data as CSV",
        data=csv,
        file_name="filtered_sales.csv",
        mime="text/csv",
        use_container_width=True,
    )


def _insights(df: pd.DataFrame) -> list[str]:
    if df.empty:
        return ["No data available for the selected filters."]

    best_selling_product = (
        df.groupby("Product Name")["Quantity Sold"].sum().sort_values(ascending=False).head(1).index[0]
    )

    highest_revenue_region = (
        df.groupby("Region")["Sales Amount"].sum().sort_values(ascending=False).head(1).index[0]
    )

    most_profitable_category = (
        df.groupby("Category")["Profit"].sum().sort_values(ascending=False).head(1).index[0]
    )

    # Revenue growth percentage: compare last month vs first month in filtered selection
    df = df.copy()
    df["Month"] = df["Order Date"].dt.to_period("M").astype(str)
    revenue_by_month = df.groupby("Month")["Sales Amount"].sum().sort_index()

    revenue_growth = None
    if len(revenue_by_month) >= 2:
        first = revenue_by_month.iloc[0]
        last = revenue_by_month.iloc[-1]
        revenue_growth = ((last - first) / first * 100) if first != 0 else None

    top_customer = (
        df.groupby("Customer Name")["Sales Amount"].sum().sort_values(ascending=False).head(1).index[0]
    )

    insights = [
        f"Best-selling product (by units): **{best_selling_product}**.",
        f"Highest revenue region: **{highest_revenue_region}**.",
        f"Most profitable category: **{most_profitable_category}**.",
        (
            f"Revenue growth (first vs last month in selection): **{revenue_growth:.2f}%**."
            if revenue_growth is not None
            else "Revenue growth: not enough monthly data in the selection."
        ),
        f"Top customer contribution: **{top_customer}**.",
    ]
    return insights


def _charts(df: pd.DataFrame):
    df = df.copy()
    df["Month"] = df["Order Date"].dt.to_period("M").dt.to_timestamp()

    # 1. Revenue Trend Analysis
    revenue_month = df.groupby("Month")["Sales Amount"].sum().reset_index()
    fig1 = px.line(
        revenue_month,
        x="Month",
        y="Sales Amount",
        markers=True,
        title="Revenue Trend Analysis (Monthly)",
    )
    fig1.update_layout(xaxis_title="Month", yaxis_title="Revenue", height=380)

    # 2. Sales by Category
    sales_by_cat = df.groupby("Category")["Sales Amount"].sum().sort_values(ascending=False).reset_index()
    fig2 = px.bar(
        sales_by_cat,
        x="Category",
        y="Sales Amount",
        title="Sales by Category",
        text="Sales Amount",
    )
    fig2.update_traces(texttemplate="%{text:.2s}", textposition="outside")
    fig2.update_layout(xaxis_title="Category", yaxis_title="Sales Amount", height=380)

    # 3. Top 10 Products
    top_products = (
        df.groupby("Product Name")["Sales Amount"].sum().sort_values(ascending=False).head(10).reset_index()
    )
    fig3 = px.bar(
        top_products.sort_values("Sales Amount"),
        x="Sales Amount",
        y="Product Name",
        orientation="h",
        title="Top 10 Products (by Sales)",
    )
    fig3.update_layout(xaxis_title="Sales Amount", yaxis_title="Product", height=380)

    # 4. Regional Performance (bar)
    regional = df.groupby("Region")["Sales Amount"].sum().sort_values(ascending=False).reset_index()
    fig4 = px.bar(
        regional,
        x="Region",
        y="Sales Amount",
        title="Regional Performance (Revenue by Region)",
        text="Sales Amount",
    )
    fig4.update_traces(texttemplate="%{text:.2s}", textposition="outside")
    fig4.update_layout(xaxis_title="Region", yaxis_title="Sales Amount", height=380)

    # 5. Profit Analysis: scatter (sales vs profit)
    fig5 = px.scatter(
        df,
        x="Sales Amount",
        y="Profit",
        color="Category",
        hover_data=["Order ID", "Product Name", "Region", "Discount"],
        title="Profit Analysis (Profit vs Sales)",
    )
    fig5.update_layout(xaxis_title="Sales Amount", yaxis_title="Profit", height=380)

    # 6. Discount Impact: scatter discount vs profit
    fig6 = px.scatter(
        df,
        x="Discount",
        y="Profit",
        color="Region",
        hover_data=["Order ID", "Product Name", "Sales Amount"],
        title="Discount Impact (Discount vs Profit)",
    )
    fig6.update_layout(xaxis_title="Discount (%)", yaxis_title="Profit", height=380)

    return fig1, fig2, fig3, fig4, fig5, fig6


def render_dashboard(df: pd.DataFrame, theme: str = "light"):
    _apply_theme(theme)

    st.title("📈 Sales & Revenue Analysis Dashboard")

    if df.empty:
        st.warning("No data available.")
        return

    # ---- Sidebar Filters ----
    with st.sidebar:
        st.header("Filters")

        min_date = df["Order Date"].min().date()
        max_date = df["Order Date"].max().date()

        start_date, end_date = st.date_input(
            "Date Range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
        )

        # Normalize
        start_date = pd.Timestamp(start_date)
        end_date = pd.Timestamp(end_date)

        category_vals = sorted(df["Category"].unique().tolist())
        region_vals = sorted(df["Region"].unique().tolist())
        product_vals = sorted(df["Product Name"].unique().tolist())
        customer_vals = sorted(df["Customer Name"].unique().tolist())

        selected_categories = st.multiselect("Product Category", category_vals, default=category_vals)
        selected_regions = st.multiselect("Region", region_vals, default=region_vals)
        selected_products = st.multiselect("Product Name", product_vals, default=product_vals)
        selected_customers = st.multiselect(
            "Customer Name", customer_vals, default=customer_vals
        )

    # ---- Apply Filters ----
    filtered = df.copy()
    mask = (
        (filtered["Order Date"] >= start_date) & (filtered["Order Date"] <= end_date)
        & (filtered["Category"].isin(selected_categories))
        & (filtered["Region"].isin(selected_regions))
        & (filtered["Product Name"].isin(selected_products))
        & (filtered["Customer Name"].isin(selected_customers))
    )
    filtered = filtered.loc[mask]

    # ---- KPIs ----
    st.subheader("Key Performance Indicators")
    _kpi_cards(filtered)

    st.markdown("---")

    # ---- Download ----
    with st.expander("Export"):
        _download_button(filtered)

    # ---- Charts ----
    st.subheader("Charts & Visualizations")

    fig1, fig2, fig3, fig4, fig5, fig6 = _charts(filtered)

    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(fig1, use_container_width=True)
    with c2:
        st.plotly_chart(fig2, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        st.plotly_chart(fig3, use_container_width=True)
    with c4:
        st.plotly_chart(fig4, use_container_width=True)

    c5, c6 = st.columns(2)
    with c5:
        st.plotly_chart(fig5, use_container_width=True)
    with c6:
        st.plotly_chart(fig6, use_container_width=True)

    # ---- Insights ----
    st.markdown("---")
    st.subheader("Insights")

    insights = _insights(filtered)
    for item in insights:
        st.write(f"- {item}")

    # ---- Data Preview ----
    with st.expander("Data Preview"):
        st.dataframe(filtered, use_container_width=True, height=300)

