"""Network-wide analysis functions for the metro graph."""

from .algorithms import bfs, find_cycles_undirected
from .data_structures import CustomSet, LinearMap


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


def network_after_closure(graph, start, blocked_station):
    """Report which stations remain reachable after closing one station."""
    if blocked_station not in graph.adj:
        raise ValueError(f"Unknown station: {blocked_station}")

    if start == blocked_station:
        raise ValueError("The start station cannot be the closed station.")

    reachable, _ = bfs(
        graph.adj,
        start,
        blocked={blocked_station},
    )
    reachable_stations = CustomSet(reachable.keys())
    unreachable_stations = CustomSet()

    for station in graph.adj:
        if station == blocked_station:
            continue

        if station not in reachable_stations:
            unreachable_stations.add(station)

    return {
        "reachable": reachable_stations,
        "unreachable": unreachable_stations,
        "blocked": blocked_station,
    }


def cycles_report(graph):
    """Return the cycles found in the metro station graph."""
    return find_cycles_undirected(graph.adj)
