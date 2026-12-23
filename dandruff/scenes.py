# SHOT=<id> T=<sec in shot> RES SMP OUT ; or FR="0:12" to render frames (fps FPS) into OUT dir, building the scene once.
import bpy, os, sys, math, time, numpy as np
from mathutils import Vector, Matrix
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import micro as M
E = os.environ.get; SHOT = E("SHOT", "hook"); RES = int(E("RES", "40")); SMP = int(E("SMP", "16")); OUT = E("OUT", "/tmp/d.png"); FPS = float(E("FPS", "30"))
def reset(world=(0.10, 0.045, 0.03), ws=1.0):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = SMP; c.use_denoising = True; c.device = 'CPU'
    c.use_adaptive_sampling = True; c.adaptive_threshold = 0.05; c.adaptive_min_samples = 8; c.max_bounces = 8; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 6; c.transparent_max_bounces = 12
    r = sc.render; r.resolution_x = 1080; r.resolution_y = 1920; r.resolution_percentage = RES; r.use_persistent_data = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = float(E("EXPO", "0"))
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*world, 1); bg.inputs[1].default_value = ws
    return sc
def area(name, loc, aim, power, size, col):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = power; l.size = size; l.color = col; l.shape = 'DISK'; o = bpy.data.objects.new(name, l); o.location = loc; bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o
class Cam:
    """keys: [(t, loc, aim, lens, fstop, focus_point or None)] smooth between keys (Catmull-Rom on eased time)."""
    def __init__(s, keys, clip=(0.05, 400)):
        c = bpy.data.cameras.new("cam"); c.sensor_width = 36; c.clip_start, c.clip_end = clip; s.o = bpy.data.objects.new("cam", c); bpy.context.scene.collection.objects.link(s.o); bpy.context.scene.camera = s.o; c.dof.use_dof = True; s.k = keys; s.c = c
    def pose(s, t):
        K = s.k; i = 0
        while i < len(K) - 2 and t > K[i + 1][0]: i += 1
        a, b = K[i], K[min(i + 1, len(K) - 1)]; u = 0 if b[0] == a[0] else max(0, min(1, (t - a[0]) / (b[0] - a[0])))
        p, n = K[max(0, i - 1)], K[min(i + 2, len(K) - 1)]
        def cr(j):
            f = lambda k: np.array(k[j], float); P0, P1, P2, P3 = f(p), f(a), f(b), f(n); dt = b[0] - a[0] or 1
            m1 = (P2 - P0) / max(b[0] - p[0], 1e-6) * dt if i > 0 else np.zeros_like(P1); m2 = (P3 - P1) / max(n[0] - a[0], 1e-6) * dt if n is not b else np.zeros_like(P1); h = u
            return (2*h**3-3*h*h+1)*P1 + (h**3-2*h*h+h)*m1 + (-2*h**3+3*h*h)*P2 + (h**3-h*h)*m2
        loc, aim, foc = cr(1), cr(2), cr(5); l = float(cr(3)); f = float(cr(4))
        s.o.location = loc; s.o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); s.c.lens = l; s.c.dof.aperture_fstop = f; s.c.dof.focus_distance = max(0.02, (Vector(foc) - Vector(loc)).length)
WARM = (1.0, 0.76, 0.50); COOL = (0.55, 0.70, 1.0); NEUT = (1.0, 0.93, 0.85)

def scalp(front=-14, seed=4, hairs=None, back=70, red=0.0, step=0.95):
    g = np.random.default_rng(seed); M.HAIRS.clear()
    M.HAIRS += hairs or [(-3.6, 5.0, 1.75, -0.18, -0.10, 0.4, 0), (4.6, 10.5, 1.8, -0.22, 0.10, 2.0, 1), (-8.5, 15, 1.7, -0.15, -0.14, 4.0, 1)]
    tries = 0
    while len(M.HAIRS) < 34 and tries < 4000:
        tries += 1; x = g.uniform(-34, 34); y = g.uniform(14, back)
        if abs(x) > 8 + y * 0.42: continue
        if min(math.hypot(x - h[0], y - h[1]) for h in M.HAIRS) < 6.6: continue
        M.HAIRS.append((x, y, g.uniform(1.5, 1.95), -0.2 + g.uniform(-0.1, 0.1), g.uniform(-0.16, 0.16), g.uniform(0, 6.28), int(g.integers(2))))
    M.ground(-46, 46, front - 6, back + 6, M.ground_mat(red)); pv = M.plate_variants(M.plate_mat(red))
    M.scatter_plates(pv, -15, 15, front, 26, step, 2, near=lambda x, y: np.abs(x) < 9 + np.maximum(0, y + 6) * 0.4)
    M.scatter_plates(pv, -40, 40, 26, back, 1.7, 1, seed=8, near=lambda x, y: np.abs(x) < 9 + y * 0.45)
    hm = M.hair_mat(); M.plant_hairs([M.hair_mesh(hm, seed=1, bend=0.10), M.hair_mesh(hm, seed=2, bend=-0.08)]); return pv
def fungi(centers, seed=1):
    fm = M.fungus_mat(); cm = [M.cell_mesh(fm, i) for i in range(6)]; bm = [M.cell_mesh(fm, i, bud=True) for i in range(3)]
    sm, sb = M.base("slime", (0.75, 0.80, 0.45), 0.25, 0.4, (0.6, 1, 0.5), 0.1); out = []
    for i, (x, y, n, sz, sp) in enumerate(centers):
        c = M.grow_colony(x, y, n, sz, sp, seed + i); out.append(M.Colony(c, cm, bm, seed + i)); M.slime_threads(c, sm, int(n * 0.9), seed + i)
    return out

ANIM = []; t0 = time.time()
if SHOT == "hook":                       # line 1, second half: down between the hair trunks to the living colony at the root
    sc = reset(); scalp()
    ANIM += fungi([(-1.2, 2.3, 230, 0.46, 1.5), (1.9, 0.6, 60, 0.44, 1.2), (-4.6, 1.2, 60, 0.44, 1.2), (3.0, 6.4, 90, 0.45, 1.5), (-7.0, 10.0, 80, 0.46, 1.5), (1.0, 13, 90, 0.46, 1.6)])
    area("key", (-17, -4, 26), (0, 4, 0), 14500, 5, WARM); area("fill", (22, -16, 10), (0, 4, 1), 900, 16, COOL); area("rim", (10, 44, 20), (0, 6, 2), 12000, 12, (1.0, 0.62, 0.35))
    M.crumbs(M.plate_mat(name='crumb'), -9, 9, -8, 14, 900)
    z = float(M.ground_h(np.array([-1.0]), np.array([2.1]))[0])
    cam = Cam([(0.0, (2.5, -9, 21), (-1.5, 9, 6), 24, 5.6, (-3.6, 5, 8)), (0.7, (1.4, -7.5, 7.5), (-1.4, 5, 2.0), 27, 5.0, (-1, 2, z + 1)), (1.6, (0.9, -5.2, z + 3.1), (-0.8, 2.6, z + 1.1), 32, 4.0, (-1, 1.2, z + 1.0))])
bpy.context.view_layer.update(); print("built", round(time.time() - t0, 1), flush=True)
def pose(t):
    for a in ANIM: a.pose(t)
    cam.pose(t)
sc = bpy.context.scene
if E("FR"):
    a, b = [int(v) for v in E("FR").split(":")]; os.makedirs(OUT, exist_ok=True)
    for f in range(a, b): pose(f / FPS); sc.render.filepath = f"{OUT}/{SHOT}_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    pose(float(E("T", "1.6"))); sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
print("done", round(time.time() - t0, 1), flush=True)
