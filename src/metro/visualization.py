from html import escape
from pathlib import Path
import math

LINE_COLORS = ["#d32f2f", "#1976d2", "#388e3c", "#8e24aa", "#ef6c00", "#00838f", "#5d4037", "#455a64"]

def export_route_svg(graph, route, output_file="route.svg"):
    stations = list(graph.adj)
    if not stations: raise ValueError("Cannot draw an empty graph.")
    width, height, cx, cy, radius = 1100, 760, 520, 390, 275
    positions = {}
    for i, station in enumerate(stations):
        angle = -math.pi / 2 + (2 * math.pi * i / len(stations))
        positions[station] = (cx + radius * math.cos(angle), cy + radius * math.sin(angle))
    lines = graph.line_items()
    line_colors = [(name, LINE_COLORS[i % len(LINE_COLORS)]) for i, (name, _) in enumerate(lines)]
    edge_colors, station_lines = [], []
    for name, values in lines:
        color = next(c for n, c in line_colors if n == name)
        for station in values:
            entry = next((x for x in station_lines if x[0] == station), None)
            if entry is None: station_lines.append([station, [name]])
            elif name not in entry[1]: entry[1].append(name)
        for a, b in zip(values, values[1:]):
            edge = next((x for x in edge_colors if x[0] == frozenset((a, b))), None)
            if edge is None: edge_colors.append([frozenset((a, b)), color])
    route_edges = [frozenset((a, b)) for a, b in zip(route, route[1:])]
    route_stations = list(route)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
             '<rect width="100%" height="100%" fill="#fff"/>',
             '<text x="28" y="42" font-size="25" font-family="sans-serif">Metro network — schematic map</text>']
    drawn = []
    for first, neighbors in graph.adj.items():
        for second in neighbors:
            edge = frozenset((first, second))
            if edge in drawn or first == second: continue
            drawn.append(edge)
            color_record = next((x for x in edge_colors if x[0] == edge), None)
            color = "#e53935" if edge in route_edges else (color_record[1] if color_record else "#b0bec5")
            x1, y1 = positions[first]; x2, y2 = positions[second]
            parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="6"/>')
    for station, (x, y) in positions.items():
        entry = next((x for x in station_lines if x[0] == station), None)
        if entry and len(entry[1]) > 1:
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="12" fill="none" stroke="#111" stroke-width="3"/>')
        fill = "#e53935" if station in route_stations else "#263238"
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{fill}"/>')
        parts.append(f'<text x="{x+12:.1f}" y="{y-10:.1f}" font-size="12" font-family="sans-serif">{escape(station)}</text>')
    parts.append('<text x="790" y="78" font-size="16" font-family="sans-serif">Line legend</text>')
    for i, (name, color) in enumerate(line_colors):
        y = 110 + i * 27
        parts.append(f'<line x1="790" y1="{y}" x2="825" y2="{y}" stroke="{color}" stroke-width="6"/>')
        parts.append(f'<text x="838" y="{y+5}" font-size="14" font-family="sans-serif">{escape(name)}</text>')
    parts.append("</svg>")
    Path(output_file).write_text("\n".join(parts), encoding="utf-8")
    return str(output_file)
