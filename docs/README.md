# Bouncing Buoy website (`docs/`)

Three static pages, served by GitHub Pages:

| Page | What it is |
|---|---|
| `index.html` | Landing page |
| `viewer.html` | The on-screen 3D buoy viewer (copy of the root `index.html`, with a nav bar) |
| `model.html` | The BBD2 desk model rendered from the real CAD, driven by the same sea through a JS port of `ik()` in `bbd2_cad.py`, with live servo angles, a manual-pose mode and a ghost/hidden enclosure |

`lib/` holds three.js r128, OrbitControls and STLLoader (r128), so nothing loads from a CDN.
`models/*.stl` are exported by `build_model_assets.py` in the frames `model.html` expects.

## Publish on GitHub Pages (one time)

1. Settings → Pages → Build and deployment → **Source: GitHub Actions**.
2. Push to `main`. `.github/workflows/pages.yml` fetches the latest CDIP record into `docs/buoy_data.js` (deployed only, never committed), then deploys `docs/`.
3. The site is at `https://cgnavalengineer.github.io/bouncing-buoy/`.

The workflow re-runs every 30 minutes, so the pages track the sea. To pick another station, run it from the Actions tab with a station id. If CDIP is down, the pages play a synthetic sea and say so.

Notes:
- Pages on a **private** repo needs GitHub Pro / Team; on a free account make the repo public (the published site is public either way).
- GitHub pauses scheduled workflows after 60 days with no repo activity; a push or a manual run restarts them.

## After changing the CAD

```
pip install manifold3d trimesh numpy
python3 docs/build_model_assets.py
```

If the leg geometry changes, update the `P`, `Z0` and `ZW` constants near the top of the kinematics section of `model.html` to match `bbd2_assembly.json`.

## Run locally

`python3 -m http.server -d docs` then open http://localhost:8000. (Opening the files directly with file:// blocks the STL loads in most browsers.)
