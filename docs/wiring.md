# ESP32 DevKit V1 wiring

Use the GPIO **labels on your board**. Header positions and USB bridge chips can vary between DevKit V1 boards. Unplug USB when changing wires, share a ground, and check polarity before powering the controller.

## Parts

| Quantity | Part |
|---:|---|
| 1 | ESP32 DOIT DevKit V1, classic ESP32 with USB serial |
| 1 | KY-023 analog joystick |
| 2 | Momentary push buttons or 3.3 V-compatible button modules |
| 5 | LEDs in yellow, red, blue, pink or white, and green |
| 5 | 330 Ω resistors, one per LED. 220 Ω is also suitable for ordinary low-current indicator LEDs. |
| 1 | Active buzzer module with an onboard driver and documented 3.3 V-compatible signal input |
| 1 each | Breadboard, jumper wire set and USB **data** cable |

The USB cable provides power and data. Use the laptop display and a single breadboard for the demo.

## Pin map

| Peripheral | ESP32 pin | Connection |
|---|---|---|
| KY-023 supply | 3V3 | Joystick supply, sometimes marked `+5V` on the module. Power the potentiometer board from 3.3 V. |
| KY-023 ground | GND | Common ground |
| KY-023 VRx | GPIO34 | ADC1 input |
| KY-023 VRy | GPIO35 | ADC1 input |
| KY-023 SW | Unwired | Joystick push switch is unused |
| Red button | GPIO32 | Momentary switch to GND with the internal pull-up |
| Blue button | GPIO33 | Momentary switch to GND with the internal pull-up |
| Yellow LED | GPIO23 | Playing |
| Red LED | GPIO25 | BFS |
| Blue LED | GPIO26 | DFS |
| Pink or white LED | GPIO27 | DLS |
| Green LED | GPIO14 | UCS |
| Active buzzer signal | GPIO21 | Signal only, using a 3.3 V-compatible driver |
| Buzzer supply and ground | Rated supply, GND | Follow the module's ratings and pin labels |

Each LED is wired `GPIO → resistor → anode → cathode → GND`. The shorter lead or flat edge usually identifies the cathode. The corresponding algorithm LED stays on while the host is connected, and yellow lights during active play.

```text
Laptop USB ─────── ESP32 DevKit V1
                    3V3 ─────────── KY-023 supply
                    GND ───┬─────── KY-023 GND
                           ├─────── both button returns
                           ├─────── all five LED cathodes
                           └─────── buzzer driver ground
                    GPIO34 ◀─────── KY-023 VRx
                    GPIO35 ◀─────── KY-023 VRy
                    GPIO32 ◀─────── red button (to GND)
                    GPIO33 ◀─────── blue button (to GND)
           GPIO23/25/26/27/14 ───── one resistor and LED per pin
                    GPIO21 ──────── buzzer driver signal
```

**Analog input.** KY-023 axis voltage follows its supply. Use the ESP32 3V3 rail, verify the axis outputs stay between ground and 3.3 V over the full travel, and keep 5 V off every ESP32 GPIO. ADC readings may saturate near the ends. The firmware uses raw displacement and a dead zone, so full-scale ADC accuracy is unnecessary. [Espressif ESP32 datasheet](https://documentation.espressif.com/esp32_datasheet_en.html) · [Arduino ESP32 ADC reference](https://docs.espressif.com/projects/arduino-esp32/en/latest/api/adc.html)

**Button modules.** The defaults assume idle HIGH and pressed LOW. For bare buttons, wire across the two switched contacts. For a three-pin module, check the actual `S`, supply and ground labels and verify its idle and pressed voltages. Use 3.3 V for any module supply connected to this circuit. For an active-HIGH module, change the corresponding `StartActiveLevel` or `SelectActiveLevel` to `HIGH` and rebuild.

**Buzzer.** The simplest option is a three-pin active module with a built-in driver, documented 3.3 V operation, and a 3.3 V logic input. Verify its supply voltage, signal voltage, current and active polarity before wiring. Set `BuzzerActiveLevel` to `LOW` if the module is active-low. For a 5 V module, use its rated supply and a driver or level-shifting interface if its signal input is pulled up to 5 V or requires a higher trigger voltage. Use common ground and verify that the interface keeps GPIO21 within 3.3 V. For a bare two-pin buzzer, use a suitably rated logic-level transistor or MOSFET driver with the rated supply and an idle bias resistor. Use a flyback diode across an inductive buzzer load, with the cathode at the positive supply. Keep the buzzer disconnected until its compatibility is confirmed.

## First power-on

1. With USB unplugged, check ground continuity, resistor connections and the absence of shorts between power and ground.
2. Verify the joystick rail and both analog voltages before connecting VRx and VRy to the ESP32. Start with the buzzer disconnected.
3. Flash the board with the joystick centered. Use the serial monitor to verify neutral, all four axis directions and both button counters.
4. If needed, change `SwapAxes`, `InvertX`, `InvertY` or the dead-zone constants in [the firmware](../firmware/src/main.cpp), then rebuild and upload.
5. Close the monitor and start the app with the matching port. Check the five LEDs, then add the compatible buzzer with USB unplugged.
