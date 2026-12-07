"""Cut the aircraft out of the flat magenta background it was generated on.

usage: cutout.py <still.png> <cutout.png>
The still is an image on a pure magenta (#FF00FF) field, like a chroma key screen. Writes an RGBA PNG.
"""
import sys
import numpy as np
from PIL import Image, ImageFilter

if __name__ == '__main__':
    src, dst = sys.argv[1:3]
    p = np.asarray(Image.open(src).convert('RGB'), dtype=np.float32)
    m = np.minimum(p[..., 0], p[..., 2]) - p[..., 1]              # how magenta a pixel is
    a = 1 - np.clip((m - 25) / (215 - 25), 0, 1)
    a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8)),
                   dtype=np.float32) / 255
    al = np.maximum(a, 1e-3)[..., None]
    c = np.clip((p - (1 - al) * np.array([255, 0, 255], dtype=np.float32)) / al, 0, 255)   # take the background's share out of edge pixels
    edge = a < 0.98
    spill = np.maximum(np.minimum(c[..., 0], c[..., 2]) - c[..., 1], 0)
    c[..., 0] = np.where(edge, c[..., 0] - spill * 0.9, c[..., 0])
    c[..., 2] = np.where(edge, c[..., 2] - spill * 0.9, c[..., 2])
    c[..., 1] = np.where(edge, np.minimum(c[..., 1], np.maximum(c[..., 0], c[..., 2])), c[..., 1])
    Image.fromarray(np.dstack([np.clip(c, 0, 255), a * 255]).astype(np.uint8), 'RGBA').save(dst)
