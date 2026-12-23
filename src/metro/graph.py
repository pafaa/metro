from .data_structures import LinkedList, LinearMap, CustomSet

class AdjacencyList:
    def __init__(self):
        self.stations = LinkedList()
        self.neighbors = LinearMap()
    def add_station(self, station):
        if not self.neighbors.contains(station):
            self.stations.append(station)
            self.neighbors.set(station, LinkedList())
    def add_edge(self, first, second):
        self.add_station(first); self.add_station(second)
        if not self.neighbors[first].contains(second): self.neighbors[first].append(second)
        if not self.neighbors[second].contains(first): self.neighbors[second].append(first)
    def get(self, station, default=None): return self.neighbors.get(station, default)
    def keys(self): return self.stations.to_list()
    def items(self): return [(s, self.neighbors[s]) for s in self.stations]
    def __iter__(self): return iter(self.stations)
    def __contains__(self, station): return self.neighbors.contains(station)
    def __len__(self): return len(self.stations)


class MetroGraph:
    def __init__(self):
        self.adj = AdjacencyList()
        self.lines = LinkedList()
    def add_station(self, station):
        station = station.strip()
        if station: self.adj.add_station(station)
    def add_edge(self, first, second): self.adj.add_edge(first, second)
    def neighbors(self, station): return self.adj.get(station, LinkedList())
    @property
    def stations(self): return self.adj.keys()
    def has_station(self, station): return station in self.adj
    def from_lines(self, lines):
        self.lines = LinkedList()
        source = lines.items() if hasattr(lines, "items") else lines
        for name, stations in source:
            ordered, previous = LinkedList(), None
            for station in stations:
                ordered.append(station); self.add_station(station)
                if previous is not None: self.add_edge(previous, station)
                previous = station
            self.lines.append((name, ordered))
    def line_items(self):
        return [(name, stations.to_list()) for name, stations in self.lines]
    def copy_without(self, blocked):
        blocked_set, result = CustomSet(blocked), AdjacencyList()
        for station in self.adj:
            if station not in blocked_set: result.add_station(station)
        for station, neighbors in self.adj.items():
            if station not in blocked_set:
                for neighbor in neighbors:
                    if neighbor not in blocked_set: result.add_edge(station, neighbor)
        return result
