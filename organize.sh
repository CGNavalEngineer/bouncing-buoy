#!/usr/bin/env bash
# Restores the folder layout described in PROJECT_BRIEF.md.
# Run once from the repo root after cloning:  bash organize.sh
# Uses git mv so history is preserved; then commit the result.
set -euo pipefail

mkdir -p lib BBD1/stl BBD1/firmware/bbd1 BBD2_concept claude

mv_() { if [ -f "$1" ]; then git mv "$1" "$2"; else echo "skip (not found): $1"; fi; }

# viewer libraries
mv_ three.min.js      lib/three.min.js
mv_ OrbitControls.js  lib/OrbitControls.js

# BBD1
for f in 0*_*.stl; do [ -f "$f" ] && git mv "$f" "BBD1/stl/$f"; done
mv_ cad.py             BBD1/cad.py
mv_ kin.py             BBD1/kin.py
mv_ assembly.json      BBD1/assembly.json
mv_ stream_to_model.py BBD1/stream_to_model.py
mv_ bbd1.ino           BBD1/firmware/bbd1/bbd1.ino
mv_ BBD1_README.md     BBD1/README.md

# BBD2 concept
mv_ stewart.py         BBD2_concept/stewart.py
mv_ search.py          BBD2_concept/search.py
mv_ BBD2_NOTES.md      BBD2_concept/NOTES.md

# agent-written design docs
mv_ BBD2_DESIGN.md     claude/BBD2_DESIGN.md
mv_ PARTS_LIST.md      claude/PARTS_LIST.md

echo "Done. Review with 'git status', then commit."
echo "Note: stream_to_model.py defaults to ./buoy_data.js; pass --data ../buoy_data.js from BBD1/."
