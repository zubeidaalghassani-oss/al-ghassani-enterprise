"""Join the three generated clips into one scrubbable film.

Each clip starts on the keyframe the one before was asked to end on. The generator does not land on
that keyframe exactly, and sometimes drifts past it, so each clip is cut at the frame closest to the
next clip's first frame and the last few frames are dissolved into it.
The generator tends to hold still at the start and end of a clip; a scroll film has no use for a
hold, so frames are retimed: where almost nothing moves, frames are dropped (down to one in four),
and where the camera is moving every frame is kept.

usage: assemble.py <out_dir> <clip1_frames> <clip2_frames> <clip3_frames>
writes <out_dir>/l/f%04d.jpg (1920x1080); transition.py, flyby.py and finish.py take it from there
(it also writes a first <out_dir>/p and timing.json, which finish.py replaces)
"""
import sys, os, json, glob
import numpy as np
from PIL import Image

M_REF = 2.0      # mean absolute frame difference (8-bit, 160x90 greyscale) that counts as full motion
W_MIN = 0.25     # a still passage keeps one frame in four
PW, PH = 608, 1080
P_START, P_SETTLE = 0.62, 2.6   # portrait crop centre at the start (to keep the station in view) and seconds to recentre


def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def motion(files):
    prev, out = None, [0.0]
    for f in files:
        a = np.asarray(Image.open(f).convert('L').resize((160, 90)), dtype=np.float32)
        if prev is not None:
            out.append(float(np.abs(a - prev).mean()))
        prev = a
    return np.array(out[1:] + [out[-1]])   # motion from this frame to the next


def retime(files):
    m = motion(files)
    m = np.convolve(np.pad(m, 6, mode='edge'), np.ones(13) / 13, mode='valid')   # smooth, so the pace changes gently
    w = np.clip(m / M_REF, W_MIN, 1.0)
    pos = np.concatenate([[0.0], np.cumsum(w)[:-1]])       # position of each source frame on the new timeline
    n = int(round(pos[-1])) + 1
    idx = [int(np.argmin(np.abs(pos - k))) for k in range(n)]
    idx[0], idx[-1] = 0, len(files) - 1
    keep = [idx[0]] + [b for a, b in zip(idx, idx[1:]) if b != a]
    return [files[i] for i in keep]


def small(f):
    return np.asarray(Image.open(f).convert('L').resize((320, 180)), dtype=np.float32)


DISSOLVE = 10    # frames over which a clip's tail dissolves into the next clip's first frame

if __name__ == '__main__':
    out = sys.argv[1]
    clips = [sorted(glob.glob(os.path.join(d, 'f*.jpg'))) for d in sys.argv[2:5]]
    os.makedirs(os.path.join(out, 'l'), exist_ok=True); os.makedirs(os.path.join(out, 'p'), exist_ok=True)
    # cut each clip where it comes closest to the next clip's first frame
    for c in range(len(clips) - 1):
        nxt = small(clips[c + 1][0]); tail = clips[c][-64:]
        d = [float(np.abs(small(f) - nxt).mean()) for f in tail]
        cut = len(clips[c]) - len(tail) + int(np.argmin(d))
        print(f'clip {c + 1}: cut at frame {cut + 1} of {len(clips[c])}, mismatch {min(d):.2f} (last frame {d[-1]:.2f})', flush=True)
        clips[c] = clips[c][:cut + 1]
    seq, joins = [], []          # seq holds (file, file to dissolve toward or None, amount)
    for c, files in enumerate(clips):
        kept = retime(files)
        if c:
            kept = kept[1:]
        items = [(f, None, 0.0) for f in kept]
        if c < len(clips) - 1:
            for k in range(DISSOLVE):
                i = len(items) - DISSOLVE + k
                items[i] = (items[i][0], clips[c + 1][0], smooth((k + 1) / (DISSOLVE + 1)))
        seq += items
        joins.append(len(seq))
        print(f'clip {c + 1}: {len(files)} frames -> {len(kept)}', flush=True)
    n = len(seq)
    for k, (f, g, a) in enumerate(seq):
        im = Image.open(f).convert('RGB')
        if g:
            im = Image.blend(im, Image.open(g).convert('RGB'), a)
        im.save(os.path.join(out, 'l', f'f{k:04d}.jpg'), quality=95, subsampling=0)
        t = k / 24
        cx = P_START + (0.5 - P_START) * smooth(t / P_SETTLE)
        x0 = int(round(min(max(cx * im.width - PW / 2, 0), im.width - PW)))
        im.crop((x0, 0, x0 + PW, PH)).save(os.path.join(out, 'p', f'f{k:04d}.jpg'), quality=95, subsampling=0)
    json.dump({'frames': n, 'fps': 24, 'duration': n / 24, 'joins_s': [j / 24 for j in joins[:-1]]},
              open(os.path.join(out, 'timing.json'), 'w'))
    print('frames', n, 'duration', round(n / 24, 2), 'joins', [round(j / 24, 2) for j in joins[:-1]])
