from __future__ import annotations

import pandas as pd
import plotly.express as px


def build_recruiter_chart(offers: pd.DataFrame, recruiters: pd.DataFrame) -> object:
    if offers.empty or recruiters.empty:
        return px.bar(title="Recruiter Acceptance Rate")

    merged = offers.merge(recruiters, on="recruiter_id", how="left")
    rates = (
        merged.groupby("recruiter_name")["offer_status"]
        .apply(lambda series: (series == "accepted").mean())
        .reset_index(name="acceptance_rate")
        .sort_values("acceptance_rate", ascending=False)
        .head(15)
    )
    fig = px.bar(rates, x="recruiter_name", y="acceptance_rate", color="recruiter_name", text="acceptance_rate", title="Recruiter Acceptance Rate")
    fig.update_traces(texttemplate="%{text:.0%}", textposition="outside")
    fig.update_yaxes(tickformat=".0%")
    return fig
