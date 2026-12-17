from collections import deque


def bfs(graph, start, blocked=None):
    """Return (parent, distance) for all reachable vertices.

    graph may be MetroGraph.adj or a normal dict: {node: [neighbors]}.
    """
    blocked = set(blocked or ())
    if start in blocked or start not in graph:
        return {}, {}

    parent = {start: None}
    distance = {start: 0}
    queue = deque([start])

    while queue:
        current = queue.popleft()
        for neighbor in graph.get(current, []):
            if neighbor in blocked or neighbor in parent:
                continue
            parent[neighbor] = current
            distance[neighbor] = distance[current] + 1
            queue.append(neighbor)

    return parent, distance


def reconstruct_path(parent, destination):
    if destination not in parent:
        return []
    path = []
    current = destination
    while current is not None:
        path.append(current)
        current = parent[current]
    return path[::-1]


def dfs_reachable(graph, start, blocked=None):
    """Iterative DFS; returns vertices reachable from start."""
    blocked = set(blocked or ())
    if start in blocked or start not in graph:
        return set()

    visited = set()
    stack = [start]
    while stack:
        current = stack.pop()
        if current in visited or current in blocked:
            continue
        visited.add(current)
        for neighbor in reversed(graph.get(current, [])):
            if neighbor not in visited and neighbor not in blocked:
                stack.append(neighbor)
    return visited


def all_simple_paths_limited(graph, start, destination, max_edges, blocked=None):
    """Enumerate simple paths using DFS + backtracking.

    max_edges means maximum number of edges (moves), not number of stations.
    A path with max_edges=3 can contain at most 4 stations.
    """
    blocked = set(blocked or ())
    if start not in graph or destination not in graph:
        return []
    if start in blocked or destination in blocked or max_edges < 0:
        return []

    results = []
    path = [start]
    visited = {start}

    def backtrack(current):
        if current == destination:
            results.append(path.copy())
            return
        if len(path) - 1 >= max_edges:
            return

        for neighbor in graph.get(current, []):
            if neighbor in blocked or neighbor in visited:
                continue
            visited.add(neighbor)
            path.append(neighbor)
            backtrack(neighbor)
            path.pop()
            visited.remove(neighbor)

    backtrack(start)
    return results


def find_cycles_undirected(graph):
    """Return a list of simple cycle descriptions in an undirected graph.

    This DFS reports cycles without repeating the starting vertex at the end.
    It is intended for the metro's station graph. Duplicate representations
    are normalized by rotating each cycle to its smallest string vertex.
    """
    visited = set()
    found = set()

    def normalize(cycle):
        # A cycle can be traversed in either direction.
        seq = list(cycle)
        variants = []
        for candidate in (seq, list(reversed(seq))):
            smallest = min(range(len(candidate)), key=lambda i: str(candidate[i]))
            rotated = tuple(candidate[smallest:] + candidate[:smallest])
            variants.append(rotated)
        return min(variants, key=lambda x: tuple(map(str, x)))

    def walk(node, parent, path, positions):
        visited.add(node)
        positions[node] = len(path)
        path.append(node)

        for neighbor in graph.get(node, []):
            if neighbor == node:
                found.add((node,))
            elif neighbor == parent:
                continue
            elif neighbor in positions:
                cycle = path[positions[neighbor]:]
                if len(cycle) >= 3:
                    found.add(normalize(cycle))
            elif neighbor not in visited:
                walk(neighbor, node, path, positions)

        path.pop()
        positions.pop(node, None)

    for node in graph:
        if node not in visited:
            walk(node, None, [], {})
    return [list(cycle) for cycle in sorted(found, key=lambda c: tuple(map(str, c)))]
