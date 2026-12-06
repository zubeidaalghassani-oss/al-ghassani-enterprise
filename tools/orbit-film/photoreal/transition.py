"""Replace the generator's cross-fade in clip 2 with one matched move.

Around 9 seconds the generated clip does not fly from the high view to the Downtown view: it fades one
picture into the other while both stand still, which reads as a double exposure. This script throws
those frames away and builds the passage again from the last clean frame before the fade (A) and the
first clean frame after it (B):

  * one camera move (roll, push in, drift) carries the tower in A onto the tower in B, so the subject
    stays in one place while the picture changes;
  * each new frame is the average of several positions along the move, which gives real motion blur;
  * the camera falls through a thin cloud deck on the way, thickest halfway through.

usage: transition.py <frames_in> <frames_out> [first_bad last_bad n_new]
frames are f%04d.jpg at 1920x1080; writes the whole sequence, renumbered, plus transition.json
"""
import sys, os, json, glob, math, shutil
import numpy as np
from PIL import Image

W, H = 1920, 1080
# the same landmark in both frames: the tower's base and tip
A_BASE, A_TIP = (958.0, 640.0), (930.0, 248.0)
B_BASE, B_TIP = (1078.0, 660.0), (612.0, 266.0)
SUB = 7                 # positions averaged per frame (motion blur)
SHUTTER = 0.9           # fraction of the frame interval the shutter is open
PAD = 1.0               # mirrored border, as a fraction of the frame, so a rolled frame has no empty corners


def smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def ease(u):
    """Position along the move: gentle start and finish, fastest in the middle."""
    u = min(1.0, max(0.0, u))
    return u * u * u * (u * (6 * u - 15) + 10)


def padded(im):
    a = np.asarray(im.convert('RGB')).copy()
    a[:8] = a[8]; a[-8:] = a[-9]                                   # the generator leaves thin black lines top and bottom
    px, py = int(W * PAD), int(H * PAD)
    a = np.pad(a, ((py, py), (px, px), (0, 0)), mode='reflect')
    return Image.fromarray(a), px, py


def similarity(scale, rot, src, dst):
    """Matrix that scales and rotates about src and moves src to dst (screen = M @ [x, y, 1])."""
    c, s = scale * math.cos(rot), scale * math.sin(rot)
    return np.array([[c, -s, dst[0] - c * src[0] + s * src[1]],
                     [s, c, dst[1] - s * src[0] - c * src[1]],
                     [0, 0, 1.0]])


def warp(pim, px, py, M):
    """Draw a padded frame through M (frame coordinates to screen coordinates)."""
    inv = np.linalg.inv(M @ np.array([[1, 0, -px], [0, 1, -py], [0, 0, 1.0]]))
    return np.asarray(pim.transform((W, H), Image.AFFINE, tuple(inv[:2].reshape(-1)), resample=Image.BICUBIC),
                      dtype=np.float32)


def tile(rng, size, octaves):
    """Seamlessly repeating soft noise, 0 to 1."""
    out = np.zeros((size, size), dtype=np.float32)
    for n, wgt in octaves:
        g = rng.random((n, n)).astype(np.float32)
        g = np.pad(g, 2, mode='wrap')
        s = size // n
        im = Image.fromarray((g * 255).astype(np.uint8)).resize(((n + 4) * s, (n + 4) * s), Image.BICUBIC)
        out += wgt * np.asarray(im, dtype=np.float32)[2 * s:2 * s + size, 2 * s:2 * s + size] / 255
    out /= sum(w for _, w in octaves)
    lo, hi = np.percentile(out, [2, 98])
    return np.clip((out - lo) / (hi - lo), 0, 1)


class Cloud:
    """A thin cloud deck the camera falls through: soft banks that swell as they come up and slide past."""
    SIZE = 1024
    CW, CH = W // 2, H // 2          # clouds are soft, so they are drawn at half size

    def __init__(self, seed=11):
        rng = np.random.default_rng(seed)
        self.tex = [tile(rng, self.SIZE, [(4, 1.0), (8, 0.55), (16, 0.3), (32, 0.16), (64, 0.08)]) for _ in range(3)]
        yy, xx = np.mgrid[0:self.CH, 0:self.CW].astype(np.float32)
        self.xx, self.yy = xx, yy
        self.off = [(130.0, 610.0), (700.0, 240.0), (420.0, 880.0)]
        self.lag = [0.0, 0.34, 0.68]

    def layer(self, centre, phase, amount):
        """Opacity (0 to 1) over the frame. phase runs 0 to 1 through the deck; amount is its overall thickness."""
        cx, cy = centre[0] / 2, centre[1] / 2
        clear = np.ones((self.CH, self.CW), dtype=np.float32)
        for tex, (ox, oy), lag in zip(self.tex, self.off, self.lag):
            z = 0.45 * math.exp(3.4 * (phase - lag + 0.25))            # how close this bank is: it swells as it nears
            if z < 0.3 or z > 9:
                continue
            near = float(smooth((z - 0.3) / 0.5) * (1 - smooth((z - 3.5) / 5.0)))
            u = np.mod((self.xx - cx) / z * 0.9 + ox, self.SIZE).astype(np.int32)
            v = np.mod((self.yy - cy) / z * 0.9 + oy, self.SIZE).astype(np.int32)
            d = smooth((tex[v, u] - (0.66 - 0.36 * amount)) / 0.30)
            clear *= 1 - 0.92 * near * amount * d
        veil = 0.26 * amount
        op = 1 - clear * (1 - veil)
        return op


def build(A, B, n_new, cloud):
    pa, px, py = padded(A)
    pb, _, _ = padded(B)
    va, vb = np.subtract(A_TIP, A_BASE), np.subtract(B_TIP, B_BASE)
    S = float(np.hypot(*vb) / np.hypot(*va))
    TH = math.atan2(vb[1], vb[0]) - math.atan2(va[1], va[0])
    TH = (TH + math.pi) % (2 * math.pi) - math.pi
    T1 = similarity(S, TH, A_BASE, B_BASE)
    T1inv = np.linalg.inv(T1)
    print(f'move: scale x{S:.2f}, roll {math.degrees(TH):.1f} deg', flush=True)
    frames = []
    warm, cool = np.array([255, 241, 222], dtype=np.float32), np.array([244, 236, 234], dtype=np.float32)
    for k in range(n_new):
        u0 = (k + 1) / (n_new + 1)
        acc = np.zeros((H, W, 3), dtype=np.float32)
        cov = np.zeros((cloud.CH, cloud.CW), dtype=np.float32)
        for j in range(SUB):
            u = u0 + ((j + 0.5) / SUB - 0.5) * SHUTTER / (n_new + 1)
            e = ease(u)
            c = (A_BASE[0] + (B_BASE[0] - A_BASE[0]) * e, A_BASE[1] + (B_BASE[1] - A_BASE[1]) * e)
            T = similarity(S ** e, TH * e, A_BASE, c)
            a = warp(pa, px, py, T)
            b = warp(pb, px, py, T @ T1inv)
            mix = float(smooth((u - 0.32) / 0.36))
            acc += a * (1 - mix) + b * mix
            amount = 0.66 * math.sin(math.pi * min(1.0, max(0.0, u))) ** 1.15
            cov += cloud.layer(c, phase=0.55 * u + 0.45 * e, amount=amount)
        img = acc / SUB
        op = np.asarray(Image.fromarray((np.clip(cov / SUB, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC),
                        dtype=np.float32)[..., None] / 255
        e = ease(u0)
        tint = warm * (1 - e) + cool * e
        tint = tint * (0.86 + 0.14 * op)                                # thin cloud is a little greyer than thick cloud
        img = img * (1 - op) + tint * op
        frames.append(Image.fromarray(np.clip(img + 0.5, 0, 255).astype(np.uint8)))
        print(f'  frame {k + 1}/{n_new}', flush=True)
    return frames


if __name__ == '__main__':
    src, out = sys.argv[1], sys.argv[2]
    first_bad, last_bad, n_new = (int(v) for v in sys.argv[3:6]) if len(sys.argv) > 5 else (215, 231, 22)
    files = sorted(glob.glob(os.path.join(src, 'f*.jpg')))
    os.makedirs(out, exist_ok=True)
    A = Image.open(files[first_bad - 1]); B = Image.open(files[last_bad + 1])
    new = build(A, B, n_new, Cloud())
    k = 0
    for f in files[:first_bad]:
        shutil.copyfile(f, os.path.join(out, f'f{k:04d}.jpg')); k += 1
    for im in new:
        im.save(os.path.join(out, f'f{k:04d}.jpg'), quality=95, subsampling=0); k += 1
    for f in files[last_bad + 1:]:
        shutil.copyfile(f, os.path.join(out, f'f{k:04d}.jpg')); k += 1
    json.dump({'frames': k, 'first_new': first_bad, 'n_new': n_new, 'shift': n_new - (last_bad - first_bad + 1)},
              open(os.path.join(out, 'transition.json'), 'w'))
    print('frames', k)
