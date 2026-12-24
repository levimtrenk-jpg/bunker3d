# camera, light, table, hand: shared by all scenes of the QR film
import sys, os, json, math, numpy as np
D0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D0)
import look, world, parts, kit, tex, ui, qcode, bpy
from kit import *
from parts import empty
from mathutils import Vector, Matrix, Euler
from PIL import Image, ImageDraw
FPS = 30; FST = float(os.environ.get('FST', .028)); WARM, COLD = (1.0, .79, .56), (.50, .78, 1.0)
def eout(u): return 1 - (1 - min(1, max(0, u))) ** 3
def pulse(t, a, b, c, d): return ease((t - a) / (b - a)) * (1 - ease((t - c) / (d - c)))
def keys(K, t):
    if t <= K[0][0]: return K[0][1:]
    for a, b in zip(K, K[1:]):
        if t <= b[0]: e = ease((t - a[0]) / (b[0] - a[0])); return tuple(np.asarray(x, float) * (1 - e) + np.asarray(y, float) * e for x, y in zip(a[1:], b[1:]))
    return K[-1][1:]
def shake(t, a): return a * V(math.sin(1.3 * t) + .5 * math.sin(2.9 * t + 1), math.sin(1.1 * t + 2) + .4 * math.sin(3.3 * t), math.sin(.9 * t + 4) + .5 * math.sin(2.3 * t + 3))
def cam(K, t, focus=None, fstop=5.6, blur=False, sh=.01):
    """keys (time, loc, target, lens). blur: the camera is keyed on the neighbour frames, so a whip move smears"""
    o = look.S.camera or look.camera((0, 0, 0), (1, 0, 0)); o.animation_data_clear(); o.data.animation_data_clear(); o.rotation_mode = 'QUATERNION'; last = None
    for df in ((-1, 1, 0) if blur else (0,)):
        p, g, l = keys(K, max(0, t + df / FPS))[:3]; p = np.asarray(p) + shake(t + df / FPS, sh); d = Vector(g) - Vector(p); q = d.to_track_quat('-Z', 'Y')
        if df == 0: c = o.data; c.lens = float(l); c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.clip_start = .05; c.clip_end = 3000; c.dof.use_dof = fstop > 0; c.dof.focus_distance = (Vector(focus) - Vector(p)).length if focus is not None else d.length; c.dof.aperture_fstop = max(.02, fstop * FST)
        o.location = p; o.rotation_quaternion = q if last is None or q.dot(last) > 0 else -q; last = o.rotation_quaternion.copy()
        if blur: o.keyframe_insert('location', frame=10 + df); o.keyframe_insert('rotation_quaternion', frame=10 + df)
    if blur: look.S.frame_set(10); look.S.render.use_motion_blur = True
def lights(key=1.0, rim=1.0, fill=1.0, c=(0, 0, 9), k=1.0):
    """one warm key high on the left, a cold rim from behind right, a weak fill"""
    c = V(*c); look.area(c + V(-24, -13, 18) * k, c, 5 * k, 14500 * key * k * k, WARM); look.area(c + V(18, 15, 13) * k, c, 7 * k, 9500 * rim * k * k, COLD); look.area(c + V(17, -22, 0) * k, c, 14 * k, 420 * fill * k * k, (.75, .88, 1.0))
def materials():
    look.materials(); world.extra(); P = look.plastic; P('sticky', (.86, .60, .055), (.70, .43, .03), (.93, .74, .25), .82, 40, .9, False, 3, .18, .15, var=.35); P('red', (.62, .028, .020), (.40, .012, .010), (.85, .25, .18), .55, 40, 1.0, False, 2); P('yel', (.85, .50, .012), (.62, .30, .008), (.95, .72, .2), .5, 50, 1.0, False, 1.6, gcol=(1, .55, .03)); look.glowmat('lite', (1.0, .62, .10), 5.0)
class Pinch(world.Hand):
    """the hand holds something thin between thumb and index finger. tip = the point of contact. pose(p, d, n) puts it"""
    C = dict(index=(38, 42, 22), middle=(50, 52, 32), ring=(56, 60, 36), pinky=(58, 62, 38), thumb=(16, 22, 26))
    def __init__(s, curl=None, **k): super().__init__(curl={**s.C, **(curl or {})}, **k); s.root.matrix_world = Matrix(); bpy.context.view_layer.update(); s.i, s.t = s.bone('index_03', True).copy(), s.bone('thumb_03', True).copy(); s.a = s.bone('index_01').copy(); s.w = s.bone('hand').copy() if 'hand_' + s.sd in s.rig.pose.bones else s.bone('lowerarm').copy(); s.p0 = s.bone('pinky_01').copy()
    def pose(s, p, d, n):
        """d = direction from the wrist to the fingertips, n = where the back of the hand looks"""
        c = (s.i + s.t) / 2; u = (c - s.w).normalized(); x = s.p0 - s.a; x = (x - u * x.dot(u)).normalized(); k = u.cross(x) * (1 if s.sd == 'r' else -1); U = Vector(d).normalized(); N_ = Vector(n); N_ = (N_ - U * N_.dot(U)).normalized(); W = N_.cross(U) * (1 if s.sd == 'r' else -1); R = (Matrix((U, W, N_)).transposed() @ Matrix((u, x, k)).transposed().transposed()).to_4x4(); s.root.matrix_world = Matrix.Translation(Vector(p)) @ R @ Matrix.Translation(-c)
class Point(world.Hand):
    """the hand presses with the pad of the index finger. push = direction of the push; put(p) brings the pad to p"""
    C = dict(index=(12, 18, 10), middle=(46, 52, 32), ring=(56, 62, 40), pinky=(60, 68, 42), thumb=(20, 22, 22))
    def __init__(s, d, n, push, side='r', curl=None, **k):
        super().__init__(side=side, curl={**s.C, **(curl or {})}, **k); s.aim(d, V(*n) * (1 if side == 'r' else -1)); t = np.array(s.bone('index_03', True)); q = s.v[np.linalg.norm(s.v - t, axis=1) < 1.5]; s.low = q[np.argmax(q @ V(*push))]
def begin(cls, w, smp): look.reset(); materials(); look.settings(w, w * 16 // 9, smp, float(os.environ.get('THR', .05))); look.S.cycles.transparent_max_bounces = 16; return cls()
