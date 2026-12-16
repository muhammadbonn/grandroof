import streamlit as st
import plotly.express as px

from src.ui import get_sales_data, date_filter, money
from src.analytics import daily_sales, weekday_performance

st.set_page_config(page_title="Sales Analysis | Grand Cafe", page_icon="📈", layout="wide")
st.title("Sales Analysis")
st.caption("Daily and weekday sales patterns.")

df = date_filter(get_sales_data(), key="sales_date_filter")
if df.empty:
    st.info("No records found for the selected date range.")
    st.stop()

daily = daily_sales(df)
fig = px.line(
    daily, x="report_date", y="sales", markers=True,
    title="Daily Sales",
    labels={"report_date": "Date", "sales": "Sales value (EGP)"}
)
fig.update_layout(hovermode="x unified")
st.plotly_chart(fig, use_container_width=True)

daily["moving_average_7_days"] = daily["sales"].rolling(7, min_periods=1).mean()
ma_fig = px.line(
    daily, x="report_date",
    y=["sales", "moving_average_7_days"],
    title="Daily Sales and 7-Reporting-Day Moving Average",
    labels={"value": "Sales value (EGP)", "report_date": "Date", "variable": "Metric"}
)
st.plotly_chart(ma_fig, use_container_width=True)

weekday = weekday_performance(df)
weekday_fig = px.bar(
    weekday, x="weekday", y="average_sales",
    title="Average Sales by Weekday",
    labels={"weekday": "Weekday", "average_sales": "Average sales (EGP)"}
)
st.plotly_chart(weekday_fig, use_container_width=True)

st.subheader("Daily sales table")
display_df = daily.copy()
display_df["report_date"] = display_df["report_date"].dt.strftime("%Y-%m-%d")
st.dataframe(display_df, use_container_width=True, hide_index=True)
st.download_button(
    "Download daily sales CSV",
    data=daily.to_csv(index=False).encode("utf-8-sig"),
    file_name="grand_cafe_daily_sales.csv",
    mime="text/csv",
)
