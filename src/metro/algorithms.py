from .data_structures import Queue, Stack, LinearMap, CustomSet

def bfs(graph, start, blocked=None):
    blocked_set, parent, distance = CustomSet(blocked or []), LinearMap(), LinearMap()
    if start in blocked_set or start not in graph: return parent, distance
    parent.set(start, None); distance.set(start, 0)
    queue = Queue(); queue.enqueue(start)
    while not queue.is_empty():
        current = queue.dequeue()
        for neighbor in graph.get(current, []):
            if neighbor in blocked_set or parent.contains(neighbor): continue
            parent.set(neighbor, current); distance.set(neighbor, distance.get(current) + 1)
            queue.enqueue(neighbor)
    return parent, distance

def reconstruct_path(parent, destination):
    if not parent.contains(destination): return []
    path, current = [], destination
    while current is not None:
        path.append(current); current = parent.get(current)
    path.reverse(); return path

def dfs_reachable(graph, start, blocked=None):
    blocked_set, visited, stack = CustomSet(blocked or []), CustomSet(), Stack()
    if start in blocked_set or start not in graph: return visited
    stack.push(start)
    while not stack.is_empty():
        current = stack.pop()
        if current in visited or current in blocked_set: continue
        visited.add(current)
        values = graph.get(current, [])
        values = values.to_list() if hasattr(values, "to_list") else list(values)
        for neighbor in reversed(values):
            if neighbor not in visited and neighbor not in blocked_set: stack.push(neighbor)
    return visited

def all_simple_paths_limited(graph, start, destination, max_edges, blocked=None):
    blocked_set = CustomSet(blocked or [])
    if start not in graph or destination not in graph or start in blocked_set or destination in blocked_set or max_edges < 0: return []
    results, path, visited = [], [start], CustomSet([start])
    def backtrack(current):
        if current == destination: results.append(path.copy()); return
        if len(path) - 1 >= max_edges: return
        for neighbor in graph.get(current, []):
            if neighbor in blocked_set or neighbor in visited: continue
            visited.add(neighbor); path.append(neighbor); backtrack(neighbor)
            path.pop(); visited.discard(neighbor)
    backtrack(start); return results

def find_cycles_undirected(graph):
    visited, found = CustomSet(), []
    def walk(node, parent, path):
        visited.add(node); path.append(node)
        for neighbor in graph.get(node, []):
            if neighbor == node:
                if [node] not in found: found.append([node])
            elif neighbor == parent: continue
            elif neighbor in path:
                cycle = path[path.index(neighbor):].copy()
                if len(cycle) >= 3 and cycle not in found and list(reversed(cycle)) not in found: found.append(cycle)
            elif neighbor not in visited: walk(neighbor, node, path)
        path.pop()
    for node in graph:
        if node not in visited: walk(node, None, [])
    return found
