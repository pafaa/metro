import argparse
from pathlib import Path

from metro.data_loader import load_metro
from metro.algorithms import all_simple_paths_limited, dfs_reachable
from metro.routing import fewest_stations, fewest_transfers
from metro.analysis import graph_center_and_diameter, network_after_closure, cycles_report
from metro.visualization import export_route_svg


def main():
    parser = argparse.ArgumentParser(
        prog="router",
        description="Unweighted metro route planner",
    )
    parser.add_argument("--data", default="data", help="directory containing CSV files")
    parser.add_argument("--from", dest="origin", help="origin station")
    parser.add_argument("--to", dest="destination", help="destination station")
    parser.add_argument(
        "--mode",
        choices=["fewest-stations", "fewest-transfers"],
        default="fewest-stations",
    )
    parser.add_argument("--max-edges", type=int, help="enumerate simple paths up to this many edges")
    parser.add_argument("--close", dest="blocked", help="temporarily close this station")
    parser.add_argument("--center", action="store_true", help="calculate graph center and diameter")
    parser.add_argument("--cycles", action="store_true", help="detect cycles in the station graph")
    parser.add_argument("--map", action="store_true", help="export route as route.svg")
    args = parser.parse_args()

    graph = load_metro(Path(args.data))

    if args.center:
        result = graph_center_and_diameter(graph)
        if result["connected"]:
            print("Graph center:", ", ".join(result["centers"]))
            print("Graph diameter:", result["diameter"], "edges")
        else:
            print("Network is disconnected.")
            print("Connected components:", result["components"])
        return

    if args.cycles:
        cycles = cycles_report(graph)
        print("Cycles found:", len(cycles))
        for cycle in cycles:
            print(" -> ".join(cycle + [cycle[0]]))
        return

    if args.blocked and args.origin:
        report = network_after_closure(graph, args.origin, args.blocked)
        print("Reachable:", sorted(report["reachable"]))
        print("Unreachable:", sorted(report["unreachable"]))
        return

    if args.origin and args.destination and args.max_edges is not None:
        paths = all_simple_paths_limited(
            graph.adj, args.origin, args.destination, args.max_edges
        )
        print(f"Simple paths found: {len(paths)}")
        for path in paths:
            print(" -> ".join(path))
        return

    if not args.origin or not args.destination:
        parser.error("provide --from and --to, or use --center / --cycles")

    if args.mode == "fewest-stations":
        result = fewest_stations(graph, args.origin, args.destination)
    else:
        result = fewest_transfers(graph.lines, args.origin, args.destination)

    if result is None:
        print("No route found.")
        return

    print("Route:", " -> ".join(result["path"]))
    if args.mode == "fewest-stations":
        print("Number of stations:", result["stations"])
        print("Number of moves:", result["edges"])
    else:
        print("Lines:", " -> ".join(result["lines"]))
        print("Transfer stations:", result["transfers"])
        print("Number of transfers:", result["transfer_count"])

    if args.map:
        filename = export_route_svg(graph, result["path"], "route.svg")
        print("Map saved to:", filename)


if __name__ == "__main__":
    main()
