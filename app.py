import html
from pathlib import Path

import streamlit as st

from graph import CampusGraph, RouteResult
from map import build_campus_map_html, read_asset


BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "campus_data.json"


@st.cache_resource
def load_campus_graph(data_path_str: str, file_mtime: float) -> CampusGraph:
    """Load and cache the campus graph, refreshing automatically when JSON changes."""
    _ = file_mtime
    return CampusGraph(data_path_str)


def format_duration(seconds: int) -> str:
    minutes, remaining_seconds = divmod(seconds, 60)
    if not minutes:
        return f"{remaining_seconds} sec"
    if not remaining_seconds:
        return f"{minutes} min"
    return f"{minutes} min {remaining_seconds} sec"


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

    st.markdown('<h1 class="hero-title">No Steps Taken</h1>', unsafe_allow_html=True)
    st.markdown(
        '<p class="hero-copy">Find wheelchair-accessible routes around UP Cebu, with details on steps, slopes, and terrain.</p>',
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        st.markdown('<div class="section-title">Plan a route</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="section-copy">Choose your locations and access preferences.</div>',
            unsafe_allow_html=True,
        )
        with st.form("route_planner"):
            location_start, location_end = st.columns(2)
            start = location_start.selectbox("Starting point", buildings, index=start_default)
            end = location_end.selectbox("Destination", buildings, index=end_default)

            st.markdown("**Access preferences**")
            preference_one, preference_two = st.columns(2)
            with preference_one:
                require_step_free = st.checkbox(
                    "Require step-free paths",
                    value=True,
                    help="If no step-free route exists, the planner can show a route that may require assistance.",
                )
                avoid_steep_slope = st.checkbox(
                    "Avoid steep slopes",
                    value=True,
                    help="Exclude walkways marked as steep in the campus data.",
                )
            with preference_two:
                require_flatness = st.checkbox(
                    "Use only paths marked flat",
                    value=False,
                    help="Only include walkways explicitly marked flat in the campus data.",
                )
                absolute_path = st.checkbox(
                    "Show unrestricted route",
                    value=False,
                    help="Ignore the path preferences above. Check route details carefully before travelling.",
                )
            st.caption(
                "Walkway times are rough 1–3 minute estimates, not measured wheelchair travel times. "
                "Please verify routes on campus."
            )
            confirmed = st.form_submit_button(
                "Confirm route",
                type="primary",
                use_container_width=True,
            )

    if confirmed:
        st.session_state["confirmed_route"] = {
            "result": graph.find_route(
                start,
                end,
                absolute_path=absolute_path,
                require_step_free=require_step_free,
                avoid_steep_slope=avoid_steep_slope,
                require_flatness=require_flatness,
            ),
            "start": start,
            "end": end,
            "absolute_path": absolute_path,
            "require_step_free": require_step_free,
            "avoid_steep_slope": avoid_steep_slope,
            "require_flatness": require_flatness,
        }

    confirmed_route = st.session_state.get("confirmed_route")
    route = confirmed_route["result"] if confirmed_route else RouteResult(found=False)
    if confirmed_route:
        start = confirmed_route["start"]
        end = confirmed_route["end"]
        absolute_path = confirmed_route["absolute_path"]
        require_step_free = confirmed_route["require_step_free"]
        avoid_steep_slope = confirmed_route["avoid_steep_slope"]
        require_flatness = confirmed_route["require_flatness"]

    if route.found:
        start_name = html.escape(start)
        end_name = html.escape(end)
        estimated_travel = format_duration(route.total_time)
        st.markdown(
            f"""
            <div class="panel route-highlight" role="group" aria-label="Confirmed route summary">
                <div class="route-highlight-location">
                    <div class="route-highlight-place">
                        <span class="route-highlight-label">From</span>
                        <span class="route-highlight-name">{start_name}</span>
                    </div>
                    <div class="route-highlight-place">
                        <span class="route-highlight-label">To</span>
                        <span class="route-highlight-name">{end_name}</span>
                    </div>
                </div>
                <div class="route-highlight-details">
                    <div class="route-highlight-stat">
                        <span class="route-highlight-label">Estimated travel</span>
                        <span class="route-highlight-value">{estimated_travel}</span>
                    </div>
                    <div class="route-highlight-stat">
                        <span class="route-highlight-label">Campus stops</span>
                        <span class="route-highlight-value">{len(route.path)}</span>
                    </div>
                    <div class="route-highlight-stat">
                        <span class="route-highlight-label">Walkway segments</span>
                        <span class="route-highlight-value">{len(route.edges)}</span>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown('<div class="section-title">Campus network</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-copy">Explore the buildings and walkways. Hover for access details, or drag and zoom the map.</div>',
        unsafe_allow_html=True,
    )
    map_html = build_campus_map_html(
        graph,
        route,
        absolute_path=absolute_path if confirmed_route else False,
        require_step_free=require_step_free if confirmed_route else True,
        avoid_steep_slope=avoid_steep_slope if confirmed_route else True,
        require_flatness=require_flatness if confirmed_route else False,
        start_node=start,
        end_node=end,
    )
    st.iframe(map_html, width="stretch", height=585)

    with st.container():
        st.markdown('<div id="route-result"></div>', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Shortest accessible route</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="section-copy">Fastest route found by Dijkstra’s algorithm using the selected access preferences.</div>',
            unsafe_allow_html=True,
        )

    if route.found:
        if absolute_path:
            st.markdown(
                '<div class="note">This is an unrestricted route. Accessibility preferences were not applied.</div>',
                unsafe_allow_html=True,
            )
        elif route.needs_help:
            st.warning(
                "No fully step-free route was found. This alternative may require assistance."
            )
        elif require_step_free:
            st.markdown(
                '<div class="note safe-note">The selected walkways are marked step-free in the campus data. Please confirm current conditions on site.</div>',
                unsafe_allow_html=True,
            )
        st.markdown('<div class="section-title">Route sequence</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="section-copy">This list shows each stop in the order you’ll pass it.</div>',
            unsafe_allow_html=True,
        )
        for index, building in enumerate(route.path):
            node = graph.nodes[building]
            role = "Starting point" if index == 0 else "Destination" if index == len(route.path) - 1 else "Campus stop"
            access = "Step-free entrance marked" if node.step_free else "Entrance may have steps"
            dot_class = "destination" if index == len(route.path) - 1 else ""
            safe_building = html.escape(building)
            st.markdown(
                f"""
                <div class="stop-card">
                    <span class="stop-dot {dot_class}">{index + 1}</span>
                    <span><span class="stop-name">{safe_building}</span><span class="stop-type">{role}<br>{access}</span></span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if index < len(route.edges):
                edge = route.edges[index]
                with st.expander(f"{edge.time} sec walkway details", expanded=False):
                    st.markdown(
                        "\n".join(
                            [
                                f"- {'Step-free' if edge.step_free else 'Steps on path'}",
                                f"- {'Steep slope flagged' if edge.steep_slope else 'No steep slope flagged'}",
                                f"- {'Marked flat' if edge.flatness else 'Flatness unconfirmed'}",
                            ]
                        )
                    )

        if route.warnings:
            st.markdown("#### Accessibility notes")
            for warning in route.warnings:
                st.warning(warning, icon="⚠️")
    else:
        st.info(
            "Choose your locations and access preferences above, then confirm the route to see the result.",
            icon="🧭",
        )

    st.markdown('<div class="section-title">Route at a glance</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-copy">A little context for your trip.</div>',
        unsafe_allow_html=True,
    )
    campus_column, reading_column, safety_column = st.columns([0.9, 1.2, 1.2], gap="medium")
    with campus_column:
        st.markdown(
            f"""
            <div class="panel">
                <div class="eyebrow">Campus network</div>
                <div style="font-size:2rem;font-weight:720;letter-spacing:-.04em">{len(buildings)}</div>
                <div class="stat-label">buildings and landmarks</div>
                <hr style="border:0;border-top:1px solid #e5e6df;margin:1rem 0">
                <div style="font-size:2rem;font-weight:720;letter-spacing:-.04em">{len(graph.get_unique_edges())}</div>
                <div class="stat-label">mapped walkway connections</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with reading_column:
        st.markdown(
            """
            <div class="panel">
                <div class="section-title">How to read this</div>
                <p class="section-copy" style="margin-top:.65rem">
                    Travel times are rough estimates, not measured wheelchair travel times.
                    Surface and access conditions should be checked on campus.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with safety_column:
        st.markdown(
            """
            <div class="note">
                <strong>Before you go</strong><br>
                Campus access conditions can change. Check entrances and walkways in person
                and ask campus staff for help if a segment is blocked or inaccessible.
            </div>
            """,
            unsafe_allow_html=True,
        )


if __name__ == "__main__":
    main()
