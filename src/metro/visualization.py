"""Export a simple schematic metro map as an SVG file."""

import math
from html import escape
from pathlib import Path


LINE_COLORS = [
    "#d32f2f",
    "#1976d2",
    "#388e3c",
    "#8e24aa",
    "#ef6c00",
    "#00838f",
    "#5d4037",
    "#455a64",
]


def _create_station_positions(stations, center_x, center_y, radius):
    """Place stations evenly around a circle."""
    positions = {}
    station_count = len(stations)

    for index, station in enumerate(stations):
        angle = -math.pi / 2 + (2 * math.pi * index / station_count)
        x_position = center_x + radius * math.cos(angle)
        y_position = center_y + radius * math.sin(angle)
        positions[station] = (x_position, y_position)

    return positions


def _create_line_colors(lines):
    """Assign a repeating color to each metro line."""
    line_colors = []

    for index, (line_name, _) in enumerate(lines):
        color = LINE_COLORS[index % len(LINE_COLORS)]
        line_colors.append((line_name, color))

    return line_colors


def _get_line_color(line_colors, target_line):
    """Find the assigned color for a line."""
    for line_name, color in line_colors:
        if line_name == target_line:
            return color

    return "#b0bec5"


def _collect_station_lines(lines):
    """Record which lines serve each station using sequential lookup."""
    station_lines = []

    for line_name, stations in lines:
        for station in stations:
            station_record = _find_station_record(station_lines, station)

            if station_record is None:
                station_record = [station, []]
                station_lines.append(station_record)

            if line_name not in station_record[1]:
                station_record[1].append(line_name)

    return station_lines


def _find_station_record(station_lines, target_station):
    """Find a station record without using a dictionary."""
    for station_record in station_lines:
        if station_record[0] == target_station:
            return station_record

    return None


def _collect_edge_colors(lines, line_colors):
    """Associate each line connection with its display color."""
    edge_colors = []

    for line_name, stations in lines:
        color = _get_line_color(line_colors, line_name)

        for first_station, second_station in zip(stations, stations[1:]):
            edge = frozenset((first_station, second_station))
            existing_edge = _find_edge_record(edge_colors, edge)

            if existing_edge is None:
                edge_colors.append([edge, color])

    return edge_colors


def _find_edge_record(edge_colors, target_edge):
    """Find a previously recorded edge."""
    for edge_record in edge_colors:
        if edge_record[0] == target_edge:
            return edge_record

    return None


def _create_svg_header(width, height):
    """Create the opening SVG elements and map title."""
    return [
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}">'
        ),
        '<rect width="100%" height="100%" fill="#fff"/>',
        (
            '<text x="28" y="42" font-size="25" '
            'font-family="sans-serif">'
            'Metro network — schematic map</text>'
        ),
    ]


def _draw_connections(svg_parts, graph, positions, edge_colors, route_edges):
    """Add all graph connections to the SVG."""
    drawn_edges = []

    for first_station, neighbors in graph.adj.items():
        for second_station in neighbors:
            edge = frozenset((first_station, second_station))

            if first_station == second_station:
                continue

            if edge in drawn_edges:
                continue

            drawn_edges.append(edge)
            edge_record = _find_edge_record(edge_colors, edge)

            if edge in route_edges:
                color = "#e53935"
            elif edge_record is not None:
                color = edge_record[1]
            else:
                color = "#b0bec5"

            first_x, first_y = positions[first_station]
            second_x, second_y = positions[second_station]

            svg_parts.append(
                f'<line x1="{first_x:.1f}" y1="{first_y:.1f}" '
                f'x2="{second_x:.1f}" y2="{second_y:.1f}" '
                f'stroke="{color}" stroke-width="6"/>'
            )


def _draw_stations(svg_parts, positions, station_lines, route_stations):
    """Add station markers, interchange rings, and station labels."""
    for station, (x_position, y_position) in positions.items():
        station_record = _find_station_record(station_lines, station)

        if station_record is not None and len(station_record[1]) > 1:
            svg_parts.append(
                f'<circle cx="{x_position:.1f}" cy="{y_position:.1f}" '
                'r="12" fill="none" stroke="#111" stroke-width="3"/>'
            )

        if station in route_stations:
            fill_color = "#e53935"
        else:
            fill_color = "#263238"

        svg_parts.append(
            f'<circle cx="{x_position:.1f}" cy="{y_position:.1f}" '
            f'r="7" fill="{fill_color}"/>'
        )
        svg_parts.append(
            f'<text x="{x_position + 12:.1f}" y="{y_position - 10:.1f}" '
            f'font-size="12" font-family="sans-serif">'
            f'{escape(station)}</text>'
        )


def _draw_line_legend(svg_parts, line_colors):
    """Add the color legend to the right side of the map."""
    svg_parts.append(
        '<text x="790" y="78" font-size="16" '
        'font-family="sans-serif">Line legend</text>'
    )

    for index, (line_name, color) in enumerate(line_colors):
        y_position = 110 + index * 27

        svg_parts.append(
            f'<line x1="790" y1="{y_position}" '
            f'x2="825" y2="{y_position}" '
            f'stroke="{color}" stroke-width="6"/>'
        )
        svg_parts.append(
            f'<text x="838" y="{y_position + 5}" '
            f'font-size="14" font-family="sans-serif">'
            f'{escape(line_name)}</text>'
        )




def _build_route_svg(graph, route):
    """Build and return the SVG markup for the metro route."""
    stations = list(graph.adj)

    if not stations:
        raise ValueError("Cannot draw an empty graph.")

    width = 1100
    height = 760
    center_x = 520
    center_y = 390
    radius = 275

    positions = _create_station_positions(
        stations,
        center_x,
        center_y,
        radius,
    )

    lines = graph.line_items()
    line_colors = _create_line_colors(lines)
    station_lines = _collect_station_lines(lines)
    edge_colors = _collect_edge_colors(lines, line_colors)

    route_edges = []
    for first_station, second_station in zip(route, route[1:]):
        route_edges.append(frozenset((first_station, second_station)))

    route_stations = list(route)
    svg_parts = _create_svg_header(width, height)

    _draw_connections(
        svg_parts,
        graph,
        positions,
        edge_colors,
        route_edges,
    )
    _draw_stations(
        svg_parts,
        positions,
        station_lines,
        route_stations,
    )
    _draw_line_legend(svg_parts, line_colors)

    svg_parts.append("</svg>")
    return "\\n".join(svg_parts)


def export_route_svg(graph, route, output_file="route.svg"):
    """Export the metro graph and selected route as an SVG image."""
    svg_markup = _build_route_svg(graph, route)
    output_path = Path(output_file)
    output_path.write_text(svg_markup, encoding="utf-8")
    return str(output_path)


def export_route_html(graph, route, output_file="route.html"):
    """Export a self-contained HTML page containing the highlighted route map."""
    if not route:
        raise ValueError("Cannot create a route map for an empty route.")

    svg_markup = _build_route_svg(graph, route)
    origin = escape(str(route[0]))
    destination = escape(str(route[-1]))
    translated_route = [
        f"<li>{escape(str(station))}</li>"
        for station in route
    ]
    route_list = "\\n".join(translated_route)

    html_document = f\'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Metro Route Map</title>
    <style>
        * {{
            box-sizing: border-box;
        }}

        body {{
            margin: 0;
            padding: 32px;
            color: #263238;
            background: #f3f6f8;
            font-family: Arial, sans-serif;
        }}

        main {{
            max-width: 1200px;
            margin: 0 auto;
        }}

        h1 {{
            margin-bottom: 8px;
        }}

        .subtitle {{
            color: #607d8b;
            margin-top: 0;
        }}

        .route-card, .map-card {{
            background: #ffffff;
            border-radius: 14px;
            padding: 22px;
            margin-top: 20px;
            box-shadow: 0 3px 14px rgba(0, 0, 0, 0.07);
        }}

        .route-summary {{
            display: flex;
            flex-wrap: wrap;
            gap: 12px 28px;
            margin-bottom: 16px;
        }}

        .route-summary strong {{
            color: #e53935;
        }}

        .station-list {{
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            padding: 0;
            list-style: none;
        }}

        .station-list li {{
            background: #ffebee;
            border: 1px solid #ffcdd2;
            border-radius: 20px;
            padding: 7px 12px;
        }}

        .map {{
            width: 100%;
            overflow-x: auto;
        }}

        .map svg {{
            display: block;
            width: 100%;
            min-width: 680px;
            height: auto;
        }}

        .hint {{
            color: #607d8b;
            font-size: 0.9rem;
        }}

        @media (max-width: 600px) {{
            body {{
                padding: 14px;
            }}

            .route-card, .map-card {{
                padding: 14px;
            }}
        }}
    </style>
</head>
<body>
    <main>
        <h1>Metro Route Map</h1>
        <p class="subtitle">Schematic view of the metro network and selected route</p>

        <section class="route-card">
            <div class="route-summary">
                <span>Origin: <strong>{origin}</strong></span>
                <span>Destination: <strong>{destination}</strong></span>
                <span>Stations: <strong>{len(route)}</strong></span>
            </div>
            <h2>Selected route</h2>
            <ol class="station-list">
                {route_list}
            </ol>
            <p class="hint">The selected route is highlighted in red on the map.</p>
        </section>

        <section class="map-card">
            <h2>Metro network</h2>
            <div class="map">
                {svg_markup}
            </div>
        </section>
    </main>
</body>
</html>
\'''

    output_path = Path(output_file)
    output_path.write_text(html_document, encoding="utf-8")
    return str(output_path)
