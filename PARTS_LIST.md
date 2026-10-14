# Parts list: buy once for BBD1 (3 servo) then BBD2 (6 servo Stewart)

Updated 2026-10-14 by work Claude. Supersedes the 2026-10-13 list. Rod ends moved from ~$7.50 each to ~$1 each; prices below were checked on 2026-10-14 (Adafruit product pages; Amazon signed out, so a logged-in price may differ slightly). See `BBD2_LINKAGE.md` for why the rod ends and bolts changed.

## Adafruit (checked 2026-10-14, all in stock)

| Qty | Part | ID | Each | Total | Notes |
|---|---|---|---|---|---|
| 7 | Micro servo MG92B (metal gear) | 2307 | $11.95 | $83.65 | 3 for BBD1, 6 for BBD2 shared via 6 + 1 spare. 10+ drops to $10.76 each (10 = $107.60). No mechanical stops, ~±90° travel |
| 1 | QT Py ESP32-S3 (8 MB flash, no PSRAM) | 5426 | $12.50 | $12.50 | Replaces the XIAO. Verify pin mapping before flashing |
| 1 | 5 V 10 A supply, 2.1 mm barrel | 658 | $29.95 | $29.95 | Keep 10 A for 6 servos at stall. 1466 (4 A, $14.95) is too small for BBD2 |
| 1 | Female 2.1 mm jack to screw terminal | 368 | $2.00 | $2.00 | Or skip and pass the cable through the 8 mm skirt hole |
| | | | | **$128.10** | |

## Amazon (checked 2026-10-14)

| Qty | Part | ASIN | Each | Total | Notes |
|---|---|---|---|---|---|
| 2 | 10-pack aluminium M3 tie rod end / ball joint, silver | B0FKMX8DST | $9.99 | $19.98 | 20 rod ends: 3 BBD1, 12 BBD2, 5 spare. Black variant B0FKMVKYC2. Dimensions and swivel angle are not published: measure on arrival |
| 1 | Litoexpe M3 x 300 mm threaded rod, 5-pack | B0D22S97D2 | $5.49 | $5.49 | 1.5 m total. BBD2 needs 6 rods at ~34 mm (see below) |
| 1 | M3-0.5 stainless hex nut, 100-pack | B0CMCKVB62 | $4.59 | $4.59 | Used as jam nuts (12 for BBD2) and spares |
| | | | | **$30.06** | Non-Prime free shipping starts at $35 |

## Still to buy (not priced)

| Qty | Part | Notes |
|---|---|---|
| 20 | M3 x 20 bolts | Rod-end joints: 12 for BBD2, 3+ for BBD1, spares. **Changed from x16**: arm 2.5 + spacer 2.5 + ball 5 + spacer 2.5 + nyloc 4 = ~16.5 mm. Button head gives a little more clearance between paired legs |
| 30 / 30 / 60 | M3 x 16 bolts / nyloc nuts / washers | Everything else, unchanged |
| 1 | M2 screw assortment | 2 per servo tab, 2 per horn |
| 2 | Electrolytic caps 2200 uF and 1000 uF, 10 V | |
| 1 | Perfboard (~30 x 40 mm), 3-pin headers, hookup wire, USB-C data cable, 10 mm rubber feet | |

## Print (new)

| Qty | Part | Notes |
|---|---|---|
| 24 (BBD2) + 2 per BBD1 rod end | Spacer, 3.2 bore x 5 OD x 2.5 mm | One each side of every rod-end ball. Must be narrower than the ball face so the housing can tilt past it; this is what buys swivel |
| 1 | Rod length gauge | Sets every rod to 62.62 mm ball centre to ball centre before the jam nuts are tightened |

## Filament

- 1 kg neutral PLA, 250 g blue (sea plate), 250 g yellow (buoy hull)

## Rod-end requirement (BBD2)

Swivel needed at each rod end, from the BBD2_DESIGN.md geometry over the harsh pose set (22 mm drift, +/-20 heave, 10 deg tilt). Full method in `BBD2_LINKAGE.md`.

| Motion | At servo arm | At platform |
|---|---|---|
| 22 mm drift alone | 21 deg | 21 deg |
| 10 deg tilt alone | 8 deg | 18 deg |
| Worst combined pose | 30 deg | 39 deg |

The real CDIP record should be milder than the worst combined pose. Plan on ~30 deg. If the Amazon rod ends fall short, cap combined drift + tilt in firmware, or use igus KBLM-03 (30 deg, ~$12+ each) on the platform side only.

## Threaded rod cut length (estimate)

Cut = 62.62 - 2 x (ball centre to thread end - thread depth). With typical RC M3 rod-end values (22 mm centre to end, ~8 mm thread depth): 62.62 - 2 x 14 = **~34 mm**. Recompute after measuring the real rod ends.

## Cautions

- Measure one rod end before printing: ball width, head diameter, ball centre to thread end, thread depth, and how far it actually swivels on an M3 bolt. The BBD2 CAD assumes ball width 5.4, head dia 8.5; typical RC M3 parts are ~5 and ~9.8.
- MG92B tab and hole spacing is unverified. Adafruit lists 36 x 12 x 31 mm (36 includes the tabs) vs the MG90S the CAD assumes. Print `00_fit_test_servo_seat` with the real servo before the main prints.
- MG92B has no mechanical stops. Firmware must clamp servo angle; every second (mirrored) servo turns the opposite way for the same command, so its sign flips in the IK.
- Firmware for BBD2 (6-leg rotary IK) is not written; the QT Py pin map must be checked.
