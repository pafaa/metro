from .algorithms import bfs, find_cycles_undirected


def graph_center_and_diameter(graph):
    """Return centers and diameter for a connected, unweighted graph.

    For disconnected networks, return connected-component information and
    None for center/diameter because the usual finite diameter is undefined.
    """
    adjacency = graph.adj
    if not adjacency:
        return {"centers": [], "diameter": 0, "eccentricity": {}, "connected": True}

    eccentricity = {}
    components = []
    unseen = set(adjacency)

    while unseen:
        seed = next(iter(unseen))
        _, distances = bfs(adjacency, seed)
        component = set(distances)
        components.append(component)
        unseen -= component

    if len(components) > 1:
        return {
            "centers": [],
            "diameter": None,
            "eccentricity": {},
            "connected": False,
            "components": [sorted(c) for c in components],
        }

    for station in adjacency:
        _, distances = bfs(adjacency, station)
        eccentricity[station] = max(distances.values(), default=0)

    radius = min(eccentricity.values())
    centers = [s for s, e in eccentricity.items() if e == radius]
    diameter = max(eccentricity.values())

    return {
        "centers": centers,
        "diameter": diameter,
        "radius": radius,
        "eccentricity": eccentricity,
        "connected": True,
    }


def network_after_closure(graph, start, blocked_station):
    """Report reachable/unreachable stations after one station is closed."""
    if blocked_station not in graph.adj:
        raise ValueError(f"Unknown station: {blocked_station}")
    if start == blocked_station:
        raise ValueError("The start station cannot be the closed station.")
    reachable, _ = bfs(graph.adj, start, blocked={blocked_station})
    all_stations = set(graph.adj)
    unreachable = all_stations - set(reachable) - {blocked_station}
    return {
        "reachable": set(reachable),
        "unreachable": unreachable,
        "blocked": blocked_station,
    }


def cycles_report(graph):
    return find_cycles_undirected(graph.adj)
