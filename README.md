# MetroProject — Metro route planner

A Python implementation of an unweighted metro network using an adjacency list.
It includes BFS, DFS, DFS backtracking, cycle detection, graph center/diameter,
fewest-transfer routing, CSV loading, SVG route visualization, and unit tests.

## Project structure

- `data/stations.csv`: station names (`station` column)
- `data/lines.csv`: ordered stations per line (`line,order,station`)
- `src/metro/graph.py`: graph data structure
- `src/metro/algorithms.py`: BFS, DFS, simple-path backtracking, cycle detection
- `src/metro/routing.py`: shortest route and fewest-transfer route
- `src/metro/analysis.py`: station closure, graph center and diameter
- `src/metro/visualization.py`: SVG route map
- `main.py`: command-line interface
- `tests/`: unit tests

## Requirements

Python 3.10 or newer. The project uses only the Python standard library.

## Run

From the project root:

### Linux / macOS

```bash
export PYTHONPATH=src
python main.py --from "Tajrish" --to "Azadi Sq." --mode fewest-transfers
```

### Windows PowerShell

```powershell
$env:PYTHONPATH = "src"
python main.py --from "Tajrish" --to "Azadi Sq." --mode fewest-transfers
```

Other commands:

```bash
python main.py --from "Tajrish" --to "Azadi Sq." --mode fewest-stations
python main.py --center
python main.py --cycles
python main.py --from "Tajrish" --to "Azadi Sq." --max-edges 12
python main.py --from "Tajrish" --close "Imam Khomeini"
python main.py --from "Tajrish" --to "Azadi Sq." --mode fewest-transfers --map
```

If using Linux, set `PYTHONPATH=src` for each terminal session, or install the
package in editable mode after adding packaging metadata.

## Run tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## CSV format

`stations.csv`:

```csv
station
Tajrish
Imam Khomeini
```

`lines.csv`:

```csv
line,order,station
Line 1,1,Tajrish
Line 1,2,Imam Khomeini
```

The order column defines the physical sequence of stations on a line. Consecutive
stations are connected by an undirected edge.

## Important notes

- The included CSV files are a small illustrative sample, not an official or
  complete Tehran Metro dataset. Replace them with the dataset supplied by
  your instructor or a verified dataset.
- BFS minimizes the number of edges in an unweighted graph.
- Fewest-transfers routing minimizes line changes; it may not minimize the
  number of stations traveled.
- `--max-edges L` interprets L as the maximum number of track segments. A path
  of L edges contains at most L+1 stations. If your instructor defines L as
  number of stations, change the stopping condition in
  `all_simple_paths_limited`.
- Cycle detection runs on the undirected station graph. A cycle means a closed
  route through distinct stations, not simply a line's name or shape.
- The SVG map uses a schematic circular layout. It is not a geographically
  accurate map.

## Complexity

For V stations and E connections:
- BFS: O(V + E)
- DFS reachability: O(V + E)
- One BFS from every station for graph center: O(V(V + E))
- Enumerating all simple paths can take exponential time in the worst case.
