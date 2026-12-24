# close-up of a real-looking vending machine panel: flat stainless keys with engraved digits, coin slot, return cup, price display under glass
import sys, os, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy, lib as L, cast, street
from mathutils import Vector as V, Matrix as M
from PIL import Image, ImageDraw, ImageFilter
KW = .0165; KP = .0205                                                              # key side and pitch in metres (a real 16.5 mm key)
def keymap(ch, n=260):
    """height of one key: gentle dish, crisp rolled edge, digit engraved with a flat bottom"""
    y, x = np.mgrid[0:n, 0:n]; x = (x + .5) / n * 2 - 1; y = (y + .5) / n * 2 - 1; p = 7.0; r = (abs(x) ** p + abs(y) ** p) ** (1 / p); h = -.10 * np.clip(1 - (x * x + y * y), 0, 1) - np.clip((r - .86) / .14, 0, 1) ** 2.4 * .9
    im = Image.new('L', (n * 2, n * 2), 0); d = ImageDraw.Draw(im); big = ch in '*#'; d.text((n, n * (1.18 if ch == '*' else 1.0)), ch, font=cast.font(int(n * (1.05 if ch == '*' else .88)), True), fill=255, anchor='mm'); g = np.asarray(im.resize((n, n), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.7)), float) / 255; return h, g, r
def steel(name, brush=(1, 60), base=(.56, .555, .54), dig=False, turned=False):
    m, n = L.new(name); o = n.obj()
    if turned: sp = n('ShaderNodeSeparateXYZ', i={0: o}); rad_ = n.m('SQRT', n.m('ADD', n.m('MULTIPLY', sp.outputs[0], sp.outputs[0]), n.m('MULTIPLY', sp.outputs[1], sp.outputs[1]))); cb = n('ShaderNodeCombineXYZ', i={0: 0.0, 1: rad_, 2: 0.0}); o2 = cb.outputs[0]
    else: o2 = o
    gx = n('ShaderNodeMapping', i={'Vector': o2, 'Scale': (brush[0] * 40, 900 if not turned else 2600, brush[1] * 40)}).outputs[0]; hair = n.noise(gx, 1.0, 6, .75); big = n.noise(o, 55, 5, .6); sm = n.noise(o, 21, 4, .6); scr = n.noise(n('ShaderNodeMapping', i={'Vector': o, 'Scale': (900, 900, 26), 'Rotation': (0, .6, 0)}).outputs[0], 1.0, 2, .5)
    c = n.mix(n.ramp(hair, .3, .7), tuple(q * .72 for q in base), base); c = n.mix(n.m('MULTIPLY', n.ramp(big, .5, .72), .14), c, (.24, .215, .18)); r = n.m('ADD', n.ramp(hair, .3, .7, .24, .36), n.m('MULTIPLY', n.ramp(sm, .45, .65), .05)); k = dict(col=c, rough=r, metal=1.0, aniso=.55)
    ht = n.m('ADD', hair, n.m('MULTIPLY', n.ramp(scr, .70, .76), 1.6))
    if dig: g = n.attr('g'); e = n.attr('edge'); k['col'] = n.mix(n.ramp(g, .25, .6), n.mix(n.m('MULTIPLY', n.ramp(e, .90, 1.0), .75), c, (.05, .042, .034)), (.006, .006, .007)); k['metal'] = n.m('SUBTRACT', 1.0, n.ramp(g, .25, .6)); k['rough'] = n.mix(n.ramp(g, .25, .6), n.mix(0.0, (0, 0, 0), (0, 0, 0)) if False else r, .75) if False else n.m('ADD', r, n.m('MULTIPLY', n.ramp(g, .25, .6), .35))
    k['n'] = n.bump(ht, .10, .0002); L.bsdf(n, **k); return m
def key(ch, x, z, mat, press=0.0):
    n = 150; h, g, r = keymap(ch, n); i, j = np.meshgrid(np.arange(n), np.arange(n), indexing='ij'); X = ((j + .5) / n - .5) * KW; Z = -((i + .5) / n - .5) * KW; _u, _w = (j + .5) / n * 2 - 1, (i + .5) / n * 2 - 1; _c = np.maximum(abs(_u), abs(_w)); _f = 1 + (_c / (abs(_u) ** 7 + abs(_w) ** 7) ** (1 / 7) - 1) * _c ** 3; X, Z = X * _f, Z * _f; r = _c; h = -.10 * np.clip(1 - (_u * _u + _w * _w), 0, 1) - np.clip((_c - .86) / .14, 0, 1) ** 2.4 * .9; Y = -(h * .0011 - g * .00022) - .0022; a = np.stack([X, Y, Z], -1).reshape(-1, 3); F = L.grid_faces(n, n)[:, ::-1]; idx = np.arange(n * n).reshape(n, n); rim = np.r_[idx[0, :-1], idx[:-1, -1], idx[-1, :0:-1], idx[:0:-1, 0]]; lo = a[rim] * [1, 0, 1] + [0, .003, 0]; q = len(rim); k = np.arange(q); a = np.vstack([a, lo]); F = np.vstack([F, np.stack([rim[k], rim[(k + 1) % q], n * n + (k + 1) % q, n * n + k], -1)])
    return L.mesh('key', a, F, mat, {'g': np.r_[g.ravel(), np.zeros(q)], 'edge': np.r_[r.ravel(), np.ones(q)]}, loc=(x, press, z))
def shekel(r=.0092):
    """one-shekel-like coin: raised rim, plain numeral, fine dots, worn"""
    n = 360; y, x = np.mgrid[0:n, 0:n]; x = (x + .5) / n * 2 - 1; y = (y + .5) / n * 2 - 1; q = np.hypot(x, y); im = Image.new('L', (n * 2, n * 2), 0); d = ImageDraw.Draw(im); d.text((n, n * .92), '1', font=cast.font(int(n * 1.15), True), fill=255, anchor='mm')
    for k in range(48): a = k * math.pi / 24; d.ellipse((n + .82 * n * math.cos(a) - 9, n + .82 * n * math.sin(a) - 9, n + .82 * n * math.cos(a) + 9, n + .82 * n * math.sin(a) + 9), fill=170)
    g = np.asarray(im.resize((n, n), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.6)), float) / 255; g = np.maximum(g, np.clip((q - .90) / .03, 0, 1)); nr, na = 130, 420; rr = np.linspace(.002, 1, nr); a = np.linspace(0, 2 * np.pi, na, endpoint=False); X, Z = rr[:, None] * np.cos(a), rr[:, None] * np.sin(a); H = cast_sample(g, X, Z); side = np.where(np.arange(na) % 6 < 3, 1.0, .992)
    Vt = np.stack([X * r, -.00085 - H * .00016, Z * r], -1).reshape(-1, 3); Vb = np.stack([X * r, .00085 + H * .00016, Z * r], -1)[::-1].reshape(-1, 3); ring = lambda y_: np.stack([np.cos(a) * r * 1.004 * side, np.full(na, y_), np.sin(a) * r * 1.004 * side], -1); Vx = np.vstack([Vt, ring(-.0006), ring(.0006), Vb]); at = np.r_[H.ravel(), np.ones(2 * na), H[::-1].ravel()]
    m, n_ = L.new('coin'); o = n_.obj(); w = n_.noise(o, 420, 5, .65); c = n_.mix(n_.ramp(n_.attr('h'), .1, .7), (.24, .235, .22), (.68, .67, .64)); c = n_.mix(n_.m('MULTIPLY', n_.ramp(w, .52, .7), .35), c, (.16, .13, .09)); L.bsdf(n_, col=c, rough=n_.ramp(w, .3, .7, .20, .42), metal=1.0, n=n_.bump(n_.noise(o, 2600, 3), .10, .0001)); return L.mesh('coin', Vx, L.grid_faces(len(Vx) // na, na, True), m, {'h': at})
def cast_sample(h, x, y):
    n = h.shape[0]; px = np.clip((x + 1) / 2 * n - .5, 0, n - 1.01); py = np.clip((1 - y) / 2 * n - .5, 0, n - 1.01); i, j = px.astype(int), py.astype(int); f, e = px - i, py - j; return (h[j, i] * (1 - f) + h[j, i + 1] * f) * (1 - e) + (h[j + 1, i] * (1 - f) + h[j + 1, i + 1] * f) * e
def lcd(w, h, z, txt='7.00'):
    """dark green-black LCD behind glass with lit segments and ghost segments"""
    L.box('lcdb', (0, .0035, z), (w, .002, h), L.simple('lcdbg', (.010, .016, .012), .5)); on = L.simple('segon', (.42, 1.0, .34), .5, es=2.6); gh = L.simple('seggh', (.016, .024, .018), .5); S = {'7': 'abc', '0': 'abcdef', '.': '', '₪': ''}; x = -.0145; sh = .0105
    for ch in txt:
        if ch == '.': L.box('dot', (x - .0052, .0022, z - sh * .92), (.0014, .0006, .0014), on); continue
        for s, (dx, dz, a, b) in dict(a=(0, 1, 1, 0), g=(0, 0, 1, 0), d=(0, -1, 1, 0), f=(-1, .5, 0, 1), b=(1, .5, 0, 1), e=(-1, -.5, 0, 1), c=(1, -.5, 0, 1)).items(): L.box('sg', (x + dx * .0042 + dz * sh * .06, .0022, z + dz * sh * .86), (.0068 if a else .0013, .0006, .0013 if a else .0076), on if s in S[ch] else gh, .0003, rot=(0, .07, 0))
        x += .0135
    m, n = L.new('lcdglass'); f = n('ShaderNodeFresnel', i={'IOR': 1.45}).outputs[0]; t = n('ShaderNodeBsdfTransparent'); g = n('ShaderNodeBsdfGlossy', i={'Roughness': n.ramp(n.noise(n.obj(), 70, 5, .7), .45, .7, .03, .22)}); q = n('ShaderNodeMixShader', i={0: n.m('MULTIPLY', f, .55)}); n.l.new(t.outputs[0], q.inputs[1]); n.l.new(g.outputs[0], q.inputs[2]); n.l.new(q.outputs[0], n('ShaderNodeOutputMaterial').inputs[0]); L.box('gl', (0, .0024, z), (w, .0012, h), m)
def plate_with_holes(w, h, holes, mat, y=0.0, t=.0025, r=.0016):
    """front plate with real cut-outs, bevelled"""
    o = L.box('panel', (0, y + t / 2, 0), (w, t, h), mat, 0)
    for (cx, cz, a, b, rad) in holes:
        c = L.box('cut', (cx, y, cz), (a, .02, b), mat, 0); bv = c.modifiers.new('b', 'BEVEL'); bv.width = rad; bv.segments = 6; bv.limit_method = 'ANGLE'; c.hide_render = True; d = o.modifiers.new('d', 'BOOLEAN'); d.object = c; d.operation = 'DIFFERENCE'; d.solver = 'EXACT'
    b = o.modifiers.new('bv', 'BEVEL'); b.width = .0006; b.segments = 3; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(50); return o
def build():
    st = steel('panelS', (60, 1)); ks = steel('keyS', (1, 60), (.62, .615, .60), dig=True); bk = L.simple('well', (.010, .010, .011), .8, 0, .4, 900); red = L.simple('bodyR', (.20, .006, .006), .46, 0, .05, 2600, .02, .4, .15); zk = .036; hole = [(0, zk - KP * 1.5, KP * 3 + .003, KP * 4 + .003, .0022), (0, .082, .058, .030, .002), (0, -.0725, .0032, .034, .0012), (0, -.123, .040, .030, .0045)]
    plate_with_holes(.092, .32, hole, st); L.box('back', (0, .012, 0), (.09, .004, .30), bk); [setattr(p, 'use_smooth', True) for q in (L.box('cabL', (-.146, .004, 0), (.20, .012, .5), red, .0022, seg=6), L.box('cabR', (.146, .004, 0), (.20, .012, .5), red, .0022, seg=6)) for p in q.data.polygons if len(p.vertices) == 4 and p.area < 1e-3]; L.box('gapb', (0, .010, 0), (.12, .004, .5), bk)
    P = .0
    for r in range(4):
        for c in range(3): key('123456789*0#'[r * 3 + c], (c - 1) * KP, zk - r * KP, ks, .0012 if (r, c) == (1, 1) else 0.0)
    gr = L.simple('rubberg', (.016, .015, .014), .9, 0, .6, 1500); L.box('kbed', (0, .0045, zk - KP * 1.5), (KP * 3 + .006, .002, KP * 4 + .006), gr); lcd(.062, .034, .082)
    fr = L.simple('slotB', (.030, .030, .032), .42, .6, .3, 900); L.revolve('esc', [(.0235, 0), (.0235, .0016), (.0222, .0030), (.0150, .0034), (.0140, .0030), (.0140, -.001)], steel('escS', (1, 1), (.50, .49, .47), turned=True), 96).matrix_world = M.Translation((0, 0, -.0725)) @ M.Rotation(math.pi / 2, 4, 'X')
    pl = L.cyl((0, -.0010, -.0725), .0141, .0032, fr, (math.pi / 2, 0, 0), 64, .0003); q = pl.modifiers.new('d', 'BOOLEAN'); k = L.box('cs', (0, 0, -.0725), (.0027, .02, .0226), fr); k.hide_render = True; q.object = k; q.solver = 'EXACT'
    for sx in (-1, 1):                                                                 # panel screws with a cross slot
        for z in (.112, -.152): L.cyl((sx * .037, -.0009, z), .0032, .0018, ks if False else steel('scr%d%d' % (sx, z > 0), (1, 1), (.45, .44, .42)), (math.pi / 2, 0, 0), 32, .0005); [L.box('x', (sx * .037, -.0019, z), (.0036, .0006, .0007), bk, rot=(0, a + .4 * sx, 0)) for a in (0, math.pi / 2)]
    L.box('cupback', (0, .024, -.123), (.044, .002, .034), fr); L.box('cupfl', (0, .012, -.1385), (.040, .024, .002), fr, rot=(.25, 0, 0)); f = L.box('flap', (0, .0052, -.1185), (.0385, .0016, .022), L.simple('flapP', (.05, .052, .055), .25, 0, .15, 900, .2, .5, .3), .0007, rot=(-.20, 0, 0))
    D = bpy.data; cu = D.curves.new('lb', 'FONT'); cu.body = 'COINS' if cast.EN else 'מטבעות'[::-1]; cu.font = D.fonts.load(cast.FTL if cast.EN else cast.FT); cu.size = .0068; cu.align_x = cu.align_y = 'CENTER'; o = D.objects.new('lb', cu); L.S.collection.objects.link(o); o.location = (0, -.0002, -.0420 - .0025); o.rotation_euler = (math.pi / 2, 0, 0); cu.materials.append(L.simple('ink', (.012, .012, .013), .6))
    rr = random.Random(8); M4 = []                                                     # crumbs of grime at the bottom edge of the key well
    for _ in range(160): s = rr.uniform(.00008, .00028); M4.append(M.Translation((rr.uniform(-.031, .031), rr.uniform(-.0002, .002), zk - KP * 3.5 - .0010 + rr.random() ** 3 * .001)) @ M.Diagonal((s, s, s, 1)))
    t = (np.array([(0, 0, 1), (1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, -1)], float), np.array([(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4)])); L.scatter('grime', t, M4, L.simple('grimeM', (.05, .038, .026), .95))
def shot(path, W=720, SMP=48, cam=((.118, -.312, .012), (.001, 0, -.018), 47), coin=(.0, -.0105, -.060, .22), ex=0.0):
    L.reset(); L.setup(W, SMP, .03, ex); L.camera(); L.hdri(street.A + '/hdri/aarfontein_dusk_1k.hdr', .28, 40); build()
    c = shekel(); c.matrix_world = M.Translation((0, -.0048, -.0650)) @ M.Rotation(math.pi / 2, 4, 'Z') @ M.Rotation(.35, 4, 'Y')
    L.area((.16, -.16, -.03), (0, -.01, -.062), .05, .22, (1, .92, .8))
    L.area((-.42, -.34, .30), (0, 0, 0), .16, 4.6, (1, .80, .58)); L.area((.40, -.30, .10), (0, 0, -.02), .10, .9, (.55, .72, 1), .5); L.area((-.30, -.36, -.16), (0, 0, -.09), .22, 1.7, (1, .84, .64)); L.area((0, -.30, .55), (0, 0, .02), .35, .8, (1, .93, .84)); L.look(cam[0], cam[1], cam[2], (0, 0, 0), 11); L.render(path)
if __name__ == '__main__': shot(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
