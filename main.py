import argparse
from pathlib import Path

from metro.data_loader import load_metro
from metro.algorithms import all_simple_paths_limited, dfs_reachable
from metro.routing import fewest_stations, fewest_transfers
from metro.analysis import graph_center_and_diameter, network_after_closure, cycles_report
from metro.visualization import export_route_svg


_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def fa_number(value):
    return str(value).translate(_DIGITS)


def print_network_summary(graph):
    """Print graph diameter and center using Persian labels."""
    result = graph_center_and_diameter(graph)
    if not result["connected"]:
        print("قطر شبکه: قابل محاسبه نیست (شبکه متصل نیست).")
        print("تعداد مؤلفه‌های متصل:", fa_number(len(result["components"])))
        return

    # Diameter is measured in edges; the sample report displays the number
    # of stations on a longest shortest path, hence diameter + 1.
    diameter_stations = result["diameter"] + 1 if graph.stations else 0
    centers = "، ".join(result["centers"])
    print(
        f"قطر شبکه: {fa_number(diameter_stations)} ایستگاه  |  "
        f"ایستگاه مرکزی: {centers}"
    )


def print_transfer_directions(result):
    """Print a numbered Persian guide for the fewest-transfer route."""
    route = result["path"]
    lines = result["lines"]
    transfers = result["transfers"]

    print(
        f"مسیر با کمترین تعویض: {fa_number(result['transfer_count'])} تعویض، "
        f"{fa_number(len(route))} ایستگاه"
    )

    checkpoints = [route[0]] + transfers + [route[-1]]
    step = 1

    for index, line_name in enumerate(lines):
        start = checkpoints[index]
        end = checkpoints[index + 1]

        start_pos = route.index(start)
        end_pos = len(route) - 1 - route[::-1].index(end)
        segment = route[start_pos:end_pos + 1]
        moves = max(0, len(segment) - 1)

        if index == 0:
            print(
                f"{fa_number(step)}. از ایستگاه «{start}» سوار {line_name} شوید "
                f"و پس از {fa_number(moves)} ایستگاه در «{end}» پیاده شوید."
            )
            step += 1
        else:
            print(f"{fa_number(step)}. در ایستگاه «{start}» به {line_name} بروید.")
            step += 1
            print(
                f"{fa_number(step)}. با {line_name}، {fa_number(moves)} ایستگاه بروید "
                f"و در «{end}» پیاده شوید."
            )
            step += 1


def main():
    parser = argparse.ArgumentParser(
        prog="router",
        description="سامانه مسیریابی مترو",
    )
    parser.add_argument("--data", default="data", help="پوشه فایل‌های CSV")
    parser.add_argument("--from", dest="origin", help="ایستگاه مبدأ")
    parser.add_argument("--to", dest="destination", help="ایستگاه مقصد")
    parser.add_argument(
        "--mode",
        choices=["fewest-stations", "fewest-transfers"],
        default="fewest-transfers",
    )
    parser.add_argument("--max-edges", type=int)
    parser.add_argument("--close", dest="blocked")
    parser.add_argument("--center", action="store_true")
    parser.add_argument("--cycles", action="store_true")
    parser.add_argument("--map", action="store_true")
    parser.add_argument("--reachable", action="store_true")
    parser.add_argument("--distance", type=int, default=2)
    parser.add_argument("--dfs", action="store_true")
    args = parser.parse_args()

    graph = load_metro(Path(args.data))

    if args.center:
        print_network_summary(graph)
        return

    if args.cycles:
        cycles = cycles_report(graph)
        print("تعداد چرخه‌ها:", fa_number(len(cycles)))
        for cycle in cycles:
            print(" ← ".join(cycle + [cycle[0]]))
        return

    if args.blocked and args.origin:
        report = network_after_closure(graph, args.origin, args.blocked)
        print("ایستگاه‌های قابل دسترسی:", "، ".join(sorted(report["reachable"])))
        print("ایستگاه‌های غیرقابل دسترسی:", "، ".join(sorted(report["unreachable"])))
        return

    if args.origin and args.destination and args.max_edges is not None:
        paths = all_simple_paths_limited(
            graph.adj, args.origin, args.destination, args.max_edges
        )
        print("تعداد مسیرهای ساده:", fa_number(len(paths)))
        for path in paths:
            print(" ← ".join(path))
        return

    if args.origin and args.dfs:
        print("ایستگاه‌های قابل دسترسی با DFS:")
        print("، ".join(sorted(dfs_reachable(graph.adj, args.origin))))
        return

    if not args.origin or not args.destination:
        parser.error("مبدأ و مقصد را وارد کنید یا از --center استفاده کنید.")

    if args.mode == "fewest-transfers":
        result = fewest_transfers(graph.lines, args.origin, args.destination)
    else:
        result = fewest_stations(graph, args.origin, args.destination)

    if result is None:
        print("مسیری پیدا نشد.")
        return

    print()
    if args.mode == "fewest-transfers":
        print_transfer_directions(result)
    else:
        print(
            f"مسیر با کمترین تعداد ایستگاه: "
            f"{fa_number(result['stations'])} ایستگاه"
        )
        print("مسیر: " + " ← ".join(result["path"]))
        print("تعداد حرکت‌ها:", fa_number(result["edges"]))

    print()
    print_network_summary(graph)

    if args.map:
        filename = export_route_svg(graph, result["path"], "route.svg")
        print("نقشه ذخیره شد:", filename)


if __name__ == "__main__":
    main()
