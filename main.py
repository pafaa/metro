import argparse
import sys
from pathlib import Path

from metro.data_loader import load_metro
from metro.algorithms import all_simple_paths_limited, dfs_reachable
from metro.routing import fewest_stations, fewest_transfers
from metro.analysis import graph_center_and_diameter, network_after_closure, cycles_report
from metro.visualization import export_route_svg
from metro.presentation import (
    station_name_fa,
    line_name_fa,
    print_route_fa,
    print_center_fa,
    print_cycles_fa,
)


def main():
    # Keep Persian output readable on terminals whose default encoding is not UTF-8.
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except (OSError, ValueError):
            pass

    parser = argparse.ArgumentParser(
        prog="router",
        description="Persian-friendly metro route planner",
    )
    parser.add_argument("--data", default="data", help="directory containing CSV files")
    parser.add_argument("--from", dest="origin", help="origin station (CSV name)")
    parser.add_argument("--to", dest="destination", help="destination station (CSV name)")
    parser.add_argument(
        "--mode",
        choices=["fewest-stations", "fewest-transfers"],
        default="fewest-transfers",
        help="optimize for fewest line changes (default) or fewest stations",
    )
    parser.add_argument("--max-edges", type=int, help="enumerate simple paths up to this many edges")
    parser.add_argument("--close", dest="blocked", help="temporarily close this station")
    parser.add_argument("--center", action="store_true", help="calculate graph center and diameter")
    parser.add_argument("--cycles", action="store_true", help="detect cycles in the station graph")
    parser.add_argument("--dfs", metavar="STATION", help="show stations reachable by DFS from a station")
    parser.add_argument("--map", action="store_true", help="export route as route.svg")
    args = parser.parse_args()

    graph = load_metro(Path(args.data))

    if args.center:
        print_center_fa(graph_center_and_diameter(graph), station_name_fa)
        return

    if args.cycles:
        print_cycles_fa(cycles_report(graph), station_name_fa)
        return

    if args.dfs:
        if not graph.has_station(args.dfs):
            parser.error(f"unknown station: {args.dfs}")
        reached = dfs_reachable(graph.adj, args.dfs)
        print("ایستگاه‌های قابل دسترسی با پیمایش DFS:")
        for station in sorted(reached):
            print("  •", station_name_fa(station))
        print(f"\nتعداد ایستگاه‌های قابل دسترسی: {len(reached)}")
        return

    if args.blocked and args.origin:
        report = network_after_closure(graph, args.origin, args.blocked)
        print("نتیجه بررسی بسته‌شدن ایستگاه:")
        print("ایستگاه بسته‌شده:", station_name_fa(args.blocked))
        print("قابل دسترسی:", "، ".join(station_name_fa(s) for s in sorted(report["reachable"])))
        print("غیرقابل دسترسی:", "، ".join(station_name_fa(s) for s in sorted(report["unreachable"])) or "هیچ‌کدام")
        return

    if args.origin and args.destination and args.max_edges is not None:
        paths = all_simple_paths_limited(
            graph.adj, args.origin, args.destination, args.max_edges
        )
        print(f"تعداد مسیرهای ساده با حداکثر {args.max_edges} یال: {len(paths)}")
        for index, path in enumerate(paths, 1):
            print(f"{index}. " + " ← ".join(station_name_fa(s) for s in path))
        return

    if not args.origin or not args.destination:
        parser.error("provide --from and --to, or use --center / --cycles / --dfs")

    if args.mode == "fewest-stations":
        result = fewest_stations(graph, args.origin, args.destination)
        mode_label = "fewest-stations"
    else:
        result = fewest_transfers(graph.lines, args.origin, args.destination)
        mode_label = "fewest-transfers"

    if result is None:
        print("مسیر معتبری بین مبدأ و مقصد پیدا نشد.")
        return

    print_route_fa(
        result,
        mode=mode_label,
        origin=args.origin,
        destination=args.destination,
        station_name=station_name_fa,
        line_name=line_name_fa,
    )

    if args.map:
        filename = export_route_svg(graph, result["path"], "route.svg")
        print("\nنقشه شماتیک مسیر ذخیره شد:", filename)


if __name__ == "__main__":
    main()
