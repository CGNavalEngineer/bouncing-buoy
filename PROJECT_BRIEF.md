# Bouncing Buoy: project brief (start here)

Paste or upload this file when starting a new Claude project.

## Goal
A buoy that moves with real ocean motion, in the spirit of David Bowen's *tele-present water*. It starts as an on-screen 3D viewer, then a small desk model, and later a larger physical piece.

## What's in this folder
- `index.html` and `lib/`: a 3D buoy viewer (three.js r128, bundled, runs offline). It replays real buoy motion with a heave chart, a top-down track, sea-state stats and a scale check for a physical model. With no data file it falls back to a synthetic JONSWAP sea.
- `fetch_buoy.py`: standard library only. It pulls CDIP raw x/y/z displacement (Datawell Waverider, 1.28 Hz) over OPeNDAP ASCII from `thredds.cdip.ucsd.edu/thredds/dodsC/cdip/realtime/{stn}p1_xy.nc` and writes `buoy_data.js`. The default is CDIP 189 (Aunuu, American Samoa) with CDIP 196 (Guam) as fallback; `--auto` picks the liveliest exposed Pacific buoy and `--station NNN` picks one station.
- `BBD1/`: the step 1 desk model, which is designed and ready to print.
  - Mechanism: a 3-servo 3-RRS platform. Each leg is a servo arm (32 mm), then a printed link plus an M3 rod end (60 mm), then a ball joint under a 100 mm platform. Servo shafts sit at r=64 mm, z=40 mm; platform anchors at r=40 mm.
  - Motion: heave ±20 mm (about 1:140) and tilt ±10° (the wave slope, −a_horizontal/g, exaggerated about 4×). No sideways drift. The buoy is 1:40 (75 mm hull).
  - Files: `stl/` (9 parts, all ≤170 mm for an A1 mini; print `00_fit_test_servo_seat.stl` first), `cad.py` (parametric, uses manifold3d and trimesh), `kin.py`, `firmware/bbd1/bbd1.ino` (Seeed XIAO ESP32-S3), `stream_to_model.py` (sends `P heave roll pitch` over USB serial at 25 Hz; the firmware falls back to a synthetic sea after 3 s of silence), and a README with parts, print settings, assembly and calibration.
  - Hardware: 3 × MG90S, 3 × M3 rod ends, a 5 V 3 A supply for the servos (common ground) and a 1000 µF capacitor. About $45–55.
- `BBD2_concept/`: step 2, a 6-servo rotary Stewart platform that adds drift. It is at the concept and kinematics stage, with no STLs yet.
  - Geometry: arm 35 mm and rod 74.1 mm. Shafts at r=60 mm, z=30 mm, in pairs at ±20° around 90°, 210° and 330°. Platform studs at r=44 mm, at c±46°. The anchor plane is z=99.5 mm (same as BBD1).
  - Changes: reprint the base, the platform, 6 arms and the sea plate (124 mm opening). Keep the skirt, buoy, XIAO and streamer. Add 3 servos, 12 rod ends and a 5 V 5 A supply.

## Next steps
1. Print the fit test, then build and calibrate BBD1. Try a lycra "fabric sea" instead of the hard sea plate.
2. Generate the BBD2 STLs and firmware.
3. Stand-alone Wi-Fi: have the ESP32 fetch CDIP itself.
4. Add Gulf of Mexico stations through NDBC spectral synthesis (42019, 42020, 42035).
5. Schedule the fetch and auto-reload the viewer.
6. Pick a mechanism for a larger piece: cable winches (skycam style), a Stewart platform, or a Z axis plus a gantry.
