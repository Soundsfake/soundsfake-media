#!/usr/bin/env bash
# Sounds Fake production toolkit: recreate the build workspace in a new Claude session.
# Usage (from the repo root):  bash toolkit/setup.sh
# All build scripts expect the layout /home/claude/remake/{engine,fonts,covers,<episode>/assets,<episode>/out}.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
R=/home/claude/remake
mkdir -p "$R/engine" "$R/fonts" "$R/covers" "$R/shared" "$R/ep20/assets"
cp "$HERE/engine/sf_engine.py" "$R/engine/"
cp "$HERE/fonts/"* "$R/fonts/"
cp "$HERE/covers/make.py" "$R/covers/"
cp "$HERE/assets/music_bed.mp3" "$R/shared/music.mp3"
cp "$HERE/assets/music_bed.mp3" "$R/ep20/assets/music.mp3"   # older builds copy the bed from here
for d in "$HERE"/builds/*/; do
  n="$(basename "$d")"; mkdir -p "$R/$n/assets" "$R/$n/out"; cp "$d"*.py "$R/$n/" 2>/dev/null || true
done
command -v ffmpeg >/dev/null || { apt-get update -qq && apt-get install -y -qq ffmpeg; }
python3 -c "import numpy, PIL" 2>/dev/null || pip install --break-system-packages -q numpy pillow
python3 -c "import sys; sys.path.insert(0,'$R/engine'); import sf_engine as E; print('engine OK', E.W, E.H, E.FPS)"
echo "Workspace ready at $R. Newest builder: $R/current/build.py, with prep.py beside it. More config examples: $R/cycle5-18dec. Older builds are in toolkit/archive/builds and are not copied. Rules: the saved skills sounds-fake-video-process and sounds-fake-engagement-expert."
