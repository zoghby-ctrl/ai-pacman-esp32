"""Game rules shared by the keyboard and controller."""

from enum import Enum

from .maze import GAME_MAZE
from .search import ALGORITHMS, SearchResult, search


class Phase(Enum):
    READY = "Ready"
    PLAYING = "Playing"
    PAUSED = "Paused"
    WON = "Won"
    LOST = "Game over"


class Game:
    def __init__(self, depth_limit: int = 8):
        self.depth_limit = depth_limit
        self.algorithm_index = 0
        self.reset()

    @property
    def algorithm(self) -> str:
        return ALGORITHMS[self.algorithm_index]

    def reset(self):
        self.phase = Phase.READY
        self.score = 0
        self.lives = 3
        self.pellets = GAME_MAZE.cells(".~")
        self._reset_positions()

    def _reset_positions(self):
        self.player = GAME_MAZE.marker("P")
        self.ghost = GAME_MAZE.marker("G")
        self.direction = "N"
        self.ticks = 0
        self.result: SearchResult | None = None

    def start_pause(self):
        if self.phase is Phase.PLAYING:
            self.phase = Phase.PAUSED
        elif self.phase in (Phase.READY, Phase.PAUSED):
            self.phase = Phase.PLAYING
        else:
            self.reset()
            self.phase = Phase.PLAYING

    def select_algorithm(self, presses: int = 1):
        if presses:
            self.algorithm_index = (self.algorithm_index + presses) % len(ALGORITHMS)
            self.result = None

    def _collision(self) -> str:
        self.lives -= 1
        if not self.lives:
            self.phase = Phase.LOST
            return "LOSS"
        self._reset_positions()
        self.phase = Phase.READY
        return "HIT"

    def tick(self, direction: str) -> str | None:
        if self.phase is not Phase.PLAYING:
            return None
        event = None
        if direction != "N" and GAME_MAZE.step(self.player, direction) != self.player:
            self.direction = direction
        self.player = GAME_MAZE.step(self.player, self.direction)
        if self.player == self.ghost:
            return self._collision()
        if self.player in self.pellets:
            self.pellets.remove(self.player)
            self.score += 10
            event = "PELLET"
            if not self.pellets:
                self.phase = Phase.WON
                return "WIN"
        self.ticks += 1
        if self.ticks % 2 == 0:
            self.result = search(
                self.algorithm, self.ghost, self.player, GAME_MAZE.neighbors, self.depth_limit
            )
            if len(self.result.path) > 1:
                self.ghost = self.result.path[1]
            # With no DLS route within the limit the ghost holds position.
            if self.player == self.ghost:
                return self._collision()
        return event
