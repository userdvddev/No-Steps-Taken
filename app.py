import html
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from graph import CampusGraph


st.set_page_config(
    page_title="No Steps Taken | UP Cebu",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    :root {
        --ink: #292b2a;
        --muted: #727772;
        --paper: #f5f5f1;
        --card: #ffffff;
        --line: #e5e6df;
        --accent: #783f4c;
        --accent-soft: #f2e9eb;
        --green: #496d5c;
        --green-soft: #eaf1ec;
        --amber: #87633d;
        --amber-soft: #f6f0e5;
    }
    .stApp { background: var(--paper); color: var(--ink); }
    header[data-testid="stHeader"] {
        position: fixed !important; top: 0; left: 0; right: 0;
        z-index: 1002 !important; height: 3.5rem;
        background: rgba(245, 245, 241, .97);
        backdrop-filter: blur(10px);
        border-bottom: 1px solid var(--line);
    }
    [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] { display: none !important; }
    .block-container { max-width: 1180px; padding-top: 5rem !important; padding-bottom: 3rem; }
    h1, h2, h3 { color: var(--ink) !important; letter-spacing: -0.035em; }
    p, label, [data-testid="stWidgetLabel"] p { color: var(--ink); }
    [data-testid="stSelectbox"] label,
    [data-testid="stCheckbox"] label,
    [data-testid="stWidgetLabel"] p { color: var(--ink) !important; }
    [data-baseweb="select"] *, [data-baseweb="popover"] * { color: var(--ink) !important; }
    [data-testid="stMetricLabel"], [data-testid="stMetricValue"] { color: var(--ink) !important; }
    [data-testid="stVerticalBlockBorderWrapper"] {
        background: var(--card); border-color: var(--line) !important; border-radius: 18px;
    }
    .eyebrow {
        color: var(--accent); font-size: .73rem; font-weight: 750;
        letter-spacing: .13em; text-transform: uppercase; margin-bottom: .45rem;
    }
    .hero-title { color: var(--ink); font-size: clamp(2rem, 4vw, 3.25rem); line-height: 1.08; font-weight: 720; margin: 0; white-space: nowrap; }
    .hero-copy { color: var(--muted); font-size: 1.02rem; margin-top: .75rem; max-width: 100%; }
    @media (min-width: 700px) { .hero-copy { white-space: nowrap; } }
    .section-title { color: var(--ink); font-size: 1.2rem; font-weight: 700; margin: 0 0 .25rem; }
    .section-copy { color: var(--muted); font-size: .9rem; margin: 0 0 1rem; }
    .panel {
        color: var(--ink); background: var(--card); border: 1px solid var(--line); border-radius: 18px;
        padding: 1.35rem 1.45rem; margin: .55rem 0 1.05rem;
        box-shadow: 0 5px 18px rgba(34, 39, 34, .035);
    }
    .route-highlight {
        display: flex; flex-direction: column; gap: 1.35rem;
        width: 100%; box-sizing: border-box;
        padding: 1.7rem 2rem;
    }
    .route-highlight-location {
        display: flex; align-items: center; gap: 3rem; min-width: 0;
    }
    .route-highlight-place { display: flex; flex-direction: column; gap: .25rem; min-width: 0; }
    .route-highlight-label {
        color: var(--muted); font-size: .82rem; font-weight: 650;
        letter-spacing: .06em; text-transform: uppercase;
    }
    .route-highlight-name {
        color: var(--ink); font-size: 1.35rem; font-weight: 750;
        overflow-wrap: anywhere;
    }
    .route-highlight-details {
        display: grid; grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 1rem; border-top: 1px solid var(--line); padding-top: 1.15rem;
    }
    .route-highlight-stat {
        display: flex; flex-direction: column; gap: .3rem; min-width: 0;
    }
    .route-highlight-value { color: var(--ink); font-size: 1.7rem; font-weight: 760; line-height: 1.1; }
    @media (max-width: 600px) {
        .route-highlight { gap: 1rem; padding: 1.2rem; }
        .route-highlight-location { gap: 1.5rem; }
        .route-highlight-name { font-size: 1.05rem; }
        .route-highlight-details { gap: .6rem; }
        .route-highlight-label { font-size: .65rem; }
        .route-highlight-value { font-size: 1.25rem; }
    }
    .stop-card {
        display: flex; align-items: center; gap: .8rem; padding: .75rem .85rem;
        color: var(--ink); border: 1px solid var(--line); border-radius: 12px; background: #fff;
    }
    .stop-dot {
        display: inline-flex; flex: 0 0 30px; width: 30px; height: 30px;
        align-items: center; justify-content: center; border-radius: 50%;
        background: var(--green-soft); color: var(--green); font-size: .75rem; font-weight: 750;
    }
    .stop-dot.destination { background: var(--accent-soft); color: var(--accent); }
    .stop-name { font-weight: 680; color: var(--ink); }
    .stop-type { display: block; color: var(--muted); font-size: .9rem; line-height: 1.45; margin-top: .2rem; }
    [data-testid="stExpander"] {
        margin: .25rem 0 .35rem 1.7rem;
        border-left: 2px solid #dfe3dd;
        padding-left: .75rem;
    }
    [data-testid="stExpander"] summary {
        display: flex; align-items: center; justify-content: space-between;
        color: var(--ink) !important; font-weight: 650;
    }
    [data-testid="stExpander"] summary svg { display: none; }
    [data-testid="stExpander"] summary::after {
        content: "+"; color: var(--green); font-size: 1.35rem; font-weight: 500;
    }
    [data-testid="stExpander"] details[open] > summary::after { content: "−"; }
    .note {
        border-radius: 12px; padding: .85rem 1rem; margin: .7rem 0;
        color: #534b3e; background: var(--amber-soft); border: 1px solid #eee3d0;
        font-size: .9rem;
    }
    .safe-note {
        color: #3e594a; background: var(--green-soft); border: 1px solid #dbe8de;
    }
    .quiet-note { color: var(--muted); font-size: .82rem; margin-top: .8rem; }
    .stat-label { color: var(--muted); font-size: .82rem; }
    [data-testid="stFormSubmitButton"] button {
        min-height: 2.8rem; border-radius: 10px;
        background: var(--green); border: 1px solid var(--green); color: #fff !important;
    }
    [data-testid="stFormSubmitButton"] button,
    [data-testid="stFormSubmitButton"] button * {
        color: #fff !important; opacity: 1 !important;
    }
    [data-testid="stFormSubmitButton"] button:hover {
        background: #3e5e4e; border-color: #3e5e4e;
    }
    [data-testid="stCheckbox"] [role="checkbox"] {
        background: #fff !important; border-color: #9da69f !important;
    }
    [data-testid="stCheckbox"] [role="checkbox"][aria-checked="true"] {
        background: var(--green) !important; border-color: var(--green) !important;
    }
    [data-testid="stCheckbox"] [role="checkbox"][aria-checked="true"] svg {
        color: #fff !important; fill: #fff !important;
    }
    #route-result { scroll-margin-top: 5rem; }
    div.stButton > button {
        border-radius: 10px; border: 1px solid #d8d9d2; color: var(--ink);
    }
    div.stButton > button[kind="primary"] {
        background: var(--accent); border-color: var(--accent); color: white;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


data_path = Path(__file__).with_name("campus_data.json")
try:
    campus = CampusGraph(data_path)
except (OSError, ValueError, KeyError) as error:
    st.error(f"Could not load campus routing data: {error}")
    st.stop()

buildings = campus.get_buildings()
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
        st.caption("Walkway times are rough 1–3 minute estimates, not measured wheelchair travel times. Please verify routes on campus.")
        confirmed = st.form_submit_button("Confirm route", type="primary", use_container_width=True)

if confirmed:
    st.session_state["confirmed_route"] = {
        "result": campus.find_route(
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
    }

confirmed_route = st.session_state.get("confirmed_route")
route = confirmed_route["result"] if confirmed_route else None
if confirmed_route:
    start = confirmed_route["start"]
    end = confirmed_route["end"]
    absolute_path = confirmed_route["absolute_path"]
    require_step_free = confirmed_route["require_step_free"]

if route and route.found:
    start_name = html.escape(start)
    end_name = html.escape(end)
    estimated_travel = (
        f"{route.total_time - 1}-{route.total_time} min"
        if route.total_time > 0
        else "0 min"
    )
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

with st.container():
    st.markdown('<div id="route-result"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Shortest accessible route</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-copy">Fastest route found by Dijkstra’s algorithm using the selected access preferences.</div>',
        unsafe_allow_html=True,
    )

    if route and route.found:
        if absolute_path:
            st.markdown(
                '<div class="note">This is an unrestricted route. Accessibility preferences were not applied.</div>',
                unsafe_allow_html=True,
            )
        elif route.needs_help:
            st.markdown(
                '<div class="note"><strong>No fully step-free route was found.</strong> This alternative includes sections that may require assistance. Review each segment before travelling.</div>',
                unsafe_allow_html=True,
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
            node = campus.nodes[building]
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
                with st.expander(f"{edge.time} min walkway details", expanded=False):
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
    elif route:
        st.info(
            "No route matches these preferences. Try allowing steeper paths, turning off the flat-path requirement, or choosing an unrestricted route.",
            icon="🧭",
        )
    else:
        st.info("Choose your locations and access preferences above, then confirm the route to see the result.", icon="🧭")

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
            <div style="font-size:2rem;font-weight:720;letter-spacing:-.04em">{len(campus.get_unique_edges())}</div>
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

if confirmed:
    components.html(
        """
        <script>
        window.setTimeout(() => {
            const result = window.parent.document.getElementById("route-result");
            if (result) result.scrollIntoView({ behavior: "smooth", block: "start" });
        }, 150);
        </script>
        """,
        height=0,
    )
