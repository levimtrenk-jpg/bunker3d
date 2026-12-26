# English = the Hebrew frame with small re-rendered rectangles laid over it (soft edge, none at the border of the picture)
import re, os, numpy as np
from PIL import Image, ImageFilter
def index(folder):
    """{frame name: [(x, y, file)]}"""
    d = {}
    for f in sorted(os.listdir(folder)):
        m = re.match(r'(.+)_(\d+)_(\d+)\.(png|jpg)$', f)
        if m: d.setdefault(m[1], []).append((int(m[2]), int(m[3]), f'{folder}/{f}'))
    return d
def lay(im, L, soft=12):
    for x, y, f in L:
        p = Image.open(f).convert('RGB'); w, h = p.size; W, H = im.size; yy, xx = np.mgrid[:h, :w].astype(np.float32); big = 1e6; a = np.minimum.reduce([xx + 1 if x > 0 else xx * 0 + big, yy + 1 if y > 0 else xx * 0 + big, w - xx if x + w < W else xx * 0 + big, h - yy if y + h < H else xx * 0 + big]) / soft; im.paste(p, (x, y), Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)))
    return im
