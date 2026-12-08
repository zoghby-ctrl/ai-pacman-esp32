# Discussion-day demo

Bring a working local checkout and the project presentation. Run the commands below on the demo laptop before class. Keep a keyboard available for the live game.

## Five-minute run of show

| Time | What to show | What to explain |
| --- | --- | --- |
| 0:00–1:00 | Start the browser arcade, steer through a junction, and enable **Show ghost search paths**. If the ESP32 passes the bench checks, demonstrate pause and algorithm selection with its buttons. | The ESP32 sends inputs over USB. The browser runs the four ghosts’ searches. |
| 1:00–2:00 | Open the Pygame comparison with F1 or run `python -m maze_chase --compare`. | BFS uses 2 moves at cost 8. UCS uses 4 moves at cost 4. Set `--depth 1` to show where depth-limited search stops. |
| 2:00–3:45 | Run `python -m maze_chase --learn` and show the validation table and test summary. | Explain the state, action, reward, and Q-table update. Explain how grid search selects between settings and why the test starting cells stay out of selection. |
| 3:45–5:00 | Compare the trained ghost, random movement, and BFS. Show one challenge and its proposed solution. | The trained ghost matched BFS for a stationary target. A moving target needs a richer state and its own test. Demonstrate the keyboard fallback if needed. |

## Rehearsal and bench checks

- [ ] Launch both editions on the demo laptop. Verify that audio assets and the presentation are accessible offline if the classroom has limited Internet.
- [ ] Run the fixed comparison, depth-limit check, and Q-learning experiment. Compare the results with the [experiment write-up](experiment.md).
- [ ] Test the same ESP32, USB data cable, browser, and wiring planned for the demo. Confirm joystick movement and joystick click.
- [ ] Use `WATCH` to verify that GPIO25 and GPIO26 each go low on press and return high on release. Check one action per press in the game.
- [ ] Use `TEST` to verify all five LEDs and listen for a buzzer chirp. If the buzzer remains silent, use the transistor-driver check in the [arcade setup guide](../arcade/SETUP.md).
- [ ] Rehearse starting, steering, pausing, and replaying with the keyboard. Record the hardware results and commit.
- [ ] Confirm the announced discussion date and have each member prepare their own contribution for the individual questions.

## Individual discussion practice

Each member should be able to name their contribution, show where it lives, and describe how they checked it. Use the [team handoff](team.md) for workstream ownership and evidence.

- Why does BFS return fewer moves while UCS returns lower cost on the weighted fixture?
- What does the Q-table store, and how does a capture change the update?
- Why tune settings on validation starts and report results on a separate set of starts?
- What does the stationary-target experiment establish? What would a moving-target experiment need?
- How do the active-low buttons, internal pull-ups, and serial events work together?
