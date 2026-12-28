# pictures printed on things: the airmail envelope (front, back), the wall map of the USA, the name plate, the target's card.   python3 tex67.py
import json, math, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D1 = os.path.dirname(os.path.abspath(__file__)); O = D1 + '/assets/tex'; os.makedirs(O, exist_ok=True); HAND = D1 + '/fonts/GveretLevin-Regular.ttf'; HE = D1 + '/../popcorn/rubik-he.ttf'; LA = D1 + '/../popcorn/rubik-la.ttf'; DV = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
g = np.random.default_rng(67)
EN = bool(os.environ.get('EN'))          # English version: the same pictures with English words (envelope name, map, name plate, mail box)
if EN: HAND = D1 + '/fonts/AmaticSC-Bold.ttf'; HE = LA
def noise(w, h, c, oct_=4):
    r = np.zeros((h, w)); a = 1
    for i in range(oct_): k = max(2, int(c * 2 ** i)); q = Image.fromarray((g.random((max(2, k * h // w), k)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC); r += a * (np.asarray(q, float) / 255 - .5); a *= .55
    return r
def paperify(im, base=(236, 224, 196), amt=16, fib=9):
    w, h = im.size; a = np.asarray(im.convert('RGB'), float); n = noise(w, h, 5) * amt * 2 + (g.random((h, w)) - .5) * fib; a = a + n[..., None] * np.array([1, 1.02, 1.12]); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def ink(im, mask, col, k=.92):
    """ink that soaked into the paper: uneven, slightly broken edge"""
    w, h = im.size; m = np.asarray(mask, float) / 255; m = m * np.clip(1.0 + noise(w, h, 90, 3) * .32, 0, 1) * k; a = np.asarray(im, float); return Image.fromarray((a * (1 - m[..., None]) + np.array(col) * m[..., None]).astype(np.uint8))
def mask(w, h): m = Image.new('L', (w, h), 0); return m, ImageDraw.Draw(m)
W, H = 2048, 1170
def border(d1, d2):
    b, p, s = 52, 150, 74
    for k in range(-2, 60):
        x = k * p
        for (dr, off) in ((d1, 0), (d2, p // 2)):
            for y0, y1 in ((0, b), (H - b, H)): dr.polygon([(x + off, y1), (x + off + s * .8, y1), (x + off + s * .8 + b * .6, y0), (x + off + b * .6, y0)], fill=255)
            for x0, x1 in ((0, b), (W - b, W)): dr.polygon([(x0, x + off), (x0, x + off + s * .8), (x1, x + off + s * .8 - b * .6), (x1, x + off - b * .6)], fill=255)
def front(name=None, out='env_front'):
    name = name or (("John Carter",) if EN else ("ג'ון קרטר",))
    im = Image.new('RGB', (W, H), (238, 226, 200)); (m1, d1), (m2, d2) = mask(W, H), mask(W, H); border(d1, d2); im = ink(im, m1, (176, 30, 34)); im = ink(im, m2, (28, 58, 128))
    m, d = mask(W, H); f = ImageFont.truetype(HAND, 300); t = name[0]; bb = d.textbbox((0, 0), t, font=f); d.text(((W - bb[2] - bb[0]) / 2 - 170, 700 - (bb[3] + bb[1]) / 2), t, font=f, fill=255); im = ink(im, m, (24, 32, 74))
    m, d = mask(W, H); d.line((360, 905, 1390, 896), fill=255, width=6); im = ink(im, m, (24, 32, 74), .75)
    sx, sy, sw, sh = 1590, 110, 320, 380; st = Image.new('RGB', (sw, sh), (240, 236, 222)); s = ImageDraw.Draw(st); s.rectangle((22, 22, sw - 22, sh - 22), fill=(168, 44, 34))          # our own stamp: sun over the plains
    s.rectangle((36, 36, sw - 36, sh - 96), fill=(222, 170, 96)); s.ellipse((108, 78, 214, 184), fill=(250, 226, 150)); [s.polygon([(160 + 66 * math.cos(a), 131 + 66 * math.sin(a)), (160 + 118 * math.cos(a + .05), 131 + 118 * math.sin(a + .05)), (160 + 118 * math.cos(a - .05), 131 + 118 * math.sin(a - .05))], fill=(246, 206, 126)) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
    s.polygon([(36, 200), (120, 176), (200, 204), (sw - 36, 184), (sw - 36, sh - 96), (36, sh - 96)], fill=(96, 96, 44)); s.polygon([(36, 236), (150, 214), (sw - 36, 240), (sw - 36, sh - 96), (36, sh - 96)], fill=(62, 74, 38)); s.text((sw / 2, sh - 58), '5¢', font=ImageFont.truetype(DV, 56), fill=(246, 234, 206), anchor='mm')
    pm = Image.new('L', (sw, sh), 255); p = ImageDraw.Draw(pm); [p.ellipse((x - 8, y - 8, x + 8, y + 8), fill=0) for x in range(0, sw + 1, 26) for y in (0, sh)]; [p.ellipse((x - 8, y - 8, x + 8, y + 8), fill=0) for y in range(0, sh + 1, 26) for x in (0, sw)]; sd = Image.new('L', (W, H), 0); sd.paste(pm, (sx + 5, sy + 6)); im = ink(im, sd.filter(ImageFilter.GaussianBlur(5)), (120, 104, 80), .5); im.paste(st, (sx, sy), pm)
    m, d = mask(W, H); cx, cy, r = 1380, 330, 215; [d.ellipse((cx - q, cy - q, cx + q, cy + q), outline=255, width=9) for q in (r, r - 58)]; d.text((cx, cy + 6), '1967', font=ImageFont.truetype(LA, 142), fill=255, anchor='mm')
    for i, c in enumerate('NEBRASKA'): a = math.radians(-90 + (i - 3.5) * 19); q = Image.new('L', (90, 90), 0); ImageDraw.Draw(q).text((45, 45), c, font=ImageFont.truetype(LA, 42), fill=255, anchor='mm'); q = q.rotate(-math.degrees(a) - 90, Image.BICUBIC); m.paste(255, (int(cx + (r - 29) * math.cos(a) - 45), int(cy + (r - 29) * math.sin(a) - 45)), q)
    for k in range(5): d.line([(x, 190 + k * 68 + 13 * math.sin(x / 46)) for x in range(1602, 1990, 6)], fill=255, width=9)
    im = ink(im, m.filter(ImageFilter.GaussianBlur(1.2)), (22, 20, 24), .86); paperify(im).save(f'{O}/{out}.jpg', quality=93)
def back():
    im = Image.new('RGB', (W, H), (234, 221, 193)); (m1, d1), (m2, d2) = mask(W, H), mask(W, H); border(d1, d2); im = ink(im, m1, (176, 30, 34)); im = ink(im, m2, (28, 58, 128)); a = np.asarray(im, float); y, x = np.mgrid[0:H, 0:W]; q = np.zeros((H, W))
    for ax, ay, bx, by in ((0, H, W * .5, H * .46), (W, H, W * .5, H * .46)): dd = np.abs((by - ay) * x - (bx - ax) * y + bx * ay - by * ax) / math.hypot(by - ay, bx - ax); q += np.exp(-(dd / 5) ** 2) * (y > H * .46) * .22
    yy = np.interp(np.abs(np.arange(W) - W / 2), [0, 90, W / 2], [H * .62, H * .59, 0]); dd = y - yy[None]; q += np.exp(-(dd / 7) ** 2) * .34 + np.clip(1 - dd / 34, 0, 1) * (dd > 0) * .20; im = Image.fromarray(np.clip(a * (1 - q[..., None]), 0, 255).astype(np.uint8)); paperify(im).save(f'{O}/env_back.jpg', quality=93)
ST = {'UNITED STATES': (-97, 51.6, 190), 'NEBRASKA': (-99.7, 41.5, 70), 'BOSTON': (-66.2, 41.0, 86)} if EN else {'ארצות הברית': (-97, 51.6, 230), 'נברסקה': (-99.7, 41.5, 92), 'בוסטון': (-66.2, 41.0, 100)}
def lcc(lo, la, l0=-96, p0=37.5, p1=29.5, p2=45.5):
    lo, la = np.radians(lo), np.radians(la); a, b = math.radians(p1), math.radians(p2); n = math.log(math.cos(a) / math.cos(b)) / math.log(math.tan(math.pi / 4 + b / 2) / math.tan(math.pi / 4 + a / 2)); F = math.cos(a) * math.tan(math.pi / 4 + a / 2) ** n / n; r = F / np.tan(math.pi / 4 + la / 2) ** n; r0 = F / math.tan(math.pi / 4 + math.radians(p0) / 2) ** n; t = n * (lo - math.radians(l0)); return r * np.sin(t), r0 - r * np.cos(t)
MW, MH = 4096, 2720; KM = 4700
def mxy(lo, la): x, y = lcc(np.asarray(lo, float), np.asarray(la, float)); return MW * .47 + x * KM, MH * .515 - y * KM
def usmap(src='/tmp/geo'):
    """school wall map: real state borders, muted 1960s printing colours, folds, stains"""
    R = json.load(open(src + '/states.json')); mxy = lambda lo, la: tuple(2 * np.asarray(q) for q in globals()['mxy'](lo, la)); im = Image.new('RGB', (2 * MW, 2 * MH), (150, 180, 178)); d = ImageDraw.Draw(im)
    def rings(gm): return [q for p in (gm['coordinates'] if gm['type'] == 'MultiPolygon' else [gm['coordinates']]) for q in p[:1]]
    for c in json.load(open(src + '/countries.json'))['features']:
        if c['properties']['ADM0_A3'] in ('CAN', 'MEX', 'CUB', 'BHS', 'GTM'):
            for q in rings(c['geometry']): q = np.array(q); q = q[(q[:, 1] > 14) & (q[:, 1] < 62) & (q[:, 0] > -150)]; len(q) > 2 and d.polygon(list(zip(*mxy(q[:, 0], q[:, 1]))), fill=(208, 194, 158))
    PAL = [(222, 178, 104), (206, 134, 92), (164, 176, 112), (226, 204, 140), (190, 148, 120), (148, 164, 128)]; U = [f for f in R['features'] if f['properties']['adm0_a3'] == 'USA' and f['properties']['postal'] not in ('AK', 'HI')]; C = {}; P = {}
    for f in U: P[f['properties']['postal']] = [np.array(q) for q in rings(f['geometry'])]
    pts = {k: {(round(a, 1), round(b, 1)) for q in v for a, b in q} for k, v in P.items()}
    for k in sorted(P, key=lambda k: -len(pts[k])): used = {C[j] for j in C if len(pts[j] & pts[k]) > 1}; C[k] = next((i for i in range(6) if i not in used), 0)
    for k, v in P.items(): [d.polygon(list(zip(*mxy(q[:, 0], q[:, 1]))), fill=(214, 74, 48) if k == 'NE' else PAL[C[k]]) for q in v]
    for c in json.load(open(src + '/lakes.json'))['features']:
        for q in rings(c['geometry']): q = np.array(q); (-125 < q[0][0] < -70 and 25 < q[0][1] < 50) and d.polygon(list(zip(*mxy(q[:, 0], q[:, 1]))), fill=(150, 180, 178))
    m, dm = mask(2 * MW, 2 * MH); [dm.line(list(zip(*mxy(q[:, 0], q[:, 1]))), fill=255, width=12, joint='curve') for v in P.values() for q in v]; m = m.resize((MW, MH), Image.LANCZOS); im = im.resize((MW, MH), Image.LANCZOS); mxy = globals()['mxy']; im = ink(im, m, (92, 62, 44), .8)
    m, dm = mask(MW, MH)
    for t, (lo, la, z) in ST.items(): x, y = mxy(lo, la); dm.text((float(x), float(y)), t, font=ImageFont.truetype(HE, z), fill=255, anchor='mm')
    x, y = mxy(-71.06, 42.36); dm.ellipse((x - 17, y - 17, x + 17, y + 17), fill=255); im = ink(im, m, (58, 34, 26), .92); d = ImageDraw.Draw(im); [d.rectangle((k, k, MW - 1 - k, MH - 1 - k), outline=c, width=w) for k, c, w in ((0, (226, 212, 176), 74), (78, (70, 48, 36), 8), (96, (70, 48, 36), 3))]
    a = np.asarray(im, float); y, x = np.mgrid[0:MH, 0:MW]; q = sum(np.exp(-((x - MW * u) / 9) ** 2) for u in (.25, .5, .75)) + np.exp(-((y - MH * .5) / 9) ** 2); a = a * (1 - .16 * q[..., None]); b = np.clip(noise(MW, MH, 4, 5) - .25, 0, 1)[..., None] * 1.4; a = a * (1 - b) + a * np.array([.72, .60, .42]) * b; paperify(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), amt=11).save(f'{O}/usmap.jpg', quality=90); json.dump({k: [float(v) for v in mxy(*p)] for k, p in dict(omaha=(-96.0, 41.26), lincoln=(-99.0, 41.3), boston=(-71.06, 42.36), wichita=(-97.33, 37.69)).items()} | {'wh': [MW, MH]}, open(D1 + '/map.json', 'w'))
def plate():
    im = Image.new('RGB', (1400, 300), (52, 34, 20)); a = np.asarray(im, float) + noise(1400, 300, 3)[..., None] * 30; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); d.rectangle((26, 26, 1373, 273), outline=(196, 156, 84), width=7); d.text((700, 146), 'Stanley Milgram' if EN else 'סטנלי מילגרם', font=ImageFont.truetype(HE, 150 if EN else 176), fill=(226, 190, 112), anchor='mm'); im.save(f'{O}/plate.jpg', quality=93)
def mail():
    im = Image.new('RGB', (1400, 700), (238, 232, 214)); im = paperify(im, amt=10); m = Image.new('L', im.size, 0); d = ImageDraw.Draw(m); d.rounded_rectangle((30, 30, 1370, 670), 40, outline=255, width=16); d.text((700, 330), 'U.S. MAIL' if EN else 'דואר', font=ImageFont.truetype(HE, 215 if EN else 430), fill=255, anchor='mm'); im = ink(im, m, (24, 58, 140)); im.save(f'{O}/mail.jpg', quality=92)
def phone():
    """a plain friends list of 2016: invented names, faces of our own people, no logo"""
    W, H = 900, 1700; im = Image.new('RGB', (W, H), (246, 247, 250)); d = ImageDraw.Draw(im); F = lambda s: ImageFont.truetype(HE, s); LA = lambda s: ImageFont.truetype(D1 + '/../popcorn/rubik-la.ttf', s); d.rectangle((0, 0, W, 210), fill=(58, 104, 176)); d.text((W - 60, 130), 'החברים שלי', font=F(76), fill='white', anchor='rm'); d.text((60, 130), '2016', font=LA(56), fill=(200, 218, 245), anchor='lm')
    for i, (n, f, c) in enumerate((('דנה כהן', 'hlady', 214), ('אורי כץ', 'hcas', 187), ('נועה ביטון', 'hasw', 342), ('סבא משה', 'hgent', 28), ('אבי פרץ', 'hmil', 156), ('יעל אדרי', 'dafw', 265), ('רון גל', 'dafm', 91))):
        y = 250 + i * 205; d.rounded_rectangle((30, y, W - 30, y + 185), 26, fill='white', outline=(222, 226, 234), width=3); p = f'/tmp/faces/{f}.png'
        if os.path.exists(p): a = Image.open(p).convert('RGB').resize((150, 150), Image.LANCZOS); m = Image.new('L', (600, 600), 0); ImageDraw.Draw(m).ellipse((4, 4, 596, 596), fill=255); im.paste(a, (W - 205, y + 17), m.resize((150, 150), Image.LANCZOS))
        d.text((W - 235, y + 66), n, font=F(58), fill=(32, 36, 46), anchor='rm'); d.text((W - 235, y + 130), str(c), font=LA(40), fill=(120, 128, 142), anchor='rm'); d.text((W - 247 - d.textlength(str(c), font=LA(40)), y + 130), 'חברים', font=F(40), fill=(120, 128, 142), anchor='rm'); d.rounded_rectangle((60, y + 58, 210, y + 126), 20, fill=(228, 236, 250)); d.text((135, y + 92), 'חברה' if f in ('hlady', 'hasw', 'dafw') else 'חבר', font=F(42), fill=(58, 104, 176), anchor='mm')
    im.save(f'{O}/phone.jpg', quality=94)
def dan():
    """the channel's name as small prints: engraved brass plate, sticker, torn flyer"""
    LA = D1 + '/../popcorn/rubik-la.ttf'
    def one(nm, w, h, bg, fg, z, fr=0):
        im = paperify(Image.new('RGB', (w, h), bg), amt=8); m = Image.new('L', im.size, 0); d = ImageDraw.Draw(m); fr and d.rounded_rectangle((fr, fr, w - fr, h - fr), 22, outline=255, width=8); d.text((w / 2, h / 2), 'the.dan.studio', font=ImageFont.truetype(LA, z), fill=255, anchor='mm'); ink(im, m, fg).save(f'{O}/{nm}.jpg', quality=93)
    one('danb', 1000, 320, (196, 158, 84), (58, 38, 16), 112, 24); one('danw', 1000, 320, (238, 232, 214), (176, 34, 26), 116, 22); one('dany', 1000, 640, (226, 196, 128), (52, 40, 34), 100, 40)
if __name__ == '__main__':
    import sys
    for q in sys.argv[1:] or ['front', 'back', 'plate', 'mail', 'usmap']: globals()[q]()
