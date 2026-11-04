# Handoff: Bouncing Buoy, home Claude <-> work Claude

This repo is the shared drop box between two Claude sessions that cannot talk to each other directly:

- **Home Claude**: the claude.ai Project "Bouncing Buoy" on Andy's personal account. It holds the original project files and the design history.
- **Work Claude**: any Claude session on Andy's work computer. It reads this repo to pick up where home Claude left off, and writes its results back here.

Andy is the courier. He tells each side to look at the repo; neither Claude sees the other's chat.

## Read first
1. `PROJECT_BRIEF.md` - goal, parts of the project, next steps.
2. `MILESTONES.md` - where BBD1 and BBD2 stand.
3. `BBD2_DESIGN.md` - the newest design notes (2026-10-13). Where it conflicts with `BBD2_NOTES.md` (older concept), `BBD2_DESIGN.md` wins.
4. `PARTS_LIST.md` - current buy list.
5. The log at the bottom of this file.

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

## Open items (as of 2026-10-14)
- Print `00_fit_test_servo_seat` with the real servo (the parts list switched from MG90S to MG92B, whose tab and hole spacing is unverified), then build and calibrate BBD1. [2026-11-04: printed, MG92B fits, see log.]
- BBD1 base bug: the lower tab-screw hole sits inside the wire slot, leaving no plastic around it. Fixed in the BBD2 tower, not yet in the BBD1 base (`cad.py`, `tower_leg`). [2026-11-04: fixed in BBD1 `cad.py`, see log.]
- BBD2: fit-test print, firmware (6-leg rotary IK is not written), QT Py ESP32-S3 pin map, real rod-end dimensions (CAD assumes ball width 5.4, head dia 8.5).

## Log
Newest first.

### 2026-11-04 - home Claude

Fit-tested the BBD1 servo seat with real MG92B servos and pushed the fix (commit 880dd84, flat names).

Changed: `cad.py` - the wire slot now sits off-centre (`SLOT_X0`/`SLOT_X1`), so the lower tab-screw hole has plastic around it (the bug in Open items above). New `FL_GAP` parameter sets the clear width between the stiffening flanges (13.6 mm for now). `00_fit_test_servo_seat.stl` and `01_base.stl` were regenerated; the other 7 STLs are unchanged.

Fit result (printed, first fix): the 13.0 x 23.4 mm window is fine for the MG92B (12 mm wide, 22.6 mm tall, 2 mm tabs). Tab/hole spacing 32.4 / 27.8 mm matches. Top and bottom screw holes line up. Also printed so far: buoy hull/stem (`07`) and tower (`08`).

Decided: the flanges should grip the servo. 13.6 mm was sized from the window, not the servo, so it is too loose. Target about 12.4 mm. Not changed or printed yet.

Open: this fix is in the BBD1 `tower_leg` only. The BBD2 base comes from `bbd2_lib.py`, which is not in this repo, so the flange change still has to be made there. Full review, gaps and recommended order are in `BBD_PROJECT_REVIEW_2026-11-04.md`. Next: bench-test the 6 servos on the QT Py, fix `FL_GAP` in the BBD2 source, write the 6-leg firmware.

Needed from Andy or work Claude: confirm `BBD2_DESIGN.md` is the final BBD2 geometry; get `bbd2_lib.py` (`~/Documents/BBD2`) into the repo; measure tab underside to body bottom and tab top to horn seat on the MG92B.

### 2026-10-14 - home Claude
Created this repo from the Claude project: docs, BBD1 CAD/firmware/streamer, BBD2 concept scripts, the viewer, and the 9 STLs. No design changes.
