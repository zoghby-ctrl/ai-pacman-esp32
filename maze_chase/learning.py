"""Train and evaluate a tabular Q-learning ghost on the desktop game maze."""

from dataclasses import dataclass
from itertools import product
from random import Random

from .maze import GAME_MAZE
from .search import Cell, search

SEED = 2026
TRAIN_EPISODES = 3_000
STEP_LIMIT = 60
EVAL_REPEATS = 12
DISCOUNT = 0.95
LEARNING_RATES = (0.10, 0.30, 0.60)
EXPLORATION_RATES = (0.10, 0.25, 0.50)

Graph = dict[Cell, tuple[Cell, ...]]
Policy = dict[Cell, dict[Cell, float]]


@dataclass(frozen=True)
class Score:
    captures: int
    trials: int
    mean_steps: float


def choose_move(values: dict[Cell, float], rng: Random) -> Cell:
    best = max(values.values())
    return rng.choice([move for move, value in values.items() if value == best])


def train(graph: Graph, starts: list[Cell], target: Cell, rate: float, exploration: float) -> Policy:
    rng = Random(SEED)
    policy = {cell: dict.fromkeys(moves, 0.0) for cell, moves in graph.items()}
    for _ in range(TRAIN_EPISODES):
        cell = rng.choice(starts)
        for _ in range(STEP_LIMIT):
            values = policy[cell]
            move = rng.choice(graph[cell]) if rng.random() < exploration else choose_move(values, rng)
            if move == target:
                update = 20.0
            else:
                update = -1.0 + DISCOUNT * max(policy[move].values())
            values[move] += rate * (update - values[move])
            if move == target:
                break
            cell = move
    return policy


def evaluate(graph: Graph, starts: list[Cell], target: Cell, policy: Policy | None, seed: int) -> Score:
    rng = Random(seed)
    captures = total_steps = 0
    for start in starts:
        for _ in range(EVAL_REPEATS):
            cell = start
            for steps in range(1, STEP_LIMIT + 1):
                cell = rng.choice(graph[cell]) if policy is None else choose_move(policy[cell], rng)
                if cell == target:
                    captures += 1
                    break
            total_steps += steps
    trials = len(starts) * EVAL_REPEATS
    return Score(captures, trials, total_steps / trials)


def scenario() -> tuple[Graph, Cell, list[Cell], list[Cell], list[Cell]]:
    target = GAME_MAZE.marker("P")
    graph = {
        cell: tuple(adjacent for adjacent, _ in GAME_MAZE.neighbors(cell))
        for cell in sorted(GAME_MAZE.cells(".~PG"))
    }
    starts = [cell for cell in graph if cell != target]
    Random(SEED).shuffle(starts)
    held_out = len(starts) // 5
    return graph, target, starts[2 * held_out:], starts[:held_out], starts[held_out:2 * held_out]


def shortest_path_reference(starts: list[Cell], target: Cell) -> Score:
    captures = moves = 0
    for cell in starts:
        distance = search("BFS", cell, target, GAME_MAZE.neighbors).steps
        if distance is not None and distance <= STEP_LIMIT:
            captures += 1
            moves += distance
        else:
            moves += STEP_LIMIT
    return Score(captures * EVAL_REPEATS, len(starts) * EVAL_REPEATS, moves / len(starts))


def print_experiment() -> None:
    graph, target, training, validation, test = scenario()
    print("Q-learning ghost on the desktop maze (stationary Pac-Man)")
    print(f"{len(training)} training starts, {len(validation)} validation starts, {len(test)} test starts")
    print(f"{TRAIN_EPISODES:,} episodes per candidate, {STEP_LIMIT} moves per trial, seed {SEED}")
    print(f"\n{'Rate':>6} {'Explore':>8} {'Validation captures':>22} {'Mean moves':>12}")
    best_key = (-1, float("-inf"))
    for rate, exploration in product(LEARNING_RATES, EXPLORATION_RATES):
        policy = train(graph, training, target, rate, exploration)
        score = evaluate(graph, validation, target, policy, SEED + 1)
        print(f"{rate:>6.2f} {exploration:>8.2f} {score.captures:>15}/{score.trials:<6} {score.mean_steps:>12.2f}")
        key = score.captures, -score.mean_steps
        if key > best_key:
            best_key = key
            best_rate, best_exploration, best_policy = rate, exploration, policy

    print(f"\nSelected rate {best_rate:.2f}, exploration {best_exploration:.2f}")
    print(f"{'Policy':<14} {'Test captures':>15} {'Mean moves':>12}")
    scores = {
        "Random": evaluate(graph, test, target, None, SEED + 2),
        "Q-learning": evaluate(graph, test, target, best_policy, SEED + 2),
        "BFS reference": shortest_path_reference(test, target),
    }
    for name, score in scores.items():
        print(f"{name:<14} {score.captures:>10}/{score.trials:<4} {score.mean_steps:>12.2f}")
    print("Mean moves includes failed trials at the move limit.")
