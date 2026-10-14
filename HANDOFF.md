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

## Open items (as of 2026-10-14, after work Claude)
- Order parts per the refreshed `PARTS_LIST.md` (Adafruit $128.10 + Amazon $30.06 checked today; bolts, M2 screws, caps, perfboard, filament still unpriced).
- Print `00_fit_test_servo_seat` with the real servo (the parts list switched from MG90S to MG92B, whose tab and hole spacing is unverified), then build and calibrate BBD1.
- BBD1 base bug: the lower tab-screw hole sits inside the wire slot, leaving no plastic around it. Fixed in the BBD2 tower, not yet in the BBD1 base (`cad.py`, `tower_leg`).
- Rod ends: measure the Amazon parts on arrival (ball width, head dia, centre to thread end, thread depth, real swivel with spacers). Then update the CAD rod-end size (currently assumes ball width 5.4, head dia 8.5), add the 2.5 mm spacers, and fix the rod cut length (~34 mm estimate).
- BBD2 mounting side: confirm in `BBD2_assembly.3dm` that servo bodies point away from their pair-mate and the rod end bolts to the body side of the arm (see `BBD2_LINKAGE.md` section 4). Re-run the Rhino interference check at extreme poses, not only neutral.
- BBD2: fit-test print, firmware (6-leg rotary IK is not written; flip sign on mirrored servos, clamp angles since the MG92B has no stops), QT Py ESP32-S3 pin map.

## Log
Newest first.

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
