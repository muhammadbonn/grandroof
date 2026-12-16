
from pathlib import Path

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
    """Read CSV, TSV or TXT using common encodings."""

    if hasattr(source, "seek"):
        source.seek(0)

    last_error = None

    for encoding in ("utf-8-sig", "utf-8", "cp1256", "latin1"):
        try:
            if hasattr(source, "read"):
                source.seek(0)

            return pd.read_csv(
                source,
                sep=None,
                engine="python",
                encoding=encoding,
            )

        except UnicodeDecodeError as exc:
            last_error = exc

    raise ValueError(
        f"Could not decode the file: {last_error}"
    )


def parse_report_dates(series: pd.Series) -> pd.Series:
    """
    Support both ISO dates and legacy Excel report dates.

    Supported:
    2026-09-05
    2026-09-05 00:00:00
    05-09-26
    05-09-2026
    """

    raw = series.astype("string").str.strip()

    parsed = pd.Series(
        pd.NaT,
        index=series.index,
        dtype="datetime64[ns]",
    )

    formats = [
        "%Y-%m-%d",
        "%Y-%m-%d %H:%M:%S",
        "%d-%m-%y",
        "%d-%m-%Y",
        "%Y/%m/%d",
    ]

    for date_format in formats:
        missing = parsed.isna()

        parsed.loc[missing] = pd.to_datetime(
            raw.loc[missing],
            format=date_format,
            errors="coerce",
        )

    return parsed


def load_sales_data(source) -> pd.DataFrame:
    """Load and normalize the unified sales dataset."""

    df = _read_table(source)

    # Normalize column names
    df.columns = [
        str(col).strip().lower()
        for col in df.columns
    ]

    # Validate required columns
    missing = REQUIRED_COLUMNS - set(df.columns)

    if missing:
        raise ValueError(
            "Missing required columns: "
            + ", ".join(sorted(missing))
        )

    # Parse dates using multiple supported formats
    df["report_date"] = parse_report_dates(
        df["report_date"]
    )

    # Normalize text columns
    for column in ("product", "unit", "store"):
        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
        )

    # Convert numerical columns
    for column in ("qty", "total"):
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce",
        )

    # Add optional source file column
    if "source_file" not in df.columns:
        df["source_file"] = "uploaded_file"

    df["source_file"] = (
        df["source_file"]
        .fillna("unknown")
    )

    # Check whether dates were parsed successfully
    if df["report_date"].isna().all():
        examples = (
            df["report_date"]
            .head()
            .tolist()
        )

        raise ValueError(
            "No valid reporting dates found. "
            "Please check the report_date column format."
        )

    # Remove invalid records
    df = df.dropna(
        subset=[
            "report_date",
            "product",
            "qty",
            "total",
        ]
    ).copy()

    df = df[
        df["product"].ne("")
    ].copy()

    # Normalize dates
    df["report_date"] = (
        df["report_date"].dt.normalize()
    )

    return (
        df.sort_values(
            ["report_date", "product"]
        )
        .reset_index(drop=True)
    )


def product_names_may_be_corrupted(
    df: pd.DataFrame
) -> bool:
    """Detect potentially corrupted Arabic product names."""

    if df.empty:
        return False

    sample = (
        df["product"]
        .dropna()
        .astype(str)
    )

    if sample.empty:
        return False

    affected = sample.str.contains(
        r"\?",
        regex=True,
    ).mean()

    return affected > 0.10
