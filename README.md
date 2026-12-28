# Metro Route Planner — Manual Data Structures

The project's core data structures are implemented in source code. It intentionally does not implement or use a hash table for graph/station lookup.

## Hand-built data structures

| Structure | Implementation | Used for |
|---|---|---|
| Linked List | src/metro/data_structures/linked_list.py | Graph stations and adjacency lists |
| Deque | Doubly linked nodes in deque.py | BFS and fewest-transfer route search |
| Queue | Circular array in queue.py | Standalone FIFO data structure |
| Stack | Standalone linked nodes in stack.py (top pointer) | Iterative DFS; O(1) push, pop and peek |
| Linear Map | Sequential key/value pairs in linear_map.py | Parent/distance and station/line associations; no hashing |
| Custom Set | Dynamic array in custom_set.py | Visited and blocked stations |
| Graph | Adjacency list backed by linked lists | Metro network |

**No Hash Table is used.** LinearMap performs sequential O(n) lookup; it is deliberately not a hash table. The CSV parser uses Python's csv module only to parse the file format; line grouping is performed with sequential records.

## Run

```bash
PYTHONPATH=src python main.py --from "Tajrish" --to "Azadi Sq."
PYTHONPATH=src python main.py --center
PYTHONPATH=src python main.py --dfs "Tajrish"
PYTHONPATH=src python main.py --from "Tajrish" --to "Azadi Sq." --map
PYTHONPATH=src python main.py --from "Tajrish" --to "Azadi Sq." --html-report
PYTHONPATH=src python -m unittest discover -s tests -v
```

Default route mode minimizes line transfers. Use --mode fewest-stations to minimize track segments. Add --map to export a self-contained HTML route map to route.html; open that file in a web browser. The highlighted route is shown in red. Use --html-report to generate route_report.html, a separate Persian HTML/CSS report showing transfer instructions and graph diameter/center. This option does not change the existing terminal output. The stylesheet is in web/report.css.

The CSV files in data/ are sample data, not a complete official metro dataset. See docs/report.md for algorithm and complexity details.
