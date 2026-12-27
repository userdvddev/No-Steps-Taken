import html
from dataclasses import dataclass
from string import Template

import streamlit as st

from graph import CampusGraph, RouteResult
from map import build_campus_map_html, read_asset


@dataclass(frozen=True)
class RouteSelection:
    start: str
    end: str
    absolute_path: bool
    require_step_free: bool
    avoid_steep_slope: bool
    require_flatness: bool


def _render_template(filename: str, **values: object) -> str:
    template = Template(read_asset(f"templates/{filename}"))
    escaped_values = {
        key: html.escape(str(value), quote=True) for key, value in values.items()
    }
    return template.substitute(escaped_values)


def _format_duration(seconds: int) -> str:
    minutes, remaining_seconds = divmod(seconds, 60)
    if not minutes:
        return f"{remaining_seconds} sec"
    if not remaining_seconds:
        return f"{minutes} min"
    return f"{minutes} min {remaining_seconds} sec"


def render_header() -> None:
    st.markdown('<h1 class="hero-title">No Steps Taken</h1>', unsafe_allow_html=True)
    st.markdown(
        '<p class="hero-copy">Find wheelchair-accessible routes around UP Cebu, with details on steps, slopes, and terrain.</p>',
        unsafe_allow_html=True,
    )


def render_route_form(
    buildings: list[str], start_default: int, end_default: int
) -> tuple[RouteSelection, bool]:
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
                "Travel times use a rough 0.8 m/s wheelchair speed estimate. Actual speeds and "
                "conditions vary; please verify routes on campus."
            )
            confirmed = st.form_submit_button(
                "Confirm route",
                type="primary",
                use_container_width=True,
            )

    selection = RouteSelection(
        start=start,
        end=end,
        absolute_path=absolute_path,
        require_step_free=require_step_free,
        avoid_steep_slope=avoid_steep_slope,
        require_flatness=require_flatness,
    )
    return selection, confirmed


def render_route_summary(start: str, end: str, route: RouteResult) -> None:
    if not route.found:
        return
    st.markdown(
        _render_template(
            "route-summary.html",
            start_name=start,
            end_name=end,
            estimated_travel=_format_duration(route.total_time),
            stop_count=len(route.path),
            segment_count=len(route.edges),
        ),
        unsafe_allow_html=True,
    )


def render_campus_map(
    graph: CampusGraph,
    route: RouteResult,
    selection: RouteSelection,
    *,
    has_confirmed_route: bool,
) -> None:
    st.markdown('<div class="section-title">Campus network</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-copy">Explore the buildings and walkways. Hover for access details, or drag and zoom the map.</div>',
        unsafe_allow_html=True,
    )
    map_html = build_campus_map_html(
        graph,
        route,
        absolute_path=selection.absolute_path if has_confirmed_route else False,
        require_step_free=selection.require_step_free if has_confirmed_route else True,
        avoid_steep_slope=selection.avoid_steep_slope if has_confirmed_route else True,
        require_flatness=selection.require_flatness if has_confirmed_route else False,
        start_node=selection.start,
        end_node=selection.end,
    )
    st.iframe(map_html, width="stretch", height=585)


def render_route_details(
    graph: CampusGraph,
    route: RouteResult,
    selection: RouteSelection,
    *,
    has_confirmed_route: bool,
) -> None:
    with st.container():
        st.markdown('<div id="route-result"></div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="section-title">Shortest accessible route</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="section-copy">Fastest route found by Dijkstra’s algorithm using the selected access preferences.</div>',
            unsafe_allow_html=True,
        )

    if not route.found:
        message = (
            "No route matches these preferences. Try changing your access preferences "
            "or selecting different locations."
            if has_confirmed_route
            else "Choose your locations and access preferences above, then confirm the route to see the result."
        )
        st.info(message, icon="🧭")
        return

    if selection.absolute_path:
        st.markdown(
            '<div class="note">This is an unrestricted route. Accessibility preferences were not applied.</div>',
            unsafe_allow_html=True,
        )
    elif route.needs_help:
        st.warning("No fully step-free route was found. This alternative may require assistance.")
    elif selection.require_step_free:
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
        role = (
            "Starting point"
            if index == 0
            else "Destination"
            if index == len(route.path) - 1
            else "Campus stop"
        )
        access = "Step-free entrance marked" if node.step_free else "Entrance may have steps"
        dot_class = "destination" if index == len(route.path) - 1 else ""
        st.markdown(
            _render_template(
                "stop-card.html",
                dot_class=dot_class,
                stop_number=index + 1,
                building_name=building,
                role=role,
                access=access,
            ),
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


def render_overview(building_count: int, walkway_count: int) -> None:
    st.markdown(
        _render_template(
            "route-overview.html",
            building_count=building_count,
            walkway_count=walkway_count,
        ),
        unsafe_allow_html=True,
    )
