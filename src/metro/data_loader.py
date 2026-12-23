import csv
from pathlib import Path
from .graph import MetroGraph

def load_metro(data_dir):
    data_dir = Path(data_dir)
    stations_file, lines_file = data_dir / "stations.csv", data_dir / "lines.csv"
    if not stations_file.exists() or not lines_file.exists():
        raise FileNotFoundError(f"Expected {stations_file} and {lines_file}")
    graph = MetroGraph()
    with stations_file.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames or "station" not in reader.fieldnames:
            raise ValueError("stations.csv must contain a 'station' column")
        for row in reader: graph.add_station(row["station"])
    # Group lines in a sequential list of records, not a dictionary/hash table.
    grouped = []
    with lines_file.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        required = {"line", "order", "station"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("lines.csv must contain line,order,station columns")
        for row in reader:
            name, station, order = row["line"].strip(), row["station"].strip(), int(row["order"])
            record = next((item for item in grouped if item[0] == name), None)
            if record is None:
                record = [name, []]
                grouped.append(record)
            record[1].append((order, station))
    ordered_lines = []
    for name, entries in grouped:
        entries.sort(key=lambda item: item[0])
        ordered_lines.append((name, [station for _, station in entries]))
    graph.from_lines(ordered_lines)
    return graph
