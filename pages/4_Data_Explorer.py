import streamlit as st

from src.ui import get_sales_data, date_filter

st.set_page_config(page_title="Data Explorer | Grand Cafe", page_icon="🗃️", layout="wide")
st.title("Data Explorer")
st.caption("Inspect and export the sales records used by the dashboard.")

df = date_filter(get_sales_data(), key="explorer_date_filter")

search = st.text_input("Search product or source file")
if search:
    mask = (
        df["product"].astype(str).str.contains(search, case=False, na=False)
        | df["source_file"].astype(str).str.contains(search, case=False, na=False)
    )
    df = df.loc[mask]

store_options = sorted(df["store"].dropna().astype(str).unique())
if len(store_options) > 1:
    selected_stores = st.multiselect("Store", store_options, default=store_options)
    df = df[df["store"].isin(selected_stores)]

st.write(f"Records: **{len(df):,}**")
st.dataframe(df, use_container_width=True, hide_index=True)

st.download_button(
    "Download filtered records",
    data=df.to_csv(index=False).encode("utf-8-sig"),
    file_name="grand_cafe_filtered_sales.csv",
    mime="text/csv",
)
