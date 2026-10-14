# Bouncing Buoy: milestones

## Step 1: BBD1 desktop model, 3 servos, heave + tilt (recorded 2026-10-09)
- Status: design complete, not yet printed.
- Files: `BBD1/` 
  - `stl/`: 9 parts, all under 170 mm for the A1 mini. Print `00_fit_test_servo_seat.stl` first.
  - `cad.py`: parametric source (manifold3d + trimesh). `kin.py`: kinematics and range check.
  - `firmware/bbd1/bbd1.ino`: XIAO ESP32-S3 firmware (IK, smoothing, demo sea, trims).
  - `stream_to_model.py`: streams `../buoy_data.js` to the model over USB.
- Motion: heave ±20 mm (about 1:140), tilt ±10° (from wave slope, ×4). No sideways drift.
- Key geometry: arm 32, link 60, servo radius 64, shaft height 40, platform anchor radius 40 (mm).

## Step 2: BBD2, 6 servos, adds sideways drift (in design)
- Status: concept and kinematics done, no STLs yet. Files: `BBD2_concept/` (stewart.py, NOTES.md).
- Adds north/east drift at 1:140 (±21 mm) and tilts about the waterline. Worst servo angle on the CDIP 189 record is 37°.
- Reprint: base, platform, 6 arms, sea plate (124 mm opening). Keep: skirt, buoy, XIAO, the 3 Step 1 servos, the streamer.
