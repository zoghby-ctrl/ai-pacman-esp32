# AI Pac-Man Using ESP32

A university maze-chase project with an original maze and geometric artwork. A laptop runs Pygame and the ghost's search. An ESP32 DevKit V1 reads a joystick and two buttons over USB serial and shows game feedback on five LEDs and an active buzzer.

## Play the browser arcade with the ESP32

[Download the complete arcade ZIP](Pacman_Arcade_ESP32.zip?raw=1) and extract it. In Arduino IDE, upload the included [controller sketch](arcade/PacmanController/PacmanController.ino). Close Serial Monitor, open `pacman_game/index.html` from the extracted ZIP in desktop Chrome or Edge, and click **Connect ESP32**.

Press the GPIO25 button to start, pause, or resume. Click the joystick to select a ghost, then press the GPIO26 button to cycle that ghost's algorithm. The browser game and the Pygame version below each use their own controller firmware. [Arcade wiring and test guide](arcade/SETUP.md)

## Start on a laptop

Use Python 3.12. Run these commands from the repository folder in PowerShell.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m maze_chase
```

On macOS or Linux, create the environment with `python3.12 -m venv .venv` and use `.venv/bin/python` in place of the Windows executable in the commands below.

| Action | Keyboard | Controller |
|---|---|---|
| Move or turn | Arrow keys or WASD | KY-023 joystick |
| Start, pause, resume, or play again | Space | Red button |
| Cycle BFS, DFS, DLS, UCS | Tab | Blue button |
| Open or close the fixed comparison | F1 | |
| Exit | Esc | |

Collect pellets and avoid the ghost. The player keeps moving in the last valid direction until a wall or a turn. A collision uses one life and returns to Ready. Collect all pellets to win. Entering the comparison pauses an active game. Space or the red button resumes the game after you leave the comparison.

The ghost uses the selected algorithm, replans every second game tick and advances one edge when a route exists. DLS holds the ghost in place when it cannot reach the player within the limit. The violet tiles cost 7 to enter. Other moves cost 1. The HUD reports nodes visited, path steps, total cost and search time for the last search.

## Compare the searches

Press **F1** to run through the fixed maze with one start, one goal and one neighbor order (up, right, down, left). Select each algorithm to see its path and measurements. The terminal view prints the same comparison.

```powershell
.\.venv\Scripts\python.exe -m maze_chase --compare
.\.venv\Scripts\python.exe -m maze_chase --compare --depth 1
```

| Search | What to observe |
|---|---|
| BFS | Fewest moves. The fixed maze yields 2 steps at cost 8. |
| DFS | Follows the first available branch to depth before backtracking. The fixed maze yields 4 steps at cost 4 with this neighbor order. |
| DLS | Explores within a maximum edge depth. At limit 1, the goal is out of reach. The default is 8. |
| UCS | Lowest total cost for positive weights. The fixed maze yields 4 steps at cost 4. |

Expanded counts visits, including the goal when reached. DLS may count a cell more than once through different branches. The displayed times measure individual searches and vary between runs.

## Connect the ESP32

Read the [wiring guide](docs/wiring.md) before plugging in the assembled board. Power the KY-023 from **3.3 V** and confirm that the buzzer's driver accepts a 3.3 V control signal.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-firmware.txt
.\.venv\Scripts\python.exe -m platformio run -d firmware
.\.venv\Scripts\python.exe -m serial.tools.list_ports -v
.\.venv\Scripts\python.exe -m platformio run -d firmware -t upload --upload-port COM5
.\.venv\Scripts\python.exe -m maze_chase --port COM5
```

Replace `COM5` with the detected port. On Linux it is commonly `/dev/ttyUSB0` and on macOS it may start with `/dev/cu.`. Close any serial monitor before launching the game. Keep the joystick centered while connecting or resetting the board so that startup calibration captures its idle position.

The app shows **ESP32 connected** after receiving valid input frames. If USB disconnects, the keyboard remains available and the app retries the same port. Restart with the new port argument if the OS assigns a different port. See the [protocol and troubleshooting notes](docs/serial.md).

## Verify and hand off

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m platformio run -d firmware
```

The [GitHub Actions workflow](.github/workflows/ci.yml) runs desktop tests and builds the firmware. A physical flash and controller test are tracked in the [team handoff](docs/team.md).

- [Private GitHub team board](https://github.com/users/zoghby-ctrl/projects/4/views/1)
- [Ten workstreams and milestone gates](docs/team.md)
- [Five-minute demo and bench checklist](docs/demo.md)
