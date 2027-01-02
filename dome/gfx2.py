# the numbers: one calm broadcast style. thin line, small label, rolling digits. captions stay in gfx.py
import math
from gfx import *
import gfx as G
FW = os.path.dirname(os.path.abspath(__file__)) + '/fonts/'
def fnt(w, s, lat=False): p = FW + f'heebo{"l" if lat else ""}{w}.ttf'; return ImageFont.truetype(p if os.path.exists(p) else (FLA if lat else FHE), s, layout_engine=B)
AMB = (255, 176, 64); _g = {}
def run(d, x, y, t, w, s, fill, right=True):
    """one line of text, right aligned at x; hebrew visual order"""
    he = lambda c: '\u0590' <= c <= '\u05ff'; fh, fl = fnt(w, s), fnt(w, s, True); q = ' '.join(rtl(t.split(' '))) if any(map(he, t)) else t; W_ = sum((fh if he(c) else fl).getlength(c) for c in q); x -= W_ if right else 0
    for c in q: f = fh if he(c) else fl; d.text((x, y), c, font=f, fill=fill, anchor='ls'); x += f.getlength(c)
    return W_
def digit(s, w):
    k = (s, w)
    if k not in _g:
        f = fnt(w, s, True); cw = int(max(f.getlength(c) for c in '0123456789')) + 2; h = int(s * 1.16); im = Image.new('L', (cw, h * 11), 0); d = ImageDraw.Draw(im); [d.text((cw / 2, h * i + s * .96), str(i % 10), font=f, fill=255, anchor='ms') for i in range(11)]; _g[k] = (im, cw, h)
    return _g[k]
def card(fr, t, t0, end, label_, val, unit, roll=.9, y=430, k=1., size=168):
    """label / line / rolling number + unit, right aligned"""
    if not t0 <= t < end: return
    a = ease((t - t0) / .28); o = a * (1 - ease((t - end + .16) / .16)); L = Image.new('RGBA', (1000, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(L); X = 930; A = lambda q: int(255 * q * o)
    d.rectangle([X + 26, 60 + 250 * (1 - a), X + 32, 310], fill=AMB + (A(1),)); run(d, X + 24 * (1 - a), 100, label_, 500, 46, (255, 255, 255, A(.82)))
    if isinstance(val, int):
        s = f'{val:,}'; im, cw, h = digit(size, 700); fl = fnt(700, size, True); wd = [cw if c.isdigit() else int(fl.getlength(c)) for c in s]; x = X - sum(wd); u = min(1, max(0, (t - t0 - .05) / roll)); n = len(s)
        uw = run(d, x - 26 + 24 * (1 - a), 262, unit, 500, 62, (255, 255, 255, A(.9)))
        for i, c in enumerate(s):
            if c.isdigit():
                e = 1 - (1 - min(1, u * (1.0 + .0 * i))) ** 3.2; p = (int(c) + 10 * (1 + (n - i) * .45) * (1 - e) * (-1)) % 10; st = im.crop((0, int(p * h), cw, int(p * h) + h)); z = Image.new('RGBA', st.size, (255, 255, 255, 0)); z.putalpha(st.point(lambda q: int(q * o))); L.alpha_composite(z, (int(x), 262 - int(size * .96)))
            else: d.text((x, 262), c, font=fl, fill=(255, 255, 255, A(.9)), anchor='ls')
            x += wd[i]
        d.rectangle([X - 560, 296, X, 298], fill=(255, 255, 255, A(.28))); d.rectangle([X - 560 * (1 - (1 - u) ** 3.2), 295, X, 299], fill=AMB + (A(1),))
    else: run(d, X + 24 * (1 - a), 240, val, 700, 128, (255, 255, 255, A(1))); d.rectangle([X - 560 * a, 295, X, 299], fill=AMB + (A(1),))
    sh = Image.new('RGBA', L.size, (0, 0, 0, 0)); sh.putalpha(L.getchannel('A').filter(ImageFilter.GaussianBlur(16)).point(lambda q: min(255, int(q * 1.25)))); fr.alpha_composite(sh, (40, y - 200)); fr.alpha_composite(L, (40, y - 200))
def tag(fr, x, y, t_, a, side=1):
    """thin pointer with a size"""
    d = ImageDraw.Draw(fr, 'RGBA'); d.line([(x, y), (x + side * 90 * a, y - 60 * a)], fill=(255, 255, 255, int(220 * a)), width=3); d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=AMB + (int(255 * a),)); run(d, x + side * 100 + (0 if side < 0 else 150), y - 66, t_, 700, 62, (255, 255, 255, int(255 * a)))
def draw(fr, t, S):
    s = lambda n, d=0.: S[n][0] + d; e = lambda n: S[n][1]
    card(fr, t, s('b2', .02), s('b2', 1.50), 'מרחק', 1600, 'ק"מ', 1.0); card(fr, t, s('b2', 1.52), e('b2'), 'זמן טיסה', 12, 'דקות', .5)
    card(fr, t, s('c1', .15), e('c1'), 'מהירות', 11000, 'קמ"ש', 1.15); card(fr, t, s('c2', .1), e('c2'), 'לעומת כדור רובה', 'פי 3', '')
    if s('e2', .55) < t < e('e2'): a = ease((t - s('e2', .55)) / .25); tag(fr, 700, 420, '16 מ׳', a); tag(fr, 320, 985, '3 מ׳', a, -1)
    card(fr, t, s('f2', .15), e('f2'), 'גובה', 100, 'ק"מ', 1.3)
    card(fr, t, s('g1', .25), e('g1'), 'חץ 3, מחיר ליירוט', 6700000, '₪', 1.4, size=150); card(fr, t, s('h2', 1.02), e('h2'), 'כיפת ברזל, מחיר ליירוט', 100000, '₪', .55)
    card(fr, t, s('i2', .4), s('i2', 1.72), 'נחשפה', '2014', ''); card(fr, t, s('i2', 1.85), e('i2'), 'הגיעה לצה"ל', '2025', ''); card(fr, t, s('i3', 1.3), e('i3'), 'אור איתן, מחיר ליירוט', 'כמה שקלים', '')
