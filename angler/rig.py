# puts the creatures in the scene and moves them (numpy deformation of every part with one function, so nothing ever separates)
import numpy as np, bpy, os, math
import creature as c, look
from creature import C, F
from sdf import *
import hashlib
CACHE = os.environ.get('ANGCACHE', '/tmp/angcache') + '_' + hashlib.md5(open(os.path.dirname(os.path.abspath(__file__)) + '/creature.py', 'rb').read()).hexdigest()[:8]; os.makedirs(CACHE, exist_ok=True)
def cached(key, fn):
    p = f'{CACHE}/{key}.npz'
    if os.path.exists(p): z = np.load(p); return z['v'], z['f'], {k[2:]: z[k] for k in z.files if k.startswith('t_')}
    v, f, T = fn(); np.savez(p, v=v, f=f, **{'t_' + k: t for k, t in T.items()}); return v, f, T
def tooth_along(v, n=8, m=10): k = n * m + 2; i = np.arange(len(v)) % k; a = np.minimum(i // n, m - 1) / (m - 1.0); a[i == k - 2] = 0; a[i == k - 1] = 1; return a
def ring_along(v, n, m): return tooth_along(v, n, m)
def mem_along(v, m=9): return (np.arange(len(v)) % m) / (m - 1.0)
def jaw_w(p): return sstep(.02, -.10, p[:, 2] - (c.zu(p[:, 0]) + c.zl(p[:, 0])) / 2) * sstep(.20, .62, p[:, 0]) * sstep(-1.05, -.55, p[:, 2])
class Fish:
    """a set of meshes in rest pose + pose(t)"""
    def __init__(s): s.P = []; s.eyes = []
    def add(s, name, vf, mat, tags=None, **k): o = look.mesh(name, vf, mat, tags, **k); s.P.append((o, np.asarray(vf[0], F).copy())); return o
class Female(Fish):
    def __init__(s, males=(c.MAIN,), h=.009, key='f1', lure=True):
        super().__init__(); s.males = males; v, f, T = cached(f'{key}_{h}', lambda: c.build_female(h, males)); n = c.vnormals(v, f)
        s.body = s.add('body', (v, f), 'skin', T); look.split(s.body, T['pink']); U, L = c.teeth(); s.add('tu', U, 'tooth', along=tooth_along(U[0])); s.add('tl', L, 'tooth', along=tooth_along(L[0]))
        r, m = c.female_fins(); s.add('fr', r, 'ffin_ray', along=ring_along(r[0], 6, 9)); s.add('fm', m, 'ffin_mem', along=mem_along(m[0])); s.add('pore', c.pores(), 'pore'); q, b = c.barbel(); s.add('bs', q, 'barb'); s.add('bb', b, 'bead')
        L = c.lure(); s.lure = [s.add(k, L[k], mt) for k, mt in (('stalk', 'stalk'), ('cap', 'stalk'), ('bulb', 'esca'), ('fil', 'fil'), ('tips', 'tip'))]; s.glow = look.point((1.49, 0, 1.22), .10, 42.0, (.35, 1.0, .86))
        for i, m in enumerate(males): r, w = c.male_fins(m); s.add(f'mr{i}', r, 'mfin_ray', along=ring_along(r[0], 6, 9)); s.add(f'mm{i}', w, 'mfin_mem', along=mem_along(w[0]))
        s.me = []
        for sy in (-1, 1): s.eyes.append(s.eye('eyeF', C(c.EYE_F[0], sy * c.EYE_F[1], c.EYE_F[2]), c.EYE_R, (.25, sy, .18)))
        for m in males:
            for sy in (-1, 1): p = m.wor(c.EYE_M * C(1, sy * (1 - .22 * m.eye), 1)); e = s.eye('eyeM', p, c.EYE_MR * m.L * (1 - .55 * m.eye), m.R @ np.array([.15, sy, .12])); s.eyes.append(e); s.me.append(e)
    def eye(s, mat, p, r, d):
        v, f = c.ball((0, 0, 0), 1, 40, 28); o = look.mesh('eye', (v, f), mat); o.scale = (r, r, r); o['rest'] = list(map(float, p)); o['dir'] = list(map(float, d)); o['rad'] = float(r); return o
    def deform(s, p, t, jaw=0.0, wave=1.0, swing=1.0, breathe=1.0, mal=1.0, tug=0.0):
        q = p.copy(); x, y, z = p[:, 0], p[:, 1], p[:, 2]
        a = np.radians(jaw) * jaw_w(p); cx, cz = .22, .06; ca, sa = np.cos(a), np.sin(a); q[:, 0] = cx + (x - cx) * ca - (z - cz) * sa * -1 * -1; q[:, 2] = cz + (x - cx) * sa + (z - cz) * ca
        up = np.radians(-jaw * .28) * sstep(.02, .10, z - (c.zu(x) + c.zl(x)) / 2) * sstep(.10, .60, x); X, Z = q[:, 0].copy(), q[:, 2].copy(); q[:, 0] = cx + (X - cx) * np.cos(up) - (Z - cz) * np.sin(up); q[:, 2] = cz + (X - cx) * np.sin(up) + (Z - cz) * np.cos(up)
        w = sstep(-.35, -1.9, x); q[:, 1] += wave * (.30 * w ** 1.3 * np.sin(2.1 * t - 1.5 * (-x))); b = .012 * breathe * math.sin(1.7 * t); g = np.exp(-((x - .05) / .6) ** 2) * sstep(-.1, -.5, z); q[:, 1] += y * b * 1.6 * g; q[:, 2] += (z + .1) * b * g
        fl = sstep(.70, 1.05, np.abs(y)) * sstep(.10, -.4, x); q[:, 0] += wave * .10 * fl * np.sin(3.1 * t); q[:, 2] += wave * .07 * fl * np.cos(3.1 * t + .6)
        for m in s.males:            # the male sways gently, hanging from the join
            l = m.loc(p); k = sstep(.18, -.75, l[:, 0]) * (np.abs(l[:, 1]) < .36) * (np.abs(l[:, 2]) < .34) * (l[:, 0] > -1); dy = m.R[:, 1] * np.float32(.115 * m.L * mal * math.sin(2.6 * t + m.o[0] * 7)); q += k[:, None] * dy + (k ** 2)[:, None] * m.R[:, 1] * np.float32(.06 * m.L * mal * math.sin(5.3 * t + m.o[2] * 5))
            if tug: k2 = sstep(.30, -.75, l[:, 0]) * (k > 0); q += k2[:, None] * m.R[:, 2] * np.float32(.30 * m.L * tug * math.sin(13 * t)) + (k2 ** 2)[:, None] * m.R[:, 2] * np.float32(.16 * m.L * tug * math.sin(13 * t - 1.3)) + (k2 * (.4 + .6 * k))[:, None] * -m.R[:, 0] * np.float32(.14 * m.L * tug * (.6 + .4 * math.sin(7.5 * t)))          # he thrashes and pulls away, the skin holds
        return q
    def deform_lure(s, p, t, swing=1.0, dy=0.0):
        u = sstep(.95, 1.9, p[:, 2] + .55 * np.maximum(0, p[:, 0] - .93) + .8 * np.maximum(0, 1.45 - p[:, 2]) * (p[:, 0] > 1.15)); q = p.copy(); q[:, 1] += swing * u * (.09 * math.sin(1.25 * t) + dy); q[:, 0] += swing * u * .045 * math.sin(1.7 * t + 1); q[:, 2] += swing * u * .03 * math.sin(2.3 * t)
        c0 = np.array([1.49, 0, 1.25]); r = np.linalg.norm(p - c0, axis=1); k = sstep(.12, .40, r) * (p[:, 0] > 1.12) * (p[:, 2] < 1.45); q[:, 0] += k * .035 * np.sin(2.9 * t + p[:, 1] * 9); q[:, 1] += k * .035 * np.sin(2.4 * t + p[:, 0] * 8); q[:, 2] += k * .025 * np.sin(3.3 * t + p[:, 1] * 6); return q
    def pose(s, t, jaw=0.0, gaze=(0, 0), mgaze=(0, 0), wave=1.0, dy=0.0, mal=1.0, tug=0.0, world=None):
        for o, p in s.P:
            q = s.deform_lure(p, t, dy=dy) if o in s.lure else s.deform(p, t, jaw, wave, mal=mal, tug=tug); o.data.vertices.foreach_set('co', q.astype(F).ravel()); o.data.update()
        g = s.deform_lure(np.array([[1.49, 0, 1.22]], F), t, dy=dy)[0]; s.glow.location = g
        for e in s.eyes:
            p = np.array([e['rest']], F); d = np.array(e['dir']); p2 = s.deform(p, t, jaw, wave, mal=mal, tug=tug)[0]; ga = mgaze if e in s.me else gaze
            from mathutils import Vector, Matrix
            v = Vector(d).normalized(); q = v.to_track_quat('X', 'Z').to_matrix(); q = q @ Matrix.Rotation(math.radians(ga[0]), 3, 'Z') @ Matrix.Rotation(math.radians(-ga[1]), 3, 'Y'); e.location = p2; e.rotation_euler = q.to_euler()
class FreeMale(Fish):
    def __init__(s, h=.0045, mouth=1.0, scale=1.0):
        super().__init__(); s.sc = scale; v, f, T = cached(f'm_{h}_{mouth}', lambda: c.build_male(h, mouth)); s.root = bpy.data.objects.new('male', None); look.S.collection.objects.link(s.root)
        s.body = s.add('mbody', (v, f), 'skinfree', T); s.add('dn', c.denticles(None, mouth), 'tooth'); r, m = c.male_fins(); s.add('mr', r, 'mfin_ray', along=ring_along(r[0], 6, 9)); s.add('mm', m, 'mfin_mem', along=mem_along(m[0])); s.root.scale = (scale,) * 3
        for sy in (-1, 1): v, f = c.ball((0, 0, 0), 1, 40, 28); o = look.mesh('eye', (v, f), 'eyeM'); o.scale = (c.EYE_MR * 1.06,) * 3; o['rest'] = [float(c.EYE_M[0]), float(sy * c.EYE_M[1]), float(c.EYE_M[2])]; o['dir'] = [.18, float(sy), .10]; s.eyes.append(o)
        for o in [q[0] for q in s.P] + s.eyes: o.parent = s.root
    def bend(s, p, t, amp=1.0, freq=7.0, turn=0.0):
        q = p.copy(); x = p[:, 0]; w = np.clip(.30 - x, 0, 2); q[:, 1] += amp * (.018 * np.sin(freq * t) * (x > .3) * 0 + .20 * w ** 1.6 * np.sin(freq * t - 5.0 * w)) + turn * (x - .1) * np.abs(x - .1) * .8
        fl = sstep(.10, .185, np.abs(p[:, 1])); q[:, 2] += .035 * fl * np.sin(freq * .8 * t + 1); q[:, 0] += .03 * fl * np.cos(freq * .8 * t); return q
    def pose(s, t, loc=(0, 0, 0), fwd=(1, 0, 0), gaze=(0, 0), amp=1.0, freq=7.0, turn=0.0, roll=0.0):
        from mathutils import Vector, Matrix
        for o, p in s.P: o.data.vertices.foreach_set('co', s.bend(p, t, amp, freq, turn).astype(F).ravel()); o.data.update()
        R = c.frame(None, -np.asarray(fwd, float), roll=roll); s.root.location = loc; s.root.rotation_euler = Matrix(R.tolist()).to_euler()
        for e in s.eyes: p2 = s.bend(np.array([e['rest']], F), t, amp, freq, turn)[0]; e.location = p2; q = Vector(e['dir']).normalized().to_track_quat('X', 'Z').to_matrix() @ Matrix.Rotation(math.radians(gaze[0]), 3, 'Z') @ Matrix.Rotation(math.radians(-gaze[1]), 3, 'Y'); e.rotation_euler = q.to_euler()
