"""Persian labels and human-readable route explanations for the CLI."""


STATIONS_FA = {
    "Tajrish": "تجریش",
    "Qeytariyeh": "قیطریه",
    "Shariati": "شریعتی",
    "Mirdamad": "میرداماد",
    "Haft-e Tir": "هفت تیر",
    "Darvazeh Dowlat": "دروازه دولت",
    "Imam Khomeini": "امام خمینی",
    "Panzdah-e Khordad": "پانزده خرداد",
    "Khayyam": "خیام",
    "Meydan-e Mohammadiyeh": "میدان محمدیه",
    "Shush": "شوش",
    "Payaneh Jonoob": "پایانه جنوب",
    "Azadi Sq.": "میدان آزادی",
    "Azadi": "میدان آزادی",
}


def station_name_fa(name):
    """Return a Persian display label, falling back to the original CSV value."""
    return STATIONS_FA.get(name, name)


def line_name_fa(name):
    """Translate the sample line labels while preserving unknown line names."""
    normalized = name.strip().lower()
    if normalized in {"line 1", "line1", "red"}:
        return "خط ۱"
    if normalized in {"line 2", "line2", "blue"}:
        return "خط ۲"
    if normalized in {"line 3", "line3", "green"}:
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
        lines = result["lines"]
        transfers = result["transfers"]
        print("روش محاسبه: کمترین تعداد تعویض خط")
        print("خطوط مورد استفاده:", " ← ".join(line_name(line) for line in lines))
        if transfers:
            print("ایستگاه(های) تعویض خط:", "، ".join(station_name(s) for s in transfers))
        else:
            print("ایستگاه تعویض خط: ندارد؛ مسیر در یک خط انجام می‌شود.")
        print("تعداد تعویض خطوط:", result["transfer_count"])
        print("تعداد ایستگاه‌های مسیر:", len(result["path"]))
        print("تعداد حرکت بین ایستگاه‌ها:", max(0, len(result["path"]) - 1))
        print("\nتوضیحات حرکت:")
        if len(lines) == 1:
            print(f"  تمام مسیر را با {line_name(lines[0])} طی کنید؛ نیازی به تعویض خط نیست.")
        else:
            print(f"  ابتدا با {line_name(lines[0])} حرکت کنید.")
            for index, transfer in enumerate(transfers):
                print(
                    f"  در ایستگاه {station_name(transfer)} از "
                    f"{line_name(lines[index])} به {line_name(lines[index + 1])} بروید."
                )
            print(f"  پس از آخرین تعویض، با {line_name(lines[-1])} به مقصد برسید.")
    else:
        print("روش محاسبه: کمترین تعداد ایستگاه/یال با الگوریتم BFS")
        print("تعداد ایستگاه‌های مسیر:", result["stations"])
        print("تعداد حرکت بین ایستگاه‌ها:", result["edges"])
        print("\nتوضیح: این حالت تعداد حرکت‌ها را کمینه می‌کند و الزاماً کمترین تعویض خط را نمی‌دهد.")

    print("=" * 54)


def print_center_fa(result, station_name):
    if not result["connected"]:
        print("شبکه مترو همبند نیست.")
        print("تعداد مؤلفه‌های همبند:", len(result.get("components", [])))
        for index, component in enumerate(result.get("components", []), 1):
            print(f"  مؤلفه {index}: " + "، ".join(station_name(s) for s in component))
        print("قطر شبکه برای کل گراف ناهمبند تعریف نشده است.")
        return

    print("تحلیل مرکز و قطر شبکه")
    print("مرکز(های) گراف:", "، ".join(station_name(s) for s in result["centers"]))
    print("شعاع گراف:", result["radius"])
    print("قطر گراف:", result["diameter"], "یال")


def print_cycles_fa(cycles, station_name):
    print("تعداد چرخه‌های شناسایی‌شده:", len(cycles))
    if not cycles:
        print("هیچ چرخه‌ای در شبکه پیدا نشد.")
        return
    for index, cycle in enumerate(cycles, 1):
        closed = cycle + [cycle[0]]
        print(f"{index}. " + " ← ".join(station_name(s) for s in closed))
