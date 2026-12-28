import unittest
import tempfile
from pathlib import Path

from metro.data_structures import Stack
from metro.graph import MetroGraph
from metro.algorithms import (
    bfs, reconstruct_path, dfs_reachable, all_simple_paths_limited,
    find_cycles_undirected,
    stations_within_k,
)
from metro.routing import fewest_stations, fewest_transfers
from metro.analysis import (
    graph_center_and_diameter,
    network_after_closure,
    find_interchange_stations,
)
from metro.presentation import station_name_fa, line_name_fa
from metro.visualization import export_route_html, export_route_svg
from metro.web_frontend import export_route_report_html


class StackTests(unittest.TestCase):
    def test_stack_is_lifo(self):
        stack = Stack()
        stack.push("A")
        stack.push("B")
        stack.push("C")
        self.assertEqual(stack.pop(), "C")
        self.assertEqual(stack.pop(), "B")
        self.assertEqual(stack.pop(), "A")
        self.assertTrue(stack.is_empty())

    def test_stack_size_and_peek(self):
        stack = Stack()
        stack.push(10)
        stack.push(20)
        self.assertEqual(len(stack), 2)
        self.assertEqual(stack.peek(), 20)
        self.assertEqual(len(stack), 2)
        self.assertEqual(stack.pop(), 20)
        self.assertEqual(len(stack), 1)

    def test_stack_supports_duplicate_values(self):
        stack = Stack()
        stack.push("same")
        stack.push("same")
        self.assertEqual(stack.pop(), "same")
        self.assertEqual(stack.pop(), "same")
        self.assertTrue(stack.is_empty())

    def test_pop_empty_stack_raises(self):
        with self.assertRaises(IndexError):
            Stack().pop()

    def test_peek_empty_stack_raises(self):
        with self.assertRaises(IndexError):
            Stack().peek()


class MetroProjectTests(unittest.TestCase):
    def setUp(self):
        self.g = MetroGraph()
        self.g.from_lines({
            "Red": ["A", "B", "C"],
            "Blue": ["C", "D", "E"],
            "Green": ["E", "F"],
        })

    def test_bfs_shortest_path(self):
        parent, distance = bfs(self.g.adj, "A")
        self.assertEqual(reconstruct_path(parent, "E"), ["A", "B", "C", "D", "E"])
        self.assertEqual(distance["E"], 4)

    def test_bfs_unknown_station(self):
        parent, distance = bfs(self.g.adj, "missing")
        self.assertEqual(parent, {})
        self.assertEqual(distance, {})

    def test_bfs_blocked_station(self):
        parent, distance = bfs(self.g.adj, "A", blocked={"C"})
        self.assertNotIn("E", distance)
        self.assertNotIn("C", parent)

    def test_dfs_reachable(self):
        self.assertEqual(dfs_reachable(self.g.adj, "A"), set("ABCDEF"))

    def test_limited_simple_paths_by_station_count(self):
        paths = all_simple_paths_limited(self.g.adj, "A", "E", 5)
        self.assertTrue(paths)
        self.assertTrue(all(len(path) <= 5 for path in paths))
        self.assertTrue(all(len(path) == len(set(path)) for path in paths))

    def test_limited_paths_respects_station_bound(self):
        self.assertEqual(all_simple_paths_limited(self.g.adj, "A", "F", 5), [])
        self.assertTrue(all_simple_paths_limited(self.g.adj, "A", "F", 6))

    def test_limited_paths_one_station_limit(self):
        self.assertEqual(all_simple_paths_limited(self.g.adj, "A", "A", 1), [["A"]])
        self.assertEqual(all_simple_paths_limited(self.g.adj, "A", "B", 1), [])

    def test_limited_paths_zero_or_negative_station_limit(self):
        self.assertEqual(all_simple_paths_limited(self.g.adj, "A", "A", 0), [])
        self.assertEqual(all_simple_paths_limited(self.g.adj, "A", "F", -1), [])

    def test_stations_within_k_grouped_by_distance(self):
        groups = stations_within_k(self.g.adj, "A", 2)
        self.assertEqual(
            groups,
            [
                (0, ["A"]),
                (1, ["B"]),
                (2, ["C"]),
            ],
        )

    def test_stations_within_k_zero(self):
        self.assertEqual(
            stations_within_k(self.g.adj, "A", 0),
            [(0, ["A"])],
        )

    def test_stations_within_k_unknown_origin(self):
        self.assertEqual(stations_within_k(self.g.adj, "missing", 2), [])

    def test_stations_within_k_negative_distance(self):
        self.assertEqual(stations_within_k(self.g.adj, "A", -1), [])

    def test_stations_within_k_respects_blocked_station(self):
        groups = stations_within_k(self.g.adj, "A", 5, blocked=["C"])
        self.assertEqual(groups, [(0, ["A"]), (1, ["B"])])

    def test_fewest_stations(self):
        result = fewest_stations(self.g, "A", "F")
        self.assertEqual(result["path"], ["A", "B", "C", "D", "E", "F"])
        self.assertEqual(result["edges"], 5)
        self.assertEqual(result["stations"], 6)

    def test_fewest_transfers(self):
        result = fewest_transfers(self.g.lines, "A", "F")
        self.assertEqual(result["transfer_count"], 2)
        self.assertEqual(result["transfers"], ["C", "E"])
        self.assertEqual(result["path"], ["A", "B", "C", "D", "E", "F"])

    def test_same_line_needs_no_transfer(self):
        result = fewest_transfers(self.g.lines, "A", "B")
        self.assertEqual(result["transfer_count"], 0)
        self.assertEqual(result["path"], ["A", "B"])

    def test_unknown_station_has_no_route(self):
        self.assertIsNone(fewest_transfers(self.g.lines, "A", "missing"))

    def test_cycle_detection(self):
        cyclic = {"A": ["B", "C"], "B": ["A", "C"], "C": ["A", "B"]}
        self.assertTrue(find_cycles_undirected(cyclic))

    def test_center_and_diameter(self):
        result = graph_center_and_diameter(self.g)
        self.assertTrue(result["connected"])
        self.assertEqual(result["diameter"], 5)
        self.assertEqual(result["centers"], ["C", "D"])

    def test_disconnected_graph(self):
        graph = MetroGraph()
        graph.add_station("A")
        graph.add_station("B")
        result = graph_center_and_diameter(graph)
        self.assertFalse(result["connected"])
        self.assertIsNone(result["diameter"])

    def test_network_after_closure(self):
        result = network_after_closure(self.g, "A", "C")
        self.assertEqual(result["reachable"], {"A", "B"})
        self.assertEqual(result["unreachable"], {"D", "E", "F"})

    def test_multiple_station_closures_use_dfs_and_count_components(self):
        graph = MetroGraph()
        graph.add_edge("A", "B")
        graph.add_edge("B", "C")
        graph.add_edge("D", "E")
        graph.add_station("F")

        result = network_after_closure(graph, "A", ["B", "E"])

        self.assertEqual(result["reachable"], {"A"})
        self.assertEqual(result["unreachable"], {"C", "D", "F"})
        self.assertEqual(result["component_count"], 4)
        self.assertEqual(
            result["components"],
            [["A"], ["C"], ["D"], ["F"]],
        )
        self.assertEqual(result["blocked"], {"B", "E"})

    def test_closure_accepts_single_station_string(self):
        result = network_after_closure(self.g, "A", "C")
        self.assertEqual(result["component_count"], 2)

    def test_closure_rejects_unknown_closed_station(self):
        with self.assertRaises(ValueError):
            network_after_closure(self.g, "A", ["missing"])

    def test_closure_rejects_closed_origin(self):
        with self.assertRaises(ValueError):
            network_after_closure(self.g, "A", ["A"])

    def test_find_interchange_stations(self):
        interchanges = find_interchange_stations(self.g)
        self.assertEqual(
            interchanges.keys(),
            ["C", "E"],
        )
        self.assertEqual(interchanges.get("C").to_list(), ["Red", "Blue"])
        self.assertEqual(interchanges.get("E").to_list(), ["Blue", "Green"])

    def test_no_interchange_stations(self):
        graph = MetroGraph()
        graph.from_lines({
            "Red": ["A", "B"],
            "Blue": ["C", "D"],
        })
        self.assertEqual(len(find_interchange_stations(graph)), 0)

    def test_station_repeated_twice_on_same_line_is_not_interchange(self):
        graph = MetroGraph()
        graph.from_lines({
            "Red": ["A", "B", "A"],
        })
        self.assertEqual(len(find_interchange_stations(graph)), 0)

    def test_html_report_contains_route_steps_and_network_center(self):
        route_result = fewest_transfers(
            self.g.lines,
            "A",
            "F",
        )

        with tempfile.TemporaryDirectory() as temporary_directory:
            output_file = Path(temporary_directory) / "route_report.html"
            export_route_report_html(
                self.g,
                route_result,
                "A",
                "F",
                "fewest-transfers",
                station_name_fa,
                line_name_fa,
                output_file,
            )

            html_content = output_file.read_text(encoding="utf-8")

            self.assertIn('<html lang="fa" dir="rtl">', html_content)
            self.assertIn("مسیر با کمترین تعویض", html_content)
            self.assertIn("از ایستگاه", html_content)
            self.assertIn("قطر شبکه:", html_content)
            self.assertIn("ایستگاه مرکزی:", html_content)
            self.assertIn("font-family: Tahoma", html_content)

    def test_export_route_html_contains_route_and_svg_map(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            output_file = Path(temporary_directory) / "route.html"
            result = export_route_html(
                self.g,
                ["A", "B", "C", "D"],
                output_file,
            )

            html_content = output_file.read_text(encoding="utf-8")

            self.assertEqual(result, str(output_file))
            self.assertIn("<!DOCTYPE html>", html_content)
            self.assertIn("<svg", html_content)
            self.assertIn("Origin: <strong>A</strong>", html_content)
            self.assertIn("Destination: <strong>D</strong>", html_content)
            self.assertIn("<li>A</li>", html_content)
            self.assertIn("<li>D</li>", html_content)

    def test_export_route_svg_remains_available(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            output_file = Path(temporary_directory) / "route.svg"
            export_route_svg(self.g, ["A", "B", "C"], output_file)

            svg_content = output_file.read_text(encoding="utf-8")
            self.assertIn("<svg", svg_content)
            self.assertIn("</svg>", svg_content)

    def test_persian_labels(self):
        self.assertEqual(station_name_fa("Tajrish"), "تجریش")
        self.assertEqual(line_name_fa("Line 1"), "خط ۱")
        self.assertEqual(station_name_fa("Unknown"), "Unknown")


if __name__ == "__main__":
    unittest.main()
