#!/usr/bin/env python3
"""
bbd2_linkage_check.py - rod-end swivel and leg-to-leg clearance for BBD2.

Geometry from BBD2_DESIGN.md (2026-10-13): arm 38, rod 62.62 ball to ball,
servo shafts r64 h38 tangential, studs r38 at the servo azimuth, anchor plane
Z0 = 99.464, tilt pivot at the waterline z = 150, pairs at 90/210/330 +/- 20.

Written by work Claude 2026-10-14. Needs numpy only.

    python3 bbd2_linkage_check.py

1. Swivel: angle between each rod and the plane normal to its bolt, at the
   servo arm (bolt parallel to the servo shaft) and at the platform (bolt
   tangential, turning with the platform). This is the misalignment the rod
   end has to allow.
2. Clearance: legs modelled as stand-in shapes (servo body box, tower box,
   arm / bolt stack / rod end / rod as capsules), checked against the
   neighbouring leg over the harsh pose set, for two mounting layouts.
   Stand-ins only; the Rhino model is the real check.
"""
import itertools
import math

import numpy as np

A, RS, HS, RP = 38.0, 64.0, 38.0, 38.0
Z0, S = 99.464, 62.62
ZP = 150.0 - Z0
AZ = [70, 110, 190, 230, 310, 350]
EZ = np.array([0.0, 0.0, 1.0])


def Rm(rx, ry):
    cx, sx, cy, sy = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry)
    return np.array([[cy, sx * sy, cx * sy], [0, cx, -sx], [-sy, sx * cy, cx * cy]])


def legs(p, D, body_away):
    """Solve all six legs for pose p = (x east, y north, heave, rx, ry).

    D: rod-plane offset from the servo shaft plane, mm. Positive puts the rod
       end on the horn side, negative on the servo-body side of the arm.
    body_away: True = each servo body points away from its pair-mate.
    Returns a list of dicts, or None if a pose is unreachable.
    """
    x, y, z, rx, ry = p
    R = Rm(rx, ry)
    c = np.array([0, 0, ZP])
    T = np.array([x, y, Z0 + z])
    out = []
    for i, deg in enumerate(AZ):
        f = math.radians(deg)
        r = np.array([math.cos(f), math.sin(f), 0])
        t = np.array([-math.sin(f), math.cos(f), 0])
        m = t if i % 2 == 0 else -t          # toward pair-mate
        sb = -m if body_away else m          # servo body direction
        B = RS * r + [0, 0, HS]
        Bp = B - D * sb
        P = RP * r - D * sb
        Q = T + c + R @ (P - c)
        L = Q - Bp
        uu, w = -(L @ r), L[2]
        g = (L @ L + A * A - S * S) / (2 * A)
        rr = math.hypot(uu, w)
        if abs(g / rr) > 1:
            return None
        th = math.asin(g / rr) - math.atan2(uu, w)
        u = -math.cos(th) * r + math.sin(th) * EZ
        H = Bp + A * u
        e = (Q - H) / np.linalg.norm(Q - H)
        out.append(dict(i=i, r=r, t=t, sb=sb, B=B, H=H, Q=Q, e=e, u=u, th=math.degrees(th),
                        mh=math.degrees(math.asin(abs(e @ t))),
                        mp=math.degrees(math.asin(min(1.0, abs(e @ (R @ t)))))))
    return out


def pose(dr, a, hz, tl, b):
    a, b = math.radians(a), math.radians(b)
    return (dr * math.cos(a), dr * math.sin(a), hz, math.radians(tl) * math.cos(b), math.radians(tl) * math.sin(b))


def swivel_report():
    def worst(poses):
        m = [0.0, 0.0, 0.0]
        for p in poses:
            L = legs(p, 0.0, True)
            if L is None:
                return "UNREACHABLE"
            m = [max(m[0], max(abs(q["th"]) for q in L)), max(m[1], max(q["mh"] for q in L)),
                 max(m[2], max(q["mp"] for q in L))]
        return "servo %5.1f   arm swivel %5.1f   platform swivel %5.1f" % tuple(m)

    R5 = range(0, 360, 5)
    print("Swivel (deg):")
    print("  drift 22 only      ", worst(pose(22, a, 0, 0, 0) for a in R5))
    print("  heave +/-20 only   ", worst(pose(0, 0, h, 0, 0) for h in (-20, 20)))
    print("  tilt 10 only       ", worst(pose(0, 0, 0, 10, b) for b in R5))
    print("  drift 22 + tilt 10 ", worst(pose(22, a, 0, 10, b) for a in R5[::3] for b in R5[::3]))
    print("  full harsh set     ", worst(pose(dr, a, h, tl, b) for dr, a, h, tl, b in itertools.product(
        [0, 11, 22], range(0, 360, 15), [-20, -10, 0, 10, 20], [0, 5, 10], range(0, 360, 30))))


def _box(c, ax, h, n=7):
    g = np.linspace(-1, 1, n)
    return np.array([c + np.array(ax).T @ (np.array([a, b, d]) * h) for a in g for b in g for d in g])


def _seg(p, q, n=20):
    return p + np.outer(np.linspace(0, 1, n), q - p)


def shapes(L):
    """Stand-in shapes for one leg: list of (name, points, radius)."""
    r, t, sb, B, H, Q, e, u = (L[k] for k in ("r", "t", "sb", "B", "H", "Q", "e", "u"))
    armc = B - 0.75 * sb
    return [("servo body", _box(B + 12 * sb + [0, 0, -5.5], [r, t, EZ], np.array([6.25, 11, 11.5])), 0),
            ("tower", _box(B + 12 * sb + [0, 0, -25.5], [r, t, EZ], np.array([8, 13, 8.5])), 0),
            ("arm", _seg(armc - 4 * u, armc + (A + 4) * u), 3.5),
            ("bolt stack", _seg(H - 11 * sb, H + 11 * sb), 3.1),
            ("rod end", _seg(H, H + 22 * e), 4.9),
            ("rod", _seg(H, Q, 25), 3.0)]


def _gap(a, b):
    return np.min(np.linalg.norm(a[1][:, None] - b[1][None], axis=2)) - a[2] - b[2]


def clearance_report():
    poses = [(0, 0, 0, 0, 0)] + [pose(22, a, h, 10, b) for a, h, b in
                                 itertools.product(range(0, 360, 45), (-20, 20), range(0, 360, 90))]
    layouts = [("body toward mate, rod end on horn side (D=+7)", 7.0, False),
               ("body away from mate, rod end on horn side (D=+7)", 7.0, True),
               ("body away from mate, rod end on body side (D=-5.7)  <- recommended", -5.7, True)]
    print("\nClearance, tightest gap between neighbouring legs (mm, negative = overlap):")
    for name, D, away in layouts:
        worst = (1e9, "", "", 0, 0)
        for p in poses:
            Ls = legs(p, D, away)
            if Ls is None:
                continue
            sh = [shapes(L) for L in Ls]
            for i in range(6):
                j = (i + 1) % 6
                for a in sh[i]:
                    for b in sh[j]:
                        g = _gap(a, b)
                        if g < worst[0]:
                            worst = (g, a[0], b[0], i + 1, j + 1)
                for a in sh[i][3:]:          # own linkage vs own servo body
                    g = _gap(a, sh[i][0])
                    if g < worst[0]:
                        worst = (g, a[0], "own servo body", i + 1, i + 1)
        print("  %-68s %6.1f  (%s vs %s, legs %d-%d)" % ((name,) + worst))


if __name__ == "__main__":
    swivel_report()
    clearance_report()
