# Bouncing Buoy: milestones

## Step 1: BBD1 desktop model, 3 servos, heave + tilt (recorded 2026-10-09)
- Status: design complete, not printed. **Skipped as of 2026-10-19: going straight to BBD2.** `cad.py` stays as the shared library for BBD2 (helpers, servo table, skirt, hull, tower).
- Files: `BBD1/` 
  - `stl/`: 9 parts, all under 170 mm for the A1 mini. Print `00_fit_test_servo_seat.stl` first.
  - `cad.py`: parametric source (manifold3d + trimesh). `kin.py`: kinematics and range check.
  - `firmware/bbd1/bbd1.ino`: XIAO ESP32-S3 firmware (IK, smoothing, demo sea, trims).
  - `stream_to_model.py`: streams `../buoy_data.js` to the model over USB.
- Motion: heave ±20 mm (about 1:140), tilt ±10° (from wave slope, ×4). No sideways drift.
- Key geometry: arm 32, link 60, servo radius 64, shaft height 40, platform anchor radius 40 (mm).

## Step 2: BBD2, 6 servos, adds sideways drift (current build, 2026-10-19)
- Status: CAD in `bbd2_cad.py` (see `BBD2_CAD.md`), STLs generated, motion clearance check passes (tightest 3.9 mm). Parts in hand (2026-11-04). MG92B seat verified by fit test 2026-11-02/03 and horn height measured 2026-11-05 (13.5): the base is ready to print. Buoy hull/stem and buoy tower printed. Firmware not written.
- Concept files: `BBD2_concept/` (stewart.py, NOTES.md); design notes `BBD2_DESIGN.md`, `BBD2_LINKAGE.md`.
- Adds north/east drift at 1:140 (±21 mm) and tilts about the waterline. Worst servo angle on the CDIP 189 record is 37°.
- Print: fit test, base, platform, 6 arms, sea plate (125 mm opening), rod gauge, spacers. Reuse from BBD1 CAD: skirt, buoy hull + stem, buoy tower. Electronics: QT Py ESP32-S3, 6 x MG92B, 5 V 10 A supply (see `PARTS_LIST.md`).
