"""Export the BBD2 parts the web model (docs/model.html) loads, in the frames it expects.

Run from the repo root:  python3 docs/build_model_assets.py
Needs manifold3d, trimesh, numpy (same as bbd2_cad.py). Writes docs/models/*.stl.

Frames (mm, world z up, base top z = 0):
  base, servos, skirt, sea_plate : world, static
  arm      : pivot frame. Shaft at the origin, arm along -x at theta = 0; the page
             rotates it about +y by the IK angle, moves it to (rs, 0, hs), mirrors y
             for side -1 legs and rotates by the leg azimuth (same as bbd2_cad.place).
  platform : platform frame (rod-end balls at z = 0); the page applies platform_xform.
  hull     : platform frame + (0, 0, ZW - Z0)   (waterline at hull z = 0)
  tower    : hull frame + (0, 0, 9)             (deck)
"""
import os, sys
sys.path.insert(0, os.getcwd())
import numpy as np, trimesh
import cad as bbd1
import bbd2_cad as b2

OUT = os.path.join("docs", "models")
os.makedirs(OUT, exist_ok=True)

def save(man, name):
    m = man.to_mesh()
    tm = trimesh.Trimesh(np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts), process=False)
    tm.export(os.path.join(OUT, name + ".stl"))
    print(f"{name:10s} {len(tm.faces):7d} tris")

save(b2.base(), "base")
save(b2.servos(), "servos")
save(bbd1.skirt(), "skirt")
save(b2.sea_plate(), "sea_plate")
save(b2.arm().rotate([-90, 0, 0]).mirror([1, 0, 0]), "arm")
save(b2.platform(), "platform")
save(bbd1.hull(), "hull")
save(bbd1.tower(), "tower")
