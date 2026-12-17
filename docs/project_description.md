# Project description

## Problem
Represent a metro network as an undirected, unweighted graph. Stations are
vertices and direct connections between consecutive stations are edges.

## Required learning outcomes
1. Build an adjacency-list graph from CSV data.
2. Use BFS to find a shortest route by number of edges.
3. Use BFS on a line-interchange graph to minimize line changes.
4. Use DFS and backtracking to enumerate simple paths with a maximum length.
5. Detect cycles in the station graph.
6. Use BFS from every station to calculate eccentricity, graph center and diameter.
7. Analyze reachability after temporarily closing a station.
8. Export a schematic SVG route map.

## Definitions
- Simple path: a path that does not visit any station more than once.
- Transfer: changing from one metro line to another at a shared station.
- Eccentricity: maximum shortest-path distance from one vertex to all other
  vertices in a connected graph.
- Graph center: the vertex or vertices with minimum eccentricity.
- Diameter: maximum eccentricity in a connected graph.

## Limitations
The sample dataset is only for testing code. Real-world route results depend
on loading a complete, accurate station and line dataset.
