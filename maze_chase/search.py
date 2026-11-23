"""Deterministic graph search. Traversal costs must be positive integers."""

from collections import deque
from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import count
from time import perf_counter_ns
from typing import Callable, Iterable

Cell = tuple[int, int]
Neighbors = Callable[[Cell], Iterable[tuple[Cell, int]]]
ALGORITHMS = ("BFS", "DFS", "DLS", "UCS")


@dataclass(frozen=True)
class SearchResult:
    path: tuple[Cell, ...]
    expanded: int
    cost: int | None
    elapsed_ns: int

    @property
    def steps(self) -> int | None:
        return len(self.path) - 1 if self.path else None


def _path(parents: dict[Cell, Cell | None], goal: Cell) -> tuple[Cell, ...]:
    path = [goal]
    while (parent := parents[path[-1]]) is not None:
        path.append(parent)
    return tuple(reversed(path))


def search(
    algorithm: str, start: Cell, goal: Cell, neighbors: Neighbors, depth_limit: int = 8
) -> SearchResult:
    """Count every frontier node actually visited, including the goal when reached."""
    started = perf_counter_ns()
    if algorithm == "DLS":
        if depth_limit < 0:
            raise ValueError("depth limit must be nonnegative")
        path, expanded, cost = _limited(start, goal, neighbors, depth_limit)
    elif algorithm == "DFS":
        path, expanded, cost = _depth_first(start, goal, neighbors)
    elif algorithm == "BFS":
        path, expanded, cost = _breadth_first(start, goal, neighbors)
    elif algorithm == "UCS":
        path, expanded, cost = _uniform_cost(start, goal, neighbors)
    else:
        raise ValueError(f"unknown algorithm: {algorithm}")
    return SearchResult(path, expanded, cost, perf_counter_ns() - started)


def _breadth_first(start, goal, neighbors):
    queue = deque([start])
    parents = {start: None}
    costs = {start: 0}
    expanded = 0
    while queue:
        cell = queue.popleft()
        expanded += 1
        if cell == goal:
            return _path(parents, goal), expanded, costs[goal]
        for adjacent, weight in neighbors(cell):
            if adjacent not in parents:
                parents[adjacent] = cell
                costs[adjacent] = costs[cell] + weight
                queue.append(adjacent)
    return (), expanded, None


def _depth_first(start, goal, neighbors):
    if start == goal:
        return (start,), 1, 0
    parents = {start: None}
    costs = {start: 0}
    stack = [(start, iter(neighbors(start)))]
    expanded = 1
    while stack:
        cell, adjacent_cells = stack[-1]
        edge = next(adjacent_cells, None)
        if edge is None:
            stack.pop()
            continue
        adjacent, weight = edge
        if adjacent in parents:
            continue
        parents[adjacent] = cell
        costs[adjacent] = costs[cell] + weight
        expanded += 1
        if adjacent == goal:
            return _path(parents, goal), expanded, costs[goal]
        stack.append((adjacent, iter(neighbors(adjacent))))
    return (), expanded, None


def _limited(start, goal, neighbors, limit):
    # Keep a path-local cycle check so that a shorter route to a seen cell stays eligible.
    if start == goal:
        return (start,), 1, 0
    path = [start]
    on_path = {start}
    stack = [iter(neighbors(start)) if limit else iter(())]
    costs = [0]
    expanded = 1
    while stack:
        edge = next(stack[-1], None)
        if edge is None:
            stack.pop()
            on_path.remove(path.pop())
            costs.pop()
            continue
        adjacent, weight = edge
        if adjacent in on_path:
            continue
        path.append(adjacent)
        on_path.add(adjacent)
        costs.append(costs[-1] + weight)
        expanded += 1
        if adjacent == goal:
            return tuple(path), expanded, costs[-1]
        edges = neighbors(adjacent) if len(path) - 1 < limit else ()
        stack.append(iter(edges))
    return (), expanded, None


def _uniform_cost(start, goal, neighbors):
    order = count()
    heap = [(0, next(order), start)]
    parents = {start: None}
    costs = {start: 0}
    expanded = 0
    while heap:
        cost, _, cell = heappop(heap)
        if cost != costs[cell]:
            continue
        expanded += 1
        if cell == goal:
            return _path(parents, goal), expanded, cost
        for adjacent, weight in neighbors(cell):
            total = cost + weight
            if adjacent not in costs or total < costs[adjacent]:
                costs[adjacent] = total
                parents[adjacent] = cell
                heappush(heap, (total, next(order), adjacent))
    return (), expanded, None
