# Deep-sea anglerfish geometry (numpy only): one continuous skin for the female, the fused male melts into the same surface.
# +X = head, +Z = up, the camera usually stands on the -Y side.  Everything is in rest pose; rig.py moves it.
import numpy as np, os
from sdf import *
C = lambda *a: np.array(a, F)
# ---------------- female ----------------
_xu, _zu = [.22, .40, .62, .90, 1.15, 1.45], [.07, .22, .41, .58, .66, .66]
_xl, _zl = [.22, .40, .62, .90, 1.20, 1.55], [.05, -.04, -.14, -.21, -.21, -.12]
zu = lambda x: np.interp(x, _xu, _zu).astype(F)
zl = lambda x: np.interp(x, _xl, _zl).astype(F)
def outer(p):
    """closed body, before the mouth is cut"""
    d = ell(p, (-.02, 0, -.02), (1.12, .74, .93))
    d = smin(d, ell(p, (.12, 0, -.38), (.92, .74, .68)), .22)          # belly
    d = smin(d, ell(p, (.62, 0, .52), (.74, .60, .46)), .20)           # skull and snout
    d = smin(d, ell(p, (.86, 0, -.36), (.74, .60, .34)), .16)          # lower jaw
    q = p.copy(); q[:, 1] = np.abs(q[:, 1])
    d = smin(d, ell(q, (.50, .40, .82), (.26, .13, .15), ), .13)       # brow ridge over the eye
    d = smin(d, ell(q, (.18, .56, .12), (.30, .22, .34)), .16)         # cheek
    d = smin(d, cap(p, (-.70, 0, .10), (-1.50, 0, .16), .46, .155), .24)  # tail stalk
    d = smin(d, ell(p, (-.25, 0, .78), (.42, .16, .22)), .18)          # back hump under the dorsal fin
    return d
def wedge(p): return np.maximum(p[:, 2] - zu(p[:, 0]), zl(p[:, 0]) - p[:, 2]) * .85
LIP = .086
def female(p):
    d0 = outer(p); w = wedge(p); q = p.copy(); q[:, 1] = np.abs(q[:, 1])
    thr = ell(p, (.55, 0, .10), (.62, .50, .30))
    d = smax(d0, -np.minimum(np.maximum(w, .23 - p[:, 0]), thr), .05)
    lip = np.sqrt(d0 * d0 + w * w) - LIP * sstep(.16, .5, p[:, 0]) - .012
    lip = np.where(p[:, 0] < .16, 9, lip); d = smin(d, lip, .06)
    tong = ell(p, (.72, 0, -.24), (.46, .26, .13)); d = smin(d, tong, .06)
    d = smax(d, -(ell(q, (.735, .515, .735), (.098, .09, .098))), .03)   # eye socket
    d = smin(d, np.abs(np.sqrt(((q[:, 0] - .735)) ** 2 + ((q[:, 2] - .735)) ** 2) - .090) * .9 + np.abs(d0) * .9 - .016, .035)  # eyelid ring
    d = smin(d, ell(q, (.725, .560, .815), (.125, .060, .042), rot('y', 14)), .030)                          # heavy upper lid
    d = smax(d, -(cap(q, (-.30, .68, -.12), (-.36, .74, -.30), .028, .02)), .04)  # small gill slit behind the fin
    return d
EYE_F = C(.735, .512, .735); EYE_R = .088
# ---------------- male (free living), length about 1: nose at x=+.5, tail root at x=-.5 ----------------
def male(p, mouth=1.0, eye=0.0):
    d = ell(p, (.10, 0, 0), (.38, .108, .158))
    d = smin(d, cap(p, (-.10, 0, .0), (-.47, 0, .004), .095, .030), .08)
    d = smin(d, ell(p, (.28, 0, .012), (.19, .112, .142)), .05)
    if mouth > 0:           # beak like jaws: upper and lower cone, open
        g = .046 * mouth
        up = cap(p, (.37, 0, .034), (.500, 0, .006 + g), .078, .026); lo = cap(p, (.36, 0, -.040), (.488, 0, -.034 - g), .066, .022)
        d = smin(smin(d, up, .04), lo, .04)
        x = p[:, 0]; wz = np.interp(x, [.35, .53], [.0, .050 * mouth + .010]); cz = np.interp(x, [.35, .43, .53], [-.052, -.020, -.012])          # the corner turns down: grim, not smiling
        d = smax(d, -(np.maximum(np.abs(p[:, 2] - cz) - wz, 
            .352 - x) * .8), .012)
    q = p.copy(); q[:, 1] = np.abs(q[:, 1])
    d = smax(d, -ell(q, (.418, .052, .052), (.017, .014, .011)), .008)          # nostril (he finds her by smell)
    sh = 1 - eye / .50                                                           # the socket closes by shrinking (an offset would cross the centre of the ellipsoid, where its distance jumps)
    if sh > .03: d = smax(d, -ell(q, (.315, .098, .046), (.062 * sh, .034 * sh ** .5, .062 * sh)), .012 + .02 * eye)
    ring = np.sqrt((np.hypot(q[:, 0] - .315, q[:, 2] - .046) - .061) ** 2 + (q[:, 1] - .100) ** 2) - .009 + .03 * eye; d = smin(d, ring, .014)
    ga = np.hypot(q[:, 0] - .265, (q[:, 2] + .01) * .85); d = d - .013 * np.exp(-((ga - .120) / .016) ** 2) * sstep(.225, .19, q[:, 0]) * sstep(.02, .06, q[:, 1])       # edge of the gill cover: a soft raised flap
    return d + .012 * np.exp(-((ga - .099) / .010) ** 2) * sstep(.225, .19, q[:, 0]) * sstep(.02, .06, q[:, 1])                                                   # and the shadow groove behind it
EYE_M = C(.315, .070, .046); EYE_MR = .058
# ---------------- frames ----------------
def frame(o, tail, up=(0, 0, 1), roll=0):
    """local x axis points from the tail to the head"""
    x = -np.asarray(tail, float); x /= np.linalg.norm(x); u = np.asarray(up, float); y = np.cross(u, x); y /= np.linalg.norm(y); z = np.cross(x, y)
    if roll: c, s = np.cos(np.radians(roll)), np.sin(np.radians(roll)); y, z = c * y + s * z, c * z - s * y
    return np.stack([x, y, z], 1).astype(F)
class Male:
    """a male biting (stage 0) or fused (stage 1) at point j of the belly, hanging toward `tail`"""
    def __init__(s, j, tail, L=.62, sink=.36, roll=0, up=(0, 0, 1), k=.085, mouth=0.0, melt=1.0, eye=0.0):
        s.L, s.k, s.mouth, s.melt, s.eye = L, k, mouth, melt, eye; s.R = frame(None, tail, up, roll); s.j = np.asarray(j, F); s.o = s.j - s.R[:, 0] * (sink * L)
    def loc(s, p): return ((p - s.o) @ s.R) / s.L
    def wor(s, q): return (np.asarray(q, F) * s.L) @ s.R.T + s.o
def surf(p0, d):
    """walk from inside along d to the closed body surface"""
    p0, d = np.asarray(p0, F), np.asarray(d, F) / np.linalg.norm(d); a, b = 0.0, 2.5
    for _ in range(40):
        m = (a + b) / 2
        if outer((p0 + d * m)[None])[0] < 0: a = m
        else: b = m
    return p0 + d * a
MAIN = Male(surf((.10, 0, -.35), (.02, -.62, -.78)), (-.50, -.34, -.80), L=.84, sink=.36)
def main_at(melt, eye=0.0):
    """the same male through time: 0 = has just bitten (mouth on the skin), 1 = melted in up to the eyes"""
    return Male(MAIN.j, -MAIN.R[:, 0], L=.84, sink=.505 - .145 * melt, k=.012 + .073 * melt, mouth=max(0, 1 - 2.2 * melt), melt=melt, eye=eye)
EIGHT = [MAIN] + [Male(surf((x, 0, z), dr), t, L=l, sink=.38, roll=r) for x, z, dr, t, l, r in [
    (.45, -.40, (.25, -.75, -.60), (-.25, -.45, -.85), .56, 20), (-.35, -.25, (-.2, -.72, -.70), (-.75, -.40, -.60), .60, -15), (-.86, .24, (-.35, -.90, .32), (-.85, -.50, .05), .50, 10),
    (.05, .02, (.05, -1, .05), (-.80, -.62, .12), .58, 0), (-.30, .30, (-.1, -.85, .50), (-.80, -.45, .40), .52, 25), (.30, -.28, (.1, -.95, -.25), (-.55, -.70, -.45), .50, -20), (-.70, -.30, (-.5, -.55, -.65), (-.85, -.10, -.55), .50, 0)]]
def skin_disp(p, n, tags):
    """vertex displacement along the normal: folds, wrinkles, warts (the finest layer lives in the shader bump)"""
    keep = 1 - tags['pink'] * .85; ins = 1 - tags['mouth'] * .6
    d = (.040 * fbm(p, 2.2, 2) + .020 * fbm(p, 6.0, 2, 3.3)) * keep * ins
    q = p * C(1, 1, 1) + .10 * np.stack([noise(p * 3 + 5), noise(p * 3 + 25), noise(p * 3 + 45)], 1)
    d = d + (ridged(q, 4.2, 2) - .55) * .015 * keep * ins                         # wrinkle net
    d = d + .0125 * fbm(p, 9.0, 3, 5.5) * keep * ins
    d = d + np.maximum(0, noise(p * 13 + 3) - .30) * .035 * keep * ins             # warts
    cor = np.hypot(p[:, 0] - .24, p[:, 2] - .06); a = np.arctan2(p[:, 2] - .06, p[:, 0] - .24)      # stretched folds behind the mouth corner
    d = d + .016 * np.cos(cor * 46 + 1.5 * noise(p * 4)) * np.exp(-((cor - .20) / .12) ** 2) * (np.abs(a) > .9) * keep
    return d + tags['fold']
def tag(p, males):
    """per vertex features: pink = male skin, red = inflamed join, mouth = inside of the mouth, fold = tension folds around a join"""
    n = len(p); T = {k: np.zeros(n, F) for k in ('pink', 'red', 'mouth', 'fold', 'cav', 'fresh')}
    dF = female(p)
    for m in males:
        q = m.loc(p); dM = male(q, m.mouth, m.eye) * m.L
        pk = sstep(-.035, .030, dF - dM + .018 * noise(p * 9)); near = np.linalg.norm(p - m.j, axis=1)
        T['pink'] = np.maximum(T['pink'], pk * (near < m.L * 1.3))
        s = (p - m.j) @ (-m.R[:, 0]); ang = np.arctan2((p - m.j) @ m.R[:, 1], (p - m.j) @ m.R[:, 2])
        k = m.L / .66
        r = np.exp(-(np.maximum(0, near - .06 * k) / (.115 * k)) ** 2) * (1 + .5 * noise(p * 8 + 3)); T['red'] = np.maximum(T['red'], np.clip(r * (.55 + .45 * m.melt), 0, 1)); T['fresh'] = np.maximum(T['fresh'], (near < m.L * 1.3) * (1 - m.melt))
        fold = np.cos(ang * 15 + 2.2 * noise(p * 3.0)) * sstep(.10 * k, .20 * k, near) * (1 - sstep(.26 * k, .62 * k, near)) * (1 - pk)
        T['fold'] += .026 * k * (.45 + .55 * m.melt) * fold
    d0 = outer(p); w = wedge(p); T['mouth'] = (sstep(.045, .13, -d0) * (p[:, 0] > .05) * (p[:, 2] < .75) * (p[:, 2] > -.42)).astype(F)
    return T
def bake(p, T, free=False):
    """slow noises live on the vertices (cheap to render); only the finest grain is computed in the shader"""
    N = lambda sc, o, off, g=.6: (.5 + .5 * fbm(p, sc, o, off, g)).astype(F)
    T['na'] = N(2.1, 5, 1.0); T['nb'] = N(7.0, 4, 7.7); T['nc'] = N(3.3, 4, 13.1); T['np'] = N(6.0 if free else 9.0, 4, 3.9); T['nr'] = N(11.0, 3, 21.0); T['nv'] = N(4.2, 2, 31.0); T['nw'] = N(8.2, 2, 37.0)
    for i, k in enumerate(('w0', 'w1', 'w2')): T[k] = p[:, i] + (.34 * (.5 * fbm(p, 5.0, 3, 41.0 + 9 * i, .5))).astype(F)
    return T
def relax(v, f, it=3, k=.5):
    """evens out the needle triangles of marching cubes: they give black slits that blink when the body is rebuilt every frame"""
    from scipy.sparse import coo_matrix; e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); n = len(v); A = coo_matrix((np.ones(len(e) * 2, F), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr(); d = np.maximum(np.asarray(A.sum(1)), 1)
    for _ in range(it): v = v * (1 - k) + (A @ v) / d * k
    return v.astype(F)
def build_female(h=.009, males=(MAIN,), box=None, disp=1.0):
    def fn(p):
        d = female(p)
        for m in males:
            q = m.loc(p); far = np.abs(q).max(1) > .95; dm = np.where(far, .5, 0).astype(F)
            if (~far).any(): dm[~far] = male(q[~far], m.mouth, m.eye) * m.L
            d = smin(d, dm, m.k * m.L / .66)
        return d
    lo, hi = box or ((-1.80, -1.15, -1.75), (1.80, .95, 1.25))
    v, f = march(fn, lo, hi, h); v = relax(v, f); n = vnormals(v, f); T = tag(v, males); v = v + n * (skin_disp(v, n, T) * disp)[:, None]; return v, f, bake(v, T)
def build_male(h=.0045, mouth=1.0):
    v, f = march(lambda p: male(p, mouth), (-.60, -.20, -.24), (.62, .20, .24), h); n = vnormals(v, f)
    v = v + n * (.0060 * fbm(v, 9, 3) + .0052 * (ridged(v, 20, 2) - .55) + .0035 * np.maximum(0, noise(v * 34) - .25))[:, None]
    T = {k: np.zeros(len(v), F) for k in ('pink', 'red', 'mouth', 'cav')}; T['pink'][:] = 1
    x = v[:, 0]; T['mouth'] = (sstep(.385, .40, x) * (np.abs(v[:, 2] - np.interp(x, [.35, .43, .53], [-.052, -.020, -.012])) < np.interp(x, [.35, .53], [.0, .050 * mouth + .012])) ).astype(F)
    return v, f, bake(v, T, True)

# ---------------- sweeps, teeth, fins ----------------
def sweep(P, R, n=10, seed=None, rough=0.0):
    P = np.asarray(P, float); R = np.broadcast_to(np.asarray(R, float), (len(P),)); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    u = np.cross(T[0], (0, 0, 1) if abs(T[0][2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); V = []; a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    for i in range(len(P)):
        u = u - T[i] * (u @ T[i]); u /= np.linalg.norm(u); w = np.cross(T[i], u)
        V.append(P[i] + R[i] * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w))
    V = np.concatenate(V); m = len(P); fc = []
    i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing='ij'); i, j = i.ravel(), j.ravel(); k = (j + 1) % n
    q = np.stack([i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j], 1); tri = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    c0, c1 = len(V), len(V) + 1; V = np.vstack([V, P[0], P[-1]]); j = np.arange(n); k = (j + 1) % n
    tri = np.concatenate([tri, np.stack([np.full(n, c0), k, j], 1), np.stack([np.full(n, c1), (m - 1) * n + j, (m - 1) * n + k], 1)])
    return V.astype(F), tri.astype(np.int32)
def merge(L):
    V, Fc, o = [], [], 0
    for v, f in L: V.append(v); Fc.append(f + o); o += len(v)
    return np.concatenate(V), np.concatenate(Fc)
def ball(c, r, nu=16, nv=10):
    a = np.linspace(0, np.pi, nv + 1)[1:-1]; b = np.linspace(0, 2 * np.pi, nu, endpoint=False); r = np.broadcast_to(np.asarray(r, float), (3,))
    V = [np.array([0, 0, 1.0])] + [np.array([np.sin(x) * np.cos(y), np.sin(x) * np.sin(y), np.cos(x)]) for x in a for y in b] + [np.array([0, 0, -1.0])]; T = []
    for j in range(nu): T.append((0, 1 + j, 1 + (j + 1) % nu)); T.append((len(V) - 1, len(V) - 1 - nu + (j + 1) % nu, len(V) - 1 - nu + j))
    for i in range(nv - 2):
        for j in range(nu): p, q = 1 + i * nu + j, 1 + i * nu + (j + 1) % nu; T += [(p, p + nu, q), (q, p + nu, q + nu)]
    return (np.array(V) * r + np.asarray(c)).astype(F), np.array(T, np.int32)
def lip_pt(a, upper):
    """point of the lip ridge at angle a (radians, 0 = front) seen from above"""
    o = C(.42, 0); d = C(np.cos(a), np.sin(a)); z = zu if upper else zl; lo, hi = 0.0, 1.8
    for _ in range(40):
        m = (lo + hi) / 2; x, y = o + d * m
        if outer(C(x, y, z(np.array([x]))[0])[None])[0] < 0: lo = m
        else: hi = m
    x, y = o + d * lo; return C(x, y, z(np.array([x]))[0])
def teeth(seed=3):
    """long thin needles of uneven length, leaning back into the mouth, in one and a half rows"""
    rg = np.random.default_rng(seed); U, L = [], []
    for upper in (True, False):
        a = -1.72
        while a < 1.72:
            p = lip_pt(a, upper); inn = -C(np.cos(a), np.sin(a), 0); dn = C(0, 0, -1 if upper else 1); front = np.cos(a) ** 2
            big = rg.random() < .55; l = (.17 + .20 * front) * (rg.uniform(.85, 1.35) if big else rg.uniform(.35, .7)); l = min(l, .42 + .1 * front)
            back = (0 if rg.random() < .7 else .05); b = p + inn * (.018 + back) + dn * .035
            side = C(-np.sin(a), np.cos(a), 0) * rg.uniform(-.10, .10); s = np.linspace(0, 1, 9)[:, None]
            curve = b + dn * l * s + (inn * rg.uniform(.05, .20) + side) * l * s ** 1.8 - inn * .06 * l * np.sin(np.pi * s)
            r = (.0155 + .010 * l / .4) * (1 - s[:, 0] ** 1.5 * .93); r[0] *= 1.25
            (U if upper else L).append(sweep(np.vstack([b - dn * .05, curve]), np.concatenate([[r[0] * 1.1], r]), 8))
            a += rg.uniform(.075, .155)
    return merge(U), merge(L)
def fin(base, tips, bend=(0, 0, 0), r=.010, sub=6, m=9, notch=.16, ragged=.05, seed=0):
    """rays + a thin membrane between them; base and tips = matching point lists (one per ray)"""
    rg = np.random.default_rng(seed); base, tips = np.asarray(base, float), np.asarray(tips, float); n = len(base); bend = np.asarray(bend, float); rays = []; s = np.linspace(0, 1, m)
    ln = 1 + rg.uniform(-ragged, ragged, n)
    ray = lambda i: base[i] + (tips[i] - base[i]) * ln[i] * s[:, None] + bend * (s ** 2)[:, None] * np.linalg.norm(tips[i] - base[i])
    RY = [ray(i) for i in range(n)]
    for q in RY: rays.append(sweep(q, r * (1 - .72 * s), 6))
    V, T = [], []; cols = []
    for i in range(n - 1):
        for k in range(sub):
            u = k / sub; e = 1 - notch * np.sin(np.pi * u) * (1 + .6 * rg.uniform(-1, 1) * (0 < k < sub)); g = RY[i] * (1 - u) + RY[i + 1] * u
            cols.append(np.stack([np.interp(s * e * .97, s, g[:, c]) for c in range(3)], 1))
    cols.append(np.stack([np.interp(s * .97, s, RY[-1][:, c]) for c in range(3)], 1)); V = np.concatenate(cols); N = len(cols)
    i, j = np.meshgrid(np.arange(N - 1), np.arange(m - 1), indexing='ij'); i, j = i.ravel(), j.ravel(); q = np.stack([i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1], 1)
    return merge(rays), (V.astype(F), np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]).astype(np.int32))
def male_fins(m=None):
    """fins of one male; m = Male frame (None = free male in its own space). returns rays, membranes"""
    W = (lambda q: m.wor(q)) if m else (lambda q: np.asarray(q, F)); k = m.L if m else 1.0; R, M = [], []
    def add(b, t, bend, r, sd, **kw):
        Rm = m.R if m else np.eye(3); a, c = fin(W(b), W(t), Rm @ np.asarray(bend, float), r * k, seed=sd, **kw); R.append(a); M.append(c)
    a = np.linspace(-1, 1, 10); add([(-.462, 0, .026 * x) for x in a], [(-.76 + .10 * x * x, 0, .155 * x) for x in a], (0, .10, 0), .0058, 1, notch=.24)
    x = np.linspace(.02, -.36, 8); add([(q, 0, np.interp(q, [-.4, .0], [.030, .115])) for q in x], [(q - .10, 0, np.interp(q, [-.4, .0], [.135, .225])) for q in x], (-.1, .06, 0), .0050, 2, notch=.34)
    x = np.linspace(-.14, -.37, 6); add([(q, 0, -np.interp(q, [-.4, .0], [.030, .115])) for q in x], [(q - .10, 0, -np.interp(q, [-.4, .0], [.130, .220])) for q in x], (-.1, .06, 0), .0050, 3, notch=.34)
    for s in (-1, 1):
        a = np.linspace(-1, 1, 9); add([(.125, s * .106, -.050 + .026 * x) for x in a], [(-.045 + .02 * x * x, s * (.185), -.060 + .105 * x) for x in a], (0, s * .10, 0), .0043, 5 + s, notch=.20)
    return merge(R), merge(M)
def denticles(m=None, mouth=1.0):
    rg = np.random.default_rng(3); L = []; W = (lambda q: m.wor(q)) if m else (lambda q: np.asarray(q, F)); k = m.L if m else 1.0; g = .046 * mouth
    for up in (1, -1):
        for i in range(7):
            a = -1.1 + 2.2 * i / 6; b = np.array([.487 + .018 * np.cos(a) - (.012 if up < 0 else 0), .020 * np.sin(a), (.000 + g - .010) if up > 0 else (-.030 - g + .010)]); l = rg.uniform(.016, .026); s = np.linspace(0, 1, 6)[:, None]
            L.append(sweep(W(b + np.array([.1, .05 * np.sin(a), -up * 1.0]) * l * s + np.array([-.45, 0, 0]) * l * s ** 2), .0042 * k * (1 - .9 * s[:, 0]), 6))
    return merge(L)
def female_fins():
    R, M = [], []
    def add(*a, **k): r, m = fin(*a, **k); R.append(r); M.append(m)
    a = np.linspace(-1, 1, 11); add([(-1.52, 0, .16 + .125 * x) for x in a], [(-2.22 + .14 * x * x, 0, .18 + .56 * x) for x in a], (0, .16, 0), .020, seed=1, notch=.22, ragged=.09)
    x = np.linspace(-.62, -1.28, 7); add([(q, 0, np.interp(q, [-1.4, -.6], [.33, .74])) for q in x], [(q - .24, 0, np.interp(q, [-1.4, -.6], [.70, 1.20])) for q in x], (-.12, .10, 0), .018, seed=2, notch=.34, ragged=.10)
    x = np.linspace(-.80, -1.30, 6); add([(q, 0, -np.interp(q, [-1.4, -.7], [.05, .42])) for q in x], [(q - .24, 0, -np.interp(q, [-1.4, -.7], [.42, .82])) for q in x], (-.12, .10, 0), .018, seed=3, notch=.34, ragged=.10)
    for s in (-1, 1):
        a = np.linspace(-1, 1, 12); add([surf((-.42, 0, -.12 + .13 * x), (0, s, 0)) - C(0, s * .03, 0) for x in a], [(-.86 + .10 * x * x, s * 1.02, -.16 + .36 * x) for x in a], (0, s * .12, 0), .015, seed=6 + s, notch=.18, ragged=.08)
    return merge(R), merge(M)
def pores(seed=5):
    """pale sense-organ papillae in curved rows (lateral line), as on real specimens, plus small scattered spines"""
    rg = np.random.default_rng(seed); L = []
    rows = [[(-1.2, .30), (-.6, .42), (0, .38), (.35, .30)], [(-.9, -.10), (-.4, -.22), (.05, -.30), (.45, -.42), (.95, -.50)], [(.2, .62), (.5, .60), (.85, .72), (1.1, .74)], [(-.2, .72), (.1, .85), (.4, .98)], [(.55, -.62), (.85, -.66), (1.15, -.56)]]
    for s in (-1, 1):
        for r in rows:
            c = catmull(r, 16)
            for x, z in c:
                if rg.random() < .30: continue
                x += rg.uniform(-.045, .045); z += rg.uniform(-.030, .030); big = rg.choice([.55, .8, 1.15, 1.5]); p = surf((x, 0, z), (0, s, 0)); 
                if abs(p[1]) < .05: continue
                e = .01; g = C(*[(outer((p + C(*(e if i == k else 0 for i in range(3))))[None]) - outer((p - C(*(e if i == k else 0 for i in range(3))))[None]))[0] for k in range(3)]); g /= np.linalg.norm(g)
                l = rg.uniform(.020, .034) * big; q = np.linspace(0, 1, 5)[:, None]; t = g + C(-.55, 0, .1) * .6; L.append(sweep(p - g * .012 + (g * q + C(-.4, 0, .05) * q * q * .6) * (l + .012), np.array([1.2, 1.15, 1, .8, .35]) * .0080 * big, 7))
    return merge(L)
def lure():
    """illicium: wrinkled stalk of small segments, then the esca bulb and its filaments"""
    P = catmull([(.93, 0, .90), (.90, 0, 1.12), (.96, 0, 1.36), (1.14, 0, 1.52), (1.35, 0, 1.50), (1.46, 0, 1.38)], 90); u = np.linspace(0, 1, 90)
    R = (.044 - .018 * u) * (1 + .20 * np.abs(np.sin(u * 34)) ** .7 - .08) ; R[:4] *= [1.7, 1.4, 1.2, 1.08]
    stalk = sweep(P, R, 14); c = np.array([1.49, 0, 1.25]); cap_ = ball(c + (0, 0, .085), (.074, .074, .062), 24, 14); bulb = ball(c, (.088, .088, .125), 32, 20)
    rg = np.random.default_rng(4); fl, tips = [], []
    for k in range(17):
        a = k * 2.399; z = rg.uniform(-.10, .06); d = C(np.cos(a), np.sin(a), 0); b = c + d * .080 * np.sqrt(max(.1, 1 - (z / .13) ** 2)) + (0, 0, z); l = rg.uniform(.17, .34)
        p = catmull([b - d * .01, b + d * l * .45 + (0, 0, .04), b + d * l * .80 + (0, 0, -.05), b + d * l * rg.uniform(.85, 1.05) + (0, 0, -.10 - l * .45)], 18); fl.append(sweep(p, np.linspace(.0058, .0030, 18), 6)); tips.append(ball(p[-1], .0105, 10, 8))
    return dict(stalk=stalk, cap=cap_, bulb=bulb, fil=merge(fl), tips=merge(tips), P=P)
def barbel():
    rg = np.random.default_rng(9); S, B = [], []; root = C(.98, 0, -.66)
    def br(p, d, l, r, dep):
        q = [p]; dd = np.array(d, float)
        for i in range(4): dd = dd + rg.normal(size=3) * .22; dd /= np.linalg.norm(dd); q.append(q[-1] + dd * l / 4)
        c = catmull(q, 16); S.append(sweep(c, np.linspace(r, r * .55, 16), 8))
        if dep == 0: B.append(ball(c[-1], r * 1.5, 12, 8)); return
        for k in range(2 + (rg.random() < .5)): br(c[-1], dd + rg.normal(size=3) * .75, l * rg.uniform(.42, .62), r * .62, dep - 1)
        if dep >= 2: B.append(ball(c[9] + rg.normal(size=3) * r, r * .8, 10, 8))
    br(root, (.30, -.10, -1), .42, .030, 3); return merge(S), merge(B)

# ---------------- inner parts ----------------
def sweep_al(P, R, a0, a1, n=8): v, f = sweep(P, R, n); m = len(P); i = np.minimum(np.arange(len(v)) // n, m - 1) / (m - 1.0); i[-2] = 0; i[-1] = 1; return v, f, a0 + (a1 - a0) * i
def merge_al(L): v, f = merge([(a, b) for a, b, _ in L]); return v, f, np.concatenate([x for *_, x in L])
def vessels(m=MAIN, seed=2):
    """her arteries gather at the join, pass through it and branch inside him; along = 0 (her side) .. .45 (join) .. 1 (his tail)"""
    rg = np.random.default_rng(seed); L = []; j = m.j - m.R[:, 0] * .02; inw = m.R[:, 0]
    def her(a, l, r, dep, start, al0):
        p = start.copy(); P = [p.copy()]; d = np.cos(a) * m.R[:, 1] + np.sin(a) * m.R[:, 2]
        for i in range(7):
            d = d + rg.normal(size=3) * .28; e = .02; g = np.array([(outer((p + e * np.eye(3)[k])[None].astype(F)) - outer((p - e * np.eye(3)[k])[None].astype(F)))[0] for k in range(3)]); g /= np.linalg.norm(g); d = d - g * (d @ g); d /= np.linalg.norm(d); p = p + d * l / 7; p = p - g * (outer(p[None].astype(F))[0] + .045 + .02 * rg.random()); P.append(p.copy())
        c = catmull(P, 26); c = c + .014 * np.stack([noise((c * 9 + 7 * q).astype(F)) for q in range(3)], 1) * np.linspace(0, 1, 26)[:, None] ** .5; al1 = max(0, al0 - l * .42); L.append(sweep_al(c, np.linspace(r, r * .45, 26), al0, al1))
        if dep: 
            for u in (9, 16, 25): her(a + rg.uniform(-1.1, 1.1), l * .55, r * .5, dep - 1, c[u], al0 + (al1 - al0) * u / 25)
    for k in range(8): her(k * 2 * np.pi / 8 + rg.uniform(-.2, .2), rg.uniform(.55, .95), rg.uniform(.012, .019), 2, j + inw * .03, .45)
    W = lambda q: m.wor(np.asarray(q, float)); jx = float(m.loc(j[None])[0][0])
    for k in range(8):
        y, z = .050 * np.cos(k * 2.4), .075 * np.sin(k * 2.4); xs = np.linspace(jx + .02, rg.uniform(-.47, -.30), 8); P = [(x, y * (1 - .55 * u) * (u > 0) + rg.normal() * .012, z * (1 - .75 * u) * (u > 0) + rg.normal() * .014) for x, u in zip(xs, np.linspace(0, 1, 8))]; c = catmull(W(P), 60); c = c + .012 * np.stack([noise((c * 14 + 7 * q + k * 3.1).astype(F)) for q in range(3)], 1) * np.sin(np.linspace(0, np.pi, 60))[:, None] ** .3; r = rg.uniform(.0065, .0125); L.append(sweep_al(c, np.linspace(r, r * .35, 60), .45, 1.0))
        for u in range(5, 57, 4):
            q = m.loc(c[u][None].astype(F))[0].astype(float); dr = rg.normal(size=3) * (0.4, 1, 1); dr[0] -= .5; dr /= np.linalg.norm(dr); l = rg.uniform(.05, .12); pts = [q, q + dr * l * .5 + rg.normal(size=3) * .012, q + dr * l + rg.normal(size=3) * .012]
            pts = [np.array([a, np.clip(b, -.085, .085), np.clip(e, -.12, .12)]) for a, b, e in pts]; L.append(sweep_al(catmull(W(pts), 12), np.linspace(r * .45, r * .15, 12), .45 + .55 * u / 60, .52 + .55 * u / 60, 6))
    return merge_al(L)
def organs(m=MAIN):
    W = lambda q: m.wor(np.asarray(q, float)); O = {}
    rg = np.random.default_rng(12); P = [(.115 - .0042 * i + .030 * np.sin(i * 1.9), .038 * np.sin(i * .83 + .5 * np.sin(i * .31)), -.030 + .046 * np.cos(i * .67 + .8 * np.sin(i * .23)) * (1 - i / 90)) for i in range(56)]
    O['gut'] = sweep(catmull(W(P), 420), .0098 * m.L * (1 + .16 * np.sin(np.linspace(0, 260, 420))), 10)
    v, f = march(lambda p: smin(ell(p, (.17, .0, .02), (.07, .055, .035)), ell(p, (.10, .02, .045), (.06, .04, .024)), .03) + .006 * noise(p * 40), (.02, -.1, -.06), (.28, .1, .12), .004); O['liver'] = (W(v).astype(F), f)
    v, f = march(lambda p: ell(p, (-.03, 0, -.005), (.165, .070, .082)) + .004 * noise(p * 22), (-.24, -.1, -.12), (.18, .1, .12), .005); O['testis'] = (v, f)
    v, f = march(lambda p: smin(ell(p, (0, 0, 0), (.030, .026, .030)), smin(ell(p, (-.022, .004, .022), (.022, .019, .017)), cap(p, (.018, 0, .012), (.050, .0, .034), .012, .0085), .010), .008) + .0015 * noise(p * 90), (-.06, -.05, -.05), (.09, .05, .07), .0025); O['heart'] = (v, f)
    return O
def cell(seed=0):
    """white blood cell as under an electron microscope: a round body covered with short soft fingers"""
    rg = np.random.default_rng(seed); K = rg.normal(size=(150, 3)); K /= np.linalg.norm(K, axis=1, keepdims=True); T = K + rg.normal(size=K.shape) * .30; T /= np.linalg.norm(T, axis=1, keepdims=True); ln = rg.uniform(.10, .30, 150)
    def fn(p):
        d = np.linalg.norm(p, axis=1) - .74 - .05 * noise(p * 2.2) - .025 * ridged(p, 4.0, 2)
        for q, t, l in zip(K, T, ln): d = smin(d, cap(p, tuple(q * .70), tuple(q * .72 + t * l), .062, .030), .05)
        return d
    return march(fn, (-1.2,) * 3, (1.2,) * 3, .035)
def cell2(seed=5):
    """a big eater: a flat crawling body with ruffled edges and long arms that hold on to the skin"""
    rg = np.random.default_rng(seed); A_ = [(a + rg.uniform(-.25, .25), rg.uniform(.75, 1.35)) for a in np.linspace(0, 2 * np.pi, 9, endpoint=False)]; K = rg.normal(size=(60, 3)); K /= np.linalg.norm(K, axis=1, keepdims=True)
    def fn(p):
        d = ell(p, (0, 0, 0), (.72, .42, .66)) - .05 * ridged(p, 3.6, 3) - .03 * noise(p * 5)
        for a, l in A_: e = np.array([np.cos(a), .10, np.sin(a)]); m = e * .55 * l + np.array([0, -.10, 0]); d = smin(d, smin(cap(p, tuple(e * .4), tuple(m + e * .2), .17, .09), cap(p, tuple(m + e * .2), tuple(e * l + np.array([0, .16, 0])), .09, .030), .05), .12)
        for q in K: b = q * (.70, .42, .64); d = smin(d, cap(p, tuple(b * .95), tuple(b + q * .16), .040, .022), .04)
        return d
    return march(fn, (-1.5, -.8, -1.5), (1.5, .8, 1.5), .040)
def prey():
    v, f = march(lambda p: smin(ell(p, (.05, 0, 0), (.45, .075, .125)), cap(p, (-.2, 0, 0), (-.52, 0, 0), .06, .018), .06), (-.6, -.12, -.2), (.6, .12, .2), .012); a = np.linspace(-1, 1, 8); R = [fin([(-.51, 0, .02 * x) for x in a], [(-.70 - .08 * abs(x), 0, .17 * x) for x in a], (0, .1, 0), .006), fin([(x, 0, .10) for x in (.12, .04, -.04, -.12)], [(x - .08, 0, .21) for x in (.12, .04, -.04, -.12)], (0, 0, 0), .005)]
    return (v, f), merge([r for r, _ in R]), merge([q for _, q in R])
