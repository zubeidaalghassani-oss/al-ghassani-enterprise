#!/bin/sh
# Encode the joined film for the scroll scrubber and cut the stills.
# usage: build_assets.sh <film_dir from assemble.py> <last_keyframe.png> <assets/orbit dir>
# A keyframe every 8 frames and no B-frames keep seeks cheap, which is what scrubbing needs.
set -e
F="$1"; K="$2"; O="$3"; mkdir -p "$O"
X="-c:v libx264 -profile:v high -pix_fmt yuv420p -preset slow -g 8 -keyint_min 8 -bf 0 -sc_threshold 0 -tune fastdecode -movflags +faststart -an"
ffmpeg -v error -y -framerate 24 -i "$F/l/f%04d.jpg" -vf "scale=1600:900:flags=lanczos" $X -crf 30 "$O/iss-1600.mp4"
ffmpeg -v error -y -framerate 24 -i "$F/l/f%04d.jpg" -vf "scale=960:540:flags=lanczos" $X -crf 29 "$O/iss-960.mp4"
ffmpeg -v error -y -framerate 24 -i "$F/p/f%04d.jpg" $X -crf 30 "$O/iss-portrait.mp4"
python3 - "$F" "$K" "$O" <<'PY'
import sys, json, os
from PIL import Image
F, K, O = sys.argv[1:4]
n = json.load(open(os.path.join(F, 'timing.json')))['frames']
for i in range(6):                       # six evenly spaced stills stand in for the film while it loads
    k = round(i * (n - 1) / 5)
    Image.open(f'{F}/l/f{k:04d}.jpg').resize((1600, 900), Image.LANCZOS).save(f'{O}/iss-l-{i}.jpg', quality=80, optimize=True, progressive=True)
    Image.open(f'{F}/p/f{k:04d}.jpg').save(f'{O}/iss-p-{i}.jpg', quality=80, optimize=True, progressive=True)
k = Image.open(K).convert('RGB')         # the static hero is the keyframe the film ends on
k.resize((2048, round(2048 * k.height / k.width)), Image.LANCZOS).save(f'{O}/arrival-l.jpg', quality=84, optimize=True, progressive=True)
w = round(k.height * 9 / 16); x = (k.width - w) // 2
k.crop((x, 0, x + w, k.height)).save(f'{O}/arrival-p.jpg', quality=84, optimize=True, progressive=True)
PY
ls -la "$O"
