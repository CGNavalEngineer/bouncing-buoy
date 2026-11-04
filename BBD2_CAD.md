# BBD2 CAD: `bbd2_cad.py` (work Claude, 2026-10-19)

From 2026-10-19 the project goes straight to BBD2, the 6-servo build. `bbd2_cad.py` is now the build source for BBD2. It is parametric Python (manifold3d + trimesh + numpy), like BBD1's `cad.py`, and imports `cad.py` for shared helpers, the servo table and the reused parts. The Rhino model (`bbd2_lib.py`, `BBD2_assembly.3dm` at home) is the earlier reference. Where they differ, this file wins.

```
pip install manifold3d trimesh numpy
python3 bbd2_cad.py            # writes stl/bbd2_*.stl and bbd2_assembly.json (~5 s)
python3 bbd2_cad.py --check    # also checks parts against each other over the harsh pose set
```

## Layout changes vs `BBD2_DESIGN.md`

| | BBD2_DESIGN (2026-10-13) | bbd2_cad.py (2026-10-19) | Why |
|---|---|---|---|
| Servo shaft radius | 64 | **66** | Clearance between legs: tightest gap 1.3 -> 3.6 mm (stand-in check). 68+ leaves harsh poses unreachable |
| Rod, ball to ball | 62.62 | **62.27** | Follows from r66 (neutral arm horizontal, tip at r28, ball at r38, z 99.464) |
| Servo body direction | not stated | away from the pair-mate | See `BBD2_LINKAGE.md` section 4 |
| Rod-end side of arm | not stated (5.7 offset) | body side, **4.3 mm inner spacer**, rod plane 6.8 mm off the shaft plane | More room inside each pair |
| Pair half-angle | 20 deg | 20 deg (kept) | 15-17.5 crowds the pair; 21+ crowds the gaps between pairs |
| Servo | MG90S geometry | MG92B: seat verified 2026-11-02/03 (same tabs and holes as the MG90S, 12.0 wide, 2.0 tabs); horn height still estimated | In hand |
| Servo flanges | 3 mm, 18 mm apart | **12.4 mm apart** (snug on the 12.0 body), off-centre wire slot | Home Claude's fit test, merged 2026-11-04 |

Unchanged: arm 38, shaft height 38, stud radius 38 at the servo azimuth, anchor plane Z0 = 99.464 (so the BBD1 hull and stem are reused), tilt pivot at the waterline z = 150, platform r 47, sea-plate hole r 62.6, base r 85, skirt, QT Py pocket at 270 deg, power-cable hole at 150 deg.

## Motion check (`--check` and a 219-pose min-gap run)

Poses: neutral, heave +/-20, and 22 mm drift x heave {-20, 0, 20} x 10 deg tilt, in 30 deg drift steps and 60 deg tilt steps. All poses are reachable. Worst servo angle is about 58 deg; the MG92B has no stops, so the firmware must clamp.

| Tightest gap over all poses | mm |
|---|---|
| Within a pair: bolt stack vs bolt stack | 4.0 |
| Rod or rod end vs base, towers or servos | 4.3 |
| Bolt stack vs base or servos | 5.5 |
| Between pairs: bolt stack vs neighbour's rod | 5.6 |
| Within a pair: arm vs arm | 6.3 |
| Platform vs anything | >15 |

(The arm hub sits 1.3 mm above its own spline stand-in; that is the horn's space, not a clash.)

What the check uses: real arm, base and platform solids; MG92B stand-ins for the servos (body, tabs, spline); capsules for the bolt stacks (r 2.9-3.2), rod ends (r 4.9, 22 mm) and rods (r 3). It is only as good as the MG92B and rod-end numbers. Re-run it after measuring.

## Parts

| STL | Qty | Notes |
|---|---|---|
| `bbd2_00_fit_test_servo_seat` | 1 | Optional if you measure `tab_to_horn` with calipers. One MG92B seat identical to the base towers (12.4 mm flanges) plus a stepped horn-height datum (13.5 / 14.75 / 16.0; 1/2/3 notches). With the horn off, lay a straightedge across the spline top: the flush step is the real value |
| `bbd2_01_base` | 1 | 170 x 170 x 56 mm, 149 cm3. Six MG92B towers, mirrored in pairs; off-centre wire slots. **Print once `tab_to_horn` is measured** |
| `bbd2_02_arm_x6` | 6 | 38 mm, M3 bolt at the tip. The horn recess is still the MG90S single-arm horn: check it against the MG92B horn |
| `bbd2_04_platform` | 1 | r 47, six lugs on the pair-mate side of each ball, stem boss + set-screw pilot |
| `bbd2_06_sea_plate` | 1 | BBD1 wave plate with the r 62.6 opening |
| `bbd2_09_rod_gauge` | 1 | Bolt both rod ends on, set 62.27 mm, tighten the jam nuts |
| `bbd2_10_spacers_x30` | 1 sheet | 7 x 4.3 mm (arm side, 1 spare) + 23 x 2.5 mm |
| BBD1 `05_skirt`, `07_buoy_hull_stem`, `08_buoy_tower` | 1 each | Reused unchanged (`python3 cad.py`) |

## Joint stacks

- **Arm end** (along the bolt, from the head): M3 x 25 head, arm (5), inner spacer (4.3), rod-end ball, spacer (2.5), nyloc.
- **Platform end**: M3 x 20 head, platform lug (4), spacer (2.5), rod-end ball, spacer (2.5), nyloc.
- **Rods**: rod end, jam nut, ~34 mm M3 rod, jam nut, rod end, set to 62.27 mm on the gauge.

## Before printing the base: one MG92B number

Verified 2026-11-02/03: body 12.0 x 22.6, tabs 2.0 thick, tab length 32.4, hole spacing 27.8 (same as the MG90S seat).

Still needed: **`tab_to_horn`**, the underside of the mounting tabs to the top of the output spline (where the horn sits). Measure with calipers or read it off the fit-test datum. Nice to have: tab underside to the bottom of the case. Then check the horn shape against the arm's horn recess.

Put the value in `SERVOS["MG92B"]` in `cad.py`, then re-run `python3 bbd2_cad.py --check`.

## Firmware notes

`bbd2_assembly.json` holds the parameters and the six (azimuth, side) legs. `ik()` in `bbd2_cad.py` is the reference solver. Then:

- Mirrored servos (side -1) turn the opposite way for the same command, so flip the sign per leg and add a per-leg trim.
- Clamp at about +/-60 deg.
