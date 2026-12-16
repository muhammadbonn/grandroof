import pandas as pd

def daily_sales(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("report_date", as_index=False)
          .agg(
              sales=("total", "sum"),
              quantity=("qty", "sum"),
              product_lines=("product", "size"),
              unique_products=("product", "nunique"),
          )
          .sort_values("report_date")
    )


def product_performance(df: pd.DataFrame) -> pd.DataFrame:
    result = (
        df.groupby("product", as_index=False)
          .agg(
              total_sales=("total", "sum"),
              total_quantity=("qty", "sum"),
              sales_lines=("product", "size"),
              average_line_value=("total", "mean"),
          )
          .sort_values("total_sales", ascending=False)
    )
    result["sales_share_pct"] = (
        result["total_sales"] / result["total_sales"].sum() * 100
    )
    result["cumulative_sales_share_pct"] = result["sales_share_pct"].cumsum()
    return result


def weekday_performance(df: pd.DataFrame) -> pd.DataFrame:
    daily = daily_sales(df)
    daily["weekday_number"] = daily["report_date"].dt.dayofweek
    daily["weekday"] = daily["report_date"].dt.day_name()

    result = (
        daily.groupby(["weekday_number", "weekday"], as_index=False)
             .agg(
                 average_sales=("sales", "mean"),
                 total_sales=("sales", "sum"),
                 reporting_days=("sales", "size"),
             )
             .sort_values("weekday_number")
    )
    return result


def summary_metrics(df: pd.DataFrame) -> dict:
    days = daily_sales(df)
    return {
        "total_sales": float(df["total"].sum()),
        "total_quantity": float(df["qty"].sum()),
        "reporting_days": int(df["report_date"].nunique()),
        "products": int(df["product"].nunique()),
        "average_daily_sales": float(days["sales"].mean()) if not days.empty else 0.0,
        "best_day_sales": float(days["sales"].max()) if not days.empty else 0.0,
        "stores": int(df["store"].nunique()),
        "records": int(len(df)),
    }
