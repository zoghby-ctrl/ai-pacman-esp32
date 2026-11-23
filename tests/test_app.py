import os
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame

from maze_chase import app
from maze_chase.__main__ import comparison
from maze_chase.game import Phase


class AppTests(unittest.TestCase):
    def test_keyboard_controls_and_comparison_through_event_loop(self):
        def key(value):
            return pygame.event.Event(pygame.KEYDOWN, key=value)

        frames = [
            [key(pygame.K_SPACE), key(pygame.K_RIGHT)],
            [key(pygame.K_TAB), key(pygame.K_F1)],
            [key(pygame.K_F1), key(pygame.K_SPACE)],
            [key(pygame.K_ESCAPE)],
        ]
        states = []

        def observe(screen, fonts, game, controller, samples, comparing):
            states.append((game.phase, game.algorithm, game.score, comparing))
            original_draw(screen, fonts, game, controller, samples, comparing)

        original_draw = app.draw
        with patch("pygame.event.get", side_effect=frames), patch.object(app, "draw", side_effect=observe):
            app.run(None, 8, comparison(8))
        self.assertEqual(states, [
            (Phase.PLAYING, "BFS", 10, False),
            (Phase.PAUSED, "DFS", 10, True),
            (Phase.PLAYING, "DFS", 10, False),
        ])
