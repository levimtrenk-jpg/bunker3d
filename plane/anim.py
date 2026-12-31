# fast motion for the approved shots, rendered at a true 30 fps. nose is at -y, so the plane flies to -y and clouds stream to +y
import os, json, math
from film import *
D_ = os.path.dirname(os.path.abspath(__file__)); TM = json.load(open(D_ + '/times.json')); FPS = 30
T2, T3, END = TM['cut2'], TM['cut3'], TM['end']
CUT0, STEP = T2 + .12, .14                        # when each slice happens (compose uses the same numbers)
TA = 1.15                                         # opening: fly-by, then side angle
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
def blade(P, i, g, t):                            # a glowing cut that drops through the hull
    k = (t - (CUT0 + STEP * i)) / .16
    if not 0 <= k < 1: return
    m = D.materials.get('blade')
    if not m:
        m = D.materials.new('blade'); m.use_nodes = True; n = m.node_tree.nodes; e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, .45, .04, 1); e.inputs[1].default_value = 3.5
        m.node_tree.links.new(e.outputs[0], n['Material Output'].inputs[0])
    y = P.off[i] + CUTS[i + 1] + g[i] / 2
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y, 7.0 - 12.0 * k)); o = C.object; o.scale = (9.0, .05, .09); o.data.materials.append(m); o.name = 'wisp_blade'
def a2(P, t):                                     # sliced like bread, camera races from nose to tail then pulls out
    g = [2.4 * back((t - CUT0 - STEP * i - .06) / .22) if t > CUT0 + STEP * i + .06 else 0.0 for i in range(7)]
    P.explode(g); spin(P, 26 * t); place(P, ry=-3)
    u = sm((t - T2) / (STEP * 7 + .12)); w = out((t - (CUT0 + STEP * 6)) / (T3 - CUT0 - STEP * 6))
    near_c, near_t = mix((-24, -30, 7), (-24, 12, 9), u), mix((0, -13, 0), (0, 15, 0), u)
    cam(mix(near_c, (-30, -50, 30), w), mix(near_t, (1.2, .5, -.5), w), 40, roll=-6 - 4 * u + 3 * w)
    for i in range(7): blade(P, i, g, t)
    stream(-6, t, 7, 70)
def a3(P, t):                                     # whip to the nose, it snaps open, radar sweeps
    k = t - T3; a = out(k / .40); o = back((k - .18) / .42) if k > .18 else 0.0
    P.explode([0] + [2.4 + .6 * a] * 6); spin(P, 26 * t); place(P)
    P.hinge.rotation_euler = (math.radians(-92 * o), 0, 0)
    P.radar.rotation_euler = (math.radians(6), 0, math.radians(42 * math.sin(max(0, k - .5) * 5.0)))
    y = P.off[0]; L = END - T3
    if k < 1.45:
        u = sm(k / 1.45)
        cam(mix((-20, y - 26, 12), (-4.6, y - 6.6, 1.0), a), mix((0, y + 6, 0), (.0, y + .7, -.1), a), 40, 4.0 if a > .9 else 11, roll=16 - 8 * u - 10 * (1 - a))
        fill((-2.5, y - 1.5, 1.4), (0, y + 1, -.2), 80)
    else:
        u = out((k - 1.45) / (L - 1.45))
        cam(mix((3.4, y - 4.6, -.5), (2.2, y - 2.7, .15), u), mix((.0, y + .8, -.1), (.0, y + 1.1, -.12), u), 44, 4.0, roll=-7 + 3 * u)
        fill((2.5, y - 1.8, 1.4), (0, y + 1, -.2), 80)
def frame(i):
    t = i / FPS
    f = lambda P: (a1 if t < TA else a1b if t < T2 else a2 if t < T3 else a3)(P, t)
    f.__name__ = f'f{i:04d}'; return f
N = int(round(END * FPS))
