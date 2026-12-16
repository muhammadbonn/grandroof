import streamlit as st
import plotly.express as px

from src.ui import get_sales_data, date_filter, money
from src.analytics import product_performance

st.set_page_config(page_title="Product Analysis | Grand Cafe", page_icon="☕", layout="wide")
st.title("Product Analysis")
st.caption("Product contribution by sales value and quantity.")

df = date_filter(get_sales_data(), key="product_date_filter")
if df.empty:
    st.info("No records found for the selected date range.")
    st.stop()

products = product_performance(df)
top_n = st.slider("Number of products to display", 5, 30, 15)
metric = st.radio(
    "Rank products by",
    ["Sales value", "Quantity sold"],
    horizontal=True,
)

if metric == "Sales value":
    chart_data = products.nlargest(top_n, "total_sales").sort_values("total_sales")
    x_col, title, x_label = "total_sales", f"Top {top_n} Products by Sales", "Sales value (EGP)"
else:
    chart_data = products.nlargest(top_n, "total_quantity").sort_values("total_quantity")
    x_col, title, x_label = "total_quantity", f"Top {top_n} Products by Quantity", "Quantity sold"

fig = px.bar(
    chart_data, x=x_col, y="product", orientation="h",
    title=title,
    labels={x_col: x_label, "product": "Product"},
    text_auto=".2s",
)
fig.update_layout(yaxis={"categoryorder": "total ascending"})
st.plotly_chart(fig, use_container_width=True)

st.subheader("Pareto analysis")
pareto = products.sort_values("total_sales", ascending=False).copy()
pareto["cumulative_share"] = pareto["sales_share_pct"].cumsum()

pareto_fig = px.bar(
    pareto.head(top_n), x="product", y="sales_share_pct",
    title=f"Sales Contribution — Top {top_n} Products",
    labels={"product": "Product", "sales_share_pct": "Share of sales (%)"},
)
pareto_fig.add_scatter(
    x=pareto.head(top_n)["product"],
    y=pareto.head(top_n)["cumulative_share"],
    mode="lines+markers",
    name="Cumulative share (%)",
    yaxis="y2",
)
pareto_fig.update_layout(
    yaxis2={"overlaying": "y", "side": "right", "title": "Cumulative share (%)"}
)
st.plotly_chart(pareto_fig, use_container_width=True)

st.subheader("Product performance table")
st.dataframe(products, use_container_width=True, hide_index=True)
st.download_button(
    "Download product performance CSV",
    data=products.to_csv(index=False).encode("utf-8-sig"),
    file_name="grand_cafe_product_performance.csv",
    mime="text/csv",
)
