import unittest

from maze_chase.__main__ import comparison
from maze_chase.maze import GAME_MAZE
from maze_chase.search import ALGORITHMS, search


class SearchTests(unittest.TestCase):
    def test_fixed_comparison(self):
        results = comparison(8)
        self.assertEqual((results["BFS"].steps, results["BFS"].cost), (2, 8))
        self.assertEqual((results["DFS"].steps, results["DFS"].cost), (4, 4))
        self.assertEqual((results["DLS"].steps, results["DLS"].cost), (4, 4))
        self.assertEqual((results["UCS"].steps, results["UCS"].cost), (4, 4))
        self.assertTrue(all(result.expanded > 0 for result in results.values()))

    def test_depth_cutoff_and_exact_boundary(self):
        cutoff = comparison(1)["DLS"]
        self.assertEqual(cutoff.path, ())
        self.assertIsNone(cutoff.cost)
        self.assertEqual(cutoff.expanded, 3)
        self.assertEqual(comparison(2)["DLS"].steps, 2)

    def test_start_equals_goal(self):
        start = (0, 0)
        for algorithm in ALGORITHMS:
            with self.subTest(algorithm=algorithm):
                result = search(algorithm, start, start, lambda cell: (), 0)
                self.assertEqual((result.path, result.steps, result.cost, result.expanded),
                                 ((start,), 0, 0, 1))

    def test_unreachable_cycle(self):
        a, b, goal = (0, 0), (1, 0), (2, 0)
        graph = {a: [(b, 1)], b: [(a, 1)]}
        for algorithm in ALGORITHMS:
            with self.subTest(algorithm=algorithm):
                result = search(algorithm, a, goal, graph.__getitem__)
                self.assertFalse(result.path)
                self.assertEqual(result.expanded, 2)

    def test_dls_can_revisit_with_depth_left(self):
        a, b, c, d, goal = [(x, 0) for x in range(5)]
        graph = {a: [(b, 1), (d, 1)], b: [(c, 1)], c: [(d, 1)], d: [(goal, 1)]}
        result = search("DLS", a, goal, graph.__getitem__, 3)
        self.assertEqual(result.path, (a, d, goal))
        self.assertEqual(result.cost, 2)

    def test_ucs_updates_cheaper_paths_already_in_frontier(self):
        a, b, c, goal = [(x, 0) for x in range(4)]
        graph = {a: [(b, 10), (c, 1)], b: [(goal, 1)], c: [(b, 1)]}
        result = search("UCS", a, goal, graph.__getitem__)
        self.assertEqual(result.path, (a, c, b, goal))
        self.assertEqual(result.cost, 3)

    def test_every_playable_pellet_is_reachable(self):
        start = GAME_MAZE.marker("P")
        for pellet in GAME_MAZE.cells(".~"):
            result = search("BFS", start, pellet, GAME_MAZE.neighbors)
            self.assertTrue(result.path, f"Unreachable pellet at {pellet}")
            self.assertEqual(result.path[0], start)
            self.assertEqual(result.path[-1], pellet)
            edge_costs = [
                dict(GAME_MAZE.neighbors(cell))[adjacent]
                for cell, adjacent in zip(result.path, result.path[1:])
            ]
            self.assertEqual(sum(edge_costs), result.cost)
