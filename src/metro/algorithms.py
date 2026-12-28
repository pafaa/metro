"""Graph traversal and path-finding algorithms.

These algorithms use the project's manually implemented data structures.
"""

from .data_structures import CustomSet, Deque, LinearMap, Stack


def bfs(graph, start, blocked=None):
    """Run breadth-first search and return parent and distance maps."""
    blocked_stations = CustomSet(blocked or [])
    parent = LinearMap()
    distance = LinearMap()

    if start in blocked_stations or start not in graph:
        return parent, distance

    parent.set(start, None)
    distance.set(start, 0)

    station_queue = Deque()
    station_queue.append(start)

    while not station_queue.is_empty():
        current_station = station_queue.popleft()
        current_distance = distance.get(current_station)

        for neighbor in graph.get(current_station, []):
            if neighbor in blocked_stations:
                continue

            if parent.contains(neighbor):
                continue

            parent.set(neighbor, current_station)
            distance.set(neighbor, current_distance + 1)
            station_queue.append(neighbor)

    return parent, distance


def reconstruct_path(parent, destination):
    """Rebuild a path by following parent links from its destination."""
    if not parent.contains(destination):
        return []

    path = []
    current_station = destination

    while current_station is not None:
        path.append(current_station)
        current_station = parent.get(current_station)

    path.reverse()
    return path


def dfs_reachable(graph, start, blocked=None):
    """Return all stations reachable from start using iterative DFS."""
    blocked_stations = CustomSet(blocked or [])
    visited_stations = CustomSet()
    station_stack = Stack()

    if start in blocked_stations or start not in graph:
        return visited_stations

    station_stack.push(start)

    while not station_stack.is_empty():
        current_station = station_stack.pop()

        if current_station in visited_stations:
            continue

        if current_station in blocked_stations:
            continue

        visited_stations.add(current_station)

        neighbors = graph.get(current_station, [])
        if hasattr(neighbors, "to_list"):
            neighbors = neighbors.to_list()
        else:
            neighbors = list(neighbors)

        for neighbor in reversed(neighbors):
            if neighbor in visited_stations:
                continue

            if neighbor in blocked_stations:
                continue

            station_stack.push(neighbor)

    return visited_stations


def all_simple_paths_limited(
    graph,
    start,
    destination,
    max_edges,
    blocked=None,
):
    """Find simple paths without using more than max_edges connections."""
    blocked_stations = CustomSet(blocked or [])

    if start not in graph or destination not in graph:
        return []

    if start in blocked_stations or destination in blocked_stations:
        return []

    if max_edges < 0:
        return []

    results = []
    current_path = [start]
    visited_stations = CustomSet([start])

    def backtrack(current_station):
        if current_station == destination:
            results.append(current_path.copy())
            return

        edge_count = len(current_path) - 1
        if edge_count >= max_edges:
            return

        for neighbor in graph.get(current_station, []):
            if neighbor in blocked_stations:
                continue

            if neighbor in visited_stations:
                continue

            visited_stations.add(neighbor)
            current_path.append(neighbor)

            backtrack(neighbor)

            current_path.pop()
            visited_stations.discard(neighbor)

    backtrack(start)
    return results


def find_cycles_undirected(graph):
    """Find simple cycles in an undirected graph."""
    visited_stations = CustomSet()
    found_cycles = []

    def walk(current_station, parent_station, current_path):
        visited_stations.add(current_station)
        current_path.append(current_station)

        for neighbor in graph.get(current_station, []):
            if neighbor == current_station:
                self_loop = [current_station]
                if self_loop not in found_cycles:
                    found_cycles.append(self_loop)
                continue

            if neighbor == parent_station:
                continue

            if neighbor in current_path:
                cycle_start = current_path.index(neighbor)
                cycle = current_path[cycle_start:].copy()

                if len(cycle) >= 3:
                    reverse_cycle = list(reversed(cycle))
                    if cycle not in found_cycles and reverse_cycle not in found_cycles:
                        found_cycles.append(cycle)

                continue

            if neighbor not in visited_stations:
                walk(neighbor, current_station, current_path)

        current_path.pop()

    for station in graph:
        if station not in visited_stations:
            walk(station, None, [])

    return found_cycles



def stations_within_k(graph, start, k, blocked=None):
    """Return stations reachable within k edges, grouped by distance."""
    blocked_stations = CustomSet(blocked or [])

    if k < 0 or start in blocked_stations or start not in graph:
        return []

    distance = LinearMap()
    station_queue = Deque()
    groups = [[0, [start]]]

    distance.set(start, 0)
    station_queue.append(start)

    while not station_queue.is_empty():
        current_station = station_queue.popleft()
        current_distance = distance.get(current_station)

        if current_distance == k:
            continue

        for neighbor in graph.get(current_station, []):
            if neighbor in blocked_stations:
                continue

            if distance.contains(neighbor):
                continue

            neighbor_distance = current_distance + 1
            distance.set(neighbor, neighbor_distance)
            station_queue.append(neighbor)

            while len(groups) <= neighbor_distance:
                groups.append([len(groups), []])

            groups[neighbor_distance][1].append(neighbor)

    return [
        (distance_level, stations_at_distance)
        for distance_level, stations_at_distance in groups
    ]
