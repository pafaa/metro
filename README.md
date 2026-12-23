# MetroProject — Metro route planner

## Run

```bash
export PYTHONPATH=src
python main.py --from "Tajrish" --to "Azadi Sq." --mode fewest-transfers
```

The default mode is `fewest-transfers`. The command prints a Persian route summary, numbered boarding and transfer instructions, and then the network diameter and center.

Standalone network analysis:

```bash
PYTHONPATH=src python main.py --center
```

Run tests:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Data format

`stations.csv` contains a `station` column. `lines.csv` contains `line,order,station`; the order field defines the sequence of stations on each line.

**Dataset note:** the included CSVs are a small illustrative sample, not the complete official Tehran Metro network. Route details, diameter, and center are calculated from the supplied CSV data. Replace the sample data with a verified complete dataset to obtain the exact values from the assignment example.

## Algorithms

- BFS: O(V + E)
- DFS reachability: O(V + E)
- Graph center/diameter using BFS from every vertex: O(V(V + E))
- Enumerating all simple paths may take exponential time in the worst case.
