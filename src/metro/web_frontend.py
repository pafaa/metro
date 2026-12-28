"""Generate a separate HTML/CSS route report without changing CLI output."""

from html import escape
from pathlib import Path

from .analysis import graph_center_and_diameter


def _route_steps(result, mode, station_name, line_name):
    """Build Persian route instructions as HTML list items."""
    path = result["path"]
    steps = []

    if mode == "fewest-transfers":
        lines = result["lines"]
        transfers = result["transfers"]
        checkpoints = [path[0]]
        checkpoints.extend(transfers)
        checkpoints.append(path[-1])

        for index, current_line in enumerate(lines):
            start_station = checkpoints[index]
            end_station = checkpoints[index + 1]
            start_index = path.index(start_station)
            end_index = path.index(end_station, start_index)
            travelled_stations = end_index - start_index

            if index < len(transfers):
                instruction = (
                    f"از ایستگاه «{station_name(start_station)}» "
                    f"سوار {line_name(current_line)} شوید و پس از "
                    f"{travelled_stations} ایستگاه در "
                    f"«{station_name(end_station)}» پیاده شوید."
                )
            else:
                instruction = (
                    f"از ایستگاه «{station_name(start_station)}» با "
                    f"{line_name(current_line)} حرکت کنید و پس از "
                    f"{travelled_stations} ایستگاه به مقصد "
                    f"«{station_name(end_station)}» برسید."
                )

            steps.append(instruction)
    else:
        translated_stations = [station_name(station) for station in path]
        steps.append(
            "مسیر با کمترین تعداد حرکت بین ایستگاه‌ها: "
            + " ← ".join(translated_stations)
        )

    return steps


def _center_summary(graph, station_name):
    """Return Persian graph diameter and center information."""
    result = graph_center_and_diameter(graph)

    if not result["connected"]:
        component_count = len(result.get("components", []))
        return (
            "شبکه همبند نیست؛ قطر کلی برای این گراف تعریف نشده است. "
            f"تعداد مؤلفه‌های همبند: {component_count}"
        )

    centers = "، ".join(
        station_name(station) for station in result["centers"]
    )
    return (
        f"قطر شبکه: {result['diameter']} "
        f"&nbsp; | &nbsp; ایستگاه مرکزی: {centers}"
    )


def export_route_report_html(
    graph,
    result,
    origin,
    destination,
    mode,
    station_name,
    line_name,
    output_file="route_report.html",
):
    """Write a Persian HTML report with route instructions and graph center."""
    if not result or not result.get("path"):
        raise ValueError("A valid route result is required.")

    project_root = Path(__file__).resolve().parents[2]
    css_path = project_root / "web" / "report.css"

    if not css_path.exists():
        raise FileNotFoundError(
            f"HTML report stylesheet was not found: {css_path}"
        )

    css_content = css_path.read_text(encoding="utf-8")
    command_mode = (
        "fewest-transfers"
        if mode == "fewest-transfers"
        else "fewest-stations"
    )
    command = (
        f'router --from "{origin}" --to "{destination}" '
        f"--mode {command_mode}"
    )

    route_steps = _route_steps(result, mode, station_name, line_name)
    steps_html = "\\n".join(
        f"<li>{escape(step)}</li>" for step in route_steps
    )
    center_html = _center_summary(graph, station_name)
    origin_name = escape(station_name(origin))
    destination_name = escape(station_name(destination))
    transfer_count = result.get("transfer_count", 0)
    station_count = len(result["path"])

    if mode == "fewest-transfers":
        route_title = "مسیر با کمترین تعویض"
        metric_label = "تعداد تعویض خطوط"
        metric_value = transfer_count
    else:
        route_title = "مسیر با کمترین ایستگاه"
        metric_label = "تعداد ایستگاه‌ها"
        metric_value = station_count

    html_document = f\'''<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>گزارش مسیر مترو</title>
    <style>
{css_content}
    </style>
</head>
<body>
    <main class="page">
        <h1>گزارش مسیر مترو</h1>
        <p class="subtitle">راهنمای مسیر و مشخصات شبکه مترو</p>

        <section class="panel">
            <div class="terminal">
                <p class="command">$ {escape(command)}</p>
            </div>

            <h2 class="route-heading">{route_title}: {metric_value}، {station_count} ایستگاه</h2>
            <ol class="route-steps">
                {steps_html}
            </ol>

            <div class="metrics">
                <div class="metric">
                    <span>مبدأ</span>
                    <strong>{origin_name}</strong>
                </div>
                <div class="metric">
                    <span>مقصد</span>
                    <strong>{destination_name}</strong>
                </div>
                <div class="metric">
                    <span>{escape(metric_label)}</span>
                    <strong>{metric_value}</strong>
                </div>
                <div class="metric">
                    <span>تعداد کل ایستگاه‌های مسیر</span>
                    <strong>{station_count}</strong>
                </div>
            </div>
        </section>

        <section class="panel">
            <p class="center-line">
                {center_html}
            </p>
        </section>

        <p class="footer">گزارش به‌صورت خودکار توسط پروژه مسیریاب مترو ساخته شده است.</p>
    </main>
</body>
</html>
\'''

    output_path = Path(output_file)
    output_path.write_text(html_document, encoding="utf-8")
    return str(output_path)
