# Bouncing Buoy: project review and handoff (2026-11-04)

Written so another Claude (or person) can pick the project up cold. Home Claude, 2026-11-04. Sources: the local `bouncing-buoy` folder (last changed Oct 21), the Claude Project docs, the open Rhino file `BBD2 Concept.3dm`, this repo (3 commits, last one the 2026-10-14 handoff), and the fit-test work done on 2026-11-02/03. Read `HANDOFF.md` first for how the repo is shared; its log has a matching entry for this work.

> **Update, 2026-11-04 (work Claude, same day):** this review was written from `main` only. The `work/rod-ends` branch already had the BBD2 CAD (`bbd2_cad.py`, every BBD2 part, a motion clearance check, see `BBD2_CAD.md`) and has now been merged into `main`. "BBD2 modelled in Rhino only / no STLs", "two conflicting geometries" and the stale-doc items are resolved there; the flange gap is now 12.4. Still open: `tab_to_horn` on the MG92B, the bench test, firmware, stand-alone power.

Repo files are flat (see the table in `HANDOFF.md`), so the paths below use the flat names: `cad.py` is `BBD1/cad.py` after `organize.sh`.

## What the project is
A desk-sized buoy that rises, falls and tilts with real ocean motion from a CDIP Waverider record (default station 189, American Samoa). A discus buoy (1:40) sits on a platform driven by servos hidden under a printed "sea".
- **BBD1:** 3-servo heave + tilt platform. Designed, not built.
- **BBD2:** 6-servo rotary Stewart platform that adds sideways drift. This is the target. The owner wants to buy parts once and go straight to the 6-arm version.
- **Hardware (ordered, in hand):** Adafruit QT Py ESP32-S3 (#5426), 7 x MG92B servos (#2307), 5 V 10 A supply (#658), DC jack adapter (#368). Wants it stand-alone, no laptop tether, not USB-powered.

## Status
| Item | State |
|---|---|
| Buoy hull + stem (`07`), tower (`08`) | **Printed** |
| Skirt (`05`), reused unchanged | Not printed |
| Sea plate | BBD2 needs a new one (hole r 62.6); BBD1's `06` is wrong for it |
| Servo seat (tower leg) | **Fit-tested with real MG92B**, see below |
| BBD2 base, arms, platform | Modelled in Rhino only; no STLs found |
| Kinematics research | Done (python, old layout) |
| 6-leg firmware | **Not written** |
| Stand-alone operation | Not solved |

## Servo seat fit test (MG92B)
- MG92B measured: 12 mm wide, 22.6 mm tall, 2 mm tabs.
- Tower window is 13.0 x 23.4 mm (12.4 x 22.8 body + 0.3 mm tolerance per side). Owner confirms the window and both screw holes fit.
- **Bug found and fixed:** the lower tab-screw hole (z = 20.6, r 0.85) sat inside the wire slot (z 17.1 to 22.8, x +/-3) with no plastic around it. Fix: slot moved to the +x side (`SLOT_X0 = 2.2` to the window wall, about 4.1 mm wide). Verified on the regenerated mesh: both holes have solid material all the way round. Owner confirmed the new print: top and bottom holes line up.
- **Flange gap:** the two stiffening flanges behind the plate were 18 mm apart (about 3 mm of slop per side). I added `FL_GAP` and set it to 13.6 mm, which was a mistake in reasoning: it was derived from the 13.0 mm window, not the servo. A snug gap for a 12.0 mm body is about **12.3 to 12.4 mm**. Not yet changed. Flanges get thicker as the gap shrinks (base grew from about 120 to 128 cm3 at 13.6), so narrowing the 24 mm plate to match would save plastic.
- **Still unmeasured on the MG92B:** tab underside to bottom of body (needs to be 17 mm or less; plate is 4 mm, free depth behind it 13 mm), and tab top face to horn seat (sets arm clearance).
- These edits are in the **BBD1** `cad.py` only (`tower_leg`). The BBD2 design says it reuses `tower_leg` mirrored, but its source (`bbd2_lib.py`) was not available, so the fix has not reached the 6-arm base. BBD2_DESIGN.md says the slot offset was already fixed in the BBD2 tower; the flange gap was not.

## Problems found in the repo
1. **Two conflicting BBD2 geometries.**
   - `BBD2_concept/NOTES.md` and `stewart.py` (older): tangential arms, arm 35, rod 74.1, shaft radius 60, shaft height 30, pairs at +/-20 deg around 90/210/330.
   - `claude/BBD2_DESIGN.md` (Oct 13, newer): radial arms, arm 38, rod 62.62, shaft radius 64, shaft height 38, stud radius 38, Z0 = 99.464, arm plane offset 5.7, servo azimuths 70, 110(m), 190, 230(m), 310, 350(m). Platform r 47, sea plate hole r 62.6.
   - Assumed current: the design doc. Needs the owner to confirm. `stewart.py`'s IK is for the old layout, and its default parameters (a = 22 and so on) match neither.
2. **BBD2 CAD source and STLs are missing.** `bbd2_lib.py` (RhinoCommon) lives in `~/Documents/BBD2` on the owner's Mac, not in the repo. The Project's nine STLs are the 3-arm set. The only 6-arm base is in the Rhino file (170 x 170 x 58 mm, layer "BBD2 01 Base"), with servo reference solids on "BBD2 07 Servos (reference)".
3. **No 6-leg firmware.** `bbd1.ino` is 3 legs, in-plane IK only (heave + roll/pitch), and uses XIAO pin names `D0..D2`. The QT Py names are A0-A3, SDA, SCL, TX, RX, SCK, MI, MO (11 GPIO pads, enough for 6 servos), so the sketch likely will not compile. Exact GPIO numbers were not stated on Adafruit's pinout page; use the Arduino names and check the PrettyPins PDF.
4. **Stand-alone is open.** BBD1 README says never join the supply +5 V to the board's 5 V pin (board powered over USB), and `stream_to_model.py` needs the laptop. Adafruit says the QT Py 5 V pin can be fed externally through a series diode (supply side to the anode, about 500 mA recommended); the BAT pads accept 3 to 6 V. The 44 KB CDIP record (`buoy_data.js`) can be embedded in firmware so playback needs no laptop or Wi-Fi.
5. **Stale docs.** `PARTS_LIST.md` still flags MG92B tab spacing as unverified (now resolved: 32.4 / 27.8 mm matches). BBD1 README still says XIAO. `MILESTONES.md` says BBD2 has no STLs.
6. **Still assumed:** rod-end dimensions in the BBD2 CAD (ball width 5.4, head dia 8.5), and the MG92B pulse range (firmware assumes 500 to 2500 us over 180 deg; calibrate).

## Recommended order
1. **Bench-test the servos now** (no CAD needed): sweep sketch on the QT Py with the 10 A supply and caps. Confirms pins, pulse range, direction and current.
2. **Fix the flange gap in the BBD2 source** (target 12.4 mm), print a 20-minute fit test, then the base (about 4.5 h).
3. **Write the 6-leg firmware.** Use a general 3D solver (arm circle against rod sphere) fed from one table of shaft position, shaft axis, arm length, rod length and platform anchor per leg, with tilt about the waterline (z = 150). Run the same solver in Python on the CDIP record first to confirm worst-case servo angles (design targets: harsh pose set of 22 mm drift, +/-20 mm heave, 10 deg tilt; worst servo angle about 37 to 54 deg depending on case). Then flash.
4. **Standalone:** embed the data, power the board from the supply through a diode.

## Open questions for the owner
- Is `BBD2_DESIGN.md` the final geometry?
- Where is `bbd2_lib.py`, and can it be added to the repo?
- Tab underside to body bottom, and tab top to horn seat, on the MG92B?
- Which flange gap to use (12.4 suggested), and narrow the plate to save plastic?

## Files changed in this session
- `cad.py`: wire slot offset (`SLOT_X0`, `SLOT_X1`) and new `FL_GAP` parameter (set to 13.6; target about 12.4).
- `00_fit_test_servo_seat.stl` and `01_base.stl`: regenerated from that `cad.py`. The other seven STLs are unchanged (they do not use `tower_leg`).
- `assembly.json` is unchanged.
- Pushed to this repo on 2026-11-04. The Claude Project copy of `cad.py` was updated on 2026-11-02/03. The local `~/Documents/Project Files/bouncing-buoy/BBD1/` folder on the Mac still has the original `cad.py` and STLs until the repo is pulled.
- Not printed yet: the 13.6 mm flange version. The print that confirmed the window and the top/bottom holes was the first fix (18 mm flanges).
