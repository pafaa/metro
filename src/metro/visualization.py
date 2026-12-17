from html import escape
from pathlib import Path
import math


def export_route_svg(graph, route, output_file="route.svg"):
    """Create a simple SVG schematic using a circular station layout."""
    stations = list(graph.adj)
    if not stations:
        raise ValueError("Cannot draw an empty graph.")

    width, height = 900, 700
    cx, cy = width / 2, height / 2
    radius = min(width, height) * 0.38
    positions = {}
    for i, station in enumerate(stations):
        angle = -math.pi / 2 + (2 * math.pi * i / len(stations))
        positions[station] = (
            cx + radius * math.cos(angle),
            cy + radius * math.sin(angle),
        )

    route_edges = {
        frozenset((a, b)) for a, b in zip(route, route[1:])
    }
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<text x="24" y="34" font-size="22" font-family="sans-serif">Metro route map (schematic)</text>',
    ]

    drawn = set()
    for a, neighbors in graph.adj.items():
        for b in neighbors:
            edge = frozenset((a, b))
            if edge in drawn or a == b:
                continue
            drawn.add(edge)
            x1, y1 = positions[a]
            x2, y2 = positions[b]
            color = "#e53935" if edge in route_edges else "#aab2bd"
            stroke = 5 if edge in route_edges else 2
            parts.append(
                f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="{color}" stroke-width="{stroke}"/>'
            )

    route_set = set(route)
    for station, (x, y) in positions.items():
        color = "#e53935" if station in route_set else "#263238"
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{color}"/>')
        parts.append(
            f'<text x="{x + 10:.1f}" y="{y - 9:.1f}" font-size="12" '
            f'font-family="sans-serif">{escape(station)}</text>'
        )

    parts.append("</svg>")
    Path(output_file).write_text("\n".join(parts), encoding="utf-8")
    return str(output_file)
