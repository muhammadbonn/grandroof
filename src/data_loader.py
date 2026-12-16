from pathlib import Path
from typing import Union

import pandas as pd

REQUIRED_COLUMNS = {
    "report_date",
    "product",
    "unit",
    "qty",
    "total",
    "store",
}

def _read_table(source) -> pd.DataFrame:
    """
    Read CSV/TSV content. sep=None lets the Python CSV sniffer detect
    commas, tabs, or semicolons. The uploaded source may be a Streamlit
    UploadedFile or a filesystem path.
    """
    if hasattr(source, "seek"):
        source.seek(0)

    last_error = None
    for encoding in ("utf-8-sig", "utf-8", "cp1256", "latin1"):
        try:
            if hasattr(source, "read"):
                source.seek(0)
                return pd.read_csv(source, sep=None, engine="python",
                                   encoding=encoding)
            return pd.read_csv(source, sep=None, engine="python",
                               encoding=encoding)
        except UnicodeDecodeError as exc:
            last_error = exc

    raise ValueError(f"Could not decode the file. Last error: {last_error}")


def load_sales_data(source) -> pd.DataFrame:
    """Load and normalize the unified sales dataset."""
    df = _read_table(source)
    df.columns = [str(col).strip().lower() for col in df.columns]

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(
            "The uploaded file is missing required columns: "
            + ", ".join(sorted(missing))
        )

    # Source dates use day-month-two-digit-year, e.g. 05-09-26.
    df["report_date"] = pd.to_datetime(
        df["report_date"].astype(str).str.strip(),
        format="%d-%m-%y",
        errors="coerce"
    )

    df["product"] = df["product"].astype("string").str.strip()
    df["unit"] = df["unit"].astype("string").str.strip()
    df["store"] = df["store"].astype("string").str.strip()

    for column in ("qty", "total"):
        df[column] = pd.to_numeric(df[column], errors="coerce")

    # Keep valid sales lines; do not deduplicate because repeated lines
    # may represent legitimate separate entries in source reports.
    df = df.dropna(subset=["report_date", "product", "qty", "total"]).copy()
    df = df[df["product"].ne("")].copy()

    if "source_file" not in df.columns:
        df["source_file"] = "uploaded_file"

    df["source_file"] = df["source_file"].fillna("unknown")
    df["report_date"] = df["report_date"].dt.normalize()

    return df.sort_values(["report_date", "product"]).reset_index(drop=True)


def product_names_may_be_corrupted(df: pd.DataFrame) -> bool:
    """Detect question marks that may indicate lost text encoding."""
    if df.empty:
        return False
    sample = df["product"].dropna().astype(str)
    if sample.empty:
        return False
    affected = sample.str.contains(r"\?", regex=True).mean()
    return affected > 0.10
