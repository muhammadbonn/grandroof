from pathlib import Path

import pandas as pd
import streamlit as st

from src.config import DATA_FILE
from src.data_loader import load_sales_data, product_names_may_be_corrupted


@st.cache_data(show_spinner=False)
def _load_default_file(path_string: str, modified_time: float):
    # modified_time is included in the cache key so a replaced file is reloaded.
    return load_sales_data(Path(path_string))


def get_sales_data():
    """Sidebar upload with bundled dataset as the default source."""
    st.sidebar.markdown("### Data source")
    uploaded = st.sidebar.file_uploader(
        "Upload an updated sales file",
        type=["csv", "tsv", "txt"],
        help="Supports comma-, tab-, and semicolon-separated files.",
        key="grand_cafe_sales_upload",
    )

    try:
        if uploaded is not None:
            df = load_sales_data(uploaded)
            source_label = uploaded.name
        else:
            if not DATA_FILE.exists():
                st.error(f"Default dataset not found: {DATA_FILE}")
                st.stop()
            df = _load_default_file(
                str(DATA_FILE),
                DATA_FILE.stat().st_mtime
            )
            source_label = DATA_FILE.name
    except Exception as exc:
        st.error(f"Could not load sales data: {exc}")
        st.stop()

    st.sidebar.caption(f"Loaded: {source_label}")
    st.sidebar.caption(f"{len(df):,} sales lines")
    if product_names_may_be_corrupted(df):
        st.warning(
            "Some product names contain many question marks (????). "
            "This indicates the Arabic text was already damaged in the source "
            "file. Sales totals remain usable, but product-name analysis and "
            "labels should be treated as provisional until a clean export is supplied."
        )
    return df


def date_filter(df: pd.DataFrame, key: str = "date_filter"):
    if df.empty:
        return df

    min_date = df["report_date"].min().date()
    max_date = df["report_date"].max().date()

    st.sidebar.markdown("### Date range")
    selected = st.sidebar.date_input(
        "Reporting period",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        key=key,
    )

    if isinstance(selected, tuple) and len(selected) == 2:
        start_date, end_date = selected
    else:
        start_date = end_date = selected

    mask = df["report_date"].dt.date.between(start_date, end_date)
    return df.loc[mask].copy()


def money(value: float) -> str:
    return f"EGP {value:,.2f}"
