# "היא לובשת את החבר שלה": all shots.   python3 film.py OUTDIR WIDTH SAMPLES JOB/NJOBS "shots" [still]
# still = one key frame per shot; otherwise every frame at 30 fps, frames split over the jobs
import sys, os, time, json, math, numpy as np
D0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D0)
import look, rig, creature as c, bpy
from sdf import sstep, catmull
from mathutils import Vector
W = json.load(open(f'{D0}/words.json')); FPS = 30; HEAD, INS, SPL = .10, 2.30, 28.55       # follow card goes in after "גם הוא אוכל"
T = lambda v: v + HEAD + (INS if v > SPL else 0)
A = np.array; J = c.MAIN.j.astype(float); MR = c.MAIN.R.astype(float); MD = -MR[:, 0]
#        name    start    end      still at (share of the shot)
SHOTS = [('s01', 0, T(5.12), .33), ('s03', T(5.12), T(8.45), .55), ('s04', T(8.45), T(11.90), .5), ('s05', T(11.90), T(13.2), .45), ('s06', T(13.2), T(15.38), .5),
         ('s07', T(15.38), T(17.45), .5), ('s08', T(17.45), T(19.0), .5), ('s09', T(19.0), T(24.15), .75), ('s10', T(24.15), T(26.55), .8), ('s11', T(26.55), T(28.6), .075),
         ('s12', T(28.6), T(33.3), .37), ('s13', T(33.3), T(37.28), .22), ('s14', T(37.28), T(40.45), .6), ('s15', T(40.45), T(42.70), .6), ('s16', T(42.70), T(45.32), .6), ('s17', T(45.32), T(49.65), .3), ('s18', T(49.65), T(51.6), .9)]
END = SHOTS[-1][2]
COST = dict(s01=170, s03=45, s04=55, s05=70, s06=215, s07=110, s08=140, s09=240, s10=230, s11=135, s12=280, s13=220, s14=215, s15=165, s16=190, s17=165, s18=165)          # seconds per frame, 1080 wide
SMPX = dict(s01=14, s07=12, s08=13, s11=13, s17=14, s18=14)          # shots of rough hide need fewer samples than his translucent skin (steady.py averages five frames anyway)
def ease(u): u = min(1, max(0, u)); return u * u * u * (u * (u * 6 - 15) + 10)
def keys(K, t):
    """K = [(time, loc, target, lens)]: smooth travel between the keys"""
    if t <= K[0][0]: return K[0][1:]
    for a, b in zip(K, K[1:]):
        if t <= b[0]: e = ease((t - a[0]) / (b[0] - a[0])); return tuple(A(x, float) * (1 - e) + A(y, float) * e for x, y in zip(a[1:], b[1:]))
    return K[-1][1:]
def fly(P, G, L, u):
    """one continuous curved move through the points (no stop at each key); u = 0..1"""
    q = np.concatenate([catmull([tuple(x) for x in P], 201), catmull([tuple(x) for x in G], 201)], 1); i = min(1, max(0, u)) * 200; a = int(min(199, i)); v = q[a] * (1 - i + a) + q[a + 1] * (i - a); return v[:3], v[3:], float(np.interp(u, np.linspace(0, 1, len(L)), L))
def hand(t, a=.006): return a * A([math.sin(1.3 * t) + .5 * math.sin(2.9 * t + 1), math.sin(1.1 * t + 2) + .4 * math.sin(3.3 * t), math.sin(.9 * t + 4) + .5 * math.sin(2.3 * t + 3)])
def cam(K, t, focus=None, fstop=4.0, blur=False, shake=.006, roll=0.0):
    """with blur the camera is keyed on the neighbouring frames, so a whip move really smears"""
    if not blur:
        o = look.S.camera
        if o: o.animation_data_clear(); o.data.animation_data_clear(); o.rotation_mode = 'XYZ'          # or the keys of the last blurred frame would win
        p, g, l = keys(K, t); look.camera(p + hand(t, shake), g, float(l), focus, fstop, roll); return
    o = look.S.camera or look.camera((0, 0, 0), (1, 0, 0)); o.animation_data_clear(); o.data.animation_data_clear(); o.rotation_mode = 'QUATERNION'; last = None
    for df in (-1, 1, 0):
        p, g, l = keys(K, max(0, t + df / FPS)); d = Vector(g) - Vector(p + hand(t + df / FPS, shake)); q = d.to_track_quat('-Z', 'Y')
        if df == 0: o.data.lens = float(l); o.data.sensor_fit = 'VERTICAL'; o.data.sensor_height = 36; o.data.clip_start = .01; o.data.dof.use_dof = fstop > 0; o.data.dof.focus_distance = (Vector(focus) - Vector(p)).length if focus is not None else d.length; o.data.dof.aperture_fstop = max(.1, fstop)
        o.location = p + hand(t + df / FPS, shake); o.rotation_quaternion = q if last is None or q.dot(last) > 0 else -q; last = o.rotation_quaternion.copy()
        o.keyframe_insert('location', frame=10 + df); o.keyframe_insert('rotation_quaternion', frame=10 + df)
    look.S.frame_set(10); look.S.render.use_motion_blur = True
def lights(k=1.0, warm=440, rim=360, fill=60, under=130):
    look.area((2.6, -3.6, 3.4), (0, 0, 0), 1.6, warm * k, (1.0, .80, .60)); look.area((-3.0, 2.6, 3.0), (0, 0, .1), 1.8, rim * k, (.45, .78, 1.0)); look.area((-2.2, -3.2, -2.4), (0, 0, -.4), 2.6, fill * k, (.30, .62, .85)); look.area((2.4, 2.8, -1.6), (0, 0, -.5), 1.4, under * k, (.40, .75, 1.0))
def join_light(p=16): look.area(tuple(J + A([1.0, -1.5, .1])), tuple(J + MD * .25), .55, p, (1.0, .78, .62))
H = float(os.environ.get('H', .007)); GY = float(os.environ.get('GY', -35))
V_ = lambda *a: A(a, float)
MC = J + MD * .30                                   # centre of the hanging male
class Shot:
    def __init__(s): s.build()
    def frame(s, t, d): pass                         # t = seconds since the start of the shot, d = its length
MACRO = (J + V_(.42, -1.25, -.42), J + MD * .22, 50); WIDE = (V_(3.5, -7.3, -1.60), V_(.10, 0, -.17), 40)
class s01(Shot):
    """starts on the lump, whips back to the whole female, then dives to the belly and circles him"""
    def build(s): s.f = rig.Female(h=H); lights(); join_light(); look.snow(WIDE[0], WIDE[1], 520, near=1.0)
    K = [(0, *MACRO), (.12, *MACRO), (.62, *WIDE), (2.20, V_(1.7, -7.3, -1.05), V_(.06, 0, -.16), 41.5), (3.15, J + V_(1.45, -2.05, -.05), J + MD * .30, 56), (5.45, J + V_(-1.20, -1.70, -.55), J + MD * .30, 58)]
    def frame(s, t, d):
        s.f.pose(t + .4, jaw=1.5 - 7.5 * ease((t - .75) / .6) + 13 * ease((t - 1.40) / .45) - 12 * ease((t - 2.0) / .5) + 8 * ease((t - 2.55) / .45), mal=1 + 1.1 * ease((t - 2.9) / .4), gaze=(16 * math.sin(2.0 * t + .4), 5 * math.sin(1.3 * t)), mgaze=(24 * math.sin(1.7 * t), 8 * math.sin(2.6 * t)))
        cam(s.K, t, focus=(J + MD * .2 if t < .3 or t > 2.9 else V_(.45, -.6, .0)), fstop=5.6 if t > 2.8 or t < .3 else 9, blur=t < .75 or 2.2 < t < 3.2)
class s03(Shot):
    """pitch dark: he swims in from the left, slows down, looks around"""
    def build(s): s.m = rig.FreeMale(h=.004, mouth=.55); s.k = look.area((1.1, -1.7, 1.6), (0, 0, 0), .5, 30, (1.0, .82, .66)); look.area((-1.1, 1.2, 1.2), (0, 0, .05), .7, 48, (.45, .80, 1.0)); look.area((-.8, -1.2, -1.2), (0, 0, 0), 1, 5, (.3, .62, .85)); look.snow((.6, -3.1, .1), (0, 0, 0), 420, 5, .5, 9, .0022)
    def frame(s, t, d):
        e = 1 - (1 - min(1, t / 1.5)) ** 3; x = -1.42 + 1.34 * e + .10 * max(0, t - 1.2); amp = 1.25 - .8 * ease((t - .5) / 1.0); look_ = ease((t - 1.05) / .50) - 1.75 * ease((t - 1.95) / .60)
        s.m.pose(t, loc=(x, 0, .02 * math.sin(2 * t)), fwd=(1, -.12 - .95 * look_, .08 + .10 * math.sin(1.4 * t) + .25 * ease((t - 2.3) / .8)), gaze=(30 * math.sin(4.5 * t), 14 * math.sin(3.1 * t)), amp=amp, freq=8.5, turn=.55 * (ease((t - 1.05) / .5) * (1 - ease((t - 1.45) / .4)) - ease((t - 1.95) / .5) * (1 - ease((t - 2.5) / .5))), roll=10 * look_)
        cam([(0, V_(-.35, -3.4, .02), V_(-.42, 0, .03), 57), (1.5, V_(.55, -3.3, .08), V_(-.12, 0, .02), 57), (d, V_(1.45, -3.05, .16), V_(.04, 0, .05), 50)], t, focus=(x + .25, -.1, .03), fstop=7, shake=.004)
class s04(Shot):
    """over his shoulder: far above, a black shape with a tiny lamp"""
    def build(s):
        s.f = rig.Female(males=(), h=.016, key='bare'); s.root = bpy.data.objects.new('fr', None); look.S.collection.objects.link(s.root)
        for o in [q[0] for q in s.f.P] + s.f.eyes + [s.f.glow]: o.parent = s.root
        s.root.location = (2.0, 13.5, 6.3); s.root.rotation_euler = (0, math.radians(-8), math.radians(-14)); s.root.scale = (1.05,) * 3; s.f.glow.data.energy = 200; look.simple("esca", (.6, .8, .75), .4, 0, (.45, 1, .9), 14); [q.data.materials.__setitem__(0, look.M['esca']) for q in s.f.lure[2:3] + s.f.lure[4:]]
        s.m = rig.FreeMale(h=.004, mouth=.6); look.area((1.3, -1.5, 1.4), (0, 0, 0), .5, 26, (1.0, .82, .66)); look.area((-1.0, 1.4, 1.2), (0, 0, .05), .7, 60, (.45, .80, 1.0)); look.area((1.6, 1.5, 1.3), (0, .2, 0), .5, 20, (1.0, .84, .68)); look.area((.2, 2.6, 1.0), (0, .3, 0), .3, 9, (.40, 1.0, .86)); look.area((-.8, -1.2, -1.2), (0, 0, 0), 1, 4, (.3, .62, .85)); look.snow((-.2, -2.6, -.35), (.15, 2, .75), 420, 6, .5, 9, .0022)
    def frame(s, t, d):
        see = ease((t - .55) / .35); go = ease((t - 2.15) / 1.2)
        s.root.location = (.70 + .10 * t, 13.5, 6.2 + .10 * math.sin(t)); s.f.pose(t, jaw=-6 * ease((t - 1.6) / .5) + 9 * ease((t - 2.4) / .5)); s.f.glow.data.energy = 200
        s.m.pose(t, loc=(.04 * math.sin(.9 * t) + .06 * go, .04 * t + .42 * go, -.10 + .03 * math.sin(1.7 * t) + .16 * go), fwd=(.62 - .42 * see + .10 * math.sin(1.5 * t), 1, -.10 + .42 * see), gaze=(24 * math.sin(6 * t) * (1 - see), 16 * see), amp=.55 + .35 * go, freq=5.0 + 0 * go, turn=.30 * math.sin(1.3 * t + .5) * (1 - .6 * go), roll=8 * math.sin(1.4 * t))
        q, g, l = fly([(1.05, 1.62, -.02), (1.50, .95, -.10), (1.42, -.75, -.30), (.62, -2.35, -.52), (.10, -2.75, -.62)], [(.06, .20, -.06), (.02, .30, -.04), (.04, .36, .03), (.12, .56, .28), (.16, .66, .40)], [54, 50, 44, 43, 45], .04 * t / d + .96 * ease((t - .35) / (d - .75))); cam([(0, q, g, l)], t, focus=(.02, .16, -.05), fstop=9, shake=.005)
class s05(Shot):
    """he shoots toward her"""
    def build(s):
        s.f = rig.Female(males=(), h=.014, key='bare2'); s.root = bpy.data.objects.new('fr', None); look.S.collection.objects.link(s.root)
        for o in [q[0] for q in s.f.P] + s.f.eyes + [s.f.glow]: o.parent = s.root
        s.root.location = (2.75, 2.6, 1.95); s.root.rotation_euler = (0, 0, math.radians(-4)); look.area((5.2, -1.6, 5.0), (3.0, 2.4, 2.0), 1.5, 520, (1.0, .80, .62)); look.area((-.6, 6.2, 5.0), (3.0, 2.6, 2.4), 1.8, 420, (.45, .78, 1.0)); s.goal = V_(2.75, 2.6, 1.95) + J + MD * .46
        s.m = rig.FreeMale(h=.004, mouth=.8, scale=.84); look.area((1.0, -1.7, 1.4), (0, 0, 0), .6, 30, (1.0, .82, .66)); look.area((-1.0, 1.4, 1.4), (0, 0, .05), .7, 50, (.45, .80, 1.0)); look.snow((-.2, -3.0, -.2), (.6, 2, .8), 420, 6, .5, 9, .0022)
    def path(s, u): e = u ** 1.55; return V_(-.75, -.10, -.62) * (1 - e) + s.goal * e + V_(.10, 0, -.14) * math.sin(math.pi * min(1, u * 1.6)) * (u < .625)
    def frame(s, t, d):
        u = t / d; s.f.pose(t, jaw=1.5); p = s.path(u); s.m.pose(t, loc=tuple(p), fwd=tuple(s.path(min(1, u + .04)) - s.path(max(0, u - .04)) + V_(.02, .02, .02)), amp=.75, freq=24); r = s.m.root; r.animation_data_clear(); L = [(k, s.path(min(1.05, max(0, u + k / FPS / d)))) for k in (-1, 1, 0)]
        for k, q in L: r.location = q; r.keyframe_insert('location', frame=10 + k)
        e = ease(u); o = V_(-.45, -2.55, -.30) * (1 - e) + V_(-.75, -2.55, -.75) * e; K = [(k, s.path(max(0, min(1.05, u + k / FPS / d - .05)))) for k in (-1, 0, 1)]
        lead = V_(.42, .10, .34) * (1 - e) + V_(.34, .20, .46) * e
        cam([(t + k / FPS, q + o + V_(0, 0, 0), q + lead, 40 - 4 * e) for k, q in K], t, focus=tuple(p), fstop=9, blur=True)
class s06(Shot):
    """the bite: his jaws sink into her belly, the eye rolls, the camera circles"""
    def build(s): s.f = rig.Female(males=(c.main_at(.10),), h=H, key='bite10'); lights(); join_light(18); look.snow(J + V_(.8, -2.2, -.3), J, 200, 3, .6, 6)
    def frame(s, t, d):
        tug = math.exp(-3.5 * t) * math.sin(22 * t) * 2.2; s.f.pose(t * 1.3 + 1, gaze=(0, 0), mgaze=(17 * math.sin(4.2 * t + 1.2), 12 * math.sin(3.1 * t)), mal=1.5 + tug); q = J + MD * .20
        cam([(0, J + V_(-.55, -1.60, -.40), q, 50), (.22, J + V_(-.35, -1.30, -.30), q, 58), (d, J + V_(.75, -1.25, -.12), q, 62)], t, focus=J + MD * .15 + V_(0, -.1, 0), fstop=9, shake=.008)
class s07(Shot):
    """how big she is next to him"""
    def build(s): s.f = rig.Female(males=(c.main_at(.10),), h=H, key='bite10'); lights(); look.snow((2.2, -7.2, .2), (0, 0, 0), 520, 8, 1.0)
    def frame(s, t, d): s.f.pose(t + 2, jaw=2 * math.sin(2 * t), gaze=(10, 0)); cam([(0, V_(1.3, -6.2, -.9), V_(.24, 0, -.28), 41), (d, V_(3.2, -8.5, .55), V_(.18, 0, -.12), 37)], t, focus=(.2, -.7, 0), fstop=9)
class s08(Shot):
    """she only glances down"""
    def build(s): s.f = rig.Female(males=(c.main_at(.10),), h=H, key='bite10'); lights(); look.snow((4.4, -3.4, .2), (.8, 0, .4), 320, 9, 1.0)
    def frame(s, t, d): g = ease((t - .25) / .22) - ease((t - .95) / .25); s.f.pose(t + 3, jaw=2.5 * math.sin(2.4 * t), gaze=(-26 * g, -34 * g)); cam([(0, V_(3.9, -4.2, .70), V_(.84, -.05, .46), 56), (d, V_(4.1, -3.6, .62), V_(.92, -.05, .50), 61)], t, focus=(.75, -.6, .5), fstop=8)
class Melt(Shot):
    """per frame rebuild of the skin around the join, so the two bodies really run together"""
    n = int(os.environ.get('MELTN', 42))
    def body(s, m, eye=0.0, key='melt'):
        k = round(m, 3); e = round(eye, 3)          # a new skin for every frame: steps would show as small jumps
       
        for o in list(look.S.collection.objects):
            if o.get('fish'): bpy.data.objects.remove(o)
        f = rig.Female(males=(c.main_at(k, e),), h=H, key=f'{key}{k:.3f}_{e:.3f}')
        for o in [q[0] for q in f.P] + f.eyes + [f.glow]: o['fish'] = 1
        return f
class s09(Melt):
    def build(s): lights(); join_light(18); look.snow(J + V_(.8, -2.2, -.3), J, 200, 3, .6, 6)
    def frame(s, t, d):
        m = .10 + .90 * ease((t - .55) / (d - 1.7)); f = s.body(m); b = lambda a, c: ease((t - a) / .15) * (1 - ease((t - c + .3) / .3)); tug = b(2.95, 3.75) + .8 * b(4.05, 4.75); f.pose(t + 1, mgaze=(26 * math.sin(3 * t) * (1 - ease((t - 2.6) / .6)) + GY * (ease((t - 2.6) / 1.0) - ease((t - d + .45) / .4)) + 9 * math.sin(9 * t) * tug, 18 * math.sin(2.2 * t) * (1 - .5 * tug)), mal=1.3 - .5 * m, tug=tug); q = J + MD * .14
        cam([(0, V_(2.4, -4.6, -1.0), J, 46), (.7, J + V_(.95, -1.35, -.25), q, 60), (3.0, J + V_(.10, -1.38, -.20), q, 60), (d, J + V_(-.60, -1.75, -.12), J + MD * .20, 55)], t, focus=J + MD * .10 + V_(0, -.12, 0), fstop=9, blur=t < .7)
class s10(Shot):
    """skin turns to glass: her arteries grow into him"""
    def build(s): s.f = rig.Female(h=H); look.xray_faces(s.f.body, J + MD * .22, 1.02); s.v = s.vess(); lights(.75); join_light(12); look.snow(J + V_(.8, -2.2, -.3), J, 200, 3, .6, 6)
    def vess(s): v, f, al = c.vessels(); o = s.f.add('ves', (v, f), 'vessel', along=al); return o
    def frame(s, t, d):
        look.xray(ease(t / .45), J + MD * .22, 1.02); look.val('vessel', 'grow', -.05 + 1.15 * min(1, max(0, (t - .15) / (d * .62)))); look.val('vessel', 'phase', 1.5 * t); s.f.pose(t + 1.6, mal=.8, mgaze=(10 * math.sin(3 * t), 0)); q = J + MD * .20
        cam([(0, J + V_(-.60, -1.75, -.12), q, 55), (d, J + V_(.55, -1.95, -.35), q + V_(0, 0, .02), 52)], t, focus=J + MD * .2 + V_(0, -.1, 0), fstop=7)
class s11(Shot):
    """a small fish follows the lamp, she snaps, the pulse runs down to him"""
    def build(s):
        s.f = rig.Female(h=H); look.xray_faces(s.f.body, J + MD * .22, 1.0); s10.vess(s); lights(); join_light(10); (v, f), r, m = c.prey(); s.p = [look.mesh('p0', (v, f), 'silver'), look.mesh('p1', r, 'mfin_ray'), look.mesh('p2', m, 'mfin_mem')]; s.e = [look.mesh('pe', c.ball((.34, sy * .058, .022), .030, 20, 14), 'black') for sy in (-1, 1)]; s.root = bpy.data.objects.new('prey', None); look.S.collection.objects.link(s.root); s.root.scale = (.34,) * 3
        for o in s.p + s.e: o.parent = s.root
        look.snow((4.4, -4.6, .2), (.8, 0, .4), 420, 9, 1.0)
    def frame(s, t, d):
        P = catmull([(2.7, -.55, 1.15), (2.05, -.25, 1.02), (1.62, -.02, .62), (1.15, 0, .28), (.45, 0, .12)], 101); u = min(1, max(0, t / .92)) ** 1.15; i = u * 100; p = P[int(min(100, i))]; q = P[int(min(100, i + 5))] - P[int(max(0, min(100, i - 5)))]; s.root.location = p; s.root.rotation_euler = Vector(q).to_track_quat('X', 'Z').to_euler(); s.root.rotation_euler.z += .16 * math.sin(30 * t)
        gone = t > .98; [setattr(o, 'hide_render', gone) for o in s.p + s.e]; jaw = -9 * ease((t - .35) / .35) + 31 * ease((t - .82) / .12) - 17 * ease((t - 1.25) / .5); look.xray(ease((t - .95) / .3), J + MD * .22, 1.0); look.val('vessel', 'grow', 2); look.val('vessel', 'phase', 1.6 * t); s.f.pose(t + 2, jaw=jaw, gaze=(14, -5))
        cam([(0, V_(3.6, -5.4, .35), V_(.95, 0, .45), 50), (.95, V_(3.4, -5.2, .25), V_(.90, 0, .40), 52), (d, V_(1.6, -4.3, -.95), J + V_(.05, 0, .12), 52)], t, focus=(1.2, -.3, .4) if t < 1.1 else tuple(J), fstop=9)
class s12(Melt):
    """his eye clouds over, shrinks, and the skin closes on it"""
    def build(s): lights(.9); join_light(16)
    def frame(s, t, d):
        e = .42 * ease((t - 2.25) / 1.85) + .58 * ease((t - 3.95) / .6); f = s.body(1.0, e, 'eye'); look.val('eyeM', 'cloud', ease((t - 1.05) / 1.5)); look.val('eyeM', 'film', ease((t - 2.2) / 1.75)); f.pose(t * .8 + 1, mal=.5, mgaze=(17 * math.sin(3.2 * t) * (1 - .8 * ease((t - 1.0) / .8)) + 4 * math.sin(7 * t) * (t < 3), 9 * math.sin(2.3 * t))); p = c.MAIN.wor(c.EYE_M * A([1, -1, 1])); p = A(p, float); n = -MR[:, 1] if (-MR[:, 1])[1] < 0 else MR[:, 1]
        cam([(0, p + V_(.35, -1.45, .02), p + MD * .16, 60), (1.3, p + V_(.10, -.90, .05), p + MD * .03, 72), (d, p + V_(-.18, -.72, .03), p, 80)], t, focus=p + V_(0, -.04, 0), fstop=11, shake=.003)
class s13(Shot):
    """inside him: the gut withers, the big testis stays, the heart keeps beating"""
    def build(s):
        s.f = rig.Female(males=(c.main_at(1.0, 1.0),), h=H, key='blind'); look.xray_faces(s.f.body, J + MD * .50, .66); O = c.organs(); s.O = {}
        for k, m in (('gut', 'gut'), ('liver', 'liver')): v, f = O[k]; s.O[k] = look.mesh(k, (v - v.mean(0), f), m); s.O[k]['c'] = list(map(float, v.mean(0)))
        for k, m in (('testis', 'testis'), ('heart', 'heart')): s.O[k] = look.mesh(k, O[k], m)
        for e in s.f.me: e.hide_render = True
        lights(.7); join_light(14); look.area(tuple(J + V_(-1.2, 1.2, -.9)), tuple(MC), .8, 26, (.5, .85, 1.0)); look.snow(J + V_(.4, -2.2, -.3), J, 200, 3, .6, 6)
    def frame(s, t, d):
        from mathutils import Matrix
        look.xray(ease(t / .4), J + MD * .50, .66); s.f.pose(t + 1, mal=.25, wave=.4); g = 1 - ease((t - 1.0) / .9); b = ease((t - 1.75) / .9)
        for k in ('gut', 'liver'): o = s.O[k]; o.location = o['c']; o.scale = (max(.001, g * (1 if k == 'gut' else 1)),) * 3; o.hide_render = g < .02
        R = Matrix(MR.tolist()).to_4x4(); L = c.MAIN.L; pb = .5 + .5 * math.sin(2 * math.pi * 1.7 * t); beat = 1 + .17 * max(0, math.sin(2 * math.pi * 1.7 * t)) ** 3
        for k, loc, sc in (('testis', (-.02, 0, -.005), max(.12, .30 + .72 * b)), ('heart', (.255, -.012, -.055), 1.25 * beat)): o = s.O[k]; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = R.to_quaternion(); o.scale = (sc * L,) * 3; o.location = c.MAIN.wor(A(loc))
        q = J + MD * .30; cam([(0, J + V_(.25, -2.0, -.42), q, 56), (1.9, J + V_(-.15, -1.75, -.42), q, 58), (d, J + V_(-.45, -1.25, -.34), J + MD * .16, 62)], t, focus=q + V_(0, -.06, 0), fstop=9)
class s14(Shot):
    """'your body': an immune swarm attacks the graft"""
    N = 190
    def build(s):
        s.f = rig.Female(males=(c.main_at(1.0, 1.0),), h=H, key='blind'); [setattr(e, 'hide_render', True) for e in s.f.me]; lights(); join_light(18); vf = [c.cell(), c.cell2()]; rg = np.random.default_rng(4); s.c = []; me = None
        for i in range(s.N):
            kd = int(rg.random() < .22)
            if me is None: me = [look.mesh('cell', q, 'cell') for q in vf]; [setattr(q, 'hide_render', True) for q in me]; me = [q.data for q in me]
            o = bpy.data.objects.new('cell', me[kd]); look.S.collection.objects.link(o)
            a, r = rg.uniform(0, 2 * np.pi), rg.uniform(.05, .80); q = J + MD * rg.uniform(-.12, .62); side = -MR[:, 1] if MR[1, 1] > 0 else MR[:, 1]; up = np.cross(side, MD); tgt = q + up * r * .55 * np.cos(a) + side * .02; tgt = s.onskin(tgt)
            if tgt is None: o.hide_render = True; continue
            s.c.append((o, tgt + V_(rg.normal() * .8, -rg.uniform(.7, 1.9), rg.uniform(.2, 1.5)), tgt, rg.uniform(-.35, .75), rg.choice([.018, .025, .034, .046], p=[.35, .35, .2, .1]), rg.uniform(0, 6, 3)))
    def onskin(s, p):
        """slide along the view direction until the cell touches the skin"""
        if not hasattr(s, 'bv'): from mathutils.bvhtree import BVHTree; v, f, _ = rig.cached(f'blind_{H}', None); st = 1; s.bv = BVHTree.FromPolygons(v.tolist(), f.tolist())
        h = s.bv.ray_cast(Vector(p + V_(0, -1.6, 0)), Vector((0, 1, 0)), 3.0); return A(h[0], float) + V_(0, -.016, 0) if h[0] is not None else None
    def frame(s, t, d):
        s.f.pose(t + 1, mal=.25, wave=.4)
        for o, a, b, dl, r, ph in s.c: u = ease((t - dl) / 1.0 + .12); p = a * (1 - u) + b * u + V_(*(.05 * (1 - u) * np.sin(3 * t + ph))) + V_(*(.007 * np.sin(17 * t + ph * 3))) * u; o.location = p; o.scale = (r * (1 + .08 * math.sin(9 * t + ph[0])),) * 3; o.rotation_euler = ph + t * 1.2
        q = J + MD * .22; cam([(0, J + V_(.55, -2.1, -.12), q, 55), (d, J + V_(.10, -1.75, -.20), q, 58)], t, focus=q + V_(0, -.12, 0), fstop=7, shake=.010)
class s15(Shot):
    """'her body': calm, nothing attacks, he sways on her pulse"""
    def build(s): s.f = rig.Female(males=(c.main_at(1.0, 1.0),), h=H, key='blind'); [setattr(e, 'hide_render', True) for e in s.f.me]; lights(); join_light(16); look.snow(J + V_(.1, -2.2, -.3), J, 200, 3, .6, 6)
    def frame(s, t, d): s.f.pose(t + 1, mal=1.0); q = J + MD * .26; cam([(0, J + V_(.10, -1.75, -.20), J + MD * .22, 58), (d, J + V_(-.55, -2.45, -.45), q, 54)], t, focus=q + V_(0, -.1, 0), fstop=6.3)
class s16(Shot):
    """eight on one female, a research robot drives past with its lamps on"""
    def build(s): s.f = rig.Female(males=tuple(c.EIGHT), h=H, key='eight'); lights(); s.r = rov(); look.snow((-.6, -6.2, -1.2), (-.1, 0, -.1), 420, 8, 1.0)
    def frame(s, t, d):
        s.f.pose(t + 1.2, jaw=2 * math.sin(2 * t)); u = t / d; s.r.location = V_(-1.35 + 1.75 * u, -2.55 + .10 * u, -1.72 + .14 * u); s.r.rotation_euler = (.03 * math.sin(3 * t), .04 * math.sin(2 * t), math.radians(38 + 10 * u))
        cam([(0, V_(-1.5, -7.2, -1.45), V_(-.10, 0, -.36), 38), (d, V_(1.5, -6.8, -.95), V_(-.02, 0, -.32), 38)], t, focus=(-.1, -.7, -.4), fstop=8)
class s17(Shot):
    """her face, then the clingy lump, then back out"""
    def build(s): s.f = rig.Female(h=H); lights(); join_light(12); look.snow((4.4, -4.2, .2), (.8, 0, .2), 420, 9, 1.0)
    def frame(s, t, d):
        s.f.pose(t + .2, jaw=3 * math.sin(2.2 * t), gaze=(-20 * ease((t - .5) / .3) + 24 * ease((t - 2.9) / .3), -22 * ease((t - .5) / .3) + 22 * ease((t - 2.9) / .3)), mal=1.4)
        cam([(0, V_(4.3, -3.9, .45), V_(1.0, 0, .56), 52), (1.35, V_(4.5, -3.7, .35), V_(1.02, 0, .54), 54), (2.0, J + V_(.65, -2.0, -.30), J + MD * .26, 56), (2.95, J + V_(.45, -1.8, -.30), J + MD * .26, 58), (3.6, V_(4.4, -4.3, .1), V_(.80, 0, .30), 52), (d, V_(4.2, -4.4, .0), V_(.75, 0, .25), 52)], t, focus=tuple(J + MD * .2 + V_(0, -.1, 0)) if 1.7 < t < 3.3 else (1.0, -.5, .4), fstop=7, blur=1.3 < t < 2.1 or 2.9 < t < 3.7)
class s18(Shot):
    """slides down her side and stops exactly on the first picture of the film"""
    def build(s): s.f = rig.Female(h=H); lights(); join_light(); look.snow(WIDE[0], WIDE[1], 520, near=1.0)
    def frame(s, t, d): b = (d - t); s.f.pose(.4 - b, jaw=2.5 * math.sin(-1.9 * b), gaze=(16 * math.sin(-2.0 * b + .4), 0), mgaze=(24 * math.sin(-1.7 * b), 0)); cam([(0, V_(2.9, -3.9, -.35), V_(.55, -.2, -.15), 52), (d * .82, *MACRO), (d, *MACRO)], t, focus=tuple(J + MD * .2), fstop=5.6)
def rov():
    """small research robot: float block, tube frame, thrusters, dome camera, two lamps"""
    root = bpy.data.objects.new('rov', None); look.S.collection.objects.link(root); L = []
    def rb(c0, s, r, mat, bev=.03):
        me = bpy.data.meshes.new('b'); import bmesh; b = bmesh.new(); bmesh.ops.create_cube(b, size=1); [setattr(v, 'co', Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))) for v in b.verts]; bmesh.ops.bevel(b, geom=b.edges[:], offset=bev, segments=4, profile=.6, affect='EDGES'); b.to_mesh(me); b.free(); [setattr(p, 'use_smooth', True) for p in me.polygons]; a = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); [setattr(a.data[i], 'vector', v.co) for i, v in enumerate(me.vertices)]; me.materials.append(look.M[mat]); o = bpy.data.objects.new('b', me); look.S.collection.objects.link(o); o.location = c0; L.append(o)
    tb = lambda P, r, mat, n=14: L.append(look.mesh('t', c.sweep(P, r, n), mat))
    rb((0, 0, .16), (.62, .34, .15), 0, 'yellow', .055); rb((0, 0, .245), (.30, .06, .03), 0, 'black', .012)
    for y in (-.15, .15):
        tb(catmull([(-.30, y, .10), (-.31, y, -.15), (-.27, y, -.19), (.27, y, -.19), (.31, y, -.15), (.30, y, .10)], 60), .013, 'black'); tb([(-.31, y, -.03), (.31, y, -.03)], .010, 'black')
        for x in (-.31, 0, .31): tb([(x, y, .10), (x, y, -.185)], .010, 'steel')
        tb([(.30, y, .02), (.40, y, .02)], .040, 'black', 24); L.append(look.mesh('l', c.ball((.402, y, .02), (.012, .033, .033), 20, 12), 'lamp'))
        tb([(-.38, y * .8, -.02), (-.24, y * .8, -.02)], .062, 'black', 26); tb([(-.385, y * .8, -.02), (-.37, y * .8, -.02)], .022, 'steel')
        for k in range(3): a = k * 2.094; tb([(-.375, y * .8, -.02), (-.37, y * .8 + .05 * math.cos(a), -.02 + .05 * math.sin(a))], [.012, .016], 'yellow', 8)
    tb([(-.16, 0, -.08), (.20, 0, -.08)], .072, 'steel', 30); L.append(look.mesh('d', c.ball((.20, 0, -.08), .070, 30, 20), 'glass')); tb([(.08, 0, -.08), (.10, 0, -.08)], .078, 'black', 30); tb([(-.1, 0, -.08), (-.08, 0, -.08)], .078, 'black', 30)
    tb(catmull([(-.20, 0, .24), (-.35, .05, .55), (-.75, -.05, 1.0), (-1.5, .1, 1.5), (-2.6, .3, 2.4)], 60), .011, 'yellow', 8)
    tx = bpy.data.curves.new('nm', 'FONT'); tx.body = 'the.dan.studio'; tx.size = .082; tx.align_x = 'CENTER'; tx.align_y = 'CENTER'; tx.extrude = .0006; o = bpy.data.objects.new('nm', tx); look.S.collection.objects.link(o); o.data.materials.append(look.M['black']); o.location = (0, -.1712, .162); o.rotation_euler = (math.pi / 2, 0, 0); L.append(o)
    for y in (-.15, .15): sp = bpy.data.lights.new('s', 'SPOT'); sp.energy = 26; sp.spot_size = .9; sp.spot_blend = .7; sp.shadow_soft_size = .03; sp.color = (1, .95, .85); o = bpy.data.objects.new('s', sp); look.S.collection.objects.link(o); o.location = (.43, y, .02); o.rotation_euler = Vector((1, 0, .15)).to_track_quat('-Z', 'Y').to_euler(); L.append(o)
    for o in L: o.parent = root
    root.scale = (.92,) * 3; return root
def begin(sh, w, smp):
    look.reset(); look.materials(); look.sea(); look.settings(w, w * 16 // 9, smp, float(os.environ.get('THR', .04))); look.S.render.threads_mode = 'AUTO'; return globals()[sh]()
def shot(n): return next(s for s in SHOTS if s[0] == n)
if __name__ == '__main__':
    O, WD, SMP, job, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5].split() or [s[0] for s in SHOTS]; still = len(sys.argv) > 6; os.makedirs(O, exist_ok=True); k, n = map(int, job.split('/'))
    LIM = float(os.environ.get('LIMIT', 999)); todo = []
    for nm in names:
        nm, *rg = nm.split(':'); nm, *at = nm.split('@'); s = shot(nm); f0, f1 = round(s[1] * FPS), round(min(s[2], LIM) * FPS)          # 's09:650-727' = only these frames
        if rg: a, b = map(int, rg[0].split('-')); f0, f1 = max(f0, a), min(f1, b + 1)
        if still: u = float(at[0]) if at else s[3]; todo.append((nm, f0 + round((f1 - f0 - 1) * u), f'{nm}{"_" + at[0] if at else ""}.png'))
        else: todo += [(nm, f, f'f{f:04d}.png') for f in range(f0, f1) if f % int(os.environ.get('STEP', 1)) == 0]
    if still: todo = todo[k::n]
    else:          # equal work per machine, not equal frame counts: a skin close-up costs up to 7 times a wide water shot
        cw = np.cumsum([COST.get(x[0], 60) for x in todo]); todo = [x for x, w in zip(todo, cw) if min(n - 1, int((w - .5) / cw[-1] * n)) == k]
    cur = None
    todo = [q for q in todo if not os.path.exists(f'{O}/{q[2]}') and not os.path.exists(f'{O}/{q[2][:-3]}jpg')]          # what is already there is kept
    for nm, f, fn in todo:
        if nm != cur: SH = begin(nm, WD, min(SMP, SMPX.get(nm, SMP)) if WD > 1000 else SMP); cur = nm
        s = shot(nm); t0 = time.time(); look.S.render.use_motion_blur = False; look.S.cycles.seed = f; SH.frame(f / FPS - s[1], s[2] - s[1]); look.render(f'{O}/{fn}'); print(nm, f, f'{time.time() - t0:.1f}s', flush=True)
