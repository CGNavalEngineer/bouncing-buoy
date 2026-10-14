#!/usr/bin/env python3
"""
fetch_buoy.py - pull the latest raw x/y/z motion of a real wave buoy from CDIP
(Scripps Coastal Data Information Program) and save it for the viewer.

No installs needed: uses only the Python standard library.

Usage (from Terminal, in this folder):
    python3 fetch_buoy.py                 # default: Aunuu, American Samoa (CDIP 189), fallback Guam
    python3 fetch_buoy.py --auto          # check several exposed buoys, keep the liveliest
    python3 fetch_buoy.py --station 029   # use one specific station
    python3 fetch_buoy.py --minutes 60    # how much recent motion to keep (default 30)

Writes buoy_data.js next to this script. Then open index.html in a browser.

Data notes
- CDIP Datawell Waverider buoys sample displacement at 1.28 Hz.
- Data arrives in ~30 minute blocks, so "latest" is usually 30-60 minutes old.
- Axes: X = north (+) / south (-), Y = east (+) / west (-), Z = up (+), metres.
"""

import argparse
import json
import math
import re
import sys
import time
import urllib.request
from pathlib import Path

BASE = "https://thredds.cdip.ucsd.edu/thredds/dodsC/cdip/realtime/{stn}p1_xy.nc"

# Exposed, usually energetic stations. The script tries each and keeps the one
# with the biggest waves right now. Edit freely - any CDIP station id works.
CANDIDATES = {
    "166": "Ocean Station Papa (open North Pacific)",
    "029": "Point Reyes, CA",
    "071": "Harvest platform / Point Conception, CA",
    "157": "Point Sur, CA",
    "067": "San Nicolas Island, CA",
    "106": "Waimea Bay, HI",
}

# Default stations (Pacific Waveriders).
# Tried in order; the first one returning data is used.
DEFAULT_STATIONS = {
    "189": "Aunuu, American Samoa",
    "196": "Ritidian Point, Guam",
}

UA = {"User-Agent": "bouncing-buoy/0.1 (personal art project)"}


def get(url, timeout=60):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def sample_count(stn):
    """Read the length of the displacement arrays from the dataset's DDS."""
    dds = get(BASE.format(stn=stn) + ".dds")
    m = re.search(r"xyzZDisplacement\[\s*xyzCount\s*=\s*(\d+)\s*\]", dds)
    if not m:
        raise RuntimeError("could not find xyzZDisplacement in dataset description")
    return int(m.group(1))


def parse_ascii(text):
    """Parse an OPeNDAP .ascii response into {var_name: [floats]}.

    Handles both array blocks:
        xyzZDisplacement[2304]
        0.12, 0.18, ...
    and scalars:
        xyzSampleRate, 1.28
    """
    if "---" in text:
        text = text.split("-------", 1)[-1]
    out, current = {}, None
    for raw in text.splitlines():
        line = raw.strip()
        if not line or set(line) == {"-"}:
            continue
        head = re.match(r"^([A-Za-z_][\w.]*)(\[\d+\])*\s*(,\s*(.*))?$", line)
        if head and not re.match(r"^[-\d.eE+]", line):
            name = head.group(1).split(".")[-1]
            rest = head.group(4)
            out[name] = []
            current = name
            if rest:
                out[name].extend(_nums(rest))
            continue
        if current is not None:
            # array rows sometimes start with an index like "[0], "
            line = re.sub(r"^\[\d+\]\s*,\s*", "", line)
            out[current].extend(_nums(line))
    return out


def _nums(s):
    vals = []
    for tok in s.split(","):
        tok = tok.strip().strip('"')
        try:
            vals.append(float(tok))
        except ValueError:
            pass
    return vals


def fetch(stn, minutes):
    n = sample_count(stn)
    want = int(minutes * 60 * 1.28) + 10
    a = max(0, n - want)
    b = n - 1
    sl = f"[{a}:1:{b}]"
    q = ",".join([
        f"xyzXDisplacement{sl}",
        f"xyzYDisplacement{sl}",
        f"xyzZDisplacement{sl}",
        "xyzStartTime",
        "xyzSampleRate",
        "xyzFilterDelay",
    ])
    d = parse_ascii(get(BASE.format(stn=stn) + ".ascii?" + q))
    x, y, z = d["xyzXDisplacement"], d["xyzYDisplacement"], d["xyzZDisplacement"]
    rate = d["xyzSampleRate"][0]
    start = d["xyzStartTime"][0] - (d.get("xyzFilterDelay") or [0])[0]
    t0 = start + a / rate  # epoch seconds of first kept sample

    # drop fill values / bad samples (CDIP uses large sentinels like -999.99)
    # Bad samples (CDIP fill values like -999.99) are filled by linear
    # interpolation rather than dropped; dropping them splices the timeline
    # and makes the buoy jump.
    bad = [not all(abs(v) < 50 for v in vals) for vals in zip(x, y, z)]
    x, y, z = (_fill(c, bad) for c in (x, y, z))
    return {"t0": t0, "rate": rate, "x": x, "y": y, "z": z}


def _fill(vals, bad):
    good = [i for i, b in enumerate(bad) if not b]
    if not good:
        return []
    out = list(vals)
    for i, b in enumerate(bad):
        if not b:
            continue
        lo = max((g for g in good if g < i), default=None)
        hi = min((g for g in good if g > i), default=None)
        if lo is None or hi is None:
            out[i] = vals[lo if hi is None else hi]
        else:
            u = (i - lo) / (hi - lo)
            out[i] = vals[lo] * (1 - u) + vals[hi] * u
    return out


def hs(z):
    """Significant wave height estimate: 4 x standard deviation of heave."""
    if len(z) < 10:
        return 0.0
    m = sum(z) / len(z)
    return 4 * math.sqrt(sum((v - m) ** 2 for v in z) / len(z))


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--station", help="CDIP station id, e.g. 029")
    ap.add_argument("--auto", action="store_true",
                    help="scan exposed stations and keep the liveliest")
    ap.add_argument("--minutes", type=float, default=30)
    ap.add_argument("--out", default=str(Path(__file__).with_name("buoy_data.js")))
    args = ap.parse_args()

    default_mode = not args.station and not args.auto
    if args.station:
        s3 = args.station.zfill(3)
        name = DEFAULT_STATIONS[s3] if s3 in DEFAULT_STATIONS else CANDIDATES.get(s3, "CDIP " + s3)
        stations = {s3: name}
    elif args.auto:
        stations = CANDIDATES
    else:
        stations = dict(DEFAULT_STATIONS)

    best = None
    for stn, name in stations.items():
        if default_mode and best:
            break  # default mode: first station with data wins
        try:
            d = fetch(stn, args.minutes)
            h = hs(d["z"])
            age = (time.time() - d["t0"]) / 60
            print(f"  {stn}  {name:42s} Hs ~ {h:4.2f} m   {len(d['z'])} samples, "
                  f"starts {age:4.0f} min ago")
            if len(d["z"]) > 100 and (best is None or h > best[2]):
                best = (stn, name, h, d)
        except Exception as e:  # station offline, network, etc.
            print(f"  {stn}  {name:42s} unavailable ({e.__class__.__name__}: {e})")

    if not best:
        sys.exit("No station returned usable data. Check your connection and try again.")

    stn, name, h, d = best
    payload = {
        "source": "CDIP",
        "station": stn,
        "name": name,
        "fetchedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "t0": d["t0"],
        "rate": d["rate"],
        "axes": "x=north, y=east, z=up (metres)",
        "x": [round(v, 3) for v in d["x"]],
        "y": [round(v, 3) for v in d["y"]],
        "z": [round(v, 3) for v in d["z"]],
    }
    Path(args.out).write_text("window.BUOY_DATA = " + json.dumps(payload) + ";\n")
    print(f"\nSaved {len(d['z'])} samples from {stn} ({name}), Hs ~ {h:.2f} m -> {args.out}")
    print("Open index.html in your browser to watch it.")


if __name__ == "__main__":
    main()
