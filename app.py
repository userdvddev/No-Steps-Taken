from dataclasses import asdict
from pathlib import Path

import streamlit as st

from graph import CampusGraph, RouteResult
from map import read_asset
from ui import (
    RouteSelection,
    render_campus_map,
    render_header,
    render_overview,
    render_route_details,
    render_route_form,
    render_route_summary,
)


BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "campus_data.json"


@st.cache_resource
def load_campus_graph(data_path_str: str, file_mtime: float) -> CampusGraph:
    """Load and cache the campus graph, refreshing automatically when JSON changes."""
    _ = file_mtime
    return CampusGraph(data_path_str)


def main() -> None:
    st.set_page_config(
        page_title="No Steps Taken | UP Cebu",
        page_icon="🧭",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    st.markdown(f"<style>{read_asset('app.css')}</style>", unsafe_allow_html=True)

    if not DATA_PATH.exists():
        st.error(f"Campus data file not found at `{DATA_PATH}`.")
        st.stop()

    graph = load_campus_graph(str(DATA_PATH), DATA_PATH.stat().st_mtime)
    buildings = graph.get_buildings()
    if not buildings:
        st.error("The campus map does not contain any buildings.")
        st.stop()

    start_default = buildings.index("Entrance Gate") if "Entrance Gate" in buildings else 0
    end_default = buildings.index("Library") if "Library" in buildings else min(1, len(buildings) - 1)

    render_header()
    selection, confirmed = render_route_form(buildings, start_default, end_default)

    if confirmed:
        st.session_state["confirmed_route"] = {
            "result": graph.find_route(
                selection.start,
                selection.end,
                absolute_path=selection.absolute_path,
                require_step_free=selection.require_step_free,
                avoid_steep_slope=selection.avoid_steep_slope,
                require_flatness=selection.require_flatness,
            ),
            **asdict(selection),
        }

    confirmed_route = st.session_state.get("confirmed_route")
    route = confirmed_route["result"] if confirmed_route else RouteResult(found=False)
    if confirmed_route:
        selection = RouteSelection(
            start=confirmed_route["start"],
            end=confirmed_route["end"],
            absolute_path=confirmed_route["absolute_path"],
            require_step_free=confirmed_route["require_step_free"],
            avoid_steep_slope=confirmed_route["avoid_steep_slope"],
            require_flatness=confirmed_route["require_flatness"],
        )

    render_route_summary(selection.start, selection.end, route)
    render_campus_map(graph, route, selection, has_confirmed_route=bool(confirmed_route))
    render_route_details(
        graph, route, selection, has_confirmed_route=bool(confirmed_route)
    )
    render_overview(len(buildings), len(graph.get_unique_edges()))


if __name__ == "__main__":
    main()
