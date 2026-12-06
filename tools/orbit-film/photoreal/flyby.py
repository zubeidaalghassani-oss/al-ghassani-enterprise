"""Fly an airliner with four contrails through the film at cruise altitude.

The aircraft is one still, cut out of its flat background, and drawn over the frames that look
down on Dubai from about 30 km to 9 km. The camera is falling toward the aircraft's level, so it starts
as a speck drawing a thin white line across the city, grows quickly as the camera reaches it, fills the
middle of the frame side-on, and leaves as the camera drops into the cloud deck. Run it after
transition.py, because the last frames of the pass are in the rebuilt passage.

The contrails are drawn, not generated: one soft line behind each engine, thin and dense near the
aircraft, wider and fainter with distance, broken up with a little noise.

usage: flyby.py <frames_dir> <plane_cutout.png> <plane.json> [first_frame last_frame]
frames are f%04d.jpg at 1920x1080 and are changed in place
plane.json: {"tail": [x, y], "nose": [x, y], "engines": [[x, y], ...]} in the cutout's pixels
"""
import sys, os, json, math, glob
import numpy as np
from PIL import Image

W, H = 1920, 1080
NADIR = (860.0, 640.0)       # the point straight below the camera
L0, L1 = 30.0, 1250.0        # aircraft length in pixels when it first appears and as it leaves
GROW = 1.0                   # above 1, more of the growth comes late, as the camera reaches the aircraft's level
T0, T_PASS, P_PASS = -2.6, -0.25, 0.82   # where it is along its heading, in aircraft lengths from the nadir: at the start, and at the moment its side fills the middle of the frame
T_EXIT = 2.1                 # extra lengths it pulls ahead after that, so it clears the frame
SIDE = 0.0                   # how far its track passes to the side of the nadir, in aircraft lengths
SUB_MAX = 28                 # most positions averaged per frame (motion blur); one for every few pixels it moves
TRAIL_GAP = 0.16             # contrails form this far behind the engines (aircraft lengths)
TRAIL_COLOUR = np.array([255, 247, 236], dtype=np.float32)


def smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def tile(rng, size, octaves):
    out = np.zeros((size, size), dtype=np.float32)
    for n, wgt in octaves:
        g = np.pad(rng.random((n, n)).astype(np.float32), 2, mode='wrap')
        s = size // n
        im = Image.fromarray((g * 255).astype(np.uint8)).resize(((n + 4) * s, (n + 4) * s), Image.BICUBIC)
        out += wgt * np.asarray(im, dtype=np.float32)[2 * s:2 * s + size, 2 * s:2 * s + size] / 255
    out /= sum(w for _, w in octaves)
    lo, hi = np.percentile(out, [2, 98])
    return np.clip((out - lo) / (hi - lo), 0, 1)


class Plane:
    def __init__(self, cutout, geom):
        im = Image.open(cutout).convert('RGBA')
        self.tail, self.nose = np.array(geom['tail'], dtype=np.float64), np.array(geom['nose'], dtype=np.float64)
        axis = self.nose - self.tail
        self.length = float(np.hypot(*axis))
        self.a = axis / self.length                       # unit vector along the heading, in the picture
        self.n = np.array([-self.a[1], self.a[0]])        # unit vector across it
        self.centre = (self.tail + self.nose) / 2
        self.engines = []
        for e in geom['engines']:
            v = np.array(e, dtype=np.float64) - self.centre
            self.engines.append((float(v @ self.a) / self.length, float(v @ self.n) / self.length))
        # smaller copies, so a distant aircraft is drawn from a properly filtered picture
        self.levels = [(1.0, im.convert('RGBa'))]
        f = 1.0
        while f > 1 / 24:
            f /= 2
            self.levels.append((f, im.resize((max(1, int(im.width * f)), max(1, int(im.height * f))), Image.LANCZOS).convert('RGBa')))

    def draw(self, centre, length):
        """Premultiplied RGBA layer (float, 0 to 255) with the aircraft at centre, length pixels long."""
        scale = length / self.length
        f, im = self.levels[0]
        for lf, lim in self.levels:
            if lf >= scale:
                f, im = lf, lim
        s = scale / f
        cx, cy = self.centre * f
        # screen = s * (src - c) + centre  ->  src = (screen - centre) / s + c
        coef = (1 / s, 0, cx - centre[0] / s, 0, 1 / s, cy - centre[1] / s)
        return np.asarray(im.transform((W, H), Image.AFFINE, coef, resample=Image.BICUBIC), dtype=np.float32)


def state(plane, p):
    """Aircraft length (pixels) and screen position of its centre at progress p (0 to 1)."""
    length = L0 * math.exp(math.log(L1 / L0) * max(p, 0.0) ** GROW)
    rate = (T_PASS - T0) / P_PASS
    along = T0 + rate * p
    if p > P_PASS:
        along += T_EXIT * ((p - P_PASS) / (1 - P_PASS)) ** 2
    c = np.array(NADIR) + length * (along * plane.a + SIDE * plane.n)
    return length, c


def contrails(plane, centre, length, tex, xx, yy):
    """Opacity of the four contrails (0 to 1) for an aircraft at centre, length pixels long."""
    dx, dy = (xx - centre[0]) / length, (yy - centre[1]) / length
    along = dx * plane.a[0] + dy * plane.a[1]
    lat = dx * plane.n[0] + dy * plane.n[1]
    clear = np.ones_like(along)
    for ea, el in plane.engines:
        d = ea - TRAIL_GAP - along                         # distance behind the point where the trail forms
        dd = np.maximum(d, 0)
        sigma = 0.011 + 0.010 * dd ** 0.8                  # the trail spreads with age
        core = np.exp(-0.5 * ((lat - el) / sigma) ** 2)
        puff = tex[np.mod(dd * 620, tex.shape[0]).astype(np.int32), np.mod((lat - el) * 900 + 300 * ea, tex.shape[1]).astype(np.int32)]
        strength = smooth(d / 0.10) * (0.85 * np.exp(-dd / 9.0) + 0.15) * (0.011 / sigma) ** 0.35 * (0.72 + 0.28 * puff)
        clear *= 1 - np.clip(core * strength, 0, 1) * 0.92
    return 1 - clear


if __name__ == '__main__':
    frames_dir, cutout, geom_file = sys.argv[1:4]
    first, last = (int(v) for v in sys.argv[4:6]) if len(sys.argv) > 5 else (156, 224)
    plane = Plane(cutout, json.load(open(geom_file)))
    tex = tile(np.random.default_rng(3), 1024, [(8, 1.0), (16, 0.6), (32, 0.35), (64, 0.2)])
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n = last - first
    for k in range(first, last + 1):
        path = os.path.join(frames_dir, f'f{k:04d}.jpg')
        frame = np.asarray(Image.open(path).convert('RGB'), dtype=np.float32)
        p = (k - first) / n
        length, c = state(plane, p)
        # contrails first, so the aircraft sits on top of them; they thin out as the camera reaches their level
        fade_in, fade_out = float(smooth(p / 0.12)), float(1 - smooth((p - 0.90) / 0.10))
        trail = contrails(plane, c, length, tex, xx, yy)[..., None] * fade_in * fade_out
        haze = frame.reshape(-1, 3).mean(0)
        far = float(1 - smooth((length - 90) / 400))        # distance haze: a far aircraft takes on the colour of the air
        frame = frame * (1 - trail) + (TRAIL_COLOUR * (1 - 0.18 * far) + haze * 0.18 * far) * trail
        # the aircraft, averaged over the shutter time
        shutter = 0.5 / n
        (la, ca), (lb, cb) = state(plane, p - shutter / 2), state(plane, p + shutter / 2)
        moved = float(np.hypot(*(cb - ca))) + abs(lb - la) * 0.6
        sub = int(min(SUB_MAX, max(1, round(moved / 5))))
        acc = np.zeros((H, W, 4), dtype=np.float32)
        for j in range(sub):
            pj = p + ((j + 0.5) / sub - 0.5) * shutter
            lj, cj = state(plane, min(max(pj, 0.0), 1.05))
            acc += plane.draw(cj, lj)
        acc /= sub
        a = acc[..., 3:4] / 255 * fade_in
        rgb = acc[..., :3] * fade_in
        rgb = rgb * (1 - 0.22 * far) + haze * a * 0.22 * far
        frame = frame * (1 - a) + rgb
        Image.fromarray(np.clip(frame + 0.5, 0, 255).astype(np.uint8)).save(path, quality=95, subsampling=0)
        print(f'frame {k}: p {p:.2f}, length {length:.0f} px, centre ({c[0]:.0f}, {c[1]:.0f})', flush=True)
