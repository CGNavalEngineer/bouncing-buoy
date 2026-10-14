# BBD2 linkage: rod ends, mounting side, clearance (work Claude, 2026-10-14)

Adds to `BBD2_DESIGN.md`; it does not change any geometry in it. Numbers come from `bbd2_linkage_check.py` (numpy only). `bbd2_linkage_mockup.html` is an interactive 3D mock-up built from the same geometry (open it in a browser; it loads three.js from a CDN). Part shapes in both are stand-ins, not the Rhino parts.

## 1. How much the rod ends must swivel

Swivel = angle between the rod and the plane normal to the bolt through the ball. Arm side: bolt parallel to the servo shaft. Platform side: bolt tangential, turning with the platform.

| Motion | Servo angle | Swivel at arm | Swivel at platform |
|---|---|---|---|
| 22 mm drift alone | 12.6 | 20.6 | 20.6 |
| +/-20 mm heave alone | 33.4 | 0 | 0 |
| 10 deg tilt alone | 14.0 | 8.3 | 18.0 |
| 22 mm drift + 10 deg tilt | 29.2 | 29.7 | 39.4 |
| Full harsh set (adds heave) | 56.2 | 29.6 | 39.4 |

All angles in degrees. Drift is inherent: 22 mm sideways on a 62.6 mm rod is ~20 deg at both ends. Tilt adds most at the platform. CDIP data could not be fetched from the work sandbox, so the real record was not run; it should be milder than the combined rows.

**Target ~30 deg.** Typical cheap M3 rod ends quote ~20 deg; mounting decides the rest. Example: Aurora MG-M3 is rated 13 deg in a clevis, 25 deg on a shoulder bolt, 62 deg pin-mounted. So each ball gets a narrow printed spacer (3.2 bore x 5 OD x 2.5) on both sides, letting the housing tilt until it meets the spacer instead of the arm.

## 2. Rod ends chosen

Amazon B0FKMX8DST, 10-pack aluminium M3 RC tie rod ends, $9.99 (two packs). Replaces the ~$7.50 each parts. No published dimensions or swivel angle, so:

- Measure on arrival: ball width, head diameter, ball centre to thread end, thread depth, real swivel on an M3 bolt with the spacers.
- Update the CAD rod-end size (currently ball width 5.4, head 8.5) and the rod cut length.
- If swivel falls short of ~30 deg: cap combined drift + tilt in firmware, or use igus KBLM-03 (30 deg, ~$12+) on the platform side only, where the need is largest.

## 3. Joint stack and rod

At each end, along the bolt: M3 x 20 bolt head, printed part (arm or platform lug), spacer, rod-end ball, spacer, nyloc nut. That stack is ~16.5 mm with a nyloc, so **M3 x 16 bolts are too short; use M3 x 20**.

Rod: rod end, jam nut, M3 threaded rod, jam nut, rod end, set to 62.62 mm ball centre to ball centre. Cut length = 62.62 - 2 x (centre-to-end - thread depth), ~34 mm with typical values (22 and 8). A printed length gauge makes all six match.

## 4. Mounting side: servo bodies away from the pair-mate, rod end behind the arm

The mock-up exposed a layout question `BBD2_DESIGN.md` does not spell out: which side of each pair the servo bodies and rod ends sit on. All six MG92B are the same part. The mirrored `tower_leg` turns every second one around, so in each pair one servo's top face (shaft + arm) faces clockwise and the other's faces counter-clockwise.

Tightest gap between neighbouring legs over the neutral pose plus the harsh set (stand-in shapes):

| Layout | Tightest gap | Where |
|---|---|---|
| Servo bodies toward pair-mate, rod end on horn side | -0.4 mm (overlap) | bolt stacks, legs 6-1 |
| Servo bodies away from pair-mate, rod end on horn side | -7.7 mm (overlap) | rod end vs bolt stack, legs 1-2 |
| **Servo bodies away from pair-mate, rod end on the body side of the arm** | **+1.6 mm** | bolt stacks, legs 3-4 (paired legs) |

Recommended: the last row. In each pair the two servos face each other with their bodies on the outside (~39 mm apart), both arms swing in the space between them, and each rod end bolts to the back of its arm. That puts the rod plane 5.7 mm toward the outside of the pair, which may be what the "arm centre plane offset 5.7 mm" in `BBD2_DESIGN.md` means. The arm tip sits ~30 mm inboard of its own servo body, so a rod end on the body side does not hit it.

1.6 mm is tight and approximate. Button-head bolts and nyloc nuts turned away from the neighbouring leg add margin.

## 5. Firmware notes for the 6-leg IK

- Mirrored servos (every second leg) turn the opposite way for the same command: flip the sign per leg, plus a per-leg centre trim (BBD1 already has trims).
- MG92B has no mechanical stops (~+/-90 deg). The harsh set needs up to ~56 deg; clamp commands so a bad pose cannot drive an arm into the base.
- If the rod ends measure short of ~30 deg swivel, clamp the combined drift + tilt envelope rather than individual axes.

## 6. For home Claude / Andy at the home computer

1. In `BBD2_assembly.3dm`, check which side of the arm the rod end sits on and which way the servo bodies face. If the Rhino model has the rod end on the horn side, the linkage and servos cannot both clear at +/-20 deg pair spacing; the pairs would need to spread.
2. Re-run the interference check in Rhino at the extreme poses, not only neutral, with the rod ends on the body side.
3. Once the Amazon rod ends arrive, update `bbd2_lib.py` with the measured rod-end dimensions and the spacers.
