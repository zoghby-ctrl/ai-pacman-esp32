import unittest

from maze_chase.game import Game, Phase
from maze_chase.maze import GAME_MAZE


class GameTests(unittest.TestCase):
    def test_move_collect_pause_and_resume(self):
        game = Game()
        self.assertIsNone(game.tick("R"))
        game.start_pause()
        self.assertEqual(game.tick("R"), "PELLET")
        self.assertEqual(game.player, (2, 1))
        self.assertEqual(game.score, 10)
        game.start_pause()
        self.assertIs(game.phase, Phase.PAUSED)
        self.assertIsNone(game.tick("D"))
        self.assertEqual(game.player, (2, 1))
        game.start_pause()
        game.tick("N")
        self.assertEqual(game.player, (3, 1))

    def test_algorithm_selection_wraps(self):
        game = Game()
        for expected in ["DFS", "DLS", "UCS", "BFS"]:
            game.select_algorithm()
            self.assertEqual(game.algorithm, expected)

    def test_entering_ghost_uses_life_and_replay_resets(self):
        game = Game()
        spawn = game.player
        for expected in ("HIT", "HIT", "LOSS"):
            game.start_pause()
            game.ghost = (2, 1)
            self.assertEqual(game.tick("R"), expected)
        self.assertIs(game.phase, Phase.LOST)
        game.start_pause()
        self.assertEqual(game.lives, 3)
        self.assertEqual(game.player, spawn)
        self.assertIs(game.phase, Phase.PLAYING)

    def test_ghost_entering_player_uses_life(self):
        game = Game()
        game.start_pause()
        game.ghost = (2, 1)
        game.tick("N")
        self.assertEqual(game.tick("N"), "HIT")
        self.assertEqual(game.lives, 2)
        self.assertIs(game.phase, Phase.READY)

    def test_collecting_final_pellet_wins(self):
        game = Game()
        game.pellets = {(2, 1)}
        game.start_pause()
        self.assertEqual(game.tick("R"), "WIN")
        self.assertIs(game.phase, Phase.WON)

    def test_dls_with_no_path_leaves_ghost_in_place(self):
        game = Game(0)
        game.select_algorithm(2)
        game.start_pause()
        game.tick("N")
        game.tick("N")
        self.assertEqual(game.ghost, GAME_MAZE.marker("G"))
        self.assertEqual(game.result.path, ())
