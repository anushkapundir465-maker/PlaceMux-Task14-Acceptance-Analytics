from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go


def build_funnel_chart(offers: pd.DataFrame) -> go.Figure:
    counts = {
        "Offers Created": len(offers),
        "Offers Sent": int((offers["offer_status"] != "rejected").sum()) if "offer_status" in offers.columns else len(offers),
        "Offers Viewed": int((offers["offer_status"].isin(["accepted", "pending", "rejected"])).sum()) if "offer_status" in offers.columns else len(offers),
        "Accepted": int((offers["offer_status"] == "accepted").sum()) if "offer_status" in offers.columns else 0,
    }
    labels = list(counts.keys())
    values = list(counts.values())
    fig = go.Figure(go.Funnel(y=labels, x=values, textinfo="value+percent initial"))
    fig.update_layout(title="Offer → Acceptance Funnel")
    return fig
