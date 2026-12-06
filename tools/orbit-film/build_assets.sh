#!/bin/bash
# Encode the rendered frames into the site's film files and stills.
# usage: build_assets.sh <frames_landscape> <frames_portrait> <site_assets_orbit_dir>
set -euo pipefail
L="$1"; P="$2"; OUT="$3"; mkdir -p "$OUT"
enc(){ # frames_dir scale crf out
  ffmpeg -v error -y -framerate 24 -start_number 0 -i "$1/f%04d.jpg" -vf "scale=$2:flags=lanczos,format=yuv420p" \
    -c:v libx264 -profile:v high -preset slow -crf "$3" -g 4 -keyint_min 4 -bf 0 -sc_threshold 0 -tune fastdecode \
    -movflags +faststart -an "$4"
}
# a keyframe every 4 frames and no B-frames: any seek decodes at most 4 frames
enc "$L" 1600:900 27 "$OUT/descent-1600.mp4"
enc "$L" 960:540 27 "$OUT/descent-960.mp4"
enc "$P" 720:1280 30 "$OUT/descent-portrait-720.mp4"
N=$(ls "$L" | grep -c '^f[0-9]*\.jpg$')
for i in 0 1 2 3 4 5; do
  F=$(printf '%04d' $(( (N-1) * i / 5 )))
  ffmpeg -v error -y -i "$L/f$F.jpg" -vf scale=1600:900:flags=lanczos -q:v 6 "$OUT/still-l-$i.jpg"
  ffmpeg -v error -y -i "$P/f$F.jpg" -vf scale=720:1280:flags=lanczos -q:v 6 "$OUT/still-p-$i.jpg"
done
ls -la "$OUT"
