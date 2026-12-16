import streamlit as st
import plotly.express as px

from src.ui import get_sales_data, date_filter, money
from src.analytics import summary_metrics, daily_sales

st.set_page_config(page_title="Overview | Grand Cafe", page_icon="☕", layout="wide")
st.title("Overview")
st.caption("A high-level view of sales performance.")

df = date_filter(get_sales_data(), key="overview_date_filter")
if df.empty:
    st.info("No records found for the selected date range.")
    st.stop()

m = summary_metrics(df)
a, b, c, d = st.columns(4)
a.metric("Sales value", money(m["total_sales"]))
b.metric("Average daily sales", money(m["average_daily_sales"]))
c.metric("Quantity sold", f'{m["total_quantity"]:,.0f}')
d.metric("Unique products", f'{m["products"]:,}')

daily = daily_sales(df)
fig = px.line(
    daily, x="report_date", y="sales", markers=True,
    title="Daily Sales Trend",
    labels={"report_date": "Date", "sales": "Sales value (EGP)"}
)
fig.update_layout(hovermode="x unified")
st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)
with left:
    best = daily.loc[daily["sales"].idxmax()]
    st.metric("Best reporting day", best["report_date"].strftime("%d %b %Y"),
              delta=money(best["sales"]))
with right:
    st.metric("Stores in data", f'{df["store"].nunique():,}')
    st.caption(", ".join(sorted(df["store"].dropna().astype(str).unique())))
