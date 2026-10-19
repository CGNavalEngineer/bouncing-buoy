"""Bouncing Buoy Desktop v1 (BBD1): 3-servo (3-RRS) heave + tilt platform.
All dimensions in mm. World frame: base top surface z=0, +z up.
Run: python3 cad.py  -> writes stl/*.stl and assembly.json
"""
import json, os, math
import numpy as np
import manifold3d as mf
from manifold3d import Manifold as M, CrossSection as CS
import trimesh

SEG = 96
mf.set_circular_segments(SEG) if hasattr(mf, "set_circular_segments") else None

# ---------------- key parameters (shared with firmware/ik.py) ----------------
P = dict(
    a=32.0,      # servo arm: shaft -> knee hinge
    L=60.0,      # link: knee hinge -> rod-end ball centre
    rs=64.0,     # servo shaft radius from centre
    hs=40.0,     # servo shaft height above base top
    rp=40.0,     # platform anchor radius
    d=5.0,       # tangential offset of the leg plane (link/rod-end plane)
    legs=[90.0, 210.0, 330.0],
)
Z0 = P["hs"] + math.sqrt(P["L"] ** 2 - (P["rp"] - (P["rs"] - P["a"])) ** 2)  # neutral anchor height
ROD_END = 13.0          # rod-end ball centre to end of printed link
LINK_PRINT = P["L"] - ROD_END
PLAT_UNDER = 8.0        # anchor -> platform underside
PLAT_T = 4.0
SEA_Z = 150.0           # waterline / sea-plate top
SEA_T = 3.0
HOLE_R = 51.0
SKIRT_RI, SKIRT_RO = 80.3, 82.7
BASE_R, BASE_T = 85.0, 4.0
HULL_BOTTOM = -8.0      # hull bottom relative to waterline
STEM_LEN = (SEA_Z + HULL_BOTTOM) - (Z0 + PLAT_UNDER + PLAT_T)
TOL = 0.3

def box(x0, x1, y0, y1, z0, z1):
    return M.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])

def cyl_z(r, z0, z1, x=0, y=0, seg=SEG):
    return M.cylinder(z1 - z0, r, r, seg).translate([x, y, z0])

def cyl_y(r, y0, y1, x=0, z=0, seg=48):
    # cylinder along +y from y0 to y1
    return M.cylinder(y1 - y0, r, r, seg).rotate([-90, 0, 0]).translate([x, y0, z])

def tube(ri, ro, z0, z1, seg=SEG*2):
    return cyl_z(ro, z0, z1, seg=seg) - cyl_z(ri, z0 - 1, z1 + 1, seg=seg)

def save(man, name):
    mesh = man.to_mesh()
    tm = trimesh.Trimesh(np.asarray(mesh.vert_properties)[:, :3], np.asarray(mesh.tri_verts), process=True)
    os.makedirs("stl", exist_ok=True)
    tm.export(f"stl/{name}.stl")
    return tm

# ---------------- servo ----------------
# Mounted on its side: shaft axis = tangential (+y in leg frame), long body axis vertical,
# shaft near the top end. Tabs rest on the +y face of the tower plate.
# tab_to_horn: tab underside -> top of output spline (where the horn seats). The arm's
# underside sits at y = 0, so the plate face is placed at y = -tab_to_horn and the leg
# plane (P["d"]) and all kinematics stay the same whichever servo is fitted.
SERVOS = {
    # original design values
    "MG90S": dict(L=22.8, W=12.4, tab_span=32.4, hole_span=27.8, shaft_from_end=5.9, tab_to_horn=13.5),
    # TowerPro MG92B (Adafruit 2307), 2026-10-19. ESTIMATES until measured with calipers:
    # published figures disagree (body 22.0/22.6/22.8, over tabs 35/36, 20 vs 25 spline).
    # L, W from TowerPro "22.8x12x31"; tab_span from TowerPro "A 35"; hole_span assumes holes
    # 2.5 mm in from the tab ends; tab_to_horn assumes the extra 2.5 mm of height vs the
    # MG90S is split evenly above/below the tabs. 00_fit_test_servo_seat checks all three.
    "MG92B": dict(L=22.8, W=12.0, tab_span=35.0, hole_span=30.0, shaft_from_end=5.9, tab_to_horn=14.75),
}
SERVO = "MG92B"
SV = SERVOS[SERVO]
PLATE_Y1 = -SV["tab_to_horn"]   # +y face of tower plate (tab seat)
PLATE_Y0 = PLATE_Y1 - 4.0
HOLE_SLOT = 0.0                 # extra screw-hole length along z (fit test uses a slot)

def tower_leg(hole_slot=None):
    hole_slot = HOLE_SLOT if hole_slot is None else hole_slot
    x0, x1 = P["rs"] - 12, P["rs"] + 12
    top = P["hs"] + SV["shaft_from_end"]           # body top
    bot = top - SV["L"]
    zc = (top + bot) / 2
    plate = box(x0, x1, PLATE_Y0, PLATE_Y1, 0, 54)
    fl1 = box(x0, x0 + 3, PLATE_Y0 - 13, PLATE_Y1, 0, 54)
    fl2 = box(x1 - 3, x1, PLATE_Y0 - 13, PLATE_Y1, 0, 54)
    foot = box(x0, x1, PLATE_Y0 - 13, PLATE_Y1 + 6, 0, 3)   # wide foot for stiffness
    t = plate + fl1 + fl2 + foot
    win = box(P["rs"] - SV["W"]/2 - TOL, P["rs"] + SV["W"]/2 + TOL, PLATE_Y0 - 20, PLATE_Y1 + 10,
              bot - TOL, top + TOL)
    t = t - win
    for sgn in (-1, 1):
        z_in, z_out = zc + sgn * (SV["hole_span"] / 2 - hole_slot / 2), zc + sgn * (SV["hole_span"] / 2 + hole_slot / 2)
        hole = cyl_y(0.85, PLATE_Y0 - 1, PLATE_Y1 + 1, x=P["rs"], z=z_in, seg=24)
        if hole_slot > 0:
            hole = M.batch_hull([hole, cyl_y(0.85, PLATE_Y0 - 1, PLATE_Y1 + 1, x=P["rs"], z=z_out, seg=24)])
        t = t - hole
    # wire slot below the window so the servo lead can pass. It stays behind the plate
    # (y < PLATE_Y0): the lead leaves the case below the tabs, and cutting the slot through
    # the plate left the lower tab-screw hole with no plastic around it (BBD1 bug, 2026-10-13).
    t = t - box(P["rs"] - 3, P["rs"] + 3, PLATE_Y0 - 20, PLATE_Y0, bot - 6, bot)
    return t

def rot_leg(man, phi):
    return man.rotate([0, 0, phi])

def base():
    b = cyl_z(BASE_R, -BASE_T, 0)
    b = b + tube(78.5, 80.0, 0, 5)                      # skirt locating lip
    keep = cyl_z(78.0, -0.5, 60, seg=192)
    for phi in P["legs"]:
        b = b + (rot_leg(tower_leg(), phi) ^ keep)
    # controller pocket at azimuth 270 (USB facing outward). Sized for the XIAO ESP32-S3
    # (21 x 17.5); the QT Py ESP32-S3 (21.8 x 17.8) also fits the 18.8 x 23.5 opening.
    xiao = box(-9.4 - 2, 9.4 + 2, -48, -24, 0, 5) - box(-9.4, 9.4, -46.5, -23, 1.2, 6)
    xiao = xiao - box(-5, 5, -50, -45, 2.0, 6)          # USB-C opening
    b = b + xiao
    # 4 posts for a 30x40 mm perfboard (screw M2), centred at origin
    for sx in (-13, 13):
        for sy in (-6, 30):
            b = b + (cyl_z(3, 0, 6, sx, sy - 12) - cyl_z(0.9, 0, 7, sx, sy - 12, seg=24))
    # cable notch and rubber-foot dimples underneath
    for a in (30, 150, 270):
        x, y = 70 * math.cos(math.radians(a)), 70 * math.sin(math.radians(a))
        b = b - cyl_z(5.2, -BASE_T - 1, -BASE_T + 1, x, y)
    return b

def arm():
    a = P["a"]
    prof = CS.batch_hull([CS.circle(7.5, 64), CS.circle(5.0, 64).translate([a, 0])])
    arm = prof.extrude(5.0)
    arm = arm - cyl_z(2.8, -1, 6, 0, 0, 32)                          # horn screw access
    horn = CS.batch_hull([CS.circle(3.7, 48), CS.circle(2.3, 48).translate([18.5, 0])])
    arm = arm - horn.extrude(1.8).translate([0, 0, -0.01])            # stock single-arm horn recess
    for xx in (10.0, 14.0):
        arm = arm - cyl_z(0.75, -1, 6, xx, 0, 16)                     # M2 self-tapper pilots
    arm = arm - cyl_z(1.6, -1, 6, a, 0, 32)                           # knee hinge M3
    return arm

def link():
    n = LINK_PRINT
    prof = CS.batch_hull([CS.circle(4.5, 48), CS.square([8, 0.01]).translate([-4, n - 0.01])])
    lk = prof.extrude(5.0)
    lk = lk - cyl_z(1.6, -1, 6, 0, 0, 32)                             # knee hinge M3
    # axial pilot for an M3 set screw / threaded stud that carries the rod end
    lk = lk - M.cylinder(11, 1.25, 1.25, 24).rotate([-90, 0, 0]).translate([0, n - 10, 2.5])
    return lk

def platform():
    # local frame: anchors at z=0, flat top face at z = PLAT_UNDER + PLAT_T
    zt = PLAT_UNDER + PLAT_T
    p = cyl_z(50, PLAT_UNDER, zt)
    for k in range(3):
        a = math.radians(30 + 120 * k)
        p = p - cyl_z(10, PLAT_UNDER - 1, zt + 1, 22 * math.cos(a), 22 * math.sin(a))
    # centre boss (below the plate) + pin hole for buoy stem
    p = p + cyl_z(8, PLAT_UNDER - 8, PLAT_UNDER)
    p = p - cyl_z(3.15, PLAT_UNDER - 9, zt + 1, seg=48)
    p = p - cyl_y(1.25, -10, 0, x=0, z=PLAT_UNDER - 4).rotate([0, 0, 90])   # set-screw pilot
    for phi in P["legs"]:
        lug = M.batch_hull([box(P["rp"] - 5, P["rp"] + 5, P["d"] + 2.7, P["d"] + 6.5, PLAT_UNDER - 1, PLAT_UNDER),
                            cyl_y(5, P["d"] + 2.7, P["d"] + 6.5, x=P["rp"], z=0)])
        lug = lug - cyl_y(1.6, P["d"], P["d"] + 8, x=P["rp"], z=0, seg=32)
        p = p + rot_leg(lug, phi)
    return p

def skirt():
    s = tube(SKIRT_RI, SKIRT_RO, 0, SEA_Z - SEA_T, seg=192)
    s = s + tube(SKIRT_RI, 81.3, SEA_Z - SEA_T - 0.01, SEA_Z - SEA_T + 1.4, seg=192)   # key lip for the sea plate
    # USB cable gate at 270deg, DC barrel jack hole at 150deg
    s = s - box(-8, 8, -90, -75, 0, 14)
    a = math.radians(150)
    jack = M.cylinder(20, 4.0, 4.0, 32).rotate([0, 90, 0]).translate([72, 0, 22]).rotate([0, 0, 150])
    s = s - jack
    return s

def sea_plate():
    ring = CS.circle(83.0, 192) - CS.circle(HOLE_R, 128)
    sp = ring.extrude(SEA_T).refine_to_length(1.6)
    def w(v):
        x, y, z = v
        f = z / SEA_T
        h = (0.9 * math.sin(0.11 * x + 0.05 * y) + 0.6 * math.sin(0.07 * x - 0.13 * y + 1.3)
             + 0.35 * math.sin(0.23 * y + 0.17 * x + 0.4))
        return [x, y, z + f * 0.9 * h + 0.0]
    sp = sp.warp(w).translate([0, 0, SEA_Z - SEA_T])
    sp = sp - tube(80.0, 81.6, SEA_Z - SEA_T - 1, SEA_Z - SEA_T + 1.6)   # groove that keys onto the skirt lip
    return sp

def hull():
    # revolve profile in (r, z), waterline z=0. Printed deck-down.
    pts = [(0, HULL_BOTTOM), (12, HULL_BOTTOM), (36.2, -3.2), (37.5, -2.0), (37.5, 5.5),
           (36.6, 7.4), (35.0, 8.6), (33.5, 9.0), (0, 9.0)]
    prof = CS([[list(p) for p in pts]])
    h = prof.revolve(160)
    # rub rail
    h = h + (CS.circle(38.6, 160) - CS.circle(37.0, 160)).extrude(2.0).translate([0, 0, 1.0])
    # mast socket in the deck
    h = h - cyl_z(5.15, 4.0, 10, seg=48)
    # hatch detail on deck
    for k in range(2):
        a = math.radians(45 + 180 * k)
        h = h - cyl_z(4.0, 8.4, 9.5, 24 * math.cos(a), 24 * math.sin(a), 40)   # recessed hatches (deck stays flat)
    # stem + pin into platform boss
    stem = cyl_z(5, HULL_BOTTOM - STEM_LEN, HULL_BOTTOM + 0.5, seg=48)
    pin = cyl_z(3.0, HULL_BOTTOM - STEM_LEN - (PLAT_T + 8) + 0.4, HULL_BOTTOM - STEM_LEN + 0.01, seg=48)
    return h + stem + pin

def tower():
    # local frame: z=0 at deck; peg below
    t = cyl_z(5.0, -4.8, 0.01, seg=48)                    # peg into hull socket
    t = t + cyl_z(13, 0, 2.4)                             # base ring
    top_z, leg_r0, leg_r1 = 40.0, 12.5, 4.5
    for k in range(3):
        a = math.radians(90 + 120 * k)
        p0 = np.array([leg_r0 * math.cos(a), leg_r0 * math.sin(a), 1.7])
        p1 = np.array([leg_r1 * math.cos(a), leg_r1 * math.sin(a), top_z])
        t = t + M.batch_hull([M.sphere(1.6, 16).translate(p0.tolist()), M.sphere(1.6, 16).translate(p1.tolist())])
        # solar panel on each face (between legs), leaning 20deg
        b = math.radians(150 + 120 * k)
        pan = box(-6.5, 6.5, -0.7, 0.7, 0, 11).rotate([20, 0, 0]).translate([0, 0, 0])
        pan = pan.rotate([0, 0, math.degrees(b) - 90]).translate([9.2 * math.cos(b), 9.2 * math.sin(b), 13])
        t = t + pan
    # top deck: cone underside for support-free printing
    t = t + M.cylinder(4.5, 4.0, 8.5, 48).translate([0, 0, top_z - 4.5]) + cyl_z(8.5, top_z, top_z + 1.6)
    t = t + cyl_z(1.4, top_z, top_z + 16, seg=24)          # mast
    t = t + cyl_z(2.8, top_z + 16, top_z + 20, seg=32)     # light housing
    t = t + M.cylinder(2.0, 2.8, 0.8, 32).translate([0, 0, top_z + 20])
    t = t + box(-7, 7, -0.8, 0.8, top_z + 10, top_z + 11.6)   # anemometer cross-arm
    for s in (-1, 1):
        t = t + cyl_z(1.6, top_z + 11.6, top_z + 14, s * 7, 0, 20)
    return t

def fit_test():
    """Servo seat to print first (~15 min). For the MG92B it also measures the three
    estimated numbers before the base is printed:
      - screw holes are slotted (hole_span 28.0-32.0 mm) so the tabs always screw down;
        note where in the slots the screws land.
      - horn-height datum: a stepped fin beside the servo, steps at tab_to_horn 13.5 /
        14.75 / 16.0 mm (1 / 2 / 3 notches). The step flush with the top of the output
        spline is the real tab_to_horn. The middle step is the design value.
      - the wire slot is behind the plate (bug fix), check the lead passes.
    """
    t = tower_leg(hole_slot=2.0 if SERVO != "MG90S" else 0.0).translate([-P["rs"], 0, 0])
    t = t + box(-14, 14, -33, -4, 0, 2.0)
    # datum fin rising in +y from the plate face, beside the window (x = +8 .. +11)
    steps = [13.5, 14.75, 16.0]
    zc = P["hs"] + SV["shaft_from_end"] - SV["L"] / 2
    for k, ttoh in enumerate(steps):
        y_top = PLATE_Y1 + ttoh                     # horn-seat plane for this step
        z0, z1 = zc + 4 - 6 * k, zc + 10 - 6 * k     # each step a 6 mm band, top step highest
        fin = box(8.0, 11.0, PLATE_Y1 - 0.01, y_top, z0, z1)
        for n in range(k + 1):                       # 1/2/3 notches on the step face
            fin = fin - box(8.6 + 0.9 * n, 9.1 + 0.9 * n, y_top - 0.6, y_top + 0.1, z0 - 0.1, z1 + 0.1)
        t = t + fin
    # support rib under the fin back to the foot so it prints without supports
    t = t + box(8.0, 11.0, PLATE_Y1 - 0.01, PLATE_Y1 + 13.5, 0, zc + 4 - 12)
    return t

if __name__ == "__main__":
    parts = {}
    parts["01_base"] = base()
    parts["02_arm_x3"] = arm()
    parts["03_link_x3"] = link()
    parts["04_platform"] = platform()
    parts["05_skirt"] = skirt()
    parts["06_sea_plate"] = sea_plate()
    parts["07_buoy_hull_stem"] = hull()
    parts["08_buoy_tower"] = tower()
    parts["00_fit_test_servo_seat"] = fit_test()
    report = {}
    for k, v in parts.items():
        tm = save(v, k)
        ext = tm.bounds[1] - tm.bounds[0]
        report[k] = dict(watertight=bool(tm.is_watertight), extent=[round(e, 1) for e in ext],
                         vol_cm3=round(tm.volume / 1000, 1))
        print(k, report[k])
    json.dump(dict(SERVO=SERVO, SV=SV, P=P, Z0=Z0, STEM_LEN=STEM_LEN, PLAT_UNDER=PLAT_UNDER, PLAT_T=PLAT_T, SEA_Z=SEA_Z,
                   PLATE_Y1=PLATE_Y1, ROD_END=ROD_END), open("assembly.json", "w"), indent=1)
    print("Z0", Z0, "stem", STEM_LEN)
