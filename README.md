# Pac-Man Search Arcade

Steer Pac-Man through the maze while four ghosts plan their routes. Each ghost has its own target and search algorithm. Enable **Show ghost search paths**, change one ghost’s algorithm, and watch how its route changes.

[Download the browser arcade](https://github.com/zoghby-ctrl/ai-pacman-esp32/releases/download/arcade-v1/Pacman_Arcade_ESP32.zip) · [ESP32 wiring and setup](arcade/SETUP.md) · [Pygame desktop guide](docs/desktop.md)

![Browser arcade showing the maze and the search algorithms for Blinky, Pinky, Inky, and Clyde](docs/images/arcade.png)

## Play the browser arcade

1. Extract the arcade ZIP and open `pacman_game/index.html` in desktop Chrome or Edge. From a Git checkout, open `arcade/pacman_game/index.html`.
2. Press **Space** to start. Steer with **WASD** or the **arrow keys**. You can queue a turn before a junction.
3. Open **Keyboard algorithm settings** to change a ghost’s search. Choose breadth-first, depth-first, depth-limited, uniform-cost, greedy best-first, or A*.

### Play with the ESP32

Upload `PacmanController/PacmanController.ino` from the ZIP using Arduino IDE. Close Serial Monitor, keep the joystick centered, and click **Connect ESP32** in the game. The setup guide includes the pin map, a local web server command, and serial tests for each input and output. [Arcade setup guide](arcade/SETUP.md)

| Controller input | Arcade action |
| --- | --- |
| Tilt joystick | Steer Pac-Man |
| Press Start (GPIO25) | Start, pause, resume, or play again after a round |
| Click joystick (GPIO32) | Select the next ghost |
| Press Algorithm (GPIO26) | Cycle the selected ghost’s search algorithm |

The yellow LED indicates active play. For the selected ghost, BFS lights red, DFS lights blue, DLS lights pink or white, and UCS lights green. Greedy and A* appear by name on screen.

## Compare search algorithms in Python

The Pygame edition runs one ghost and compares **BFS, DFS, DLS, and UCS** on a fixed weighted maze. BFS reaches the goal in two steps costing 8. UCS takes four steps costing 4. Press **F1** in the desktop game to inspect the paths, or print the comparison from the repository root with Python 3.12.

```sh
python -m maze_chase --compare
```

For the playable desktop game, install the dependencies in `requirements.txt` and run `python -m maze_chase`. For USB play, use the PlatformIO firmware under `firmware/`. Each edition has its own serial protocol. [Desktop installation and controls](docs/desktop.md) · [Desktop USB protocol](docs/serial.md)

## Train a ghost and tune its learning settings

The Q-learning experiment trains nine settings on the desktop maze, selects one on validation starts, then compares it with random movement and a BFS reference on separate test starts. Run it with Python 3.12 from the repository root.

```sh
python -m maze_chase --learn
```

With a stationary Pac-Man, the trained ghost made **300 captures in 300 trials**. Random movement made **23 captures**. The trained ghost matched the BFS reference at **15.64 mean moves per trial**. [Experiment methods and results](docs/experiment.md) · [Discussion-day demo](docs/demo.md)

## Repository guide

| Location | Contents |
| --- | --- |
| [arcade/](arcade/) | Browser game, audio, Python console game, and matching Arduino sketch |
| [maze_chase/](maze_chase/) | Pygame desktop game and weighted search comparison |
| [firmware/](firmware/) | ESP32 PlatformIO project for Pygame |
| [examples/search-fragments/](examples/search-fragments/) | Python excerpts from the console game |
| [tests/](tests/) | Desktop game, search, and controller tests |

GitHub Actions runs the desktop tests and both AI experiments and builds the PlatformIO firmware. The arcade setup guide records separate browser, Arduino, and physical controller checks. [CI workflow](.github/workflows/ci.yml) · [Arcade verification](arcade/SETUP.md#verification)
