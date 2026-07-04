from __future__ import annotations

import io
from typing import Any

import pandas as pd
import streamlit as st

from charts.funnel import build_funnel_chart
from charts.heatmap import build_acceptance_heatmap
from charts.recruiter import build_recruiter_chart
from charts.trend import build_acceptance_trend
from utils.analytics import (
    build_audit_summary,
    build_business_insights,
    compute_kpis,
    summarize_offer_status,
)
from utils.exports import export_dashboard_bundle
from utils.helpers import safe_read_csv
from utils.sample_data import generate_enterprise_data
from utils.validation import validate_and_clean_dataframes

st.set_page_config(page_title="PlaceMux – Acceptance Analytics", page_icon="📈", layout="wide")


@st.cache_data(show_spinner=False)
def load_data() -> dict[str, Any]:
    return generate_enterprise_data()


@st.cache_data(show_spinner=False)
def validate_dataframes(dataframes: dict[str, pd.DataFrame]) -> tuple[dict[str, pd.DataFrame], pd.DataFrame]:
    return validate_and_clean_dataframes(dataframes)


def prepare_dashboard_frames(uploaded_files: dict[str, Any] | None = None) -> tuple[dict[str, pd.DataFrame], pd.DataFrame]:
    generated = load_data()
    uploaded_frames: dict[str, pd.DataFrame] = {}

    upload_targets = {
        "candidates": "candidates.csv",
        "offers": "offers.csv",
        "esign_records": "esign.csv",
        "audit_logs": "audit_logs.csv",
        "recruiters": "recruiters.csv",
        "departments": "departments.csv",
        "locations": "locations.csv",
    }

    for key, label in upload_targets.items():
        uploaded_file = uploaded_files.get(key) if uploaded_files else None
        if uploaded_file is None:
            continue
        try:
            frame = safe_read_csv(uploaded_file)
            if frame.empty:
                st.warning(f"The uploaded file {label} was empty; falling back to generated data.")
                continue
            uploaded_frames[key] = frame
        except Exception:
            st.warning(f"The uploaded file {label} could not be read; falling back to generated data.")

    combined = {**generated, **uploaded_frames}
    cleaned, report = validate_dataframes(combined)
    return cleaned, report


def main() -> None:
    st.title("PlaceMux – Task 14 Acceptance Analytics")
    st.caption("An enterprise-grade acceptance lifecycle dashboard that combines offers, signatures, audit trails, and recruiter performance into one demoable view.")

    with st.sidebar:
        st.header("Data Sources")
        st.markdown("Upload CSVs to replace generated data. Invalid or missing uploads fall back safely to enterprise sample data.")

        upload_targets = {
            "candidates": "Candidates",
            "offers": "Offers",
            "esign_records": "eSign Records",
            "audit_logs": "Audit Logs",
            "recruiters": "Recruiters",
            "departments": "Departments",
            "locations": "Locations",
        }

        uploaded_files: dict[str, Any] = {}
        for key, label in upload_targets.items():
            uploaded_files[key] = st.file_uploader(
                f"Upload {label} CSV",
                type=["csv"],
                key=f"upload_{key}",
            )

        st.divider()
        st.subheader("Export Manager")
        export_mode = st.radio("Export format", ["CSV Bundle", "Excel Workbook", "Validation Report"], horizontal=True)

    data, validation_report = prepare_dashboard_frames(uploaded_files)

    offers = data.get("offers", pd.DataFrame())
    candidates = data.get("candidates", pd.DataFrame())
    esign_records = data.get("esign_records", pd.DataFrame())
    audit_logs = data.get("audit_logs", pd.DataFrame())
    recruiters = data.get("recruiters", pd.DataFrame())
    departments = data.get("departments", pd.DataFrame())
    locations = data.get("locations", pd.DataFrame())

    if offers.empty:
        st.error("No offer data is available. Please upload valid CSV files or retry with generated sample data.")
        return

    with st.expander("Validation Report", expanded=False):
        st.dataframe(validation_report, use_container_width=True)

    kpis = compute_kpis(offers, esign_records, audit_logs)

    col1, col2, col3, col4, col5, col6 = st.columns(6)
    metrics = [
        ("Total Offers", kpis["total_offers"], "All offers created in the lifecycle"),
        ("Accepted Offers", kpis["accepted_offers"], "Offers that progressed to acceptance"),
        ("Pending Offers", kpis["pending_offers"], "Offers still awaiting a decision"),
        ("Rejected Offers", kpis["rejected_offers"], "Offers closed due to rejection"),
        ("Acceptance Rate", f"{kpis['acceptance_rate']:.1%}", "Accepted as a share of total offers"),
        ("Avg. Acceptance Time", f"{kpis['average_acceptance_time']:.1f} days", "Median time to accept after offer creation"),
    ]
    for column, (title, value, caption) in zip([col1, col2, col3, col4, col5, col6], metrics):
        with column:
            st.metric(title, value, help=caption)

    st.divider()
    st.subheader("Executive KPI Cards")
    cols = st.columns(3)
    with cols[0]:
        st.metric("Verified eSign %", f"{kpis['verified_esign_pct']:.1%}", help="Share of signatures that are verified")
    with cols[1]:
        st.metric("Tamper Detection %", f"{kpis['tamper_detection_pct']:.1%}", help="Offers flagged as tampered during verification")
    with cols[2]:
        st.metric("Audit Events", f"{kpis['audit_event_count']:,}", help="Total audit events captured")

    st.divider()
    st.subheader("Lifecycle and Performance Analytics")
    funnel_col, trend_col = st.columns([1, 1])
    with funnel_col:
        st.plotly_chart(build_funnel_chart(offers), use_container_width=True)
    with trend_col:
        st.plotly_chart(build_acceptance_trend(offers), use_container_width=True)

    status_col, department_col = st.columns([1, 1])
    with status_col:
        st.plotly_chart(summarize_offer_status(offers), use_container_width=True)
    with department_col:
        st.plotly_chart(build_acceptance_heatmap(offers, departments, locations), use_container_width=True)

    recruiter_col, esign_col = st.columns([1, 1])
    with recruiter_col:
        st.plotly_chart(build_recruiter_chart(offers, recruiters), use_container_width=True)
    with esign_col:
        st.plotly_chart(build_esign_dashboard(offers, esign_records), use_container_width=True)

    audit_col, tamper_col = st.columns([1, 1])
    with audit_col:
        st.plotly_chart(build_audit_summary(audit_logs), use_container_width=True)
    with tamper_col:
        st.plotly_chart(build_tamper_dashboard(esign_records), use_container_width=True)

    st.divider()
    st.subheader("Executive Insights")
    insights = build_business_insights(offers, recruiters, departments, esign_records)
    for insight in insights:
        st.write(f"• {insight}")

    st.divider()
    st.subheader("Verification and Audit Detail")
    verification_tab, audit_tab, tamper_tab = st.tabs(["Verification", "Audit Trail", "Tamper Evidence"])

    with verification_tab:
        verification_summary = esign_records.groupby("signature_status").size().reset_index(name="records")
        st.dataframe(verification_summary, use_container_width=True)

    with audit_tab:
        audit_preview = audit_logs.head(20)[["offer_id", "event_name", "event_timestamp"]].copy()
        st.dataframe(audit_preview, use_container_width=True)

    with tamper_tab:
        tampered_rows = esign_records.loc[esign_records["tampered"] == True, ["offer_id", "original_hash", "current_hash", "verification_result", "signature_status"]].head(20)
        if tampered_rows.empty:
            st.info("No tampered signatures were detected in the current dataset.")
        else:
            st.dataframe(tampered_rows, use_container_width=True)

    st.divider()
    if export_mode == "CSV Bundle":
        bundle_bytes = export_dashboard_bundle(data, validation_report, format_name="csv")
        st.download_button("Download CSV Bundle", bundle_bytes, file_name="placemux_dashboard_bundle.zip", mime="application/zip")
    elif export_mode == "Excel Workbook":
        workbook_bytes = export_dashboard_bundle(data, validation_report, format_name="excel")
        st.download_button("Download Excel Workbook", workbook_bytes, file_name="placemux_dashboard_workbook.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    else:
        report_bytes = export_dashboard_bundle(data, validation_report, format_name="validation")
        st.download_button("Download Validation Report", report_bytes, file_name="placemux_validation_report.csv", mime="text/csv")


def build_esign_dashboard(offers: pd.DataFrame, esign_records: pd.DataFrame) -> Any:
    import plotly.express as px

    status_counts = esign_records.groupby("signature_status").size().reset_index(name="records")
    fig = px.bar(
        status_counts,
        x="signature_status",
        y="records",
        color="signature_status",
        text="records",
        title="eSign Verification Dashboard",
    )
    fig.update_layout(xaxis_title="Signature Status", yaxis_title="Record Count")
    return fig


def build_tamper_dashboard(esign_records: pd.DataFrame) -> Any:
    import plotly.graph_objects as go

    status_counts = esign_records["tampered"].value_counts().reset_index()
    status_counts.columns = ["tampered", "records"]
    status_counts["tampered"] = status_counts["tampered"].map({True: "Tampered", False: "Verified"})
    fig = go.Figure(go.Bar(x=status_counts["tampered"], y=status_counts["records"], marker_color=["#ef4444", "#22c55e"]))
    fig.update_layout(title="Tamper Detection Dashboard", xaxis_title="Status", yaxis_title="Record Count")
    return fig


if __name__ == "__main__":
    main()
