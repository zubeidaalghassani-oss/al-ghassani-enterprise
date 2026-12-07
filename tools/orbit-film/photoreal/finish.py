"""Finish the frames: trim the generator's letterbox lines, cut the phone film, write the timing.

The generated clips carry four black rows at the top and bottom of every frame. Each landscape frame is
cropped inside them and scaled back to 1920 x 1080 (about one per cent), in place.

The phone film is a 608 x 1080 window on the landscape frames. It starts to the right of centre, to
keep the space station in view, and settles on the centre during the first seconds.

usage: finish.py <film_dir> [join_second ...]
changes <film_dir>/l/f%04d.jpg, writes <film_dir>/p/f%04d.jpg and <film_dir>/timing.json
"""
import sys, os, json, glob
from PIL import Image

W, H = 1920, 1080
TRIM = 7                      # rows to drop top and bottom: four black ones and the ringing next to them
PW, PH = 608, 1080
P_START, P_SETTLE = 0.62, 2.6


def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


if __name__ == '__main__':
    film = sys.argv[1]
    joins = [float(v) for v in sys.argv[2:]]
    files = sorted(glob.glob(os.path.join(film, 'l', 'f*.jpg')))
    os.makedirs(os.path.join(film, 'p'), exist_ok=True)
    side = round(TRIM * W / H)
    for k, f in enumerate(files):
        im = Image.open(f).convert('RGB')
        im = im.crop((side, TRIM, W - side, H - TRIM)).resize((W, H), Image.LANCZOS)
        im.save(f, quality=95, subsampling=0)
        cx = P_START + (0.5 - P_START) * smooth(k / 24 / P_SETTLE)
        x0 = int(round(min(max(cx * W - PW / 2, 0), W - PW)))
        im.crop((x0, 0, x0 + PW, PH)).save(os.path.join(film, 'p', f'f{k:04d}.jpg'), quality=95, subsampling=0)
    n = len(files)
    json.dump({'frames': n, 'fps': 24, 'duration': n / 24, 'joins_s': joins}, open(os.path.join(film, 'timing.json'), 'w'))
    print('frames', n, 'duration', round(n / 24, 3))
