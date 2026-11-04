# Parts list: BBD2 (6-servo Stewart platform)

Updated 2026-10-19 by work Claude: BBD2 only (Andy is going straight to the 6-servo build), fasteners and spacers updated for `bbd2_cad.py`. Earlier: 2026-10-14 by work Claude, superseding the 2026-10-13 list. Rod ends moved from ~$7.50 each to ~$1 each; prices below were checked on 2026-10-14 (Adafruit product pages; Amazon signed out, so a logged-in price may differ slightly). See `BBD2_LINKAGE.md` for why the rod ends and bolts changed.

## Adafruit (checked 2026-10-14, all in stock)

| Qty | Part | ID | Each | Total | Notes |
|---|---|---|---|---|---|
| 7 | Micro servo MG92B (metal gear) | 2307 | $11.95 | $83.65 | **In hand (2026-11-04).** 6 for BBD2 + 1 spare. No mechanical stops, ~±80-90° travel |
| 1 | QT Py ESP32-S3 (8 MB flash, no PSRAM) | 5426 | $12.50 | $12.50 | Replaces the XIAO. Verify pin mapping before flashing |
| 1 | 5 V 10 A supply, 2.1 mm barrel | 658 | $29.95 | $29.95 | Keep 10 A for 6 servos at stall. 1466 (4 A, $14.95) is too small for BBD2 |
| 1 | Female 2.1 mm jack to screw terminal | 368 | $2.00 | $2.00 | Or skip and pass the cable through the 8 mm skirt hole |
| | | | | **$128.10** | |

## Amazon (checked 2026-10-14)

| Qty | Part | ASIN | Each | Total | Notes |
|---|---|---|---|---|---|
| 2 | 10-pack aluminium M3 tie rod end / ball joint, silver | B0FKMX8DST | $9.99 | $19.98 | 20 rod ends: 12 for BBD2, 8 spare (one pack is 2 short). Black variant B0FKMVKYC2. Dimensions and swivel angle are not published: measure on arrival |
| 1 | Litoexpe M3 x 300 mm threaded rod, 5-pack | B0D22S97D2 | $5.49 | $5.49 | 1.5 m total. BBD2 needs 6 rods at ~34 mm (see below) |
| 1 | M3-0.5 stainless hex nut, 100-pack | B0CMCKVB62 | $4.59 | $4.59 | Used as jam nuts (12 for BBD2) and spares |
| | | | | **$30.06** | Non-Prime free shipping starts at $35 |

## Still to buy (not priced)

| Qty | Part | Notes |
|---|---|---|
| 8 | M3 x 25 bolts | Arm-side rod-end joints (6 + spares): arm 5 + inner spacer 4.3 + ball 5 + spacer 2.5 + nyloc 4 = 20.8 mm under the head. Button head gives a little more clearance within each pair |
| 8 | M3 x 20 bolts | Platform-side rod-end joints (6 + spares): lug 4 + spacer 2.5 + ball 5 + spacer 2.5 + nyloc 4 = 18 mm |
| 16 | M3 nyloc nuts | One per rod-end joint, plus spares. Turn them away from the neighbouring leg |
| 10 / 10 | M3 x 16 bolts / washers | General spares; one M3 set screw (or short bolt) locks the buoy stem in the platform boss |
| 1 | M2 screw assortment | Self-tappers: 2 per servo (tabs), 2 per arm (arm to horn) |
| 2 | Electrolytic caps 2200 uF and 1000 uF, 10 V | |
| 1 | Perfboard (~30 x 40 mm), 3-pin headers, hookup wire, USB-C data cable, 10 mm rubber feet | |

## Print (new)

| Qty | Part | Notes |
|---|---|---|
| 30 | Spacers, 3.2 bore x 5 OD: 7 x 4.3 mm long + 23 x 2.5 mm long | `bbd2_10_spacers_x30.stl`. The 4.3 mm one goes between each arm and its rod-end ball (sets the rod plane 6.8 mm off the shaft plane); 2.5 mm everywhere else. Must be narrower than the ball face so the housing can tilt past it |
| 1 | Rod length gauge | `bbd2_09_rod_gauge.stl`. Sets every rod to **62.27 mm** ball centre to ball centre before the jam nuts are tightened |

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

Cut = 62.27 - 2 x (ball centre to thread end - thread depth). With typical RC M3 rod-end values (22 mm centre to end, ~8 mm thread depth): 62.27 - 2 x 14 = **~34 mm**. Recompute after measuring the real rod ends. (62.27 replaces 62.62 because the servo shafts moved out to r66 for clearance.)

## Cautions

- Measure one rod end before printing: ball width, head diameter, ball centre to thread end, thread depth, and how far it actually swivels on an M3 bolt. The BBD2 CAD assumes ball width 5.4, head dia 8.5; typical RC M3 parts are ~5 and ~9.8.
- MG92B seat verified 2026-11-02/03 (it fits the MG90S seat: tab 32.4, hole spacing 27.8). Only the horn height (tab underside to spline top) is still estimated: measure it, or print `bbd2_00_fit_test_servo_seat`, before printing `bbd2_01_base` (see `BBD2_CAD.md`).
- MG92B has no mechanical stops. Firmware must clamp servo angle; every second (mirrored) servo turns the opposite way for the same command, so its sign flips in the IK.
- Firmware for BBD2 (6-leg rotary IK) is not written; the QT Py pin map must be checked.
