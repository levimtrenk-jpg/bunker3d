# fast motion for the approved shots, rendered at a true 30 fps. nose is at -y, so the plane flies to -y and clouds stream to +y
import os, json, math
from film import *
import slices
D_ = os.path.dirname(os.path.abspath(__file__)); TM = json.load(open(D_ + '/times.json')); FPS = 30
T2, T3, T4, END = TM['cut2'], TM['cut3'], TM['cut4'], TM['end']
CUT0, STEP = T2 + .12, .14                        # when each slice happens (compose uses the same numbers)
TA = 1.15                                         # opening: fly-by, then side angle
K, GAP = TM['K'], TM['GAP']                       # the film clock (all numbers below) runs K slower on screen, plus a beat inside a2
A0, A1 = T2 * K, T3 * K + GAP                     # a2 on the screen clock
def film_t(s): return s / K if s < A0 else (s - GAP) / K if s >= A1 else T2
NOW = [0.0]                                       # screen clock of the frame being made
def sm(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def out(u): u = max(0.0, min(1.0, u)); return 1 - (1 - u) ** 3
def back(u): u = max(0.0, min(1.0, u)) - 1; return 1 + 2.7 * u ** 3 + 1.7 * u * u
def mix(a, b, u): return tuple(x + (y - x) * u for x, y in zip(a, b))
def add(a, b): return tuple(x + y for x, y in zip(a, b))
def stream(y0, t, seed, v):                       # cloud streaks rushing past = speed
    before = set(D.objects); wisps(y0, n=14, seed=seed)
    for o in set(D.objects) - before:
        if o.location.x < 0: o.location.x = -o.location.x; o.location.z -= 5   # never in front of the lens
        o.location.y = (o.location.y + v * t - y0 + 45) % 75 + y0 - 45
def place(P, loc=(0, 0, 0), rx=0, ry=0, rz=0):
    P.root.location = loc; P.root.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz))
def a1(P, t):                                     # the plane storms in from far below, nose up
    u = out(t / TA); P.explode(0); spin(P, 26 * t)
    pos = mix((3, 24, -8), (0, -3, .5), u); place(P, pos, -16 + 9 * u, -34 + 22 * u, 0)
    sh = .5 * (1 - u) + .06; jit = (sh * math.sin(61 * t), 0, sh * math.sin(47 * t + 1))
    cam(add((-15, -38, -6), jit), mix((.6, 3, -3), (.3, -7, 1.0), u), 34, roll=-14 + 8 * u)
    stream(-18, t, 5, 95)
def a1b(P, t):                                    # side angle: it pulls up and banks, camera swings
    u = out((t - TA) / (T2 - TA)); P.explode(0); spin(P, 26 * t)
    place(P, mix((0, 2, -3.5), (0, -2, 2.0), u), -4 - 12 * u, -8 + 26 * u, 0)
    cam(mix((-30, -50, -10), (-38, -34, 9), u), mix((0, -5, -1), (0, -8, 1.0), u), 40, roll=8 - 14 * u)
    stream(-4, t, 11, 110)
N0, N1, PST, FLY = 0, 25, .152, .75                # slices that leave in a2, seconds between them, seconds in the air
def face(n): return slices.Y0 + slices.DS * n      # y of the cut in front of slice n
def a2(P, t):                                     # the whole plane is sliced from the nose back, every slice is seen
    s = NOW[0]; q = (s - A0 - .22) / PST; spin(P, 26 * s); place(P, ry=-3); C.view_layer.update()
    slices.fly(P, lambda k: (s - A0 - .22 - PST * k) / FLY if k < N1 else 0)
    n = max(0.0, min(N1 * 1.0, q)); y = face(n) + .8; u = sm((s - A0) / 1.1); w = sm((s - A1 + 1.2) / 1.2)
    cam((-9.5 + 2.5 * u - 3 * w, y - 25 + 7.5 * u - 3 * w, 6.5 - 2.0 * u + 1.5 * w), (.2, y + 2.0 - 1.2 * u, .3), 44, roll=-6 + 3 * u)
    fill((-3, y - 6, 2.5), (0, y + 1, -.3), 170); stream(y + 4, s, 7, 45)
def lead(P, t, t0, n0, side=-1, near=1.0, step=.21): # going on from slice n0: the next slices leave, camera close to the cut
    s, b = NOW[0], t0 * K + GAP; q = (s - b) / step + .8; spin(P, 26 * s); place(P); C.view_layer.update()
    slices.fly(P, lambda k: 1 if k < n0 else (s - b - step * (k - n0 - .8)) / FLY)
    y = face(n0 + max(0, q)); u = s - b
    cam((side * (5.2 - .5 * u), y - 13.6 * near + .5 * u, 3.0 - .3 * u), (.1, y + .8, .15), 46, roll=side * 4); fill((side * 3, y - 6, 2.5), (0, y + 1, -.3), 160)
    stream(y + 4, s, 9, 40)
def a3(P, t):                                     # whip to the nose, it snaps open, radar sweeps
    k = t - T3; a = out(k / .40); o = back((k - .18) / .42) if k > .18 else 0.0
    P.explode([0] + [2.4 + .6 * a] * 6); spin(P, 26 * t); place(P)
    P.hinge.rotation_euler = (math.radians(-92 * o), 0, 0)
    P.radar.rotation_euler = (math.radians(6), 0, math.radians(42 * math.sin(max(0, k - .5) * 5.0)))
    y = P.off[0]; L = T4 - T3
    if k < 1.45:
        u = sm(k / 1.45)
        cam(mix((-20, y - 26, 12), (-4.6, y - 6.6, 1.0), a), mix((0, y + 6, 0), (.0, y + .7, -.1), a), 40, 4.0 if a > .9 else 11, roll=16 - 8 * u - 10 * (1 - a))
        fill((-2.5, y - 1.5, 1.4), (0, y + 1, -.2), 80)
    else:
        u = out((k - 1.45) / (L - 1.45))
        cam(mix((3.4, y - 4.6, -.5), (2.2, y - 2.7, .15), u), mix((.0, y + .8, -.1), (.0, y + 1.1, -.12), u), 44, 4.0, roll=-7 + 3 * u)
        fill((2.5, y - 1.8, 1.4), (0, y + 1, -.2), 80)
# ---- lines 4-12: the approved stills, each one brought to life
def move(u, k=(1, .85), orb=(0, 0), up=(0, 0), roll=(0, 0), side=(0, 0)):
    """start from the still's camera: push (k = distance factor), orbit (deg), lift, roll, slide"""
    o = S.camera; C.view_layer.update(); M_ = o.matrix_world.copy(); loc = M_.translation.copy(); d = o.data.dof.focus_distance; fw = -(M_.to_3x3() @ Vector((0, 0, 1))); tgt = loc + fw * d
    l = lambda a: a[0] + (a[1] - a[0]) * u
    R = Matrix.Rotation(math.radians(l(orb)), 4, 'Z'); Q = Matrix.Rotation(math.radians(l(roll)), 4, fw)
    new = tgt + R @ ((loc - tgt) * l(k)); rot = (Q @ R @ M_.to_3x3().to_4x4()).to_euler()
    right = rot.to_matrix() @ Vector((1, 0, 0))
    o.location = new + Vector((0, 0, l(up))) + right * l(side); o.rotation_euler = rot; o.data.dof.focus_distance = max(.5, d * l(k))
def still(name, u, t, **kw):
    SHOTS[name](P_[0]); spin(P_[0], 26 * t); move(u, **kw)
P_ = [None]
def glow(name, col, pw):
    m = D.materials.get(name)
    if not m:
        m = D.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = pw
        m.node_tree.links.new(e.outputs[0], n['Material Output'].inputs[0])
    return m
def bags(P, k):                                   # the air pocket throws the suitcases up
    g = np.random.default_rng(8); keep = [b for b in P.bags if b.parent == P.sl[2]]
    for b in sorted(keep, key=lambda b: b.location.y)[-6:]:
        dy, dz, r = float(g.uniform(.5, 1.9)), float(g.uniform(.05, .45)), [float(q) for q in g.uniform(-.7, .7, 3)]
        b.location.y += dy * k; b.location.z += dz * k; b.rotation_euler = [x * k for x in r]
def l4a(P, t, u): still('p04', u, t, k=(1.22, .88), up=(.0, .42), orb=(-7, 2))
def l4b(P, t, u): still('p04', u, t, k=(.95, .62), up=(.1, -.62), orb=(8, -3))
def l5a(P, t, u): lead(P, t, 12.79, 3)
def l5b(P, t, u): still('p05', u, t, k=(.95, .66), up=(.1, -.75), orb=(-4, 3))
def l5c(P, t, u):
    home = [(b, b.location.copy(), b.rotation_euler.copy()) for b in P.bags]; HOME.extend(home)
    SHOTS['p15'](P); [(setattr(b, 'location', l), setattr(b, 'rotation_euler', e)) for b, l, e in home]
    bags(P, back(min(1, u * 2.6))); sh = .09 * (1 - min(1, u * 1.6)); move(u, k=(1.1, .85), roll=(-3, 4)); S.camera.location.z += sh * math.sin(75 * t)
def l6a(P, t, u): lead(P, t, 16.07, 8, 1)
def l6b(P, t, u): still('p14', u, t, k=(1.35, .8), orb=(10, -2)); P.slosh(9 * math.sin(7 * t), 0, .03, 2.4)
def l6c(P, t, u):
    P.slosh(0); still('p22', u, t, k=(1.3, .85), orb=(-8, 6)); P.slosh(16 * math.sin(8.5 * t), 0, .045, 2.4)
def l8a(P, t, u): still('p10', u, t, k=(1.25, .55), orb=(12, -6))
def l8b(P, t, u): still('p21', u, t, k=(1.25, .72), orb=(-22, 12), roll=(-6, 6))
def l9a(P, t, u): lead(P, t, 23.97, 13)
def l9b(P, t, u): still('p07', u, t, k=(1.0, .62), orb=(6, -4), up=(.2, -.35))
def l10a(P, t, u): still('p08', u, t, k=(1.45, .95), orb=(-14, 0))
def l10p(P, t, u): lead(P, t, 26.74, 19, 1)
def l11p(P, t, u): lead(P, t, 31.32, 25, -1, .8)
def l10b(P, t, u):
    still('p08', u, t, k=(.9, .62), orb=(4, 12), roll=(0, -4)); S.camera.location.x += .05 * math.sin(63 * t) * u; S.camera.location.z += .05 * math.sin(51 * t) * u
def l11a(P, t, u): still('p09', u, t, k=(1.6, 1.0), orb=(-18, 0), up=(.6, 0))
def l11b(P, t, u): still('p20', u, t, k=(1.25, .9), orb=(9, -2))
def l11c(P, t, u):                                # electricity: golden sparks run forward out of the hidden engine
    still('p20', u, t, k=(.95, 1.35), orb=(-4, -14))
    y = P.off[7] + CUTS[7]; z = float(cen(CUTS[7] + .8))
    for i in range(14):
        k = (t * 2.2 + i / 14) % 1.0; a = i * 2.4
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=.018 + .012 * (i % 3), location=(.55 * math.cos(a) * (.3 + k), y + .9 - 3.6 * k, z + .55 * math.sin(a) * (.3 + k)))
        o = C.object; o.name = 'wisp_spark'; o.scale = (1, 3.2, 1); o.data.materials.append(glow('spark', (1, .42, .02), 3))
def l12a(P, t, u):                                # the slices fly home, tail first, until it is one plane again
    s = NOW[0]; b = 36.21 * K + GAP; e = 37.72 * K + GAP; stp = (e - b - .15) / slices.NS; SHOTS['p02'](P); P.explode(0); spin(P, 26 * s); C.view_layer.update()
    slices.fly(P, lambda k: (b + .15 + stp * (slices.NS - k) - s) / .8 if s < e else 0)
    cam((-24, -44, 20), (.6, 1.0, 1.5), 40, roll=-8); move(u, k=(1.05, .86), orb=(-12, 8)); stream(-6, t, 7, 70)
def l12b(P, t, u):                                # and it flies away
    P.explode(0); spin(P, 26 * t); pos = mix((0, 4, -1), (2, -34, 6), u * u * .6 + .4 * u); place(P, pos, -6 - 6 * u, 8 + 14 * u, 0)
    cam((21, 36, 8), mix((0, 1, 1.6), (1, -14, 3.0), u), 38, roll=7 - 6 * u); stream(-12, t, 13, 90)
HOME = []
SEG = [(T4, l4a), (10.27, l4b), (12.79, l5a), (13.86, l5b), (14.86, l5c), (16.07, l6a), (17.69, l6b), (18.97, l6c), (20.84, l8a), (22.27, l8b),
       (23.97, l9a), (25.33, l9b), (26.74, l10p), (27.70, l10a), (28.80, l10b), (31.32, l11p), (32.16, l11a), (32.82, l11b), (34.04, l11c), (36.21, l12a), (38.20, l12b), (END, None)]
def rest(P, t):
    n = max(i for i, (a, f) in enumerate(SEG[:-1]) if a <= t); a, f = SEG[n]; u = (t - a) / (SEG[n + 1][0] - a)
    P_[0] = P; f(P, t, out(u) * .6 + u * .4)
def reset(P):                                     # undo anything a previous still left behind
    slices.off(P)
    for b, l, e in HOME: b.location = l; b.rotation_euler = e
    HOME.clear()
    for e in P.ppl:
        for o in e.children: o.hide_render = False
    for m in [x for x in D.meshes if x.users == 0 and (x.name.startswith('Cube') or x.name.startswith('Icosphere'))]: D.meshes.remove(m)
def frame(i):
    NOW_, t = i / FPS, film_t(i / FPS)
    def f(P):
        NOW[0] = NOW_; reset(P); (a1 if t < TA else a1b if NOW_ < A0 else a2 if NOW_ < A1 else a3 if t < T4 else rest)(P, t)
    f.__name__ = f'f{i:04d}'; return f
N = int(round((END * K + GAP) * FPS))
