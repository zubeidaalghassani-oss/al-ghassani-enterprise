"""Final leg of the descent: the camera drops through a sunlit cloud layer above the
coast and comes out facing the Dubai skyline at golden hour.

usage: final_leg.py <last_zoom_frame> <skyline_image> <out_dir> <first_index> [frames]
The skyline image must already have the frame's aspect ratio; the last frame written
is exactly that image, so the film ends on the site's hero photograph.
"""
import sys, os, math
import numpy as np
from PIL import Image, ImageFilter


def smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def fractal(n, seed, octaves=7, base=3, gain=0.56):
    rng = np.random.default_rng(seed)
    out = np.zeros((n, n), np.float32); amp = 1.0; tot = 0.0; res = base
    for _ in range(octaves):
        g = Image.fromarray((rng.random((res, res)) * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC)
        out += np.asarray(g, np.float32) / 255.0 * amp
        tot += amp; amp *= gain; res *= 2
    out /= tot
    lo, hi = np.percentile(out, [2, 98])
    return np.clip((out - lo) / (hi - lo), 0, 1).astype(np.float32)


def zoomed(img, z, size, cx=0.5, cy=0.5, dx=0.0, dy=0.0, resample=Image.BICUBIC):
    """Sample `img` magnified z times about (cx, cy) (fractions of the image), shifted by dx, dy (fractions of the output)."""
    W, H = size
    iw, ih = img.size
    a = (iw / z) / W
    b = (ih / z) / H
    c = iw * cx - a * W * (0.5 + dx)
    f = ih * cy - b * H * (0.5 + dy)
    return img.transform(size, Image.AFFINE, (a, 0, c, 0, b, f), resample)


def main():
    last, sky, out, first = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
    n = int(sys.argv[5]) if len(sys.argv) > 5 else 120
    A = Image.open(last).convert('RGB')
    W, H = A.size
    B = Image.open(sky).convert('RGB')
    assert abs(B.size[0] / B.size[1] - W / H) < 0.01, (B.size, (W, H))
    Bfull = B.resize((W, H), Image.LANCZOS)
    nw, nh = W // 2, H // 2
    N = 2048
    # float images: 8-bit noise magnified this far would show its steps
    n1 = Image.fromarray(fractal(N, 11))
    n2 = Image.fromarray(fractal(N, 23, base=4))
    n3 = Image.fromarray(fractal(N, 37, base=5, gain=0.62))
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    os.makedirs(out, exist_ok=True)
    for k in range(n):
        t = k / (n - 1)
        # ----- what lies behind the cloud: the coast from above, then the skyline -----
        if t < 0.38:
            g = t / 0.38
            za = math.exp(1.25 * g * g + 0.25 * g)                       # keeps falling, faster
            under = zoomed(A, za, (W, H))
            if g > 0.05:
                under = under.filter(ImageFilter.GaussianBlur(radius=7.0 * g * W / 1920))
            under = np.asarray(under, np.float32)
            haze = np.array([236, 214, 186], np.float32)
            under = under + (haze - under) * (0.55 * float(smooth(g)))
        else:
            e = float(smooth((t - 0.38) / 0.60))
            zb = 1.0 + 0.17 * (1 - e)
            under = np.asarray(zoomed(B, zb, (W, H), dy=0.055 * (1 - e)), np.float32) if e < 1 else np.asarray(Bfull, np.float32)
        # ----- the cloud layer rushing past -----
        cov = float(smooth((t - 0.03) / 0.30) * (1 - smooth((t - 0.40) / 0.36)))
        if cov > 0.001:
            z1 = math.exp(2.3 * t); z2 = math.exp(3.1 * t + 0.4)
            a1 = np.asarray(zoomed(n1, z1, (nw, nh), cx=0.52, cy=0.48), np.float32)
            a2 = np.asarray(zoomed(n2, z2, (nw, nh), cx=0.47, cy=0.55), np.float32)
            sh = np.clip(np.asarray(zoomed(n3, z1 * 1.3, (nw, nh), cx=0.5, cy=0.5), np.float32), 0, 1)
            dens = 0.62 * a1 + 0.38 * a2
            alpha = np.clip((dens - ((1 - cov) * 1.42 - 0.42)) / 0.42, 0, 1)
            alpha = alpha * alpha * (3 - 2 * alpha)
            alpha = np.clip(np.asarray(Image.fromarray(np.ascontiguousarray(alpha, np.float32)).resize((W, H), Image.BICUBIC), np.float32), 0, 1)
            sh = np.clip(np.asarray(Image.fromarray(np.ascontiguousarray(sh, np.float32)).resize((W, H), Image.BICUBIC), np.float32), 0, 1)
            dusk = float(smooth((t - 0.24) / 0.30))                      # clouds warm from noon white to sunset
            lit = np.array([255, 244, 226], np.float32) * (1 - dusk) + np.array([255, 198, 150], np.float32) * dusk
            shd = np.array([176, 186, 208], np.float32) * (1 - dusk) + np.array([112, 96, 146], np.float32) * dusk
            light = np.clip(0.08 + 1.25 * sh ** 1.3 + 0.22 * (1 - yy), 0, 1)[..., None]
            ccol = shd + (lit - shd) * light
            under = under + (ccol - under) * alpha[..., None]
        Image.fromarray(np.clip(under, 0, 255).astype(np.uint8)).save(os.path.join(out, f'f{first + k:04d}.jpg'), quality=96, subsampling=0)
    Bfull.save(os.path.join(out, f'f{first + n - 1:04d}.jpg'), quality=96, subsampling=0)


if __name__ == '__main__':
    main()
