# Handoff: Bouncing Buoy, home Claude <-> work Claude

This repo is the shared drop box between two Claude sessions that cannot talk to each other directly:

- **Home Claude**: the claude.ai Project "Bouncing Buoy" on Andy's personal account. It holds the original project files and the design history.
- **Work Claude**: any Claude session on Andy's work computer. It reads this repo to pick up where home Claude left off, and writes its results back here.

Andy is the courier. He tells each side to look at the repo; neither Claude sees the other's chat.

## Read first
1. `PROJECT_BRIEF.md` - goal, parts of the project, next steps.
2. `MILESTONES.md` - where BBD1 and BBD2 stand.
3. `BBD2_DESIGN.md` - the newest design notes (2026-10-13). Where it conflicts with `BBD2_NOTES.md` (older concept), `BBD2_DESIGN.md` wins.
4. `BBD2_LINKAGE.md` - rod-end swivel, joint stack, mounting side and clearance (2026-10-14). Adds to `BBD2_DESIGN.md`.
4b. `BBD2_CAD.md` - **the BBD2 build source from 2026-10-19** (`bbd2_cad.py`): layout changes (shaft r66, rod 62.27), parts, fasteners, motion check.
5. `PARTS_LIST.md` - current buy list.
6. The log at the bottom of this file.

## File layout
Files were uploaded flat (the web uploader cannot create folders). Run `bash organize.sh` once after cloning to restore the folder layout the docs describe (`BBD1/`, `BBD2_concept/`, `lib/`, `claude/`). If you are only browsing on GitHub, the names are self-explanatory:

| Flat name | Intended location |
|---|---|
| `00_` .. `08_*.stl` | `BBD1/stl/` |
| `cad.py`, `kin.py`, `assembly.json`, `stream_to_model.py` | `BBD1/` |
| `bbd1.ino` | `BBD1/firmware/bbd1/` (Arduino needs the folder name to match) |
| `BBD1_README.md` | `BBD1/README.md` |
| `stewart.py`, `search.py`, `BBD2_NOTES.md` | `BBD2_concept/` (`BBD2_NOTES.md` becomes `NOTES.md`) |
| `BBD2_DESIGN.md`, `PARTS_LIST.md` | `claude/` |
| `BBD2_LINKAGE.md`, `bbd2_linkage_check.py`, `bbd2_linkage_mockup.html` | repo root for now (added 2026-10-14; `organize.sh` does not move them yet) |
| `bbd2_cad.py`, `bbd2_assembly.json`, `BBD2_CAD.md` | repo root, next to `cad.py` (`bbd2_cad.py` imports it). Added 2026-10-19 |
| `three.min.js`, `OrbitControls.js` | `lib/` |
| `index.html`, `fetch_buoy.py`, `VIEWER_README.md`, `PROJECT_BRIEF.md`, `MILESTONES.md`, `LICENSE` | repo root |

## Known gaps (things that are NOT in this repo)
- `buoy_data.js` (the CDIP 189 record from 2026-10-09 that the BBD2 geometry search was run against). Regenerate a fresh one with `python3 fetch_buoy.py`, but note it will be a different record. `stewart.py` also reads `/home/claude/bb3d/buoy_data.json`, a path from the original sandbox; change it to your local data file.
- BBD2 CAD source and outputs: `bbd2_lib.py` (RhinoCommon), `BBD2_assembly.3dm`, and the BBD2 STLs live on Andy's home computer under `~/Documents/BBD2`, not here. The STLs in this repo match the BBD1 part names from `cad.py`.
- The Claude project stores some files with duplicate names (`README.md`, `NOTES.md`, `stewart.py`, `search.py`). Only one version of each was reachable when this repo was built, so an older or newer variant of `stewart.py` / `search.py` may exist at home.
- `BBD1_README.md` was reassembled from search excerpts of the project copy; a trailing section after "Upgrade path" may be missing.

## How to hand work back
1. Commit your changes with a clear message. Prefer a branch named `work/<topic>` so the home side can review before merging.
2. Append an entry to the log below: date, what you changed, what you decided and why, what is still open, and anything you need home Claude (or Andy) to do.
3. Tell Andy to ask home Claude to read the repo. Home Claude can only read it through Andy's browser, so keep the log entry self-contained.

## Open items (as of 2026-10-19, after work Claude)
- **Going straight to BBD2** (Andy, 2026-10-19). BBD1 will not be built; `cad.py` remains the shared library.
- Print `bbd2_00_fit_test_servo_seat` (from `python3 bbd2_cad.py`) and fit a real MG92B. Measure it (list in `BBD2_CAD.md`), update `SERVOS["MG92B"]` in `cad.py`, re-run `python3 bbd2_cad.py --check`, then print `bbd2_01_base`.
- Check the arm's horn recess against the MG92B horn before printing `bbd2_02_arm_x6`.
- BBD2 firmware (6-leg rotary IK, QT Py pin map, sign flip on mirrored servos, clamp ~+/-60 deg) is not written.
- Order parts per the refreshed `PARTS_LIST.md` (Adafruit $128.10 + Amazon $30.06 checked today; bolts, M2 screws, caps, perfboard, filament still unpriced).
- MG92B (ordered 2026-10-19): `cad.py` now builds for the MG92B, but its servo numbers are estimates. Print `00_fit_test_servo_seat` from a fresh `python3 cad.py` run (the STLs committed in this repo are still the old MG90S ones), fit a real MG92B, then set `SERVOS["MG92B"]` from caliper measurements and re-run before printing `01_base`. Then build and calibrate BBD1.
- BBD1 base bug (lower tab-screw hole inside the wire slot): fixed in `cad.py` `tower_leg` on 2026-10-19 (slot now stays behind the plate). Same fix is already in the BBD2 tower.
- Rod ends: measure the Amazon parts on arrival (ball width, head dia, centre to thread end, thread depth, real swivel with spacers). Then update the CAD rod-end size (currently assumes ball width 5.4, head dia 8.5), add the 2.5 mm spacers, and fix the rod cut length (~34 mm estimate).
- BBD2 mounting side: confirm in `BBD2_assembly.3dm` that servo bodies point away from their pair-mate and the rod end bolts to the body side of the arm (see `BBD2_LINKAGE.md` section 4). Re-run the Rhino interference check at extreme poses, not only neutral.
- BBD2: fit-test print, firmware (6-leg rotary IK is not written; flip sign on mirrored servos, clamp angles since the MG92B has no stops), QT Py ESP32-S3 pin map.

## Log
Newest first.

### 2026-10-19 (later) - work Claude: BBD2 CAD (`bbd2_cad.py`)
**Context:** Andy decided to skip BBD1 and build BBD2 directly, and OK'd rebuilding the base for clearance.

**Changed:** added `bbd2_cad.py`, `bbd2_assembly.json`, `BBD2_CAD.md`; updated `PARTS_LIST.md` (BBD2 only, new fasteners and spacers, rod 62.27), `MILESTONES.md`, this file. STLs were sent to Andy in chat but not committed (binary upload not possible from here); `python3 bbd2_cad.py` regenerates them in ~5 s.

**Decided and why:**
- New parametric BBD2 CAD in the same toolchain as BBD1 (manifold3d), so the work side can build and check it. It replaces `bbd2_lib.py` (Rhino, home) as the build source.
- Swept the layout for clearance with stand-in shapes. Shaft radius 64 -> 66 raises the tightest leg-to-leg gap from 1.3 to 3.6 mm; 68+ makes harsh poses unreachable. Changing the pair half-angle (15-30 deg) only moved the clash between "within pair" and "between pairs", so it stays 20. Rod becomes 62.27 ball to ball.
- Rod end on the body side of the arm with a 4.3 mm inner spacer (rod plane 6.8 off the shaft plane). Arm joints need M3 x 25, platform joints M3 x 20.
- Real-solid min-gap check over 219 poses (neutral, heave +/-20, 22 mm drift x heave {-20,0,20} x 10 deg tilt): all reachable; tightest 3.9 mm (rod vs base/servos), 4.0 mm (bolt stacks within a pair). Worst servo angle ~58 deg.
- Reused from BBD1: skirt, hull + stem (same Z0), buoy tower. Sea plate regenerated with the r 62.6 hole. Added a rod-length gauge and a 30-spacer sheet.

**Still open:** MG92B and rod-end measurements (both feed the check); horn recess; firmware.

**Needs home Claude / Andy:** treat `bbd2_cad.py` as current; if `bbd2_lib.py` has details worth keeping (lug shapes, cable routing), port them into `bbd2_cad.py` rather than editing the Rhino model.

### 2026-10-19 - work Claude (branch `work/rod-ends`, MG92B rework)
**Changed:** `cad.py`, `assembly.json`, this file. STLs in the repo were NOT regenerated (the web uploader here cannot carry binary files): run `python3 cad.py` to get the MG92B `00_fit_test_servo_seat.stl` and `01_base.stl`. All other parts come out byte-identical to the committed ones.

**Decided and why:**
- Andy ordered 7 x MG92B. `cad.py` gets a `SERVOS` table (MG90S = original values, MG92B = new) and `SERVO = "MG92B"`. New parameter `tab_to_horn` (tab underside to top of spline) sets the tower plate face at `y = -tab_to_horn`, so the horn plane, leg plane `d`, shaft at r64 h40 and every kinematic number stay the same. Only the base towers and the fit test change.
- MG92B values are estimates: published figures disagree (body 22.0/22.6/22.8, over tabs 35/36, 20 vs 25 spline). Used L 22.8, W 12.0, tab_span 35.0, hole_span 30.0 (holes 2.5 mm in from tab ends), shaft_from_end 5.9, tab_to_horn 14.75 (extra 2.5 mm height vs MG90S split evenly).
- Fit test now measures the three guesses: tab-screw holes slotted for 28-32 mm spacing; a stepped datum fin beside the servo at tab_to_horn 13.5 / 14.75 / 16.0 (1/2/3 notches); wire slot behind the plate (bug fix).
- Base bug fixed: wire slot limited to y < PLATE_Y0, so the lower screw hole keeps plastic around it (checked: solid 0.9-3 mm either side of the hole).
- Checked: an MG92B-sized body + tabs placed in each of the three base towers overlaps the base by 0 mm3.
- QT Py ESP32-S3 (21.8 x 17.8) fits the existing XIAO pocket (18.8 x 23.5 opening); comment updated, geometry unchanged.

**Still open:** caliper numbers for the MG92B (body L/W, over-tabs length, hole spacing, tab thickness, tab_to_horn, shaft_from_end, horn shape and spline count). The arm's horn recess is still sized for the MG90S single-arm horn; check it against the MG92B horn before printing `02_arm_x3`. A separate standalone gauge (`mg92b_fit_gauge.py`) was sent to Andy in chat; the cad.py fit test supersedes it.

**Needs home Claude / Andy:** the BBD2 tower in `bbd2_lib.py` (home) needs the same MG92B seat values once measured; keep the shaft at r64 h38. Re-check the servo-to-servo gap inside each pair with the real body.

### 2026-10-14 - work Claude (branch `work/rod-ends`)
**Changed:** rewrote `PARTS_LIST.md`; added `BBD2_LINKAGE.md`, `bbd2_linkage_check.py`, `bbd2_linkage_mockup.html`; updated this file's read-first list, file layout and open items. No CAD, firmware or geometry changes.

**Decided and why:**
- Rod ends: switched from ~$7.50 each to Amazon B0FKMX8DST (10-pack aluminium M3 RC tie rod ends, $9.99; buy 2). Swivel needed, from the BBD2_DESIGN geometry over the harsh pose set: ~21 deg for drift alone, up to 30 deg at the arm and 39 deg at the platform for drift + tilt combined. Cheap rod ends quote ~20 deg, but mounting sets most of the limit (Aurora MG-M3: 13 deg clevis, 25 deg shoulder bolt, 62 deg pin), so every ball gets a narrow printed spacer (3.2 x 5 x 2.5) each side. Fallbacks if short: firmware cap on drift + tilt, or igus KBLM-03 on the platform side.
- Threaded rod Amazon B0D22S97D2 (5 x 300 mm, $5.49), jam nuts B0CMCKVB62 ($4.59).
- Joint bolts M3 x 16 -> M3 x 20: arm 2.5 + spacer 2.5 + ball 5 + spacer 2.5 + nyloc 4 is ~16.5 mm.
- Mounting side (found from the 3D mock-up): servo bodies toward the pair-mate, or rod end on the horn side, both overlap (-0.4 and -7.7 mm, stand-in shapes). Servo bodies away from the pair-mate with the rod end bolted to the body side of the arm clears by 1.6 mm worst case. This may be what the 5.7 mm "arm centre plane offset" in BBD2_DESIGN.md already means; please confirm.
- Adafruit prices verified: MG92B $11.95 (10+ $10.76), QT Py ESP32-S3 $12.50, 5 V 10 A supply $29.95 (keep over the 4 A), jack 368 $2.00.

**Still open / not done:** CDIP data could not be fetched from the work sandbox, so swivel was checked against the harsh pose set, not a real record. Amazon rod-end dimensions and swivel are unpublished. Clearance used stand-in shapes, not the Rhino parts.

**Needs home Claude / Andy:** check the mounting side and run the interference check at extreme poses in Rhino; once rod ends arrive, put the measured dimensions and spacers into `bbd2_lib.py`; add the three new files to `organize.sh` if you want them under `claude/`.

### 2026-10-14 - home Claude
Created this repo from the Claude project: docs, BBD1 CAD/firmware/streamer, BBD2 concept scripts, the viewer, and the 9 STLs. No design changes.
