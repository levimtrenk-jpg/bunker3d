# where do the toothpaste stripes come from. every shot on our table.  python3 film.py OUT WIDTH SAMPLES JOB/NJOBS "shots" [still]
import sys, os; D2 = os.path.dirname(os.path.abspath(__file__)); R2 = os.path.dirname(D2); sys.path[:0] = [D2]
import times; sys.path.insert(1, R2 + '/pizza'); import scenes as PZ; from scenes import *; from times import S as TIMES, rel
REG = PZ.REG; REG.clear(); PZ.TIMES = TIMES; shot = PZ.shot
def Ry(a): return Matrix.Rotation(math.radians(a), 4, 'Y')
def big(h, p, k): p = Vector(p); h.root.matrix_world = T4(p) @ Matrix.Scale(k, 4) @ T4(-p) @ h.root.matrix_world
def stl(name, col, rough, br):
    m, n = new(name); v = n.attr('rest', True); l = n.noise(n.sc(v, br), 1.0, 4, .7); s1 = look.scratches(n, v, .45, .7); c = n.mix(n.m('MULTIPLY', n.ramp(l, .3, .7), .30), col, tuple(x * .62 for x in col)); c = n.mix(n.m('MULTIPLY', s1, .5), c, tuple(min(1, x * 1.5) for x in col))
    b = n('ShaderNodeBsdfPrincipled', i={'Metallic': 1.0}); n.link(c, b.inputs['Base Color']); n.link(n.m('ADD', rough, n.m('MULTIPLY', n.ramp(l, .3, .7), .12)), b.inputs['Roughness']); bp = n('ShaderNodeBump', i={'Strength': .35, 'Distance': .012}); n.link(l, bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); out(n, b.outputs[0])
def pst(name, col, rough=.25, sss=.5, bump=.42):
    """paste: soft, a little wet, fine smears and tiny air pits"""
    m, n = new(name); v = n.attr('rest', True); a = n.noise(v, .9, 4, .6, .6); pit = n.ramp(n.noise(v, 7.0, 2, .5), .68, .74); c = n.mix(n.m('MULTIPLY', n.ramp(a, .35, .65), .35), col, tuple(x * .80 for x in col)); c = n.mix(n.m('MULTIPLY', pit, .5), c, tuple(x * .55 for x in col)); shader(name, c, n.m('ADD', rough, n.m('MULTIPLY', a, .16)), n.m('SUBTRACT', n.m('ADD', a, n.m('MULTIPLY', n.noise(v, 3.2, 4, .6), .45)), n.m('MULTIPLY', pit, .5)), bump, .10, sss, .35, .45, .15)
def mats():
    look.plastic('tubeb', (.012, .070, .36), (.006, .038, .22), (.12, .26, .62), .44, 30, .5, False, 2.4, .42, .5, var=.35); look.plastic('tubecut', (.10, .28, .66), (.06, .20, .52), (.22, .42, .80), .60, 40, 1.0, False, 1.5, .3, .4); look.plastic('neck', (.10, .30, .66), (.06, .21, .52), (.24, .46, .82), .5, 40, .7, False, 1.6, .35, .4); look.plastic('pipe', (.88, .50, .012), (.66, .33, .006), (.96, .72, .16), .46, 40, .6, False, 1.2, .4, .4, var=.35)
    look.plastic('brushb', (.62, .035, .022), (.42, .018, .012), (.86, .24, .18), .42, 40, .6, False, 2, .42, .5); look.plastic('brist', (.70, .72, .72), (.52, .55, .56), (.86, .88, .88), .6, 60, .3, False, .6, .35, .1); look.plastic('bristb', (.03, .16, .52), (.02, .09, .36), (.16, .34, .7), .6, 60, .3, False, .6, .35, .1)
    m, n = new('crimp'); v = n.attr('rest', True); x = n('ShaderNodeSeparateXYZ'); n.link(v, x.inputs[0]); rib = n.m('SINE', n.m('MULTIPLY', x.outputs[0], 13.0)); shader('crimp', n.mix(n.m('MULTIPLY', n.noise(v, .7, 3, .6), .5), (.014, .080, .40), (.008, .045, .26)), .48, rib, .6, .05)
    pst('white', (.86, .87, .86)); pst('red', (.62, .026, .020), .22, .35, .40); stl('foil', (.62, .63, .64), .34, (1, 1, 30)); stl('st', (.52, .51, .49), .36, (30, 30, 1)); look.plastic('woodh', (.36, .17, .055), (.20, .09, .028), (.55, .32, .13), .55, 30, 1.3, False, 1.4, .3, .4, var=.6)
# ---------- the tube: standing, crimp at z=0, opening at z=ZT. cut open: only the back half (y > 0)
R0_, ZB, ZS_, ZN, ZT, WL = 4.6, 17.5, 20.2, 21.0, 25.0, .24          # radius, end of the body, end of the shoulder, neck, opening, wall
RN, PI_, PO = 1.75, 1.12, 1.36          # neck inside, pipe inside and outside
ZH, HH, HW = 23.35, .40, 13.0          # holes: height, half height, half width in degrees
HOLES = (0, 60, 120, 180, 240, 300)
def flat(press=0.0):
    def fn(r, t, z):
        k = float(sst(z, .0, 15.0)); ax = (1.50 * (1 - k) + k) * (1 - .30 * press * math.exp(-((z - 8.5) / 3.4) ** 2)); ay = .055 * (1 - k) + k; a = math.radians(t); return r / math.sqrt((math.cos(a) / ax) ** 2 + (math.sin(a) / ay) ** 2)
    return fn
def screw(r, t, z):
    """one continuous thread that climbs round the neck, fading in and out at its ends"""
    if r < RN + .40 or not ZN + .3 < z < ZT - .25: return r
    u = (z / .92 - t / 360) % 1; tri = max(0, 1 - abs(u - .5) / .30); return r + .26 * min(1, tri * 1.5) * float(sst(z, ZN + .3, ZN + .8) * (1 - sst(z, ZT - .75, ZT - .25)))
def slot(r, t, z):
    """the pipe of the patent: long grooves outside, each one ends in a hole near the opening"""
    if r < PO - .05 or z > ZH + HH + .05 or z < 17.4: return r
    d = min(abs((t - h + 180) % 360 - 180) for h in HOLES); return r - .15 * float(1 - sst(d, HW * .7, HW)) * float(sst(z, 17.4, 17.9))
def inner(z):
    """inside radius of the tube at height z"""
    return float(np.interp(z, [0, .6, ZB, ZS_, ZN, ZT], [R0_ - WL, R0_ - WL, R0_ - WL, RN + .55, RN, RN]))
def zs_(a, b, n=40): return list(np.linspace(a, b, n))
class Tube:
    def __init__(s, half=True):
        s.half = half; s.a = (0, 180) if half else (0, 360); s.O = {}; s.press = None; s.shell(0)
    def put(s, k, o):
        if k in s.O and s.O[k]:
            for q in (s.O[k] if isinstance(s.O[k], list) else [s.O[k]]): me = q.data; D.objects.remove(q); D.meshes.remove(me)
        s.O[k] = o
    def lat(s, name, prof, mat, cut=None, fn=None, n=120): return lathe(name, prof, mat, n if s.half else 200, *s.a, fn=fn, cutmat=cut)
    def shell(s, p):
        if s.press == p: return
        s.press = p; Z = zs_(0, ZB, 60); s.put('body', s.lat('body', [(R0_, z) for z in Z] + [(R0_ - WL, z) for z in Z[::-1]], 'tubeb', 'tubecut', flat(p))); s.put('foil', s.lat('foil', [(R0_ - WL * .5, z) for z in Z if z > 5] + [(R0_ - WL * .72, z) for z in Z[::-1] if z > 5], 'foil', 'foil', flat(p))); [setattr(o.location, 'y', -.012) for o in [s.O['foil']] if s.half]
        if 'neck' not in s.O:
            th = [(RN + .56, z) for z in np.linspace(ZN + .2, ZT - .12, 70)]; s.put('neck', s.lat('neck', [(R0_ + .02, ZB), (R0_ - .3, ZB + .7), (RN + 1.1, ZS_ + .2), (RN + .62, ZN)] + th + [(RN + .5, ZT), (RN, ZT), (RN, ZN), (RN + .55, ZS_ - .1), (R0_ - WL, ZB)], 'neck', 'neck', screw, 200)); s.put('crimp', fix(mesh('cr', *(lambda q: q)(boxv((-R0_ * 1.5 - .1, -.07 if s.half else -.3, -1.3), (R0_ * 1.5 + .1, .3, .75))), 'crimp')))
    def fill(s, zr, z1, pipe=False, zp=13.5, wob=.16):
        """white up to zr, red from zr to z1 (z1 <= ZN + 1). with a pipe the red is a ring round it"""
        f = flat(s.press); r0 = PO if pipe else 0; Z = zs_(.05, max(.1, zr), 60); up = lambda r: wob * math.sin(r * 2.1 + 1) + .5 * wob * math.sin(r * 4.3)
        T_ = [(r, zr + up(r)) for r in np.linspace(inner(zr), 0, 26)]; s.put('w', s.lat('w', [(0, .05)] + [(inner(z) - .01, z) for z in Z] + T_[1:], 'white', None, f) if zr > .3 else None)
        if z1 > zr + .1: Z = zs_(zr, z1, 50); s.put('r', s.lat('r', [(r, zr + up(r) + .01) for r in np.linspace(r0, inner(zr) - .01, 26)] + [(inner(z) - .01, z) for z in Z[1:]] + [(r, z1 + .5 * up(r)) for r in np.linspace(inner(z1), r0, 12)[1:]], 'red', None, f))
        else: s.put('r', None)
    def pipe(s, dz=0.0, holes=False, zp=13.5, core=None, plug=()):
        """the pipe hangs from its collar at the opening. core = height of the white paste inside it"""
        a0, a1 = s.a; g = lambda n_, pr, x0, x1: lathe(n_, [(r, z + dz) for r, z in pr], 'pipe', max(6, int(abs(x1 - x0))), x0, x1, fn=lambda r, t, z: slot(r, t, z - dz)); P_ = [g('p', [(PI_, zp)] + [(PO, z) for z in zs_(zp, ZH - HH, 60)] + [(PI_, ZH - HH)], a0, a1), g('p', [(PI_, ZH + HH), (PO, ZH + HH), (PO, ZT - .5), (RN - .02, ZT - .5), (RN - .02, ZT - .02), (PI_, ZT - .02)], a0, a1)]
        if holes: e = [h for h in HOLES if a0 <= h <= a1]; E = [(h - HW, h + HW) for h in e]; cur = a0; seg = []; [seg.append((cur, x)) or 0 for x in ()]
        if holes:
            for x, y in E:
                if x > cur: seg.append((cur, x))
                cur = max(cur, y)
            if cur < a1 and not (not s.half and E[0][0] < 0): seg.append((cur, a1))
            if not s.half: seg = [(E[i][1], E[(i + 1) % len(E)][0] + (360 if i == len(E) - 1 else 0)) for i in range(len(E))]
            P_ += [g('p', [(PI_, ZH - HH), (PO, ZH - HH), (PO, ZH + HH), (PI_, ZH + HH)], x, y) for x, y in seg]
            P_ += [g('p', [(PI_, ZH - HH), (PO, ZH - HH), (PO, ZH + HH), (PI_, ZH + HH)], HOLES[i] - HW, HOLES[i] + HW) for i in plug]
        else: P_.append(g('p', [(PI_, ZH - HH), (PO, ZH - HH), (PO, ZH + HH), (PI_, ZH + HH)], a0, a1))
        s.put('pipe', P_); [setattr(o.location, 'y', -.035 if s.half else 0) for o in P_]; s.put('core', s.lat('core', [(0, zp - .4 + dz)] + [(PI_ - .01, z + dz) for z in zs_(zp - .2, core, 24)] + [(r, core + dz + .3 * (1 - (r / PI_) ** 2)) for r in np.linspace(PI_ - .1, 0, 9)], 'white') if core and core > zp else None)
        if s.O.get('core'): s.O['core'].location.y = -.02 if s.half else 0
    def streams(s, k):
        """red goes through the holes and climbs as stripes. k 0..1"""
        L = []
        if k > .02:
            for h in [h for h in HOLES if s.a[0] <= h <= s.a[1]]:
                top = ZH - HH * .8 + (ZT - ZH + HH) * min(1, max(.3, k)); lo, hi = max(s.a[0], h - HW * .92), min(s.a[1], h + HW * .92); dep = .34 * min(1, k * 3)
                L.append(lathe('sr', [(PI_ - dep, ZH - HH * .7), (PO + .15, ZH - HH * .85), (PO + .15, ZH + HH * .85), (PI_ - .005, ZH + HH), (PI_ - .005, top), (PI_ - dep * .5, top + .12), (PI_ - dep, top - .2)], 'red', 10, lo, hi))
        s.put('sr', L or None); [setattr(o.location, 'y', -.045 if s.half else 0) for o in L]
def boxv(a, b):
    (x0, y0, z0), (x1, y1, z1) = a, b; return np.array([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]), [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
# ---------- the paste that has come out
class Rope:
    """a rope of paste along a path. mode 'stripes' or a list of (length, material) counted from the tip"""
    def __init__(s, P, r, mode='stripes', k=96): s.P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.P, axis=0), axis=1))]; s.d = d; s.L = d[-1]; s.r = r; s.mode = mode; s.k = k; s.o = None
    def set(s, L, M_=None):
        if s.o: me = s.o.data; D.objects.remove(s.o); D.meshes.remove(me); s.o = None
        if L < .15: return
        L = min(L, s.L); n = max(12, int(L / .13)); q = np.linspace(0, L, n); P = np.stack([np.interp(q, s.d, s.P[:, i]) for i in range(3)], 1); tip = np.clip((L - q) / (s.r * 1.1), 0, 1); rr = s.r * np.sqrt(np.clip(1 - (1 - tip) ** 2, .0004, 1)) * (1 + .035 * np.sin(q * 2.3) + .02 * np.sin(q * 5.1 + 1))
        v, f = tubev(P, rr, s.k); a = np.arange(len(f) - 2) % s.k
        if s.mode == 'stripes': c = ((a / s.k * 6) % 1 < .30).astype(int); ang = np.tile(np.linspace(0, 2 * np.pi, s.k, endpoint=False), n); ax = np.repeat(P, s.k, 0); v = ax + (v - ax) * (1 - .035 * np.cos(ang * 6))[:, None]
        else: fromtip = L - np.repeat(q[:-1], s.k); c = np.where(fromtip < s.mode, 1, 0)
        s.o = two('rope', v, f, ['white', 'red'], np.r_[c, 0, c[-1]], rest=v); s.o.matrix_world = M_ or Matrix()
def fall(x=1.0, h=3.6, w=5.2, z0=ZT, down=22.0):
    """out of the opening, over to the side, down"""
    a = np.linspace(0, np.pi, 50); return np.r_[np.c_[np.zeros(8), np.zeros(8), np.linspace(z0 - .4, z0 + h - .3, 8)], np.c_[x * (w / 2) * (1 - np.cos(a)), -.8 * np.sin(a / 2), z0 + h + w / 2 * np.sin(a)][1:], np.c_[np.full(20, x * w) + x * np.linspace(0, .6, 20) ** 2, np.full(20, -.8), np.linspace(z0 + h, z0 + h - down, 20)][1:]]
class Brush:
    """toothbrush, head at the origin, bristles up, handle to -x"""
    def __init__(s, seed=3):
        X = np.r_[np.linspace(-34, -7, 60), np.linspace(-6.6, 5.4, 50)]; w = np.interp(X, [-34, -30, -16, -8, -4.6, -3.2, 4.0, 5.4], [1.3, 1.9, 1.6, .95, 1.0, 1.9, 1.9, .5]) * np.sqrt(np.clip(1 - np.clip((-32.5 - X) / 1.5, 0, 1) ** 2, .02, 1)); zc = np.interp(X, [-34, -20, -8, -4, 5.4], [1.5, 2.4, 1.2, .8, .8]); h = np.interp(X, [-34, -20, -8, -4, 5.4], [1.0, 1.3, .8, .75, .7]); k = 40; a = np.linspace(0, 2 * np.pi, k, endpoint=False); cx = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .7; cz = np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .7
        v = np.concatenate([np.c_[np.full(k, x), cx * w_, z + cz * h_] for x, w_, z, h_ in zip(X, w, zc, h)]); F = grid_faces(len(X), k, wrap=True) + [tuple(range(k)), tuple((len(X) - 1) * k + j for j in range(k))[::-1]]; O = [fix(mesh('brush', v, F, 'brushb', rest=v))]; g = np.random.default_rng(seed); W_, B_ = [], []
        for ix in range(9):
            for iy in range(4):
                c = np.array((-2.6 + ix * .78, -1.25 + iy * .83, 1.45))
                for _ in range(26): p = c + (g.normal() * .13, g.normal() * .13, 0); e = p + (g.normal() * .10, g.normal() * .10, 2.5 + .15 * math.sin(ix * 1.6) + g.uniform(-.05, .05)); (B_ if ix in (3, 4, 5) else W_).append(tubev([p, (p + e) / 2 + g.normal(size=3) * .02, e], .035, 5))
        for q, m in ((W_, 'brist'), (B_, 'bristb')): v, f = merge_(q); O.append(mesh('br', v, f, m, rest=v))
        s.e = empty('brush', O)
def dab(L=6.4, z=4.15, x0=-2.7):
    u = np.linspace(0, 1, 70); return np.c_[x0 + L * u, .22 * np.sin(u * 9), z + .55 * np.sin(np.pi * np.clip(u * 1.02, 0, 1)) ** .4 + .30 * np.sin(u * 15)]
def label(mat):
    """the channel name printed on the front of the tube, reading from the cap to the crimp"""
    f = flat(0); A_, Z_ = np.meshgrid(np.linspace(252, 288, 40), np.linspace(6.2, 16.6, 70)); v = np.array([(f(R0_ + .02, a, z) * math.cos(math.radians(a)), f(R0_ + .02, a, z) * math.sin(math.radians(a)), z) for a, z in zip(A_.ravel(), Z_.ravel())]); o = mesh('lab', v, grid_faces(70, 40), mat, rest=v); q = o.data.attributes.new('uv', 'FLOAT_VECTOR', 'POINT'); q.data.foreach_set('vector', np.c_[1 - (Z_.ravel() - 6.2) / 10.4, (A_.ravel() - 252) / 36, 0 * A_.ravel()].astype(np.float32).ravel()); return o
class Bench(Desk):
    def lay(s, key=.9, rim=1.0, c=(0, 0, 12), k=1.9): s.set(key=key, rim=rim, c=c, k=k); mats(); [setattr(o, 'hide_render', True) for o in ()]
    def fingers(s):
        s.f = []
        for sg in (1, -1):
            h = Point((-sg * .86, .30, -.30), (0, -.45, .89), (-sg, 0, 0), side='r' if sg > 0 else 'l', curl=dict(index=(10, 16, 10))); s.f.append(h)
            for o in h.kids: o.name = 'h1_' + o.name + '_'
    def squeeze(s, p, come=1.0, z=8.5):
        for h, sg in zip(s.f, (1, -1)): q = Vector((sg * (R0_ * (1.10 - .30 * p) + .05 + 11 * (1 - come)), 1.2, z)); h.put(q); big(h, q, 1.15)
@shot
class b01(Bench):
    """hook: striped paste rolls out of the tube on to the brush"""
    def build(s):
        s.lay(key=.95, rim=1.2, c=(0, 0, 5), k=1.6); s.b = Brush(); s.b.e.matrix_world = Rz(-14); s.r = Rope(dab(), 1.22); s.t = Tube(False); s.t.shell(.0); s.f = [Point((-.62, -.30, -.72), (-.45, -.45, .77), (0, 0, -1), curl=dict(index=(12, 18, 12)))]; look.area((18, -24, 20), (0, 0, 5), 8, 1500, WARM)
        printmat('pr_t', pil_img('tn', 1500, 300, lambda d, w, h: d.text((w / 2, h / 2), 'the.dan.studio', font=font(190), fill=(255, 255, 255, 255), anchor='mm')), (.86, .84, .78)); s.e = empty('t', [s.t.O[k] for k in ('body', 'foil', 'neck', 'crimp')] + [label('pr_t')])
    def frame(s, t, d):
        u = min(1, (t + .55) / (d + .3)); L = s.r.L * u; s.r.set(L, Rz(-14)); q = np.array([np.interp(L, s.r.d, s.r.P[:, i]) for i in range(3)]); tip = Rz(-14) @ Vector(q); M_ = T4(tip + Vector((.7, .3, 1.1))) @ Rz(-14) @ Ry(-128) @ Rx(0) @ T4((0, 0, -ZT)); s.e.matrix_world = M_; p = M_ @ Vector((4.3, -.6, 10.5)); s.f[0].put(p); big(s.f[0], p, 1.1)
        cam([(0, V(-6, -58, 26), V(8.6, 0, 9.5), 38), (d, V(-1, -52, 23), V(8.2, 0, 9), 41)], t, fstop=8)
@shot
class b02(Bench):
    """the front half of the tube slides away: inside it is plain white"""
    def build(s): s.lay(key=.85, rim=1.2); s.t = Tube(True); s.t.fill(17.2, 21.5); s.h = Tube(True); [setattr(s.h.O['foil'], 'hide_render', True)]; s.fr = empty('fr', [s.h.O[k] for k in ('body', 'foil', 'neck', 'crimp')]); look.area((16, -34, 22), (0, 0, 10), 9, 1500, WARM)
    def frame(s, t, d):
        u = sm(t, .05, 1.0); s.fr.matrix_world = T4((15 * u, -7 * u, 1.35)) @ Rz(180 + 38 * u); [setattr(o.location, 'z', 1.35) for k in ('body', 'foil', 'neck', 'crimp', 'w', 'r') for o in [s.t.O[k]] if o]
        k = rel('b02', 'אז'); q = sm(t, k + .1, 1.1); s.t.shell(round(q * 12) / 20); s.t.fill(17.2 + .5 * q, 21.3 + 3.9 * q); [setattr(o.location, 'z', 1.35) for x in ('body', 'foil', 'w', 'r') for o in [s.t.O[x]] if o]
        cam([(0, V(4, -52, 13), V(0, 0, 6.6), 66), (1.0, V(2, -46, 11), V(0, 0, 6.0), 70), (k - .1, V(-2, -42, 11), V(0, 0, 6.4), 72), (k + 1.0, V(-3, -46, 25), V(0, 0, 20.5), 62), (d, V(-2, -43, 26), V(0, 0, 21.5), 66)], t, fstop=9)
class Cut(Bench):
    """the open tube on a small stand; every paste object is lifted with it"""
    def base(s, key=.85): s.lay(key=key, rim=1.2); s.t = Tube(True); look.area((17, -34, 26), (0, 0, 14), 9, 1700, WARM); look.area((-16, -26, 32), (0, 0, 20), 6, 700, (1, .9, .8))
    def up(s, *extra):
        for o in list(s.t.O.values()) + list(extra):
            for q in (o if isinstance(o, list) else [o]):
                if q: q.location.z = 1.35
@shot
class b03(Cut):
    """an empty tube is filled through a steel nozzle: white, then a little red on top"""
    def build(s): s.base(); s.nz = empty('nz', [lathe('nzl', [(.52, 0), (.78, 0), (.82, .3), (.82, 26), (1.5, 26.8), (1.5, 46), (0, 46)] , 'st', 64), lathe('nzr', [(1.5, 28), (1.95, 28.1), (1.95, 29.3), (1.5, 29.4)], 'st', 64)]); s.jet = {m: lathe('jet', [(0, 0)] + [(.46 * (1 + .10 * math.sin(z * 5)), z) for z in np.linspace(.02, 1.9, 30)] + [(0, 1.9)], m, 40) for m in ('white', 'red')}
    def frame(s, t, d):
        k = rel('b03', 'שם') - .1; a = 16.6 * sm(t, rel('b03', 'ממלא') - .1, 1.7); b = sm(t, k, .75); s.t.fill(a, a + 4.9 * b if b > 0 else 0); s.up(); z = 1.35 + a + 4.9 * b; end = sm(t, k + .85, .6); s.nz.matrix_world = T4((0, .55, z + 1.7 + 16 * end + 24 * (1 - sm(t, -.25, rel('b03', 'ממלא') - .05)))); on = t > rel('b03', 'ממלא') - .15 and end < .03
        for m, o in s.jet.items(): o.location = (0, .55, z - .1); o.hide_render = not (on and (m == 'red') == (t > k))
        cam([(0, V(-8, -60, 27), V(0, 0, 13), 42), (rel('b03', 'ולמעלה'), V(-4, -56, 25), V(0, 0, 14), 44), (d, V(3, -46, 27), V(0, 0, 18), 50)], t, fstop=9)
@shot
class b04(Cut):
    """squeezed: first all the red leaves, behind it only white"""
    def build(s): s.base(); s.fingers(); s.r = Rope(fall(1.0), RN - .12, 8.5)
    def frame(s, t, d):
        k = rel('b04', 'לוחץ') - .1; p = sm(t, k, .5); u = max(0, t - k - .15) / (d - k - .15); L = 25 * u; s.t.shell(round(p * 20) / 20); zr = 16.6 + min(1, u * 2.3) * 8.2; s.t.fill(zr, 24.9 if zr < 24.7 else 0); s.r.mode = 8.5; s.r.set(L, T4((0, 0, 1.35))); s.up(); s.squeeze(p, sm(t, -.1, .5), 9.8); cam([(0, V(-2, -64, 27), V(1.5, 0, 16), 42), (d, V(4, -60, 30), V(2.0, 0, 18), 42)], t, fstop=9)
@shot
class b05(Cut):
    """a pipe goes in from the opening, deep into the white"""
    def build(s): s.base()
    def frame(s, t, d):
        u = sm(t, rel('b05', 'מכניס') - .1, 1.7); dz = 12.5 * (1 - u); s.t.fill(16.6, 21.5 + 2.95 * sm(7.2 - dz, 0, 7.2), dz < 7.2); s.t.pipe(dz, core=None); s.up(); cam([(0, V(-6, -60, 34), V(0, 0, 22), 40), (d, V(4, -48, 25), V(0, 0, 17), 47)], t, fstop=9)
@shot
class b06(Cut):
    """now the white leaves, but the red stays stuck around the pipe"""
    def build(s): s.base(); s.fingers(); s.r = Rope(fall(1.0), PI_, 0)
    def frame(s, t, d):
        p = sm(t, .15, .5); u = max(0, t - .3) / (d - .3); s.t.shell(round(p * 20) / 20); s.t.fill(16.6, ZT - .55, True); s.t.pipe(0, core=min(ZT, 14.5 + 26 * u)); s.r.set(max(0, 24 * (u - .22) / .78), T4((0, 0, 1.35))); s.up(); s.squeeze(p, sm(t, -.1, .4), 9.8); k = rel('b06', 'אבל'); cam([(0, V(3, -62, 29), V(1.5, 0, 17), 42), (k, V(3, -58, 30), V(1.5, 0, 18), 43), (d, V(0, -40, 26), V(0, 0, 20.5), 56)], t, fstop=9)
@shot
class b07(Bench):
    """the pipe alone on the table: an awl pokes small holes just under the collar"""
    def build(s):
        s.lay(key=.85, rim=1.25, c=(0, 0, 8)); s.t = Tube(False); [s.t.put(k, None) for k in ('body', 'foil', 'neck', 'crimp')]; s.n = -1; s.aw = empty('awl', [lathe('nd', [(0, 0), (.05, .1), (.26, 1.6), (.26, 5.0), (0, 5.0)], 'st', 32), lathe('fr', [(0, 4.8), (.62, 4.8), (.70, 5.0), (.70, 5.9), (.6, 6.1), (0, 6.1)], 'st', 40), lathe('hd', [(0, 6.0), (.7, 6.0), (1.05, 7.0), (1.15, 9.5), (.95, 12.0), (.6, 12.8), (0, 13)], 'woodh', 48)]); s.h = Pinch(side='r', curl=dict(index=(34, 40, 24), thumb=(10, 14, 16))); look.area((14, -22, 18), (0, 0, 9), 6, 1100, WARM)
    def frame(s, t, d):
        ph = min(2, int(t / 1.0)); u = t - ph * 1.0; s.t.pipe(0, True, plug=[i for i in range(3) if i > ph or (i == ph and u < .5)]); spin = -60 * sm(t, .95, .4) - 60 * sm(t, 1.95, .4); base = T4((0, 0, ZT - .02)) @ Rx(0); [setattr(o, 'matrix_world', T4((0, 0, -13.48)) @ Rz(-90 + 0 + spin)) for o in s.t.O['pipe']]
        k = math.sin(math.pi * min(1, max(0, (u - .12) / .76))); z = ZH - 13.48; tip = Vector((.35 * 0, -PO - 3.0 + 3.4 * k, z)); ax = Vector((.62, -.70, .36)).normalized(); tip = Vector((0, -PO, z)) + ax * (2.6 * (1 - k) - .5 * k); q = ax.to_track_quat('Z', 'Y').to_matrix().to_4x4(); s.aw.matrix_world = T4(tip) @ q; g = T4(tip) @ q @ Vector((0, 0, 6.6)); s.h.pose(g, tuple(-ax), (.2, .1, .97)); big(s.h, g, 1.15)
        cam([(0, V(-9, -32, 15), V(2.0, 0, 7.2), 46), (d, V(-5, -27, 13.5), V(2.0, 0, 7.8), 50)], t, focus=V(0, -1.4, 8.4), fstop=9)
@shot
class b08(Cut):
    """close: white pushes, red is pressed through the holes and climbs along the wall"""
    def build(s): s.base(.9); s.r = Rope(fall(1.0), PI_, 'stripes'); s.fingers()
    def frame(s, t, d):
        p = sm(t, rel('b08', 'לוחץ') - .15, .5); s.t.shell(round(p * 20) / 20); k = min(1, max(0, (t - rel('b08', 'והיא') + .1) / 1.1)); s.t.fill(16.6 + .8 * sm(t, rel('b08', 'דוחפת'), 1.6), ZT - .55, True); s.t.pipe(0, True, core=min(ZT, 23 + 3 * p)); s.t.streams(k); s.r.set(max(0, (k - .85) * 60) if k < 1 else 9 + 6 * (t - rel('b08', 'והיא') - 1.0), T4((0, 0, 1.35))); s.up(); s.squeeze(p, sm(t, -.1, .4), 9.8)
        k2 = rel('b08', 'והיא'); cam([(0, V(3, -58, 28), V(0, 0, 17), 44), (k2 - .1, V(2, -32, 25), V(0, 0, 21.6), 56), (d, V(-3, -27, 26), V(0, 0, 23.6), 56)], t, fstop=10)
@shot
class b09(Bench):
    """from above: the rope rises out of the opening, one stripe for every hole"""
    def build(s): s.lay(key=.8, rim=1.2); s.t = Tube(False); s.t.pipe(0, True); s.r = Rope(np.c_[np.zeros(40), np.zeros(40), np.linspace(ZT - .5, ZT + 11, 40)], PI_ + .12); look.area((12, -18, 42), (0, 0, 27), 5, 900, WARM)
    def frame(s, t, d): s.r.set(1.0 + 8.0 * min(1, t / d)); cam([(0, V(4, -17, 41), V(0, 0, 26), 50), (d, V(-7, -22, 38), V(0, 0, 28.5), 50)], t, fstop=9)
@shot
class b10(Bench):
    """an old patent sheet with the drawing of the pipe"""
    def build(s):
        from PIL import Image, ImageDraw
        s.lay(key=.75, rim=1.0, c=(0, 0, 3), k=1.7); W_, H_ = 1500, 2000; I = (255, 255, 255, 255)
        def draw(d, w, h):
            tx = lambda x, y, s_, f, a='mm': d.text((x, y), s_, font=font(f), fill=I, anchor=a); ln = lambda P, k=6: d.line(P, fill=I, width=k, joint='curve'); tx(120, 130, 'April 23, 1957', 50, 'lm'); tx(w - 120, 130, '2,789,731', 66, 'rm'); tx(w / 2, 220, 'L. L. MARRAFFINO', 54); tx(w / 2, 305, 'STRIPING DISPENSER', 80); tx(120, 385, 'Filed June 6, 1955', 46, 'lm'); ln((120, 430, w - 120, 430), 5)
            # fig 1: the pipe with its grooves and holes, standing in the little cup for the stripes
            X, Y = 430, 560; ell = lambda x, y, a, b, k=6: d.ellipse((x - a, y - b, x + a, y + b), outline=I, width=k); ell(X, Y, 95, 30); ell(X, Y, 66, 19); [ln((X + g_ * 95, Y, X + g_ * 95, Y + 430)) for g_ in (-1, 1)]; d.arc((X - 95, Y + 1150, X + 95, Y + 1210), 0, 180, fill=I, width=6); [ln((X + g_ * 95, Y + 820, X + g_ * 95, Y + 1180)) for g_ in (-1, 1)]
            for gx in (-52, 0, 52): d.rectangle((X + gx - 12, Y + 80, X + gx + 12, Y + 120), fill=I); ln((X + gx - 12, Y + 120, X + gx - 12, Y + 428), 4); ln((X + gx + 12, Y + 120, X + gx + 12, Y + 428), 4)
            ell(X, Y + 430, 108, 32); [ln((X + g_ * 108, Y + 430, X + g_ * 280, Y + 620, X + g_ * 280, Y + 820)) for g_ in (-1, 1)]; d.arc((X - 280, Y + 750, X + 280, Y + 890), 0, 180, fill=I, width=7); [ln((X - 270 + i * 26, Y + 640 + abs(i - 10) * 1.0, X - 292 + i * 26 + 40, Y + 700), 3) for i in range(20)]; tx(X, 1850, 'FIG. 1', 62)
            for (x, y), (a, b), s_ in (((X + 95, Y + 50), (X + 265, Y + 10), '10'), ((X + 58, Y + 105), (X + 265, Y + 130), '12'), ((X + 52, Y + 300), (X + 265, Y + 290), '11'), ((X + 270, Y + 700), (X + 385, Y + 600), '14')): ln((x, y, a, b), 4); tx(a + 42, b, s_, 54)
            # fig 2: the same in the tube, cut open
            X, Y0 = 1090, 1760; sx = 44; pt = lambda x, z: (X + x * sx, Y0 - z * sx)
            for g_ in (-1, 1):
                ln([pt(g_ * 6.6, 0), pt(g_ * 5.6, 6), pt(g_ * 4.7, 14), pt(g_ * 4.7, 17.3), pt(g_ * 2.5, 20.2), pt(g_ * 2.5, 25)], 9); ln([pt(g_ * 4.4, 14), pt(g_ * 4.4, 17.2), pt(g_ * 2.0, 20.3), pt(g_ * 2.0, 25)], 5); ln([pt(g_ * 1.25, 25), pt(g_ * 1.25, 23.8)], 8); ln([pt(g_ * 1.25, 23.1), pt(g_ * 1.25, 11)], 8); [ln([pt(g_ * (1.5 + .5 * i), 15.4), pt(g_ * (1.5 + .5 * i) + .45, 16.6)], 3) for i in range(6)]; [ln([pt(g_ * 2.5, 20.8 + .7 * i), pt(g_ * 2.85, 21.15 + .7 * i), pt(g_ * 2.5, 21.5 + .7 * i)], 5) for i in range(5)]; ln([pt(g_ * 1.3, 14.6), pt(g_ * 4.4, 14.6)], 4)
            ln([pt(-6.6, 0), pt(6.6, 0)], 13); [d.point(pt(-4 + (i * 7919 % 80) / 10, 1 + (i * 104729 % 95) / 10), fill=I) for i in range(10)]; tx(X, 1850, 'FIG. 2', 62)
        printmat('pr_p', pil_img('pat', W_, H_, draw), (.035, .030, .026)); m, n = new('oldp'); v = n.attr('rest', True); a = n.noise(v, .16, 5, .65, .5); c = n.mix(n.ramp(a, .35, .70), (.74, .62, .40), (.56, .41, .21)); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, 1.6, 4, .7), .60, .74), .5), c, (.33, .20, .09)); shader('oldp', c, .9, n.m('ADD', n.noise(v, 1.0, 4, .6), n.m('MULTIPLY', n.noise(v, 14, 3, .6), .3)), .6, .05)
        w, h = 22.5, 30; X, Y = np.meshgrid(np.linspace(-w / 2, w / 2, 90), np.linspace(-h / 2, h / 2, 120)); Z = lambda o: o + .9 * np.clip((X / w + Y / h - .62) * 2.4, 0, 1) ** 2 + .7 * np.clip((-X / w - Y / h - .66) * 2.4, 0, 1) ** 2 + .10 * np.sin(X * .5 + 1) * np.sin(Y * .35) - .10 * np.exp(-(Y / .35) ** 2); v = np.stack([X + .10 * np.sin(Y * 2.3) * (np.abs(X) > w / 2 - .2), Y, Z(.12)], -1).reshape(-1, 3); a = mesh('pp', v, grid_faces(120, 90), 'oldp', rest=v); a.modifiers.new('t', 'SOLIDIFY').thickness = .05; v2 = np.stack([X, Y, Z(.20)], -1).reshape(-1, 3); q = mesh('pi', v2, grid_faces(120, 90), 'pr_p', rest=v2); at_ = q.data.attributes.new('uv', 'FLOAT_VECTOR', 'POINT'); at_.data.foreach_set('vector', np.c_[X.ravel() / w + .5, Y.ravel() / h + .5, 0 * X.ravel()].astype(np.float32).ravel()); s.e = empty('pat', [a, q]); look.area((-18, 12, 14), (0, 0, 0), 5, 900, WARM)
        s.t = Tube(False); s.te = empty('t', [s.t.O[k] for k in ('body', 'foil', 'neck', 'crimp')]); s.te.matrix_world = T4((19, 8, 4.4)) @ Rz(100) @ Ry(90)
    def frame(s, t, d): u = 1 - sm(t, -.15, .5); s.e.matrix_world = T4((0, 26 * u, 5 * u)) @ Rz(5 - 12 * u); cam([(0, V(0, -40, 48), V(0, .5, 0), 40), (d, V(2, -24, 40), V(.7, -1.5, 0), 44)], t, fstop=11)
@shot
class b11(Bench):
    """the brush with the striped paste, close: count the stripes"""
    def build(s): b01.build(s)
    def frame(s, t, d):
        k = rel('b11', 'ותדע'); b01.frame(s, .1, 2.45); s.r.set(s.r.L, Rz(-14)); u = 1 - sm(t, d - 1.0, .9); s.e.matrix_world = T4((16 * u, 10 * u, 14 * u)) @ s.e.matrix_world.copy(); p = s.e.matrix_world @ Vector((4.3, -.6, 10.5)); s.f[0].put(p); big(s.f[0], p, 1.1)
        cam([(0, V(-14, -34, 22), V(0, 0, 5), 48), (rel('b11', 'תספור'), V(-8, -20, 13), V(.4, 0, 5.0), 56), (k + 1.0, V(-2, -18, 12), V(.4, 0, 5.0), 58), (d, V(-6, -56, 26), V(6.5, 0, 9.5), 42)], t, fstop=9)
if __name__ == '__main__': PZ.main()
