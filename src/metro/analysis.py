"""Network-wide analysis functions for the metro graph."""

from .algorithms import bfs, dfs_reachable, find_cycles_undirected
from .data_structures import CustomSet, LinearMap, LinkedList


def graph_center_and_diameter(graph):
    """Calculate graph center, radius, diameter, and connectivity."""
    adjacency = graph.adj

    if len(adjacency) == 0:
        return {
            "centers": [],
            "diameter": 0,
            "eccentricity": LinearMap(),
            "connected": True,
        }

    components = []
    unseen_stations = CustomSet(adjacency.keys())

    while not unseen_stations.is_empty():
        starting_station = next(iter(unseen_stations))
        _, distances = bfs(adjacency, starting_station)

        component = CustomSet(distances.keys())
        components.append(component)

        for station in component:
            unseen_stations.discard(station)

    if len(components) > 1:
        component_stations = []
        for component in components:
            component_stations.append(sorted(component))

        return {
            "centers": [],
            "diameter": None,
            "eccentricity": LinearMap(),
            "connected": False,
            "components": component_stations,
        }

    eccentricity = LinearMap()

    for station in adjacency:
        _, distances = bfs(adjacency, station)
        greatest_distance = max(distances.values(), default=0)
        eccentricity.set(station, greatest_distance)

    radius = min(eccentricity.values())
    centers = []

    for station, value in eccentricity.items():
        if value == radius:
            centers.append(station)

    diameter = max(eccentricity.values())

    return {
        "centers": centers,
        "diameter": diameter,
        "radius": radius,
        "eccentricity": eccentricity,
        "connected": True,
    }


def network_after_closure(graph, start, blocked_stations):
    """Analyze reachability and connected components after closing stations."""
    if isinstance(blocked_stations, str):
        blocked_stations = [blocked_stations]
    else:
        blocked_stations = list(blocked_stations)

    if not blocked_stations:
        raise ValueError("At least one station must be closed.")

    closed_stations = CustomSet()

    for station in blocked_stations:
        if station not in graph.adj:
            raise ValueError(f"Unknown station: {station}")
        closed_stations.add(station)

    if start not in graph.adj:
        raise ValueError(f"Unknown starting station: {start}")

    if start in closed_stations:
        raise ValueError("The start station cannot be closed.")

    reachable_stations = dfs_reachable(
        graph.adj,
        start,
        blocked=closed_stations,
    )

    unreachable_stations = CustomSet()
    for station in graph.adj:
        if station in closed_stations:
            continue

        if station not in reachable_stations:
            unreachable_stations.add(station)

    unseen_stations = CustomSet()
    for station in graph.adj:
        if station not in closed_stations:
            unseen_stations.add(station)

    components = []

    while not unseen_stations.is_empty():
        component_start = next(iter(unseen_stations))
        component = dfs_reachable(
            graph.adj,
            component_start,
            blocked=closed_stations,
        )
        components.append(sorted(component))

        for station in component:
            unseen_stations.discard(station)

    return {
        "reachable": reachable_stations,
        "unreachable": unreachable_stations,
        "blocked": closed_stations,
        "components": components,
        "component_count": len(components),
    }


def cycles_report(graph):
    """Return the cycles found in the metro station graph."""
    return find_cycles_undirected(graph.adj)


def find_interchange_stations(graph):
    """Return stations served by more than one line and their line names."""
    station_lines = LinearMap()

    for line_name, stations in graph.line_items():
        for station in stations:
            if station_lines.contains(station):
                lines = station_lines.get(station)
                if not lines.contains(line_name):
                    lines.append(line_name)
            else:
                lines = LinkedList()
                lines.append(line_name)
                station_lines.set(station, lines)

    interchange_stations = LinearMap()

    for station, lines in station_lines.items():
        if len(lines) > 1:
            interchange_stations.set(station, lines)

    return interchange_stations
