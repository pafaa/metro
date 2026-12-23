from .algorithms import bfs, find_cycles_undirected
from .data_structures import CustomSet, LinearMap

def graph_center_and_diameter(graph):
    adjacency = graph.adj
    if len(adjacency) == 0:
        return {"centers": [], "diameter": 0, "eccentricity": LinearMap(), "connected": True}
    components, unseen = [], CustomSet(adjacency.keys())
    while not unseen.is_empty():
        seed = next(iter(unseen))
        _, distances = bfs(adjacency, seed)
        component = CustomSet(distances.keys())
        components.append(component)
        for station in component: unseen.discard(station)
    if len(components) > 1:
        return {"centers": [], "diameter": None, "eccentricity": LinearMap(),
                "connected": False, "components": [sorted(c) for c in components]}
    eccentricity = LinearMap()
    for station in adjacency:
        _, distances = bfs(adjacency, station)
        eccentricity.set(station, max(distances.values(), default=0))
    radius = min(eccentricity.values())
    centers = [s for s, value in eccentricity.items() if value == radius]
    diameter = max(eccentricity.values())
    return {"centers": centers, "diameter": diameter, "radius": radius,
            "eccentricity": eccentricity, "connected": True}

def network_after_closure(graph, start, blocked_station):
    if blocked_station not in graph.adj: raise ValueError(f"Unknown station: {blocked_station}")
    if start == blocked_station: raise ValueError("The start station cannot be the closed station.")
    reachable, _ = bfs(graph.adj, start, blocked={blocked_station})
    reachable_set = CustomSet(reachable.keys())
    unreachable = CustomSet()
    for station in graph.adj:
        if station != blocked_station and station not in reachable_set: unreachable.add(station)
    return {"reachable": reachable_set, "unreachable": unreachable, "blocked": blocked_station}

def cycles_report(graph):
    return find_cycles_undirected(graph.adj)
