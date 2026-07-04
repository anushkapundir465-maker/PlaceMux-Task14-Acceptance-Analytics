from __future__ import annotations

import pandas as pd
import plotly.express as px


def compute_kpis(offers: pd.DataFrame, esign_records: pd.DataFrame, audit_logs: pd.DataFrame) -> dict[str, float]:
    total_offers = int(len(offers))
    accepted_offers = int((offers["offer_status"] == "accepted").sum()) if "offer_status" in offers.columns else 0
    pending_offers = int((offers["offer_status"] == "pending").sum()) if "offer_status" in offers.columns else 0
    rejected_offers = int((offers["offer_status"] == "rejected").sum()) if "offer_status" in offers.columns else 0
    acceptance_rate = accepted_offers / total_offers if total_offers else 0.0

    acceptance_days = offers.loc[offers["offer_status"] == "accepted", "acceptance_time_days"]
    average_acceptance_time = float(acceptance_days.mean()) if not acceptance_days.empty else 0.0

    verified_esign = int((esign_records["signature_status"] == "verified").sum()) if "signature_status" in esign_records.columns else 0
    verified_esign_pct = verified_esign / len(esign_records) if len(esign_records) else 0.0
    tampered_count = int(esign_records["tampered"].sum()) if "tampered" in esign_records.columns else 0
    tamper_detection_pct = tampered_count / len(esign_records) if len(esign_records) else 0.0

    return {
        "total_offers": total_offers,
        "accepted_offers": accepted_offers,
        "pending_offers": pending_offers,
        "rejected_offers": rejected_offers,
        "acceptance_rate": acceptance_rate,
        "average_acceptance_time": average_acceptance_time,
        "verified_esign_pct": verified_esign_pct,
        "tamper_detection_pct": tamper_detection_pct,
        "audit_event_count": int(len(audit_logs)),
    }


def summarize_offer_status(offers: pd.DataFrame) -> object:
    counts = offers["offer_status"].value_counts().reset_index()
    counts.columns = ["status", "count"]
    fig = px.pie(counts, names="status", values="count", title="Offer Status Distribution")
    return fig


def build_business_insights(offers: pd.DataFrame, recruiters: pd.DataFrame, departments: pd.DataFrame, esign_records: pd.DataFrame) -> list[str]:
    offers_with_department = offers.merge(departments, on="department_id", how="left")
    department_rates = (
        offers_with_department.groupby("department_name")["offer_status"]
        .apply(lambda series: (series == "accepted").mean())
        .reset_index(name="acceptance_rate")
        .sort_values("acceptance_rate", ascending=False)
    )

    highest = department_rates.iloc[0] if not department_rates.empty else None
    lowest = department_rates.iloc[-1] if not department_rates.empty else None

    recruiter_rates = (
        offers.groupby("recruiter_id")["offer_status"]
        .apply(lambda series: (series == "accepted").mean())
        .reset_index(name="acceptance_rate")
        .sort_values("acceptance_rate", ascending=False)
    )
    best_recruiter = recruiters.merge(recruiter_rates, on="recruiter_id", how="left").sort_values("acceptance_rate", ascending=False).iloc[0] if not recruiters.empty else None

    pending_trend = offers[offers["offer_status"] == "rejected"].shape[0]
    average_delay = offers["acceptance_delay_days"].mean() if "acceptance_delay_days" in offers.columns else 0.0
    verification_rate = (esign_records["signature_status"] == "verified").mean() if "signature_status" in esign_records.columns else 0.0
    tampered_count = int(esign_records["tampered"].sum()) if "tampered" in esign_records.columns else 0

    insights = [
        f"Highest acceptance department: {highest['department_name']} at {highest['acceptance_rate']:.1%}" if highest is not None else "Highest acceptance department: unavailable",
        f"Lowest acceptance department: {lowest['department_name']} at {lowest['acceptance_rate']:.1%}" if lowest is not None else "Lowest acceptance department: unavailable",
        f"Best recruiter: {best_recruiter['recruiter_name']} with a {best_recruiter['acceptance_rate']:.1%} acceptance rate" if best_recruiter is not None else "Best recruiter: unavailable",
        f"Offer rejection trend: {pending_trend} offers closed as rejected in the current cycle.",
        f"Average acceptance delay: {average_delay:.1f} days between creation and acceptance.",
        f"eSign verification rate: {verification_rate:.1%} of captured signatures are verified.",
        f"Tampered offers detected: {tampered_count} records flagged for tampering.",
        "Recommendation: prioritize high-performing recruiters and tighten verification controls in low-acceptance departments.",
    ]
    return insights


def build_audit_summary(audit_logs: pd.DataFrame) -> object:
    counts = audit_logs.groupby("event_name").size().reset_index(name="count")
    fig = px.bar(counts, x="event_name", y="count", color="event_name", text="count", title="Audit Trail Analytics")
    fig.update_layout(xaxis_title="Event", yaxis_title="Count")
    return fig
