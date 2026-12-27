import html
import json
import math
from pathlib import Path

import streamlit as st

from graph import CampusGraph, Edge, RouteResult


ASSETS_DIR = Path(__file__).resolve().parent / "assets"

# Clean 2D campus coordinates (1000x580 viewBox) aligned with UP Cebu facing Gorordo Ave.
CAMPUS_COORDS: dict[str, tuple[int, int]] = {
    "Entrance Gate": (390, 475),
    "Oblation Square": (575, 475),
    "Exit Gate": (805, 475),
    "Admin Building": (505, 330),
    "Admin Field": (185, 445),
    "Library": (125, 295),
    "Kiosk Area": (295, 315),
    "Canteen": (225, 190),
    "Residence Halls": (155, 112),
    "College Of Science Building": (425, 175),
    "College of Management Building": (620, 175),
    "Undergraduate Building": (765, 125),
    "Fine Arts Building": (870, 92),
    "ASX Building": (880, 195),
    "Basketball Court": (680, 230),
    "Volleyball Court": (805, 365),
}

# Label placement: (dx, dy, text_anchor, line1, line2_or_None)
LABEL_LAYOUT: dict[str, tuple[int, int, str, str, str | None]] = {
    "Entrance Gate": (0, 28, "middle", "Entrance Gate", None),
    "Oblation Square": (0, 28, "middle", "Oblation Square", None),
    "Exit Gate": (0, 28, "middle", "Exit Gate", None),
    "Admin Building": (0, -21, "middle", "Admin Building", None),
    "Admin Field": (0, 28, "middle", "Admin Field", None),
    "Library": (-19, 4, "end", "Library", None),
    "Kiosk Area": (0, -21, "middle", "Kiosk Area", None),
    "Canteen": (-19, -5, "end", "Canteen", None),
    "Residence Halls": (-19, 4, "end", "Residence Halls", None),
    "College Of Science Building": (0, -32, "middle", "College of", "Science Bldg"),
    "College of Management Building": (0, -32, "middle", "College of", "Management Bldg"),
    "Undergraduate Building": (0, -32, "middle", "Undergraduate", "Building"),
    "Fine Arts Building": (0, -30, "middle", "Fine Arts", "Building"),
    "ASX Building": (0, 27, "middle", "ASX Building", None),
    "Basketball Court": (19, 4, "start", "Basketball Court", None),
    "Volleyball Court": (19, 4, "start", "Volleyball Court", None),
}


@st.cache_data
def _read_cached_asset(asset_path_str: str, file_mtime: float) -> str:
    """Read and cache an asset file, invalidating when its mtime changes."""
    _ = file_mtime
    return Path(asset_path_str).read_text(encoding="utf-8")


def read_asset(filename: str) -> str:
    """Load a CSS or HTML template file from the assets directory."""
    asset_path = ASSETS_DIR / filename
    return _read_cached_asset(str(asset_path), asset_path.stat().st_mtime)


def compute_node_positions(buildings: list[str]) -> dict[str, tuple[float, float]]:
    """Return 2D coordinates for all buildings, placing any added nodes cleanly."""
    positions: dict[str, tuple[float, float]] = {}
    unknown: list[str] = []
    for name in buildings:
        if name in CAMPUS_COORDS:
            positions[name] = (float(CAMPUS_COORDS[name][0]), float(CAMPUS_COORDS[name][1]))
        else:
            unknown.append(name)

    if unknown:
        cx, cy, rx, ry = 500.0, 290.0, 380.0, 190.0
        for idx, name in enumerate(unknown):
            angle = (2.0 * math.pi * idx) / len(unknown)
            positions[name] = (cx + rx * math.cos(angle), cy + ry * math.sin(angle))

    return positions


def describe_edge_traits(edge: Edge) -> str:
    """Return concise terrain tags for a walkway."""
    tags = ["Step-free" if edge.step_free else "Has steps"]
    if edge.steep_slope:
        tags.append("Steep slope")
    if edge.flatness:
        tags.append("Flat terrain")
    return " · ".join(tags)


def build_campus_map_html(
    graph: CampusGraph,
    route: RouteResult,
    *,
    absolute_path: bool,
    require_step_free: bool,
    avoid_steep_slope: bool,
    require_flatness: bool,
    start_node: str,
    end_node: str,
) -> str:
    """Populate the external HTML/CSS map template with the campus graph and route."""
    buildings = graph.get_buildings()
    positions = compute_node_positions(buildings)

    active_edge_pairs: set[frozenset[str]] = set()
    directed_route_pairs: list[tuple[str, str]] = []
    if route.found and route.edges:
        for edge in route.edges:
            active_edge_pairs.add(frozenset((edge.from_node, edge.to_node)))
            directed_route_pairs.append((edge.from_node, edge.to_node))

    route_has_hazard = any((not e.step_free) or e.steep_slope for e in route.edges)
    route_color = "#87633D" if route_has_hazard else "#496D5C"
    route_glow = "#F6F0E5" if route_has_hazard else "#EAF1EC"
    route_flow = "#EEE3D0" if route_has_hazard else "#D7E8DC"

    base_edges_svg: list[str] = []
    active_edges_svg: list[str] = []
    route_badges_svg: list[str] = []

    for edge in graph.get_unique_edges():
        u, v = edge.from_node, edge.to_node
        pair = frozenset((u, v))
        is_on_route = pair in active_edge_pairs

        if is_on_route and (v, u) in directed_route_pairs:
            u, v = v, u

        x1, y1 = positions[u]
        x2, y2 = positions[v]
        mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0

        allowed = graph.edge_allowed(
            edge,
            absolute_path=absolute_path,
            require_step_free=require_step_free,
            avoid_steep_slope=avoid_steep_slope,
            require_flatness=require_flatness,
        )

        edge_info = html.escape(
            json.dumps(
                {
                    "kind": "Walkway",
                    "title": f"{u} → {v}",
                    "detail": f"{edge.time}s · {describe_edge_traits(edge)}",
                    "accessible": edge.step_free and not edge.steep_slope,
                }
            ),
            quote=True,
        )

        if is_on_route:
            dx, dy = x2 - x1, y2 - y1
            length = math.hypot(dx, dy) or 1.0
            ex1 = x1 + dx * (15.0 / length)
            ey1 = y1 + dy * (15.0 / length)
            ex2 = x2 - dx * (20.0 / length)
            ey2 = y2 - dy * (20.0 / length)

            marker = (
                'marker-end="url(#arrow-amber)"'
                if route_has_hazard
                else 'marker-end="url(#arrow-emerald)"'
            )
            dash_attr = 'stroke-dasharray="7,5"' if not edge.step_free else ""

            active_edges_svg.append(
                f'<g class="map-item edge-item" data-info="{edge_info}">'
                f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="transparent" stroke-width="18" />'
                f'<line x1="{ex1:.1f}" y1="{ey1:.1f}" x2="{ex2:.1f}" y2="{ey2:.1f}" '
                f'stroke="{route_glow}" stroke-width="11" stroke-linecap="round" opacity="0.55" />'
                f'<line x1="{ex1:.1f}" y1="{ey1:.1f}" x2="{ex2:.1f}" y2="{ey2:.1f}" '
                f'stroke="{route_color}" stroke-width="4.6" {dash_attr} stroke-linecap="round" {marker} />'
                f'<line class="route-flow" x1="{ex1:.1f}" y1="{ey1:.1f}" x2="{ex2:.1f}" y2="{ey2:.1f}" '
                f'stroke="{route_flow}" stroke-width="2" stroke-linecap="round" />'
                f"</g>"
            )

            route_badges_svg.append(
                f'<g class="map-item" data-info="{edge_info}">'
                f'<rect class="shadow-badge" x="{mx - 16:.1f}" y="{my - 10.5:.1f}" width="32" height="21" rx="10.5" '
                f'fill="{route_color}" stroke="#FFFFFF" stroke-width="1.8" />'
                f'<text x="{mx:.1f}" y="{my + 3.5:.1f}" text-anchor="middle" '
                f'font-size="10.5" font-weight="700" fill="#FFFFFF">{edge.time}s</text>'
                f"</g>"
            )
        else:
            if not allowed:
                inner_stroke = "#D6D8D1"
                inner_width = 1.7
                dash_attr = 'stroke-dasharray="4,5"'
                opacity = "0.65"
                casing = ""
            elif not edge.step_free:
                inner_stroke = "#A89A85"
                inner_width = 2.2
                dash_attr = 'stroke-dasharray="5,4"'
                opacity = "0.8"
                casing = (
                    f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                    f'stroke="#FFFFFF" stroke-width="4.5" stroke-linecap="round" opacity="0.7" />'
                )
            else:
                inner_stroke = "#727772" if edge.flatness else "#A89A85"
                inner_width = 2.6
                dash_attr = ""
                opacity = "0.85"
                casing = (
                    f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                    f'stroke="#FFFFFF" stroke-width="5.2" stroke-linecap="round" opacity="0.85" />'
                )

            base_edges_svg.append(
                f'<g class="map-item edge-item" data-info="{edge_info}" opacity="{opacity}">'
                f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="transparent" stroke-width="16" />'
                f"{casing}"
                f'<line class="base-line" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="{inner_stroke}" stroke-width="{inner_width}" {dash_attr} stroke-linecap="round" />'
                f"</g>"
            )

    route_node_set = set(route.path) if route.found else set()
    node_elements: list[str] = []

    for name in buildings:
        node = graph.nodes[name]
        x, y = positions[name]
        is_start = name == start_node
        is_end = name == end_node
        is_waypoint = name in route_node_set and not is_start and not is_end

        if is_start:
            fill = "#496D5C"
            stroke = "#FFFFFF"
            size = 26
            rx = 9
            shadow_class = "shadow-start"
            pulse = f'<circle class="pulse-ring" cx="{x:.1f}" cy="{y:.1f}" r="18" fill="none" stroke="#789686" stroke-width="2" />'
        elif is_end:
            fill = "#783F4C"
            stroke = "#FFFFFF"
            size = 26
            rx = 9
            shadow_class = "shadow-end"
            pulse = f'<circle class="pulse-ring" cx="{x:.1f}" cy="{y:.1f}" r="18" fill="none" stroke="#A06F79" stroke-width="2" />'
        elif is_waypoint:
            fill = route_color
            stroke = "#FFFFFF"
            size = 21
            rx = 7.5
            shadow_class = "shadow-waypoint"
            pulse = ""
        elif node.step_free:
            fill = "#496D5C"
            stroke = "#FFFFFF"
            size = 18
            rx = 6.5
            shadow_class = "shadow-bldg"
            pulse = ""
        else:
            fill = "#FFFFFF"
            stroke = "#87633D"
            size = 18
            rx = 6.5
            shadow_class = "shadow-bldg"
            pulse = ""

        dx, dy, anchor, line1, line2 = LABEL_LAYOUT.get(name, (0, 25, "middle", name, None))
        lx, ly = x + dx, y + dy
        label_weight = "700" if (is_start or is_end or is_waypoint) else "600"
        label_color = "#292B2A" if (is_start or is_end or is_waypoint) else "#727772"

        if line2:
            label_svg = (
                f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anchor}" '
                f'font-size="11.5" font-weight="{label_weight}" fill="{label_color}" '
                f'paint-order="stroke" stroke="#F5F5F1" stroke-width="4.5" stroke-linejoin="round">'
                f'<tspan x="{lx:.1f}" dy="0">{html.escape(line1)}</tspan>'
                f'<tspan x="{lx:.1f}" dy="13">{html.escape(line2)}</tspan>'
                f"</text>"
            )
        else:
            label_svg = (
                f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anchor}" '
                f'font-size="11.5" font-weight="{label_weight}" fill="{label_color}" '
                f'paint-order="stroke" stroke="#F5F5F1" stroke-width="4.5" stroke-linejoin="round">'
                f"{html.escape(line1)}</text>"
            )

        badge = ""
        if is_start and is_end:
            badge = f'<text x="{x:.1f}" y="{y + 3.5:.1f}" text-anchor="middle" font-size="9" font-weight="800" fill="#FFFFFF">S/D</text>'
        elif is_start:
            badge = f'<text x="{x:.1f}" y="{y + 4:.1f}" text-anchor="middle" font-size="10.5" font-weight="800" fill="#FFFFFF">S</text>'
        elif is_end:
            badge = f'<text x="{x:.1f}" y="{y + 4:.1f}" text-anchor="middle" font-size="10.5" font-weight="800" fill="#FFFFFF">D</text>'
        elif is_waypoint:
            step_num = route.path.index(name)
            badge = f'<text x="{x:.1f}" y="{y + 3.5:.1f}" text-anchor="middle" font-size="9.5" font-weight="800" fill="#FFFFFF">{step_num}</text>'
        elif not node.step_free:
            badge = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="#87633D" />'
        else:
            badge = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.8" fill="#EAF1EC" />'

        node_info = html.escape(
            json.dumps(
                {
                    "kind": "Building",
                    "title": name,
                    "detail": "Step-free entrance" if node.step_free else "Entrance may have steps",
                    "accessible": node.step_free,
                }
            ),
            quote=True,
        )

        half = size / 2.0
        node_elements.append(
            f'<g class="map-item node-item" data-info="{node_info}">'
            f"{pulse}"
            f'<rect class="node-shape {shadow_class}" x="{x - half:.1f}" y="{y - half:.1f}" '
            f'width="{size}" height="{size}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="2.4" />'
            f"{badge}"
            f"{label_svg}"
            f"</g>"
        )

    map_css = read_asset("map.css").replace("{{ROUTE_COLOR}}", route_color)
    map_template = read_asset("map.html")
    return (
        map_template.replace("/* MAP_CSS */", map_css)
        .replace("{{BASE_EDGES_SVG}}", "".join(base_edges_svg))
        .replace("{{ACTIVE_EDGES_SVG}}", "".join(active_edges_svg))
        .replace("{{ROUTE_BADGES_SVG}}", "".join(route_badges_svg))
        .replace("{{NODE_ELEMENTS_SVG}}", "".join(node_elements))
    )
