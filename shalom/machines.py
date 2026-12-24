# the machines: punched card + punch (1956), home computer (1977), little beige computer + mouse (1984), nineties monitor, glass phone (2007), phone of today
from sets import *
from tim import WORD, NL
# ================= 1956: card (1 unit = 1 cm here) =================
CW, CH = 18.73, 8.26; PX, PY = .221, .635; C0, CS = 27, 3          # first column, columns between letters
CODE = dict(E='&5', S='02', H='&8', A='&1', L='-3', O='-6', M='-4'); ROW = {'&': 0, '-': 1, **{str(i): i + 2 for i in range(10)}}
colx = lambda c: -CW / 2 + .635 + (c - .5) * PX
rowy = lambda r: CH / 2 - .635 - r * PY
HOLES = [[(colx(C0 + i * CS), rowy(ROW[q])) for q in CODE[ch]] for i, ch in enumerate(WORD)]
def cardtex(k):
    """manila stock with the printed digit grid; k letters already typed along the top edge"""
    s = 218; W, H = int(CW * s), int(CH * s); g = np.random.default_rng(4); fib = Image.fromarray((g.normal(.5, .16, (H // 3, W // 12)).clip(0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC); cl = Image.fromarray((g.normal(.5, .2, (9, 20)).clip(0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    a = np.array([226, 205, 156], float)[None, None] * (1 + (np.asarray(fib, float)[..., None] / 255 - .5) * .10 + (np.asarray(cl, float)[..., None] / 255 - .5) * .13); a = a + g.normal(0, 2.2, (H, W, 1)); im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); P = lambda x, y: ((x + CW / 2) * s, (CH / 2 - y) * s); ink = (92, 74, 52)
    f = ImageFont.truetype(MONO, int(.215 * s)); f2 = ImageFont.truetype(MONO, int(.085 * s))
    for r in range(2, 12):
        for c in range(1, 81): x, y = P(colx(c), rowy(r)); d.text((x, y), str(r - 2), font=f, fill=ink, anchor='mm')
    for r in (2.5, 11.42):
        for c in range(1, 81): x, y = P(colx(c), rowy(r)); d.text((x, y), str(c), font=f2, fill=ink, anchor='mm')
    fl = ImageFont.truetype(FLA, int(.46 * s))
    for i in range(k): x, y = P(colx(C0 + i * CS), CH / 2 - .27); d.text((x, y), WORD[i], font=fl, fill=(38, 30, 52), anchor='mm')
    e = Image.new('L', (W, H), 0); ImageDraw.Draw(e).rectangle((0, 0, W - 1, H - 1), outline=255, width=int(.10 * s)); im = Image.composite(Image.new('RGB', (W, H), (172, 142, 92)), im, e.filter(ImageFilter.GaussianBlur(.06 * s)).point(lambda v: v * .55)); return im
def cardmat(i, k):
    m, n = look.new(f'card{i}_{k}'); p = f'/tmp/shalom_card{WORD}{k}.png'
    if not os.path.exists(p): cardtex(k).save(p[:-4] + f'_{os.getpid()}.png'); os.replace(p[:-4] + f'_{os.getpid()}.png', p)
    t = n('ShaderNodeTexImage', image=img(p), interpolation='Cubic'); n.link(n('ShaderNodeTexCoord').outputs['UV'], t.inputs[0]); v = oc(n, False); h = n.m('ADD', n.noise(v, 46, 5, .7), n.m('MULTIPLY', n.noise(v, 7, 4), .8)); b = bsdf(n, t.outputs[0], n.ramp(n.noise(v, 5, 5), .3, .7, .62, .84), h, .30, .008, Specular_IOR_Level=.25)
    tl = n('ShaderNodeBsdfTranslucent'); n.link(n.mix(1.0, t.outputs[0], (1.0, .72, .42), blend='MULTIPLY'), tl.inputs[0]); q = n('ShaderNodeMixShader', i={0: .10}); n.link(b.outputs[0], q.inputs[1]); n.link(tl.outputs[0], q.inputs[2]); out(n, q.outputs[0]); return m
def card(k, idx=0, bow=.10, extra=(), par=None):
    """card with the holes of the first k letters really cut out"""
    H = [h for q in HOLES[:k] for h in q] + list(extra); hw, hh = .130 / 2 * 1.12, .320 / 2 * 1.12; xs = sorted({-CW / 2, CW / 2, *np.linspace(-CW / 2, CW / 2, 25), *[x + s * hw for x, _ in H for s in (-1, 1)]}); ys = sorted({-CH / 2, CH / 2, *np.linspace(-CH / 2, CH / 2, 13), *[y + s * hh for _, y in H for s in (-1, 1)]})
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('uv'); G = [[bm.verts.new((x, y, bow * ((x / 9) ** 2) + .03 * math.sin(x * .7 + y * .5))) for x in xs] for y in ys]
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            cx, cy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            if any(abs(cx - x) < hw and abs(cy - y) < hh for x, y in H): continue
            bm.faces.new((G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]))
    a = Vector((-CW / 2 + .75, CH / 2, 0)); b_ = Vector((-CW / 2, CH / 2 - 1.2, 0)); d = b_ - a; nr = Vector((-d.y, d.x, 0)) * -1; nr = nr if nr.x < 0 else -nr; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=a, plane_no=nr, clear_outer=True)
    for f in bm.faces:
        for l in f.loops: l[uv].uv = (l.vert.co.x / CW + .5, l.vert.co.y / CH + .5)
    for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
    m = cardmat(idx, k); o = fin(bm, 'card', m.name, smooth=False, par=par); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .034; s.offset = -1; o['k'] = k; return o
def chads(n=70, seed=1):
    """the little rectangles of card that fly out"""
    g = np.random.default_rng(seed); L = []; flat('chad', (.80, .68, .44), .8, .25, 9, .5)
    for i in range(n): o = rb((0, 0, -50), (.135, .325, .03), 'chad', .004, 1, name='chad'); L.append((o, g.uniform(0, 6.28), g.uniform(1.2, 5.2), g.uniform(3.0, 9.5), g.uniform(-9, 9, 3), g.uniform(0, 1)))
    return L
def fly_chads(L, t, hits, z0=0.0):
    """hits = [(time, x, y)]; every hit throws its share, they tumble, land and stay"""
    k = max(1, len(L) // max(1, len(hits)))
    for i, (o, a, v, up, w, r) in enumerate(L):
        h = hits[min(i // k, len(hits) - 1)]; u = t - h[0]
        if u < 0: o.location = (0, 0, -50); continue
        x, y, z = h[1] + math.cos(a) * v * u, h[2] + math.sin(a) * v * u, z0 + .15 + up * u - 14 * u * u; tl = (up + math.sqrt(up * up + 4 * 14 * .12)) / 28
        if u > tl: x, y, z = h[1] + math.cos(a) * v * tl, h[2] + math.sin(a) * v * tl, z0 + .045 + .0011 * (i % 60); u = tl; o.rotation_euler = (0, 0, w[2] * u)
        else: o.rotation_euler = tuple(w * u)
        o.location = (x, y, z)
class Punch:
    """C-shaped press: a row of twelve steel pins, one per row of the card; the lit ones are the cursor"""
    def __init__(s, x=0.0, par=None):
        crinkle('gray', (.115, .150, .150)); metal('pin', (.60, .60, .62), .26, (60, 60, 1)); metal('spring', (.30, .30, .32), .38); s.root = null((x, 0, 0), par=par); r = s.root; flat('plate', (.60, .40, .12), .42, .35, 9, .3, Metallic=.35); flat('ink', (.02, .015, .01), .6)
        rb((0, 0.6, 4.15), (1.55, 11.6, 1.15), 'gray', .20, 6, par=r); rb((0, 6.3, 2.0), (1.80, 2.0, 5.4), 'gray', .22, 6, par=r); rb((0, 6.1, .10), (3.6, 3.2, .42), 'gray', .10, 5, par=r)          # arm, column, foot
        rb((0, .02, 3.38), (1.05, 8.6, .52), 'dsteel', .06, 4, par=r); rb((0, .02, 1.02), (.62, 8.5, .20), 'steel', .03, 3, par=r)                                                       # guide block and stripper bar
        for y in (-4.05, 4.12): cyl((0, y, 2.1), .13, 2.4, 'pin', par=r, w=.02)
        for y in (-3.6, -1.2, 1.2, 3.6): cyl((-.80, y, 4.15), .17, .10, 'screw', (0, 90, 0), .02, 6, r); cyl((.80, y, 4.15), .17, .10, 'screw', (0, 90, 0), .02, 6, r); cyl((.80, y, 4.15), .26, .05, 'dsteel', (0, 90, 0), .01, 32, r)
        rb((0, -5.225, 4.15), (1.05, .05, .62), 'plate', .02, 3, par=r); [cyl((a * .44, -5.26, 4.15 + b * .22), .035, .03, 'screw', (90, 0, 0), .006, 12, r) for a in (-1, 1) for b in (-1, 1)]; text('No. 26', .24, 'ink', (0, -5.258, 4.07), depth=.01, bv=0, par=r)
        s.pins = []; s.lit = []
        for i in range(12):
            y = rowy(i); q = null((0, y, 0), par=r); rb((0, 0, 2.05), (.118, .300, 2.5), 'pin', .008, 2, par=q); cyl((0, 0, 3.05), .20, .10, 'dsteel', par=q, w=.02, k=24); s.pins.append(q); P = [(.17 * math.cos(a), .17 * math.sin(a), 1.95 + 1.1 * a / (2 * math.pi * 6.5)) for a in np.linspace(0, 2 * math.pi * 6.5, 130)]; tube(P, .022, 'spring', null((0, y, 0), par=r), 3)
            l = rb((0, 0, 1.75), (.128, .310, 1.95), 'cur', .02, 3, par=q); l.hide_render = True; s.lit.append(l)
        s.gl = [point((x, 0, 1.0), .10, 0, AMB) for _ in range(2)]
    def frame(s, x, rows, down, glow=1.0):
        """rows = pins in use, down 0..1"""
        s.root.location.x = x; bpy.context.view_layer.update()
        for i, q in enumerate(s.pins): on = i in rows; q.location.z = -(1.02 * down if on else 0); s.lit[i].hide_render = not on or glow <= 0
        for l, i in zip(s.gl, list(rows) + [0, 0]): l.location = (x, rowy(i), .85 - .8 * down); l.data.energy = 10 * glow
# ================= 1977 (1 unit = 10 cm) =================
KEYS77 = ['!"#$%\'&\\()', 'QWERTYUIOP', 'ASDFGHJKL:', 'ZXCVBNM,;?', '@[]  <>^-=']
class PC77:
    """wedge body, trapezoid monitor head, tape deck and small square keys: the look of the first home computers, no brand"""
    def __init__(s, loc=(0, 0, 0), rot=0, strength=2.6):
        plastic('white77', (.60, .585, .54), .50, .45, 150, .95, dust=.5, age=.85); plastic('blk77', (.020, .020, .022), .46, .1, 160, .3, dust=.75, age=.35); flat('keyw', (.62, .60, .55), .42, .15, 20, .15); flat('keyg', (.36, .33, .27), .5, .2, 20, .2); flat('keyr', (.50, .025, .020), .45, .2, 20, .15); flat('keyb', (.03, .24, .40), .45, .2, 20, .15); metal('trim', (.62, .62, .63), .30)
        s.root = r = null(loc, (0, 0, rot)); hexa([(-2.1, -2.1, .02), (2.1, -2.1, .02), (2.1, 2.1, .02), (-2.1, 2.1, .02), (-2.1, -2.1, .42), (2.1, -2.1, .42), (2.1, -.15, .86), (-2.1, -.15, .86)], 'white77', .07, 5, par=r)          # keyboard deck
        hexa([(-1.98, -.22, .4), (1.98, -.22, .4), (1.98, 2.08, .4), (-1.98, 2.08, .4), (-1.90, .12, 1.50), (1.90, .12, 1.50), (1.90, 2.02, 1.50), (-1.90, 2.02, 1.50)], ['white77', 'blk77'], .06, 5, (.13, .03, 1), r); rb((0, 0, -.02), (3.9, 3.9, .10), 'rubber', .02, 2, par=r)          # rear body with its black strip
        a = 14.2; text('HOME COMPUTER', .17, 'trim', (-.62, -.045, .86), (90 - 17, 0, 0), .012, .002, par=r, sp=1.15); text('77', .30, 'trim', (1.35, -.03, .80), (90 - 17, 0, 0), .014, .003, par=r)
        cyl((0, 1.05, 1.56), .85, .16, 'blk77', par=r, w=.03); h = s.head = null((0, .95, 1.62), (0, 0, 0), par=r)
        hexa([(-1.72, -1.25, .0), (1.72, -1.25, .0), (1.50, 1.05, .10), (-1.50, 1.05, .10), (-1.30, -.82, 2.42), (1.30, -.82, 2.42), (1.12, .95, 2.18), (-1.12, .95, 2.18)], ['white77', 'blk77'], .085, 6, (.10, .06, 1), h); tl = math.degrees(math.atan2(.43, 2.42)); s.tl = tl
        f = s.face = null((0, -1.055, 1.20), (90 - tl, 0, 0), par=h); ring([(2.46, 1.94, .34, .02), (2.42, 1.90, .33, .075), (2.30, 1.80, .30, .085), (2.14, 1.66, .26, .03), (2.08, 1.60, .25, -.06)], 'blk77', par=f); s.pic = Pic('p77', 1024, 800); screenmat('scr77', s.pic, strength, 200); s.glass = glassface(2.12, 1.64, 'scr77', .13, 5.5, loc=(0, 0, -.07), par=f)
        [rb((x, 1.0, z), (.7, .02, .035), 'blk77', .008, 2, par=h) for x in (-.45, .45) for z in (.5, .65, .8)]
        q = s.deck = null((0, -2.1, .42), (math.degrees(math.atan2(.44, 1.95)), 0, 0), par=r); rb((.36, .86, .015), (2.30, 1.22, .05), 'blk77', .02, 3, par=q); s.keys = {}; keyfaces(s, q)
        rb((-1.42, .92, .05), (.98, 1.25, .16), 'blk77', .035, 4, par=q); rb((-1.42, 1.16, .135), (.80, .52, .02), 'dsteel', .008, 2, par=q); rb((-1.42, 1.16, .150), (.56, .26, .02), 'rubber', .008, 2, par=q); [cyl((-1.42 + a * .15, 1.16, .165), .07, .02, 'white77', par=q, w=.004, k=24) for a in (-1, 1)]; [rb((-1.80 + i * .19, .47, .155), (.165, .27, .07), 'dsteel' if i != 4 else 'keyr', .015, 3, (6, 0, 0), q) for i in range(5)]
        s.glow = area((0, 0, 0), (0, 0, -1), 1.5, 0, (.20, 1.0, .45), 'g77', 170); s.glow.parent = f; s.glow.location = (0, 0, .30); s.glow.rotation_euler = (math.pi, 0, 0)
    def frame(s, im, down={}, light=9): s.pic.set(im); s.glow.data.energy = light; [setattr(k, 'location', Vector((k.location.x, k.location.y, .075 - .045 * down.get(c, 0)))) for c, k in s.keys.items()]
def keyfaces(s, q):
    """small square keys with a printed metal face"""
    px = 96; W, H = 11, 5; at = Image.new('RGB', (W * px, H * px), (196, 192, 182)); d = ImageDraw.Draw(at); f = F(52); f2 = F(19)
    lab = [[*r[:10], x] for r, x in zip(KEYS77, ('<', '^', 'R', 'R', 'S'))]; T = {}
    for j in range(5):
        for i in range(11):
            c = lab[j][i]; x, y = i * px, j * px; bg = (196, 192, 182); w = c
            if (j, i) in ((4, 0), (4, 10)): bg, w = (178, 34, 28), 'SHIFT'
            elif (j, i) in ((2, 10), (3, 10)): bg, w = (150, 26, 24), 'RET'
            elif (j, i) == (4, 9): bg, w = (28, 120, 178), 'STOP'
            d.rectangle((x, y, x + px, y + px), fill=bg); fc = (24, 22, 24) if bg[0] == 196 else (240, 236, 226); d.text((x + px / 2, y + px * (.60 if len(w) == 1 else .5)), w, font=f if len(w) == 1 else f2, fill=fc, anchor='mm')
            if len(w) == 1 and w.isalpha(): d.line((x + 30, y + 17, x + 66, y + 17), fill=(24, 22, 24), width=4)
    p = f'/tmp/shalom_keys_{os.getpid()}.png'; at = at.filter(ImageFilter.GaussianBlur(.6)); at.save(p); m, n = look.new('keytop'); t = n('ShaderNodeTexImage', image=img(p)); n.link(n('ShaderNodeTexCoord').outputs['UV'], t.inputs[0]); v = oc(n); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, 9, 5, .7), .5, .72), .35), t.outputs[0], (.20, .16, .11)); b = bsdf(n, c, n.ramp(n.noise(v, 14, 4), .3, .7, .28, .52), n.noise(v, 90, 3), .15, .002, Metallic=.55); out(n, b.outputs[0])
    sx, sy = .198, .222; x0, y0 = .36 - 5 * sx, .86 + 2 * sy
    for j in range(5):
        for i in range(11):
            if j == 4 and i in (4, 6): continue
            space = j == 4 and i == 5; k = null((x0 + i * sx, y0 - j * sy, .075), par=q); ww = .175 + (2 * sx if space else 0); rb((0, 0, .015), (ww, .195, .07), 'keyg', .018, 3, par=k)
            if space: rb((0, 0, .055), (ww - .03, .165, .02), 'keyr', .008, 2, par=k); s.keys[' '] = k; continue
            o = slab(.150, .170, .022, .018, 'keytop', .005, 2, (0, 0, .045), par=k, n=4); u = o.data.uv_layers.new(name='uv')
            for l in o.data.loops: c = o.data.vertices[l.vertex_index].co; u.data[l.index].uv = ((i + .5 + c.x / .150 * .94) / W, 1 - (j + .5 - c.y / .170 * .94) / H)
            s.keys[lab[j][i] + ('' if lab[j][i].isalpha() and i < 10 else f'_{j}{i}')] = k
# ================= 1984 =================
def px_font(sz): return F(sz)
class PC84:
    """compact beige box with a small black-and-white tube, disk slot, keyboard and one-button mouse; no brand"""
    def __init__(s, loc=(0, 0, 0), rot=0, strength=2.0, kb=True):
        plastic('beige', (.56, .485, .365), .52, .5, 150, .95, dust=.5, age=.85); plastic('beige2', (.44, .37, .27), .55, .4, 150, .9, dust=.5, age=.7); plastic('keyb84', (.40, .335, .245), .50, .4, 170, .9, dust=.45, age=.5); s.root = r = null(loc, (0, 0, rot))
        box = hexa([(-1.22, -1.20, .06), (1.22, -1.20, .06), (1.18, 1.30, .06), (-1.18, 1.30, .06), (-1.22, -1.02, 3.42), (1.22, -1.02, 3.42), (1.15, 1.05, 3.42), (-1.15, 1.05, 3.42)], ['beige', 'beige2'], .10, 6, par=r); rb((0, .02, .03), (2.2, 2.2, .10), 'black', .02, 2, par=r)
        tl = math.degrees(math.atan2(.18, 3.36)); f = s.face = null((0, -1.115, 2.18), (90 - tl, 0, 0), par=r); cut(box, slab(1.94, 1.56, .20, .7, 'rubber', .001, 1, (0, 0, -.5), par=f)); ring([(2.12, 1.74, .16, -.004), (2.10, 1.72, .15, .012), (1.98, 1.60, .20, -.02), (1.86, 1.48, .20, -.10), (1.80, 1.42, .20, -.16)], 'beige2', par=f)
        s.pic = Pic('p84', 1024, 768); screenmat('scr84', s.pic, strength, 342, True, .12, (.05, .052, .052)); s.glass = glassface(1.84, 1.40, 'scr84', .08, 9, loc=(0, 0, -.115), par=f); q = null((0, 0, 0), (0, 0, 0), par=f)
        rb((.38, -1.36, .004), (1.16, .20, .02), 'beige2', .01, 2, par=q); rb((.38, -1.355, .014), (1.02, .045, .02), 'rubber', .006, 2, par=q); rb((.38, -1.40, .016), (.26, .10, .018), 'beige2', .01, 2, par=q); cyl((-.86, -1.50, .01), .045, .02, 'trim84' if 'trim84' in M else 'steel', par=q, w=.004, k=20)
        [rb((0, -1.17 - .012 * 0, .20 + i * .055), (2.0, .012, .018), 'rubber', .004, 1, par=r) for i in range(3)]; [rb((sx * 1.19, .1 + i * .14, 3.0), (.03, .07, .55), 'rubber', .01, 2, par=r) for sx in (-1, 1) for i in range(5)]; rb((0, .55, 3.38), (1.2, .45, .10), 'rubber', .04, 3, par=r)
        s.glow = area((0, 0, 0), (0, 0, -1), 1.3, 0, (.80, .92, 1.0), 'g84', 170); s.glow.parent = f; s.glow.location = (0, 0, .25); s.glow.rotation_euler = (math.pi, 0, 0); s.mouse = None
        if kb: s.board(r); s.mk_mouse(r)
    def board(s, r):
        k = null((-.25, -2.32, .02), (5, 0, 0), par=r); flat('ink84', (.07, .055, .04), .6); hexa([(-1.62, -.70, 0), (1.62, -.70, 0), (1.62, .70, 0), (-1.62, .70, 0), (-1.60, -.68, .16), (1.60, -.68, .16), (1.60, .66, .30), (-1.60, .66, .30)], 'beige', .045, 4, par=k); t = null((0, 0, .225), (math.degrees(math.atan2(.14, 1.34)), 0, 0), par=k); rb((0, .02, .0), (3.02, 1.14, .03), 'rubber', .02, 2, par=t); rows = [(14, .0), (14, .06), (13, .10), (12, .16)]
        for j, (n, o) in enumerate(rows):
            x = -1.46
            wd = (2.94 / n)
            for i in range(n):
                c = (x + wd * (i + .5), .45 - j * .222, .02); hexa_key(c, wd - .022, .195, 'keyb84', t); lb = ('`1234567890-= ', ' QWERTYUIOP[] ', ' ASDFGHJKL;\'', ' ZXCVBNM,./ ')[j].ljust(14)[i]
                if lb != ' ': text(lb, .085, 'ink84', (c[0] - .03, c[1] + .0, .148), (3, 0, 0), .001, 0, par=t)
        for x, w in ((-1.05, .42), (-.62, .36), (.10, 1.02), (.82, .36), (1.22, .38)): hexa_key((x, .45 - 4 * .222, .02), w, .195, 'keyb84', t)
    def mk_mouse(s, r):
        m = s.mouse = null((2.05, -2.15, .0), (0, 0, 4), par=r); hexa([(-.33, -.52, .03), (.33, -.52, .03), (.33, .52, .03), (-.33, .52, .03), (-.29, -.50, .26), (.29, -.50, .26), (.29, .42, .38), (-.29, .42, .38)], 'beige', .055, 5, par=m); s.btn = hexa([(-.25, .02, .30), (.25, .02, .30), (.25, .40, .345), (-.25, .40, .345), (-.24, .03, .375), (.24, .03, .375), (.24, .39, .415), (-.24, .39, .415)], 'beige2', .025, 4, par=m); rb((0, 0, .02), (.58, .96, .04), 'black', .01, 2, par=m)
        tube([(2.05, -1.62, .22), (2.08, -1.2, .12), (2.35, -.7, .05), (2.1, .1, .05), (1.5, .9, .05), (1.1, 1.3, .3)], .035, 'beige2', r, 4)
    def frame(s, im, click=0, light=7): s.pic.set(im); s.glow.data.energy = light; setattr(s.btn.location, 'z', -.045 * click) if s.mouse else None
def hexa_key(c, w, d, mat, par):
    x, y, z = c; a, b = w / 2, d / 2; e = .032; return hexa([(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a + e, -b + e * .7, .115), (a - e, -b + e * .7, .115), (a - e, b - e * 1.3, .125), (-a + e, b - e * 1.3, .125)], mat, .014, 3, par=par, loc=c, name='k')
# ================= the nineties =================
class PC95:
    """big beige desktop monitor on a swivel foot, buttons, green lamp, air slots"""
    def __init__(s, loc=(0, 0, 0), rot=0, strength=1.9):
        plastic('bg95', (.58, .545, .455), .50, .5, 150, .7); plastic('bg95d', (.40, .37, .30), .52, .3, 150, .6); s.root = r = null(loc, (0, 0, rot)); cyl((0, .1, .10), 1.35, .18, 'bg95', par=r, w=.06, k=64, r2=1.22); cyl((0, .1, .30), .72, .28, 'bg95d', par=r, w=.03, k=48)
        h = null((0, 0, .44), (-3, 0, 0), par=r); fr = hexa([(-1.95, -1.15, 0), (1.95, -1.15, 0), (1.95, -.55, 0), (-1.95, -.55, 0), (-1.95, -1.15, 3.35), (1.95, -1.15, 3.35), (1.95, -.55, 3.35), (-1.95, -.55, 3.35)], 'bg95', .13, 6, par=h); bk = hexa([(-1.78, -.6, .15), (1.78, -.6, .15), (1.10, 2.1, .45), (-1.10, 2.1, .45), (-1.78, -.6, 3.2), (1.78, -.6, 3.2), (1.10, 2.1, 2.5), (-1.10, 2.1, 2.5)], 'bg95', .16, 6, par=h)
        f = s.face = null((0, -1.15, 1.86), (90, 0, 0), par=h); [cut(q, slab(3.22, 2.42, .14, 1.2, 'rubber', .001, 1, (0, 0, -.95), par=f)) for q in (fr, bk)]; ring([(3.46, 2.66, .16, -.003), (3.44, 2.64, .15, .012), (3.30, 2.50, .14, -.01), (3.16, 2.36, .14, -.13), (3.10, 2.30, .14, -.20)], 'bg95d', par=f); s.pic = Pic('p95', 1280, 960); screenmat('scr95', s.pic, strength, 300, True, .09); s.glass = glassface(3.14, 2.34, 'scr95', .10, 9, loc=(0, 0, -.16), par=f)
        [rb((-.75 + i * .22, -1.17, .32), (.15, .05, .07), 'bg95d', .015, 3, par=h) for i in range(5)]; cyl((1.45, -1.17, .32), .13, .06, 'bg95d', (90, 0, 0), .015, 32, h); emit('led95', (.15, 1.0, .20), 3.0); rb((1.12, -1.16, .32), (.10, .03, .04), 'led95', .008, 2, par=h); [rb((sx * 1.56, .35 + i * .16, 2.86 - i * .035), (.05, .07, .9), 'rubber', .01, 2, (0, 0, sx * 14), h) for sx in (-1, 1) for i in range(5)]; [rb((x, .9, 2.96), (.09, .9, .06), 'rubber', .01, 2, (-14.5, 0, 0), h) for x in np.linspace(-.75, .75, 8)]
        s.glow = area((0, 0, 0), (0, 0, -1), 2, 0, (.85, .90, 1.0), 'g95', 170); s.glow.parent = f; s.glow.location = (0, 0, .3); s.glow.rotation_euler = (math.pi, 0, 0)
    def frame(s, im, light=14): s.pic.set(im); s.glow.data.energy = light
# ================= glass phones (built standing, facing -Y, centre at the origin) =================
class Phone:
    def __init__(s, kind='07', loc=(0, 0, 0), rot=(0, 0, 0), sc=1.0, strength=1.8):
        s.root = r = null(loc, rot, sc); f = s.face = null((0, 0, 0), (90, 0, 0), par=r); flat('glassblk', (.006, .006, .008), .10, .2, 5, .02, .001, Specular_IOR_Level=.6)
        if kind == '07':
            metal('chrome', (.72, .72, .74), .12, wear=.25); w, h = 1.22, 2.30; slab(w, h, .20, .20, 'dsteel', .07, 5, (0, 0, -.13), par=f); ring([(w - .02, h - .02, .19, .02), (w + .035, h + .035, .21, .045), (w + .03, h + .03, .205, .085), (w - .05, h - .05, .18, .10), (w - .07, h - .07, .17, .075)], 'chrome', par=f); slab(w - .05, h - .05, .18, .02, 'glassblk', .008, 3, (0, 0, .065), par=f)
            s.pic = Pic('p07', 720, 1080); screenmat('scr07', s.pic, strength, 480, False, .06); card_plane(1.02, 1.53, 'scr07', (0, .02, .0865), par=f); slab(.30, .10, .05, .012, 'rubber', .004, 2, (0, -.95, .083), par=f); slab(.26, .055, .027, .012, 'dsteel', .004, 2, (0, 1.0, .083), par=f); s.sw, s.sh, s.sy, s.z = 1.02, 1.53, .02, .10
        else:
            metal('titan', (.36, .355, .35), .36, wear=.2); w, h = 1.42, 3.0; slab(w, h, .20, .16, 'titan', .045, 5, (0, 0, -.10), par=f); slab(w - .035, h - .035, .185, .022, 'glassblk', .010, 4, (0, 0, .050), par=f)
            s.pic = Pic('p26', 720, 1560); screenmat('scr26', s.pic, strength, 480, False, .05, finger=fingerprints(f'/tmp/shalom_fp_{os.getpid()}.png')); o = slab(w - .10, h - .10, .155, .001, 'scr26', 0, 1, (0, 0, .0735), par=f, n=10); u = o.data.uv_layers.new(name='uv'); W, H = w - .10, h - .10
            for l in o.data.loops: c = o.data.vertices[l.vertex_index].co; u.data[l.index].uv = (c.x / W + .5, c.y / H + .5)
            cyl((0, h / 2 - .20, .0755), .035, .003, 'glassblk', par=f, w=.0005, k=24); s.sw, s.sh, s.sy, s.z = W, H, 0, .08; [rb((sx, y, -.02), (.03, .34, .05), 'titan', .012, 3, par=f) for sx, y in ((.715, .55), (-.715, .7), (-.715, .3))]
        s.glow = area((0, 0, 0), (0, 0, -1), .9, 0, (.75, .87, 1.0), 'gph', 170); s.glow.parent = f; s.glow.location = (0, 0, .25); s.glow.rotation_euler = (math.pi, 0, 0)
    def at(s, u, v, z=0): return Vector(((u - .5) * s.sw, (v - .5) * s.sh + s.sy, s.z + z))          # screen place -> face space
    def frame(s, im, light=5): s.pic.set(im); s.glow.data.energy = light
def stand(loc=(0, 0, 0), rot=0):
    """oiled wooden block with a slot, holds a phone"""
    r = null(loc, (0, 0, rot)); scan('oak', 'wood_table_001', 2.2, (1.25, 1.35, 1.3), 1.9, .72, .5, .006, (.45, .7), .3, dirt=.6); rb((0, 0, .17), (1.9, .95, .34), 'oak', .05, 5, par=r); rb((0, -.02, .325), (1.60, .24, .05), 'rubber', .01, 2, par=r); return r
