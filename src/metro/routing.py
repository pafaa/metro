from collections import deque
from .algorithms import bfs, reconstruct_path


def fewest_stations(graph, origin, destination, blocked=None):
    """Shortest route by number of track segments (BFS on station graph)."""
    parent, distance = bfs(graph.adj, origin, blocked)
    if destination not in parent:
        return None
    return {
        "path": reconstruct_path(parent, destination),
        "edges": distance[destination],
        "stations": distance[destination] + 1,
    }


def _station_to_lines(lines):
    result = {}
    for line_name, stations in lines.items():
        for station in stations:
            result.setdefault(station, []).append(line_name)
    return result


def fewest_transfers(lines, origin, destination, blocked=None):
    """Find a route minimizing line changes, then expand it to station names.

    BFS is run on a graph whose vertices are line names. Two lines are adjacent
    if they share at least one station. If several interchange stations are
    shared, the first common station in the current line's order is selected.
    """
    blocked = set(blocked or ())
    usable = {
        name: [s for s in stations if s not in blocked]
        for name, stations in lines.items()
    }
    station_lines = _station_to_lines(usable)

    if origin in blocked or destination in blocked:
        return None
    if origin not in station_lines or destination not in station_lines:
        return None

    line_graph = {name: set() for name in usable}
    interchange = {}
    names = list(usable)

    for i, first in enumerate(names):
        for second in names[i + 1:]:
            common = set(usable[first]) & set(usable[second])
            if common:
                line_graph[first].add(second)
                line_graph[second].add(first)
                # Preserve the order in the first line for deterministic output.
                chosen = next(s for s in usable[first] if s in common)
                interchange[(first, second)] = chosen
                interchange[(second, first)] = chosen

    starts = station_lines[origin]
    targets = set(station_lines[destination])
    queue = deque(starts)
    parent = {line: None for line in starts}

    target_line = None
    while queue:
        current = queue.popleft()
        if current in targets:
            target_line = current
            break
        for neighbor in sorted(line_graph[current]):
            if neighbor not in parent:
                parent[neighbor] = current
                queue.append(neighbor)

    if target_line is None:
        return None

    line_path = []
    current = target_line
    while current is not None:
        line_path.append(current)
        current = parent[current]
    line_path.reverse()

    transfers = [
        interchange[(line_path[i], line_path[i + 1])]
        for i in range(len(line_path) - 1)
    ]

    checkpoints = [origin] + transfers + [destination]
    full_route = []

    for i, line_name in enumerate(line_path):
        stations = usable[line_name]
        a = stations.index(checkpoints[i])
        b = stations.index(checkpoints[i + 1])
        if a <= b:
            segment = stations[a:b + 1]
        else:
            segment = stations[b:a + 1][::-1]
        full_route.extend(segment if not full_route else segment[1:])

    return {
        "lines": line_path,
        "transfers": transfers,
        "path": full_route,
        "transfer_count": len(transfers),
    }
