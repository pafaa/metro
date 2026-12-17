from collections import defaultdict


class MetroGraph:
    """Undirected, unweighted station graph plus ordered metro lines."""

    def __init__(self):
        self.adj = defaultdict(list)
        self.lines = {}

    def add_station(self, station):
        station = station.strip()
        if station:
            self.adj.setdefault(station, [])

    def add_edge(self, a, b):
        if a == b:
            # A self-loop is retained once so cycle detection can report it.
            self.add_station(a)
            if b not in self.adj[a]:
                self.adj[a].append(b)
            return
        self.add_station(a)
        self.add_station(b)
        if b not in self.adj[a]:
            self.adj[a].append(b)
        if a not in self.adj[b]:
            self.adj[b].append(a)

    def neighbors(self, station):
        return self.adj.get(station, [])

    @property
    def stations(self):
        return list(self.adj.keys())

    def has_station(self, station):
        return station in self.adj

    def from_lines(self, lines):
        """Store ordered lines and connect consecutive stations."""
        self.lines = {name: list(stations) for name, stations in lines.items()}
        for stations in self.lines.values():
            for station in stations:
                self.add_station(station)
            for a, b in zip(stations, stations[1:]):
                self.add_edge(a, b)

    def copy_without(self, blocked):
        """Return an adjacency dictionary with blocked stations removed."""
        blocked = set(blocked)
        return {
            station: [n for n in neighbors if n not in blocked]
            for station, neighbors in self.adj.items()
            if station not in blocked
        }
