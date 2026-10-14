# Bouncing Buoy: first pass

A virtual version of the buoy art piece. It replays the real x/y/z motion of an ocean wave buoy in 3D, with 2D charts and a check of what a physical office model would need.

## Run it

1. Open `index.html` in a browser. With no data yet, it plays a **synthetic** sea, marked by an orange "Synthetic demo" badge.
2. To load a real buoy, open Terminal in this folder and run:

   ```
   python3 fetch_buoy.py
   ```

   By default this pulls the Aunuu, American Samoa buoy (CDIP 189). If it's offline, it tries Ritidian Point, Guam (CDIP 196). It writes `buoy_data.js`. Reload `index.html` and the badge turns green with the station name.

   - Pick a specific station: `python3 fetch_buoy.py --station 029`
   - Use the liveliest exposed Pacific buoy instead: `python3 fetch_buoy.py --auto`
   - Keep more history: `python3 fetch_buoy.py --minutes 60`

No installs are needed: the script uses only the Python standard library, and three.js is bundled in `lib/`.

## What you're seeing

- **3D view:** the buoy's measured displacement around its mooring point. The grid is mean sea level. The trail shows the last 45 seconds, and the shadow and drop line show height. Drag to orbit and scroll to zoom. The buoy's tilt is only a visual cue taken from its velocity; it is not measured.
- **Heave chart:** up/down motion over the last 2 minutes. The dashed lines mark ±Hs/2.
- **Top-down track:** horizontal drift, with north up. Real buoys trace an ellipse lined up with the swell direction.
- **Office model check:** pick a scale such as 1:20 to see the travel, peak speed and peak acceleration your motors would need. Playback speed changes these too: speed scales with k and acceleration with k².

## Data

- Source: [CDIP](https://cdip.ucsd.edu) Datawell Waverider buoys, raw displacement sampled at 1.28 Hz from `thredds.cdip.ucsd.edu`.
- Latency: data arrives in roughly 30-minute blocks, so you're replaying the latest half hour or so.
- Axes: x = north, y = east, z = up, in metres.
- Candidate stations are listed in `CANDIDATES` at the top of `fetch_buoy.py`: Ocean Station Papa, Point Reyes, Harvest, Point Sur, San Nicolas Island and Waimea.

## Next ideas

- Schedule the fetch every 30 minutes (launchd or cron) and have the page reload itself.
- Add NDBC Gulf of Mexico stations (42019 Freeport, 42020 Corpus Christi) by synthesizing motion from their wave spectra.
- Add a motion limiter (speed and acceleration caps) that previews what the physical model will actually do.
