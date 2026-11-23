"""Grid, movement rules, and a small weighted comparison fixture."""

from dataclasses import dataclass

from .search import Cell

DIRECTIONS = {"U": (0, -1), "R": (1, 0), "D": (0, 1), "L": (-1, 0)}
BOARD = (
    "###################",
    "#P...#.......#....#",
    "#.##.#.#####.#.##.#",
    "#....~...#...~....#",
    "###.#.##.#.##.#.###",
    "#...#...~~~...#...#",
    "#.#...#.....#...#.#",
    "#...#...#.#...#...#",
    "###.#.##...##.#.###",
    "#....~...#...~....#",
    "#.##.#.#####.#.##.#",
    "#....#.......#...G#",
    "###################",
)
COMPARISON_BOARD = (
    "#####",
    "#...#",
    "#G~P#",
    "#####",
)
TILE_COST = 7


@dataclass(frozen=True)
class Maze:
    rows: tuple[str, ...]

    def walkable(self, cell: Cell) -> bool:
        x, y = cell
        return 0 <= y < len(self.rows) and 0 <= x < len(self.rows[y]) and self.rows[y][x] != "#"

    def step(self, cell: Cell, direction: str) -> Cell:
        dx, dy = DIRECTIONS.get(direction, (0, 0))
        adjacent = cell[0] + dx, cell[1] + dy
        return adjacent if self.walkable(adjacent) else cell

    def neighbors(self, cell: Cell):
        for direction in DIRECTIONS:
            adjacent = self.step(cell, direction)
            if adjacent != cell:
                x, y = adjacent
                yield adjacent, TILE_COST if self.rows[y][x] == "~" else 1

    def cells(self, symbols: str):
        return {
            (x, y)
            for y, row in enumerate(self.rows)
            for x, symbol in enumerate(row)
            if symbol in symbols
        }

    def marker(self, symbol: str) -> Cell:
        (cell,) = self.cells(symbol)
        return cell


GAME_MAZE = Maze(BOARD)
COMPARISON_MAZE = Maze(COMPARISON_BOARD)
