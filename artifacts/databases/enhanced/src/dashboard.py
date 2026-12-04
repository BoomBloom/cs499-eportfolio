"""
Enhanced Plotly Dash dashboard for Grazioso Salvare.

Improvements over the CS 340 baseline (`ProjectTwoDashboard.ipynb`):
- Zero hardcoded credentials; loads MongoDB settings via `AnimalShelterRepository` (.env)
- Uses ESR-indexed queries (`find_rescue_candidates`) instead of unindexed `$regex` scans
- Offloads chart aggregation from client-side Pandas grouping to server-side MongoDB
  `$facet` / `$group` pipelines (`get_dashboard_summary_facet`)
"""

from __future__ import annotations

import os

import dash_leaflet as dl
import pandas as pd
import plotly.express as px
from dash import Dash, dash_table, dcc, html
from dash.dependencies import Input, Output

from src.database import AnimalShelterRepository
from src.schemas import RescueAnimalFilter, RescueType


def create_dashboard(repository: AnimalShelterRepository | None = None) -> Dash:
    """Build and configure the Dash dashboard application."""
    repo = repository or AnimalShelterRepository()
    initial_filter = RescueAnimalFilter(rescue_type=RescueType.ALL, limit=250)
    initial_records = repo.find_rescue_candidates(initial_filter)
    df = pd.DataFrame.from_records(initial_records)

    app = Dash(__name__)
    app.layout = html.Div(
        [
            html.Center(html.B(html.H1("Grazioso Salvare Rescue Dashboard (Enhanced)"))),
            html.Center(
                html.P(
                    "Powered by Indexed MongoDB Queries & Server-Side Aggregation Pipelines"
                )
            ),
            html.Hr(),
            html.Div(
                dcc.RadioItems(
                    id="filter-type",
                    options=[
                        {"label": "Water Rescue", "value": RescueType.WATER.value},
                        {
                            "label": "Mountain or Wilderness Rescue",
                            "value": RescueType.MOUNTAIN.value,
                        },
                        {
                            "label": "Disaster or Individual Tracking",
                            "value": RescueType.DISASTER.value,
                        },
                        {"label": "All Animals (Reset)", "value": RescueType.ALL.value},
                    ],
                    value=RescueType.ALL.value,
                    labelStyle={"display": "inline-block", "margin-right": "20px"},
                )
            ),
            html.Hr(),
            dash_table.DataTable(
                id="datatable-id",
                columns=[
                    {"name": col, "id": col, "deletable": False, "selectable": True}
                    for col in df.columns
                ],
                data=df.to_dict("records"),
                page_size=10,
                page_action="native",
                sort_action="native",
                filter_action="native",
                row_selectable="single",
                selected_rows=[0] if not df.empty else [],
                style_table={"overflowX": "auto"},
                style_cell={"textAlign": "left", "minWidth": "100px"},
            ),
            html.Br(),
            html.Hr(),
            html.Div(
                className="row",
                style={"display": "flex"},
                children=[
                    html.Div(id="graph-id", className="col s12 m6", style={"width": "50%"}),
                    html.Div(id="map-id", className="col s12 m6", style={"width": "50%"}),
                ],
            ),
        ]
    )

    @app.callback(
        Output("datatable-id", "data"),
        [Input("filter-type", "value")],
    )
    def update_table(filter_value: str) -> list[dict]:
        rescue_enum = RescueType(filter_value or RescueType.ALL.value)
        records = repo.find_rescue_candidates(
            RescueAnimalFilter(rescue_type=rescue_enum, limit=500)
        )
        return records

    @app.callback(
        Output("graph-id", "children"),
        [Input("filter-type", "value")],
    )
    def update_breed_chart(filter_value: str) -> list:
        rescue_enum = RescueType(filter_value or RescueType.ALL.value)
        summary = repo.get_dashboard_summary_facet(
            RescueAnimalFilter(rescue_type=rescue_enum)
        )
        breed_dist = summary.get("breed_distribution", [])
        if not breed_dist:
            return [html.P("No matching animals for this filter.")]

        agg_df = pd.DataFrame(breed_dist)
        return [
            dcc.Graph(
                figure=px.pie(
                    agg_df,
                    names="breed",
                    values="count",
                    title="Preferred Animals by Breed (MongoDB $facet Aggregation)",
                )
            )
        ]

    @app.callback(
        Output("map-id", "children"),
        [
            Input("datatable-id", "derived_virtual_data"),
            Input("datatable-id", "derived_virtual_selected_rows"),
        ],
    )
    def update_map(view_data: list[dict] | None, selected_rows: list[int] | None) -> list:
        if not view_data:
            return [html.P("No matching animals for this filter.")]

        dff = pd.DataFrame.from_dict(view_data)
        if dff.empty:
            return [html.P("No matching animals for this filter.")]

        row = selected_rows[0] if selected_rows else 0
        row = min(row, len(dff) - 1)

        lat = float(dff.iloc[row]["location_lat"])
        lon = float(dff.iloc[row]["location_long"])
        return [
            dl.Map(
                style={"width": "100%", "height": "500px"},
                center=[lat, lon],
                zoom=10,
                children=[
                    dl.TileLayer(id="base-layer-id"),
                    dl.Marker(
                        position=[lat, lon],
                        children=[
                            dl.Tooltip(str(dff.iloc[row]["breed"])),
                            dl.Popup(
                                [
                                    html.H4("Animal Name"),
                                    html.P(str(dff.iloc[row].get("name", "Unknown"))),
                                ]
                            ),
                        ],
                    ),
                ],
            )
        ]

    return app


if __name__ == "__main__":
    host = os.getenv("DASH_HOST", "127.0.0.1")
    port = int(os.getenv("DASH_PORT", "8050"))
    dash_app = create_dashboard()
    dash_app.run(debug=False, host=host, port=port)
