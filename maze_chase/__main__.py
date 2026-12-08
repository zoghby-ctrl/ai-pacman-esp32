"""Play the Pygame game or run the search and learning experiments."""

import argparse
import os

from .maze import COMPARISON_MAZE
from .search import ALGORITHMS, search


def comparison(depth_limit):
    return {
        algorithm: search(
            algorithm, COMPARISON_MAZE.marker("G"), COMPARISON_MAZE.marker("P"),
            COMPARISON_MAZE.neighbors, depth_limit,
        )
        for algorithm in ALGORITHMS
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", help="ESP32 port, for example COM5 or /dev/ttyUSB0")
    parser.add_argument("--depth", type=int, choices=range(17), default=8, metavar="0–16",
                        help="DLS depth limit (default 8)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--compare", action="store_true", help="print the fixed comparison and exit")
    mode.add_argument("--learn", action="store_true", help="train and benchmark a Q-learning ghost")
    options = parser.parse_args()
    if options.learn:
        from .learning import print_experiment
        print_experiment()
        return
    if options.compare:
        print(f"Same start and goal for all searches. DLS depth limit {options.depth}.")
        print(f"{'AI':<5}{'Expanded':>10}{'Steps':>8}{'Cost':>8}{'Time (us)':>12}")
        for name, result in comparison(options.depth).items():
            steps = result.steps if result.steps is not None else "-"
            cost = result.cost if result.cost is not None else "-"
            print(f"{name:<5}{result.expanded:>10}{steps:>8}{cost:>8}{result.elapsed_ns / 1e3:>12.1f}")
        return
    os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
    from .app import run
    run(options.port, options.depth, comparison(options.depth))


if __name__ == "__main__":
    main()
