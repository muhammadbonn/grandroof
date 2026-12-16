import streamlit as st

from src.config import APP_NAME
from src.ui import get_sales_data
from src.analytics import summary_metrics
from src.ui import money

st.set_page_config(
    page_title=APP_NAME,
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("☕ Grand Cafe")
st.caption("Business Intelligence | Management Dashboard")

df = get_sales_data()
metrics = summary_metrics(df)

st.markdown(
    "### Welcome to Grand Cafe BI\n"
    "A central workspace for sales performance today, with room to add "
    "expenses, inventory, purchasing, and operations as reliable datasets become available."
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Sales value", money(metrics["total_sales"]))
c2.metric("Quantity sold", f'{metrics["total_quantity"]:,.0f}')
c3.metric("Reporting days", f'{metrics["reporting_days"]:,}')
c4.metric("Products", f'{metrics["products"]:,}')

st.divider()
st.subheader("Platform modules")

left, right = st.columns(2)
with left:
    st.markdown("#### 📈 Sales & products")
    st.write(
        "Explore sales trends, daily performance, product contribution, "
        "quantity rankings, and Pareto analysis."
    )
    st.page_link("pages/2_Sales_Analysis.py", label="Open Sales Analysis")
    st.page_link("pages/3_Product_Analysis.py", label="Open Product Analysis")

with right:
    st.markdown("#### 🧾 Data & expenses")
    st.write(
        "Inspect the unified dataset and prepare the next module for expenses "
        "and profitability."
    )
    st.page_link("pages/4_Data_Explorer.py", label="Open Data Explorer")
    st.page_link("pages/5_Expenses.py", label="Open Expenses (Coming Soon)")

st.divider()
st.caption(
    "Current source: daily product-sales reports. This dataset does not contain "
    "individual order IDs, customer details, or transaction timestamps."
)
