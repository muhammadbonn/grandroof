
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import arabic_reshaper

from bidi.algorithm import get_display

from src.ui import get_sales_data, date_filter
from src.analytics import product_performance


# =====================================================
# 1. ARABIC DISPLAY
# =====================================================

def fix_arabic(text):
    """Prepare Arabic text for Plotly SVG labels only."""

    if text is None:
        return ""

    text = str(text)

    if "?" in text:
        return text

    return get_display(
        arabic_reshaper.reshape(text)
    )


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
# 3. LOAD DATA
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

# Keep original product names untouched.
# Create separate labels exclusively for charts.

products["product_display"] = (
    products["product"].apply(fix_arabic)
)


# =====================================================
# 5. CONTROLS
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
# 6. TOP PRODUCTS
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
    hover_data={
        "product": True,
        x_col: ":,.2f",
        "product_display": False,
    },
)

fig.update_layout(
    height=max(500, top_n * 38),
    yaxis={
        "categoryorder": "total ascending",
        "automargin": True,
    },
    xaxis={
        "title": x_label,
    },
    margin=dict(
        l=20,
        r=25,
        t=65,
        b=50,
    ),
)

st.plotly_chart(
    fig,
    use_container_width=True,
    config={"responsive": True},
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
    .reset_index(drop=True)
)

pareto["rank"] = pareto.index + 1

pareto["cumulative_share"] = (
    pareto["sales_share_pct"].cumsum()
)


# Horizontal contribution chart

pareto_fig = px.bar(
    pareto.sort_values("sales_share_pct"),
    x="sales_share_pct",
    y="product_display",
    orientation="h",
    title=f"Sales Contribution — Top {top_n} Products",
    labels={
        "product_display": "Product",
        "sales_share_pct": "Share of Total Sales (%)",
    },
    text_auto=".2f",
    hover_data={
        "product": True,
        "total_sales": ":,.2f",
        "sales_share_pct": ":.2f",
        "product_display": False,
    },
)

pareto_fig.update_layout(
    height=max(500, top_n * 38),
    yaxis={
        "categoryorder": "total ascending",
        "automargin": True,
    },
    xaxis_title="Share of Total Sales (%)",
    margin=dict(
        l=20,
        r=25,
        t=65,
        b=50,
    ),
)

st.plotly_chart(
    pareto_fig,
    use_container_width=True,
    config={"responsive": True},
)


# =====================================================
# 8. CUMULATIVE SALES CONTRIBUTION
# =====================================================

st.subheader("Cumulative Sales Contribution")

cumulative_fig = go.Figure()

cumulative_fig.add_trace(
    go.Scatter(
        x=pareto["rank"],
        y=pareto["cumulative_share"],
        mode="lines+markers",
        customdata=pareto[["product"]],
        hovertemplate=(
            "Rank: %{x}<br>"
            "Product: %{customdata[0]}<br>"
            "Cumulative share: %{y:.2f}%"
            "<extra></extra>"
        ),
        name="Cumulative Share",
    )
)

cumulative_fig.update_layout(
    xaxis_title="Product Rank",
    yaxis_title="Cumulative Sales Share (%)",
    height=400,
    hovermode="x unified",
    margin=dict(l=20, r=20, t=30, b=50),
)

st.plotly_chart(
    cumulative_fig,
    use_container_width=True,
    config={"responsive": True},
)


# =====================================================
# 9. PRODUCT PERFORMANCE TABLE
# =====================================================

st.divider()
st.subheader("Product Performance Table")

# IMPORTANT:
# Use original Arabic names in Streamlit tables.
# Do NOT apply arabic_reshaper or get_display here.

display_products = products.drop(
    columns=["product_display"]
).copy()

st.dataframe(
    display_products,
    use_container_width=True,
    hide_index=True,
)


# =====================================================
# 10. DOWNLOAD REPORT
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
# 11. DATA QUALITY
# =====================================================

if products["product"].astype(str).str.contains(
    r"\?", regex=True
).any():

    st.warning(
        "Some product names contain question marks. "
        "Please verify the original source data."
    )
