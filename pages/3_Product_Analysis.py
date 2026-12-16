
import streamlit as st
import plotly.express as px
import arabic_reshaper

from bidi.algorithm import get_display

from src.ui import get_sales_data, date_filter
from src.analytics import product_performance


# =====================================================
# 1. ARABIC TEXT SUPPORT
# =====================================================

def fix_arabic(text):
    """
    Reshape Arabic characters and apply RTL display order.
    Used for visualization labels only.
    """
    if text is None:
        return ""

    text = str(text)

    if "?" in text:
        return text

    reshaped = arabic_reshaper.reshape(text)
    return get_display(reshaped)


# =====================================================
# 2. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Product Analysis | Grand Cafe",
    page_icon="☕",
    layout="wide",
)

st.title("Product Analysis ☕")
st.caption(
    "Analyze product performance, sales contribution, "
    "and quantity sold."
)


# =====================================================
# 3. LOAD AND FILTER DATA
# =====================================================

df = date_filter(
    get_sales_data(),
    key="product_date_filter"
)

if df.empty:
    st.info("No records found for the selected date range.")
    st.stop()


# =====================================================
# 4. PRODUCT PERFORMANCE
# =====================================================

products = product_performance(df)

if products.empty:
    st.warning("No product data available.")
    st.stop()

# Create display labels without changing original product names.
products["product_display"] = (
    products["product"].apply(fix_arabic)
)


# =====================================================
# 5. PRODUCT ANALYSIS CONTROLS
# =====================================================

st.divider()

top_n = st.slider(
    "Number of products to display",
    min_value=5,
    max_value=min(30, len(products)),
    value=min(15, len(products)),
)

metric = st.radio(
    "Rank products by",
    ["Sales value", "Quantity sold"],
    horizontal=True,
)


# =====================================================
# 6. TOP PRODUCTS CHART
# =====================================================

if metric == "Sales value":

    chart_data = (
        products
        .nlargest(top_n, "total_sales")
        .sort_values("total_sales")
    )

    x_col = "total_sales"
    x_label = "Sales Value (EGP)"
    chart_title = f"Top {top_n} Products by Sales"

else:

    chart_data = (
        products
        .nlargest(top_n, "total_quantity")
        .sort_values("total_quantity")
    )

    x_col = "total_quantity"
    x_label = "Quantity Sold"
    chart_title = f"Top {top_n} Products by Quantity"


fig = px.bar(
    chart_data,
    x=x_col,
    y="product_display",
    orientation="h",
    title=chart_title,
    labels={
        x_col: x_label,
        "product_display": "Product",
    },
    text_auto=".2s",
)

fig.update_layout(
    yaxis={
        "categoryorder": "total ascending",
    },
    height=max(500, top_n * 35),
    hoverlabel=dict(
        namelength=-1
    ),
)

st.plotly_chart(
    fig,
    use_container_width=True,
)


# =====================================================
# 7. PARETO ANALYSIS
# =====================================================

st.divider()
st.subheader("Pareto Analysis")

pareto = (
    products
    .sort_values("total_sales", ascending=False)
    .head(top_n)
    .copy()
)

pareto["cumulative_share"] = (
    pareto["sales_share_pct"].cumsum()
)

pareto_fig = px.bar(
    pareto,
    x="product_display",
    y="sales_share_pct",
    title=f"Sales Contribution — Top {top_n} Products",
    labels={
        "product_display": "Product",
        "sales_share_pct": "Share of Sales (%)",
    },
)

pareto_fig.add_scatter(
    x=pareto["product_display"],
    y=pareto["cumulative_share"],
    mode="lines+markers",
    name="Cumulative Share (%)",
    yaxis="y2",
)

pareto_fig.update_layout(
    yaxis2={
        "overlaying": "y",
        "side": "right",
        "title": "Cumulative Share (%)",
    },
    height=550,
)

st.plotly_chart(
    pareto_fig,
    use_container_width=True,
)


# =====================================================
# 8. PRODUCT PERFORMANCE TABLE
# =====================================================

st.divider()
st.subheader("Product Performance Table")

display_products = products.copy()

display_products["product"] = (
    display_products["product"].apply(fix_arabic)
)

display_products = display_products.drop(
    columns=["product_display"]
)

st.dataframe(
    display_products,
    use_container_width=True,
    hide_index=True,
)


# =====================================================
# 9. DOWNLOAD REPORT
# =====================================================

csv_data = products.drop(
    columns=["product_display"]
).to_csv(
    index=False,
    encoding="utf-8-sig",
)

st.download_button(
    label="Download Product Performance CSV",
    data=csv_data,
    file_name="grand_cafe_product_performance.csv",
    mime="text/csv",
)


# =====================================================
# 10. DATA QUALITY NOTE
# =====================================================

if products["product"].astype(str).str.contains(
    r"\?", regex=True
).any():

    st.warning(
        "Some product names contain question marks. "
        "Arabic reshaping cannot recover characters that "
        "were already lost in the source data."
    )
