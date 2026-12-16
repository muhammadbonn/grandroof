import streamlit as st

st.set_page_config(page_title="Expenses | Grand Cafe", page_icon="🧾", layout="wide")
st.title("Expenses")
st.info("This module is planned but is not connected to expense data yet.")

st.markdown(
    """
    ### Planned capabilities
    - Daily and monthly expense entry/import.
    - Expense categories (rent, salaries, utilities, supplies, maintenance, etc.).
    - Actual vs. budget analysis.
    - Revenue less recorded expenses.
    - Profitability trends once cost and expense coverage is complete.

    **Important:** Sales value is not profit. This page will only calculate
    profit after expense and cost data are supplied and validated.
    """
)
st.warning(
    "No expenses or cost data are included in the current unified sales file. "
    "Do not interpret sales value as net profit."
)
