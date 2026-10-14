# Parts list: buy once for BBD1 (3 servo) then BBD2 (6 servo Stewart), Adafruit-first

Updated 2026-10-13 after the BBD2 CAD. Supersedes the first version. Only items marked "ID" were checked on adafruit.com; the rest are unverified.

## Adafruit

| Qty | Part | ID | Notes |
|---|---|---|---|
| 7 | Micro servo MG92B (metal gear) | 2307, ~$11.95 | 3 for BBD1, 6 for BBD2 shared via 6 + 1 spare. Replaces MG90S |
| 1 | QT Py ESP32-S3 | 5426, ~$12.50 | Replaces the XIAO. Same footprint class; verify pin mapping before flashing |
| 1 | 5 V supply, 2.1 mm barrel | 658 (~$29.95) or 1466 | Sized for 6 servos at stall |
| 1 | Female 2.1 mm jack to screw terminal | 368 (verify) | Or skip the panel jack and pass the cable through the 8 mm skirt hole |
| 2 | Electrolytic caps 2200 uF and 1000 uF, 10 V | not verified | |
| 1 | Perfboard (~30 x 40 mm), 3-pin headers, hookup wire, USB-C data cable, 10 mm rubber feet | not verified | |

## Not on Adafruit

| Qty | Part | Notes |
|---|---|---|
| 16-20 | M3 rod ends / ball links, female M3 | BBD1 needs 3, BBD2 needs 12, rest spare |
| 1 m | M3 threaded rod | BBD2 rods are 62.62 mm ball centre to ball centre. Cut length = 62.62 minus both rod-end ball-centre-to-thread-bottom offsets |
| 12 | M3 jam nuts | |
| 30 / 30 / 60 | M3 x 16 bolts / nyloc nuts / washers | |
| 1 | M2 screw assortment | 2 per servo tab, 2 per horn |

## Filament

- 1 kg neutral PLA, 250 g blue (sea plate), 250 g yellow (buoy hull)

## Cautions

- MG92B tab and hole spacing is unverified (listed 36 x 12 x 31 mm vs the MG90S the CAD assumes). Print `00_fit_test_servo_seat` with the real servo before the main prints.
- Rod-end dimensions in the BBD2 CAD are assumed (ball width 5.4, head dia 8.5).
- Firmware for BBD2 (6-leg rotary IK) is not written; the QT Py pin map must be checked.
