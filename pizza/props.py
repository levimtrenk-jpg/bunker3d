# pizza film models, 1 unit = 1 cm, on the channel's table: pizza in eight slices, folding box, round box, dough, tools
import sys, os, math, types, numpy as np
D0 = os.path.dirname(os.path.abspath(__file__)); R0 = os.path.dirname(D0); sys.path[:0] = [R0 + '/qr', R0 + '/common', R0 + '/humans']
_q = types.ModuleType("qcode"); _q.QM = np.zeros((25, 25), int); _q.N = 25; _q.matrix = lambda *a, **k: _q.QM; sys.modules["qcode"] = _q          # the QR film's code maker is not needed here
from base import *
from parts import lathe, empty
import world, bpy, glob
UP = Vector((0, 0, 1))
# ---------- numpy value noise ----------
_G = np.random.default_rng(5).random((256, 256))
def vn(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x - xi, y - yi; fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b, c, d = _G[xi & 255, yi & 255], _G[(xi + 1) & 255, yi & 255], _G[xi & 255, (yi + 1) & 255], _G[(xi + 1) & 255, (yi + 1) & 255]; return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy - .5
def fbm(x, y, o=4): return sum(vn(x * 2 ** i + 7.3 * i, y * 2 ** i - 3.1 * i) / 2 ** i for i in range(o))
def sst(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def fix(o):
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces[:]); b.to_mesh(o.data); b.free(); return o
def merge_(parts_):
    v, f, n = [], [], 0
    for pv, pf in parts_: v.append(np.asarray(pv, float)); f += [tuple(i + n for i in q) for q in pf]; n += len(pv)
    return np.concatenate(v), f
def grid_faces(nr, nc, off=0, flip=False, wrap=False):
    F = []
    for i in range(nr - 1):
        for j in range(nc - (0 if wrap else 1)):
            q = (off + i * nc + j, off + (i + 1) * nc + j, off + (i + 1) * nc + (j + 1) % nc, off + i * nc + (j + 1) % nc); F.append(q[::-1] if flip else q)
    return F
def tubev(P, r, k=10):
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; ref = np.array((0.3, .2, 1.0)); u = np.cross(T, ref); u /= np.linalg.norm(u, axis=1)[:, None] + 1e-9; w = np.cross(T, u); a = np.linspace(0, 2 * np.pi, k, endpoint=False); r = np.broadcast_to(np.asarray(r, float), (len(P),))
    v = P[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * w[:, None]); n = len(P); i = np.arange(n * k).reshape(n, k); f = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4).tolist(); return v.reshape(-1, 3), f + [tuple(i[0][::-1]), tuple(i[-1])]
def two(name, v, f, mats, idx, rest=None, smooth=True):
    """a mesh with several materials: idx = material number of every face"""
    o = mesh(name, v, f, mats[0], rest=v if rest is None else rest, smooth=smooth)
    for m in mats[1:]: o.data.materials.append(M[m])
    o.data.polygons.foreach_set('material_index', np.asarray(idx, np.int32)); o.data.update(); return o
# ---------- materials ----------
def shader(name, col, rough, bump_h=None, strength=.5, dist=.05, sss=0, sscale=.3, spec=.35, coat=0):
    """small helper: finished principled from node sockets made by the caller"""
    m = M[name]; n = NT(m); b = n('ShaderNodeBsdfPrincipled', i={'Specular IOR Level': spec, 'Subsurface Weight': sss, 'Subsurface Scale': sscale, 'Coat Weight': coat})
    if hasattr(col, 'is_linked'): n.link(col, b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value = (*col, 1)
    if hasattr(rough, 'is_linked'): n.link(rough, b.inputs['Roughness'])
    else: b.inputs['Roughness'].default_value = rough
    if bump_h is not None: bp = n('ShaderNodeBump', i={'Strength': strength, 'Distance': dist}); n.link(bump_h, bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal'])
    out(n, b.outputs[0]); return m
R = 15.5          # pizza radius
RC = R - 2.4      # where the cheese ends and the crust begins
def pizzamats():
    # top: mozzarella with browned blisters and tomato showing through, a sauce ring, a golden crust with dark spots and flour
    m, n = new('ptop'); v = n.attr('rest', True); x = n('ShaderNodeSeparateXYZ'); n.link(v, x.inputs[0]); r = n('ShaderNodeVectorMath', operation='LENGTH', i={0: n.sc(v, (1, 1, 0))}).outputs['Value']
    wob = n.m('MULTIPLY', n.m('SUBTRACT', n.noise(v, .9, 4, .6), .5), 1.4); rr = n.m('ADD', r, wob)
    melt = n.noise(v, .45, 4, .6, .8); cheese = n.mix(n.ramp(melt, .38, .66), (.72, .40, .065), (.86, .62, .20))
    bl = n.noise(v, .75, 5, .62, .4); cheese = n.mix(n.ramp(bl, .52, .66), cheese, (.46, .17, .022)); cheese = n.mix(n.ramp(n.noise(v, 2.3, 4, .7), .60, .72), cheese, (.33, .11, .02))
    sauce_s = n.ramp(n.noise(v, .33, 4, .55, 1.2), .52, .59); cheese = n.mix(sauce_s, cheese, (.38, .025, .008))
    herbs = n.ramp(n.noise(v, 9.0, 2, .5), .68, .72); cheese = n.mix(herbs, cheese, (.03, .06, .012))
    crust = n.mix(n.ramp(n.noise(v, .55, 5, .65, .5), .40, .62), (.62, .33, .085), (.40, .16, .030)); crust = n.mix(n.ramp(n.noise(v, 1.7, 5, .7, .3), .60, .70), crust, (.085, .028, .006))
    flour = n.m('MULTIPLY', n.ramp(n.noise(v, 6.0, 4, .7), .58, .70), n.ramp(rr, R - 1.1, R - .2)); crust = n.mix(n.m('MULTIPLY', flour, .7), crust, (.80, .70, .52))
    ring = n.m('MULTIPLY', n.ramp(rr, RC - .5, RC - .1), n.ramp(rr, RC + .35, RC + .05)); c = n.mix(n.ramp(rr, RC - .15, RC + .25), cheese, crust); c = n.mix(n.m('MULTIPLY', ring, .85), c, (.40, .030, .010))
    oil = n.m('MULTIPLY', n.ramp(n.noise(v, 1.3, 3, .6), .52, .66), n.ramp(rr, RC, RC - .4)); ro = n.m('SUBTRACT', n.mix(n.ramp(rr, RC - .2, RC + .2), (.42, .42, .42), (.66, .66, .66)), n.m('MULTIPLY', oil, .26))
    h = n.m('ADD', n.m('MULTIPLY', n.noise(v, 2.6, 4, .65), .7), n.m('MULTIPLY', n.noise(v, 11.0, 3, .6), .22))
    shader('ptop', c, ro, h, .55, .12, .18, .35, .40)
    # inside of the dough where it was cut: cream crumb with bubbles, thin red and yellow layer at the top
    m, n = new('crumb'); v = n.attr('rest', True); h_ = n.attr('lay'); bub = n.ramp(n.noise(v, 2.6, 3, .55), .56, .66); c = n.mix(n.m('MULTIPLY', n.noise(v, 7, 4, .6), .5), (.74, .54, .27), (.58, .39, .17)); c = n.mix(bub, c, (.42, .25, .09)); c = n.mix(n.ramp(h_, .72, .76), c, (.45, .040, .012)); c = n.mix(n.ramp(h_, .86, .90), c, (.90, .70, .26))
    shader('crumb', c, .65, n.m('SUBTRACT', n.noise(v, 9, 3, .6), n.m('MULTIPLY', bub, .7)), .8, .08, .25, .3)
    m, n = new('pbot'); v = n.attr('rest', True); c = n.mix(n.ramp(n.noise(v, .8, 5, .65), .42, .64), (.55, .33, .12), (.22, .10, .030)); c = n.mix(n.ramp(n.noise(v, 5, 3, .6), .62, .72), c, (.75, .65, .45)); shader('pbot', c, .75, n.noise(v, 4, 4, .6), .6, .06)
    look.plastic('olive', (.020, .012, .022), (.008, .005, .009), (.09, .06, .08), .28, 26, 1.0, False, .4, .5, .25, var=.5)
    look.plastic('olivein', (.20, .10, .09), (.12, .06, .06), (.30, .18, .14), .45, 30, 1.0, False, .4, .35, .2, var=.4)
    m, n = new('basil'); v = n.attr('rest', True); ve = n.attr('vein'); c = n.mix(n.ramp(n.noise(v, 1.6, 4, .6), .4, .65), (.028, .135, .012), (.075, .22, .020)); c = n.mix(n.ramp(ve, .5, .9), c, (.16, .32, .05)); c = n.mix(n.ramp(n.noise(v, 6, 3, .6), .64, .74), c, (.10, .08, .01)); shader('basil', c, .42, n.m('ADD', n.m('MULTIPLY', ve, -.8), n.noise(v, 5, 4, .6)), .6, .06, .2, .2, .45)
    m, n = new('mush'); v = n.attr('rest', True); e = n.attr('edge'); g_ = n.attr('gill'); c = n.mix(n.ramp(n.noise(v, 2.2, 4, .6), .42, .62), (.60, .44, .25), (.48, .32, .16)); c = n.mix(n.m('MULTIPLY', g_, .7), c, (.20, .10, .045)); c = n.mix(n.ramp(e, .45, .9), c, (.24, .11, .035)); shader('mush', c, .48, n.noise(v, 7, 3, .6), .5, .05, .2, .2)
    m, n = new('string'); v = n('ShaderNodeNewGeometry').outputs['Position']; shader('string', (.90, .68, .26), .30, n.noise(v, 6, 3, .6), .4, .02, .5, .25, .5)
def cheese_rest(x, y):
    return .72 + .34 * fbm(x * .42, y * .42) + .10 * fbm(x * 1.6, y * 1.6, 2)
_BUB = np.random.default_rng(11).random((60, 4))
def rim_of(th): return R * (1 + .014 * np.sin(3 * th + 1.0) + .009 * np.sin(7 * th + 2.2) + .006 * np.sin(13 * th))
def ztop(x, y):
    r = np.hypot(x, y); th = np.arctan2(y, x); Rr = rim_of(th); u = np.clip((r - (RC - .3)) / (Rr - (RC - .3)), 0, 1)
    z = np.where(u <= 0, cheese_rest(x, y), 0)
    crust = .55 + 1.30 * np.sin(np.pi * np.clip(u * .86 + .02, 0, 1)) ** .75 + .30 * fbm(x * .55, y * .55) + .12 * fbm(x * 2.0, y * 2.0, 2)
    for a, b, s, h in _BUB:
        t = a * 2 * np.pi; rb = RC + .4 + b * 1.6; crust = crust + (.12 + .35 * h) * np.exp(-((x - rb * np.cos(t)) ** 2 + (y - rb * np.sin(t)) ** 2) / (.10 + .45 * s))
    crust = np.where(u > .86, crust - (crust - .25) * sst(u, .86, 1.0), crust)
    k = sst(r, RC - .5, RC + .1); return np.where(u <= 0, z, cheese_rest(x, y) * (1 - k) + crust * k)
def leaf(x, y, z, a, s, g):
    n, m = 22, 13; u = np.linspace(0, 1, n); w = np.linspace(-1, 1, m); U, Wd = np.meshgrid(u, w, indexing='ij'); half = s * .62 * np.sin(np.pi * U ** .8) ** .8 * (1 - .1 * U) + .02
    X = (U - .5) * 2 * s; Y = Wd * half + .06 * s * np.sin(9 * U) * np.abs(Wd); Z = .28 * s * (Wd ** 2) * np.sin(np.pi * U) + .14 * s * (U - .5) ** 2 + .05 * s * vn(U * 6 + g, Wd * 3); vein = np.maximum(sst(np.abs(Wd), .09, .0), sst(np.abs(((U * 6 - np.abs(Wd) * 1.6) % 1) - .5), .42, .5) * (1 - np.abs(Wd)))
    c, sn = math.cos(a), math.sin(a); V_ = np.stack([x + X * c - Y * sn, y + X * sn + Y * c, z + Z], -1).reshape(-1, 3); o = mesh('leaf', V_, grid_faces(n, m), 'basil', rest=V_)
    q = o.data.attributes.new('vein', 'FLOAT', 'POINT'); q.data.foreach_set('value', vein.ravel().astype(np.float32)); o.modifiers.new('t', 'SOLIDIFY').thickness = .06; return o
def mushroom(x, y, z, a, s):
    cap = [(math.cos(t) * 1.0, .10 + math.sin(t) * .72) for t in np.linspace(0, math.pi, 30)]; pts = cap + [(-.92, -.02), (-.45, .10), (-.26, -.05), (-.30, -.62), (-.16, -.80), (.16, -.80), (.30, -.62), (.26, -.05), (.45, .10), (.92, -.02)]
    P = np.array(pts) * s; n = len(P); c, sn = math.cos(a), math.sin(a); XY = np.stack([x + P[:, 0] * c - P[:, 1] * sn, y + P[:, 0] * sn + P[:, 1] * c], 1); ce = XY.mean(0); inner = ce + (XY - ce) * .80
    zc = ztop(XY[:, 0], XY[:, 1]) + .05; zi = ztop(inner[:, 0], inner[:, 1]) + .05
    V_ = np.concatenate([np.c_[XY, zc], np.c_[XY, zc + .22], np.c_[inner, zi + .26]]); F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n + (i + 1) % n, 2 * n + i) for i in range(n)] + [tuple(range(2 * n, 3 * n))]
    o = mesh('mush', V_, F, 'mush', rest=V_)
    e = o.data.attributes.new('edge', 'FLOAT', 'POINT'); e.data.foreach_set('value', np.r_[np.ones(n), np.r_[np.ones(30), np.zeros(n - 30)], np.zeros(n)].astype(np.float32))
    gi = o.data.attributes.new('gill', 'FLOAT', 'POINT'); lab = np.zeros(3 * n, np.float32); lab[2 * n + 30:3 * n] = 0; lab[2 * n + 30] = lab[3 * n - 1] = 1; lab[2 * n + 31] = lab[3 * n - 2] = .8; gi.data.foreach_set('value', lab); return fix(o)
def ring(x, y, z, a, tx, ty):
    n, m = 40, 16; A_ = np.linspace(0, 2 * np.pi, n, endpoint=False); B_ = np.linspace(0, 2 * np.pi, m, endpoint=False); AA, BB = np.meshgrid(A_, B_, indexing='ij'); rad = .66 + .27 * np.cos(BB); V_ = np.stack([rad * np.cos(AA), rad * np.sin(AA), .20 * np.sin(BB)], -1).reshape(-1, 3)
    F = [(i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n) for j in range(m)]; inner = np.array([1 if math.cos(B_[j]) < -.45 else 0 for i in range(n) for j in range(m)])
    o = two('olive', V_, F, ['olive', 'olivein'], [inner[f[0]] for f in F]); o.matrix_world = Matrix.Translation((x, y, z)) @ Euler((tx, ty, a)).to_matrix().to_4x4(); return o
class Pizza:
    """eight slices; slice k covers angle 22.5+45k .. 67.5+45k degrees, so slice 5 (angle 270) faces the camera. s.e[k] moves a slice with its toppings"""
    A0 = math.radians(22.5)
    def __init__(s, toppings=True, z=0.0, seed=4):
        pizzamats(); g = np.random.default_rng(seed); s.e = []; s.z = z
        rs = np.r_[np.linspace(.01, RC - .6, 46), np.linspace(RC - .5, R * 1.02, 54)]
        for k in range(8):
            a0 = s.A0 + k * math.pi / 4; A_ = np.linspace(a0, a0 + math.pi / 4, 70); Rr = rim_of(A_); Rg = np.stack([np.where(rs < RC - .6, rs, (RC - .6) + (rs - (RC - .6)) * (q - (RC - .6)) / (R * 1.02 - (RC - .6))) for q in Rr], 1)
            X, Y = Rg * np.cos(A_), Rg * np.sin(A_); Z = ztop(X, Y); nr, nc = X.shape; top = np.stack([X, Y, Z], -1).reshape(-1, 3); bot = np.stack([X, Y, .06 + .05 * vn(X * .8, Y * .8)], -1).reshape(-1, 3); nt = nr * nc
            V_ = [top, bot]; F = grid_faces(nr, nc); idx = [0] * len(F); fb_ = grid_faces(nr, nc, nt, True); F += fb_; idx += [2] * len(fb_); lay = [np.ones(nt), np.zeros(nt)]; off = 2 * nt
            for j in (0, nc - 1):          # the two cut faces: their own vertices so the crumb layers stay sharp
                col = np.stack([top[np.arange(nr) * nc + j] - (0, 0, .001), bot[np.arange(nr) * nc + j]], 0)
                hs = np.linspace(1, 0, 9); W_ = np.stack([col[1] + (col[0] - col[1]) * h for h in hs], 0).reshape(-1, 3); V_.append(W_); lay.append(np.repeat(hs, nr).astype(float))
                sf = grid_faces(9, nr, off, j != 0); F += sf; idx += [1] * len(sf); off += 9 * nr
            for i_ in (nr - 1,):          # outer edge
                rim = [i_ * nc + j for j in range(nc)]; sf = [(rim[j], rim[j + 1], nt + rim[j + 1], nt + rim[j]) for j in range(nc - 1)]; F += sf; idx += [0] * len(sf)
            V_ = np.concatenate(V_); lay = np.concatenate(lay); o = two('slice', V_, F, ['ptop', 'crumb', 'pbot'], idx); q = o.data.attributes.new('lay', 'FLOAT', 'POINT'); q.data.foreach_set('value', lay.astype(np.float32)); kids = [o]
            if toppings:
                mid = a0 + math.pi / 8
                P = lambda r_, da: (r_ * math.cos(mid + da) + g.uniform(-.25, .25), r_ * math.sin(mid + da) + g.uniform(-.25, .25))
                for r_, da in ((6.6, -.06), (11.3, .17)):
                    x, y = P(r_, da); kids.append(ring(x, y, float(ztop(x, y)) + .12, g.uniform(0, 6), g.uniform(-.14, .14), g.uniform(-.14, .14)))
                x, y = P(10.4, -.15); kids.append(mushroom(x, y, 0, mid - math.pi / 2 + g.uniform(-.7, .7), 1.25))
                x, y = P(8.9, .03 if k % 2 else .06); kids.append(leaf(x, y, float(ztop(x, y)) + .14, g.uniform(0, 6.28), 1.35, k))
            e = empty('sl', kids); e.location.z = z; s.e.append(e)
        s.root = empty('pizza', s.e)
    def mid(s, k): a = s.A0 + k * math.pi / 4 + math.pi / 8; return Vector((math.cos(a), math.sin(a), 0))
    def gap(s, g, skip=()):
        for k, e in enumerate(s.e):
            if k in skip: continue
            d = s.mid(k) * g; e.location = (d.x, d.y, s.z)
    def place(s, x=0, y=0, z=0, rz=0, sc=1.0): s.root.matrix_world = Matrix.Translation((x, y, z)) @ Euler((0, 0, rz)).to_matrix().to_4x4() @ Matrix.Scale(sc, 4)
class Strings:
    """melted cheese pulled between two edges"""
    def __init__(s, n=7, seed=2): s.g = np.random.default_rng(seed); s.n = n; s.o = None; s.u = s.g.uniform(0, 1, n); s.sag = s.g.uniform(.15, 1.0, n); s.th = s.g.uniform(.20, .46, n)
    def set(s, A0_, A1_, B0_, B1_, k=1.0):
        """A0..A1 = edge that stays, B0..B1 = edge that lifts; k 0..1 = how much of the strings survive"""
        if s.o: D.objects.remove(s.o)
        s.o = None; parts_ = []
        for i in range(s.n):
            a = Vector(A0_).lerp(Vector(A1_), s.u[i]); b = Vector(B0_).lerp(Vector(B1_), min(1, max(0, s.u[i] + .08 * math.sin(i * 2.1)))); L = (b - a).length
            if L < .15 or i >= s.n * k: continue
            t = np.linspace(0, 1, 26); P = np.array([tuple(a.lerp(b, q) + Vector((0, 0, -s.sag[i] * min(L, 7) * .28 * 4 * q * (1 - q)))) for q in t]); thin = s.th[i] / (1 + .055 * L) * (.45 + .55 * min(1, k * 1.2)); r = thin * (.60 + 1.9 * (np.abs(t - .5) * 2) ** 3); parts_.append(tubev(P, r, 8))
        if parts_: v, f = merge_(parts_); s.o = mesh('strings', v, f, 'string', rest=v)
# ---------- cardboard ----------
def boardmats():
    def card(name, col):
        m, n = new(name); v = n.attr('rest', True); fib = n.noise(n.sc(v, (1.2, 9, 9)), 1.0, 3, .7); fib2 = n.noise(n.sc(v, (10, 1.5, 9)), 1.0, 3, .65); big = n.noise(v, .12, 4, .6); fl = n.ramp(n.noise(v, 5.5, 3, .6), .66, .72)
        c = n.mix(n.ramp(big, .35, .66), col, tuple(x * .80 for x in col)); c = n.mix(n.m('MULTIPLY', n.ramp(fib, .45, .65), .30), c, tuple(min(1, x * 1.35) for x in col)); c = n.mix(fl, c, tuple(x * .40 for x in col)); c = n.mix(n.m('MULTIPLY', n.ramp(fib2, .60, .72), .35), c, tuple(x * .62 for x in col))
        x = n('ShaderNodeSeparateXYZ'); n.link(v, x.inputs[0]); corr = n.m('SINE', n.m('MULTIPLY', x.outputs[0], 14.0))          # the flutes show faintly through the liner
        shader(name, c, .86, n.m('ADD', n.m('ADD', n.m('MULTIPLY', fib, .5), n.m('MULTIPLY', n.noise(v, 3.0, 4, .6), .5)), n.m('MULTIPLY', corr, .10)), .7, .035, 0, .3, .2)
    card('kraft', (.40, .235, .105)); card('kraftin', (.52, .345, .175))
    m, n = new('flute'); v = n.attr('rest', True); x = n('ShaderNodeSeparateXYZ'); n.link(v, x.inputs[0]); s_ = n.m('SINE', n.m('MULTIPLY', n.m('ADD', x.outputs[0], x.outputs[1]), 11.0)); c = n.mix(n.ramp(s_, -.2, .6), (.13, .07, .028), (.50, .32, .15)); shader('flute', c, .9, s_, .6, .05)
def printmat(name, img_, col=(.42, .025, .012)):
    m, n = new(name); t = n('ShaderNodeTexImage', image=img_, extension='CLIP', interpolation='Cubic'); uv = n('ShaderNodeAttribute', attribute_name='uv').outputs['Vector']; n.link(uv, t.inputs[0]); v = n('ShaderNodeNewGeometry').outputs['Position']
    b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .7, 'Specular IOR Level': .25}); n.link(n.mix(n.ramp(n.noise(v, 1.4, 4, .65), .40, .68), col, tuple(x * 1.5 + .02 for x in col)), b.inputs['Base Color'])
    a = n.m('MULTIPLY', t.outputs[1], n.ramp(n.noise(v, 7.0, 4, .7), .30, .46), clamp=True); tr = n('ShaderNodeBsdfTransparent'); mx = n('ShaderNodeMixShader'); n.link(a, mx.inputs[0]); n.link(tr.outputs[0], mx.inputs[1]); n.link(b.outputs[0], mx.inputs[2]); out(n, mx.outputs[0]); return m
def pil_img(name, w, h, draw):
    from PIL import Image, ImageDraw
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); draw(ImageDraw.Draw(im), w, h); A_ = np.asarray(im, np.float32) / 255; i = D.images.new(name, w, h, alpha=True); i.pixels.foreach_set(A_[::-1].ravel()); i.update(); i.pack(); return i
def font(size):
    from PIL import ImageFont
    return ImageFont.truetype(R0 + '/popcorn/rubik-la.ttf', size)
def logoimg(name='logo'):
    """our own box print: a drawn slice and the channel name"""
    if name in D.images: return D.images[name]
    def draw(d, w, h):
        c = (255, 255, 255, 255); cx = w // 2
        d.polygon([(cx - 190, 110), (cx + 190, 110), (cx, 500)], outline=c, width=22); d.arc((cx - 215, 40, cx + 215, 190), 195, 345, fill=c, width=44)
        for x, y, r in ((-70, 185, 34), (75, 200, 30), (-10, 300, 36), (8, 180, 16)): d.ellipse((cx + x - r, y - r, cx + x + r, y + r), outline=c, width=16)
        f = font(112); tw = d.textlength('the.dan.studio', font=f); d.text((cx - tw / 2, 560), 'the.dan.studio', font=f, fill=c); d.rounded_rectangle((30, 16, w - 30, h - 16), 60, outline=c, width=12)
    return pil_img(name, 900, 760, draw)
def decal(name, mat, w, h):
    """a thin printed layer: local xy, facing +z"""
    v = np.array([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)]); o = mesh(name, v, [(0, 1, 2, 3)], mat, rest=v); a = o.data.attributes.new('uv', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.array([0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0], np.float32)); return o
def panel(name, x0, x1, y0, y1, t=.24, inner='kraftin', outer='kraft'):
    """a piece of corrugated board lying in its own xy plane, z from 0 (outside) to t (inside)"""
    v = np.array([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0), (x0, y0, t), (x1, y0, t), (x1, y1, t), (x0, y1, t)]); F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = two(name, v, F, [outer, inner, 'flute'], [0, 1, 2, 2, 2, 2], smooth=False); b = o.modifiers.new('b', 'BEVEL'); b.width = .05; b.segments = 2; return o
class Box:
    """one sheet of board cut out and folded: base, four walls, lid with its front flap. fold(a, b, c): walls up, lid, flap (degrees)"""
    S, H = 33.6, 4.6
    def __init__(s, inside_print=True):
        boardmats(); h = s.S / 2; H = s.H
        g = .09; s.base = panel('base', -h + g, h - g, -h + g, h - g); s.back = panel('back', -h + g, h - g, g, H - g); s.front = panel('front', -h + g, h - g, g, H); s.left = panel('left', -h + g, h - g, g, H); s.right = panel('right', -h + g, h - g, g, H); s.lid = panel('lid', -h - .1, h + .1, g, s.S + .3 - g); s.flap = panel('flap', -h - .1, h + .1, g, H - .5)
        printmat('pr_lid', logoimg()); s.p_out = decal('d_out', 'pr_lid', 19, 16); s.p_in = decal('d_in', 'pr_lid', 17, 14.4) if inside_print else None; s.parts = [s.base, s.back, s.front, s.left, s.right, s.lid, s.flap]; s.M = Matrix(); s.fold(90, -12, 8)
    def fold(s, a, b, c, M_=None):
        if M_ is not None: s.M = M_
        h = s.S / 2; Rx = lambda q: Matrix.Rotation(math.radians(q), 4, 'X'); Rz = lambda q: Matrix.Rotation(math.radians(q), 4, 'Z'); T = lambda *p: Matrix.Translation(p); P = s.M
        aa = a if isinstance(a, (tuple, list)) else (a,) * 4
        s.base.matrix_world = P; mb = P @ T(0, h, 0) @ Rx(aa[0]); s.back.matrix_world = mb; s.front.matrix_world = P @ T(0, -h, 0) @ Rz(180) @ Rx(aa[1]); s.left.matrix_world = P @ T(-h, 0, 0) @ Rz(90) @ Rx(aa[2]); s.right.matrix_world = P @ T(h, 0, 0) @ Rz(-90) @ Rx(aa[3])
        ml = mb @ T(0, s.H, 0) @ Rx(b); s.lid.matrix_world = ml; s.flap.matrix_world = ml @ T(0, s.S + .3, 0) @ Rx(c)
        s.p_out.matrix_world = ml @ T(0, s.S / 2, -.02) @ Matrix.Rotation(math.pi, 4, 'X')
        if s.p_in: s.p_in.matrix_world = ml @ T(0, s.S / 2, .27)
    def closed(s, M_): s.fold(90, 90, 90, M_)
def disc(name, r, t=.24, n=160, mats=('kraft', 'kraftin', 'flute')):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); P = np.c_[r * np.cos(a), r * np.sin(a)]; V_ = np.concatenate([np.c_[P, np.zeros(n)], np.c_[P, np.full(n, t)]]); F = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return two(name, V_, F, list(mats), [0, 1] + [2] * n, smooth=False)
class Strip:
    """the long side strip of a round box: bend 0 = flat, 1 = closed ring of radius r"""
    def __init__(s, name, r, h, t=.22, n=240):
        s.r, s.h, s.t, s.n = r, h, t, n; V_, F = s.geo(1.0); s.o = two(name, V_, F, ['kraft', 'kraftin', 'flute'], [0] * (n - 1) + [1] * (n - 1) + [2] * (2 * (n - 1)) + [2, 2], smooth=False)
    def geo(s, bend):
        n = s.n; L = 2 * math.pi * s.r * .992; u = np.linspace(-.5, .5, n) * L; k = max(bend, 1e-3) / s.r
        out_, inn = [], []
        for rad_off, lst in ((0, out_), (-s.t, inn)):
            x = np.sin(u * k) / k; y = (1 - np.cos(u * k)) / k; nx, ny = -np.sin(u * k), np.cos(u * k); lst.append(np.c_[x - nx * rad_off, y - ny * rad_off])
        o_, i_ = out_[0], inn[0]; V_ = np.concatenate([np.c_[o_, np.zeros(n)], np.c_[o_, np.full(n, s.h)], np.c_[i_, np.zeros(n)], np.c_[i_, np.full(n, s.h)]])
        F = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)] + [(2 * n + i, 3 * n + i, 3 * n + i + 1, 2 * n + i + 1) for i in range(n - 1)] + [(n + i, n + i + 1, 3 * n + i + 1, 3 * n + i) for i in range(n - 1)] + [(i, 2 * n + i, 2 * n + i + 1, i + 1) for i in range(n - 1)] + [(0, n, 3 * n, 2 * n), (n - 1, 3 * n - 1, 4 * n - 1, 2 * n - 1)]
        return V_, F
    def set(s, bend, M_):
        """M_ places the ring centre; the strip is built round it"""
        V_, _ = s.geo(bend); V_ = V_.copy(); V_[:, 1] -= s.r; s.o.data.vertices.foreach_set('co', V_.astype(np.float32).ravel()); s.o.data.update(); s.o.matrix_world = M_
class RoundBox:
    r, H = 16.6, 4.4
    def __init__(s):
        boardmats(); s.base = disc('rbase', s.r); s.wall = Strip('rwall', s.r, s.H); s.lid = disc('rlid', s.r + .45); s.skirt = Strip('rskirt', s.r + .45, 1.5); printmat('pr_round', logoimg()); s.pr = decal('d_round', 'pr_round', 17, 14.4); s.pr_in = decal('d_round_in', 'pr_round', 16, 13.5)
    def set(s, base=None, wall=None, bend=1.0, lid=None, lbend=1.0):
        base = base or Matrix(); wall = wall or base; lid = lid or base @ Matrix.Translation((0, 0, s.H))
        s.base.matrix_world = base; s.wall.set(bend, wall); s.lid.matrix_world = lid; s.skirt.set(lbend, lid @ Matrix.Translation((0, 0, -1.3))); s.pr.matrix_world = lid @ Matrix.Translation((0, 0, .27)); s.pr_in.matrix_world = lid @ Matrix.Translation((0, 0, -.03)) @ Matrix.Rotation(math.pi, 4, 'X')
    def open_lid(s, u, hinge_y=None, base=None):
        base = base or Matrix(); hy = s.r; P = base @ Matrix.Translation((0, hy, s.H)) @ Matrix.Rotation(math.radians(-u), 4, 'X') @ Matrix.Translation((0, -hy, 0)); s.set(base, lid=P)
# ---------- dough ----------
def flourmat():
    if 'flourp' not in M: look.plastic('flourp', (.88, .83, .70), (.75, .68, .52), (.95, .92, .85), .9, 10, 1.0, False, .3, .2, 0, var=.4)
def doughmat():
    m, n = new('dough'); v = n.attr('rest', True); c = n.mix(n.ramp(n.noise(v, .55, 5, .65, .6), .40, .62), (.66, .45, .19), (.52, .32, .12)); bub = n.ramp(n.noise(v, 1.9, 4, .7), .58, .70); c = n.mix(n.m('MULTIPLY', bub, .6), c, (.72, .55, .28)); fl = n.m('MAXIMUM', n.ramp(n.noise(v, 4.5, 5, .75), .56, .66), n.m('MULTIPLY', n.ramp(n.noise(v, .45, 6, .8, .8), .52, .62), .8)); c = n.mix(n.m('MULTIPLY', fl, .9), c, (.86, .80, .66))
    shader('dough', c, n.mix(fl, (.48, .48, .48), (.85, .85, .85)), n.m('ADD', n.m('ADD', n.m('MULTIPLY', n.noise(v, 1.1, 5, .6), 1.3), n.m('MULTIPLY', n.noise(v, 5, 4, .6), .5)), n.m('MULTIPLY', fl, .4)), .9, .22, .45, .8, .35)
    flourmat()
class Dough:
    """a lump of dough: state(radius, thickness, dome, flop amplitude, flop phase, rim)"""
    def __init__(s, nr=46, na=150):
        doughmat(); s.nr, s.na = nr, na; u = np.linspace(0, 1, nr); a = np.linspace(0, 2 * np.pi, na, endpoint=False); s.U, s.A_ = np.meshgrid(u, a, indexing='ij'); v, F = s.geo(8, 3, 1, 0, 0, 0); s.o = mesh('dough', v, F, 'dough', rest=s.rest(8))
    def rest(s, r): return np.concatenate([np.stack([s.U * np.cos(s.A_) * 12, s.U * np.sin(s.A_) * 12, 0 * s.U + k], -1).reshape(-1, 3) for k in (1.0, 0.0)])
    def geo(s, r, th, dome, amp, ph, rim):
        U, A_ = s.U, s.A_; rr = r * U * (1 + .035 * np.sin(3 * A_ + 1) * U + .02 * np.sin(5 * A_) * U); X, Y = rr * np.cos(A_), rr * np.sin(A_); wave = amp * U ** 2 * np.sin(3 * A_ - ph) + .4 * amp * U ** 2 * np.sin(2 * A_ + ph * .7)
        prof = ((1 - U ** 2) * dome + (1 - dome)) * np.clip(1 - U ** 14, 0, 1) ** .5 + rim * np.exp(-((U - .86) / .09) ** 2) * .9
        top = th * prof + .09 * fbm(X * .7, Y * .7) * (U < .98); zt = top + wave; zb = wave - .02; nr, na = s.nr, s.na
        V_ = np.concatenate([np.stack([X, Y, zt], -1).reshape(-1, 3), np.stack([X, Y, zb], -1).reshape(-1, 3)]); n = nr * na
        F = grid_faces(nr, na, 0, False, True) + grid_faces(nr, na, n, True, True) + [((nr - 1) * na + j, (nr - 1) * na + (j + 1) % na, n + (nr - 1) * na + (j + 1) % na, n + (nr - 1) * na + j) for j in range(na)]; return V_, F
    def state(s, r, th, dome=.0, amp=0.0, ph=0.0, rim=0.0, loc=(0, 0, 0), rz=0.0, tilt=0.0):
        v, _ = s.geo(r, th, dome, amp, ph, rim); s.o.data.vertices.foreach_set('co', v.astype(np.float32).ravel()); s.o.data.update(); s.o.matrix_world = Matrix.Translation(loc) @ Euler((tilt, 0, rz)).to_matrix().to_4x4()
class Flour:
    """a dusting on the board, and a burst that flies off the spinning dough"""
    def __init__(s, n=900, seed=8, rad=19, z=0.0, hole=0.0):
        flourmat(); g = np.random.default_rng(seed); r = np.sqrt(g.uniform(hole ** 2, rad ** 2, n)); a = g.uniform(0, 6.28, n); P = np.c_[r * np.cos(a) * 1.15, r * np.sin(a) * .85, np.full(n, z + .02)]; sz = g.uniform(.03, .15, n) ** 1.0; t = np.array([(1, 0, 0), (-.5, .87, 0), (-.5, -.87, 0), (0, 0, .7)])
        parts_ = [(t * s_ + p, [(0, 2, 1), (0, 1, 3), (1, 2, 3), (2, 0, 3)]) for p, s_ in zip(P, sz)]; v, f = merge_(parts_); s.o = mesh('flour', v, f, 'flourp', rest=v, smooth=False); s.g = g
class Burst:
    def __init__(s, n=260, seed=9):
        g = np.random.default_rng(seed); s.a = g.uniform(0, 6.28, n); s.v = g.uniform(4, 16, n); s.up = g.uniform(-3, 9, n); s.sz = g.uniform(.04, .16, n); s.t0 = g.uniform(0, 1.0, n); s.o = None
    def set(s, t, c, r):
        if s.o: D.objects.remove(s.o)
        age = (t - s.t0) % 1.0; live = t > s.t0; P = np.c_[np.cos(s.a + age) * (r + s.v * age), np.sin(s.a + age) * (r + s.v * age), s.up * age - 14 * age ** 2] + np.asarray(c); T_ = np.array([(1, 0, 0), (-.5, .87, 0), (-.5, -.87, 0), (0, 0, .8)])
        parts_ = [(T_ * s_ * (1 - a_ * .6) + p, [(0, 2, 1), (0, 1, 3), (1, 2, 3), (2, 0, 3)]) for p, s_, a_, l in zip(P, s.sz, age, live) if l and p[2] > .05]
        s.o = None
        if parts_: v, f = merge_(parts_); s.o = mesh('burst', v, f, 'flourp', rest=v, smooth=False)
# ---------- tools ----------
def toolmats():
    look.metal('blade', (.68, .68, .70), .24, k=1.0, scr=.8, dark=.8, tarn=.05); look.metal('steelr', (.62, .62, .62), .34, brush=(1, 60, 60), scr=.5, dark=.82, tarn=.06); look.metal('goldc', (.86, .60, .14), .30, k=.6, dark=.7, tarn=.1)
    look.plastic('handle', (.36, .17, .055), (.20, .09, .028), (.55, .32, .13), .55, 30, 1.3, False, 1.4, .3, .4, var=.6); look.plastic('ink', (.015, .013, .012), (.01, .008, .008), (.05, .045, .04), .6, 60, .5, False, 1.0, .2, .1)
    look.plastic('cface', (.80, .77, .68), (.66, .62, .52), (.90, .88, .82), .5, 30, .7, False, 2, .3, .2, var=.3); look.plastic('crim', (.55, .030, .018), (.38, .018, .010), (.80, .18, .12), .42, 50, 1.0, False, 2, .45, .5)
    look.plastic('tray', (.055, .13, .17), (.03, .08, .11), (.14, .26, .32), .55, 24, 1.6, False, 4, .35, .5, var=.4); look.plastic('paper', (.78, .76, .70), (.66, .63, .56), (.86, .84, .80), .92, 14, 2.2, False, 2, .15, .1, var=.4); look.plastic('cupw', (.66, .055, .035), (.45, .03, .02), (.82, .2, .14), .4, 40, .8, False, 3, .45, .3)
def cutter():
    """pizza wheel: origin at the bottom of the wheel, handle goes back and up towards -x"""
    toolmats(); w = lathe('wheel', [(0, -.07), (3.0, -.05), (3.45, 0), (3.0, .05), (0, .07)], 'blade', 120); w.rotation_euler = (math.radians(90), 0, 0); w.location = (0, 0, 3.45)
    hub = [lathe('hub', [(0, 0), (.62, 0), (.55, .22), (0, .25)], 'steelr', 40) for _ in (0, 1)]
    for o, sy in zip(hub, (-1, 1)): o.rotation_euler = (math.radians(90 * -sy), 0, 0); o.location = (0, sy * .1, 3.45)
    forks = []
    for sy in (-.42, .42): v, f = tubev([(0, sy, 3.45), (-2.2, sy, 4.6), (-3.8, sy * .5, 5.6)], [.22, .22, .24], 10); forks.append(mesh('fork', v, f, 'steelr', rest=v))
    v, f = tubev([(-3.6, 0, 5.45), (-5.0, 0, 6.3), (-8.0, 0, 8.0), (-11.5, 0, 9.9), (-12.6, 0, 10.5)], [.45, .80, .95, .90, .40], 20); h = mesh('hdl', v, f, 'handle', rest=v)
    return empty('cutter', [w, h] + hub + forks)
def ruler():
    """a steel ruler, 34 cm, lies along x, its straight edge at y = 0"""
    toolmats(); o = world.box('rl', (0, 1.7, .11), (34, 3.4, .22), 'steelr', .06); kids = [o]
    for i in range(0, 331):
        x = -16.5 + i * .1; L = 1.0 if i % 10 == 0 else (.7 if i % 5 == 0 else .42)
        kids.append(world.box('tk', (x, L / 2 + .02, .224), (.028 if i % 10 else .05, L, .008), 'ink', 0))
    def draw(d, w, h):
        f = font(30)
        for k in range(34): d.text((14 + k * 58.8, 8), str(k), font=f, fill=(255, 255, 255, 255))
        d.text((1230, 70), 'the.dan.studio', font=font(60), fill=(255, 255, 255, 255))
    printmat('pr_ruler', pil_img('rulerp', 2000, 150, draw), (.012, .011, .01)); p = decal('rp', 'pr_ruler', 34, 2.4); p.location = (0, 2.25, .232); kids.append(p); return empty('ruler', kids)
class Clock:
    def __init__(s, r=5.2):
        toolmats(); rim = lathe('crimo', [(r, 0), (r + .7, .1), (r + .75, .9), (r + .3, 1.25), (r - .05, 1.1), (r - .1, .5), (r, .45)], 'crim', 120); face = lathe('cfaceo', [(0, .5), (r, .5), (r, .3), (0, .3)], 'cface', 120); kids = [rim, face]
        for i in range(60): a = i * math.pi / 30; L = .8 if i % 5 == 0 else .3; q = world.box('ct', ((r - .25 - L / 2) * math.sin(a), (r - .25 - L / 2) * math.cos(a), .52), (.20 if i % 5 == 0 else .07, L, .05), 'ink', 0, (0, 0, -a)); kids.append(q)
        s.h = [world.box('ch', (0, r * .24, .66), (.42, r * .62, .10), 'ink', .03), world.box('cm', (0, r * .34, .80), (.26, r * .86, .08), 'ink', .02), world.box('cs', (0, r * .30, .92), (.09, r * .95, .05), 'crim', .01)]; s.pv = [empty(f'cp{i}', [q]) for i, q in enumerate(s.h)]
        cap = lathe('cc', [(0, .9), (.35, .95), (.25, 1.15), (0, 1.2)], 'goldc', 32); s.root = empty('clock', kids + s.pv + [cap])
    def set(s, t, M_):
        s.root.matrix_world = M_
        for e, w, p in zip(s.pv, (.9, 7.5, 20), (2.1, .4, 3.9)): e.rotation_euler = (0, 0, -(w * t + p))
def coins(n=14):
    toolmats(); O = []
    for i in range(n): c = lathe('coin', [(0, 0), (1.15, 0), (1.22, .06), (1.22, .24), (1.15, .30), (.98, .30), (.92, .25), (0, .25)], 'goldc', 64); O.append(c)
    return O
def tray():
    toolmats(); O = [world.box('tr', (0, 0, .35), (46, 36, .7), 'tray', .3)]
    for x, y, sx, sy in ((0, 17.6, 46, .9), (0, -17.6, 46, .9), (22.6, 0, .9, 36), (-22.6, 0, .9, 36)): O.append(world.box('trim', (x, y, .9), (sx, sy, 1.1), 'tray', .35))
    return empty('trayr', O)
def cup():
    toolmats(); c = lathe('cupo', [(0, 0), (2.6, 0), (2.7, .2), (3.5, 10.0), (3.65, 10.25), (3.3, 10.35), (3.2, 10.0), (0, 9.4)], 'cupw', 90); lid = lathe('clid', [(0, 10.3), (3.75, 10.3), (3.7, 10.8), (3.0, 11.0), (2.7, 11.5), (0, 11.55)], 'paper', 90); v, f = tubev([(.6, -.8, 10.8), (1.0, -1.4, 17.5)], .28, 14); st = mesh('straw', v, f, 'crim', rest=v); return empty('cupr', [c, lid, st])
def napkin():
    toolmats(); n = 40; x = np.linspace(-5, 5, n); X, Y = np.meshgrid(x, x, indexing='ij'); Z = .05 + .12 * fbm(X * .5, Y * .5) + .10 * sst(np.abs(X - Y * .1), .5, 0); v = np.stack([X, Y, Z], -1).reshape(-1, 3); o = mesh('napk', v, grid_faces(n, n), 'paper', rest=v); o.modifiers.new('t', 'SOLIDIFY').thickness = .10; return o
