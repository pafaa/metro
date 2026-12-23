from .algorithms import bfs, reconstruct_path
from .data_structures import Queue, LinearMap, CustomSet

def fewest_stations(graph, origin, destination, blocked=None):
    parent, distance = bfs(graph.adj, origin, blocked)
    if not parent.contains(destination): return None
    return {"path": reconstruct_path(parent, destination), "edges": distance.get(destination), "stations": distance.get(destination) + 1}

def _station_to_lines(lines):
    station_lines = LinearMap()
    for line_name, stations in lines:
        for station in stations:
            current = station_lines.get(station)
            if current is None: current = []; station_lines.set(station, current)
            if line_name not in current: current.append(line_name)
    return station_lines

def fewest_transfers(lines, origin, destination, blocked=None):
    blocked_set = CustomSet(blocked or [])
    usable = [(name, [s for s in stations if s not in blocked_set]) for name, stations in lines]
    station_lines = _station_to_lines(usable)
    starts, targets = station_lines.get(origin, []), CustomSet(station_lines.get(destination, []))
    if origin in blocked_set or destination in blocked_set or not starts or targets.is_empty(): return None
    line_graph = []
    for name, stations in usable:
        adjacent = []
        for other_name, other_stations in usable:
            if name == other_name: continue
            common = next((s for s in stations if s in other_stations), None)
            if common is not None: adjacent.append((other_name, common))
        line_graph.append((name, adjacent))
    parent, transfer_at, queue = LinearMap(), LinearMap(), Queue()
    for line in starts:
        if not parent.contains(line): parent.set(line, None); queue.enqueue(line)
    target_line = None
    while not queue.is_empty():
        current = queue.dequeue()
        if current in targets: target_line = current; break
        neighbors = []
        for name, adjacent in line_graph:
            if name == current: neighbors = adjacent; break
        for neighbor, interchange in neighbors:
            if not parent.contains(neighbor):
                parent.set(neighbor, current); transfer_at.set(neighbor, interchange); queue.enqueue(neighbor)
    if target_line is None: return None
    line_path, current = [], target_line
    while current is not None: line_path.append(current); current = parent.get(current)
    line_path.reverse()
    transfers = [transfer_at.get(line_path[i]) for i in range(1, len(line_path))]
    checkpoints, full_route = [origin] + transfers + [destination], []
    for i, line_name in enumerate(line_path):
        stations = next(values for name, values in usable if name == line_name)
        a, b = stations.index(checkpoints[i]), stations.index(checkpoints[i + 1])
        segment = stations[a:b + 1] if a <= b else stations[b:a + 1][::-1]
        full_route.extend(segment if not full_route else segment[1:])
    return {"lines": line_path, "transfers": transfers, "path": full_route, "transfer_count": len(transfers)}
