import unittest

from metro.graph import MetroGraph
from metro.algorithms import bfs, reconstruct_path, all_simple_paths_limited, find_cycles_undirected
from metro.routing import fewest_transfers
from metro.analysis import graph_center_and_diameter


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

    def test_limited_simple_paths(self):
        paths = all_simple_paths_limited(self.g.adj, "A", "E", 4)
        self.assertTrue(paths)
        self.assertTrue(all(len(p) - 1 <= 4 for p in paths))
        self.assertTrue(all(len(p) == len(set(p)) for p in paths))

    def test_fewest_transfers(self):
        result = fewest_transfers(self.g.lines, "A", "F")
        self.assertEqual(result["transfer_count"], 2)
        self.assertEqual(result["transfers"], ["C", "E"])

    def test_cycle_detection(self):
        cyclic = {"A": ["B", "C"], "B": ["A", "C"], "C": ["A", "B"]}
        self.assertTrue(find_cycles_undirected(cyclic))

    def test_center(self):
        result = graph_center_and_diameter(self.g)
        self.assertTrue(result["connected"])
        self.assertEqual(result["diameter"], 5)


if __name__ == "__main__":
    unittest.main()
