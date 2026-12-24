# what the phone shows: a live picture of the code, the search brackets, the answer. PIL pictures, sizes in screen pixels
import numpy as np, os, math, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.abspath(__file__)) + '/../popcorn/'; B = ImageFont.Layout.BASIC; YEL, GRN = (255, 210, 50), (52, 199, 89)
EN = bool(os.environ.get('EN'))
def he(d, s, xy, size, fill, anchor='c'):
    if EN: g = ImageFont.truetype(R + 'rubik-la.ttf', size, layout_engine=B); w = g.getlength(s); bb = g.getbbox('H'); d.text((xy[0] - (w / 2 if anchor == 'c' else w), xy[1] - (bb[1] + bb[3]) / 2), s, font=g, fill=fill); return w
    s = re.sub(r'[0-9][0-9:.]*', lambda m: m.group()[::-1], s)
    """right to left text with the channel font; other signs from the latin file"""
    f, g = ImageFont.truetype(R + 'rubik-he.ttf', size, layout_engine=B), ImageFont.truetype(R + 'rubik-la.ttf', size, layout_engine=B); q = lambda c: f if '\u0590' <= c <= '\u05ff' or c == ' ' else g; w = sum(q(c).getlength(c) for c in s); x = xy[0] + (w / 2 if anchor == 'c' else 0); bb = f.getbbox('ם')
    for c in s: x -= q(c).getlength(c); d.text((x, xy[1] - (bb[1] + bb[3]) / 2), c, font=q(c), fill=fill)
    return w
def view(code, quad, W=1000, H=460, bg=(104, 72, 42)):
    """the code picture (PIL, RGBA) seen by the phone: quad = four corners on the screen (tl, tr, br, bl)"""
    im = Image.new('RGB', (W, H), bg); w, h = code.size; A, b = [], []
    for (x, y), (u, v) in zip(quad, ((0, 0), (w, 0), (w, h), (0, h))): A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; b += [u, v]
    k = np.linalg.solve(np.array(A, float), np.array(b, float)); q = code.transform((W, H), Image.PERSPECTIVE, k, Image.BICUBIC); im.paste(q, (0, 0), q); return im
def brackets(d, q, col, w=9, L=.26):
    q = [np.array(p, float) for p in q]
    for i in range(4): p, a, b = q[i], q[(i + 1) % 4], q[i - 1]; d.line([tuple(p + (a - p) * L), tuple(p), tuple(p + (b - p) * L)], fill=col, width=w, joint='curve'); d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=col)
def tick(d, x, y, r, col=GRN): d.ellipse((x - r, y - r, x + r, y + r), fill=col); d.line([(x - r * .45, y + r * .02), (x - r * .10, y + r * .38), (x + r * .48, y - r * .34)], fill=(255, 255, 255), width=int(r * .26), joint='curve')
def cross(d, x, y, r, col=(235, 60, 50)): d.ellipse((x - r, y - r, x + r, y + r), fill=col); [d.line([(x - s * r * .38, y - r * .38), (x + s * r * .38, y + r * .38)], fill=(255, 255, 255), width=int(r * .24)) for s in (-1, 1)]
