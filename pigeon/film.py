# "message without a phone": all shots.   python3 film.py OUTDIR WIDTH SAMPLES JOB/NJOBS "shots" [still]
# still = one key frame per shot (name@share picks another moment); otherwise every frame at 30 fps, split over the jobs
import sys, os, time, json, math
from kit import *; import world as W_; from world import *; from people import *; from beacon import Beacon; from town import town
FPS = 30; INS, SPL = 2.20, 35.95
T = lambda v: v + (INS if v > SPL else 0)
SHOTS = [('s00', -3.0, 0, .3), ('s01', 0, 2.34, .62), ('s02', 2.34, 4.98, .75), ('s03', 4.98, 6.28, .5), ('s04', 6.28, 7.84, .6), ('s05', 7.84, 9.86, .7), ('s06', 9.86, 12.58, .75), ('s07', 12.58, 14.83, .75), ('s08', 14.83, 16.62, .7), ('s09', 16.62, 17.78, .6), ('s10', 17.78, 20.33, .5), ('s11', 20.33, 21.77, .6),
         ('s12', 21.77, 24.88, .5), ('s13', 24.88, 26.22, .5), ('s14', 26.22, 28.27, .5), ('s15', 28.27, 31.08, .5), ('s16', 31.08, 33.52, .5), ('s17', 33.52, 35.95 + INS + .06, .3), ('s18', 36.01 + INS, 37.74 + INS, .5), ('s19', 37.74 + INS, 40.44 + INS, .6), ('s20', 40.44 + INS, 42.76 + INS, .6), ('s21', 42.76 + INS, 46.80 + INS, .6), ('s22', 46.80 + INS, 50.27 + INS, .5), ('s23', 50.27 + INS, 52.12 + INS, .5), ('s24', 52.12 + INS, 53.45 + INS, .8), ('s25', 53.45 + INS, 56.82 + INS, .6), ('s26', 56.82 + INS, 58.3 + INS, .5)]
REG = {}
def shot(c): REG[c.__name__] = c; return c
def K(keys, t):
    if t <= keys[0][0]: return [np.array(x, float) for x in keys[0][1:]]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]: e = ease((t - a[0]) / (b[0] - a[0])); return [np.array(x, float) * (1 - e) + np.array(y, float) * e for x, y in zip(a[1:], b[1:])]
    return [np.array(x, float) for x in keys[-1][1:]]
def hand(t, a=.006): return a * V(math.sin(1.3 * t) + .5 * math.sin(2.9 * t + 1), math.sin(1.1 * t + 2) + .4 * math.sin(3.3 * t), math.sin(.9 * t + 4) + .5 * math.sin(2.3 * t + 3))
def kcam(keys, t, focus=None, fstop=5.6, shake=.006, blur=False, lift=None):
    """keyed camera (time, place, target, lens); with blur the neighbouring frames are keyed so fast moves smear"""
    o = look.S.camera
    if o: o.animation_data_clear(); o.data.animation_data_clear()
    up = (lambda q: V(0, 0, lift[2] * math.sin(math.pi * ease((q - lift[0]) / (lift[1] - lift[0]))))) if lift else (lambda q: 0)          # a leap over the hills
    p, g, l = K(keys, t); p = p + up(t); g = g + up(t) * .93; c = cam(p + hand(t, shake), g, float(l), focus, fstop)
    if blur:
        f0 = look.S.frame_current_final
        for df in (-1, 1): q, h, _ = K(keys, max(0, t + df / FPS)); q = q + up(max(0, t + df / FPS)); h = h + up(max(0, t + df / FPS)) * .93; c.location = q + hand(t + df / FPS, shake); c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = (Vector(h) - Vector(q)).to_track_quat('-Z', 'Y'); c.keyframe_insert('location', frame=f0 + df); c.keyframe_insert('rotation_quaternion', frame=f0 + df)
        look.S.render.use_motion_blur = True
    return p
class Shot:
    haze = DUSK; expo = 0.0; guy = False
    def __init__(s): begin(s.WD, s.SMP, float(os.environ.get('THR', .05)), s.expo, s.haze); s.build(); bpy.context.view_layer.update()
    def set(s, t): f = 1 + t * 30; look.S.frame_set(int(f), subframe=f - int(f))
    def frame(s, t, d): pass
class Hill(Shot):
    """our hill at dusk"""
    sun = 5.0
    def ground(s, rings=((9, .05), (44, .22), (210, 1.1), (900, 5), (5200, 34)), light=1.0, view=.5, coast=False, ledge=None): W_.COAST[0] = coast; W_.LEDGE[0] = ledge; sky(sun_az=SKY_AZ, light=light, view=view); sun(SUN_AZ + 8, 9, s.sun, (1.0, .56, .30), 3); landmat(); bark(); ragmat(); s.F = flora(); terrain(rings=rings)
    def you(s, loc, yaw, **k): g = Guy('dman', (*loc, h1(*loc)), yaw, **k); g.recolor('casualsuit', .56, top=(.24, .026, .021), cre=.8); return g
def tilt(g, bone, e, n):
    """turn a bone on top of its motion capture, frame by frame"""
    b = g.pb[bone]; R = Euler([math.radians(q) for q in e]).to_matrix().to_4x4(); b.rotation_mode = 'QUATERNION'; K_ = []
    for f in range(1, n): look.S.frame_set(f); bpy.context.view_layer.update(); m = b.matrix.copy(); T_ = Matrix.Translation(m.translation); K_.append((f, (b.parent.matrix @ b.parent.bone.matrix_local.inverted() @ b.bone.matrix_local).inverted() @ (T_ @ R @ T_.inverted() @ m)))
    for f, m in K_: b.rotation_quaternion = m.to_quaternion(); b.keyframe_insert('rotation_quaternion', frame=f)
def wrists(g, n, sides='lr', flex=6, out=5):
    """walking hands hang loose in line with the forearm (the motion capture had no real hand data), and the arms swing clear of the hips"""
    for sd in sides:
        if out: tilt(g, 'upperarm_' + sd, (0, -out if sd == 'l' else out, 0), n)
        b = g.pb['hand_' + sd]; b.rotation_mode = 'QUATERNION'
        for f in range(1, n): b.rotation_quaternion = Euler((math.radians(flex + 5 * math.sin(f * .19 + (sd == 'l') * 3)), 0, 0)).to_quaternion(); b.keyframe_insert('rotation_quaternion', frame=f)
def cut(o, x, y, r):
    """open a square hole in the coarse far terrain, where a finer patch takes over"""
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[v for v in b.verts if abs(v.co.x - x) < r and abs(v.co.y - y) < r], context='VERTS'); b.to_mesh(o.data); b.free()
def licks(c, n=11, seed=2, r=.60, side=-1):
    """small flames between and in front of the logs, so the fire wraps the pile"""
    g = np.random.default_rng(seed); R = []
    for i in range(n): a = side * math.pi * (.02 + .96 * (i + .5) / n) + g.normal() * .08; h = g.uniform(.35, .95); q = r * g.uniform(.72, 1.05); R.append(Fire(c + V(q * math.cos(a), q * math.sin(a), g.uniform(-.05, .22) - .06 * h), h, 'fireA', 0, i, g.uniform(0, 4), 0, 0, .85))
    for i in range(6): a = side * math.pi * (.10 + .80 * (i + .5) / 6) + g.normal() * .1; z = g.uniform(.42, .95); q = .40 * (1 - z / 2.1); R.append(Fire(c + V(q * math.cos(a), q * math.sin(a), z), g.uniform(.7, 1.25), 'fireA', 0, i + 40, g.uniform(0, 4), 0, 0, .9))            # and climb the pile
    g.shuffle(R); return R
@shot
class s01(Hill):
    """the torch goes into the pile, the fire bursts up, he jumps back and shields his face"""
    def build(s):
        s.ground(); s.tr = trees('ab'); nature(s.F, (-6, 6, -4, 8), [(0, 0, 1.15), (1.35, .5, .5)], s.tr, wedge((-1.0, -4.0), 72, 34)); s.L, c = pyre(); s.c = c; ring(s.F[0], c); g = s.g = s.you((1.38, .42), -72); tip = c + V(.42, .12, .20)
        B = {'spine_01': (12, 0, 0), 'spine_02': (12, 0, 0), 'spine_03': (8, 0, 6), 'neck_01': (2, 0, 0), 'head': (-4, 0, 0)}; R = {'spine_01': (-7, 0, 0), 'spine_02': (-7, 0, 0), 'spine_03': (-4, 0, 14), 'neck_01': (4, 0, 6), 'head': (6, 0, 6)}
        g.pose([(0, B, (0, -.10, -.06)), (.22, B, (0, -.15, -.11)), (.62, B, (0, -.13, -.09)), (.95, R, (0, .14, -.05)), (1.5, {'spine_01': (-3, 0, 0), 'spine_03': (0, 0, 8), 'head': (2, 0, 4)}, (0, .16, -.03)), (2.4, {'spine_03': (0, 0, 5)}, (0, .16, -.02))])
        g.step('r', [(.60, 0, 0, 0), (.78, 0, .16, .07), (.95, 0, .32, 0)])
        w = g.w; g.stick('r', [(0, w((-.27, -.36, 1.02)), tip + V(.16, .06, .40)), (.22, w((-.24, -.50, .84)), tip), (.62, w((-.24, -.48, .86)), tip + V(0, 0, .02)), (1.0, w((-.36, -.20, 1.05)), w((-.40, -.80, 1.42))), (2.4, w((-.38, -.16, 1.02)), w((-.42, -.70, 1.48)))]); g.grip('r', 74, 40)
        up = Vector((0, 0, 1)); fw = g.d((0, -1, 0)); lf = g.d((1, 0, 0)); g.arm('l', [(0, w((.27, -.02, .86)), -up + fw * .2, -lf, w((.55, .4, 1.0))), (.55, w((.27, -.05, .88)), -up + fw * .2, -lf, w((.55, .4, 1.0))), (.92, w((.20, -.36, 1.48)), up - lf * .45, fw, w((.62, -.10, 1.10))), (1.7, w((.20, -.34, 1.45)), up - lf * .45, fw, w((.62, -.10, 1.08))), (2.4, w((.26, -.26, 1.22)), up - lf * .5, fw, w((.60, 0, 1.0)))]); g.grip('l', 12, 8)
        g.face([(0, {**{k: 0 for k in hface.SCARED}, **hface.FOCUS}), (.6, {**{k: 0 for k in hface.SCARED}, **hface.FOCUS}), (.85, {**{k: 0 for k in hface.FOCUS}, **hface.SCARED})])
        s.T = torch(); g.hold('r', s.T, 0); s.tf = Fire((0, 0, 0), .62, 'fireA', 11, 1, .7, 0, 1, .95); s.f = Fire(c + V(0, 0, .02), 3.9, 'fireA', 330, 2, 0, .2, 3, 1.0, embers=130); s.f.born = .30; s.k = area((-1.6, -3.4, 3.0), (.5, 0, .7), 1.6, 0, (1.0, .60, .34)); s.lk = licks(c); area((3.5, 4.0, 3.2), (1.0, 0, 1.0), 1.5, 130, (.42, .58, 1.0))
    def frame(s, t, d):
        s.set(t); o = s.T[0]; p = np.array(o.matrix_world @ Vector((0, 0, .50))); kk = [(0, V(.30, -3.55, .80), V(.56, .10, .98), 33), (.34, V(.32, -3.30, .78), V(.56, .10, .96), 33), (1.15, V(-.55, -4.45, 1.12), V(.40, .1, 1.40), 36), (d, V(-.95, -4.75, 1.26), V(.38, .1, 1.48), 36)]          # man and pile whole in the first frame
        c = kcam(kk, t, focus=(.4, .1, .4) if t < .5 else (.6, .1, 1.0), fstop=5.6 if t < .6 else 8, blur=.45 < t < 1.2, shake=.008); s.tf.loc = p; s.tf.o.location = p; s.tf.frame(t, c); u = max(0, t - .24); g_ = (1 - math.exp(-2.6 * max(0, u - .05))) * (1 + .22 * math.exp(-((u - .75) / .25) ** 2)); s.f.frame(t, c, min(1.0, u * 5), g_); s.k.data.energy = 26 + 16 * ease((t - .35) / .5)
        for i, q in enumerate(s.lk): q.frame(t, c, ease((t - .30 - .05 * i) / .35))
@shot
class s02(Hill):
    """the friend stands carefree above his town by the sea; the camera races back over the hills to our man by the fire above the city wall"""
    P = (-116, 1508); AZ = 9
    def build(s):
        x, y = s.P; s.ground(((9, .05), (44, .22), (210, 1.1), (900, 5), (5200, 34)), coast=True, ledge=(x - .5, y - 1.6, 4.0, 4.6)); cut(next(o for o in D.objects if o.name.startswith('land')), x, y, 590); terrain((x, y), ((9, .06), (44, .25), (260, 1.4), (620, 4))); s.tr = trees('ab'); sea(True); boats([(-116 + d_ * math.sin(math.radians(b_)), 1508 + d_ * math.cos(math.radians(b_)), l_) for b_, d_, l_ in ((-1, 455, 22), (5, 500, 24), (9.5, 470, 22), (2, 640, 26), (-3, 590, 24), (11, 610, 24), (6, 800, 28))]); city(); town(glow=True); nature(s.F, (-6, 6, -6, 8), [(0, 0, 1.15), (1.5, -1.2, .5), CITY], s.tr, lambda x, y: wedge((0, -6), 90, 34)(x, y) & (np.hypot(x - CITY[0], y - CITY[1]) > CITY[2] * 1.25)); s.L, c = pyre(); ring(s.F[0], c); s.f = Fire(c + V(0, 0, .02), 3.7, 'fireA', 380, 2, 0, .2, embers=110); s.lk = licks(c); g = s.g = s.you((1.15, -1.75), 172); w = g.w
        g.pose([(0, {'spine_03': (0, 0, -4)}, (0, 0, 0)), (1.5, {'spine_03': (0, 0, -4), 'head': (4, 0, 0)}, (0, 0, 0)), (2.0, {'spine_03': (0, 0, 10), 'neck_01': (0, 0, 18), 'head': (0, 0, 24)}, (.03, 0, 0)), (2.7, {'spine_03': (0, 0, 14), 'neck_01': (0, 0, 20), 'head': (0, 0, 30)}, (.03, 0, 0))])
        up = Vector((0, 0, 1)); fw = g.d((0, -1, 0)); lf = g.d((1, 0, 0)); g.stick('r', [(0, w((-.36, -.12, .95)), w((-.40, -.5, 1.6))), (1.6, w((-.36, -.12, .95)), w((-.40, -.5, 1.6))), (2.7, w((-.36, -.18, 1.02)), w((-.40, -.5, 1.8)))]); g.grip('r', 74, 40); s.T = torch(); g.hold('r', s.T, 0); s.tf = Fire((0, 0, 0), .62, 'fireA', 11, 1, .7, 0, 1, .95)
        side = lambda x, y, z: w((x, y, z)); g.arm('l', [(0, side(.32, -.01, .86), -up, -lf, side(.6, .4, 1.0)), (1.7, side(.32, -.01, .86), -up, -lf, side(.6, .4, 1.0)), (2.15, side(.42, -.22, 1.12), fw + lf * .5, up, side(.55, .35, .95)), (2.7, side(.44, -.20, 1.10), fw + lf * .6, up, side(.55, .35, .95))]); g.grip('l', 14, 8)
        area((-2.5, -5.0, 3.4), (1.2, -1.7, 1.2), 1.4, 60, (.50, .62, 1.0))
        a = math.radians(s.AZ); s.vd = V(math.sin(a), math.cos(a), 0); s.vr = V(math.cos(a), -math.sin(a), 0); hd = math.radians(-s.AZ + 30); s.hd = V(math.sin(hd), -math.cos(hd), 0); z = h1(x, y); s.q = np.array([x, y, z])          # he strolls along the slope above the bay, looking at the water
        nature(s.F, (x - 7, x + 7, y - 4, y + 9), [(x + s.hd[0] * k, y + s.hd[1] * k, .75) for k in (-1.2, -.6, 0, .6)], None, far=False, seed=44, dens=.45); scatter(s.F[2], 900, (x - 60, x + 160, y + 9, y + 260), 72, (.7, 1.6), [(x, y, 9)], .05, clump=12, keep=lambda X, Y: H(X, Y, False) > SEA + 5); scatter(s.tr, 420, (x + 55, x + 380, y + 60, y + 360), 73, (.8, 1.5), [(x, y, 40)], .1, tilt=.05, clump=22, keep=lambda X, Y: H(X, Y, False) > SEA + 8)
        f = s.fr = Guy('dafm', (0, 0, 0), 0); [q.constraints.remove(c) for q in f.pb for c in list(q.constraints)]; walkmo(f, .9, int(os.environ.get('F0', 66))); tilt(f, 'neck_01', (-12, 0, 8), 40); tilt(f, 'head', (-14, 0, 12), 40); wrists(f, 40); s.root = link(D.objects.new('stroll', None)); f.rig.parent = s.root; s.root.rotation_euler = (0, 0, hd); f.face([(0, {**hface.SMILE, 'browInnerUp': .55, 'browDownLeft': 0, 'browDownRight': 0, 'mouthSmileLeft': .85, 'mouthSmileRight': .85})])
        q = s.q; La = [area(tuple(q - s.vr * 2.6 - s.vd * 1.2 + V(0, 0, 2.0)), tuple(q + V(0, 0, 1.2)), 1.1, 120, (1.0, .60, .32)), area(tuple(q + s.vr * 2.4 - s.vd * 2.2 + V(0, 0, 1.9)), tuple(q + V(0, 0, 1.45)), 1.3, 170, (1.0, .82, .68)), area(tuple(q + s.vr * .95 - s.vd * 1.5 + V(0, 0, 1.95)), tuple(q + s.vr * .1 + V(0, 0, 1.60)), .8, 16, (1.0, .74, .52))]; [setattr(o, 'visible_glossy', False) for o in La]
    def frame(s, t, d):
        s.set(t); p = np.array(s.T[0].matrix_world @ Vector((0, 0, .50))); q = s.q; u = 1.05 * (t - .30); g_ = q + s.hd * u; zz = float(np.mean([h1(g_[0] + k * s.hd[0], g_[1] + k * s.hd[1]) for k in (-.3, 0, .3)])); s.root.location = (g_[0], g_[1], zz); s.fr.rig.update_tag(); D_, R_ = s.vd, s.vr; c = kcam([(0, q - D_ * 3.15 + R_ * .10 + V(0, 0, 1.95), q + R_ * .16 + V(0, 0, 1.40), 31), (.55, q - D_ * 2.95 + R_ * .22 + V(0, 0, 2.0), q + R_ * .27 + V(0, 0, 1.46), 31), (1.22, V(.35, -4.9, 1.95), V(3.2, 40, -3.5), 34), (d, V(.55, -4.5, 1.9), V(3.4, 40, -3.4), 35)], t, focus=q + V(0, 0, 1.5) if t < .6 else None if t < 1.1 else (1.2, -1.7, 1.4), fstop=11, blur=.5 < t < 1.26, lift=(.55, 1.22, 95)); s.f.frame(t + 1, c); [q.frame(t + 1, c) for q in s.lk]; s.tf.loc = p; s.tf.o.location = p; s.tf.frame(t, c)
def pine(s): s.tr = trees('ab'); sea()
@shot
class s03(Hill):
    """the fire roars, he lifts the torch high; the camera climbs over the flames and finds the next hill"""
    def build(s):
        s.ground(); pine(s); nature(s.F, (-6, 6, -6, 9), [(0, 0, 1.15), (-1.7, .9, .5)], s.tr, wedge((0, -5), 96, 36)); s.L, c = pyre(); s.c = c; ring(s.F[0], c); s.f = Fire(c, 3.9, 'fireA', 400, 2, 1.5, .2, embers=170); s.lk = licks(c); g = s.g = s.you((-1.7, .85), 215); w = g.w
        g.pose([(0, {}, (0, 0, 0)), (.5, {'spine_02': (-6, 0, 0), 'spine_03': (-8, 0, -6), 'head': (-10, 0, 0)}, (0, 0, .01)), (1.4, {'spine_02': (-8, 0, 0), 'spine_03': (-8, 0, -10), 'head': (-12, 0, 0)}, (0, 0, .01))]); g.stick('r', [(0, w((-.42, -.30, 1.25)), w((-.40, -.6, 2.2))), (.45, w((-.38, -.12, 1.98)), w((-.36, -.2, 3)), w((-.7, .1, 1.5))), (.8, w((-.50, -.12, 1.94)), w((-.9, -.2, 3)), w((-.7, .1, 1.5))), (1.2, w((-.30, -.12, 1.98)), w((-.05, -.2, 3)), w((-.7, .1, 1.5))), (1.5, w((-.42, -.12, 1.96)), w((-.6, -.2, 3)), w((-.7, .1, 1.5)))]); g.grip('r', 74, 40); s.T = torch(); g.hold('r', s.T, 0); s.tf = Fire((0, 0, 0), .8, 'fireA', 14, 1, .7, 0, 1, .95); g.grip('l', 20, 10); g.arm('l', [(0, w((.28, .02, .86)), Vector((0, 0, -1)), g.d((-1, 0, 0)), w((.6, .4, 1.0)))])
        x, y, *_ = HILLS[1]; s.f2 = Beacon(x, y, h1(x, y) - .2, 11, 9000, 5, .4); area((3.0, -3.0, 4.0), (-.6, 1.0, 1.2), 1.6, 60, (.45, .60, 1.0))
    def frame(s, t, d):
        s.set(t); p = np.array(s.T[0].matrix_world @ Vector((0, 0, .50))); c = kcam([(0, V(.9, -4.4, .75), V(-.62, .6, 1.45), 32), (d, V(.6, -4.6, 2.5), V(-1.35, 8, 2.1), 33)], t, focus=(-1.2, .8, 1.4), fstop=9); s.f.frame(t, c); [q.frame(t, c) for q in s.lk]; s.tf.loc = p; s.tf.o.location = p; s.tf.frame(t, c); s.f2.frame(t, c, ease((t - .75) / .35))
@shot
class s04(Hill):
    """the watchman on the next hill sees our fire behind the city and puts his own torch to his pile"""
    at = (-52, 235)
    def build(s):
        x, y = s.at; s.o = np.array([x, y, h1(x, y)]); sky(sun_az=SKY_AZ, light=.75, view=.5, sat=2.3, gam=1.25); sun(SUN_AZ + 8, 9, s.sun, (1.0, .56, .30), 3); landmat(); bark(); ragmat(); robemats(); s.F = flora(); terrain(s.at, ((9, .05), (44, .22), (330, 1.6), (900, 6), (5200, 40))); s.tr = trees('ab'); city(); L, c = pyre(s.at, seed=9); s.c = c; ring(s.F[0], c, seed=5)
        F = s.F; nature(F, (x - 6, x + 6, y - 8, y + 6), [(x, y, 1.15), (x - 1.15, y + .55, .5), CITY, (0, 0, 9)], None, far=False, seed=20); scatter(F[2], 1500, (x - 70, x + 90, y - 130, y), 31, (.8, 2.2), [CITY[:2] + (52,), (x, y, 5)], .05, clump=14); scatter(F[0], 700, (x - 70, x + 90, y - 130, y), 32, (.15, 1.0), [CITY[:2] + (52,), (x, y, 4)], .3, tilt=.4, power=3); scatter(s.tr, 600, (-260, 320, -160, y - 14), 33, (.9, 1.7), [CITY[:2] + (54,), (0, 0, 16)], .1, tilt=.05, clump=50)
        g = s.g = Guy('dold', (x - 1.28, y + .50, h1(x - 1.28, y + .50)), 62); robe(g, 'wool'); w = g.w; tip = c + V(-.42, .16, .22); s.f = Fire(c, 3.9, 'fireA', 560, 2, 0, .2, embers=120); s.f.born = .74; s.lk = licks(c, side=1); s.far = Beacon(0, 0, h1(0, 0) - .2, 12, 14000, 4, .3)
        A0 = {'spine_03': (0, 0, -16), 'neck_01': (0, 0, -14), 'head': (0, 0, -20)}; A1 = {'spine_01': (13, 0, 0), 'spine_02': (12, 0, 0), 'spine_03': (8, 0, 4), 'head': (-2, 0, 0)}; A2 = {'spine_01': (-5, 0, 0), 'spine_02': (-5, 0, 0), 'head': (3, 0, 0)}
        g.pose([(0, A0, (0, 0, 0)), (.22, A0, (0, 0, 0)), (.62, A1, (0, -.14, -.08)), (.95, A1, (0, -.14, -.08)), (1.35, A2, (0, .08, -.02)), (1.7, A2, (0, .09, -.02))]); g.stick('r', [(0, w((-.36, -.32, 1.22)), w((-.36, -.8, 2.0))), (.22, w((-.36, -.32, 1.22)), w((-.36, -.8, 2.0))), (.62, w((-.22, -.52, .90)), tip), (.95, w((-.22, -.50, .90)), tip), (1.35, w((-.36, -.24, 1.12)), w((-.40, -.8, 1.7))), (1.7, w((-.36, -.24, 1.12)), w((-.40, -.8, 1.7)))]); g.grip('r', 74, 40); s.T = torch(); g.hold('r', s.T, 0); s.tf = Fire((0, 0, 0), .62, 'fireA', 12, 1, .7, 0, 1, .95); g.arm('l', [(0, w((.40, -.12, .92)), g.d((-.05, -.2, -1)), g.d((-1, 0, 0)), w((.6, .4, 1.0)))]); g.grip('l', 25, 12); s.k = area(tuple(s.o + V(1.6, 3.4, 3.0)), tuple(c + V(-.4, 0, .8)), 1.2, 0, (1.0, .50, .20)); area(tuple(s.o + V(-3.4, 3.4, 3.2)), tuple(s.o + V(-1.2, .5, 1.2)), 1.4, 55, (.45, .60, 1.0))
    def frame(s, t, d):
        s.set(t); p = np.array(s.T[0].matrix_world @ Vector((0, 0, .50))); o = s.o; c = kcam([(0, o + V(-1.75, 3.6, 1.95), o + V(-.35, -6, .55), 34), (d, o + V(-1.05, 4.25, 1.75), o + V(-.30, -6, 1.05), 33)], t, focus=o + V(-1.2, .5, 1.3), fstop=9); u = t - .68; g_ = (1 - math.exp(-2.8 * max(0, u))) * (1 + .22 * math.exp(-((u - .6) / .25) ** 2)); s.f.frame(t, c, max(0, min(1.0, u * 5)), g_); s.k.data.energy = 20 + 44 * ease(u / .5); [q.frame(t, c, ease((t - .74 - .04 * i) / .3)) for i, q in enumerate(s.lk)]; s.tf.loc = p; s.tf.o.location = p; s.tf.frame(t, c); s.far.frame(t, c)
NIGHTF = dict(DUSK, far=2100, warm=(.205, .078, .050), cool=(.036, .042, .094))          # the light is going while the fires run
class Chain(Hill):
    def fires(s, H_=(9, 20, 32, 44, 58, 76, 95), P=(6000, 30000, 60000, 90000, 150000, 260000, 400000)): s.fr = [Beacon(x, y, h1(x, y) - .3, hh, pw, i, i * .8) for i, ((x, y, *_), hh, pw) in enumerate(zip(HILLS, H_, P))]
@shot
class s05(Chain):
    """flying along the ridge: hill after hill catches fire"""
    haze = NIGHTF; sun = 3.0
    def build(s): s.ground(((60, .4), (420, 1.7), (1100, 5), (5200, 34)), light=.62, view=.30); pine(s); town(); nature(s.F, (-6, 6, 100, 110), [], s.tr, lambda x, y: np.hypot(x - CITY[0], y - CITY[1]) > 60); scatter(s.tr, 900, (-420, 420, 500, 1500), 41, (1.2, 2.2), [(h[0], h[1], 20) for h in HILLS], .1, clump=60); scatter(s.F[2], 2600, (-300, 300, 60, 760), 44, (1.0, 2.8), [(h[0], h[1], 12) for h in HILLS], .05, clump=22); scatter(s.tr, 500, (-300, 300, 150, 760), 45, (.6, 1.4), [(h[0], h[1], 16) for h in HILLS], .1, clump=40); s.fires()
    def frame(s, t, d): s.set(t); c = kcam([(0, V(-88, 130, 14), V(4, 420, -8), 33), (d, V(-34, 330, 46), V(22, 1000, 6), 35)], t, fstop=0, shake=.10); [f.frame(t, c, ease((t - q) / .22) * (1 + .5 * math.exp(-max(0, t - q) * 5))) for f, q in zip(s.fr, (-9, -.25, .30, .68, 1.02, 1.32, 1.56))]
@shot
class s06(Chain):
    """from Jerusalem the chain runs all the way to Babylon"""
    expo = .15; haze = NIGHTF; sun = 2.6
    def build(s): s.ground(((60, .3), (300, 1.2), (1000, 5), (5200, 34)), light=.55, view=.26); s.tr = trees('ab'); city(); babel(s=1.75); nature(s.F, (-6, 6, -6, 8), [(0, 0, 1.15), CITY], s.tr, lambda x, y: np.hypot(x - CITY[0], y - CITY[1]) > CITY[2] * 1.25); s.fires((9, 24, 34, 46, 60, 80, 110), (6000, 60000, 120000, 200000, 400000, 800000, 1500000))
    def frame(s, t, d): s.set(t); c = kcam([(0, V(6, 30, 6), V(20, 140, -10), 30), (1.2, V(0, 6, 26), V(26, 300, -8), 33), (d, V(-8, -22, 44), V(38, 460, 4), 40)], t, fstop=0, shake=.05); [f.frame(t, c, ease((t - q) / .22) * (1 + .5 * math.exp(-max(0, t - q) * 5))) for f, q in zip(s.fr, (-9, .12, .50, .88, 1.26, 1.62, 2.10))]
from bird import Bird
exec(compile(open(D0 + '/scenes2.py').read(), 'scenes2.py', 'exec'))
if __name__ == '__main__':
    O, WD, SMP, job, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5].split() or [s[0] for s in SHOTS if s[0] != 's00']; still = len(sys.argv) > 6; os.makedirs(O, exist_ok=True); k, n = map(int, job.split('/')); Shot.WD, Shot.SMP = WD, SMP; LIM = float(os.environ.get('LIMIT', 999)); todo = []
    for nm in names:
        nm, *at = nm.split('@'); q = next(x for x in SHOTS if x[0] == nm); f0, f1 = round(q[1] * FPS) + 90000 * (nm == 's00'), round(min(q[2], LIM) * FPS) + 90000 * (nm == 's00')
        if still: u = float(at[0]) if at else q[3]; todo.append((nm, f0 + round((f1 - f0 - 1) * u), f'{nm}{"_" + at[0] if at else ""}.png'))
        else: todo += [(nm, f, f'f{f:04d}.png') for f in range(f0, f1) if f % int(os.environ.get('STEP', 1)) == 0 and (lambda r: int(r[0]) <= f <= int(r[1]))(os.environ.get('FRM', '0-99999').split('-'))]          # FRM=86-113 renders only that stretch
    if still: todo = todo[k::n]
    else: q = -(-len(todo) // n); todo = todo[k * q:(k + 1) * q]
    if os.environ.get('GITHUB_ACTIONS') and n == 60 and not os.environ.get('EN'):          # a part that was already rendered elsewhere is not rendered twice
        import subprocess
        if subprocess.run(['git', 'ls-remote', '--exit-code', 'origin', f'refs/heads/pigeon-full-{k}'], capture_output=True).returncode == 0: print('part', k, 'exists'); sys.exit()
    cur = None
    for nm, f, fn in todo:
        t0 = time.time()
        if nm != cur: SH = REG[nm](); cur = nm; print(nm, 'built', f'{time.time() - t0:.1f}s', flush=True); t0 = time.time()
        q = next(x for x in SHOTS if x[0] == nm); look.S.render.use_motion_blur = False; SH.frame((f - 90000 * (nm == 's00')) / FPS - q[1], q[2] - q[1]); render(f'{O}/{fn}'); print(nm, f, f'{time.time() - t0:.1f}s', flush=True)
