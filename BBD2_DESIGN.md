# BBD2 design (6-servo rotary Stewart), built 2026-10-13

CAD source: `bbd2_lib.py` (RhinoCommon, in ~/Documents/BBD2). Rhino model: `BBD2_assembly.3dm`. STLs in `stl/`.

## Why the layout changed
The original notes use tangential arms. With radial shafts the servo bodies land outside the 170 mm base, and the layout fails the harsh pose set. BBD2 uses radial arms instead: arms point inward, shafts are tangential, so the BBD1 `tower_leg` is reused (mirrored for every second servo).

## Parameters
- Arm a = 38, shaft radius 64, shaft height 38, stud radius 38 (uncrossed, same azimuth as its servo), Z0 = 99.464 (BBD1 buoy stem reused)
- Servo pairs at 90/210/330 deg +/- 20 deg, i.e. azimuths 70, 110(m), 190, 230(m), 310, 350(m)
- Rod ball-to-ball 62.62 mm; arm centre plane offset 5.7 mm
- Platform r 47 (was larger), sea plate hole r 62.6, skirt 80.3/82.7, base r 85
- Gap azimuths: 270 = QT Py pocket and USB gate, 150 = 8 mm power cable hole

## Changes to shared parts
Shaft height 30 -> 38, platform radius reduced to 47, sea plate hole 62.6, QT Py pocket reused. Skirt, hull and tower are reused unchanged.

## Fit results
- Zero part interferences at neutral (Rhino check)
- Harsh pose set (22 mm drift, +/-20 heave, 10 deg tilt) reachable
- Perfboard clearance 2.6 mm and platform edge margin about 4.7 mm at the extreme pose

## Found bug in BBD1
The BBD1 base lower tab-screw hole sits entirely inside the wire slot, leaving no plastic around it. Fixed in the BBD2 tower by offsetting the slot. Not yet fixed in the BBD1 base.

## Open
Fit-test print with real MG92B, firmware, pin map, rod-end dimensions.
