# BBD2 concept: 6-servo rotary Stewart platform

Status: concept and kinematics only. No STLs yet.

The geometry was chosen by searching for the smallest worst-case servo angle over the full CDIP 189 record. It is shared by `stewart.py` and the mock-up.

- Servo arm a = 35 mm, rod (ball centre to ball centre) = 74.1 mm.
- Servo shafts at radius 60 mm, height 30 mm, in pairs at ±20° around 90°, 210° and 330°. Arms point tangentially away from their pair-mate.
- Platform ball studs at radius 44 mm, at c ± (60 − 14)°, which crosses them between the base pairs. The anchor plane sits at z = 99.5 mm, so it is the same height as BBD1 and the stem and hull are reused.
- Tilt pivots at the waterline (z = 150 mm).
- Scales: heave and drift 1:140, tilt from wave slope ×4 (capped at 10°), drift capped at 22 mm.
- Results:
  - CDIP 189 record: worst servo angle 37° (BBD1 on the same record: 39°).
  - ±20 mm heave only: 37°. ±25 mm drift only: 40°. 15° tilt only: 16°.
  - ±15 mm in x/y/z plus 10° tilt at the same time: 54°.
- Sea plate opening grows to r = 62 mm, from hull radius 38.6 + 21 mm drift + 2 mm clearance.
