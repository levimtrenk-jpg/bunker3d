# why are manhole covers round: narration-driven shots. python3 film.py OUTDIR [width] [samples] [i/n] [only=name,..] [step=N] [t=name:sec,...]
import sys, os, json, math, random; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, bpy, lib as L, cast, street
from mathutils import Vector as V, Matrix as M
FPS = 30; ss, ease = L.ss, L.ease; R, TH = cast.R, cast.TH; X4 = lambda *a: M.Translation(V(a)); RX = lambda a: M.Rotation(a, 4, 'X'); RY = lambda a: M.Rotation(a, 4, 'Y'); RZ = lambda a: M.Rotation(a, 4, 'Z'); rad = math.radians
# (name, from, to) in seconds of full-take1.mp3; part A = lines 1-4, part B = lines 6-7
SHOTS = [('hook', 0.0, 1.50), ('hero', 1.50, 3.40), ('lift', 3.40, 4.88), ('jam', 4.88, 7.50), ('sit', 7.50, 11.26), ('press', 17.541, 20.90), ('corners', 20.90, 24.841), ('ring', 24.841, 28.26)]
INS = 2.10          # the follow card sits here: the picture under it keeps living, the narration waits
# the whole film: the same shots plus the ones between and after them, on the word times of words.json
FULL = SHOTS[:5] + [('fallsq', 11.26, 14.10), ('falltri', 14.10, 15.50), ('align', 15.50, 17.541 + INS)] + SHOTS[5:] + [('gas', 28.26, 29.60), ('pipe', 29.60, 30.90), ('boy', 30.90, 33.20), ('roll', 33.20, 35.62), ('pocket', 35.62, 37.00), ('coin', 37.00, 39.60), ('wheel', 39.60, 40.86), ('race', 40.86, 42.80), ('endcoin', 42.80, 43.46), ('endwheel', 43.46, 44.12), ('endlid', 44.12, 45.10)]
def frames(full=False):
    o = []; k = 0
    for n, a, b in FULL if full else SHOTS:
        for i in range(round(a * FPS), round(b * FPS)): o.append((k, n, i / FPS)); k += 1
    return o
def keys(K, t):
    """smooth path through (time, value-tuple) keys, no stops in the middle"""
    if t <= K[0][0]: return K[0][1]
    if t >= K[-1][0]: return K[-1][1]
    T = [k[0] for k in K]; P = [np.array(k[1], float) for k in K]; i = max(j for j in range(len(T) - 1) if T[j] <= t); h = T[i + 1] - T[i]; u = (t - T[i]) / h
    tan = lambda j: (P[j + 1] - P[j - 1]) / (T[j + 1] - T[j - 1]) if 0 < j < len(T) - 1 else np.zeros_like(P[0]); a, b = tan(i) * h, tan(i + 1) * h
    return tuple((2 * u ** 3 - 3 * u * u + 1) * P[i] + (u ** 3 - 2 * u * u + u) * a + (3 * u * u - 2 * u ** 3) * P[i + 1] + (u ** 3 - u * u) * b)
def hand(t, a=.0035): return V((math.sin(1.7 * t) + .5 * math.sin(3.7 * t + 1), math.sin(1.3 * t + 2) + .4 * math.sin(4.1 * t), math.sin(1.1 * t + 4) + .5 * math.sin(2.9 * t))) * a
def ring_down(t, t0, amp=3.0, k=9.0, w=30.0):
    """a heavy disc settling: it rocks round its rim, faster and lower, then stops"""
    d = t - t0
    if d <= 0 or d > .9: return M.Identity(4)
    a = rad(amp) * math.exp(-k * d); ph = w * d * (1 + .6 * d); return X4(0, 0, math.sin(a) * R * .5) @ RZ(ph) @ RX(a) @ RZ(-ph)
class Shot:
    sun_ = (27, 215, 15.0); ex = .0; hd = .75; gob = None; bl = True; kind = 'round'
    def __init__(s, W, SMP):
        L.reset(); L.setup(W, SMP, .05 if SMP > 8 else .3, s.ex); L.camera(); L.hdri(street.A + '/hdri/aarfontein_dusk_1k.hdr', s.hd, 200); s.sun = L.sun(s.sun_[0], s.sun_[1], s.sun_[2], (1, .77, .50)); bpy.context.view_layer.update()
        s.mv = []; s.vals = []; s.tmp = []; street.ground(s.kind); street.shaft(s.kind); cast.frame(s.kind); s.leaves = street.litter()
        if s.bl: s.cars = street.block()
        if s.gob: s.g = street.gobo(s.sun, **s.gob); s.g0 = s.g.matrix_world.copy(); s.mv.append(s.g)
        s.dust = street.dust(260, ((-1.6, 1.6), (-2.4, 2.5), (.02, 1.5))); s.mv.append(s.dust); s.build(); s.mv += [L.S.camera]
    def common(s, t):
        s.dust.location = (.05 * math.sin(.5 * t), .04 * math.sin(.4 * t + 1), .03 * t % .3)
        if s.gob: s.g.matrix_world = s.g0 @ X4(.035 * math.sin(1.9 * t), .03 * math.sin(2.6 * t + 1), 0) @ RZ(.02 * math.sin(1.4 * t))
    def temp(s, o): s.tmp.append(o); return o
    def render(s, t, path, blur=True):
        for o in s.tmp:
            for k in [*o.children, o]: me = k.data; bpy.data.objects.remove(k); (me and me.users == 0) and bpy.data.meshes.remove(me)
        s.tmp = []; sc = L.S; dt = 1 / FPS
        if blur:
            for f, tt in ((0, t - dt), (2, t + dt), (1, t)):
                s.common(tt); s.pose(tt); 
                for o in s.mv:
                    o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
            sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = getattr(s, "shut", .26); sc.frame_set(1)
        else: s.common(t); s.pose(t); sc.render.use_motion_blur = False
        s.extra(t); L.render(path)
        if blur: [o.animation_data_clear() for o in s.mv]
    def extra(s, t): pass
    def put(s, o, m): o.rotation_mode = 'XYZ'; o.matrix_world = m
    def cam(s, K, t, fstop=4.0, focus=None, sh=.0035):
        v = keys(K, t); L.look(V(v[:3]) + hand(t, sh), V(v[3:6]) + hand(t + 9, sh * .5), v[6], focus, fstop)
class Hook(Shot):
    """a lid rolls in on its edge, reaches the open hole, topples and rings down into its seat"""
    sun_ = (25, 232, 15.0)
    def build(s): s.lid = cast.lid(); s.mv.append(s.lid); s.puff = street.Puff(18)
    def pose(s, t):
        T1, T2 = .84, 1.24; u = min(1, max(-.1, t) / T1); x = -1.02 * (1 - u) ** 1.25 if u < 1 else 0.0; wob = rad(2.2) * math.sin(13 * t + .5) * (1 - .4 * u)
        if t < T2: f = max(0, (t - T1 + .06) / (T2 - T1 + .06)); ph = math.pi / 2 * (1 - f ** 2.3) + (wob if t < T1 else 0); m = X4(x, -R - .004, 0) @ RX(ph) @ X4(0, R, 0) @ RZ(x / R * -1.0)
        else: m = ring_down(t, T2, 3.4)
        s.put(s.lid, m); cx = .62 * x; s.cam([(0, (cx - .10, -2.30, .46, cx + .02, 0, .36, 27)), (.9, (cx - .02, -2.20, .60, cx, 0, .24, 28)), (1.5, (.10, -1.72, .86, 0, .0, .06, 30))], t, 4.5, (cx, -R * (t < 1), .2))
    def extra(s, t): s.puff.pose(t - 1.24)
class Hero(Shot):
    """low over the relief, light raking across the letters, then up until the whole circle fills the frame; a car goes by behind"""
    sun_ = (22, 150, 15.0); gob = dict(n=360, gap=.55)
    def build(s): s.lid = cast.lid(); s.put(s.lid, RZ(rad(-6))); s.lf = s.leaves[0]; s.mv += [s.lf]; s.car, o = street.car(-6, 3.4, 0, (.42, .43, .44)); s.mv.append(s.car); s.puff = street.Puff(14, 5)
    def pose(s, t):
        d = t - 1.5; s.car.location.x = -5.2 + 4.6 * d; k = ss(.15, 1.7, d); s.lf.location = (-.62 + .95 * k, -.30 + .22 * k + .03 * math.sin(9 * d), .010 + .05 * abs(math.sin(6.5 * d)) * (1 - k)); s.lf.rotation_euler = (.5 * math.sin(8 * d) * (1 - k), .4 * math.sin(6 * d + 1) * (1 - k), 1 + 5 * k)
        s.cam([(1.5, (-.40, -.74, .15, .02, .02, .0, 34)), (2.4, (-.30, -.86, .44, .0, .01, .0, 33)), (3.4, (-.06, -.82, 1.06, 0, .015, 0, 33))], t, 4.0, None)
    def extra(s, t): s.puff.pose(t - 1.24, k=.8)
HK = V((.485 * R, 0, 0)); EDGE = V((-R, 0, -TH)); PSI = rad(152); ZJ = -TH - .002 + math.sqrt(R * R - cast.RCLEAR ** 2)
class Rig(Shot):
    """one chain with a hook in one lifting slot"""
    def build(s): s.lid = cast.lid(); s.mv.append(s.lid); s.hk = street.hook(); s.mv.append(s.hk); s.puff = street.Puff(18, 3); s.puff2 = street.Puff(18, 8)
    def hang(s, P, th, psi): return X4(*P) @ RZ(psi) @ RY(-th) @ X4(*-HK)
    def chain_to(s, P, sway=0.0): s.temp(street.chain([P, P + V((sway, 0, 2.6))]))
    def hookat(s, P, psi, tilt=0.0): s.put(s.hk, X4(*(P + V((0, 0, .092)))) @ RZ(psi) @ RY(tilt)); s.top = P + V((0, 0, .100))
class Lift(Rig):
    """the chain goes tight and pulls the lid up by one slot: the hole opens under it"""
    sun_ = (28, 296, 15.0)
    def pose(s, t):
        d = t - 3.40; th = rad(86) * ss(.05, 1.15, d) ** 1.0; Q = RZ(PSI); E0 = Q @ EDGE; P1 = E0 + (Q @ RY(-th)).to_3x3() @ (HK - EDGE); k = ss(.62, 1.48, d); P2 = V((0, 0, .325 + .22 + HK.x)); P = P1.lerp(P2, k); s.P = P; s.put(s.lid, s.hang(P, th, PSI)); s.hookat(P, PSI)
        s.cam([(3.4, (.62, -1.55, .62, .02, 0, .05, 34)), (4.88, (.80, -1.78, .66, 0, 0, .30, 31))], t, 4.5, (0, -.1, .1))
    def extra(s, t): s.chain_to(s.top); s.puff.pose(t - 3.50, k=.6)
class Jam(Rig):
    """edge-on it drops into the hole, catches on both sides of the rim, rocks, and falls flat over the opening"""
    sun_ = (28, 296, 15.0)
    def pose(s, t):
        rel, hit, tip, flat = 5.80, 6.08, 6.55, 7.16; z0 = .325 + .22
        if t < rel: d = t - 4.88; z = z0 - .17 * ss(-.1, 1.0, d); sw = rad(3.0) * math.sin(5 * d) * math.exp(-1.2 * d); P = V((0, 0, z + HK.x)); s.put(s.lid, X4(0, 0, z) @ RZ(PSI + .10 * math.sin(2 * d)) @ RY(-rad(86) - rad(4) * ss(0, .6, d) + sw)); s.hookat(P, PSI); s.zr = z
        else:
            zr = z0 - .17
            if t < hit: z = zr + (ZJ - zr) * ((t - rel) / (hit - rel)) ** 2; a = 0
            else: q = t - hit; z = ZJ + .020 * math.exp(-11 * q) * abs(math.sin(24 * q)); a = rad(6.0) * math.exp(-5 * q) * math.sin(23 * q)
            if t < tip: m = X4(0, 0, z) @ RZ(PSI) @ RY(-math.pi / 2 + a)
            elif t < flat:
                q = ((t - tip) / (flat - tip)) ** 1.9; th = math.pi / 2 * (1 - q); s0 = math.sqrt(R * R - cast.RCLEAR ** 2); sl = s0 + (R - s0) * min(1, q * 1.5) ** .8; dx = -math.sqrt(max(0, sl * sl - s0 * s0)); zs = -TH - .002; k = ss(.75, 1, q); c = V((dx + sl * math.cos(th), 0, zs + sl * math.sin(th))); c = c.lerp(V((0, 0, 0)), k); m = RZ(PSI) @ X4(*c) @ RY(-th)
            else: m = ring_down(t, flat, 2.6) @ RZ(PSI)
            s.put(s.lid, m); q = t - rel; P = V((.10 * q ** 1.5 * 3, .05 * q, zr + HK.x + 1.5 * q ** 1.6 + .03)); s.hookat(P, PSI + 2 * q, .5 * math.sin(9 * q) * math.exp(-2 * q))
        s.cam([(4.88, (.80, -1.78, .66, 0, 0, .30, 31)), (6.0, (.74, -1.42, .72, 0, 0, .12, 33)), (6.7, (.62, -1.24, .84, 0, 0, .05, 34)), (7.5, (.46, -1.10, 1.06, 0, 0, 0, 34))], t, 4.5, (0, -.05, .06), .0035 + .02 * math.exp(-9 * abs(t - hit)) * (t > hit))
    def build(s):
        super().build(); m = L.simple('spark', (1, .55, .15), .5, es=40.0); rr = random.Random(4); s.sp = [(L.ball((0, 0, -9), .0026, m, 6), i % 2 * 2 - 1, V((rr.gauss(0, .5), rr.gauss(0, .5), rr.uniform(.6, 1.9)))) for i in range(26)]; s.mv += [q[0] for q in s.sp]
        old = s.pose
        def p(t):
            old(t); d = t - 6.08; ax = RZ(PSI).to_3x3() @ V((0, 1, 0))
            for o, sd, v in s.sp: o.location = ax * sd * cast.RCLEAR + V((0, 0, -TH + .01)) + (v + ax * sd * -.5) * d - V((0, 0, 4.9 * d * d)) if 0 < d < .32 else V((0, 0, -9))
        s.pose = p
    def extra(s, t): s.chain_to(s.top); s.puff.pose(t - 6.08, k=.9); s.puff2.pose(t - 7.16, k=.8)
class Sit(Shot):
    """a two-leg chain sling lowers the lid turned any way it likes: it drops into its seat every time"""
    sun_ = (30, 215, 14.0); gob = dict(n=360, gap=.6); bl = False
    def build(s): s.lid = cast.lid(); s.mv.append(s.lid); s.h = [street.hook() for _ in (0, 1)]; s.mv += s.h; s.puff = street.Puff(16, 3); s.puff2 = street.Puff(16, 8); s.rg = L.torus((0, 0, 0), .035, .008, L.simple('chain', (.20, .195, .185), .42, .95, .4, 500), seg=32, rs=10); s.mv.append(s.rg)
    A1, A2 = 8.98, 10.72
    def pose(s, t):
        z = keys([(7.5, (.44,)), (8.2, (.24,)), (8.72, (.10,)), (s.A1, (0,))], t)[0] if t < s.A1 else 0.0; yaw = rad(-150) + rad(175) * ease((t - 7.2) / 1.75); o = V((.05 * math.sin(2.1 * t), .04 * math.sin(1.7 * t + 1), 0)) * min(1, z / .2); tl = rad(2.5) * math.sin(3.1 * t) * min(1, z / .2)
        if t > 9.40: z = keys([(9.40, (0,)), (9.95, (.20,)), (10.15, (.21,)), (s.A2, (0,))], t)[0]; yaw = rad(25) + rad(128) * ease((t - 9.50) / 1.10); o = V((.03 * math.sin(3 * t), .03 * math.sin(2.3 * t), 0)) * min(1, z / .15); tl = rad(3) * math.sin(4 * t) * min(1, z / .15)
        m = X4(o.x, o.y, max(0, z)) @ RZ(yaw) @ RX(tl); m = (ring_down(t, s.A1, 1.8) if t < 9.4 else ring_down(t, s.A2, 1.8)) @ m; s.put(s.lid, m); s.m = m; top = m @ V((0, 0, .50)); s.top = V((top.x * .8, top.y * .8, m.translation.z + .50)); s.put(s.rg, X4(*s.top) @ RZ(yaw) @ RX(math.pi / 2)); s.hp = []
        for h, sg in zip(s.h, (1, -1)): p = m @ (HK * sg); d = (s.top - p).normalized(); e = p + V((0, 0, .086)) + V((d.x, d.y, 0)) * .02; s.put(h, X4(*e) @ RZ(yaw + (0 if sg > 0 else math.pi)) @ RY(-.18)); s.hp.append(e)
        s.cam([(7.5, (.62, -1.10, 1.10, 0, 0, .12, 32)), (9.2, (.30, -1.12, 1.16, 0, 0, .02, 33)), (11.26, (-.32, -1.06, 1.18, 0, 0, .01, 34))], t, 5.0, (0, -.02, .03))
    def extra(s, t): [s.temp(street.chain([e + V((0, 0, .006)), s.top - V((0, 0, .03))], .026, .0034)) for e in s.hp]; s.temp(street.chain([s.top + V((0, 0, .035)), s.top + V((0, 0, 2.4))])); s.puff.pose(t - s.A1, k=.7); s.puff2.pose(t - s.A2, k=.7)
def ram():
    """hydraulic push rod: chromed shaft, steel collar with bolts, ribbed rubber foot. origin = bottom of the foot"""
    st = L.simple('chrome', (.62, .62, .63), .16, 1.0, .05, 900, .08); dk = L.simple('collar', (.10, .10, .105), .5, .85, .35, 500); rb = L.simple('rubber', (.018, .018, .019), .85, 0, .5, 600); yl = L.simple('ramY', (.62, .34, .012), .5, .1, .3, 300)
    k = [L.revolve('foot', [(.001, 0), (.064, 0), (.070, .004), (.070, .012), (.066, .014), (.066, .018), (.070, .020), (.070, .028), (.066, .031), (.040, .034), (.001, .034)], rb, 72), L.revolve('collar', [(.001, .033), (.044, .033), (.046, .036), (.046, .054), (.043, .058), (.028, .060), (.028, .074), (.0225, .077)], dk, 64), L.cyl((0, 0, .60), .0205, 1.06, st, seg=48), L.revolve('body', [(.0215, 1.02), (.050, 1.02), (.054, 1.03), (.054, 1.9)], yl, 64)]
    k += [L.cyl((.035 * math.cos(a), .035 * math.sin(a), .062), .0055, .009, st, seg=6) for a in np.arange(6) * math.pi / 3]; return L.empty('ram', kids=k)
class Push(Shot):
    """shared by the pressure shots: a ram on the middle of the lid; the lid gives a little"""
    bl = False; sun_ = (30, 215, 12.0); gob = dict(n=300, gap=.75); glow = 'corners'
    def build(s):
        s.lid = cast.lid('square' if s.kind == 'square' else 'round', glow=s.glow); s.ram = ram(); s.mv.append(s.ram); s.puff = street.Puff(12, 4); s.nd = s.lid.data.materials[0].node_tree.nodes; me = s.lid.data; s.lid.shape_key_add(name='b'); k = s.lid.shape_key_add(name='bend'); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); c = co.reshape(-1, 3); q = np.clip(1 - (c[:, 0] / R) ** 2, 0, 1) * np.clip(1 - (c[:, 1] / R) ** 2, 0, 1) if s.kind == 'square' else np.clip(1 - (np.hypot(c[:, 0], c[:, 1]) / R) ** 2, 0, 1); c[:, 2] -= .011 * q; k.data.foreach_set('co', c.ravel()); s.key = k
    def val(s, n, v): s.nd[n].outputs[0].default_value = v
    def force(s, t): return 1.0
    def pose(s, t): f = s.force(t); s.f = f; s.ram.location.z = s.high(t) - .011 * f + .0012 * f * math.sin(38 * t); s.view(t)
    def extra(s, t): s.key.value = s.f; s.light(t)
class Press(Push):
    """the ram comes down on "press" and the square lid takes the load"""
    kind = 'square'; T0 = 18.95; bl = True
    def high(s, t): return .30 * (1 - ss(17.7, s.T0, t)) ** 1.6
    def force(s, t): return ss(s.T0, s.T0 + .45, t)
    def view(s, t): s.cam([(17.541, (-.62, -1.18, .56, 0, 0, .05, 32)), (19.0, (-.40, -1.10, .64, 0, 0, .0, 34)), (20.9, (.02, -1.04, .84, 0, 0, -.02, 34))], t, 4.5, (0, -.12, .02), .003 + .012 * math.exp(-8 * abs(t - s.T0)) * (t > s.T0))
    def light(s, t): s.puff.pose(t - s.T0, R=.08, k=.8); s.val('FA', .9 * ss(20.2, 20.7, t)); s.val('flow', .15 + .75 * ((t - 20.2) / .7 % 1)); 
class Corners(Push):
    """the load runs out along the diagonals and piles up in the corners, one after another on each "here" """
    kind = 'square'; KT = (22.12, 22.72, 23.36, 24.02); ORD = (3, 0, 1, 2)
    def high(s, t): return 0.0
    def view(s, t): s.cam([(20.9, (.30, -1.02, .98, 0, .0, 0, 34)), (22.6, (-.22, -.98, 1.04, -.03, -.02, 0, 35)), (23.6, (.20, -.98, 1.08, .02, 0, 0, 35)), (24.841, (.34, -.86, 1.24, 0, 0, 0, 34))], t, 5.6, (0, -.05, 0))
    def light(s, t):
        s.puff.pose(-1); s.val('FA', 1.0 * (1 - ss(21.75, 22.1, t))); s.val('flow', .15 + .80 * ((t - 20.2) / .7 % 1)); b = .16 * ss(21.1, 21.8, t)
        for i, (k, a) in enumerate(zip(s.ORD, s.KT)): h = ss(a - .04, a + .07, t); s.val(f'K{k}', b * (1 - h) + h * (1.0 + .55 * math.exp(-5 * max(0, t - a))))
class Ring(Push):
    """the round lid: a tight ring of light round the ram runs outward and ends as one thin, even ring at the rim"""
    glow = 'ring'; T0 = 25.18
    def high(s, t): return .20 * (1 - ss(24.6, s.T0, t)) ** 1.5
    def force(s, t): return ss(s.T0, s.T0 + .35, t)
    def view(s, t): s.cam([(24.841, (.44, -.86, .66, 0, 0, .06, 34)), (26.0, (.30, -.94, .86, 0, 0, .02, 34)), (28.26, (-.12, -.92, 1.16, 0, 0, 0, 34))], t, 5.6, (0, -.05, 0))
    def light(s, t): s.puff.pose(t - s.T0, R=.08, k=.7); k = ss(25.95, 27.15, t); s.val('front', .255 + (.945 - .255) * k); s.val('wid', .040 + .010 * math.sin(math.pi * k)); s.val('A', ss(25.28, 25.55, t) * (1 + .12 * math.sin(7 * t))); s.val('E', 6.0 + 2.5 * k)
CLS = dict(hook=Hook, hero=Hero, lift=Lift, jam=Jam, sit=Sit, press=Press, corners=Corners, ring=Ring)
def same(p, last):
    """does this frame look like the one before it? a part that vanished shows up as a jump"""
    from PIL import Image
    a = np.asarray(Image.open(p).convert('L').resize((9, 16), Image.BOX), float); return a, (0.0 if last is None else float(np.percentile(abs(a - last), 80)))
if __name__ == '__main__':
    sys.modules['film'] = sys.modules['__main__']; import shots2, shots3, shots4
    out = sys.argv[1]; kw = dict(a.split('=', 1) for a in sys.argv[2:] if '=' in a); pos = [a for a in sys.argv[2:] if '=' not in a]; W = int(pos[0]) if pos else 720; SMP = int(pos[1]) if len(pos) > 1 else 32; os.makedirs(out, exist_ok=True); job = []
    if 't' in kw: job = [(f'{n}_{float(x):.2f}', n, float(x)) for n, x in (q.split(':') for q in kw['t'].split(','))]
    else:
        fr = frames('full' in kw); fr = [f for f in fr if 'only' not in kw or f[1] in kw['only'].split(',')]; fr = [f for f in fr if 'rng' not in kw or int(kw['rng'].split('-')[0]) <= f[0] <= int(kw['rng'].split('-')[1])][:: int(kw.get('step', 1))]; i, n = map(int, (pos[2] if len(pos) > 2 else '0/1').split('/')); a, b = len(fr) * i // n, len(fr) * (i + 1) // n; job = [(f'f{k:05d}', q, t) for k, q, t in fr[a:b]]
    cur = None; last = None
    for name, q, t in job:
        p = f'{out}/{name}.png'
        if os.path.exists(p): continue
        if cur is None or cur[0] != q: cur = (q, CLS[q](W, SMP)); last = None
        cur[1].render(t, p, blur=SMP > 8); a, d = same(p, last)
        if d > 22 and 'step' not in kw and 't' not in kw: print('jump', name, round(d), flush=True); cur = (q, CLS[q](W, SMP)); cur[1].render(t, p, blur=SMP > 8); a, _ = same(p, None)
        last = a; print('done', name, flush=True)
