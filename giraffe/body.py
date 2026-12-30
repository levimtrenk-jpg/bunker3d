"""Giraffe comedian: sculpted from distance fields, coat pattern, short fur, own skinning (body) and jaw/lip deformer (head). metres, faces -Y."""
import numpy as np, bpy, math
from skimage import measure
from scipy.spatial import cKDTree
D = bpy.data; V3 = lambda *a: np.array(a, float)
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def ell(p, c, r): q = (p - V3(*c)) / V3(*r); l = np.sqrt((q * q).sum(-1)) + 1e-9; g = np.sqrt(((q / V3(*r)) ** 2).sum(-1)) + 1e-9; return l * (l - 1) / g
def cone(p, a, b, ra, rb, fl=None):
    a, b = V3(*a), V3(*b); ab = b - a; h = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); q = p - a - h[..., None] * ab
    if fl: q = q / V3(*fl)
    return np.sqrt((q * q).sum(-1)) - (ra + (rb - ra) * h)
def seg(p, a, b): a, b = V3(*a), V3(*b); ab = b - a; h = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); q = p - a - h[..., None] * ab; return np.sqrt((q * q).sum(-1))
def march(f, lo, hi, h):
    ax = [np.arange(l, u + h, h) for l, u in zip(lo, hi)]; vol = np.empty([len(a) for a in ax], np.float32); yz = np.stack(np.meshgrid(ax[1], ax[2], indexing='ij'), -1)
    for i, x in enumerate(ax[0]): P = np.empty(yz.shape[:2] + (3,)); P[..., 0] = x; P[..., 1:] = yz; vol[i] = f(P)
    v, t, n, _ = measure.marching_cubes(vol, 0.0, spacing=(h,) * 3, gradient_direction='ascent'); return v + V3(*lo), t
def normals(v, t):
    n = np.zeros_like(v); c = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    for k in range(3): np.add.at(n, t[:, k], c)
    return n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12)
# ------------------------------------------------------------------ head (origin = back of the jaw hinge / skull centre)
ZM = lambda y: -.186 + (np.asarray(y) + .47) * .20 + .030 * ss(y, -.33, -.20)      # mouth line, corners turned up
YC = -.205
def head_sdf(p):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; q = p.copy(); q[..., 0] = np.abs(x); ax = q[..., 0]
    d = ell(q, (0, .0, .005), (.102, .135, .112)); d = smin(d, ell(q, (.072, -.075, .040), (.050, .060, .052)), .035)
    d = smin(d, cone(q, (0, -.09, -.025), (0, -.37, -.108), .088, .060, (.95, 1, 1)), .05)
    d = smin(d, ell(q, (0, -.425, -.128), (.082, .078, .058)), .045)                        # upper muzzle
    d = smin(d, ell(q, (.043, -.455, -.108), (.034, .036, .030)), .022)                      # nostril mounds
    d = smin(d, ell(q, (.052, -.440, -.160), (.036, .052, .030)), .025)                      # upper lip pads
    d = smin(d, cone(q, (.03, -.05, -.115), (.012, -.38, -.203), .062, .036), .035)           # lower jaw
    d = smin(d, ell(q, (0, -.418, -.212), (.060, .062, .032)), .028)                         # chin and lower lip
    d = smin(d, ell(q, (.062, -.17, -.105), (.036, .085, .050)), .04)                        # cheeks
    d = smin(d, ell(q, (0, -.105, .085), (.036, .050, .040)), .04)                           # forehead bump
    d = smin(d, cone(q, (.050, .02, .08), (.074, .045, .235), .030, .022), .022); d = smin(d, ell(q, (.076, .047, .25), (.033, .033, .030)), .014)
    d = smin(d, cone(q, (0, .03, -.03), (0, .045, -.27), .098, .086), .05)                    # neck stub
    d = smax(d, -ell(q, (.046, -.489, -.104), (.013, .022, .009)), .008)                     # nostrils
    d = smax(d, -ell(q, (.080, -.112, .046), (.036, .040, .034)), .012)                      # eye sockets
    m = z - ZM(y); cav = np.maximum(np.maximum(np.abs(m) - .024, ell(q, (0, -.33, -.168), (.060, .125, .06))), -(1.0)); slit = np.maximum(np.abs(m) - .0035, y - YC)
    slit = np.maximum(slit, -(y + .60)); return smax(smax(d, -cav, .006), -slit, .006)
HINGE = V3(0, -.035, -.085)
def jaw_w(p):
    y, z = p[..., 1], p[..., 2]; wd = .0012 + .34 * np.clip(y - YC, 0, None); return np.clip(.5 + .5 * (ZM(y) - z) / wd, 0, 1) * ss(-y, -.03, .05) * (1 - ss(-z, .02, .30) * ss(y, -.02, .08))
def talk(p, jaw=0., wide=0., lift=0., smile=0., blink=None, press=0., fv=0.):
    """jaw degrees; wide -1..1 (ooh..eeh); lift = upper lip up (shows teeth); smile = corners up; press = m/b/p; fv = lower lip to the teeth"""
    p = p.copy(); y, z = p[..., 1], p[..., 2]; w = jaw_w(p); fr = ss(-y, .22, .36); m = z - ZM(y); near = np.exp(-(m / .035) ** 2); lips = fr * np.exp(-(m / .06) ** 2)
    rnd = max(0., -wide); spr = max(0., wide); lf = lift * (1 - press) * (1 - .5 * rnd)
    top = np.where(m > 0, 1., 0.) * fr * near; bot = np.where(m <= 0, 1., 0.) * fr * np.exp(-(m / .03) ** 2)
    up = top * (lf * .016 + rnd * .020 - press * .010 + fv * .004); dn = bot * (lf * .008 + rnd * .014 - press * .007 - fv * .016)
    p[..., 2] += up * 1.5 - dn * 1.6
    p[..., 0] *= 1 + (.17 * spr - .46 * rnd - .05 * press) * ss(-y, .16, .34) * np.exp(-(m / .07) ** 2)          # spread or pursed
    p[..., 1] += .016 * spr * fr * near - .062 * rnd * lips + .012 * fv * bot                                    # ooh pushes the lips forward
    cor = np.exp(-(((y + .225) / .055) ** 2 + (m / .05) ** 2)); p[..., 2] += .016 * smile * (1 - .7 * rnd) * cor; p[..., 0] *= 1 + .08 * smile * cor
    a = np.radians(jaw) * w; q = p - HINGE; c, s = np.cos(a), np.sin(a); o = p.copy(); o[..., 1] = q[..., 1] * c - q[..., 2] * s + HINGE[1]; o[..., 2] = q[..., 1] * s + q[..., 2] * c + HINGE[2]; return o
# ------------------------------------------------------------------ body, rest pose (arms hang in an A)
BN = dict(pel=((0, .02, .74), (0, .02, .98)), che=((0, .02, .98), (0, .01, 1.30)), nk1=((0, .01, 1.30), (0, -.005, 1.56)), nk2=((0, -.005, 1.56), (0, -.02, 1.82)), hd=((0, -.02, 1.82), (0, -.06, 2.06)))
for s_, k in ((1, 'l'), (-1, 'r')):
    BN['ua' + k] = ((s_ * .205, .0, 1.27), (s_ * .375, .02, 1.02)); BN['fa' + k] = ((s_ * .375, .02, 1.02), (s_ * .500, -.03, .77)); BN['ho' + k] = ((s_ * .500, -.03, .77), (s_ * .550, -.05, .665))
    BN['th' + k] = ((s_ * .115, .02, .74), (s_ * .150, -.075, .44)); BN['sh' + k] = ((s_ * .150, -.075, .44), (s_ * .150, .045, .20)); BN['ft' + k] = ((s_ * .150, .045, .20), (s_ * .150, -.005, .0))
def body_sdf(p):
    q = p.copy(); q[..., 0] = np.abs(p[..., 0]); g = lambda n: BN0[n]
    d = ell(q, (0, .02, .84), (.190, .165, .215)); d = smin(d, ell(q, (0, -.01, .93), (.182, .170, .20)), .10); d = smin(d, ell(q, (0, .015, 1.16), (.200, .160, .215)), .11); d = smin(d, ell(q, (.10, .0, 1.27), (.115, .105, .09)), .07)
    d = smin(d, cone(q, (0, .012, 1.28), (0, -.004, 1.56), .135, .100), .10); d = smin(d, cone(q, (0, -.004, 1.56), (0, -.02, 1.92), .100, .080), .04)
    a, b = g('ual'); d = smin(d, cone(q, a, b, .080, .054), .05); a, b = g('fal'); e = cone(q, a, b, .052, .040); e = smin(e, ell(q, b, (.047, .047, .047)), .02); a, b = g('hol'); e = smin(e, cone(q, a, V3(*b) * .55 + V3(*a) * .45, .040, .046), .02); d = smin(d, e, .025)
    a, b = g('thl'); e = cone(q, a, b, .118, .066); a, b = g('shl'); e = smin(e, cone(q, a, b, .064, .042), .03); e = smin(e, ell(q, a, (.066, .062, .062)), .03); a, b = g('ftl'); e = smin(e, cone(q, a, (.150, .005, .07), .044, .043), .025); d = smin(d, e, .06)
    return d
KN = 1.38; ST = lambda z: np.where(np.asarray(z) > 1.34, 1.34 + (np.asarray(z) - 1.34) * KN, z)
def stretch(v): v = np.array(v, float); v[..., 2] = ST(v[..., 2]); return v
BN0 = BN; BN = {n: (tuple(stretch(a)), tuple(stretch(c))) for n, (a, c) in BN.items()}; NAMES = list(BN)
def weights(p):
    r = dict(pel=.17, che=.18, nk1=.12, nk2=.10, hd=.085); W = np.stack([seg(p, *BN[n]) / r.get(n, {'ua': .070, 'fa': .048, 'ho': .043, 'th': .095, 'sh': .055, 'ft': .043}.get(n[:2])) for n in NAMES], -1)
    for i, n in enumerate(NAMES):
        if n[-1] in 'lr' and n[:2] in ('ua', 'fa', 'ho', 'th', 'sh', 'ft'): W[..., i] += 60 * np.clip((-1 if n[-1] == 'l' else 1) * p[..., 0] + .004, 0, None)
        if n[:2] in ('fa', 'ho'): W[..., i] += 30 * np.clip(.24 - np.abs(p[..., 0]), 0, None)
    w = np.exp(-6.5 * (W - W.min(-1, keepdims=True))); w[w < .01] = 0; return w / w.sum(-1, keepdims=True)
# ------------------------------------------------------------------ coat
CREAM, TAN, BROWN, DARK, MUZ = V3(.74, .52, .29), V3(.56, .30, .11), V3(.20, .064, .018), V3(.045, .020, .012), V3(.52, .37, .26)
class Coat:
    def __init__(s, v, size, seed):
        g = np.random.default_rng(seed); o = g.permutation(len(v)); pts = []; T = None; sz = size(v)
        cand = v[o]; cs = sz[o]; keep = np.ones(len(o), bool); tr = cKDTree(cand)
        for i in range(len(o)):
            if keep[i]: pts.append(i); keep[tr.query_ball_point(cand[i], cs[i])] = False
        s.p = cand[pts]; s.t = cKDTree(s.p); s.tone = g.uniform(.72, 1.25, len(pts)); s.jig = g.uniform(0, 6.28, (4, 3))
    def __call__(s, p):
        q = p + .010 * np.stack([np.sin(p @ V3(37, 21, 11) + s.jig[0, k]) + .6 * np.sin(p @ V3(-23, 61, 47) + s.jig[1, k]) for k in range(3)], -1) * .8
        d, i = s.t.query(q, k=2); a, b = s.p[i[:, 0]], s.p[i[:, 1]]; e = ((b - a) * ((a + b) / 2 - q)).sum(1) / (np.linalg.norm(b - a, axis=1) + 1e-9); return e, s.tone[i[:, 0]], d[:, 0]
def patch(e, tone, d, w0=.006, w1=.0105):
    k = ss(e, w0, w1)[:, None]; core = np.exp(-(d / .03) ** 2)[:, None]; return CREAM * (1 - k) + (BROWN * tone[:, None] * (1 - .35 * core)) * k
def body_col(coat, p):
    c = patch(*coat(p)); x, y, z = p.T; ax = np.abs(x)
    bel = ss(-y, .10, .17) * (1 - ss(ax, .05, .12)) * ss(z, .70, .82) * (1 - ss(z, 1.12, 1.30)); c = c * (1 - .85 * bel[:, None]) + CREAM * 1.04 * .85 * bel[:, None]
    arm = ss(ax, .42, .50) * (z < 1.05); leg = (1 - ss(z, .16, .32)) * (ax < .3); f = np.clip(arm + leg, 0, 1)[:, None]; return c * (1 - f) + CREAM * f
def head_col(coat, p):
    e, t, d = coat(p); x, y, z = p.T; ax = np.abs(x); c = patch(e, t, d, .004, .0075); base = CREAM * .50 + TAN * .50
    ck = (ss(-y, -.02, .06) * (1 - ss(-y, .19, .26)) * (1 - ss(z, -.02, .03)))[:, None]; spot = c; face = base * np.ones((len(p), 1))
    fs = np.zeros(len(p))
    for X, Y, Z, r in ((.030, -.105, .118, .017), (.0, -.150, .072, .015), (.066, -.215, -.030, .016), (.075, -.165, -.050, .019), (.060, -.275, -.070, .012), (.022, -.225, .018, .011), (.070, -.245, -.075, .010), (.045, -.03, .118, .020)): fs = np.maximum(fs, 1 - ss(np.sqrt((ax - X) ** 2 + (y - Y) ** 2 + (z - Z) ** 2) + .003 * np.sin(p @ V3(170, 210, 130)), r * .80, r * 1.1))
    face = face * (1 - .80 * fs[:, None]) + BROWN * 1.25 * .80 * fs[:, None]
    top = (ss(-y, .02, .09))[:, None]; c = spot * (1 - top) + face * top; c = c * (1 - ck) + (spot * .8 + face * .2) * ck
    mz = ss(-y, .30, .42)[:, None]; c = c * (1 - mz) + MUZ * mz; nose = (ss(-y, .44, .475) * np.exp(-((z + .107) / .024) ** 2))[:, None]; c = c * (1 - .72 * nose) + DARK * 2.2 * .72 * nose
    lip = (np.exp(-((z - ZM(y)) / .008) ** 2) * ss(-y, .20, .25))[:, None]; c = c * (1 - .7 * lip) + V3(.16, .075, .06) * .7 * lip
    eye = np.exp(-(((ax - .083) / .045) ** 2 + ((y + .115) / .045) ** 2 + ((z - .046) / .040) ** 2) * 1.0)[:, None]; c = c * (1 - .75 * eye) + DARK * 1.5 * .75 * eye
    o = ss(z, .13, .235)[:, None]; return c * (1 - o) + (TAN * .5 * (1 - ss(z, .20, .235)[:, None]) + DARK * .55 * ss(z, .20, .235)[:, None]) * o
# ------------------------------------------------------------------ fur: seeded curves, every point goes through the same deformer as the skin
def fur(v, t, n, seed, length, comb, skip=None):
    g = np.random.default_rng(seed); N = normals(v, t); a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1); f = g.choice(len(t), n, p=ar / ar.sum())
    r = np.sort(g.random((n, 2)), 1); w = np.stack([r[:, 0], r[:, 1] - r[:, 0], 1 - r[:, 1]], 1)[:, :, None]; P = (v[t[f]] * w).sum(1); Nn = (N[t[f]] * w).sum(1); Nn /= np.linalg.norm(Nn, axis=1)[:, None]
    if skip is not None: k = ~skip(P, Nn); P, Nn = P[k], Nn[k]
    n = len(P); L = length(P) * g.uniform(.7, 1.2, n); cb = comb(P); cb = cb - Nn * (cb * Nn).sum(1)[:, None]; cb /= np.linalg.norm(cb, axis=1)[:, None] + 1e-6; ln = g.normal(0, .22, (n, 3)); Q = np.empty((n, 4, 3))
    for i, u in enumerate((0, .34, .68, 1.)): Q[:, i] = P - Nn * .0008 + (Nn * (.66 * u - .14 * u * u) + (cb * .85 + ln) * u ** 1.3) * L[:, None]
    return P, Q
def mesh(name, v, t, mats, col=None, smooth=True):
    m = D.meshes.new(name); m.vertices.add(len(v)); m.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()); k = t.shape[1]; m.loops.add(t.size); m.loops.foreach_set('vertex_index', t.ravel().astype(np.int32)); m.polygons.add(len(t)); m.polygons.foreach_set('loop_start', np.arange(0, t.size, k, dtype=np.int32)); m.update(calc_edges=True)
    if smooth: m.polygons.foreach_set('use_smooth', np.ones(len(t), bool))
    if col is not None: at = m.attributes.new('col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[col, np.ones(len(col))].astype(np.float32).ravel())
    for q in mats: m.materials.append(q)
    o = D.objects.new(name, m); bpy.context.collection.objects.link(o); return o
def curves(name, Q, rad, col, mat):
    n, k = Q.shape[:2]; hc = D.hair_curves.new(name); hc.add_curves([k] * n); hc.attributes['position'].data.foreach_set('vector', Q.astype(np.float32).ravel()); ra = hc.attributes.get('radius') or hc.attributes.new('radius', 'FLOAT', 'POINT')
    r = np.asarray(rad, np.float32) * np.array([1, .9, .62, .15] if k == 4 else np.linspace(1, .1, k), np.float32)[None]; r = np.broadcast_to(r, (n, k)) if r.shape[0] == 1 else r; ra.data.foreach_set('value', np.ascontiguousarray(r).ravel())
    at = hc.attributes.new('col', 'FLOAT_COLOR', 'CURVE'); at.data.foreach_set('color', np.c_[col, np.ones(n)].astype(np.float32).ravel()); hc.materials.append(mat); o = D.objects.new(name, hc); bpy.context.collection.objects.link(o); return o
