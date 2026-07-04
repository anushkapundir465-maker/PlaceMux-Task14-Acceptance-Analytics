from __future__ import annotations

import pandas as pd
import plotly.express as px


def build_acceptance_heatmap(offers: pd.DataFrame, departments: pd.DataFrame, locations: pd.DataFrame) -> object:
    if offers.empty:
        return px.imshow([[0]], title="Department Acceptance Rate")

    merged = offers.merge(departments, on="department_id", how="left").merge(locations, on="location_id", how="left")
    pivot = (
        merged.groupby(["department_name", "location_name"])["offer_status"]
        .apply(lambda series: (series == "accepted").mean())
        .reset_index(name="acceptance_rate")
    )
    heatmap = pivot.pivot(index="department_name", columns="location_name", values="acceptance_rate")
    fig = px.imshow(heatmap, text_auto=".0%", color_continuous_scale="Viridis", title="Acceptance Heatmap")
    return fig
