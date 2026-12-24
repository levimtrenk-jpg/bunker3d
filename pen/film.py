# "how does a click pen know?": all shots.   python3 film.py OUTDIR WIDTH SAMPLES JOB/NJOBS "shots" [still]
# still = one key frame per shot (name@share for others); otherwise every frame at 30 fps, frames split over the jobs by cost
import sys, os, time, json, math, numpy as np
D0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D0)
import look, mech, parts, world, bpy
from parts import RL, empty
from mech import REST, DOWN
from mathutils import Vector, Matrix
FPS = 30; FST = float(os.environ.get('FST', .028)); HEAD, INS, SPL = .10, 3.95, 24.55          # the follow card goes in after "the pen is open"
T = lambda v: v + HEAD + (INS if v > SPL else 0)
V = lambda *a: np.array(a, float)
PZ = 1.60                                             # the pen's tip above the table when it stands in the clamp
#        name    start      end     still at (share)
SHOTS = [('s01', 0, 3.25, .02), ('s03', 3.25, 5.66, .42), ('s04', 5.66, 6.62, .22), ('s05', 6.62, 10.55, .45), ('s06', 10.55, 13.45, .72), ('s07', 13.45, 15.90, .55), ('s08', 15.90, 18.0, .52), ('s09', 18.0, 20.75, .62), ('s10', 20.75, 23.38, .55),
         ('s11', 23.38, T(24.60), .30), ('s12', T(24.60), T(26.80), .52), ('s13', T(26.80), T(29.35), .60), ('s14', T(29.35), T(32.45), .80), ('s15', T(32.45), T(34.95), .30), ('s16', T(34.95), T(39.08), .5), ('s17', T(39.08), T(41.1), .5), ('s18', T(41.1), T(44.41) + .5, .5)]
END = SHOTS[-1][2]; COST = {'s01': 40, 's03': 34, 's11': 26, 's12': 34, 's16': 40, 's18': 32}
DROP = (812, 860)          # the follow card is 1.6 s shorter (v12): these film frames are not in the video (see sound.py)
def ease(u): u = min(1, max(0, u)); return u * u * u * (u * (u * 6 - 15) + 10)
def eout(u): return 1 - (1 - min(1, max(0, u))) ** 3
def keys(K, t):
    if t <= K[0][0]: return K[0][1:]
    for a, b in zip(K, K[1:]):
        if t <= b[0]: e = ease((t - a[0]) / (b[0] - a[0])); return tuple(np.asarray(x, float) * (1 - e) + np.asarray(y, float) * e for x, y in zip(a[1:], b[1:]))
    return K[-1][1:]
def shake(t, a): return a * V(math.sin(1.3 * t) + .5 * math.sin(2.9 * t + 1), math.sin(1.1 * t + 2) + .4 * math.sin(3.3 * t), math.sin(.9 * t + 4) + .5 * math.sin(2.3 * t + 3))
def cam(K, t, focus=None, fstop=5.6, blur=False, sh=.01):
    """keys (time, loc, target, lens). focus: point or None = target. with blur the camera is keyed on the neighbour frames so a whip move smears"""
    o = look.S.camera or look.camera((0, 0, 0), (1, 0, 0)); o.animation_data_clear(); o.data.animation_data_clear(); o.rotation_mode = 'QUATERNION'; last = None
    for df in ((-1, 1, 0) if blur else (0,)):
        p, g, l = keys(K, max(0, t + df / FPS)); d = Vector(g) - Vector(p); q = d.to_track_quat('-Z', 'Y'); p = np.asarray(p) + shake(t + df / FPS, sh)
        if df == 0: c = o.data; c.lens = float(l); c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.clip_start = .02; c.clip_end = 3000; c.dof.use_dof = fstop > 0; c.dof.focus_distance = (Vector(focus) - Vector(p)).length if focus is not None else d.length; c.dof.aperture_fstop = max(.02, fstop * FST)
        o.location = p; o.rotation_quaternion = q if last is None or q.dot(last) > 0 else -q; last = o.rotation_quaternion.copy()
        if blur: o.keyframe_insert('location', frame=10 + df); o.keyframe_insert('rotation_quaternion', frame=10 + df)
    if blur: look.S.frame_set(10); look.S.render.use_motion_blur = True
WARM, COLD = (1.0, .79, .56), (.50, .78, 1.0)
def lights(key=1.0, rim=1.0, fill=1.0):
    """one warm key high on the left, a cold rim from behind right, a weak fill: the same in every shot on the table"""
    look.area((-15, -20, 27), (0, 0, 8), 6, 9500 * key, WARM); look.area((17, 16, 20), (0, 0, 8), 7, 9000 * rim, COLD); look.area((16, -20, 8), (0, 0, 7), 14, 330 * fill, (.75, .88, 1.0))
def macro(z, key=1.0, rim=1.0, inn=1.0, x=0.0, y=0.0):
    """small lights for the open mechanism: warm from upper left, cold edge from the right, a little lamp inside the barrel"""
    c = V(x, y, z); look.area(c + V(-3.2, -4.6, 3.6), c, 1.5, 115 * key, WARM); look.area(c + V(3.6, -.6, 1.6), c, 1.1, 70 * rim, COLD); look.area(c + V(1.6, -4.5, -1.2), c, 2.2, 7 * inn, (1, .88, .74))
YB = float(os.environ.get('YB', 13))
def stage(hand=False, cut=False, front=False, nb=True, stand=True, props=True, **k):
    world.table(); r = type('R', (), {})(); r.nb = world.notebook() if nb else None; r.st = world.stand(z=PZ + 6.45) if stand else None; r.p = parts.Pen(cut, front, **k); r.p.root.location.z = PZ; r.h = None; lg = world.logo(); lg.parent = r.p.front if front else r.p.root; lg.hide_render = cut and not front
    if props: world.books(11.5, YB, 14); world.cup(-9.5, YB + 1)
    if hand: r.h = world.Hand(); r.h.aim((-.35, .25, -.88), (.75, .62, -.1))
    return r
class Sim:
    """a run of presses (times in seconds of the shot): wheel angle, heights, and the finger"""
    def __init__(s, P, d, f0=0.0, dn=.09, hold=.07, up=.13, rate=900, lift=14, dt=1 / 480):
        s.P = P; s.dt = dt; X = np.arange(-.05, d + .1, dt); s.F = np.minimum.reduce([mech.press(X, p, dn, hold, up) for p in P]) if P else 0 * X + 9; s.r = mech.solve(s.F, dt, rate, lift, f0); s.dn, s.hold, s.up = dn, hold, up
    def at(s, t): return tuple(s.r[min(len(s.r) - 1, max(0, int(round((t + .05) / s.dt))))])
    def finger(s, t, hover=.55):
        """height of the finger pad over the wheel's zero; between presses it lifts off a little"""
        F = s.F[min(len(s.F) - 1, max(0, int(round((t + .05) / s.dt))))]; b = s.at(t)[2]
        if F < 9: return min(F, REST + .10), 1.0
        away = min([abs(t - p) if t < p else abs(t - p - s.dn - s.hold - s.up) for p in s.P] or [9]); return max(b, REST) + .10 + hover * ease(away / .32) * (1 + .05 * math.sin(5 * t)), 0.0
def push(r, sim, t, hover=.55):
    """hand and pen of one frame. the wrist gives a little when the finger bottoms out"""
    f, z, b = sim.at(t); r.p.state(f, z, b); F, on = sim.finger(t, hover)
    if r.h: q = ease((REST - F) / (REST - DOWN)); r.h.put((.04, .02, PZ + RL + F + 3.72 - .035 * min(1, max(0, REST + .10 - F) / .1)), rx=-3 + 7 * q, ry=2 - 6 * q); r.h.pr.outputs[0].default_value = min(1, max(0, (REST + .10 - F) / .12))
TOP, BOT = PZ + RL + REST + 3.72, PZ
class Shot:
    def __init__(s): s.build()
class s01(Shot):
    """click, whip down: the tip jumps out. whip up, click, whip down: the tip snaps in"""
    def build(s): s.r = stage(True); lights(); look.area((-2.6, -4.2, 2.2), (0, 0, BOT + .3), 1.2, 60, WARM); s.a = Sim([.13, 1.66], 3.4)
    U = (V(3.1, -11.5, TOP + 1.7), V(.45, 0, TOP - .75), 52); L = (V(2.1, -8.6, BOT + 1.25), V(.12, 0, BOT + .72), 60)
    def frame(s, t, d):
        push(s.r, s.a, t); f, z, b = s.a.at(t)
        # the camera needs time to come down: the tip answers when it arrives (off screen the pen is already at rest)
        lo = REST + (z - REST) * 1.0; o = [(0, REST), (.80, REST), (.90, .16), (.98, .227), (2.36, .227), (2.41, .17), (2.50, REST + .03), (2.56, REST), (9, REST)]
        zz = float(np.interp(t, [q[0] for q in o], [q[1] for q in o])); near = .42 < t < 1.45 or t > 2.05
        if near: s.r.p.state(f, zz, max(zz, b))
        U2 = (V(2.5, -10.6, TOP + 1.5), V(.4, 0, TOP - .8), 54); L2 = (V(1.6, -7.7, BOT + 1.05), V(.10, 0, BOT + .62), 62); L3 = (V(-1.5, -7.6, BOT + 1.0), V(-.08, 0, BOT + .62), 62); L4 = (V(-.9, -8.2, BOT + 1.1), V(-.05, 0, BOT + .7), 60)
        K = [(0, *s.U), (.30, V(3.0, -11.3, TOP + 1.65), s.U[1], 52), (.74, *s.L), (1.32, *L2), (1.62, *U2), (1.90, V(2.4, -10.5, TOP + 1.45), U2[1], 54), (2.30, *L3), (2.72, *L4), (3.27, V(7.2, -33, 14.2), V(.95, 0, 10.0), 58)]; w = .30 < t < .76 or 1.32 < t < 1.64 or 1.88 < t < 2.32 or t > 2.76
        cam(K, t, fstop=5.6, blur=w, sh=.012 if not w else 0)
class s03(Shot):
    """the whole pen on the desk: two presses, exactly the same"""
    def build(s): s.r = stage(True); lights(); s.a = Sim([.34, 1.06], 2.6)
    def frame(s, t, d): push(s.r, s.a, t, .9); cam([(0, V(7.2, -33, 14.2), V(.95, 0, 10.0), 58), (d, V(2.6, -26.5, 13.4), V(.8, 0, 10.6), 58)], t, focus=V(0, 0, 11), fstop=5.6)
class s04(Shot):
    """the front of the barrel flies off, the camera dives in"""
    def build(s): s.r = stage(False, True, True); lights(); macro(PZ + 2.2, .8); s.r.p.state(0, REST, REST)
    def frame(s, t, d):
        e = ease(t / .50) ; g = max(0, t - .10); s.r.p.front.location = (-3.2 * g * 2.2 - 6 * g * g, -5.5 * g * 1.8 - 14 * g * g, .6 * g); s.r.p.front.rotation_euler = (math.radians(55 * g), math.radians(-38 * g), math.radians(-150 * g))
        for df in (-1, 1): pass
        cam([(0, V(2.6, -26.5, 13.4), V(.8, 0, 10.6), 58), (.24, V(3.0, -25, 11.6), V(.6, 0, 8.8), 56), (d, V(1.7, -6.6, PZ + 2.75), V(.05, 0, PZ + 1.72), 56)], t, fstop=5.6, blur=t > .1, sh=0)
class s05(Shot):
    """the spring: pressed down by the refill, throws it back up"""
    def build(s): s.r = stage(False, True); lights(.7); macro(PZ + 2.2)
    def frame(s, t, d):
        K = [(0, REST), (.22, REST), (.36, REST - .10), (.48, REST), (.60, REST), (1.16, -.18), (1.75, -.16), (1.87, REST + .05), (1.95, REST - .02), (2.03, REST), (2.38, REST), (2.62, .02), (2.72, .02), (2.82, REST + .04), (2.92, REST), (3.05, REST), (3.24, .25), (3.32, REST + .03), (3.40, REST), (9, REST)]
        z = next((a[1] + (b[1] - a[1]) * ease((t - a[0]) / (b[0] - a[0])) for a, b in zip(K, K[1:]) if t <= b[0]), REST); s.r.p.state(0, z, z)
        cam([(0, V(1.7, -6.6, PZ + 2.75), V(.05, 0, PZ + 1.72), 56), (d, V(-2.1, -5.9, PZ + 2.8), V(0, 0, PZ + 1.74), 56)], t, focus=V(0, -.22, PZ + 2.0), fstop=5.6, sh=.006)
class s06(Shot):
    """up along the refill to the wheel; then the wheel alone, on a fingertip"""
    CT = 1.02; X = V(-1.2, -15.0, 13.0)
    def build(s):
        s.r = stage(False, True); lights(.7); macro(PZ + RL + .3); s.mv = []; X = s.X; s.h = world.Hand(curl=dict(index=(4, 8, 6), thumb=(30, 25, 20), middle=(38, 45, 30), ring=(48, 55, 35), pinky=(55, 60, 35))); s.h.aim((-.96, -.20, .10), (-.10, -.25, 1)); q = s.h.v; tip = np.array(s.h.bone('index_03', True)); m = q[np.linalg.norm(q - tip, axis=1) < 1.35]; s.h.low = m[np.argmax(m[:, 2])]; s.h.put(X); s.w = empty('solo', parts.wheel()); s.w.location = X + V(0, 0, .90)
        s.L = [look.area(X + V(-7, -7, 9), X + V(0, 0, .6), 2.4, 900, WARM), look.area(X + V(7, 5, 5), X + V(0, 0, .6), 2.6, 620, COLD), look.area(X + V(5, -9, -2), X, 5, 50, (.8, .9, 1))]
    def frame(s, t, d):
        s.r.p.state(0, REST, REST); a = PZ + RL + .35; first = bool(t < s.CT)
        for o in [s.h.root, s.w] + list(s.w.children) + s.L + [k for k in s.h.kids if k.name.endswith('body') or 'suit' in k.name]: o.hide_render = first
        if first: cam([(0, V(-2.1, -5.9, PZ + 2.8), V(0, 0, PZ + 1.74), 56), (.72, V(1.2, -5.6, a + .5), V(0, 0, a), 60), (1.1, V(1.3, -5.3, a + .5), V(0, 0, a), 60)], t, focus=None, fstop=6.3, blur=t < .74, sh=0); look.val('wheel', .20 * ease((t - .72) / .2)); return
        u = t - s.CT; X = s.X + V(.02 * math.sin(2.3 * u), 0, .035 * math.sin(3.1 * u + .6)); dz = .95 * (1 - u / .15) ** 2 * (u < .15) + .13 * abs(math.sin((u - .15) / .16 * math.pi)) * (.15 <= u < .31) - .03 * math.exp(-((u - .15) / .05) ** 2); s.h.put(X + V(0, 0, -.05 * math.exp(-((u - .19) / .05) ** 2))); s.w.location = X + V(0, 0, .90 + dz); s.w.rotation_euler.z = math.radians(-70 + 150 * eout(u / 1.9) + 14 * u)
        look.val('wheel', .26 * ease((u - .78) / .18) * (1 - .55 * ease((u - 1.2) / .5))); cam([(0, s.X + V(1.0, -7.7, 2.8), s.X + V(.40, 0, .42), 56), (d - s.CT, s.X + V(-.6, -6.2, 2.7), s.X + V(.15, 0, .52), 60)], u, focus=X + V(0, -.3, .9), fstop=8, sh=.008)
# ---- the slow press: one simulation in film time shared by s07-s10
class Slow:
    t0 = 13.45
    def __init__(s, dt=1 / 240):
        K = [(0, REST + .42), (.45, REST + .10), (.60, REST), (.95, REST - .02), (2.40, .40), (3.15, .06), (3.60, -.12), (3.85, DOWN), (7.62, DOWN), (7.82, -.05), (8.8, .30), (9.45, .62), (9.93, REST)]; X = np.arange(0, 10, dt); s.dt = dt; F = np.array([next((a[1] + (b[1] - a[1]) * ease((x - a[0]) / (b[0] - a[0])) for a, b in zip(K, K[1:]) if x <= b[0]), K[-1][1]) for x in X]); i = int(7.62 / dt)
        A = mech.solve(F[:i], dt, 75, 4.0, 0.0); B = mech.solve(F[i:], dt, 19.5, 1.6, A[-1][0], A[-1][1]); s.r = np.concatenate([A, B]); s.F = F
    def at(s, film): i = min(len(s.r) - 1, max(0, int(round((film - s.t0) / s.dt)))); return tuple(s.r[i])
SL = None
def slow(t):
    global SL
    SL = SL or Slow(); return SL.at(t)
C = PZ + RL                                          # lowest tooth of the sleeve, in the room
class mechshot(Shot):
    z = .3; k = {}
    def build(s): s.r = stage(False, True); lights(.55); macro(C + s.z, **s.k)
    ar = ()
    def arr(s, u, t, a0, a1, z, **k):
        for o in s.ar: bpy.data.objects.remove(o)
        s.ar = world.arrow(u, a0, a1, z, **k) if u > .02 else ()
class s07(mechshot):
    """the button's crown comes down on the wheel and pushes it along the rails"""
    z = .7
    def frame(s, t, d): s.r.p.state(*slow(13.45 + t)); cam([(0, V(-3.0, -5.2, C + 2.5), V(0, 0, C + 1.05), 52), (d, V(-1.9, -4.6, C + 1.2), V(0, 0, C + .45), 56)], t, focus=V(0, -.38, C + .5), fstop=7, sh=.005)
class s08(mechshot):
    """close: the wing slides out of its rail"""
    k = dict(x=-.35)
    def frame(s, t, d):
        st = slow(15.90 + t); s.r.p.state(*st); look.val('wheel', .30 * ease((t - .5) / .25) * (1 - ease((t - 1.5) / .4))); w = C + st[1] - .12
        cam([(0, V(-1.75, -2.15, w + .62), V(.02, -.30, w + .08), 74), (d, V(-1.30, -2.30, w + .16), V(.05, -.30, w + .02), 74)], t, focus=V(0, -.42, w), fstop=9, sh=.003)
class s09(mechshot):
    """from below: the slanted feet of the sleeve, like slides"""
    def frame(s, t, d): s.r.p.state(*slow(18.0 + t)); look.val('sleeve', .22 * ease((t - .62) / .3) * (.75 + .25 * math.cos(5 * t)) * (1 - ease((t - 2.4) / .3))); cam([(0, V(1.9, -3.1, C - 2.0), V(0, 0, C + .05), 60), (d, V(-1.0, -3.2, C - 1.7), V(.02, -.05, C + .08), 66)], t, focus=V(0, -.42, C + .12), fstop=9, sh=.004)
class s10(mechshot):
    """the wheel slides down the slope, turns, locks"""
    def frame(s, t, d):
        st = slow(20.75 + t); s.r.p.state(*st); look.val('wheel', .20 * ease((t - 1.95) / .08) * (1 - ease((t - 2.1) / .4))); s.arr(ease((t - .35) / 1.2), t, 268, 312, C - .72)
        a = math.radians(236 + 74 * ease(t / d)); R = 5.0 - .5 * ease(t / d); cam([(0, V(0, 0, 0), V(0, 0, 0), 50), (d, V(0, 0, 0), V(0, 0, 0), 50)], t); K = (V(R * math.cos(a), R * math.sin(a), C + 1.5 - 1.9 * ease(t / d)), V(0, 0, C - .10), 62); cam([(0, *K)], 0, focus=V(.42 * math.cos(a), .42 * math.sin(a), C), fstop=8, sh=0)
class s11(Shot):
    """the open pen writes on squared paper"""
    def build(s):
        world.table(); s.nb = world.notebook(rot=0, loc=(0, 0, 0)); s.p = parts.Pen(); s.p.state(45, .227, .227 + .1); s.h = world.Hand(curl=dict(index=(30, 34, 20), middle=(46, 48, 30), ring=(56, 60, 40), pinky=(60, 60, 40), thumb=(24, 20, 34))); s.aimed = False; lights(.9); look.area((-4, -5, 5), (0, 0, .4), 1.6, 160, WARM); s.ln = None
        a = np.linspace(0, 1, 900); x = -3.1 + 6.0 * a; s.path = np.stack([x + .34 * np.sin(2 * np.pi * 7.5 * a), .52 * np.sin(2 * np.pi * 7.5 * a + 1.45) * (1 - .2 * np.sin(9 * a)) + .5 + .10 * np.sin(5 * a), 0 * a + .378], 1)
    AX = Vector((.42, -.50, .78)).normalized()
    def grip(s, e, ax):
        """the index finger lies along the pen, its pad on the rubber; up = side of the pen it rests on"""
        if not s.aimed:
            F = [float(x) for x in os.environ.get('GR', '4,15,3.5').split(',')]; u = (Vector((0, 0, 1)) - ax * ax.z).normalized(); w = ax.cross(u); a, b = math.radians(F[0]), math.radians(F[1]); s.side = u * math.cos(a) + w * math.sin(a); s.up = F[2]
            s.h.aim(tuple(-ax * math.cos(b) - s.side * math.sin(b)), tuple(-s.side)); v = s.h.v; tip = np.array(s.h.bone('index_03', True)); m = v[np.linalg.norm(v - tip, axis=1) < 1.5]; s.h.low = m[np.argmin(m @ np.array(s.side))]; s.aimed = True
        s.h.put(Vector(e) + ax * s.up + s.side * .56)
    def frame(s, t, d):
        u = min(1, max(.012, (t - .25) / 4.2)) ** .9; n = max(4, int(u * 899)); q = s.path[:n]
        if s.ln: bpy.data.objects.remove(s.ln)
        s.ln = world.tube('ln', q + V(0, 0, .0), .026, 'inkline', 8); s.ln.scale.z = .12; s.ln.location.z = .378 * .88; e = s.path[n - 1]; ax = s.AX; R = Vector((0, 0, 1)).rotation_difference(ax).to_matrix().to_4x4(); tip = s.p.LIFT + .227 - REST; s.p.root.matrix_world = Matrix.Translation(Vector(e) + Vector((0, 0, .012))) @ R @ Matrix.Rotation(.6, 4, 'Z') @ Matrix.Translation((0, 0, -tip)); s.grip(e, ax)
        A_ = [float(q) for q in os.environ.get('S11', '-10,-2.4,6.8,-7.5,-3.6,8.3').split(',')]; cam([(0, V(*A_[:3]), V(-.9, -.5, 2.1), 46), (d, V(*A_[3:]), V(2.0, -.7, 2.3), 44)], t, focus=Vector(e) + ax * 1.5, fstop=20, sh=.008)          # the tip, the grip and the finger are all sharp
class s12(Shot):
    """the same finger, the same press, on an open pen: seen from the other side, tip and button in one frame"""
    def build(s): s.r = stage(True); lights(); s.a = Sim([1.02], 2.4, f0=45.0)
    def frame(s, t, d): push(s.r, s.a, t, .8); cam([(0, V(-9.5, -29, 5.5), V(.3, 0, 8.8), 52), (d, V(-6.0, -25, 7.0), V(.35, 0, 9.4), 52)], t, focus=V(0, 0, 9), fstop=5.6)
RIBS = tuple(map(int, os.environ.get('RIBS', '8,9,10').split(',')))
class s13(mechshot):
    """second press: the wheel leaves the shallow notch and turns a little more"""
    z = .3
    def build(s): s.r = stage(False, True, ribs=RIBS); lights(.55); macro(C + .5, 1.15); s.a = Sim([.12], 2.8, f0=-45.0, dn=.62, hold=.38, up=1.25, rate=62, lift=2.2)
    def frame(s, t, d): st = s.a.at(t); s.r.p.state(*st); s.arr(ease((t - .55) / 1.1), t, 228, 270, C - .62, r=.64); cam([(0, V(-2.3, -3.6, C + 3.5), V(-.02, -.12, C + .12), 72), (d, V(-.7, -3.5, C + 2.9), V(.0, -.12, C + .0), 76)], t, focus=V(0, -.35, C + .1), fstop=9, sh=.004)
class s14(Shot):
    """inside the barrel, looking up: the four wings swing under the four open rails"""
    def build(s):
        s.r = stage(False, True, nb=False, stand=False); lights(.5); c = V(0, 0, C); look.area(c + V(-1.6, -2.6, -2.2), c, .9, 34, WARM); look.area(c + V(1.9, -1.5, -1.6), c, .7, 12, COLD); look.area(c + V(0, -3.4, 1.2), c, 1.2, 20, WARM)
        for o in list(s.r.p.rf.children) + [s.r.p.sp.o, s.r.p.nose]: o.hide_render = True
    def frame(s, t, d):
        f = 57.5 + 32.5 * ease((t - .35) / 1.25); z = min(mech.at(mech.RG, min(f, 78)), .20); s.r.p.state(f, z - .03, REST); g = ease((t - 1.75) / .3); look.val('wheel', .25 * g)
        cam([(0, V(1.5, -2.6, C - 3.3), V(.02, -.04, C + .05), 60), (d, V(.25, -1.25, C - 3.9), V(0, -.03, C + .05), 68)], t, focus=V(0, -.1, C - .1), fstop=20, sh=.004)
class s15(Shot):
    """the spring throws everything up: the whole open pen, tip goes in"""
    def build(s): s.r = stage(False, True); lights(.9); macro(PZ + 4.5, 2.6, 2.2, 3)
    def frame(s, t, d):
        K = [(0, .02), (.12, .0), (.60, -.04), (.72, REST + .05), (.80, REST - .03), (.88, REST), (9, REST)]; z = next((a[1] + (b[1] - a[1]) * ease((t - a[0]) / (b[0] - a[0])) for a, b in zip(K, K[1:]) if t <= b[0]), REST); s.r.p.state(90, z, z)
        cam([(0, V(4.5, -19, PZ + 7.5), V(.1, 0, PZ + 5.6), 50), (d, V(-2.5, -17, PZ + 5.5), V(0, 0, PZ + 5.4), 50)], t, focus=V(0, 0, PZ + 5), fstop=8, sh=.008)
class s16(Shot):
    """steady clicks, finger and wheel in one picture: an eighth of a turn each time"""
    P = [.55, 1.42, 2.05, 2.62, 3.40]
    def build(s): s.r = stage(True, True); lights(.8); macro(C + .4, 1.1); macro(C + 3.0, .35, .6, .5); s.a = Sim(s.P, 4.4, dn=.10, hold=.06, up=.16, rate=420, lift=9)
    def frame(s, t, d): push(s.r, s.a, t, .35); cam([(0, V(-4.2, -13.6, C + 4.6), V(.35, 0, C + 2.75), 56), (d, V(3.4, -11.6, C + 3.6), V(.35, 0, C + 2.45), 56)], t, focus=V(0, -.4, C + 1.6), fstop=8, sh=.008)
class s18(Shot):
    """eight clicks, one whole turn; then the camera shoots up to the button: back to the first picture"""
    def build(s):
        s.r = stage(True, True); lights(.6); macro(C - .1, 1.1); s.P = [.22 + .34 * i for i in range(8)]; s.a = Sim(s.P, 4.4, dn=.07, hold=.04, up=.10, rate=700, lift=12)
        for o in s.r.p.sl.children: o.hide_render = True
    def frame(s, t, d):
        push(s.r, s.a, t, .3); e = d - .40; w = t > e; a = V(-1.5, -2.45, C - 1.75), V(0, 0, C + .12), 40; b = V(.9, -2.75, C - 1.15), V(0, 0, C + .16), 40
        cam([(0, *a), (e, *b), (d - .04, V(3.1, -11.5, TOP + 1.7), V(.45, 0, TOP - .75), 52)], t, focus=None if w else V(0, -.4, C + .1), fstop=8, blur=w, sh=0 if w else .004)
def begin(sh, w, smp): look.reset(); look.materials(); world.extra(); look.settings(w, w * 16 // 9, smp, float(os.environ.get('THR', .05))); return globals()[sh]()
def shot(n): return next(s for s in SHOTS if s[0] == n)
if __name__ == '__main__':
    O, WD, SMP, job, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], [q for q in sys.argv[5].split() if q != 's17'] or [s[0] for s in SHOTS if s[0] != 's17']; still = len(sys.argv) > 6; os.makedirs(O, exist_ok=True); k, n = map(int, job.split('/')); LIM = float(os.environ.get('LIMIT', 999)); STEP = int(os.environ.get('STEP', 1)); todo = []
    for nm in names:
        nm, *rg = nm.split(':'); nm, *at = nm.split('@'); s = shot(nm); f0, f1 = round(s[1] * FPS), round(min(s[2], LIM) * FPS)
        if rg: a, b = map(int, rg[0].split('-')); f0, f1 = max(f0, a), min(f1, b + 1)
        if still: u = float(at[0]) if at else s[3]; todo.append((nm, f0 + round((f1 - f0 - 1) * u), f'{nm}{"_" + at[0] if at else ""}.png'))
        else: todo += [(nm, f, f'f{f:04d}.png') for f in range(f0, f1) if f % STEP == 0 and not DROP[0] <= f < DROP[1]]
    if still: todo = todo[k::n]
    else: cw = np.cumsum([COST.get(x[0], 30) for x in todo]); todo = [x for x, w in zip(todo, cw) if min(n - 1, int((w - .5) / cw[-1] * n)) == k]
    cur = None
    for nm, f, fn in todo:
        if nm != cur: SH = begin(nm, WD, SMP); cur = nm
        s = shot(nm); t0 = time.time(); look.S.render.use_motion_blur = False; look.S.cycles.seed = f; SH.frame(f / FPS - s[1], s[2] - s[1]); look.render(f'{O}/{fn}'); print(nm, f, f'{time.time() - t0:.1f}s', flush=True)
