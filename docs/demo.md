# Five-minute course demo

Before class, finish the [bench checklist](#bench-checklist) on the demo laptop. Pick one operator and one presenter. Put a working checkout, dependencies and the rehearsal recording on the laptop for offline use.

| Time | Operator | Presenter |
|---|---|---|
| 0:00–0:45 | Show the board and launch with `--port COM5` using the actual port. | The ESP32 supplies inputs and feedback over USB. The laptop runs the maze and graph search. |
| 0:45–1:45 | Start with the red button, move the stick, collect a pellet, pause and resume. Use blue to cycle the search LEDs. | Point out the yellow play LED, four search LEDs and a buzzer cue. Explain that the same ghost uses the selected algorithm. |
| 1:45–3:15 | Press F1 and switch through BFS, DFS, DLS and UCS. | Explain breadth-first versus depth-first exploration. Read the BFS 2-step cost-8 route and UCS 4-step cost-4 route on the same maze. |
| 3:15–4:00 | Show a pre-opened terminal result from `python -m maze_chase --compare --depth 1`. | Explain DLS cutoff. The fixed goal needs at least two steps, so depth 1 yields no route. |
| 4:00–5:00 | Return to the game. If rehearsed, unplug USB, continue with the keyboard and reconnect. | Summarize how the ESP32 and software recover and where timing and route metrics appear. |

If hardware is unavailable, run `python -m maze_chase` and use Arrow/WASD, Space, Tab and F1. Show the hardware recording after the live comparison if available. Keep the second USB cable and known-good firmware handy if a port or cable fails.

## Bench checklist

- [ ] Use the exact commit and the same cable, board, laptop and projector intended for the demo.
- [ ] Confirm 3.3 V joystick power, common ground and the buzzer's rated supply, driver and idle polarity.
- [ ] Build the firmware, flash it and record the port. Confirm that neutral and all four directions report correctly.
- [ ] Press and hold each button. Expect one action per press. Verify that the algorithm LEDs follow BFS → DFS → DLS → UCS and yellow follows active play.
- [ ] Observe a pellet, a collision and a game-over cue. Verify the win cue and that the buzzer stops after each event.
- [ ] Unplug during play. Verify keyboard takeover and recovery on reconnect. Close the app with the board still plugged in and check that all outputs go idle within one second.
- [ ] Re-run the comparison at depth 8 and 1, then rehearse the keyboard fallback offline.
- [ ] Save the commit ID, port, hardware variants, pass/fail notes and a short recording in the relevant issues.
