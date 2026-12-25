"""Load metro stations and ordered lines from CSV files."""

import csv
from pathlib import Path

from .graph import MetroGraph


def load_metro(data_dir):
    """Read station and line CSV files and build a MetroGraph."""
    data_directory = Path(data_dir)
    stations_file = data_directory / "stations.csv"
    lines_file = data_directory / "lines.csv"

    if not stations_file.exists() or not lines_file.exists():
        raise FileNotFoundError(
            f"Expected {stations_file} and {lines_file}"
        )

    graph = MetroGraph()
    _load_stations(graph, stations_file)
    ordered_lines = _read_ordered_lines(lines_file)
    graph.from_lines(ordered_lines)

    return graph


def _load_stations(graph, stations_file):
    """Read station names and add them to the graph."""
    with stations_file.open(
        newline="",
        encoding="utf-8-sig",
    ) as stations_handle:
        reader = csv.DictReader(stations_handle)

        if not reader.fieldnames or "station" not in reader.fieldnames:
            raise ValueError("stations.csv must contain a 'station' column")

        for row in reader:
            graph.add_station(row["station"])


def _read_ordered_lines(lines_file):
    """Group line records and sort their stations by the order column.

    Grouping uses a list of records and sequential search. It does not use
    a dictionary or a hash table.
    """
    grouped_lines = []

    with lines_file.open(
        newline="",
        encoding="utf-8-sig",
    ) as lines_handle:
        reader = csv.DictReader(lines_handle)
        required_columns = {"line", "order", "station"}

        if not reader.fieldnames or not required_columns.issubset(reader.fieldnames):
            raise ValueError(
                "lines.csv must contain line,order,station columns"
            )

        for row in reader:
            line_name = row["line"].strip()
            station_name = row["station"].strip()
            station_order = int(row["order"])

            line_record = _find_line_record(grouped_lines, line_name)

            if line_record is None:
                line_record = [line_name, []]
                grouped_lines.append(line_record)

            line_record[1].append((station_order, station_name))

    ordered_lines = []

    for line_name, station_records in grouped_lines:
        station_records.sort(key=lambda record: record[0])

        station_names = []
        for _, station_name in station_records:
            station_names.append(station_name)

        ordered_lines.append((line_name, station_names))

    return ordered_lines


def _find_line_record(grouped_lines, line_name):
    """Find a line's record using sequential search."""
    for line_record in grouped_lines:
        existing_line_name = line_record[0]

        if existing_line_name == line_name:
            return line_record

    return None
