# AI experiment methods and results

Run these commands from the repository root with Python 3.12.

```sh
python -m maze_chase --compare
python -m maze_chase --compare --depth 1
python -m maze_chase --learn
```

## Graph search and route optimization

The comparison fixes the start, goal, and neighbor order. Moving onto the violet cell costs 7. All other moves cost 1.

| Search | Moves | Cost | Expanded nodes |
| --- | ---: | ---: | ---: |
| Breadth-first | 2 | 8 | 5 |
| Depth-first | 4 | 4 | 5 |
| Depth-limited, limit 8 | 4 | 4 | 5 |
| Uniform-cost | 4 | 4 | 5 |

Breadth-first search minimizes the number of moves. Uniform-cost search minimizes total traversal cost with positive edge weights. At depth limit 1, depth-limited search visits 3 nodes and reports no route within the limit. The browser edition also offers Greedy and A* paths on its arcade maze. [Weighted maze and costs](../maze_chase/maze.py) · [Search implementation](../maze_chase/search.py)

## Q-learning on the desktop maze

Pac-Man stays at the desktop maze’s player start. The state is the ghost’s cell and each action enters a legal neighboring cell. Ordinary moves earn −1 and a capture earns +20. The ghost updates each action value toward the immediate reward plus the best future action value, discounted by 0.95. A capture uses the reward alone. Evaluation freezes the table and the ghost chooses among its highest-value moves.

Seed 2026 splits the starting cells into 77 for training resets, 25 for validation resets, and 25 for test resets. Episodes can pass through cells in any group. This measures fresh starting conditions on a familiar map. Each setting gets 3,000 training episodes. Validation and test each repeat their 25 starts 12 times, with a limit of 60 moves per trial.

## Optimizing the learning settings

Grid search tries three learning rates (0.10, 0.30, 0.60) and three exploration rates (0.10, 0.25, 0.50). Selection maximizes validation captures first and minimizes mean moves second. Exact ties keep the first setting in grid order. The test trials run after selection.

| Validation setting | Captures | Mean moves per trial |
| --- | ---: | ---: |
| Learning rate 0.10, exploration 0.10 | 288 / 300 | 16.92 |
| Selected rate 0.10, exploration 0.25 | 300 / 300 | 15.48 |
| Each of the other seven settings | 300 / 300 | 15.48 |

## Test results and conclusion

| Policy | Captures | Capture rate | Mean moves per trial |
| --- | ---: | ---: | ---: |
| Random legal move | 23 / 300 | 7.7% | 57.01 |
| Selected Q-learning policy | 300 / 300 | 100% | 15.64 |
| BFS shortest-move reference | 300 / 300 | 100% | 15.64 |

Failures count as 60 moves in the mean. The learned policy outperformed random movement and matched the shortest-move reference for these test starts. The experiment measures a stationary target on one known maze. A moving target would require a state that includes Pac-Man’s position and a new evaluation against varied movement policies. [Learning and tuning implementation](../maze_chase/learning.py)
