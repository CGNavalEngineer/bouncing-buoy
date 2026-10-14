#!/usr/bin/env python3
"""Stream real buoy motion (buoy_data.js from fetch_buoy.py) to the BBD1 desktop model.

    pip install pyserial numpy
    python3 stream_to_model.py --port /dev/cu.usbmodem101            # Mac
    python3 stream_to_model.py --port COM5 --scale 120 --tilt-gain 3  # Windows

Heave = z / scale (mm). Tilt comes from the wave slope, which for linear deep-water waves
equals -(horizontal acceleration)/g, so x/y acceleration of the Waverider becomes pitch/roll.
The firmware clamps to +/-20 mm and 10 deg and smooths the motion itself.
"""
import argparse, json, re, sys, time
import numpy as np

def load(path):
    s = open(path, encoding="utf-8").read()
    m = re.search(r"BUOY_DATA\s*=\s*(\{.*\})\s*;?", s, re.S)
    d = json.loads(m.group(1) if m else s)
    return d, np.array(d["x"], float), np.array(d["y"], float), np.array(d["z"], float), float(d.get("rate", 1.28))

def smooth_deriv2(v, fs, win=4):
    # light smoothing then central second difference
    k = np.ones(win * 2 + 1) / (win * 2 + 1)
    vs = np.convolve(np.r_[v[-win:], v, v[:win]], k, mode="same")[win:-win]
    return (np.roll(vs, -1) - 2 * vs + np.roll(vs, 1)) * fs * fs

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", required=True)
    ap.add_argument("--data", default="buoy_data.js")
    ap.add_argument("--scale", type=float, default=140, help="1:N heave scale (default 140)")
    ap.add_argument("--tilt-gain", type=float, default=4.0, help="tilt exaggeration (default 4)")
    ap.add_argument("--speed", type=float, default=1.0, help="playback speed (1 = real time)")
    ap.add_argument("--hz", type=float, default=25)
    a = ap.parse_args()

    import serial
    d, x, y, z, fs = load(a.data)
    g = 9.81
    pitch = np.degrees(np.arctan(-smooth_deriv2(x, fs) / g)) * a.tilt_gain   # x = north
    roll = np.degrees(np.arctan(smooth_deriv2(y, fs) / g)) * a.tilt_gain     # y = east
    heave = z * 1000.0 / a.scale
    n = len(z)
    print(f"{d.get('name','buoy')} ({d.get('station','?')}): {n} samples, Hs={4*z.std():.2f} m, "
          f"model heave +/-{abs(heave).max():.1f} mm at 1:{a.scale:.0f}")

    ser = serial.Serial(a.port, 115200, timeout=0)
    time.sleep(2.0)                   # board resets when the port opens
    ser.write(b"M stream\n")
    t0 = time.time()
    try:
        while True:
            t = (time.time() - t0) * a.speed * fs
            i = int(t) % n; f = t - int(t); j = (i + 1) % n
            h = heave[i] * (1 - f) + heave[j] * f
            r = roll[i] * (1 - f) + roll[j] * f
            p = pitch[i] * (1 - f) + pitch[j] * f
            ser.write(f"P {h:.2f} {r:.2f} {p:.2f}\n".encode())
            while ser.in_waiting:
                sys.stdout.write(ser.read(ser.in_waiting).decode(errors="ignore"))
            print(f"\r t={t/fs:7.1f}s  heave {h:+6.1f} mm  roll {r:+5.1f}  pitch {p:+5.1f}  ", end="")
            time.sleep(1.0 / a.hz)
    except KeyboardInterrupt:
        ser.write(b"H\n"); print("\nholding neutral")

if __name__ == "__main__":
    main()
