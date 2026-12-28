"""Persian labels and human-readable route explanations for the CLI."""


STATIONS_FA = [
    ("Tajrish", "تجریش"),
    ("Qeytariyeh", "قیطریه"),
    ("Shariati", "شریعتی"),
    ("Mirdamad", "میرداماد"),
    ("Haft-e Tir", "هفت تیر"),
    ("Darvazeh Dowlat", "دروازه دولت"),
    ("Imam Khomeini", "امام خمینی"),
    ("Panzdah-e Khordad", "پانزده خرداد"),
    ("Khayyam", "خیام"),
    ("Meydan-e Mohammadiyeh", "میدان محمدیه"),
    ("Shush", "شوش"),
    ("Payaneh Jonoob", "پایانه جنوب"),
    ("Azadi Sq.", "میدان آزادی"),
    ("Azadi", "میدان آزادی"),
]


def station_name_fa(name):
    """Return a Persian label, or the original value when no label exists."""
    for english_name, persian_name in STATIONS_FA:
        if english_name == name:
            return persian_name

    return name


def line_name_fa(name):
    """Translate sample line labels and preserve unknown line names."""
    normalized_name = name.strip().lower()

    if normalized_name in ("line 1", "line1", "red"):
        return "خط ۱"

    if normalized_name in ("line 2", "line2", "blue"):
        return "خط ۲"

    if normalized_name in ("line 3", "line3", "green"):
        return "خط ۳"

    return name


def print_route_fa(result, mode, origin, destination, station_name, line_name):
    print("=" * 54)
    print("                 راهنمای مسیر مترو")
    print("=" * 54)
    print("مبدأ:", station_name(origin))
    print("مقصد:", station_name(destination))
    print("\nمسیر پیشنهادی:")

    for index, station in enumerate(result["path"], 1):
        print(f"  {index:>2}. {station_name(station)}")

    print("\nخلاصه مسیر:")

    if mode == "fewest-transfers":
        _print_transfer_route(result, station_name, line_name)
    else:
        _print_station_route(result)

    print("=" * 54)


def _print_transfer_route(result, station_name, line_name):
    """Print details for a route optimized for fewer line changes."""
    lines = result["lines"]
    transfers = result["transfers"]

    print("روش محاسبه: کمترین تعداد تعویض خط")
    translated_lines = [line_name(line) for line in lines]
    print("خطوط مورد استفاده:", " ← ".join(translated_lines))

    if transfers:
        translated_transfers = [
            station_name(station) for station in transfers
        ]
        print("ایستگاه(های) تعویض خط:", "، ".join(translated_transfers))
    else:
        print("ایستگاه تعویض خط: ندارد؛ مسیر در یک خط انجام می‌شود.")

    print("تعداد تعویض خطوط:", result["transfer_count"])
    print("تعداد ایستگاه‌های مسیر:", len(result["path"]))
    print("تعداد حرکت بین ایستگاه‌ها:", max(0, len(result["path"]) - 1))
    print("\nتوضیحات حرکت:")

    if len(lines) == 1:
        print(
            f"  تمام مسیر را با {line_name(lines[0])} طی کنید؛ "
            "نیازی به تعویض خط نیست."
        )
        return

    print(f"  ابتدا با {line_name(lines[0])} حرکت کنید.")

    for index, transfer_station in enumerate(transfers):
        current_line = line_name(lines[index])
        next_line = line_name(lines[index + 1])
        translated_station = station_name(transfer_station)

        print(
            f"  در ایستگاه {translated_station} از "
            f"{current_line} به {next_line} بروید."
        )

    print(
        f"  پس از آخرین تعویض، با {line_name(lines[-1])} "
        "به مقصد برسید."
    )


def _print_station_route(result):
    """Print details for a route optimized for fewer station connections."""
    print("روش محاسبه: کمترین تعداد ایستگاه/یال با الگوریتم BFS")
    print("تعداد ایستگاه‌های مسیر:", result["stations"])
    print("تعداد حرکت بین ایستگاه‌ها:", result["edges"])
    print(
        "\nتوضیح: این حالت تعداد حرکت‌ها را کمینه می‌کند و "
        "الزاماً کمترین تعویض خط را نمی‌دهد."
    )


def print_center_fa(result, station_name):
    """Print graph center and diameter information in Persian."""
    if not result["connected"]:
        print("شبکه مترو همبند نیست.")
        components = result.get("components", [])
        print("تعداد مؤلفه‌های همبند:", len(components))

        for index, component in enumerate(components, 1):
            translated_stations = [
                station_name(station) for station in component
            ]
            print(f"  مؤلفه {index}: " + "، ".join(translated_stations))

        print("قطر شبکه برای کل گراف ناهمبند تعریف نشده است.")
        return

    translated_centers = [
        station_name(station) for station in result["centers"]
    ]

    print("تحلیل مرکز و قطر شبکه")
    print("مرکز(های) گراف:", "، ".join(translated_centers))
    print("شعاع گراف:", result["radius"])
    print("قطر گراف:", result["diameter"], "یال")


def print_cycles_fa(cycles, station_name):
    """Print the cycles detected in the station graph."""
    print("تعداد چرخه‌های شناسایی‌شده:", len(cycles))

    if not cycles:
        print("هیچ چرخه‌ای در شبکه پیدا نشد.")
        return

    for index, cycle in enumerate(cycles, 1):
        closed_cycle = cycle + [cycle[0]]
        translated_stations = [
            station_name(station) for station in closed_cycle
        ]
        print(f"{index}. " + " ← ".join(translated_stations))



def print_stations_within_k_fa(groups, start, maximum_distance, station_name):
    """Print stations reachable within k edges, grouped by distance."""
    print("ایستگاه‌های قابل دسترسی از مبدأ:", station_name(start))
    print("حداکثر فاصله:", maximum_distance, "یال")

    if not groups:
        print("هیچ ایستگاه قابل دسترسی‌ای پیدا نشد.")
        return

    print("\nایستگاه‌ها بر اساس فاصله:")

    for distance, stations in groups:
        translated_stations = [
            station_name(station) for station in stations
        ]
        print(
            f"  فاصله {distance}: "
            + "، ".join(translated_stations)
        )



def print_closure_report_fa(result, origin, station_name):
    """Print reachability and connected components after station closures."""
    blocked_stations = sorted(result["blocked"])
    translated_blocked = [
        station_name(station) for station in blocked_stations
    ]

    print("گزارش بستن موقت ایستگاه‌ها")
    print("ایستگاه‌های بسته‌شده:", "، ".join(translated_blocked))
    print("مبدأ بررسی:", station_name(origin))
    print("تعداد مؤلفه‌های همبند پس از بستن ایستگاه‌ها:",
          result["component_count"])

    print("\nمؤلفه‌های همبند:")
    for index, component in enumerate(result["components"], 1):
        translated_component = [
            station_name(station) for station in component
        ]
        print(f"  مؤلفه {index}: " + "، ".join(translated_component))

    reachable_stations = sorted(result["reachable"])
    translated_reachable = [
        station_name(station) for station in reachable_stations
    ]
    print("\nقابل دسترسی از مبدأ:")
    print("  " + ("، ".join(translated_reachable) or "هیچ‌کدام"))

    unreachable_stations = sorted(result["unreachable"])
    translated_unreachable = [
        station_name(station) for station in unreachable_stations
    ]
    print("\nغیرقابل دسترسی از مبدأ:")
    print("  " + ("، ".join(translated_unreachable) or "هیچ‌کدام"))



def print_interchange_stations_fa(interchanges, station_name, line_name):
    """Print each interchange station with all of its metro lines."""
    print("فهرست ایستگاه‌های تعویض خط")

    if len(interchanges) == 0:
        print("هیچ ایستگاه تعویض خطی پیدا نشد.")
        return

    for station, lines in interchanges.items():
        translated_lines = [
            line_name(line) for line in lines
        ]
        print(f"  {station_name(station)}: " + "، ".join(translated_lines))

    print("تعداد ایستگاه‌های تعویض خط:", len(interchanges))
