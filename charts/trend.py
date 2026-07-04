from __future__ import annotations

import pandas as pd
import plotly.express as px


def build_acceptance_trend(offers: pd.DataFrame) -> object:
    if offers.empty or "offer_created_at" not in offers.columns:
        return px.line(title="Acceptance Trend")

    trend_frame = offers.copy()
    trend_frame["month"] = trend_frame["offer_created_at"].dt.to_period("M").astype(str)
    trend = (
        trend_frame.groupby("month")["offer_status"]
        .apply(lambda series: (series == "accepted").mean())
        .reset_index(name="acceptance_rate")
    )
    fig = px.line(trend, x="month", y="acceptance_rate", markers=True, title="Acceptance Trend")
    fig.update_yaxes(tickformat=".0%")
    return fig
