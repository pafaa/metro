import csv
from pathlib import Path
from .graph import MetroGraph


def load_metro(data_dir):
    """Load stations.csv and lines.csv from data_dir.

    stations.csv columns: station
    lines.csv columns: line,order,station
    """
    data_dir = Path(data_dir)
    stations_file = data_dir / "stations.csv"
    lines_file = data_dir / "lines.csv"

    if not stations_file.exists() or not lines_file.exists():
        raise FileNotFoundError(
            f"Expected {stations_file} and {lines_file}"
        )

    graph = MetroGraph()

    with stations_file.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or "station" not in reader.fieldnames:
            raise ValueError("stations.csv must contain a 'station' column")
        for row in reader:
            graph.add_station(row["station"])

    grouped = {}
    with lines_file.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        required = {"line", "order", "station"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("lines.csv must contain line,order,station columns")
        for row in reader:
            line = row["line"].strip()
            station = row["station"].strip()
            order = int(row["order"])
            grouped.setdefault(line, []).append((order, station))

    ordered_lines = {}
    for line, entries in grouped.items():
        entries.sort(key=lambda item: item[0])
        ordered_lines[line] = [station for _, station in entries]

    graph.from_lines(ordered_lines)
    return graph
