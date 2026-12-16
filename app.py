
import streamlit as st

from src.config import APP_NAME
from src.ui import get_sales_data, money
from src.analytics import summary_metrics


# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title=APP_NAME,
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =====================================================
# 2. HEADER
# =====================================================

st.title("☕ Grand Cafe")
st.caption("Business Intelligence | Management Dashboard")

st.markdown(
    """
    ### Welcome to Grand Cafe BI

    A centralized business intelligence platform for monitoring
    sales performance, understanding product contribution, and
    supporting management decisions.

    The platform will progressively expand to include expenses,
    inventory, purchasing, and operational performance.
    """
)


# =====================================================
# 3. LOAD DATA
# =====================================================

df = get_sales_data()

if df.empty:
    st.warning("No sales records available for analysis.")
    st.stop()


# =====================================================
# 4. SUMMARY METRICS
# =====================================================

metrics = summary_metrics(df)

st.divider()
st.subheader("Business Overview")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="Total Sales",
        value=money(metrics["total_sales"]),
    )

with col2:
    st.metric(
        label="Total Quantity Sold",
        value=f'{metrics["total_quantity"]:,.0f}',
    )

with col3:
    st.metric(
        label="Reporting Days",
        value=f'{metrics["reporting_days"]:,}',
    )

with col4:
    st.metric(
        label="Unique Products",
        value=f'{metrics["products"]:,}',
    )


# =====================================================
# 5. ADDITIONAL BUSINESS INDICATORS
# =====================================================

st.divider()
st.subheader("Additional Indicators")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Average Daily Sales",
        money(metrics["average_daily_sales"]),
    )

with col2:
    st.metric(
        "Best Day Sales",
        money(metrics["best_day_sales"]),
    )

with col3:
    st.metric(
        "Sales Records",
        f'{metrics["records"]:,}',
    )


# =====================================================
# 6. PLATFORM MODULES
# =====================================================

st.divider()
st.subheader("Platform Modules")

left, right = st.columns(2)

with left:
    st.markdown("### 📈 Sales & Products")

    st.write(
        """
        Analyze sales trends, daily revenue, product performance,
        quantity rankings, and product contribution.
        """
    )

    st.page_link(
        "pages/1_Overview.py",
        label="Business Overview",
        icon="🏠",
    )

    st.page_link(
        "pages/2_Sales_Analysis.py",
        label="Sales Analysis",
        icon="📈",
    )

    st.page_link(
        "pages/3_Product_Analysis.py",
        label="Product Analysis",
        icon="☕",
    )


with right:
    st.markdown("### 🗃️ Data & Operations")

    st.write(
        """
        Explore the unified sales dataset and prepare the
        next modules for expenses and profitability analysis.
        """
    )

    st.page_link(
        "pages/4_Data_Explorer.py",
        label="Data Explorer",
        icon="🗃️",
    )

    st.page_link(
        "pages/5_Expenses.py",
        label="Expenses",
        icon="🧾",
    )


# =====================================================
# 7. DATA SCOPE & DISCLAIMER
# =====================================================

st.divider()

st.subheader("About the Current Dataset")

st.info(
    """
    **Current data source:** Daily product-sales reports.

    The available dataset contains reporting dates, product names,
    quantities, sales values, stores, and source-file references.

    It does not currently contain individual order IDs,
    customer details, or transaction timestamps.

    Expense and cost data have not yet been integrated.
    Therefore, sales value should not be interpreted as net profit.
    """
)


# =====================================================
# 8. FOOTER
# =====================================================

st.divider()

st.caption(
    "Grand Cafe BI | Business Intelligence & Management Dashboard"
)
