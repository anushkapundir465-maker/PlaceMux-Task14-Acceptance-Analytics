from __future__ import annotations

import io
import zipfile
from typing import Any

import pandas as pd


def export_dashboard_bundle(dataframes: dict[str, pd.DataFrame], validation_report: pd.DataFrame, format_name: str) -> bytes:
    if format_name == "csv":
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
            for name, frame in dataframes.items():
                archive.writestr(f"{name}.csv", frame.to_csv(index=False).encode("utf-8"))
            archive.writestr("validation_report.csv", validation_report.to_csv(index=False).encode("utf-8"))
        buffer.seek(0)
        return buffer.getvalue()

    if format_name == "excel":
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            for name, frame in dataframes.items():
                frame.to_excel(writer, sheet_name=name[:30], index=False)
            validation_report.to_excel(writer, sheet_name="validation_report", index=False)
        buffer.seek(0)
        return buffer.getvalue()

    if format_name == "validation":
        return validation_report.to_csv(index=False).encode("utf-8")

    raise ValueError("Unsupported export format")
