# numbers and targets drawn over the picture
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = ImageFont.Layout.BASIC; FHE, FLA = R + '/popcorn/rubik-he.ttf', R + '/popcorn/rubik-la.ttf'
YEL, WH, CY, RED = (255, 217, 61, 255), (255, 255, 255, 255), (110, 225, 255, 255), (255, 74, 52, 255); _c = {}
ease = lambda x: 1 - (1 - max(0, min(1, x))) ** 3
def back(u): u = max(0., min(1., u)) - 1; return 1 + 2.7 * u ** 3 + 1.7 * u * u
def rtl(words):          # visual order: words from the right, digits stay left to right
    he = lambda c: '\u0590' <= c <= '\u05ff'; import re; return [re.sub(r'[0-9][0-9,.]*', lambda m: m.group()[::-1], w)[::-1] if any(map(he, w)) else w for w in words][::-1]
def label(txt, size, col=WH, st=10, glow=None):
    k = (txt, size, col, st, glow)
    if k in _c: return _c[k]
    fh, fl = (ImageFont.truetype(f, size, layout_engine=B) for f in (FHE, FLA)); he = lambda c: '\u0590' <= c <= '\u05ff'; ws = rtl(txt.split(' ')) if any(map(he, txt)) else [txt]; sp = size * .26; w = sum((fh if he(c) else fl).getlength(c) for q in ws for c in q) + sp * (len(ws) - 1); bb = fh.getbbox('םק'); p = 60; im = Image.new('RGBA', (int(w) + 2 * p, bb[3] - bb[1] + 2 * p), (0, 0, 0, 0))
    def run(d, off=0, **a):
        x = p
        for q in ws:
            for c in q: f = fh if he(c) else fl; d.text((x, p - bb[1] + off), c, font=f, **a); x += f.getlength(c)
            x += sp
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); run(ImageDraw.Draw(sh), 6, fill=(0, 0, 0, 190), stroke_width=st, stroke_fill=(0, 0, 0, 190)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    if glow: g = Image.new('RGBA', im.size, glow[:3] + (0,)); run(ImageDraw.Draw(g), fill=glow[:3] + (230,), stroke_width=st // 2, stroke_fill=glow[:3] + (230,)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(20)))
    d = ImageDraw.Draw(im); run(d, fill=col, stroke_width=st, stroke_fill=(10, 10, 14, 255)); run(d, fill=col); _c[k] = im
    if len(_c) > 500: _c.pop(next(iter(_c)))
    return im
def put(fr, im, x, y, sc=1., al=1.):
    if sc != 1: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
    if al < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda p: int(p * al)))
    fr.alpha_composite(im, (max(0, int(x - im.width / 2)), max(0, int(y - im.height / 2)))) if im.width <= fr.width else put(fr, im, x, y, (fr.width - 4) / im.width)
def count(fr, t, t0, t1, v, unit, y=400, end=9., col=YEL, t2=None, size=190, step=1, pre=''):
    """a number that runs up and lands with a punch"""
    if not t0 <= t < end: return
    u = min(1., (t - t0) / (t1 - t0)); n = v if u >= 1 else int(v * (1 - (1 - u) ** 2.2) // step * step); z = ease((t - t0) / .15); k = 1 + .22 * math.exp(-9 * (t - t1)) * (t >= t1); o = 1 - ease((t - end + .14) / .14); put(fr, label(pre + f'{n:,}', size, col, 14, col), 540, y, (.8 + .2 * z) * k, z * o); put(fr, label(unit, 84, WH, 10), 540, y + size * .78, .9 + .1 * z, z * o)
def brackets(fr, x, y, r, col, al=1., rot=0.):
    d = ImageDraw.Draw(fr, 'RGBA'); c = col[:3] + (int(235 * al),)
    for a in range(4): q = math.radians(45 + 90 * a + rot); px, py = x + r * 1.35 * math.cos(q), y + r * 1.35 * math.sin(q); ux, uy = -math.cos(q + math.pi / 4), -math.sin(q + math.pi / 4); vx, vy = -math.cos(q - math.pi / 4), -math.sin(q - math.pi / 4); L = r * .55; [d.line([(px, py), (px + L * a_, py + L * b_)], fill=c, width=7) for a_, b_ in ((ux, uy), (vx, vy))]
def draw(fr, t, S):
    """t = film clock; S = {shot: (from, to)}"""
    s = lambda n, d=0.: S[n][0] + d
    count(fr, t, s('b2', .02), s('b2', 1.30), 1600, 'ק"מ', 390, s('b2', 1.52), step=10); count(fr, t, s('b2', 1.56), s('b2', 2.15), 12, 'דקות', 390, S['b2'][1], RED)
    count(fr, t, s('c1', .22), s('c1', 1.25), 11000, 'קמ"ש', 390, S['c1'][1] + .02, step=50)
    if s('c2', .1) < t < S['c2'][1]: z = back((t - s('c2', .1)) / .22); put(fr, label('פי 3', 210, YEL, 14, YEL), 540, 400, max(.05, z))
    if s('e2', .5) < t < S['e2'][1]: z = ease((t - s('e2', .5)) / .2); put(fr, label('16 מ׳', 110, RED, 12), 760, 380, z, z); put(fr, label('3 מ׳', 90, CY, 12), 290, 1010, z, z)
    if s('f1', .9) < t < S['f1'][1]: z = back((t - s('f1', .9)) / .22); put(fr, label('חץ 3', 200, CY, 14, CY), 540, 400, max(.05, z))
    count(fr, t, s('f2', .20), s('f2', 1.55), 100, 'ק"מ', 390, S['f2'][1], CY)
    count(fr, t, s('g1', .30), s('g1', 1.72), 6700000, 'שקל לירייה', 390, S['g1'][1], step=10000, size=170)
    if s('h2', .05) < t < s('h2', .95): u = (t - s('h2', .05)) / .9; brackets(fr, 540, 900 - 40 * (1 - u), 330 - 190 * ease(u), RED if u > .7 else CY, 1, 90 * (1 - ease(u)))
    count(fr, t, s('h2', 1.05), s('h2', 1.60), 100000, 'שקל', 390, S['h2'][1], step=500)
    if s('i1', .9) < t < S['i1'][1]: z = back((t - s('i1', .9)) / .22); put(fr, label('אור איתן', 180, CY, 14, CY), 540, 400, max(.05, z))
    count(fr, t, s('i2', .45), s('i2', .95), 2014, 'נחשפה', 390, s('i2', 1.72), CY) if False else None
    if s('i2', .5) < t < s('i2', 1.72): z = back((t - s('i2', .5)) / .2); put(fr, label('2014', 210, CY, 14, CY), 540, 400, max(.05, z))
    if s('i2', 1.9) < t < S['i2'][1]: z = back((t - s('i2', 1.9)) / .2); put(fr, label('2025', 210, YEL, 14, YEL), 540, 400, max(.05, z))
    if s('i3', .05) < t < s('i3', 1.25): u = (t - s('i3', .05)) / .5; brackets(fr, 560, 880, 420 - 170 * ease(u), CY, 1, 60 * (1 - ease(u)))
    if s('i3', 1.45) < t < S['i3'][1]: z = back((t - s('i3', 1.45)) / .2); put(fr, label('כמה שקלים', 165, YEL, 14, YEL), 540, 400, max(.05, z))
    if s('j1', .95) < t < S['j2'][0] + .1: z = back((t - s('j1', .95)) / .2); put(fr, label('חינם', 220, (120, 255, 150, 255), 14, (120, 255, 150, 255)), 540, 400, max(.05, z))
