# cast iron parts from drawn height maps: the relief (rings, Hebrew letters, hatching, pockets) is real geometry, so light and wear follow it.
# References (looked at, not used as textures): Haifa, Nazareth, Rishon LeZion and Bezeq covers, film2 library/refs/manhole.
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import lib as L
FT = os.path.join(L.HERE, '..', 'popcorn', 'rubik-he.ttf'); FTL = os.path.join(L.HERE, '..', 'popcorn', 'rubik-la.ttf'); N = 2048
EN = bool(os.environ.get('EN'))          # English version: no Hebrew letter anywhere in the picture
R = .325; TH = .042; RCLEAR = .292; SQ = .325                                   # lid radius, thickness, clear opening, half side of the square lid
def font(px, la=False): return ImageFont.truetype(FTL if la else FT, px)
def glyph(d, im, ch, x, y, ang, px, v, la=False):
    g = Image.new('L', (px * 2, px * 2), 0); ImageDraw.Draw(g).text((px, px), ch, font=font(px, la), fill=255, anchor='mm'); g = g.rotate(ang, resample=Image.BICUBIC); im.paste(v, (int(x - px), int(y - px)), g)
def arc_text(im, txt, r, px, top=True, v=240, la=False):
    """Hebrew runs right to left: on the top arc the first letter is on the right; on the bottom arc (read from inside) it is on the right too"""
    d = ImageDraw.Draw(im); c = N / 2; w = [font(px, la).getlength(q) if q != ' ' else px * .38 for q in txt]; gap = px * .10; tot = sum(w) + gap * (len(w) - 1); pos = -tot / 2
    for q, wi in zip(txt, w):
        a = (pos + wi / 2) / r; pos += wi + gap
        if q == ' ': continue
        s = 1 if la else -1                                                          # s: direction of reading along +x (Latin) or -x (Hebrew)
        if top: x, y, rot = c + r * math.sin(a * s), c - r * math.cos(a * s), -math.degrees(a * s)
        else: x, y, rot = c + r * math.sin(a * s), c + r * math.cos(a * s), math.degrees(a * s)
        glyph(d, im, q, x, y, rot, px, v, la)
def polar():
    y, x = np.mgrid[0:N, 0:N]; x = (x + .5) / N * 2 - 1; y = 1 - (y + .5) / N * 2; return x, y, np.hypot(x, y), np.arctan2(y, x)
def finish(h, soft=2.2):
    """rounded cast edges: a little blur, plus a wide one that gives draft to the walls; pits and sand-cast grain"""
    im = Image.fromarray((np.clip(h, 0, 1) * 255).astype(np.uint8)); a = np.asarray(im.filter(ImageFilter.GaussianBlur(soft)), float) / 255; b = np.asarray(im.filter(ImageFilter.GaussianBlur(soft * 3.2)), float) / 255
    g = np.random.default_rng(3); n1 = np.asarray(Image.fromarray((g.random((N // 4, N // 4)) * 255).astype(np.uint8)).resize((N, N), Image.BICUBIC), float) / 255 - .5; n2 = np.asarray(Image.fromarray((g.random((N // 24, N // 24)) * 255).astype(np.uint8)).resize((N, N), Image.BICUBIC), float) / 255 - .5
    h = .7 * a + .3 * b + .035 * n1 + .05 * n2; nick = np.zeros((N, N), np.uint8); I = Image.fromarray(nick); dr = ImageDraw.Draw(I)
    for _ in range(170): x, y = g.random(2) * N; s = 2 + 9 * g.random() ** 3; dr.ellipse((x - s, y - s * .7, x + s, y + s * .7), fill=int(60 + 120 * g.random()))
    for _ in range(26): x, y = g.random(2) * N; t = g.random() * 6.3; l = 30 + 130 * g.random(); dr.line((x, y, x + l * math.cos(t), y + l * math.sin(t)), fill=70, width=2)
    return np.clip(h - np.asarray(I.filter(ImageFilter.GaussianBlur(1.5)), float) / 255 * .22, 0, 1)
def lid_round():
    x, y, r, a = polar(); h = np.full((N, N), .42); deg = np.degrees(a)
    h[(r > .925)] = .95                                                             # plain outer rim
    h[(r > .700) & (r < .715)] = .95
    for k in range(5):                                                             # broken concentric rings, staggered gaps like the Haifa cover
        r0 = .335 + k * .072; n = 6 + 2 * k; ph = (deg + 13 * k) % (360 / n); gap = 2.2 / r0
        h[(r > r0) & (r < r0 + .040) & (ph > gap)] = .95
    h[r < .29] = .55; h[(r > .262) & (r < .29)] = .97
    im = Image.fromarray((h * 255).astype(np.uint8)); d = ImageDraw.Draw(im); c = N / 2
    arc_text(im, 'CITY WATER' if EN else 'עיריית תל אביב', .820 * c, 210, la=EN); arc_text(im, 'SEWER' if EN else 'ביוב', .820 * c, 210, top=False, la=EN)
    for t in (180 + 38, 360 - 38):                                                  # two small cast plates between the texts
        px, py = c + .82 * c * math.cos(math.radians(t)), c - .82 * c * math.sin(math.radians(t)); g = Image.new('L', (270, 150), 0); q = ImageDraw.Draw(g); q.rounded_rectangle((6, 6, 264, 144), 22, outline=255, width=13); q.text((135, 75), 'D400' if t > 270 else '2019', font=font(78, True), fill=255, anchor='mm'); g = g.rotate(t - 270 if t > 180 else 0, expand=True, resample=Image.BICUBIC); im.paste(240, (int(px - g.width / 2), int(py - g.height / 2)), g)
    for t in (10, 170): px, py = c + .82 * c * math.cos(math.radians(t)), c - .82 * c * math.sin(math.radians(t)); d.ellipse((px - 34, py - 34, px + 34, py + 34), fill=240)
    e = .001 * c                                                                    # emblem: a lighthouse on a wall above three waves
    P = lambda *q: [(c + a_ * c, c - b_ * c) for a_, b_ in q]
    d.polygon(P((-.050, -.04), (.050, -.04), (.034, .125), (-.034, .125)), fill=240); d.rectangle((c - .052 * c, c - .145 * c, c + .052 * c, c - .125 * c), fill=240); d.rectangle((c - .030 * c, c - .185 * c, c + .030 * c, c - .145 * c), fill=240); d.polygon(P((-.045, .185), (.045, .185), (0, .225)), fill=240)
    for s in (-1, 1): d.polygon(P((s * .065, .150), (s * .195, .190), (s * .205, .135)), fill=240)
    for k in range(3):
        w = [(c + u * c, c + (.085 + k * .050 + .016 * math.sin(u * 46 + k)) * c) for u in np.linspace(-.205 + k * .028, .205 - k * .028, 60)]; d.line(w, fill=240, width=26, joint='curve')
    for s in (-1, 1): X = c + s * .485 * c; d.rounded_rectangle((X - 78, c - 44, X + 78, c + 44), 30, fill=108); d.rounded_rectangle((X - 58, c - 24, X + 58, c + 24), 22, fill=0)      # lifting slots in a flat pad
    return finish(np.asarray(im, float) / 255)
def lid_square():
    x, y, r, a = polar(); h = np.full((N, N), .95); p = .1905; fx = (x + 10 * p) % p / p; fy = (y + 10 * p) % p / p
    cx, cy = (np.floor(x / p) + .5) * p, (np.floor(y / p) + .5) * p; pock = (abs(fx - .5) < .27) & (abs(fy - .5) < .27) & (abs(x) < .90) & (abs(y) < .90) & ~((abs(cx) < .74) & (abs(cy) < .36)) & ~((abs(cy) < .12) & (abs(cx) < .9)); h[pock] = .28
    h[(abs(x) < .66) & (abs(y) < .285)] = .95; h[(abs(x) < .60) & (abs(y) < .235)] = .45; h[(abs(x) > .955) | (abs(y) > .955)] = .80
    im = Image.fromarray((h * 255).astype(np.uint8)); d = ImageDraw.Draw(im); c = N / 2; d.text((c, c - 38), 'SEWER' if EN else 'ביוב', font=font(250 if EN else 300, EN), fill=242, anchor='mm'); d.text((c, c + 158), 'CITY WATER' if EN else 'תל אביב', font=font(104, EN), fill=242, anchor='mm')
    for s in (-1, 1): X = c + s * .78 * c; d.rounded_rectangle((X - 60, c - 30, X + 60, c + 30), 26, fill=0)
    return finish(np.asarray(im, float) / 255)
def frame_map():
    """frame spans -1.2..1.2 in units of R; hatched corners"""
    x, y, r, a = polar(); x, y, r = x * 1.30, y * 1.30, r * 1.30; h = np.full((N, N), .50); u = (abs(x) - abs(y)); v = abs(x) + abs(y)
    bar = (np.mod(u + .055, .11) < .062) & (r > 1.13) & (abs(x) < 1.235) & (abs(y) < 1.235) & (abs(u) < .50); h[bar] = .95; h[(r < 1.075)] = .95; h[(abs(x) > 1.262) | (abs(y) > 1.262)] = .95; return finish(h, 1.8)
def frame_map_sq():
    x, y, r, a = polar(); x, y = x * 1.30, y * 1.30; m = np.maximum(abs(x), abs(y)); h = np.full((N, N), .50); h[m < 1.06] = .95; h[m > 1.262] = .95; t = np.where(abs(x) > abs(y), y, x); h[(np.mod(t + .055, .11) < .062) & (m > 1.095) & (m < 1.235)] = .95; return finish(h, 1.8)
_C = {}
def hmap(f):
    k = f.__name__
    if k not in _C: _C[k] = f()
    return _C[k]
def sample(h, x, y):
    px = np.clip((x + 1) / 2 * N - .5, 0, N - 1.001); py = np.clip((1 - y) / 2 * N - .5, 0, N - 1.001); i, j = px.astype(int), py.astype(int); fx, fy = px - i, py - j; i1 = np.minimum(i + 1, N - 1); j1 = np.minimum(j + 1, N - 1)
    return (h[j, i] * (1 - fx) + h[j, i1] * fx) * (1 - fy) + (h[j1, i] * (1 - fx) + h[j1, i1] * fx) * fy
_CAV = {}
def cav(f):
    """how deep a point sits below its neighbourhood: dirt collects there"""
    k = f.__name__
    if k not in _CAV: h = hmap(f); _CAV[k] = np.asarray(Image.fromarray((h * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(16)), float) / 255 - h
    return _CAV[k]
RELIEF = .0068
def iron(name='iron', glow=None, polish=1.0):
    """black cast iron: worn grey tops, dust and rust in the recesses. glow='ring' | 'corners' adds the pressure light, driven by value nodes"""
    m, n = L.new(name); o = n.obj(); h, c = n.attr('h'), n.attr('cav'); big = n.noise(o, 7, 5, .62); mid = n.noise(o, 38, 5, .6); fine = n.noise(o, 420, 4, .65); side = n.attr('side')
    base = n.mix(n.ramp(mid, .35, .70), (.016, .016, .017), (.040, .037, .034))
    top = n.m('MULTIPLY', n.ramp(h, .70, .88), n.ramp(n.m('ADD', big, n.m('MULTIPLY', n.m('SUBTRACT', fine, .5), .5)), .26, .52, .25, 1.0)); worn = n.mix(n.ramp(fine, .35, .68), (.15, .143, .132), (.33, .315, .29))
    col = n.mix(n.m('MULTIPLY', top, .88 * polish), base, worn)
    dust = n.m('MULTIPLY', n.ramp(c, .015, .16), n.ramp(n.noise(o, 16, 6, .66), .30, .62)); col = n.mix(n.m('MULTIPLY', dust, .74), col, n.mix(n.ramp(fine, .35, .7), (.085, .066, .048), (.200, .165, .125)))
    rust = n.m('MULTIPLY', n.ramp(n.noise(o, 11, 7, .70, .4), .56, .70), n.m('SUBTRACT', 1.0, n.m('MULTIPLY', top, .75))); col = n.mix(n.m('MULTIPLY', rust, .80), col, n.mix(n.ramp(mid, .4, .65), (.085, .026, .009), (.225, .085, .030)))
    dirt = n.m('MAXIMUM', dust, rust); rough = n.mix(dirt, n.mix(top, (.62,) * 3, n.mix(n.ramp(fine, .3, .7), (.30,) * 3, (.48,) * 3)), (.93,) * 3)
    k = dict(col=col, rough=rough, metal=n.m('MULTIPLY', n.m('SUBTRACT', 1.0, dirt), .85), spec=.4, n=n.bump(n.m('ADD', fine, n.m('MULTIPLY', n.noise(o, 1500, 2), .5)), .32, .0011))
    if glow:
        r = n.attr('rad')
        if glow == 'ring':
            front, wid, A = n.val('front', .2), n.val('wid', .06), n.val('A', 0.0); q = n.m('DIVIDE', n.m('SUBTRACT', r, front), wid); g = n.m('MULTIPLY', n.m('EXPONENT', n.m('MULTIPLY', n.m('MULTIPLY', q, q), -1.0)), A); g = n.m('MULTIPLY', g, n.m('SUBTRACT', 1.0, side)); ec = n.mix(n.ramp(g, .25, .95), (.03, .42, 1.0), (.45, .90, 1.0))
        else:
            g = n.val('zero', 0.0)
            for i in range(4): g = n.m('ADD', g, n.m('MULTIPLY', n.attr(f'k{i}'), n.val(f'K{i}', 0.0)))
            fl = n.val('flow', -1.0); dg = n.attr('diag'); q = n.m('DIVIDE', n.m('SUBTRACT', r, fl), .20); g = n.m('ADD', g, n.m('MULTIPLY', n.m('MULTIPLY', n.m('EXPONENT', n.m('MULTIPLY', n.m('MULTIPLY', q, q), -1.0)), dg), n.val('FA', 0.0))); g = n.m('MULTIPLY', g, n.m('SUBTRACT', 1.0, n.m('MULTIPLY', side, .4))); ec = n.mix(n.ramp(g, .5, 1.5), (1.0, .004, .001), (1.0, .045, .010))
        k['col'] = n.mix(n.m('MULTIPLY', n.ramp(g, .05, .7), .85), col, (.004, .002, .002)); k['ec'] = ec; k['es'] = n.m('MULTIPLY', n.m('MULTIPLY', g, n.m('ADD', .55, n.m('MULTIPLY', h, .6))), n.val('E', 7.0 if glow == 'ring' else 2.0))
    L.bsdf(n, **k); return m
def lid(kind='round', mat=None, nr=230, na=1000, glow=None):
    """a lid with its top face at z=0 (highest relief) and its underside at -TH; the body origin is the centre of the top"""
    if kind == 'round':
        f = lid_round; rr = np.concatenate([np.linspace(0.001, .985, nr), [.993, .998, 1.0]]); a = np.linspace(0, 2 * np.pi, na, endpoint=False); X, Y = rr[:, None] * np.cos(a), rr[:, None] * np.sin(a); H, C = sample(hmap(f), X, Y), sample(cav(f), X, Y); Z = (H - 1) * RELIEF; Z[-2] -= .0012; Z[-1] -= .0040
        low = [(1.0, -.020), (.985, -TH), (.90, -TH), (.88, -TH + .012), (.30, -TH + .012), (.27, -TH + .002), (.001, -TH + .002)]; V = [np.stack([X * R, Y * R, Z], -1).reshape(-1, 3)] + [np.stack([np.cos(a) * r_ * R, np.sin(a) * r_ * R, np.full(na, z_)], -1) for r_, z_ in low]
        F = L.grid_faces(len(rr) + len(low), na, True); V = np.vstack(V); n0 = X.size; pad = len(V) - n0; at = {'h': np.r_[H.ravel(), np.full(pad, .4)], 'cav': np.r_[C.ravel(), np.full(pad, .05)], 'rad': np.r_[np.repeat(rr, na), np.repeat([1.0] + [2.0] * (len(low) - 1), na)], 'side': np.r_[np.zeros(n0), np.ones(pad)]}
        o = L.mesh('lid', V, F, mat or iron(glow=glow), at); ribs = [L.box('rib', (math.cos(t) * R * .58, math.sin(t) * R * .58, -TH + .009), (R * .60, .012, .020), o.data.materials[0], .003, rot=(0, 0, t)) for t in np.arange(8) * math.pi / 4]
        for b in ribs: b.parent = o
    else:
        f = lid_square; n = 620; g = np.linspace(-1, 1, n); X, Y = np.meshgrid(g, g); H, C = sample(hmap(f), X, Y), sample(cav(f), X, Y); m = np.maximum(abs(X), abs(Y)); Z = (H - 1) * RELIEF - .0035 * np.clip((m - .985) / .015, 0, 1) ** 2; V = np.stack([X * SQ, Y * SQ, Z], -1).reshape(-1, 3); F = L.grid_faces(n, n)
        idx = np.arange(n * n).reshape(n, n); rim = np.r_[idx[0, :-1], idx[:-1, -1], idx[-1, :0:-1], idx[:0:-1, 0]]; q = len(rim); lo = V[rim] * [1, 1, 0] + [0, 0, -TH]; lo2 = V[rim] * [.9, .9, 0] + [0, 0, -TH]; V = np.vstack([V, lo, lo2, [[0, 0, -TH]]]); b = n * n; k = np.arange(q); k1 = (k + 1) % q
        F = np.vstack([F, np.stack([rim[k], b + k, b + k1, rim[k1]], -1), np.stack([b + k, b + q + k, b + q + k1, b + k1], -1), np.stack([b + q + k[::2], np.full(q // 2, b + 2 * q), b + q + (k[::2] + 2) % q, b + q + k[::2] + 1], -1)]); pad = 2 * q + 1; px, py = V[:, 0] / SQ, V[:, 1] / SQ
        at = {'h': np.r_[H.ravel(), np.full(pad, .4)], 'cav': np.r_[C.ravel(), np.full(pad, .05)], 'side': np.r_[np.zeros(n * n), np.ones(pad)], 'rad': np.maximum(abs(px), abs(py)), 'diag': np.exp(-((abs(px) - abs(py)) / .055) ** 2)}
        for i, (cx, cy) in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1))): at[f'k{i}'] = np.exp(-(((px - cx * .98) ** 2 + (py - cy * .98) ** 2) / .27 ** 2))
        o = L.mesh('lidq', V, F, mat or iron('ironQ', glow=glow, polish=.62), at)
    return o
def frame(kind='round', mat=None, z=.0, col=None):
    """square cast frame with a seat for the lid and a clear opening under it; top at z"""
    f = frame_map if kind == 'round' else frame_map_sq; na = 1440; a = np.linspace(0, 2 * np.pi, na, endpoint=False) + math.pi / 4; c, s = np.cos(a), np.sin(a); sq = 1 / np.maximum(abs(c), abs(s)); inn = np.ones(na) * 1.022 if kind == 'round' else sq * 1.022; clr = np.ones(na) * RCLEAR / R if kind == 'round' else sq * (RCLEAR / R); out = sq * 1.30
    u = np.linspace(0, 1, 90); rad = inn + (out - inn) * u[:, None]; X, Y = rad * c, rad * s; H, C = sample(hmap(f), X / 1.30, Y / 1.30), sample(cav(f), X / 1.30, Y / 1.30); Z = (H - 1) * .0055 + z; ring = lambda k, zz: np.stack([k * c * R, k * s * R, np.full(na, zz)], -1)
    V = [ring(clr * 1.0, z - .40), ring(clr, z - TH - .022), ring(clr * 1.004, z - TH - .002), ring(inn * .995, z - TH - .0005), ring(inn, z - TH + .002)]; pre = len(V) * na; V = np.vstack(V + [np.stack([X * R, Y * R, Z], -1).reshape(-1, 3), ring(out, z - .10)]); F = L.grid_faces(len(V) // na, na, True)[:, ::-1]
    return L.mesh('frame', V, F, mat or iron('ironF', polish=.8), {'h': np.r_[np.full(pre, .55), H.ravel(), np.full(na, .3)], 'cav': np.r_[np.full(pre, .10), C.ravel(), np.full(na, .2)], 'side': np.zeros(len(V))})
OUT = 1.30 * R                                                                     # half side of the frame
if __name__ == '__main__':
    for f in (lid_round, lid_square, frame_map, frame_map_sq): Image.fromarray((hmap(f) * 255).astype(np.uint8)).resize((700, 700), Image.LANCZOS).save(f'/tmp/h_{f.__name__}.png')
