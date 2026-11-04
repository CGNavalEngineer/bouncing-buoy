"""Bouncing Buoy Desktop v2 (BBD2): 6-servo rotary Stewart platform, heave + tilt + drift.

Written by work Claude 2026-10-19. Supersedes the Rhino model (bbd2_lib.py) as the
build source; geometry follows BBD2_DESIGN.md / BBD2_LINKAGE.md except where noted.
All dimensions in mm. World frame: base top surface z=0, +z up.

Run (needs manifold3d, trimesh, numpy; cad.py from BBD1 in the same folder):
    python3 bbd2_cad.py            -> stl/bbd2_*.stl, bbd2_assembly.json
    python3 bbd2_cad.py --check    -> also runs the motion clearance check

Layout changes vs BBD2_DESIGN.md (2026-10-19, for clearance; see BBD2_LINKAGE.md):
  - shaft radius 64 -> 66, so rod 62.62 -> 62.27 ball to ball
  - servo bodies point away from their pair-mate; each rod end bolts to the
    body side of its arm with a 4.3 mm inner spacer (rod plane 6.8 mm off the
    shaft plane, toward the outside of the pair)
Reused unchanged from BBD1 (cad.py): skirt, buoy hull + stem, buoy tower.
Sea plate regenerated with the wider BBD2 opening.

2026-11-04 merge with home Claude's fit test: MG92B uses the verified MG90S seat numbers,
the towers take cad.py's FL_GAP (12.4, flanges grip the servo) and its off-centre wire slot
(the version Andy printed and confirmed), and the fit test drops the slotted holes.
"""
import json, math, os, sys
import numpy as np
from manifold3d import Manifold as M, CrossSection as CS
import trimesh

import cad as bbd1                      # BBD1 helpers, servo table, skirt / hull / tower

box, cyl_z, cyl_y, tube = bbd1.box, bbd1.cyl_z, bbd1.cyl_y, bbd1.tube
SV = bbd1.SV                            # servo table entry (MG92B; tab_to_horn still an estimate)
TOL = bbd1.TOL

# ---------------- key parameters (shared with firmware) ----------------
P = dict(
    a=38.0,          # servo arm: shaft -> rod-end bolt
    rs=66.0,         # servo shaft radius
    hs=38.0,         # servo shaft height above base top
    rp=38.0,         # platform rod-end ball radius (same azimuth as its servo)
    beta=20.0,       # half-angle of each servo pair
    pairs=[90.0, 210.0, 330.0],
    off=6.8,         # rod plane offset from shaft plane, toward the servo body side
)
Z0 = bbd1.Z0                            # anchor plane, same as BBD1 so hull/stem are reused
S = math.hypot(P["rp"] - (P["rs"] - P["a"]), Z0 - P["hs"])   # rod length, ball to ball
ZW = bbd1.SEA_Z                         # waterline / tilt pivot
PLAT_UNDER, PLAT_T, PLAT_R = 8.0, 4.0, 47.0
SEA_HOLE_R = 62.6
ARM_T = 5.0
SPACER_IN, SPACER_OUT, SPACER_OD = 4.3, 2.5, 5.0
BALL_W = 5.0                            # rod-end ball width (measure the Amazon parts)


def legs():
    """[(azimuth deg, side)] side=+1: horn faces +tangent (increasing azimuth)."""
    out = []
    for c in P["pairs"]:
        out.append((c - P["beta"], +1))    # pair-mate is at higher azimuth
        out.append((c + P["beta"], -1))
    return out


def place(man, phi, side):
    """Leg-frame part (x radial, +y toward pair-mate) -> world."""
    if side < 0:
        man = man.mirror([0, 1, 0])
    return man.rotate([0, 0, phi])


def save(man, name):
    mesh = man.to_mesh()
    # process=False: manifold output is already clean; trimesh's vertex merge can break thin warped parts
    tm = trimesh.Trimesh(np.asarray(mesh.vert_properties)[:, :3], np.asarray(mesh.tri_verts), process=False)
    os.makedirs("stl", exist_ok=True)
    tm.export(f"stl/{name}.stl")
    return tm


# ---------------- servo tower (leg frame) ----------------
# Same seat as BBD1 cad.py tower_leg: servo on its side, shaft along +y (toward the
# pair-mate), long body axis vertical, tabs on the +y face of the plate, plate face at
# y = -tab_to_horn so the horn seats at y = 0. Flanges FL_GAP apart grip the body; the
# wire slot is off-centre (radially outward) so the lower screw hole keeps its plastic.
def tower_leg(hole_slot=0.0):
    rs, hs = P["rs"], P["hs"]
    y1 = -SV["tab_to_horn"]
    y0 = y1 - 4.0
    x0, x1 = rs - 12, rs + 12
    top = hs + SV["shaft_from_end"]
    bot = top - SV["L"]
    zc = (top + bot) / 2
    h = zc + SV["tab_span"] / 2 + 3.0                     # plate a little above the upper tab
    ft = (x1 - x0 - bbd1.FL_GAP) / 2                     # flange thickness; inner faces FL_GAP apart
    t = box(x0, x1, y0, y1, 0, h)
    t = t + box(x0, x0 + ft, y0 - 13, y1, 0, h) + box(x1 - ft, x1, y0 - 13, y1, 0, h)
    t = t + box(x0, x1, y0 - 13, y1 + 6, 0, 3)
    t = t - box(rs - SV["W"] / 2 - TOL, rs + SV["W"] / 2 + TOL, y0 - 20, y1 + 10, bot - TOL, top + TOL)
    for sgn in (-1, 1):
        zi = zc + sgn * (SV["hole_span"] / 2 - hole_slot / 2)
        zo = zc + sgn * (SV["hole_span"] / 2 + hole_slot / 2)
        hole = cyl_y(0.85, y0 - 1, y1 + 1, x=rs, z=zi, seg=24)
        if hole_slot > 0:
            hole = M.batch_hull([hole, cyl_y(0.85, y0 - 1, y1 + 1, x=rs, z=zo, seg=24)])
        t = t - hole
    t = t - box(rs + bbd1.SLOT_X0, rs + bbd1.SLOT_X1, y0 - 20, y1 + 10, bot - 6, bot)   # wire slot
    return t


# ---------------- printed parts ----------------
def base():
    b = cyl_z(bbd1.BASE_R, -bbd1.BASE_T, 0)
    b = b + tube(78.5, 80.0, 0, 5)                       # skirt locating lip
    keep = cyl_z(78.0, -0.5, 70, seg=192)
    tl = tower_leg()
    for phi, side in legs():
        b = b + (place(tl, phi, side) ^ keep)
    # QT Py ESP32-S3 pocket at azimuth 270, USB-C facing out through the skirt gate
    q = box(-9.4 - 2, 9.4 + 2, -48, -24, 0, 5) - box(-9.4, 9.4, -46.5, -23, 1.2, 6)
    q = q - box(-5, 5, -50, -45, 2.0, 6)
    b = b + q
    # 4 posts for the 30 x 40 mm perfboard (M2), centred
    for sx in (-13, 13):
        for sy in (-6, 30):
            b = b + (cyl_z(3, 0, 6, sx, sy - 12) - cyl_z(0.9, 0, 7, sx, sy - 12, seg=24))
    for a in (30, 150, 270):                             # rubber-foot dimples
        b = b - cyl_z(5.2, -bbd1.BASE_T - 1, -bbd1.BASE_T + 1, 70 * math.cos(math.radians(a)),
                      70 * math.sin(math.radians(a)))
    return b


def arm():
    """Printed flat. Horn recess on the bottom face (servo side), M3 rod-end bolt at x = a.
    Horn recess is sized for the MG90S single-arm horn: check against the MG92B horn."""
    a = P["a"]
    prof = CS.batch_hull([CS.circle(7.5, 64), CS.circle(5.0, 64).translate([a, 0])])
    m = prof.extrude(ARM_T)
    m = m - cyl_z(2.8, -1, ARM_T + 1, 0, 0, 32)                     # horn screw access
    horn = CS.batch_hull([CS.circle(3.7, 48), CS.circle(2.3, 48).translate([18.5, 0])])
    m = m - horn.extrude(1.8).translate([0, 0, -0.01])               # horn recess
    for xx in (10.0, 14.0):
        m = m - cyl_z(0.75, -1, ARM_T + 1, xx, 0, 16)                # M2 pilots into the horn
    m = m - cyl_z(1.6, -1, ARM_T + 1, a, 0, 32)                      # M3 rod-end bolt
    return m


def platform():
    """Local frame: rod-end balls at z = 0 (anchor plane), plate top at PLAT_UNDER + PLAT_T.
    Lugs hang under the plate on the pair-mate side of each ball."""
    zt = PLAT_UNDER + PLAT_T
    p = cyl_z(PLAT_R, PLAT_UNDER, zt)
    for k in range(3):                                               # lightening holes in the gaps
        a = math.radians(30 + 120 * k)
        p = p - cyl_z(9, PLAT_UNDER - 1, zt + 1, 20 * math.cos(a), 20 * math.sin(a))
    p = p + cyl_z(8, PLAT_UNDER - 8, PLAT_UNDER)                     # stem boss
    p = p - cyl_z(3.15, PLAT_UNDER - 9, zt + 1, seg=48)
    p = p - cyl_y(1.25, -10, 0, x=0, z=PLAT_UNDER - 4).rotate([0, 0, 90])   # set-screw pilot
    yb = -P["off"]                                                   # ball plane (leg frame)
    ly0 = yb + BALL_W / 2 + SPACER_OUT                               # lug inner face
    for phi, side in legs():
        lug = M.batch_hull([box(P["rp"] - 5, P["rp"] + 5, ly0, ly0 + 4, PLAT_UNDER - 1, PLAT_UNDER),
                            cyl_y(5, ly0, ly0 + 4, x=P["rp"], z=0)])
        lug = lug - cyl_y(1.6, ly0 - 1, ly0 + 5, x=P["rp"], z=0, seg=32)
        p = p + place(lug, phi, side)
    return p


def sea_plate():
    old = bbd1.HOLE_R
    bbd1.HOLE_R = SEA_HOLE_R
    try:
        return bbd1.sea_plate()
    finally:
        bbd1.HOLE_R = old


def spacers():
    """7 inner (4.3 long, 1 spare) + 23 outer (2.5 long, 5 spare), on one plate."""
    out = M()
    lens = [SPACER_IN] * 7 + [SPACER_OUT] * 23
    for i, h in enumerate(lens):
        x, y = (i % 6) * 8.0, (i // 6) * 8.0
        out = out + (cyl_z(SPACER_OD / 2, 0, h, x, y, 32) - cyl_z(1.65, -1, h + 1, x, y, 24))
    return out


def rod_gauge():
    """Bolt both rod ends to this bar, set the rod, tighten the jam nuts: all six match."""
    g = box(-6, S + 6, -6, 6, 0, 5)
    for x in (0.0, S):
        g = g - cyl_z(1.6, -1, 6, x, 0, 32)
    g = g - box(9, S - 9, -2.5, 2.5, 2.0, 6)         # relief so the rod and jam nuts lie flat
    return g


def fit_test():
    """One MG92B seat, identical to the base towers, plus a stepped horn-height datum
    (tab_to_horn 13.5 / 14.75 / 16.0, 1/2/3 notches). With the horn off, lay a straightedge
    across the top of the output spline: the step it sits flush with is tab_to_horn."""
    rs = P["rs"]
    t = tower_leg().translate([-rs, 0, 0]) + box(-14, 14, -33, -4, 0, 2.0)
    y1 = -SV["tab_to_horn"]
    zc = P["hs"] + SV["shaft_from_end"] - SV["L"] / 2
    for k, ttoh in enumerate([13.5, 14.75, 16.0]):
        y_top = y1 + ttoh
        z0, z1 = zc + 4 - 6 * k, zc + 10 - 6 * k
        fin = box(8.0, 11.0, y1 - 0.01, y_top, z0, z1)
        for n in range(k + 1):
            fin = fin - box(8.6 + 0.9 * n, 9.1 + 0.9 * n, y_top - 0.6, y_top + 0.1, z0 - 0.1, z1 + 0.1)
        t = t + fin
    t = t + box(8.0, 11.0, y1 - 0.01, y1 + 13.5, 0, zc + 4 - 12)
    return t


# ---------------- kinematics (world frame, same convention as bbd2_linkage_check.py) ----------------
def Rm(rx, ry):
    cx, sx, cy, sy = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry)
    return np.array([[cy, sx * sy, cx * sy], [0, cx, -sx], [-sy, sx * cy, cx * cy]])


def ik(pose):
    """pose = (east, north, heave mm, rx, ry rad). Returns per-leg dicts or None."""
    x, y, z, rx, ry = pose
    R = Rm(rx, ry)
    c = np.array([0, 0, ZW - Z0])
    T = np.array([x, y, Z0 + z])
    out = []
    for phi, side in legs():
        f = math.radians(phi)
        r = np.array([math.cos(f), math.sin(f), 0])
        m = side * np.array([-math.sin(f), math.cos(f), 0])      # toward pair-mate
        Bp = P["rs"] * r + [0, 0, P["hs"]] - P["off"] * m
        Pl = P["rp"] * r - P["off"] * m
        Q = T + c + R @ (Pl - c)
        L = Q - Bp
        uu, w = -(L @ r), L[2]
        g = (L @ L + P["a"] ** 2 - S ** 2) / (2 * P["a"])
        rr = math.hypot(uu, w)
        if abs(g / rr) > 1:
            return None
        th = math.asin(g / rr) - math.atan2(uu, w)
        out.append(dict(phi=phi, side=side, th=th, r=r, m=m, Q=Q, R=R,
                        H=Bp + P["a"] * (-math.cos(th) * r + math.sin(th) * np.array([0, 0, 1]))))
    return out, R, T


def platform_xform(R, T):
    c = np.array([0, 0, ZW - Z0])
    A = np.eye(4)
    A[:3, :3] = R
    A[:3, 3] = T + c - R @ c
    return A


def moving_parts(pose):
    """Solids for one pose: per leg (arm, joint stack, rod + rod ends), plus the platform."""
    sol = ik(pose)
    if sol is None:
        return None
    L, R, T = sol
    plat = platform()
    A = platform_xform(R, T)
    plat = plat.transform(A[:3, :].tolist())
    legs_out = []
    for q in L:
        phi, side, th = q["phi"], q["side"], q["th"]
        # arm in leg frame: x radial, rotates about +y at (rs, 0, hs); plate y in [0, ARM_T]
        # extrusion z in [0, ARM_T] -> y in [0, ARM_T]; horn recess (z = 0 face) -> y = 0, facing the servo
        a_lf = arm().rotate([-90, 0, 0]).mirror([1, 0, 0])          # tip toward the centre (-x)
        a_lf = a_lf.rotate([0, math.degrees(th), 0]).translate([P["rs"], 0, P["hs"]])
        # joint stack: ball + inner spacer + arm + bolt head (r 2.9), then outer spacer + nyloc + tail (r 3.2)
        stack = cyl_y(2.9, -P["off"] - BALL_W / 2, ARM_T + 2.0, x=P["rs"] - P["a"], z=P["hs"])
        stack = stack + cyl_y(3.2, -P["off"] - BALL_W / 2 - SPACER_OUT - 4.0 - 1.2, -P["off"],
                              x=P["rs"] - P["a"], z=P["hs"])
        # rotate the stack with the arm tip
        stack = stack.translate([-P["rs"], 0, -P["hs"]]).rotate([0, math.degrees(th), 0]).translate([P["rs"], 0, P["hs"]])
        a_w = place(a_lf, phi, side)
        s_w = place(stack, phi, side)
        H, Q = q["H"], q["Q"]
        e = (Q - H) / np.linalg.norm(Q - H)
        rod = capsule(H, Q, 3.0) + capsule(H, H + 22 * e, 4.9) + capsule(Q, Q - 22 * e, 4.9)
        legs_out.append(dict(arm=a_w, stack=s_w, rod=rod))
    return legs_out, plat


def servos():
    """Static MG92B stand-ins (body + tabs + spline) in all six towers, for the check."""
    rs, hs = P["rs"], P["hs"]
    y1 = -SV["tab_to_horn"]
    top = hs + SV["shaft_from_end"]
    bot = top - SV["L"]
    zc = (top + bot) / 2
    w = 12.0                                             # measured MG92B body width
    body = box(rs - w / 2, rs + w / 2, y1 - 16.25, y1 + SV["tab_to_horn"] - 4.0, bot, top)
    tabs = box(rs - w / 2, rs + w / 2, y1, y1 + 2.0, zc - SV["tab_span"] / 2, zc + SV["tab_span"] / 2)
    spl = cyl_y(2.4, -4.0, -0.2, x=rs, z=hs)
    one = body + tabs + spl
    out = M()
    for phi, side in legs():
        out = out + place(one, phi, side)
    return out


def capsule(p, q, r):
    return M.batch_hull([M.sphere(r, 16).translate(list(p)), M.sphere(r, 16).translate(list(q))])


def check(poses, search=15.0):
    """Tightest gap (mm, capped at `search`) between moving parts, the base + servos and each other."""
    static = base() + servos()
    worst, unreachable = {}, 0
    def note(key, g, p):
        if key not in worst or g < worst[key][0]:
            worst[key] = (g, p)
    for p in poses:
        mp = moving_parts(p)
        if mp is None:
            unreachable += 1
            continue
        L, plat = mp
        for i, l in enumerate(L):
            for k in ("arm", "stack", "rod"):
                note(f"{k} vs base + servos", l[k].min_gap(static, search), p)
            for k in ("arm", "stack"):
                note(f"{k} vs platform", l[k].min_gap(plat, search), p)
            o = L[(i + 1) % 6]
            kind = "within pair" if i % 2 == 0 else "between pairs"
            for k1 in ("arm", "stack", "rod"):
                for k2 in ("arm", "stack", "rod"):
                    note(f"{kind}: {k1} vs {k2}", l[k1].min_gap(o[k2], search), p)
        note("platform vs base + servos", plat.min_gap(static, search), p)
    return worst, unreachable


if __name__ == "__main__":
    parts = {
        "bbd2_00_fit_test_servo_seat": fit_test(),
        "bbd2_01_base": base(),
        "bbd2_02_arm_x6": arm(),
        "bbd2_04_platform": platform(),
        "bbd2_06_sea_plate": sea_plate(),
        "bbd2_09_rod_gauge": rod_gauge(),
        "bbd2_10_spacers_x30": spacers(),
    }
    for k, v in parts.items():
        tm = save(v, k)
        ext = tm.bounds[1] - tm.bounds[0]
        print(k, dict(watertight=bool(tm.is_watertight), extent=[round(float(e), 1) for e in ext],
                      vol_cm3=round(float(tm.volume) / 1000, 1)))
    print("reuse from BBD1 (cad.py): 05_skirt, 07_buoy_hull_stem, 08_buoy_tower")
    json.dump(dict(P=P, SERVO=bbd1.SERVO, SV=SV, Z0=Z0, S=S, ZW=ZW, PLAT_UNDER=PLAT_UNDER, PLAT_T=PLAT_T,
                   legs=legs()), open("bbd2_assembly.json", "w"), indent=1)
    print("rod ball-to-ball S =", round(S, 3))
    if "--check" in sys.argv:
        import itertools
        def pz(dr, a, hz, tl, b):
            a, b = math.radians(a), math.radians(b)
            return (dr * math.cos(a), dr * math.sin(a), hz, math.radians(tl) * math.cos(b), math.radians(tl) * math.sin(b))
        poses = [(0, 0, 0, 0, 0)] + [pz(22, a, h, 10, b) for a, h, b in
                                     itertools.product(range(0, 360, 30), (-20, 0, 20), range(0, 360, 60))]
        poses += [pz(0, 0, h, 0, 0) for h in (-20, 20)]
        worst, unreachable = check(poses)
        print(f"check: {len(poses)} poses, {unreachable} unreachable. Tightest gaps (mm, 15 = 15 or more):")
        print("  (arm vs base + servos ~1.3 is the arm hub over its own spline, i.e. the horn's space)")
        for k, (g, p) in sorted(worst.items(), key=lambda kv: kv[1][0]):
            print(f"  {k:40s} {g:6.2f}   pose {tuple(round(float(x), 2) for x in p)}")
