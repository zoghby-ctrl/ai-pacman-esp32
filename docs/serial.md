# USB serial protocol v1

Use 115200 baud, 8 data bits, no parity, one stop bit, ASCII and newline-delimited frames. CRLF is accepted. All ground connections are shared on the controller.

| Direction | Example | Meaning |
|---|---|---|
| ESP32 → PC | `R,1` | Boot notice. The host resets its counter baseline. |
| ESP32 → PC | `I,1,L,12,7` | Direction and two cumulative, unsigned 32-bit press counts. Directions are N, U, R, D or L. Frames go out about every 40 ms. |
| PC → ESP32 | `S,1,2,1` | State. Values 0–3 map to BFS, DFS, DLS and UCS. The last field is 1 for playing and 0 otherwise. Sent on changes and every 250 ms. |
| PC → ESP32 | `B,1,140` | Buzzer pulse duration, 1–500 ms. The board accepts a pulse once it has received valid state. |

The first valid input frame establishes the counter baseline. Later frames count debounced press edges, so repeated input packets and holding a button do not retrigger it. The controller clears serial input after a disconnect and retries the configured port. The board clears outputs when it has not received a valid state frame for one second.

| Symptom | Check |
|---|---|
| Board missing from the port list | USB data cable, a direct USB port and the serial driver for the actual USB bridge chip |
| Upload or connection reports a busy port | Close Pygame and any serial monitor before upload. After upload, close the monitor before starting Pygame. |
| Upload hangs at connecting | Follow the board's bootloader procedure. On typical DevKit V1 boards, hold BOOT when the uploader starts connecting, then release when flashing begins. |
| App waits for ESP32 | Confirm the port, flash the v1 firmware and keep the joystick centered on reset. |
| App stays waiting after reconnect | List ports again and restart the app with the new port if it changed. |
| Joystick drifts or is reversed | Reset with the stick centered. Review the dead-zone and axis inversion constants, then reflash. |
| LED or beep output disagrees with HUD | Verify actual GPIO labels, polarity, common ground and the buzzer driver before changing the firmware. |

To inspect inputs independently, run `python -m serial.tools.miniterm COM5 115200` in the project environment and replace `COM5` with the real port. Press Ctrl+] to exit and free the port.
