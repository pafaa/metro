"""Command-line entry point for the metro route planner."""

import argparse
import sys
from pathlib import Path

from metro.algorithms import (
    all_simple_paths_limited,
    dfs_reachable,
    stations_within_k,
)
from metro.analysis import (
    cycles_report,
    graph_center_and_diameter,
    find_interchange_stations,
    network_after_closure,
)
from metro.data_loader import load_metro
from metro.presentation import (
    line_name_fa,
    print_center_fa,
    print_interchange_stations_fa,
    print_cycles_fa,
    print_route_fa,
    print_stations_within_k_fa,
    print_closure_report_fa,
    station_name_fa,
)
from metro.routing import fewest_stations, fewest_transfers
from metro.visualization import export_route_html
from metro.web_frontend import export_route_report_html


def _configure_terminal_encoding():
    """Configure UTF-8 output when the terminal supports reconfiguration."""
    if not hasattr(sys.stdout, "reconfigure"):
        return

    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (OSError, ValueError):
        pass


def _create_argument_parser():
    """Create and return the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="router",
        description="Persian-friendly metro route planner",
    )

    parser.add_argument(
        "--data",
        default="data",
        help="directory containing CSV files",
    )
    parser.add_argument(
        "--from",
        dest="origin",
        help="origin station (CSV name)",
    )
    parser.add_argument(
        "--to",
        dest="destination",
        help="destination station (CSV name)",
    )
    parser.add_argument(
        "--mode",
        choices=["fewest-stations", "fewest-transfers"],
        default="fewest-transfers",
        help=(
            "optimize for fewest line changes (default) "
            "or fewest stations"
        ),
    )
    parser.add_argument(
        "--within-k",
        type=int,
        help="list stations reachable from --from within this many edges",
    )
    parser.add_argument(
        "--max-stations",
        type=int,
        help="enumerate simple paths containing at most this many stations",
    )
    parser.add_argument(
        "--close",
        dest="blocked",
        nargs="+",
        help="temporarily close one or more stations",
    )
    parser.add_argument(
        "--interchanges",
        action="store_true",
        help="list stations served by more than one metro line",
    )
    parser.add_argument(
        "--center",
        action="store_true",
        help="calculate graph center and diameter",
    )
    parser.add_argument(
        "--cycles",
        action="store_true",
        help="detect cycles in the station graph",
    )
    parser.add_argument(
        "--dfs",
        metavar="STATION",
        help="show stations reachable by DFS from a station",
    )
    parser.add_argument(
        "--map",
        action="store_true",
        help="export route as a self-contained route.html page",
    )
    parser.add_argument(
        "--html-report",
        action="store_true",
        help="generate a separate HTML/CSS route report without changing CLI output",
    )

    return parser


def _handle_center_request(graph):
    """Calculate and display the graph center and diameter."""
    result = graph_center_and_diameter(graph)
    print_center_fa(result, station_name_fa)


def _handle_cycles_request(graph):
    """Detect and display cycles in the metro network."""
    cycles = cycles_report(graph)
    print_cycles_fa(cycles, station_name_fa)


def _handle_dfs_request(parser, graph, starting_station):
    """Validate a station and display its DFS-reachable stations."""
    if not graph.has_station(starting_station):
        parser.error(f"unknown station: {starting_station}")

    reached_stations = dfs_reachable(graph.adj, starting_station)

    print("ایستگاه‌های قابل دسترسی با پیمایش DFS:")

    for station in sorted(reached_stations):
        print("  •", station_name_fa(station))

    print(
        f"\nتعداد ایستگاه‌های قابل دسترسی: "
        f"{len(reached_stations)}"
    )


def _handle_within_k_request(parser, graph, origin, maximum_distance):
    """Find and display stations reachable within the requested distance."""
    if not graph.has_station(origin):
        parser.error(f"unknown station: {origin}")

    if maximum_distance < 0:
        parser.error("--within-k must be zero or greater")

    groups = stations_within_k(
        graph.adj,
        origin,
        maximum_distance,
    )
    print_stations_within_k_fa(
        groups,
        origin,
        maximum_distance,
        station_name_fa,
    )


def _handle_closure_request(parser, graph, origin, blocked_stations):
    """Display DFS reachability and components after station closures."""
    if not graph.has_station(origin):
        parser.error(f"unknown origin station: {origin}")

    try:
        report = network_after_closure(
            graph,
            origin,
            blocked_stations,
        )
    except ValueError as error:
        parser.error(str(error))

    print_closure_report_fa(report, origin, station_name_fa)


def _handle_limited_paths_request(
    graph,
    origin,
    destination,
    maximum_stations,
):
    """Find and display simple paths within the requested station limit."""
    paths = all_simple_paths_limited(
        graph.adj,
        origin,
        destination,
        maximum_stations,
    )

    print(
        f"تعداد مسیرهای ساده با حداکثر "
        f"{maximum_stations} ایستگاه: {len(paths)}"
    )

    for index, path in enumerate(paths, 1):
        translated_path = [
            station_name_fa(station) for station in path
        ]
        print(f"{index}. " + " ← ".join(translated_path))


def _find_route(graph, origin, destination, mode):
    """Choose the requested route algorithm."""
    if mode == "fewest-stations":
        return fewest_stations(graph, origin, destination)

    return fewest_transfers(graph.lines, origin, destination)


def main():
    """Parse command-line options and run the requested operation."""
    _configure_terminal_encoding()

    parser = _create_argument_parser()
    arguments = parser.parse_args()
    graph = load_metro(Path(arguments.data))

    if arguments.interchanges:
        interchanges = find_interchange_stations(graph)
        print_interchange_stations_fa(
            interchanges,
            station_name_fa,
            line_name_fa,
        )
        return

    if arguments.center:
        _handle_center_request(graph)
        return

    if arguments.cycles:
        _handle_cycles_request(graph)
        return

    if arguments.dfs:
        _handle_dfs_request(parser, graph, arguments.dfs)
        return

    if arguments.within_k is not None:
        if not arguments.origin:
            parser.error("--within-k requires --from STATION")
        _handle_within_k_request(
            parser,
            graph,
            arguments.origin,
            arguments.within_k,
        )
        return

    if arguments.blocked and arguments.origin:
        _handle_closure_request(
            parser,
            graph,
            arguments.origin,
            arguments.blocked,
        )
        return

    if (
        arguments.origin
        and arguments.destination
        and arguments.max_stations is not None
    ):
        _handle_limited_paths_request(
            graph,
            arguments.origin,
            arguments.destination,
            arguments.max_stations,
        )
        return

    if not arguments.origin or not arguments.destination:
        parser.error(
            "provide --from and --to, or use "
            "--center / --cycles / --dfs / --within-k / --interchanges"
        )

    result = _find_route(
        graph,
        arguments.origin,
        arguments.destination,
        arguments.mode,
    )

    if result is None:
        print("مسیر معتبری بین مبدأ و مقصد پیدا نشد.")
        return

    print_route_fa(
        result,
        mode=arguments.mode,
        origin=arguments.origin,
        destination=arguments.destination,
        station_name=station_name_fa,
        line_name=line_name_fa,
    )


    if arguments.html_report:
        export_route_report_html(
            graph,
            result,
            arguments.origin,
            arguments.destination,
            arguments.mode,
            station_name_fa,
            line_name_fa,
            "route_report.html",
        )

    if arguments.map:
        filename = export_route_html(
            graph,
            result["path"],
            "route.html",
        )
        print("\nنقشه HTML مسیر ذخیره شد:", filename)


if __name__ == "__main__":
    main()
