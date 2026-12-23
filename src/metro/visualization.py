from html import escape
from pathlib import Path
import math


LINE_COLORS = [
    "#d32f2f", "#1976d2", "#388e3c", "#8e24aa",
    "#ef6c00", "#00838f", "#5d4037", "#455a64",
]


def export_route_svg(graph, route, output_file="route.svg"):
    """Export a schematic SVG with line colors and highlighted requested route.

    The circular layout is deliberately schematic, not geographic. Edges shared
    by multiple lines use the first line's color; interchange stations are
    marked with a dark outer ring.
    """
    stations = list(graph.adj)
    if not stations:
        raise ValueError("Cannot draw an empty graph.")

    width, height = 1100, 760
    cx, cy = 520, 390
    radius = 275
    positions = {}
    for i, station in enumerate(stations):
        angle = -math.pi / 2 + (2 * math.pi * i / len(stations))
        positions[station] = (
            cx + radius * math.cos(angle),
            cy + radius * math.sin(angle),
        )

    line_names = list(graph.lines)
    line_colors = {
        name: LINE_COLORS[index % len(LINE_COLORS)]
        for index, name in enumerate(line_names)
    }
    edge_colors = {}
    station_lines = {}
    for line_name, line_stations in graph.lines.items():
        for station in line_stations:
            station_lines.setdefault(station, set()).add(line_name)
        for first, second in zip(line_stations, line_stations[1:]):
            edge_colors.setdefault(frozenset((first, second)), line_colors[line_name])

    route_edges = {
        frozenset((first, second)) for first, second in zip(route, route[1:])
    }
    route_stations = set(route)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="28" y="42" font-size="25" font-weight="bold" font-family="sans-serif">Metro network — schematic map</text>',
        '<text x="28" y="68" font-size="13" fill="#555" font-family="sans-serif">Route highlighted in red; interchange stations have a dark outer ring.</text>',
    ]

    drawn = set()
    for first, neighbors in graph.adj.items():
        for second in neighbors:
            edge = frozenset((first, second))
            if edge in drawn or first == second:
                continue
            drawn.add(edge)
            x1, y1 = positions[first]
            x2, y2 = positions[second]
            highlighted = edge in route_edges
            color = "#e53935" if highlighted else edge_colors.get(edge, "#b0bec5")
            stroke = 7 if highlighted else 4
            parts.append(
                f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="{color}" stroke-width="{stroke}" stroke-linecap="round"/>'
            )

    for station, (x, y) in positions.items():
        on_route = station in route_stations
        interchange = len(station_lines.get(station, ())) > 1
        if interchange:
            parts.append(
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="12" fill="none" stroke="#111827" stroke-width="3"/>'
            )
        fill = "#e53935" if on_route else "#263238"
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{fill}"/>')
        parts.append(
            f'<text x="{x + 12:.1f}" y="{y - 10:.1f}" font-size="13" '
            f'font-family="sans-serif" fill="#17202a">{escape(station)}</text>'
        )

    legend_y = 105
    parts.append('<text x="790" y="78" font-size="16" font-weight="bold" font-family="sans-serif">Line legend</text>')
    for index, line_name in enumerate(line_names):
        y = legend_y + index * 27
        color = line_colors[line_name]
        parts.append(
            f'<line x1="790" y1="{y}" x2="825" y2="{y}" stroke="{color}" stroke-width="6" stroke-linecap="round"/>'
        )
        parts.append(
            f'<text x="838" y="{y + 5}" font-size="14" font-family="sans-serif">{escape(line_name)}</text>'
        )

    parts.append(
        '<line x1="790" y1="340" x2="825" y2="340" stroke="#e53935" stroke-width="7"/>'
    )
    parts.append(
        '<text x="838" y="345" font-size="14" font-family="sans-serif">Selected route</text>'
    )
    parts.append("</svg>")

    Path(output_file).write_text("\n".join(parts), encoding="utf-8")
    return str(output_file)
