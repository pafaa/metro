"""Undirected metro graph built from the project's manual data structures.

The graph uses LinkedList for stations and adjacency lists, LinearMap for
station-to-neighbor lookup, and CustomSet for filtering. No hash table stores
the graph.
"""

from .data_structures import LinkedList, LinearMap, CustomSet


class AdjacencyList:
    """Store an undirected graph as station -> linked list of neighbors."""

    def __init__(self):
        self.stations = LinkedList()
        self.neighbors = LinearMap()

    def add_station(self, station):
        """Add a station once. Return True if it was newly added."""
        if station in self:
            return False
        self.stations.append(station)
        self.neighbors.set(station, LinkedList())
        return True

    def add_edge(self, first, second):
        """Add an undirected connection; ignore duplicate connections."""
        self.add_station(first)
        self.add_station(second)
        first_neighbors = self.neighbors.get(first)
        second_neighbors = self.neighbors.get(second)

        if not first_neighbors.contains(second):
            first_neighbors.append(second)
        if not second_neighbors.contains(first):
            second_neighbors.append(first)

    def get(self, station, default=None):
        """Return a station's neighbors, or default if it is unknown."""
        return self.neighbors.get(station, default)

    def keys(self):
        """Return all stations in insertion order."""
        return self.stations.to_list()

    def items(self):
        """Return (station, neighbors) pairs in insertion order."""
        result = []
        for station in self.stations:
            result.append((station, self.neighbors.get(station)))
        return result

    def __iter__(self):
        return iter(self.stations)

    def __contains__(self, station):
        return self.neighbors.contains(station)

    def __len__(self):
        return len(self.stations)


class MetroGraph:
    """Represent metro stations, track connections, and ordered metro lines."""

    def __init__(self):
        self.adj = AdjacencyList()
        self.lines = LinkedList()

    @staticmethod
    def _clean_station(station):
        """Normalize station names and reject missing or blank names."""
        if station is None:
            return ""
        if not isinstance(station, str):
            raise TypeError("station names must be strings")
        return station.strip()

    def add_station(self, station):
        """Add a non-empty station name to the network."""
        station = self._clean_station(station)
        if station:
            self.adj.add_station(station)

    def add_edge(self, first, second):
        """Connect two stations in both directions."""
        first = self._clean_station(first)
        second = self._clean_station(second)
        if not first or not second:
            raise ValueError("both station names must be non-empty")
        self.adj.add_edge(first, second)

    def neighbors(self, station):
        """Return a station's neighbors, or an empty list if unknown."""
        result = self.adj.get(station)
        return result if result is not None else LinkedList()

    @property
    def stations(self):
        """All known station names, in insertion order."""
        return self.adj.keys()

    def has_station(self, station):
        """Check whether a station exists in the graph."""
        station = self._clean_station(station)
        return station in self.adj if station else False

    def from_lines(self, lines):
        """Build track edges from ordered line definitions.

        lines may be an iterable of (line_name, station_sequence) pairs,
        or an object such as LinearMap that provides an items() method.
        Consecutive stations on a line are connected. Existing stations are
        retained, including stations that are not assigned to a line.
        """
        self.lines = LinkedList()
        source = lines.items() if hasattr(lines, "items") else lines

        for line_name, station_sequence in source:
            if not isinstance(line_name, str):
                raise TypeError("line names must be strings")
            clean_line_name = line_name.strip()
            if not clean_line_name:
                raise ValueError("line names must be non-empty")

            ordered_stations = LinkedList()
            previous_station = None

            for raw_station in station_sequence:
                station = self._clean_station(raw_station)
                if not station:
                    raise ValueError(
                        f"line {clean_line_name!r} contains an empty station name"
                    )

                ordered_stations.append(station)
                self.add_station(station)
                if previous_station is not None:
                    self.add_edge(previous_station, station)
                previous_station = station

            self.lines.append((clean_line_name, ordered_stations))

    def line_items(self):
        """Return line names with their ordered station names as Python lists."""
        result = []
        for line_name, station_sequence in self.lines:
            result.append((line_name, station_sequence.to_list()))
        return result

    def copy_without(self, blocked):
        """Return a new AdjacencyList with blocked stations and edges removed."""
        blocked_set = CustomSet(blocked)
        result = AdjacencyList()

        for station in self.adj:
            if station not in blocked_set:
                result.add_station(station)

        for station, adjacent_stations in self.adj.items():
            if station in blocked_set:
                continue
            for neighbor in adjacent_stations:
                if neighbor not in blocked_set:
                    result.add_edge(station, neighbor)

        return result
