"""Orbit-to-Dubai zoom, rendered from real satellite imagery.

Ray-traces a sphere textured with a whole-world mosaic plus nested, ever finer
patches centred on Dubai. The camera starts at geostationary altitude and
descends on a logarithmic altitude curve, so every doubling of scale takes the
same time ("powers of ten").

usage: render.py <sat_dir> <out_dir> [first_frame last_frame] [--preview]
"""
import sys, os, json, math
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
R = 6371.0
LAT0, LON0 = 25.16, 55.21            # centre of the nested patches
TGT = (25.128, 55.160)               # where the descent ends: Palm Jumeirah / Burj Al Arab coast
H0, H1 = 35786.0, 23.0               # km: geostationary altitude -> final altitude
FOVY = math.radians(24.0)
N = 432                               # frames in the zoom (18 s at 24 fps)
W, H = 1920, 1080
SS = 1.5
if os.environ.get('PORTRAIT'):
    W, H = 1080, 1920
    FOVY = math.radians(37.5)
    H1 = 30.0
if os.environ.get('SCALE'):
    W, H = int(W * float(os.environ['SCALE'])), int(H * float(os.environ['SCALE']))
SUN = (4.0, -20.0)                   # sub-solar lat, lon: late afternoon over the Gulf
LEVELS = [25.6, 12.8, 6.4, 3.2, 1.6, 0.8, 0.4, 0.2]   # half-widths in degrees, coarse -> fine
START_OFFSET_DEG, START_BEARING = 30.0, 248.0   # camera starts over north-east Africa
START_ROLL = math.radians(-16.0)
START_SHIFT = (0.0, -0.30) if os.environ.get('PORTRAIT') else (-0.36, 0.05)   # lens shift at the start, in half-frame units

TEX = {}


def unit(lat, lon):
    la, lo = np.radians(lat), np.radians(lon)
    return np.array([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])


def smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def load(sat):
    def im(name):
        return np.asarray(Image.open(os.path.join(sat, name)).convert('RGB'))
    world = os.environ.get('WORLD', 's2cloudless')
    TEX['world'] = np.concatenate([im(f'{world}_world_W.jpg'), im(f'{world}_world_E.jpg')], axis=1)
    TEX['night'] = np.concatenate([im('blackmarble_world_W.jpg'), im('blackmarble_world_E.jpg')], axis=1)
    for h in LEVELS:
        top = np.concatenate([im(f's2_h{h}_x0_y0.jpg'), im(f's2_h{h}_x1_y0.jpg')], axis=1)
        bot = np.concatenate([im(f's2_h{h}_x0_y1.jpg'), im(f's2_h{h}_x1_y1.jpg')], axis=1)
        TEX[h] = np.concatenate([top, bot], axis=0)
    # star field: an equirectangular sky, sparse points with a soft falloff
    rng = np.random.default_rng(7)
    sh, sw = 2048, 4096
    sky = np.zeros((sh, sw), np.float32)
    n = 5200
    z = rng.uniform(-1, 1, n); lon = rng.uniform(0, 2 * np.pi, n)
    yy = ((np.arcsin(z) / np.pi + 0.5) * (sh - 1)).astype(int); xx = (lon / (2 * np.pi) * (sw - 1)).astype(int)
    mag = rng.pareto(2.6, n).astype(np.float32) * 0.22 + 0.10
    np.maximum.at(sky, (yy, xx), np.clip(mag, 0, 1.0))
    # widen each star slightly so it survives resampling
    k = sky.copy()
    for dy, dx, wgt in [(0, 1, .55), (0, -1, .55), (1, 0, .55), (-1, 0, .55), (1, 1, .3), (1, -1, .3), (-1, 1, .3), (-1, -1, .3)]:
        k = np.maximum(k, np.roll(np.roll(sky, dy, 0), dx, 1) * wgt)
    TEX['stars'] = k


def bilinear(tex, x, y, wrap_x=False):
    h, w = tex.shape[:2]
    x0 = np.floor(x).astype(np.int32); y0 = np.floor(y).astype(np.int32)
    fx = (x - x0).astype(np.float32); fy = (y - y0).astype(np.float32)
    x1 = x0 + 1; y1 = y0 + 1
    if wrap_x:
        x0 %= w; x1 %= w
    else:
        np.clip(x0, 0, w - 1, out=x0); np.clip(x1, 0, w - 1, out=x1)
    np.clip(y0, 0, h - 1, out=y0); np.clip(y1, 0, h - 1, out=y1)
    if tex.ndim == 3:
        fx = fx[:, None]; fy = fy[:, None]
    a = tex[y0, x0].astype(np.float32); b = tex[y0, x1].astype(np.float32)
    c = tex[y1, x0].astype(np.float32); d = tex[y1, x1].astype(np.float32)
    top = a + (b - a) * fx; bot = c + (d - c) * fx
    return top + (bot - top) * fy


def camera(i, n=N):
    """Camera state for frame i: altitude, sub-point, roll, lens shift."""
    p = i / (n - 1)
    u = 0.55 * p + 0.45 * float(smooth(p))          # gentle ease at both ends
    alt = math.exp(math.log(H0) + (math.log(H1) - math.log(H0)) * u)
    k = float((1 - smooth(u / 0.46)) ** 2)           # how far the camera still is from the target, 1 -> 0
    off = math.radians(START_OFFSET_DEG) * k
    # walk from the target along a great circle by `off` at the start bearing
    la1, lo1 = math.radians(TGT[0]), math.radians(TGT[1]); br = math.radians(START_BEARING)
    la2 = math.asin(math.sin(la1) * math.cos(off) + math.cos(la1) * math.sin(off) * math.cos(br))
    lo2 = lo1 + math.atan2(math.sin(br) * math.sin(off) * math.cos(la1), math.cos(off) - math.sin(la1) * math.sin(la2))
    roll = START_ROLL * float(1 - smooth(u / 0.5))
    sh = float(1 - smooth(u / 0.42))
    return dict(p=p, u=u, alt=alt, lat=math.degrees(la2), lon=math.degrees(lo2), roll=roll,
                shift=(START_SHIFT[0] * sh, START_SHIFT[1] * sh))


def render(i, w=W, h=H, ss=SS):
    cam = camera(i)
    ws, hs = int(round(w * ss)), int(round(h * ss))
    alt = cam['alt']
    nS = unit(cam['lat'], cam['lon'])
    C = nS * (R + alt)
    fwd = -nS
    z = np.array([0.0, 0.0, 1.0])
    east = np.cross(z, nS); east /= np.linalg.norm(east)
    north = np.cross(nS, east)
    cr, sr = math.cos(cam['roll']), math.sin(cam['roll'])
    right = cr * east + sr * north
    up = cr * north - sr * east
    t = math.tan(FOVY / 2); asp = w / h
    xs = (np.arange(ws) + 0.5) / ws * 2 - 1 + cam['shift'][0]
    ys = 1 - (np.arange(hs) + 0.5) / hs * 2 + cam['shift'][1]
    X, Y = np.meshgrid(xs * t * asp, ys * t)
    D = fwd[None, None, :] + X[..., None] * right + Y[..., None] * up
    D /= np.linalg.norm(D, axis=2, keepdims=True)
    D = D.reshape(-1, 3)
    b = D @ C
    c = C @ C - R * R
    disc = b * b - c
    hit = disc > 0
    out = np.zeros((ws * hs, 3), np.float32)
    sun = unit(*SUN)

    # ---------- space: stars and the atmosphere's glow beyond the limb ----------
    miss = ~hit
    if miss.any():
        Dm = D[miss]
        slon = np.arctan2(Dm[:, 1], Dm[:, 0]) % (2 * np.pi); slat = np.arcsin(np.clip(Dm[:, 2], -1, 1))
        st = TEX['stars']
        sv = bilinear(st, slon / (2 * np.pi) * (st.shape[1] - 1), (0.5 - slat / np.pi) * (st.shape[0] - 1), wrap_x=True)
        col = sv[:, None] * np.array([0.92, 0.95, 1.0], np.float32) * 235.0
        # closest approach of the ray to the planet
        s_min = -b[miss]
        Pm = C[None, :] + s_min[:, None] * Dm
        dist = np.linalg.norm(Pm, axis=1)
        h_min = dist - R
        nrm = Pm / dist[:, None]
        day = smooth((nrm @ sun + 0.22) / 0.5)
        glow = np.exp(-h_min / 95.0) * 0.95 + np.exp(-h_min / 420.0) * 0.16
        glow = (glow * (0.06 + 0.94 * day)).astype(np.float32)
        warm = smooth(1 - np.abs(nrm @ sun) / 0.35)[:, None].astype(np.float32)   # sunset band near the terminator
        gcol = np.array([92, 158, 255], np.float32) * (1 - warm * 0.55) + np.array([255, 150, 84], np.float32) * (warm * 0.55)
        col = col * (1 - np.clip(glow, 0, 1))[:, None] + gcol * glow[:, None]
        out[miss] = col

    # ---------- the planet ----------
    if hit.any():
        Dh = D[hit]
        s = -b[hit] - np.sqrt(disc[hit])
        P = C[None, :] + s[:, None] * Dh
        nrm = P / R
        lat = np.degrees(np.arcsin(np.clip(nrm[:, 2], -1, 1)))
        lon = np.degrees(np.arctan2(nrm[:, 1], nrm[:, 0]))
        wt = TEX['world']
        gx = (lon + 180.0) / 360.0 * wt.shape[1] - 0.5
        gy = (90.0 - lat) / 180.0 * wt.shape[0] - 0.5
        col = bilinear(wt, gx, gy, wrap_x=True)
        ngt = bilinear(TEX['night'], gx, gy, wrap_x=True)
        # ground size of one supersampled pixel at nadir, km
        g = 2 * alt * t / hs
        for hw in LEVELS:
            tex = TEX[hw]; n = tex.shape[0]
            texel = 2 * hw * 111.2 / n
            fade = float(np.clip((texel / g - 0.30) / 0.22, 0, 1))
            if fade <= 0:
                continue
            u = (lon - (LON0 - hw)) / (2 * hw) * n - 0.5
            v = ((LAT0 + hw) - lat) / (2 * hw) * n - 0.5
            edge = np.minimum(np.minimum(u, n - 1 - u), np.minimum(v, n - 1 - v)) / (0.10 * n)
            inside = edge > 0
            if not inside.any():
                continue
            wgt = (smooth(edge[inside]) * fade).astype(np.float32)[:, None]
            smp = bilinear(tex, u[inside], v[inside])
            col[inside] = col[inside] * (1 - wgt) + smp * wgt

        # the mosaic's open water switches between a flat navy fill and grey-teal imagery;
        # bring both to one deep navy and keep the turquoise shallows
        col = col / 255.0
        r_, g_, b_ = col[:, 0], col[:, 1], col[:, 2]
        water = smooth((b_ - r_ - 0.012) / 0.04) * smooth((0.40 - r_) / 0.08)
        shal = smooth((g_ - 0.30) / 0.16)
        lumv = (r_ + g_ + b_) / 3
        deep = np.array([0.036, 0.108, 0.235], np.float32)[None, :] * (0.82 + 0.9 * np.clip(lumv - 0.17, -0.1, 0.25))[:, None]
        reef = col * np.array([0.62, 1.04, 1.08], np.float32)
        sea = deep * (1 - shal)[:, None] + reef * shal[:, None]
        col = col * (1 - water)[:, None] + sea * water[:, None]
        # grade the land: more contrast, then a filmic shoulder so the sands keep their detail
        col = np.clip(col, 0, 1) ** 1.42
        mu = nrm @ sun                                   # cosine of the sun's zenith angle
        day = smooth((mu + 0.10) / 0.36).astype(np.float32)[:, None]
        low = (1 - smooth(mu / 0.55)).astype(np.float32)[:, None]      # 1 near the terminator, 0 under a high sun
        tint = np.array([1.0, 1.0, 1.0], np.float32) * (1 - low) + np.array([1.10, 0.86, 0.62], np.float32) * low
        def lum(m):
            return 0.34 + 0.72 * smooth((m + 0.05) / 0.9)
        # the camera's exposure settles on the target as it closes in
        expo = 1.0 + (1.0 / float(lum(float(unit(*TGT) @ sun))) - 1.0) * float(smooth((cam['u'] - 0.22) / 0.4))
        x = col * tint * lum(mu).astype(np.float32)[:, None] * expo * 1.45
        lit = x * (1 + x / 2.6) / (1 + x)
        # night side: city lights over a faint blue earthshine
        nl = (ngt / 255.0) ** 1.5 * np.array([1.0, 0.82, 0.52], np.float32) * 1.7
        dark = col * np.array([0.05, 0.08, 0.16], np.float32) + nl
        col = dark * (1 - day) + lit * day
        # atmosphere seen from above: blue haze thickening toward the limb
        cosv = -(Dh * nrm).sum(1)
        fres = ((1 - np.clip(cosv, 0, 1)) ** 2.4).astype(np.float32)[:, None]
        hazecol = np.array([0.36, 0.60, 1.0], np.float32) * (1 - low * 0.5) + np.array([1.0, 0.56, 0.30], np.float32) * (low * 0.5)
        hz = np.clip(fres * 1.05 + 0.045, 0, 1) * (0.05 + 0.95 * day)
        col = col * (1 - hz * 0.9) + hazecol * hz
        out[hit] = np.clip(col, 0, 1) * 255.0

    img = Image.fromarray(np.clip(out.reshape(hs, ws, 3), 0, 255).astype(np.uint8))
    if ss != 1:
        img = img.resize((w, h), Image.LANCZOS)
    return img, cam


def work(args):
    i, out, w, h, ss = args
    img, cam = render(i, w, h, ss)
    img.save(os.path.join(out, f'f{i:04d}.jpg'), quality=96, subsampling=0)
    return i


if __name__ == '__main__':
    sat, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    pos = [a for a in sys.argv[3:] if not a.startswith('--')]
    load(sat)
    if '--preview' in sys.argv:
        idx = [int(a) for a in pos] or [0, 60, 120, 180, 240, 300, 360, N - 1]
        for i in idx:
            img, cam = render(i, W // 2, H // 2, 1.5)
            img.save(os.path.join(out, f'p{i:04d}.jpg'), quality=90)
            print(i, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in cam.items()}, flush=True)
    else:
        a, b = (int(pos[0]), int(pos[1])) if len(pos) >= 2 else (0, N - 1)
        from multiprocessing import Pool
        with Pool(4) as pool:
            for k in pool.imap_unordered(work, [(i, out, W, H, SS) for i in range(a, b + 1)]):
                if k % 24 == 0:
                    print('frame', k, flush=True)
        json.dump([camera(i) for i in range(N)], open(os.path.join(out, 'camera.json'), 'w'))
