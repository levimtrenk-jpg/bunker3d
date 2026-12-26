# writing a name with atoms. python3 film.py OUTDIR [width] [samples] [i/n] [only=name,..] [step=N] [t=name:sec,...]
import sys, os, json, math, random; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'manhole')]
import numpy as np, bpy, lib as L, world as A
from mathutils import Vector as V, Matrix as M
FPS = 30; ss, ease = L.ss, L.ease; XR, XZ = A.XR, A.XZ; TJ = os.path.join(HERE, 'times.json'); TM = json.load(open(TJ)) if os.path.exists(TJ) else {}
SHOTS = [(n, *ab) for n, ab in TM.items()] + [(n, 0.0, 4.0) for n in ('cryo', 'chamber', 'drag', 'ibm', 'sneeze')]          # the last five are the first versions, kept for stills; SAMPLE = ('lift', 'name', 'real', 'tweez', 'etch')
def frames(only=None):
    if only is True: return frames_full()
    o = []; k = 0
    for n, a, b in SHOTS:
        if n not in (only or SAMPLE): continue
        for i in range(round(a * FPS), round(b * FPS)): o.append((k, n, i / FPS)); k += 1
    return o
def frames_full():
    """the whole film on the tightened narration: (frame, shot, moment of the original choreography)"""
    import warp; o = []; S = [(n, *TM[n]) for n in TM]; E = TM['calm'][1]
    for k in range(round((warp.DUR + warp.INS) * FPS)):
        c = k / FPS
        if warp.SP <= c < warp.SP + warp.INS - 1e-6: o.append((k, 'calm', E + c - warp.SP)); continue          # the follow card: the still crystal keeps living under it
        t = warp.orig(c if c < warp.SP else c - warp.INS); o.append((k, next((n for n, a, b in S if a <= t < b), S[-1][0]), t))
    return o
def keys(K, t):
    if t <= K[0][0]: return K[0][1]
    if t >= K[-1][0]: return K[-1][1]
    T = [k[0] for k in K]; P = [np.array(k[1], float) for k in K]; i = max(j for j in range(len(T) - 1) if T[j] <= t); h = T[i + 1] - T[i]; u = (t - T[i]) / h; tan = lambda j: (P[j + 1] - P[j - 1]) / (T[j + 1] - T[j - 1]) if 0 < j < len(T) - 1 else np.zeros_like(P[0]); a, b = tan(i) * h, tan(i + 1) * h
    return tuple((2 * u ** 3 - 3 * u * u + 1) * P[i] + (u ** 3 - 2 * u * u + u) * a + (3 * u * u - 2 * u ** 3) * P[i + 1] + (u ** 3 - u * u) * b)
def hand(t, a=.05): return V((math.sin(1.7 * t) + .5 * math.sin(3.7 * t + 1), math.sin(1.3 * t + 2) + .4 * math.sin(4.1 * t), math.sin(1.1 * t + 4) + .5 * math.sin(2.9 * t))) * a
def lattice_of(x, y): return round((x - 1) / 2) * 2 + 1, round((y - 1) / 2) * 2 + 1
class Shot:
    """d = seconds since the shot began, u = 0..1"""
    key = ((-60, 46, 42), 14, 52000, (1, .66, .34)); rim = ((52, 44, 26), 14, 26000, (.30, .66, 1)); fill = ((-8, -50, 60), 40, 5000, (.75, .95, 1)); st = .40; ex = 0.0; haze = A.HAZE; near, far = 38, 135; stiff = .10
    def __init__(s, W, SMP, a, b):
        L.reset(); L.setup(W, SMP, .05 if SMP > 8 else .3, s.ex); L.S.cycles.use_light_tree = False; L.camera(); s.a, s.b = a, b; s.lamps = [L.area(p, (0, 4, 0), sz, e, c) for p, sz, e, c in (s.key, s.rim, s.fill)]; A.world(s.st, 110, s.haze); s.mv = [L.S.camera]; s.motes = None; s.build(); s.dust()
    def ni(s, **k): return A.atom_mat('ni', near=s.near, far=s.far, **{**A.NI, **k})
    def floor(s, src=(), amp=.55, **k):
        P = A.lattice(**k); s.P = P; s.top = (P[:, 2] > -.1) * (P[:, 2] < .1); s.src = np.array(src, float).reshape(-1, 3); s.fl = A.cloud('ni', P, dict(wv=A.waves(P, s.src, amp=amp) * s.top), 1.0, s.ni(wave=True), 4); return s.fl
    def needle(s, **k): T, K = A.tip(**k); s.T, s.K = T, K; s.tp = A.cloud('tip', T, {}, 1.0, A.atom_mat('w', rim=(.50, .66, .9), rimk=.10, metal=.95, rough=.30, near=90, far=420, **A.W_), 4); s.mv.append(s.tp); return s.tp
    def xe(s, P, name='xe', **k): return A.cloud(name, P, k, XR, bpy.data.materials.get('xe') or A.xenon_mat(near=s.near * 1.6, far=s.far * 1.8), 5)
    def dust(s):
        """a few lone gas atoms drifting out of focus give the space depth"""
        r = np.random.default_rng(2); n = 46; s.gP = np.stack([r.uniform(-38, 38, n), r.uniform(-26, 60, n), r.uniform(6, 40, n)], -1); s.gV = r.normal(0, 1.0, (n, 3)); s.gas = A.cloud('gas', s.gP, dict(sc=r.uniform(.12, .34, n), glow=r.uniform(.1, .5, n)), 1.0, A.atom_mat('gasM', (.10, .22, .24), (.2, .34, .34), near=60, far=200, metal=.2), 2)
    def cam(s, K, t, fstop=2.0, focus=None, sh=.05):
        v = keys(K, t); lo = V(v[:3]) + hand(t, sh); L.look(lo, V(v[3:6]) + hand(t + 9, sh * .5), v[6], focus, 60); c = L.S.camera.data; c.dof.use_dof = True; c.dof.aperture_fstop = v[6] / 1000 / (2 * fstop * .70)          # fstop argument = blur radius of the lens in atoms
    def render(s, t, path, blur=True):
        d = t - s.a; dt = 1 / FPS
        if blur:
            for f, q in ((0, d - dt), (2, d + dt), (1, d)):
                s.pose(q)
                for o in s.mv: o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
            L.S.render.use_motion_blur = True; L.S.render.motion_blur_shutter = .26; L.S.frame_set(1)
        else: s.pose(d); L.S.render.use_motion_blur = False
        A.setpts(s.gas, s.gP + s.gV * t + .5 * np.sin(s.gP * 3 + t)); s.extra(d); L.render(path)
        if blur: [o.animation_data_clear() for o in s.mv]
    def extra(s, d): pass
class Lift(Shot):
    """low and close: the needle comes down on one loose atom, it jumps to the tip, and up it goes"""
    H = (1.0, 1.0)
    def build(s):
        s.x0 = V((s.H[0], s.H[1], XZ)); oth = [(15, 13, XZ), (-13, 21, XZ), (-19, 5, XZ), (25, 27, XZ), (9, 35, XZ)]; s.floor([s.x0[:]] + oth, .6, holes=6); s.xo = s.xe(oth, 'xo'); s.x = s.xe([(0, 0, 0)], 'x1'); s.x.location = s.x0; s.mv.append(s.x); s.needle(); s.gl = L.area((0, 0, 0), (0, 0, -1), 1.2, 60, (1, .40, .10)); s.gl.data.shape = 'DISK'
    def apex(s, d):
        z = keys([(0, (12.5,)), (.55, (5.6,)), (1.3, (3.4,)), (2.15, (1.05,)), (2.55, (.75,)), (2.80, (1.1,)), (3.9, (14.0,))], d)[0]; return V((s.x0.x + .25 * math.sin(3 * d) * min(1, z / 5) + 4.0 * ss(2.7, 4.0, d) ** 2, s.x0.y, s.x0.z + XR + 1 + z - .75))
    def pose(s, d):
        p = s.apex(d); s.tp.location = p; g = 2.36; k = ss(g, g + .10, d); stuck = p - V((0, 0, XR + 1.0)); s.x.location = s.x0.lerp(stuck, k) + V((math.sin(60 * d), math.cos(53 * d), 0)) * .05 * math.exp(-4 * max(0, d - g)) * (d > g); s.gl.location = s.x.location - V((0, 0, XR + .1))
        s.cam([(0, (24, -34, 5.5, 1, 1, 9.0, 33)), (.7, (18, -27, 7.5, 1, 1, 7.2, 34)), (1.5, (14, -23, 7.5, 1, 1, 6.2, 36)), (2.5, (11, -20, 6.0, 1, 1, 5.6, 37)), (4.0, (6, -25, 7.5, 3.5, 1, 11.5, 34))], d, .32, s.x.location); L.S.camera.data.shift_y = -.085 * (1 - ss(1.75, 2.9, d))          # the opening title sits under the atom, so nothing covers the needle
    def extra(s, d): h = max(0, s.x.location.z - XZ); w = A.waves(s.P, np.vstack([s.src[1:], [s.x0[:]]]), amp=.6 * math.exp(-.25 * h) + .0); w2 = A.waves(s.P, s.src[1:], amp=.6); A.setpts(s.fl, s.P, wv=np.maximum(w, w2) * s.top)
class Name(Shot):
    """from above: the needle sets the last atom of a name, the whole word lights up and rings run across the crystal"""
    W = 'DAN' if os.environ.get('EN') else 'דני'; near, far = 78, 170; key = ((-46, 44, 34), 9, 60000, (1, .62, .30)); rim = ((50, 36, 20), 12, 34000, (.25, .62, 1)); fill = ((0, -60, 50), 40, 1500, (.75, .95, 1)); st = .26
    def build(s):
        s.wd = A.word(s.W); i = int(np.argmin(s.wd[:, 0] * 1.0 + s.wd[:, 1] * .5)); s.last = V(s.wd[i]); s.rest = np.delete(s.wd, i, 0); s.floor(s.wd, .55, nx=60 + 20 * (s.W != 'דני'), ny0=-50 - 40 * (s.W != 'דני'), ny1=110, holes=14, keep=lambda x, y: abs(x) < 28 and abs(y) < 14); s.xw = s.xe(s.rest, 'xw'); s.x = s.xe([(0, 0, 0)], 'x1'); s.mv.append(s.x); s.needle(h=60); s.pool = L.area((0, 0, 11), (0, 0, 0), 24, 200, (1, .36, .08), 14)
    def cam(s, K, *a):
        # a Latin name is wider than the Hebrew one: step back until all of it fits
        if s.W == 'DAN': m = float(s.wd[:, 0].min() + s.wd[:, 0].max()) / 2; K = [(t, (k[3] + m + (k[0] - k[3]) * 1.34, k[4] + (k[1] - k[4]) * 1.34, k[5] + (k[2] - k[5]) * 1.34, k[3] + m, *k[4:])) for t, k in K]
        super().cam(K, *a)
    def pose(s, d):
        z = keys([(0, (9.0,)), (1.18, (.0,)), (1.40, (.0,)), (2.4, (22.0,))], d)[0]; off = V((-9, -3, 0)) * (1 - ss(-.2, 1.1, d)) + V((-26, 12, 0)) * ss(1.45, 2.5, d); p = s.last + off + V((0, 0, XR + 1 + z)); s.tp.location = p; s.x.location = p - V((0, 0, XR + 1)) if d < 1.22 else s.last
        s.cam([(0, (-19, -55, 30, -5.5, 0, 4, 33)), (1.15, (-9, -68, 44, -1.5, 1, 1, 33)), (2.3, (3, -74, 54, .5, 1, 0, 33))], d, .25, (0, 0, 2))
    def extra(s, d): q = d - 1.22; f = ss(0, .12, q) * (1 + 1.1 * math.exp(-3.5 * max(0, q))); n = len(s.rest); A.setpts(s.xw, s.rest, glow=np.full(n, .75 + .45 * f)); s.pool.data.energy = 200 + 5200 * f; A.setpts(s.x, [(0, 0, 0)], glow=[.85 + .4 * f]); r = np.hypot(s.P[:, 0], s.P[:, 1]); A.setpts(s.fl, s.P, wv=(A.waves(s.P, s.wd, amp=.26 + .16 * f) + (.75 * np.exp(-((r - 58 * q) / 3.2) ** 2) * math.exp(-1.2 * q) if q > 0 else 0)) * s.top)
class Real(Shot):
    """our own scale, for once: real fine-point tweezers close on a polished nickel crystal. units = 0.1 mm"""
    ex = 0.0
    def __init__(s, *a): super().__init__(*a)
    def dust(s): s.gas = None
    def build(s):
        [bpy.data.objects.remove(l) for l in s.lamps]; A.world(.22, 60, (.008, .030, .022)); m, n = L.new('steelT'); o = n.obj(); hair = n.noise(n('ShaderNodeMapping', i={'Vector': o, 'Scale': (60, 1.1, 60)}).outputs[0], 1.0, 6, .75); sc = n.noise(n('ShaderNodeMapping', i={'Vector': o, 'Scale': (14, 1.2, 14), 'Rotation': (.1, .1, .5)}).outputs[0], 1.0, 3, .6); big = n.noise(o, .25, 5, .6); L.bsdf(n, col=n.mix(n.m('MULTIPLY', n.ramp(big, .5, .75), .35), n.mix(n.ramp(hair, .3, .7), (.36, .36, .37), (.60, .60, .60)), (.22, .19, .16)), metal=1.0, rough=n.m('ADD', n.ramp(hair, .3, .7, .20, .36), n.m('MULTIPLY', n.ramp(big, .4, .7), .10)), aniso=.4, n=n.bump(n.m('ADD', hair, n.m('MULTIPLY', n.ramp(sc, .62, .70), 1.5)), .16, .03)); s.J = []
        for sg in (-1, 1):                                              # one blade: long taper, flat inner face, bevelled back, slight bend near the point
            k = 160; y = np.linspace(0, 260, k) ** 1.0; w = .55 + 20 * (y / 260) ** 1.05; h = .35 + 9 * (y / 260) ** .95; cx = .10 + .030 * y + .00022 * y * y; cz = .16 * y; prof = np.array([(0, -1), (.06, -1.0), (.55, -.92), (.92, -.55), (1, 0), (.92, .55), (.55, .92), (.06, 1.0), (0, 1), (0, .5), (0, 0), (0, -.5)]); P = np.stack([sg * (cx[:, None] + prof[None, :, 0] * h[:, None]), np.repeat(y[:, None], 12, 1), cz[:, None] + prof[None, :, 1] * w[:, None] * .5], -1).reshape(-1, 3); F = L.grid_faces(k, 12, True); F = F if sg > 0 else F[:, ::-1]; c0 = len(P); P = np.vstack([P, [[sg * .22, -.35, 0]]]); q0 = np.arange(12);  b = L.mesh('blade', P, F, m); 0
            for q in range(14): yy = 120 + q * 5.0; xx = cx.max() * 0 + np.interp(yy, y, cx) + np.interp(yy, y, h); L.box('grip', (sg * (xx - .1), yy, .16 * yy), (1.0, 1.7, np.interp(yy, y, w) * .72), m, .35).parent = b
            tr = np.stack([np.full(12, c0), q0, (q0 + 1) % 12], -1); L.mesh('cap', P, tr if sg < 0 else tr[:, ::-1], m).parent = b; s.J.append((sg, b)); s.mv.append(b)
        g, n = L.new('nickel'); o = n.obj(); scr = 0
        for r in (.3, 1.4, 2.5): q = n.noise(n('ShaderNodeMapping', i={'Vector': o, 'Scale': (22, .22, 1), 'Rotation': (0, 0, r)}).outputs[0], 1.0, 3, .7); scr = n.m('ADD', scr, n.ramp(q, .66, .74))
        sp = n.noise(o, 5, 6, .7); L.bsdf(n, col=n.mix(n.ramp(sp, .4, .7), (.20, .19, .175), (.42, .40, .36)), metal=1.0, rough=n.m('ADD', n.ramp(n.noise(o, .5, 5), .3, .7, .10, .24), n.m('MULTIPLY', n.ramp(sp, .6, .72), .2)), n=n.bump(scr, .22, .02)); L.revolve('disc', [(.001, 0), (39, 0), (40, -.7), (40, -8), (46, -8.4), (47, -9.2), (47, -30)], g, 220, (0, 6, 0)); cu = L.simple('copper', (.52, .20, .085), .34, 1.0, .25, 3, .25); L.revolve('hold', [(47.4, -30), (47.4, -10), (49, -9), (70, -9), (71, -10), (71, -40)], cu, 200, (0, 6, 0))
        for a in range(6): c = V((59 * math.cos(a * math.pi / 3 + .4), 6 + 59 * math.sin(a * math.pi / 3 + .4), -6.6)); L.cyl(c, 6.2, 5, L.simple('screw', (.5, .5, .5), .3, 1.0, .2, 6), (0, 0, 0), 48, .7); L.cyl(c + V((0, 0, 1.6)), 3.1, 2.4, L.simple('hexh', (.012, .012, .012), .6), (0, 0, 0), 6)
        L.box('table', (0, 100, -41), (900, 900, 2), L.simple('mat', (.010, .055, .036), .8, 0, .5, 1.2)); r = random.Random(5); T = (np.array([(0, 0, 1), (1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, -1)], float), np.array([(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4)])); MM = []
        for _ in range(420): z = r.uniform(.02, .10) * (2.2 if r.random() < .06 else 1); a = r.uniform(0, 6.28); q = 38 * math.sqrt(r.random()); MM.append(M.Translation((q * math.cos(a), 6 + q * math.sin(a), z * .5)) @ M.Rotation(a * 3, 4, 'X') @ M.Diagonal((z, z * r.uniform(.4, 1), z * .6, 1)))
        L.scatter('specks', T, MM, L.simple('speckM', (.35, .30, .24), .9)); f = L.tube('fibre', [(-9 + 1.7 * q, 5.5 + 2.4 * math.sin(q * .5), .35 + .25 * math.sin(q * 1.3)) for q in np.linspace(0, 9, 60)], .07, L.simple('fibreM', (.25, .30, .55), .8), 6)
        L.area((-90, 60, 90), (0, 0, 0), 26, 520000, (1, .62, .30)); L.area((95, 70, 30), (0, 10, 5), 22, 210000, (.30, .62, 1)); L.area((0, -110, 90), (0, 0, 0), 60, 14000, (.9, 1, 1))
    def pose(s, d):
        o = 3.4 * (1 - ss(.1, 1.25, d)) + .10; dz = 5.5 * (1 - ss(-.3, .9, d))
        for sg, b in s.J: b.location = (sg * o, 0, .55 + dz + .02 * math.sin(30 * d)); b.rotation_euler = (0, 0, -sg * .012 * o)
        s.cam([(0, (-17, -40, 26, 0, 6, 7, 40)), (1.1, (-9, -26, 13, 0, 2, 2.6, 46)), (2.2, (-1.5, -8.5, 3.6, 0, .4, .8, 50))], d, .75 if d < 1.1 else .75 - .5 * ss(1.1, 2.1, d), (0, 0, .7), .06)
    def render(s, t, path, blur=True):
        A.setpts, k = (lambda *a, **q: None), A.setpts; s.gP = s.gV = np.zeros((1, 3)); Shot.render(s, t, path, blur); A.setpts = k
class Tweez(Shot):
    """a tweezer tip at this scale: two cliffs of steel atoms, one lost xenon atom between them"""
    near, far = 60, 230; ex = .1
    def build(s):
        s.x0 = V((1, 1, XZ)); s.floor([s.x0[:]], .7, nx=60, ny0=-40, ny1=120, holes=12); s.x = s.xe([s.x0[:]], 'x1'); s.J = []; mt = A.atom_mat('steel', (.26, .27, .29), (.48, .48, .49), rough=.32, metal=.95, near=70, far=300, rim=(.6, .75, 1), rimk=.10)
        for sg in (-1, 1): r = np.random.default_rng(5 + sg); x, y, z = np.meshgrid(np.arange(0, 26), np.arange(-22, 44), np.arange(0, 46), indexing='ij'); o = (x + y + z) % 2 == 0; q = np.stack([x[o], y[o], z[o]], -1).astype(float) * math.sqrt(2); f = 2.5 * np.sin(q[:, 1] * .16 + sg) + 1.8 * np.sin(q[:, 2] * .21 + 2 * sg) + 1.2 * np.sin(q[:, 1] * .45 + q[:, 2] * .38) + r.normal(0, .5, len(q)) + .16 * q[:, 2]; bot = 1.2 * np.sin(q[:, 1] * .3) + .05 * (q[:, 0]); lay = q[:, 0] - f; ok = (lay > 0) & ((lay < 3.4) | (q[:, 2] - bot < 3.4)) & (q[:, 2] > bot); q = q[ok]; q[:, 0] *= sg; w = A.cloud('jaw%d' % sg, q, {}, 1.0, mt, 3); s.J.append((sg, w)); s.mv.append(w)
        L.area((0, -40, 30), (0, 10, 12), 16, 9000, (1, .80, .58))
    def pose(s, d):
        g = 36 - 29 * ss(-.45, 1.75, d)
        for sg, w in s.J: w.location = (sg * g + 1, 1, 2.2 + 9 * (1 - ss(-.8, .8, d)) + .12 * math.sin(40 * d) * math.exp(-5 * abs(d - 1.0)))
        s.cam([(0, (5, -62, 34, 1, 4, 20, 30)), (1.2, (2, -46, 15, 1, 3, 13, 31)), (2.1, (-1, -36, 9.0, 1, 2, 9.5, 32))], d, .35, s.x0)
class Etch(Shot):
    """a blunt needle loses atom after atom until a single one is left at the very end"""
    near, far = 60, 210; key = ((-46, 20, 34), 12, 50000, (1, .66, .34)); fill = ((-14, -52, 40), 36, 15000, (.80, .93, 1))
    def build(s):
        XO = [(23, 33, XZ), (-17, 29, XZ)]; s.floor(XO, .5, holes=8, nx=60); s.xo = s.xe(XO, 'xo'); s.needle(h=52); r = np.random.default_rng(9); X = []
        for k in range(17):
            z = k * math.sqrt(2); R = 8.6 + .30 * z; o = k % 2; g = np.arange(-9, 10) * 2.0 + o; x, y = np.meshgrid(g, g); dd = np.hypot(x, y); inn = .05 + .62 * z ** .92 if k > 1 else (0 if k == 0 else 1.6); m = (dd <= R + .8 * np.sin(4 * np.arctan2(y, x) + k)) & (dd > inn + .9); X.append(np.stack([x[m], y[m], np.full(m.sum(), z)], -1))
        X = np.vstack(X); s.X = X; dd = np.hypot(X[:, 0], X[:, 1]); s.t0 = .02 + 2.95 * np.clip(1 - (dd - .5) / 14, 0, 1) ** .8 * .9 + r.uniform(0, .30, len(X)) - .014 * X[:, 2]; s.dir = np.stack([X[:, 0] / (dd + .1), X[:, 1] / (dd + .1), r.uniform(-.2, .9, len(X))], -1) + r.normal(0, .28, (len(X), 3)); s.sp = r.uniform(12, 30, len(X)); s.sh = A.cloud('shed', X, {}, 1.0, bpy.data.materials['w'], 4); s.base = V((1, 1, 9.5)); s.tp.location = s.base; s.sh.location = s.base; s.mv.append(s.sh); s.fl2 = L.area((0, 0, 0), (0, 0, 0), 1.0, 1, (1, .5, .2))
    def pose(s, d): z = s.base + V((0, 0, 7 * (1 - ss(-.5, .7, d)) - 3.2 * ss(2.6, 3.8, d))); s.tp.location = z; s.sh.location = z; s.cam([(0, (24, -40, 14, 1, 1, 18, 31)), (2.2, (7, -36, 9.5, 1, 1, 14.5, 34)), (3.6, (-5, -24, 6.0, 1, 1, 9.0, 40)), (4.5, (-9, -19, 5.4, 1, 1, 8.0, 42))], d, .30, z + V((0, -9 * (1 - ss(1.6, 3.0, d)), 1 + 3 * (1 - ss(1.6, 3.0, d)))))
    def extra(s, d): q = np.clip(d - s.t0, 0, None)[:, None]; P = s.X + s.dir * s.sp[:, None] * (q * .5 + 1.6 * q * q); s.fl2.location = s.tp.location + V((.5, -2.2, -3.4)); L.aim(s.fl2, s.tp.location); s.fl2.data.energy = 420 * ss(3.30, 3.42, d) * (1 + .8 * math.exp(-4 * max(0, d - 3.4))); A.setpts(s.sh, P, sc=np.where(q[:, 0] > 0, np.clip(1 - q[:, 0] * 1.0, .0, 1), 1))
CLS = dict(lift=Lift, name=Name, real=Real, tweez=Tweez, etch=Etch)
def same(p, last):
    """does this frame look like the one before it? a part that vanished shows up as a jump"""
    from PIL import Image
    a = np.asarray(Image.open(p).convert('L').resize((9, 16), Image.BOX), float); return a, (0.0 if last is None else float(np.percentile(abs(a - last), 80)))
if __name__ == '__main__':
    sys.modules['film'] = sys.modules['__main__']; import scenes2, scenes3
    out = sys.argv[1]; kw = dict(a.split('=', 1) for a in sys.argv[2:] if '=' in a); pos = [a for a in sys.argv[2:] if '=' not in a]; W = int(pos[0]) if pos else 720; SMP = int(pos[1]) if len(pos) > 1 else 32; os.makedirs(out, exist_ok=True); AB = {n: (a, b) for n, a, b in SHOTS}
    if 't' in kw: job = [(f'{n}_{float(x):.2f}', n, AB[n][0] + float(x)) for n, x in (q.split(':') for q in kw['t'].split(','))]          # t= is counted from the start of the shot
    else: fr = frames_full() if 'full' in kw else frames(kw['only'].split(',') if 'only' in kw else None); fr = [f for f in fr if ('full' not in kw or 'only' not in kw or f[1] in kw['only'].split(',')) and ('rng' not in kw or int(kw['rng'].split('-')[0]) <= f[0] <= int(kw['rng'].split('-')[1]))][:: int(kw.get('step', 1))]; i, n = map(int, (pos[2] if len(pos) > 2 else '0/1').split('/')); a, b = len(fr) * i // n, len(fr) * (i + 1) // n; job = [(f'f{k:05d}', q, t) for k, q, t in fr[a:b]]
    cur = None; last = None
    for name, q, t in job:
        p = f'{out}/{name}.png'
        if os.path.exists(p) and 't' not in kw: continue
        if cur is None or cur[0] != q: cur = (q, CLS[q](W, SMP, *AB[q])); last = None
        cur[1].render(t, p, blur=SMP > 8); a, d = same(p, last)
        if d > 22 and 'step' not in kw and 't' not in kw: print('jump', name, round(d), flush=True); cur = (q, CLS[q](W, SMP, *AB[q])); cur[1].render(t, p, blur=SMP > 8); a, _ = same(p, None)
        last = a; print('done', name, flush=True)
