# Pac-Man Search Arcade with ESP32

Extract the full ZIP. Open `PacmanController/PacmanController.ino` in Arduino IDE and `pacman_game/index.html` in desktop Chrome or Edge. Keep `esp32_serial.js` beside `index.html`. The package includes the source Python console game, audio files, and sound-generation tool. USB control is in the browser game.

## Wire the controller

Use the board’s GPIO labels and unplug USB while wiring. Join all ground connections to an ESP32 GND pin, including any separate breadboard ground rails.

| Part | ESP32 GPIO | Connection |
| --- | --- | --- |
| Joystick VRx | 34 | Power the joystick from **3V3** and GND. |
| Joystick VRy | 35 | Analog output from the same joystick. |
| Joystick SW | 32 | Pulls to GND on press. |
| Start button | 25 | Bare switch between GPIO25 and GND. |
| Algorithm button | 26 | Bare switch between GPIO26 and GND. |
| Yellow LED | 13 | GPIO through its own **220 Ω** resistor to the LED anode. Cathode to GND. |
| Red LED | 14 | Same wiring with a separate 220 Ω resistor. |
| Blue LED | 18 | Same wiring with a separate 220 Ω resistor. |
| Pink or white LED | 19 | Same wiring with a separate 220 Ω resistor. |
| Green LED | 21 | Same wiring with a separate 220 Ω resistor. |
| Buzzer control | 23 | Drives the transistor base through **1 kΩ**. |

The three switches use internal pull-ups and read low when pressed. On a four-leg push button, use one leg from each contact pair. A continuity meter should show those two legs join only when pressed. GPIO34 and GPIO35 are analog-capable inputs on the classic ESP32. [Espressif ESP32 pin reference](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-reference/peripherals/gpio.html)

### Check the buzzer driver before powering it

For a two-lead active **3.3 V** buzzer, use the NPN as a low-side switch. The sketch drives GPIO23 high for the duration of a beep.

```text
GPIO23 ── 1 kΩ ───────────────── base (B)
3V3 ───── (+) active buzzer (−) ── collector (C)
GND ──────────────────────────── emitter (E)
```

- Match the lettering and package on your transistor to its manufacturer’s pin diagram. The PN2222A and P2N2222A examples have different lead assignments. [onsemi PN2222A](https://www.onsemi.com/download/data-sheet/pdf/pn2222a-d.pdf) · [onsemi P2N2222A](https://www.onsemi.com/download/data-sheet/pdf/p2n2222a-d.pdf) · [ST 2N2222A metal can](https://www.st.com/resource/en/datasheet/2n2222a.pdf)
- Confirm the buzzer's polarity and rated current. A 1 kΩ base resistor supplies about 2–2.5 mA under typical conditions. As a conservative check, review the switch drive and the board’s 3.3 V current budget before connecting a buzzer rated above about 20 mA or with an unknown rating. An optional 10 kΩ resistor from base to emitter holds the transistor off while the ESP32 resets. [onsemi switching characteristics](https://www.onsemi.com/download/data-sheet/pdf/p2n2222a-d.pdf#page=2)
- For an electromagnetic buzzer without a built-in clamp, fit a flyback diode across the buzzer. The stripe goes to 3V3 and the other lead goes to the collector. [TI inductive-load application brief](https://www.ti.com/document-viewer/lit/html/snvaa45)
- To check the transistor on the bench, temporarily substitute a spare LED and 220 Ω resistor for the buzzer. Put the LED anode toward 3V3 and the cathode toward the collector. Send `BEEP 250` from Serial Monitor using the steps below. The test LED should flash briefly and then go dark. Unplug USB before swapping the buzzer back in.

## Upload and test on the bench

1. In Arduino IDE, install **esp32 by Espressif Systems** from **Boards Manager** if needed. Connect the board with a USB data cable. Under **Tools > Board**, select **DOIT ESP32 DEVKIT V1**, or **ESP32 Dev Module** for a generic classic ESP32 DevKit. Choose the board’s COM port under **Tools > Port**, then click **Upload** with the joystick centered. The sketch needs no extra libraries.
2. Keep the joystick centered and the buttons released while the board resets after upload. Open **Serial Monitor** at **115200 baud**, and choose **Newline** or **Both NL & CR**. Send `HELLO`. Expect `PACMAN 1`. Send `CAL` with the stick centered. Expect `CENTER` followed by two numbers.
3. Tilt the joystick up, down, left, and right. Each tilt should print one corresponding `MOVE` line. Hold a tilt to check that it sends only one line, and let the stick return to center to rearm it. If the directions are reversed or the axes are swapped, adjust `INVERT_X`, `INVERT_Y`, or `SWAP_AXES` near the top of the sketch. Upload again and repeat the check.
4. Press and hold each switch. Expect one `START` for GPIO25, `ALGO` for GPIO26, and `SELECT` for the joystick click on GPIO32. Release and press again to check that each switch rearms.
5. Send `TEST`. Yellow, red, blue, pink/white, and green should light one at a time for about half a second each. The 3.3 V buzzer should then chirp once for about 180 ms, followed by `TEST DONE` in Serial Monitor. `OFF` stops the test and turns the outputs off immediately.

### Read the input pins

If several parts seem unresponsive, disconnect the browser and send `HELLO` in Serial Monitor first. A reply of `PACMAN 1` confirms the port and sketch. Send `WATCH` to read all inputs four times a second. Released switches should show `START25=1 ALGO26=1 SW32=1`. Hold one switch at a time and look for its value to change to 0. Moving the joystick should change X34 and Y35 along their respective axes. Send `OFF` to end the readings.

If all three switches stay at 1, check continuity from the ESP32 GND pin to the switch ground contacts with USB unplugged, including across any split breadboard rail. A switch stuck at 0 while released can indicate that both wires use the same contact pair.

## Play with the controller

1. Close Serial Monitor. In desktop Chrome or Edge, open the extracted `pacman_game/index.html`, click **Connect ESP32**, and select the board’s port. The page should show **Controller connected.** If the browser restricts serial access for local files, run the command below from the extracted folder and open [the local game](http://127.0.0.1:8000/) in that browser. [Chrome Web Serial documentation](https://developer.chrome.com/docs/capabilities/serial/)

   ```powershell
   py -m http.server 8000 --bind 127.0.0.1 --directory pacman_game
   ```

2. On a fresh game, press **Start**. The yellow LED should come on and the player should move right automatically, collecting dots for 10 points each. Tilt the stick toward a side corridor before reaching it to queue the turn. Rolling straight from one direction into another also works with the updated sketch.
3. Press **Start** again. The yellow LED should go off and turns should stop. Press **Start** to resume. After a win, loss, or Quit, **Start** begins a new round.
4. Blinky is the first selected ghost. Press the **Algorithm** button repeatedly. The setting cycles through BFS (red), DFS (blue), DLS (pink/white), UCS (green), Greedy, and A*. The page shows Greedy and A* by name and their four algorithm LEDs stay off. Clicking the joystick selects the next ghost in the order Blinky, Pinky, Inky, Clyde. The selected ghost and algorithm appear beside the connection status.
5. Test **Disconnect ESP32**. The LEDs should go off and an active round should pause. Press Space to resume keyboard play. With a dropped connection the firmware clears the LEDs after five seconds. The **Sound effects** checkbox also controls the physical buzzer during the game.

## USB serial protocol

The supplied HTML originally used WASD, arrows, and screen buttons. The supplied Python console used typed WASD. The sketch and browser addition use the following ASCII messages at **115200 baud, 8N1**, one per line. Both `LF` and `CRLF` are accepted.

| Direction | Message | Meaning |
| --- | --- | --- |
| Browser → ESP32 | `HELLO` | Request controller identification. |
| ESP32 → browser | `PACMAN 1` | Identification message, also sent at boot. |
| ESP32 → browser | `MOVE UP`, `MOVE DOWN`, `MOVE LEFT`, `MOVE RIGHT` | Set the next direction for continuous movement. |
| ESP32 → browser | `START`, `ALGO`, `SELECT` | One event per switch press. |
| Browser → ESP32 | `LED 0` through `LED 31` | Decimal mask. Yellow 1, red 2, blue 4, pink/white 8, green 16. The browser refreshes it while connected. |
| Browser → ESP32 | `BEEP 0` through `BEEP 250` | Buzzer pulse in milliseconds. Zero stops a pulse. |
| Browser or Serial Monitor → ESP32 | `OFF` | Turn off all outputs. |
| Serial Monitor → ESP32 | `CAL`, `TEST` | Recenter the joystick or run the standalone output test. |
| Serial Monitor → ESP32 | `WATCH` | Print raw switch levels and both joystick readings every 250 ms. Send `OFF` to finish. |

## Verification

The sketch compiled for both **DOIT ESP32 DEVKIT V1** and **ESP32 Dev Module** with Arduino-ESP32 2.0.17. The game loaded from the extracted HTML in desktop Chrome and Edge. The sketch and browser passed a simulated USB test for all controller inputs, LED and buzzer commands, pause, game over, disconnect, and reconnect.

During a later USB bench test the ESP32 responded to serial commands, and all five LEDs were observed lighting individually. The buzzer test command completed, but no chirp was heard. Earlier input readings stayed high on GPIO25 and GPIO26. Use the WATCH test above to confirm both buttons after rewiring.
