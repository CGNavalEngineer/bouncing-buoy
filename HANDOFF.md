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
4c. `BBD_PROJECT_REVIEW_2026-11-04.md` - home Claude's cold-start review (written before the merge; see its update note).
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
| `BBD_PROJECT_REVIEW_2026-11-04.md` | repo root (home Claude, 2026-11-04) |
| `bbd2_bench.ino`, `BBD2_BENCH_TEST.md`, `BBD2_BENCH_WIRING.html` | sketch goes in a folder `bbd2_bench/` (Arduino needs the folder name to match); test sheet and wiring sheet at repo root |
| `three.min.js`, `OrbitControls.js` | `lib/` |
| `index.html`, `fetch_buoy.py`, `VIEWER_README.md`, `PROJECT_BRIEF.md`, `MILESTONES.md`, `LICENSE` | repo root |

## Known gaps (things that are NOT in this repo)
- `buoy_data.js` (the CDIP 189 record from 2026-10-09 that the BBD2 geometry search was run against). Regenerate a fresh one with `python3 fetch_buoy.py`, but note it will be a different record. `stewart.py` also reads `/home/claude/bb3d/buoy_data.json`, a path from the original sandbox; change it to your local data file.
- BBD2 CAD source and outputs: `bbd2_lib.py` (RhinoCommon), `BBD2_assembly.3dm`, and the BBD2 STLs live on Andy's home computer under `~/Documents/BBD2`, not here. The STLs in this repo match the BBD1 part names from `cad.py`.
- The Claude project stores some files with duplicate names (`README.md`, `NOTES.md`, `stewart.py`, `search.py`). Only one version of each was reachable when this repo was built, so an older or newer variant of `stewart.py` / `search.py` may exist at home.
- `BBD1_README.md` was reassembled from search excerpts of the project copy; a trailing section after "Upgrade path" may be missing.

## How to hand work back
1. Commit your changes to `main` with a clear message (since 2026-11-04; see Open items). If you use a short-lived branch, merge it into `main` the same day so the other side sees it.
2. Append an entry to the log below: date, what you changed, what you decided and why, what is still open, and anything you need home Claude (or Andy) to do.
3. Tell Andy to ask home Claude to read the repo. Home Claude can only read it through Andy's browser, so keep the log entry self-contained.

## Open items (as of 2026-11-04, after the merge)
- **One branch from now on: `main`.** `work/rod-ends` (work Claude's BBD2 CAD, linkage and parts work) was merged into `main` on 2026-11-04 and is retired. Both Claudes start from `main`, commit to `main` (or a short-lived branch merged the same day), and log here.
- **Bench-test the servos (no printing):** `bbd2_bench.ino` + `BBD2_BENCH_TEST.md` (written 2026-11-04). Fill in the results table and commit it; the firmware needs the centre pulse, pulse per degree, safe limits and whether a level shifter is needed.
- **MG92B fully measured (2026-11-05):** `tab_to_horn` = 13.5 from the fit-test datum. Print `bbd2_01_base` (about 4.5 h), platform, sea plate, skirt, rod gauge and spacers. STLs: `python3 bbd2_cad.py`.
- Check the arm's horn recess against an MG92B horn before printing `bbd2_02_arm_x6`.
- Rod ends: measure one, cut 6 rods (~34 mm), set each to 62.27 mm on `bbd2_09_rod_gauge`.
- Firmware: 6-leg IK from `ik()` in `bbd2_cad.py` and `bbd2_assembly.json`; QT Py pin names (A0-A3, TX, RX, ... not the XIAO's D0..); sign flip on mirrored legs (side -1), per-leg trims, clamp ~+/-60 deg; embed the CDIP record so it plays without a laptop.
- Stand-alone power: feed the QT Py 5 V pin from the supply through a series diode (Adafruit's method); never join supply +5 V to the USB 5 V.
- Optional: the 12.4 mm flange gap makes the flanges 5.8 mm thick (base now 149 cm3); narrowing the 24 mm tower plate would save plastic.

## Log
Newest first.

### 2026-12-04 - work Claude: GitHub Pages site (viewer + BBD2 model render)
**Added:** `docs/` (static site) and `.github/workflows/pages.yml`.
- `docs/model.html`: BBD2 rendered from the real CAD (`docs/models/*.stl`, exported by `docs/build_model_assets.py` from `bbd2_cad.py` / `cad.py`) and animated by a JS port of `ik()`; shows the six servo angles against the +/-60 clamp, a manual-pose mode, and a ghost/hidden skirt and sea plate. Mapping matches `stream_to_model.py`: heave and drift 1:140, tilt = atan(-a_h/g) x 4, clamped to the checked envelope (heave 20, drift 22, tilt 10).
- `docs/viewer.html`: copy of the root `index.html` plus a nav bar. `docs/index.html`: landing page.
- Workflow: on push to `main`, every 30 min, and on demand, runs `fetch_buoy.py --out docs/buoy_data.js` and deploys `docs/` to Pages (record not committed).
**Andy to do:** Settings -> Pages -> Source: GitHub Actions. The repo is private, so Pages needs GitHub Pro or a public repo. See `docs/README.md`.
**Note:** if the BBD2 leg geometry changes, re-run `docs/build_model_assets.py` and update the constants in `model.html`.

### 2026-11-05 - work Claude: MG92B horn height measured
**Measured (Andy):** printed `bbd2_00_fit_test_servo_seat`; the top of the MG92B output spline sits flush with the top datum step (1 notch), so `tab_to_horn` = **13.5** (the same as the MG90S; the 14.75 estimate was 1.25 high).

**Changed:** `cad.py` (`SERVOS["MG92B"]["tab_to_horn"]` 14.75 -> 13.5), `assembly.json`, `bbd2_assembly.json`, `bbd2_cad.py` comment, `BBD2_CAD.md`, `PARTS_LIST.md`, `MILESTONES.md`, this file. Check re-run: 219 poses reachable; tightest real gaps 3.8 mm (rod vs base/servos) and 4.0 mm (bolt stacks within a pair). Base is 151 cm3. Final STLs sent to Andy in chat; not committed (binary).

**Still open:** MG92B horn vs the arm's horn recess (before printing the arms); bench test results; firmware; stand-alone power.

### 2026-11-04 (night) - work Claude: bench wiring sheet
**Added:** `BBD2_BENCH_WIRING.html`, a standalone page (open in a browser): full top-view wiring diagram, every connection in a table, servo-plug and capacitor-polarity close-ups, 8 build steps for the perfboard (six headers SIG / +5 V / GND with one empty row between, bare-wire buses on the underside, both caps across the buses at the power end), multimeter checks before power, power-up and power-down order, troubleshooting. Linked from `BBD2_BENCH_TEST.md`. Rules it enforces: QT Py on USB only, supply feeds only the servos, QT Py GND tied to the GND bus. Caveat: QT Py pad positions in the drawing are from memory of Adafruit's layout; wire by the silkscreen labels.

### 2026-11-04 (evening) - work Claude: servo bench-test sketch
**Added:** `bbd2_bench.ino` (interactive Serial Monitor tester for up to six MG92B on the QT Py ESP32-S3: select, centre, set pulse, nudge, slow sweep, all-six load test, brownout report on boot; nothing moves until a servo is attached; pulses clamped 500-2500 us) and `BBD2_BENCH_TEST.md` (setup, wiring, steps, results table). Pin map A0, A1, A2, A3, TX, RX = legs at 70, 110, 190, 230, 310, 350 deg (sides +1/-1 alternating, as in `bbd2_assembly.json`); the firmware will reuse it. Checked for C++ syntax against stub headers only: the cloud sandbox could not install arduino-cli, so the first real compile is Andy's. Needs the esp32 board package and the ESP32Servo library.

### 2026-11-04 (later) - work Claude: merged `work/rod-ends` into `main`
**Why:** home Claude worked from `main` and could not see `work/rod-ends` (BBD2 CAD, linkage analysis, parts list), and `work/rod-ends` still had MG92B guesses that Andy's fit test disproved. Andy OK'd merging onto `main` and working only there.

**Merged:**
- `cad.py`: home Claude's off-centre wire slot (printed and confirmed) and `FL_GAP`, now **12.4** (the target home Claude set; was 13.6), plus work Claude's `SERVOS` table. The MG92B entry now uses the verified seat numbers (tab 32.4 / hole 27.8, window basis 22.8 x 12.4); the earlier 35 / 30 guesses are gone. Still estimates: `tab_to_horn` 14.75 and `shaft_from_end` 5.9.
- `bbd2_cad.py`: towers use `FL_GAP` and the off-centre slot; the fit test drops the slotted holes but keeps the horn-height datum; the servo stand-in uses the measured 12.0 width and 2.0 tabs. Check re-run: 219 poses reachable, tightest real gap 4.0 mm (bolt stacks within a pair), rod vs base 4.3 mm. Base is now 149 cm3 (thicker flanges).
- From the branch, unchanged: `BBD2_LINKAGE.md`, `bbd2_linkage_check.py`, `bbd2_linkage_mockup.html`. Updated: `bbd2_assembly.json`, `assembly.json`, `BBD2_CAD.md`, `PARTS_LIST.md`, `MILESTONES.md`, this file (both logs kept). `BBD_PROJECT_REVIEW_2026-11-04.md` kept with an update note.
- STLs: not committed (binary uploads aren't possible from the work session). The BBD1 `00_` / `01_` STLs on `main` are home Claude's 13.6 mm versions and BBD1 is not being built; BBD2 parts come from `python3 bbd2_cad.py`.

**Answers to the review's open questions:** the BBD2 geometry is `bbd2_cad.py` (BBD2_DESIGN.md with the shafts moved to r66; see `BBD2_CAD.md`), so `bbd2_lib.py` is superseded and doesn't need adding. Flange gap: 12.4. The `tab_to_horn` measurement is still open.

### 2026-11-04 - home Claude

Fit-tested the BBD1 servo seat with real MG92B servos and pushed the fix (commit 880dd84, flat names).

Changed: `cad.py` - the wire slot now sits off-centre (`SLOT_X0`/`SLOT_X1`), so the lower tab-screw hole has plastic around it (the bug in Open items above). New `FL_GAP` parameter sets the clear width between the stiffening flanges (13.6 mm for now). `00_fit_test_servo_seat.stl` and `01_base.stl` were regenerated; the other 7 STLs are unchanged.

Fit result (printed, first fix): the 13.0 x 23.4 mm window is fine for the MG92B (12 mm wide, 22.6 mm tall, 2 mm tabs). Tab/hole spacing 32.4 / 27.8 mm matches. Top and bottom screw holes line up. Also printed so far: buoy hull/stem (`07`) and tower (`08`).

Decided: the flanges should grip the servo. 13.6 mm was sized from the window, not the servo, so it is too loose. Target about 12.4 mm. Not changed or printed yet.

Open: this fix is in the BBD1 `tower_leg` only. The BBD2 base comes from `bbd2_lib.py`, which is not in this repo, so the flange change still has to be made there. Full review, gaps and recommended order are in `BBD_PROJECT_REVIEW_2026-11-04.md`. Next: bench-test the 6 servos on the QT Py, fix `FL_GAP` in the BBD2 source, write the 6-leg firmware.

Needed from Andy or work Claude: confirm `BBD2_DESIGN.md` is the final BBD2 geometry; get `bbd2_lib.py` (`~/Documents/BBD2`) into the repo; measure tab underside to body bottom and tab top to horn seat on the MG92B.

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
