"""Run the interactive local web interface for the metro planner."""

import json
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from .analysis import graph_center_and_diameter, find_interchange_stations
from .presentation import line_name_fa, station_name_fa
from .routing import fewest_stations, fewest_transfers


PROJECT_ROOT = Path(__file__).resolve().parents[2]
WEB_ROOT = PROJECT_ROOT / "web"
MIME_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
}


def _network_payload(graph):
    """Build the initial data required by the browser interface."""
    stations = list(graph.stations)
    lines = []

    for line_name, line_stations in graph.line_items():
        lines.append({
            "name": line_name,
            "label": line_name_fa(line_name),
            "stations": [
                {"id": station, "label": station_name_fa(station)}
                for station in line_stations
            ],
        })

    center = graph_center_and_diameter(graph)
    if center["connected"]:
        center_payload = {
            "connected": True,
            "diameter": center["diameter"],
            "radius": center["radius"],
            "centers": [
                {"id": station, "label": station_name_fa(station)}
                for station in center["centers"]
            ],
        }
    else:
        center_payload = {
            "connected": False,
            "components": len(center.get("components", [])),
        }

    interchanges = []
    for station, station_lines in find_interchange_stations(graph).items():
        interchanges.append({
            "id": station,
            "label": station_name_fa(station),
            "lines": [line_name_fa(name) for name in station_lines],
        })

    return {
        "stations": [
            {"id": station, "label": station_name_fa(station)}
            for station in stations
        ],
        "lines": lines,
        "interchanges": interchanges,
        "center": center_payload,
    }


def _route_payload(graph, request_data):
    """Calculate a route and return a JSON-serializable result."""
    origin = request_data.get("origin")
    destination = request_data.get("destination")
    mode = request_data.get("mode", "fewest-transfers")

    if not isinstance(origin, str) or not isinstance(destination, str):
        raise ValueError("مبدأ و مقصد را انتخاب کنید.")
    if not graph.has_station(origin) or not graph.has_station(destination):
        raise ValueError("ایستگاه انتخاب‌شده در شبکه وجود ندارد.")
    if mode not in ("fewest-transfers", "fewest-stations"):
        raise ValueError("روش مسیریابی نامعتبر است.")

    if mode == "fewest-stations":
        result = fewest_stations(graph, origin, destination)
    else:
        result = fewest_transfers(graph.lines, origin, destination)

    if result is None:
        return {"found": False, "message": "مسیر معتبری پیدا نشد."}

    path = result["path"]
    route = {
        "found": True,
        "origin": {"id": origin, "label": station_name_fa(origin)},
        "destination": {
            "id": destination,
            "label": station_name_fa(destination),
        },
        "mode": mode,
        "stations": [
            {"id": station, "label": station_name_fa(station)}
            for station in path
        ],
        "station_count": len(path),
        "edge_count": max(0, len(path) - 1),
    }

    if mode == "fewest-transfers":
        transfers = result["transfers"]
        route["transfer_count"] = result["transfer_count"]
        route["lines"] = [
            {"id": name, "label": line_name_fa(name)}
            for name in result["lines"]
        ]
        route["transfers"] = [
            {"id": station, "label": station_name_fa(station)}
            for station in transfers
        ]
        route["instructions"] = _transfer_instructions(result)
    else:
        route["transfer_count"] = None
        route["lines"] = []
        route["transfers"] = []
        route["instructions"] = [
            " ← ".join(station_name_fa(station) for station in path)
        ]

    return route


def _transfer_instructions(result):
    """Create transfer instructions from the route's line segments."""
    path = result["path"]
    lines = result["lines"]
    transfers = result["transfers"]

    if not lines:
        return ["برای این مسیر خط مترویی ثبت نشده است."]
    if len(lines) == 1:
        return [
            f"از مبدأ با {line_name_fa(lines[0])} حرکت کنید؛ "
            "نیازی به تعویض خط نیست."
        ]

    instructions = [f"از مبدأ با {line_name_fa(lines[0])} حرکت کنید."]
    for index, station in enumerate(transfers):
        instructions.append(
            f"در ایستگاه {station_name_fa(station)} از "
            f"{line_name_fa(lines[index])} به "
            f"{line_name_fa(lines[index + 1])} بروید."
        )
    instructions.append(
        f"با {line_name_fa(lines[-1])} تا مقصد ادامه دهید."
    )
    return instructions


def create_handler(graph):
    """Create a request handler bound to the loaded metro graph."""

    class MetroRequestHandler(BaseHTTPRequestHandler):
        def _send_bytes(self, content, content_type, status=200):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(content)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(content)

        def _send_json(self, payload, status=200):
            content = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self._send_bytes(content, "application/json; charset=utf-8", status)

        def do_GET(self):
            request_path = urlparse(self.path).path

            if request_path == "/api/network":
                self._send_json(_network_payload(graph))
                return

            if request_path == "/":
                request_path = "/index.html"

            relative_path = request_path.lstrip("/")
            if relative_path not in ("index.html", "app.css", "app.js"):
                self._send_json({"error": "Not found"}, 404)
                return

            file_path = WEB_ROOT / relative_path
            if not file_path.is_file():
                self._send_json({"error": "Frontend file not found"}, 404)
                return

            content_type = MIME_TYPES[file_path.suffix]
            self._send_bytes(file_path.read_bytes(), content_type)

        def do_POST(self):
            if urlparse(self.path).path != "/api/route":
                self._send_json({"error": "Not found"}, 404)
                return

            try:
                content_length = int(self.headers.get("Content-Length", "0"))
                if content_length <= 0 or content_length > 10000:
                    raise ValueError("درخواست خالی یا بیش از حد بزرگ است.")
                request_data = json.loads(
                    self.rfile.read(content_length).decode("utf-8")
                )
                result = _route_payload(graph, request_data)
                self._send_json(result)
            except (ValueError, UnicodeDecodeError, json.JSONDecodeError) as error:
                self._send_json({"error": str(error)}, 400)

        def log_message(self, format_string, *args):
            """Keep HTTP request logs out of the existing CLI output."""
            return

    return MetroRequestHandler


def run_web_app(graph, host="127.0.0.1", port=8000, open_browser=True):
    """Start the interactive web app on the local machine."""
    server = ThreadingHTTPServer((host, port), create_handler(graph))
    address = f"http://{host}:{server.server_port}/"
    print(f"Interactive metro web app: {address}")
    print("Press Ctrl+C to stop the web server.")

    if open_browser:
        webbrowser.open(address)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        print("\nWeb server stopped.")
