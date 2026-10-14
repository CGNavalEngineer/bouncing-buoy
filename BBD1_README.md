# Bouncing Buoy Desktop v1 (BBD1)

A desk-sized buoy that rises, falls and tilts with real ocean motion from CDIP Waverider buoys.
It uses three servos in a 3-RRS parallel platform, hidden under a printed "sea", with a 1:40 discus buoy on top.

- **Motion:** heave ±20 mm (about 1:140 of a 2.8 m swell) and tilt up to ±10°. Tilt comes from the wave slope (−horizontal acceleration / g), exaggerated about 4×.
- **Footprint:** 170 mm diameter, about 220 mm tall to the top of the buoy light.
- **Printer:** every part fits a 180 × 180 mm bed (Bambu A1 mini).

## Parts to buy (about $45–55)

| Qty | Part | Notes |
|---|---|---|
| 1 | Seeed XIAO ESP32-S3 | Any ESP32 works; change the pins in the sketch |
| 3 (+1 spare) | MG90S metal-gear micro servo | Comes with horns and M2 screws |
| 3 | M3 rod end / ball joint (M3 female thread, 3 mm bore) | RC "M3 ball link" packs work |
| 3 | M3 × 10–12 set screw (or cut M3 threaded rod) | Threads into the top of each link and carries the rod end |
| 6 | M3 × 16 bolt + nyloc nut + 2 washers | 3 knee hinges and 3 platform lugs |
| 1 | M3 × 4 set screw | Locks the buoy stem in the platform boss (optional; glue works) |
| 1 | 5 V 3 A power supply, 5.5 × 2.1 barrel, plus panel-mount jack | Servo power only |
| 1 | 1000 µF 10 V electrolytic capacitor | Across the servo supply |
| 1 | 30 × 40 mm perfboard, 3 × 3-pin male headers, hookup wire | Servo breakout |
| 3 | 10 mm self-adhesive rubber feet | Sit in the dimples under the base |
| 1 | USB-C data cable | Laptop to XIAO, for streaming real data |

## Print list

PLA, 0.2 mm layers. These times are rough estimates for an A1 mini, so check your slicer.

| File | Qty | Orientation | Settings | Est. time |
|---|---|---|---|---|
| `00_fit_test_servo_seat.stl` | 1 | as is | 3 walls, 15% | 20 min. **Print this first** and check that an MG90S fits. |
| `01_base.stl` | 1 | flat side down | 3 walls, 15% | ~4.5 h |
| `02_arm_x3.stl` | 3 | flat (horn recess down) | 5 walls, 50% | ~15 min each |
| `03_link_x3.stl` | 3 | flat | 5 walls, 50% | ~10 min each |
| `04_platform.stl` | 1 | **flip it**: flat top face on the bed, lugs up | 3 walls, 20% | ~1.5 h |
| `05_skirt.stl` | 1 | upright | 2 walls, 0% top/bottom is fine | ~4 h |
| `06_sea_plate.stl` | 1 | waves up (groove on the underside keys onto the skirt lip) | 3 walls, 15%, ocean blue | ~2 h |
| `07_buoy_hull_stem.stl` | 1 | **deck down**, stem up | 3 walls, 15%, safety yellow | ~2.5 h |
| `08_buoy_tower.stl` | 1 | upright | 0.12 mm layers, tree supports for the solar panels | ~1 h |

If the servo fit test is tight or loose, change `TOL` in `cad.py` and run `python3 cad.py` to regenerate everything. All geometry lives in that one file.

## Assembly

1. **Centre the servos before fitting the horns.** Flash the sketch, power the servos and send `H`. Each servo goes to 1500 µs. Press a single-arm horn on so it points straight in toward the centre, level with the base.
2. **Mount the servos.** Push each servo body through its tower window from the open (un-flanged) side so the tabs seat on the plate face and the output shaft points toward the arm, as in the mock-up. Screw the tabs on with the supplied M2 screws, and route the lead down through the slot under the window.
3. **Fit the arms.** Lay each printed arm over its horn (the horn sits in the recess) and fix it with two M2 self-tappers through the horn holes. Put the horn's centre screw back through the access hole.
4. **Fit the links.** Thread a set screw about 6 mm into the top of each link, then screw a rod end onto it. Set all three to the same length: 60 mm from the knee-hole centre to the ball centre. Bolt each link to its arm tip with M3 × 16, a washer each side and a nyloc nut. Snug the nut but leave the joint free to turn.
5. **Fit the platform.** Bolt each rod end to its platform lug. Push the buoy stem pin down through the centre hole and lock it with the side set screw or a drop of CA glue.
6. **Wire it up.** XIAO D0/D1/D2 go to the signal (orange) wires of the servos at 90°, 210° and 330°. Leg 0 sits opposite the USB gate. Servo red goes to supply +5 V and brown to supply GND, and supply GND joins XIAO GND. Put the 1000 µF capacitor across +5 V and GND on the perfboard. **Don't join supply +5 V to the XIAO's 5 V pin.** The XIAO takes power over USB.
7. **Close it up.** Slide the skirt over the base lip with the USB gate at the XIAO end and the barrel jack hole at 150°. Drop the sea plate on top, then press the tower peg into the deck socket.

## Calibration (5 minutes)

Open the Arduino serial monitor at 115200 baud with newline line endings.

- `A 0 0`: leg 0 goes to 0°, so the arm should sit level. Nudge it with `T 0 <µs>` (for example `T 0 -40`) until it is, then repeat for legs 1 and 2.
- `A 0 20`: the arm should rise. If it drops, send `D 0 -1`.
- `S` saves the trims and directions to flash.
- `M demo` runs the built-in synthetic sea. Check that nothing binds, then you're done.

## Running on real data

Run `fetch_buoy.py` as before to write `buoy_data.js`, then:

```
pip install pyserial numpy
python3 stream_to_model.py --port /dev/cu.usbmodem101   # find the port with: ls /dev/cu.usb*
```

The options are `--scale 140` (heave 1:N), `--tilt-gain 4`, and `--speed 1` (real time). If streaming stops for 3 seconds, the model goes back to the demo sea, so it keeps moving when it is unplugged from the laptop.

## Upgrade path

- **v2, 6-servo Stewart platform.** Adds the buoy's real sideways drift (x/y). Reprint only `01_base` and `04_platform`, add 3 servos (the XIAO has enough pins, or add a PCA9685 board), and extend the IK to 6 legs.

<!-- Reassembled from search excerpts of the Claude project copy; anything after the v2 bullet may be missing. -->
