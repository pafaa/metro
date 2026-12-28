"""Route-finding functions for the metro network."""

from .data_structures import CustomSet, Deque, LinearMap


def fewest_stations(graph, origin, destination, blocked=None):
    """Find the route with the fewest stations using BFS and a parent array."""
    stations = graph.stations
    blocked_stations = CustomSet(blocked or [])

    def find_station_index(target_station):
        for index in range(len(stations)):
            if stations[index] == target_station:
                return index

        return -1

    origin_index = find_station_index(origin)
    destination_index = find_station_index(destination)

    if origin_index == -1 or destination_index == -1:
        return None

    if origin in blocked_stations or destination in blocked_stations:
        return None

    # Each array position represents the station at the same index.
    parent = [-1] * len(stations)
    visited = [False] * len(stations)

    # Use the project's manually implemented queue.
    station_queue = Deque()
    station_queue.append(origin_index)
    visited[origin_index] = True

    # Explore stations level by level.
    while not station_queue.is_empty():
        current_index = station_queue.popleft()

        if current_index == destination_index:
            break

        current_station = stations[current_index]

        for neighbor in graph.neighbors(current_station):
            if neighbor in blocked_stations:
                continue

            neighbor_index = find_station_index(neighbor)

            if neighbor_index == -1:
                continue

            if visited[neighbor_index]:
                continue

            visited[neighbor_index] = True
            parent[neighbor_index] = current_index
            station_queue.append(neighbor_index)

    if not visited[destination_index]:
        return None

    # Reconstruct the route by following parent indexes backwards.
    route = []
    current_index = destination_index

    while current_index != -1:
        route.append(stations[current_index])
        current_index = parent[current_index]

    route.reverse()

    edge_count = len(route) - 1

    return {
        "path": route,
        "edges": edge_count,
        "stations": len(route),
    }


def _station_to_lines(lines):
    """Build a sequential map from each station to its serving lines."""
    station_lines = LinearMap()

    for line_name, stations in lines:
        for station in stations:
            serving_lines = station_lines.get(station)

            if serving_lines is None:
                serving_lines = []
                station_lines.set(station, serving_lines)

            if line_name not in serving_lines:
                serving_lines.append(line_name)

    return station_lines


def _build_line_graph(usable_lines):
    """Connect lines that share a station.

    Each connection stores the station where passengers can transfer.
    """
    line_graph = []

    for line_name, stations in usable_lines:
        adjacent_lines = []

        for other_line_name, other_stations in usable_lines:
            if line_name == other_line_name:
                continue

            interchange_station = None

            for station in stations:
                if station in other_stations:
                    interchange_station = station
                    break

            if interchange_station is not None:
                adjacent_lines.append(
                    (other_line_name, interchange_station)
                )

        line_graph.append((line_name, adjacent_lines))

    return line_graph


def _find_line_neighbors(line_graph, target_line):
    """Return the neighboring lines for one line name."""
    for line_name, adjacent_lines in line_graph:
        if line_name == target_line:
            return adjacent_lines

    return []


def _reconstruct_line_path(parent, destination_line):
    """Rebuild the sequence of lines from the first line to the last."""
    line_path = []
    current_line = destination_line

    while current_line is not None:
        line_path.append(current_line)
        current_line = parent.get(current_line)

    line_path.reverse()
    return line_path


def _build_station_route(usable_lines, line_path, origin, destination, transfers):
    """Join the station segments travelled on each line into one route."""
    checkpoints = [origin]
    checkpoints.extend(transfers)
    checkpoints.append(destination)

    full_route = []

    for index, line_name in enumerate(line_path):
        stations_on_line = _get_line_stations(usable_lines, line_name)

        start_station = checkpoints[index]
        end_station = checkpoints[index + 1]

        start_index = stations_on_line.index(start_station)
        end_index = stations_on_line.index(end_station)

        if start_index <= end_index:
            segment = stations_on_line[start_index:end_index + 1]
        else:
            segment = stations_on_line[end_index:start_index + 1]
            segment.reverse()

        if full_route:
            full_route.extend(segment[1:])
        else:
            full_route.extend(segment)

    return full_route


def _get_line_stations(usable_lines, target_line):
    """Return the ordered station names for a line."""
    for line_name, stations in usable_lines:
        if line_name == target_line:
            return stations

    return []


def fewest_transfers(lines, origin, destination, blocked=None):
    """Find a route that minimizes transfers between metro lines."""
    blocked_stations = CustomSet(blocked or [])
    usable_lines = []

    for line_name, stations in lines:
        available_stations = []

        for station in stations:
            if station not in blocked_stations:
                available_stations.append(station)

        usable_lines.append((line_name, available_stations))

    station_lines = _station_to_lines(usable_lines)
    starting_lines = station_lines.get(origin, [])
    destination_lines = CustomSet(station_lines.get(destination, []))

    if origin in blocked_stations or destination in blocked_stations:
        return None

    if not starting_lines or destination_lines.is_empty():
        return None

    line_graph = _build_line_graph(usable_lines)
    parent = LinearMap()
    transfer_at = LinearMap()
    line_queue = Deque()

    for line_name in starting_lines:
        if not parent.contains(line_name):
            parent.set(line_name, None)
            line_queue.append(line_name)

    destination_line = None

    while not line_queue.is_empty():
        current_line = line_queue.popleft()

        if current_line in destination_lines:
            destination_line = current_line
            break

        adjacent_lines = _find_line_neighbors(line_graph, current_line)

        for neighbor_line, interchange_station in adjacent_lines:
            if parent.contains(neighbor_line):
                continue

            parent.set(neighbor_line, current_line)
            transfer_at.set(neighbor_line, interchange_station)
            line_queue.append(neighbor_line)

    if destination_line is None:
        return None

    line_path = _reconstruct_line_path(parent, destination_line)
    transfers = []

    for line_index in range(1, len(line_path)):
        line_name = line_path[line_index]
        transfers.append(transfer_at.get(line_name))

    route = _build_station_route(
        usable_lines,
        line_path,
        origin,
        destination,
        transfers,
    )

    return {
        "lines": line_path,
        "transfers": transfers,
        "path": route,
        "transfer_count": len(transfers),
    }
