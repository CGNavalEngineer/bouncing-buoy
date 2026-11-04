# BBD2 servo bench test

Sketch: `bbd2_bench.ino` (work Claude, 2026-11-04). Arduino needs it in a folder named `bbd2_bench/`.

Purpose: before printing the base or writing the 6-leg firmware, prove on the bench that:

- all six QT Py pins drive an MG92B;
- you know the pulse width for centre, ±45° and ±90°;
- you know which way each servo turns for a longer pulse;
- six servos moving together don't brown out the board.

## Setup

1. Arduino IDE settings:
   - Board package: **esp32** by Espressif.
   - Board: **Adafruit QT Py ESP32-S3 No PSRAM**.
   - USB CDC On Boot: **Enabled**.
   - Library: **ESP32Servo** by Kevin Harrington.
2. Wiring (full diagram, connection table, build steps and checks: **`BBD2_BENCH_WIRING.html`**, open it in a browser):
   - Servo power comes from the 5 V 10 A supply through the perfboard rails, with the 2200 µF and 1000 µF capacitors across the rails.
   - QT Py GND goes to the rail GND.
   - The QT Py itself runs from USB. **Never connect the +5 V rail to the QT Py.**

| Servo | QT Py pin | Leg azimuth | Side |
|---|---|---|---|
| 1 | A0 | 70° | +1 |
| 2 | A1 | 110° | −1 (mirrored) |
| 3 | A2 | 190° | +1 |
| 4 | A3 | 230° | −1 (mirrored) |
| 5 | TX | 310° | +1 |
| 6 | RX | 350° | −1 (mirrored) |

Keep this mapping. The real firmware will use it, and the leg order matches `bbd2_assembly.json`.

3. Serial Monitor: 115200 baud, line ending "Newline". Type `?` for the command list.

## Steps

1. **One at a time:** `s 1`, then `c`, then `w`. The servo sweeps between 1000 and 2000 µs. Note which way the spline turns as the pulse gets longer, looking down at the spline: clockwise or counter-clockwise. Type `x` to stop. Repeat for servos 2 to 6.
2. **Range:**
   - With one servo selected, widen the sweep a little at a time, for example `l 800` with `h 2200`, then `l 600` with `h 2400`.
   - Stop as soon as the servo buzzes or strains at an end. The MG92B has no end stops.
   - The sketch never sends less than 500 or more than 2500 µs.
3. **Calibrate one servo:**
   - Fit a horn and hold a protractor (paper or a phone app) behind it.
   - Use `p 1500`, then `+` / `-` (10 µs steps) or `++` / `--` (100 µs steps), to find the pulse for 0°, ±45° and ±90°.
4. **Power:** `a` (all six), then `m`. All six jump ±300 µs together, ten times. It passes if the board doesn't reset; after a reset, the sketch reports "BROWNOUT" on its next start.
5. If a servo twitches or ignores commands, the 3.3 V signal is probably too weak for it, since Adafruit says the MG92B wants 5 V signals. Note which one. The fix is two 74AHCT125 level shifters on the perfboard.

## Results (fill in and commit)

Date: ____ Tested by: ____

| Servo | Pin | Works? | Longer pulse turns (CW / CCW, looking at spline) | Notes |
|---|---|---|---|---|
| 1 | A0 | | | |
| 2 | A1 | | | |
| 3 | A2 | | | |
| 4 | A3 | | | |
| 5 | TX | | | |
| 6 | RX | | | |

Calibration (servo #__):

| Angle | −90° | −45° | 0° | +45° | +90° |
|---|---|---|---|---|---|
| Pulse (µs) | | | | | |

- Safe sweep limits found: ____ to ____ µs.
- Load test (`m`): passed / reset / servo stalled: ____.
- Needs a level shifter? ____.

## What the firmware takes from this

- Pulse per degree, and the centre pulse, from the calibration row.
- Direction: once mounted, the mirrored legs (side −1) need the opposite sign. The bench direction column confirms all six servos behave the same before mounting.
- The angle clamp, from the safe sweep limits. The design needs about ±58°.
