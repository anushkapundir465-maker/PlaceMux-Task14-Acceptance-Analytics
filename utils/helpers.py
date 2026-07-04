from __future__ import annotations

from typing import Any

import pandas as pd


def safe_read_csv(uploaded_file: Any) -> pd.DataFrame:
    return pd.read_csv(uploaded_file)


def normalize_text(series: pd.Series) -> pd.Series:
    return series.astype(str).str.strip()


def to_datetime_safe(series: pd.Series) -> pd.Series:
    return pd.to_datetime(series, errors="coerce")


def format_metric(value: float) -> str:
    if value >= 1000:
        return f"{value:,.0f}"
    return f"{value:,.2f}".rstrip("0").rstrip(".")
