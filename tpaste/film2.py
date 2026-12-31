# toothpaste, action cut: the same models, ~30 camera set-ups, the camera never rests, something starts every second.
# python3 film2.py OUT WIDTH SAMPLES JOB/NJOBS "shots" [still]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film as F; from film import *; from times import CIN
def cl(x, a=0.0, b=1.0): return min(b, max(a, x))
def outq(u): return 1 - (1 - cl(u)) ** 3
def take(cuts, t, d, whip=.22, fstop=9):
    """cuts: (start, (pos, target, lens), (pos, target, lens)[, focus]).  every cut arrives with a fast swing, then keeps travelling to its end"""
    i = max(k for k, c in enumerate(cuts) if c[0] <= t + 1e-6 or k == 0); c = cuts[i]; t1 = cuts[i + 1][0] if i + 1 < len(cuts) else d; D_ = max(.1, t1 - c[0])
    def at_(x):
        u = cl((x - c[0]) / D_, 0, 1.05); g = .55 * outq(u * 1.6) + .45 * u; w = (1 - outq((x - c[0]) / whip)) * (.20 if i else 0); (p, q, l), (p2, q2, l2) = [(Vector(a), Vector(b), e) for a, b, e in c[1:3]]; P_, Q = p.lerp(p2, g), q.lerp(q2, g); r = P_ - Q; s = Vector((-r.y, r.x, 0)).normalized() * r.length * w * (1 if i % 2 else -1); return P_ + s, Q, l + (l2 - l) * g
    K = [(x, *at_(x)) for x in np.arange(max(0, t - .12), t + .13, 1 / 60)]; cam([(float(a), p, q, float(l)) for a, p, q, l in K], t, focus=c[3] if len(c) > 3 else None, fstop=fstop, blur=t - c[0] < whip * .8 and i > 0)
def bounce(t, h=16, d=.30):
    """falls from h, lands at d, two small hops"""
    if t < d: return h * (1 - (max(0, t) / d) ** 2)
    a = t - d; return 1.5 * abs(math.sin(a * 9.5)) * math.exp(-a * 6.5)
def wob(t, t0, a=7): x = t - t0; return 0 if x < 0 else a * math.exp(-x * 4.2) * math.sin(x * 19)
def post(s, M_, *more):
    """move the whole open tube (and what hangs on it) with one matrix"""
    for o in list(s.t.O.values()):
        for q in (o if isinstance(o, list) else [o]):
            if q:
                if 'y0' not in q: q['y0'] = q.location.y
                q.matrix_basis = M_ @ T4((0, q['y0'], 1.35))
class Drops:
    """little blobs of paste that fly off and land on the table"""
    def __init__(s, n, mat, seed=1, r=(.16, .42), v=(5, 13)):
        g = np.random.default_rng(seed); s.L = []
        for i in range(n):
            r_ = g.uniform(*r); a = g.uniform(0, 2 * np.pi); o = lathe('dr', [(0, -r_)] + [(r_ * math.cos(x) * (1 + .12 * math.sin(3 * x + i)), r_ * math.sin(x)) for x in np.linspace(-1.4, 1.4, 14)] + [(0, r_)], mat, 24); s.L.append((o, np.array([math.cos(a), math.sin(a) * .8 - .25, 0]) * g.uniform(*v), g.uniform(16, 34), g.uniform(0, .22), r_))
    def set(s, t, p):
        for o, v, vz, t0, r_ in s.L:
            u = t - t0; o.hide_render = u < 0
            if u < 0: continue
            z = p[2] + vz * u - 49 * u * u; tl = (vz + math.sqrt(vz * vz + 196 * max(0, p[2] - .1))) / 98; w = min(u, tl); land = u > tl; k = .35 if land else 1; e = 1 + .5 * cl(1 - u * 2) * (not land); o.matrix_world = T4((p[0] + v[0] * w, p[1] + v[1] * w, max(r_ * .3, z))) @ Matrix.Diagonal((1.5 if land else 1, 1.5 if land else 1, k * e, 1))
def pump(t, on, rate=1.25): x = (t - on) * rate; return 0 if x < 0 else .55 + .45 * abs(math.sin(math.pi * x)) if x > .5 else 2 * x
class Cut2(Cut):
    def base(s, key=.85): Cut.base(s, key); s.lift = Matrix()
@shot
class b01(F.b01):
    def build(s): F.b01.build(s); s.dr = Drops(7, 'red', 4, (.10, .24)); s.dw = Drops(7, 'white', 9, (.10, .26))
    def frame(s, t, d):
        F.b01.frame(s, t * 1.0, d); q = s.r.o.matrix_world @ Vector(s.r.P[-1]) if s.r.o else Vector((2, 0, 5)); s.dr.set(t - 1.75, (4.2, -1, 5.4)); s.dw.set(t - 1.85, (4.2, -1, 5.4))
        take([(0, (V(-13, -34, 17), V(3.5, 0, 6.6), 40), (V(-3, -30, 14), V(4.5, 0, 6.6), 44)), (.95, (V(17, -20, 8), V(1.2, 0, 4.6), 52), (V(6, -22, 13), V(2.2, 0, 5.2), 58)), (1.75, (V(-2, -46, 26), V(8.2, 0, 9.0), 40), (V(8, -44, 18), V(8.4, 0, 9.6), 44))], t, d)
@shot
class b02(F.b02):
    def build(s): F.b02.build(s); s.dw = Drops(9, 'white', 5, (.12, .34), (6, 16))
    def frame(s, t, d):
        k = rel('b02', 'אז'); u = sm(t, .55, .5); z = bounce(t, 26, .26); q = sm(t, k + .1, .8); w = Ry(wob(t, .26, 5) + wob(t, .6, 4)); s.t.shell(round((.6 * pump(t, k + .1, 1.4) if t > k else 0) * 12) / 12); s.t.fill(17.2 + .5 * q, 21.3 + 3.9 * q); M_ = T4((0, 0, z)) @ w; post(s, M_)
        s.fr.matrix_world = M_ @ T4((30 * u, -16 * u, 1.35 + 9 * math.sin(math.pi * min(1, u)))) @ Rz(180 + 150 * u) @ Rx(-25 * u); [setattr(o, 'hide_render', u > .97) for o in s.h.O.values() if o and o is not s.h.O['foil']]; s.dw.set(t - .62, (0, -2, 12))
        take([(0, (V(-26, -46, 34), V(0, 0, 13), 40), (V(-14, -50, 20), V(0, 0, 13), 44)), (.62, (V(18, -44, 9), V(0, 0, 11), 46), (V(4, -34, 13), V(0, 0, 10), 52)), (1.45, (V(-24, -32, 6), V(0, 0, 9), 48), (V(-5, -33, 22), V(0, 0, 13.5), 48)), (k, (V(9, -13, 41), V(0, 0, 25), 44), (V(-10, -24, 33), V(0, 0, 23), 52))], t, d)
@shot
class b03(F.b03):
    def build(s): F.b03.build(s); s.dw = Drops(9, 'white', 6, (.10, .28), (2, 6)); s.dr = Drops(8, 'red', 8, (.10, .26), (2, 6))
    def frame(s, t, d):
        w0 = rel('b03', 'ממלא'); k = rel('b03', 'שם') - .1; a = 16.6 * sm(t, w0 - .1, 1.6); b = sm(t, k, .75); s.t.fill(a, a + 4.9 * b if b > 0 else 0, wob=.16 + .16 * (w0 < t < k + .8) * abs(math.sin(t * 11))); z0 = bounce(t, 30, .28); M_ = T4((0, 0, z0)) @ Rz(0) @ Ry(wob(t, .28, 8) + wob(t, w0 - .1, 2.2) + wob(t, k, 2.5) + wob(t, k + .9, 3)); post(s, M_)
        z = 1.35 + a + 4.9 * b; end = sm(t, k + .85, .45); come = sm(t, w0 - .5, .38); s.nz.matrix_world = T4((0, .55, z + 1.7 + 30 * end + 34 * (1 - come))) @ Rz(t * 220); on = t > w0 - .12 and end < .03
        for m, o in s.jet.items(): o.location = (0, .55, z - .1); o.hide_render = not (on and (m == 'red') == (t > k))
        s.dw.set(t - w0, (0, .4, 5)); s.dr.set(t - k - .1, (0, .4, 21))
        take([(0, (V(24, -48, 40), V(0, 0, 15), 40), (V(8, -56, 20), V(0, 0, 15), 40)), (w0 - .35, (V(-15, -20, 52), V(0, 0, 14), 40), (V(-5, -27, 40), V(0, 0, 9), 44)), (w0 + .55, (V(16, -23, 8), V(0, 0, 6), 50), (V(-5, -26, 20), V(0, 0, 15.5), 50)), (k - .35, (V(-18, -30, 32), V(0, 0, 19), 48), (V(2, -25, 27), V(0, 0, 20.5), 54)), (k + .85, (V(3, -40, 26), V(0, 0, 19), 50), (V(16, -46, 34), V(0, 0, 18), 44))], t, d)
@shot
class b04(F.b04):
    def build(s): F.b04.build(s); s.dr = Drops(16, 'red', 3, (.12, .36)); s.dw = Drops(9, 'white', 12, (.12, .30))
    def frame(s, t, d):
        k = rel('b04', 'לוחץ') - .1; k2 = rel('b04', 'ואחריה'); p = pump(t, k, 1.3); u = cl((t - k - .1) / (d - k - .1)); L = 27 * (.55 * outq(u * 1.4) + .45 * u) + .9 * math.sin(t * 8) * (u > 0); s.t.shell(round(p * 20) / 20); zr = 16.6 + min(1, u * 4) * 8.2; s.t.fill(zr, 24.9 if zr < 24.7 else 0); M_ = Ry(1.6 * math.sin(t * 8.2) * (t > k)); s.r.mode = 13.8; s.r.set(L, M_ @ T4((0, 0, 1.35))); post(s, M_); s.squeeze(p, sm(t, .0, .3), 9.8); s.dr.set(t - k - .12, (0, -.6, 27)); s.dw.set(t - k2, (2.5, -1, 31))
        q = s.r.P[min(len(s.r.P) - 1, int(np.searchsorted(s.r.d, max(.1, L))))]; T_ = V(q[0], q[1], q[2] + 1.35)
        take([(0, (V(-30, -48, 14), V(0, 0, 13), 40), (V(-10, -56, 22), V(0, 0, 15), 42)), (k - .12, (V(12, -22, 21), V(0, 0, 25.5), 46), (V(-7, -27, 32), V(1, 0, 28), 48)), (k + .95, (V(26, -30, 40), V(3, 0, 26), 46), (V(8, -34, 26), V(3, 0, 25), 48)), (k2, (V(-14, -36, 34), V(2, 0, 25), 46), (V(5, -58, 26), V(2, 0, 17), 42))], t, d)
@shot
class b05(F.b05):
    def build(s): F.b05.build(s); s.dr = Drops(12, 'red', 21, (.12, .32), (4, 10)); s.dw = Drops(6, 'white', 22, (.12, .28), (3, 8))
    def frame(s, t, d):
        m = rel('b05', 'מכניס'); a = 14 * (1 - outq((t - .0) / .45)); u = .42 * sm(t, m - .1, .30) + .30 * sm(t, m + .55, .28) + .28 * sm(t, m + 1.2, .30); dz = 12.5 * (1 - u) + a; s.t.fill(16.6, 21.5 + 2.95 * sm(7.2 - dz, 0, 7.2), dz < 7.2, wob=.16 + .2 * abs(math.sin(t * 12)) * (.02 < u < .99)); s.t.pipe(dz, core=None); M_ = Ry(sum(wob(t, m + x, 3.5) for x in (.15, .8, 1.45))); post(s, M_); s.dr.set(t - m - .75, (0, -.5, 26.5)); s.dw.set(t - m - 1.45, (0, -.5, 26.5))
        take([(0, (V(20, -40, 52), V(0, 0, 30), 44), (V(6, -46, 40), V(0, 0, 27), 44)), (m - .1, (V(-13, -16, 47), V(0, 0, 25), 42), (V(-4, -24, 36), V(0, 0, 23), 46)), (m + .5, (V(16, -24, 13), V(0, 0, 18), 50), (V(3, -27, 21), V(0, 0, 18.5), 54)), (m + 1.35, (V(-16, -30, 9), V(0, 0, 15), 48), (V(-2, -42, 22), V(0, 0, 17.5), 50))], t, d)
@shot
class b06(F.b06):
    def build(s): F.b06.build(s); s.dw = Drops(14, 'white', 31, (.12, .34))
    def frame(s, t, d):
        k = rel('b06', 'אבל'); k2 = rel('b06', 'תקועה'); p = pump(t, .1, 1.35); u = cl((t - .15) / (d - .15)); s.t.shell(round(p * 20) / 20); s.t.fill(16.6, ZT - .55, True, wob=.16 + .22 * abs(math.sin(t * 10))); s.t.pipe(0, core=min(ZT, 14.5 + 82 * u)); L = max(0, 27 * outq((u - .14) / .8)) + .7 * math.sin(t * 8.5) * (u > .25); M_ = Ry(1.6 * math.sin(t * 8.5) + wob(t, k2, 4)); s.r.set(L, M_ @ T4((0, 0, 1.35))); post(s, M_); s.squeeze(p, sm(t, -.1, .3), 9.8); s.dw.set(t - .55, (0, -.6, 27))
        take([(0, (V(-24, -44, 12), V(0, 0, 14), 44), (V(-6, -40, 20), V(0, 0, 18), 46)), (.55, (V(17, -30, 40), V(2, 0, 26), 40), (V(-8, -40, 27), V(2.2, 0, 26), 42)), (k, (V(-15, -20, 16), V(-1.5, 0, 20), 54), (V(4, -21, 22), V(0, 0, 20.4), 54)), (k2, (V(15, -22, 30), V(1.6, 0, 21), 48), (V(-5, -46, 26), V(2.2, 0, 21), 46))], t, d)
@shot
class b07(F.b07):
    def frame(s, t, d):
        n = 6; T_ = d / n; ph = min(n - 1, int(t / T_)); u = (t - ph * T_) / T_; H_ = [(-i) % 6 for i in range(n)]; done = {H_[i] for i in range(n) if i < ph or (i == ph and u >= .45)}; s.t.pipe(0, True, plug=[i for i in range(6) if i not in done]); spin = 60 * (ph + (sm(u, .72, .28)))
        a0 = -90 - HOLES[H_[0]]; [setattr(o, 'matrix_world', T4((0, 0, -13.48)) @ Rz(a0 + spin)) for o in s.t.O['pipe']]
        k = math.sin(math.pi * cl((u - .08) / .72)) ** .7; z = ZH - 13.48; ax = Vector((.62, -.70, .36)).normalized(); tip = Vector((0, -PO, z)) + ax * (3.6 * (1 - k) - .5 * k); q = ax.to_track_quat('Z', 'Y').to_matrix().to_4x4(); s.aw.matrix_world = T4(tip) @ q @ Rz(70 * k); g = T4(tip) @ q @ Vector((0, 0, 6.6)); s.h.pose(g, tuple(-ax), (.2, .1, .97)); big(s.h, g, 1.15)
        take([(0, (V(-22, -28, 20), V(1.5, 0, 7), 42), (V(-9, -26, 12), V(1.2, 0, 8), 50)), (d * .33, (V(-9, -9, 15), V(0, -.8, 9.6), 48), (V(-7, -13, 8), V(0, -.8, 9.6), 54)), (d * .66, (V(-15, -13, 24), V(.4, 0, 8), 46), (V(-10, -25, 14), V(.6, 0, 7.6), 50))], t, d, fstop=11)
@shot
class b08(F.b08):
    def build(s): F.b08.build(s); s.dr = Drops(10, 'red', 41, (.10, .28)); s.dw = Drops(10, 'white', 42, (.10, .28))
    def frame(s, t, d):
        l0, k1, k2 = rel('b08', 'לוחץ'), rel('b08', 'דוחפת'), rel('b08', 'והיא'); p = pump(t, l0 - .15, 1.3); s.t.shell(round(p * 20) / 20); k = cl((t - k2 + .05) / .7); s.t.fill(16.6 + .8 * sm(t, k1, 1.4), ZT - .55, True, wob=.16 + .24 * abs(math.sin(t * 10))); s.t.pipe(0, True, core=min(ZT, 20 + 6 * sm(t, l0 - .1, 1.2))); s.t.streams(k); M_ = Ry(1.5 * math.sin(t * 8.2) * (t > l0)); s.r.set(max(0, (k - .8) * 40) if k < 1 else 8 + 15 * (t - k2 - .65), M_ @ T4((0, 0, 1.35))); post(s, M_); s.squeeze(p, sm(t, -.1, .3), 9.8); s.dr.set(t - k2 - .75, (0, -.6, 27)); s.dw.set(t - k2 - .7, (0, -.6, 27))
        take([(0, (V(28, -44, 24), V(0, 0, 14), 42), (V(8, -44, 16), V(0, 0, 14), 44)), (k1 - .15, (V(-15, -22, 10), V(0, 0, 17), 50), (V(-4, -24, 19), V(0, 0, 19), 52)), (k2 - .25, (V(9, -12, 27), V(.8, 0, 24.2), 52), (V(-3.5, -15.5, 24.5), V(0, 0, 24.2), 54)), (k2 + .95, (V(-18, -24, 40), V(1, 0, 27), 48), (V(3, -36, 28), V(1.5, 0, 26), 48))], t, d, fstop=11)
@shot
class b09(F.b09):
    def build(s):
        F.b09.build(s); a = np.linspace(0, 1, 90); s.r = Rope(np.c_[2.3 * np.sin(a * 5.5) * sst(a, .06, .75), -1.2 * (1 - np.cos(a * 5.5)) * sst(a, .06, .75), ZT - .5 + 15 * a], PI_ + .12); s.dr = Drops(8, 'red', 51, (.08, .2), (3, 8))
    def frame(s, t, d):
        s.r.set(1.0 + (s.r.L - 1.5) * (.5 * outq(t / d * 1.4) + .5 * t / d)); s.dr.set(t - .15, (0, -.6, ZT + .4))
        take([(0, (V(8, -12, 40), V(0, 0, 26), 46), (V(-9, -13, 36), V(0, 0, 27.5), 46)), (d * .5, (V(-17, -20, 24), V(0, 0, 31), 40), (V(8, -26, 30), V(0, 0, 32), 42))], t, d)
@shot
class b10(F.b10):
    def frame(s, t, d):
        u = 1 - outq(t / .32); h = .6 * abs(math.sin((t - .32) * 11)) * math.exp(-(t - .32) * 6) if t > .32 else 0; s.e.matrix_world = T4((-10 * u, 30 * u, 14 * u + h)) @ Rz(5 - 55 * u + wob(t, .32, 3)); r = outq((t - .25) / 1.0); s.te.matrix_world = T4((34 - 15 * r, 14 - 6 * r, 4.4)) @ Rz(100) @ Ry(90) @ Rz(240 * (1 - r))
        take([(0, (V(-22, -36, 34), V(0, 0, 0), 42), (V(-6, -28, 40), V(0, 0, 0), 42)), (d * .30, (V(12, -12, 24), V(4.2, 9.5, 0), 44), (V(-2, -4, 22), V(-.5, 10.0, 0), 44)), (d * .60, (V(-16, -20, 16), V(-4.5, 1.5, 0), 46), (V(-2, -14, 24), V(-4.0, .5, 0), 46)), (d * .82, (V(18, -26, 26), V(3, -2, 0), 44), (V(4, -24, 38), V(1, -1.5, 0), 44))], t, d, fstop=13)
@shot
class b11(F.b11):
    """brushing strokes, then close along the stripes, a look into the opening with its six holes, back to the first picture"""
    def build(s): F.b11.build(s); s.dr = Drops(9, 'red', 61, (.08, .22), (4, 11)); s.dw = Drops(12, 'white', 62, (.08, .26), (4, 11)); s.R0 = s.b.e.matrix_world.copy()
    def frame(s, t, d):
        c0, k = rel('b11', 'תספור'), rel('b11', 'ותדע'); B_ = CIN - next(q[1] for q in TIMES if q[0] == 'b11'); st = 5.0 * math.sin(t * 11.5) * sm(t, .1, .25) * (1 - sm(t, c0 - .35, .3)); M_ = T4((st, 0, .35 * abs(math.cos(t * 11.5)) * (abs(st) > .1) + 0)); F.b01.frame(s, 2.3, 2.45); s.r.set(s.r.L, M_ @ Rz(-14)); s.b.e.matrix_world = M_ @ Rz(-14); s.dr.set(t - .35, (3, -1, 5)); s.dw.set(t - .3, (2, -1, 5))
        u = 1 - outq((t - B_ - .15) / .9) if t > B_ else 1; s.e.matrix_world = T4((34 * u, 16 * u, 22 * u)) @ s.e.matrix_world.copy() @ Rz(180 * u); p = s.e.matrix_world @ Vector((4.3, -.6, 10.5)); s.f[0].put(p); big(s.f[0], p, 1.1); [setattr(o, 'hide_render', u > .985) for o in s.f[0].kids]
        take([(0, (V(-24, -26, 12), V(0, 0, 4.5), 42), (V(-6, -32, 20), V(0, 0, 4.5), 44)), (c0 * .55, (V(18, -18, 6), V(0, 0, 4.4), 48), (V(8, -20, 12), V(0, 0, 4.6), 50)), (c0, (V(-11, -11, 9), V(-1.6, 0, 5.2), 52), (V(8, -13, 11), V(1.8, 0, 5.2), 52)), (k, (V(3, -7, 24), V(.2, 0, 5), 46), (V(-9, -17, 14), V(.2, 0, 5), 50)), (k + 1.1, (V(16, -26, 9), V(.4, 0, 5), 46), (V(-6, -26, 16), V(.8, 0, 5.2), 48)), (B_, (V(-20, -44, 30), V(6.5, 0, 9), 42), (V(-13, -34, 17), V(3.5, 0, 6.6), 40))], t, d)
if __name__ == '__main__': PZ.main()
