# rigid body drop for the f01 schnitzel heap:  python3 heapsim.py   -> heap_sim.npz (T: n x 4x4 transforms relative to the heap centre, B: which of the 6 cutlets)
import sys, os, math, numpy as np, bpy
FD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [FD + '/../pigeon']
from kit import fb3
src = open(FD + '/shots.py').read(); ns = dict(np=np, fb3=fb3, math=math); exec(src[src.index('_SV = {}'):src.index('def schnitzel(name')], ns)
from scipy.spatial import ConvexHull
N, R, H, SEED = int(os.environ.get('N', 680)), .95, .645, 3
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene; bpy.ops.rigidbody.world_add(); rw = sc.rigidbody_world; rw.substeps_per_frame = 12; rw.solver_iterations = 25; sc.frame_end = 200; rw.point_cache.frame_end = 200
def mesh(name, v, f): me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, p)) for p in v], [], [tuple(map(int, q)) for q in f]); me.update(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
# the core mound and the floor (passive)
a = np.linspace(0, 6.2832, 65)[:-1]; q = np.linspace(0, 1, 25); r0, h0 = R * .9, H * .90
PW = 1.25; a = np.linspace(0, 6.2832, 129)[:-1]; q = np.linspace(0, 1, 49); V = np.array([(r0 * u * math.cos(t), r0 * u * math.sin(t), -.01 + h0 * (1 - u ** PW) + .03 * min(1, 4 * (1 - u)) * fb3(np.array([[6 * u * math.cos(t), 6 * u * math.sin(t), 0.]]), 3)[0]) for u in q for t in a]); n = len(a)
F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(q) - 1) for j in range(n)]
core = mesh('core', V, F); floor = mesh('floor', [(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [(0, 1, 2, 3)])
for o in (core, floor):
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.rigidbody.object_add(type='PASSIVE'); o.rigid_body.collision_shape = 'MESH'; o.rigid_body.mesh_source = 'BASE'; o.rigid_body.friction = 1.0; o.rigid_body.restitution = 0; o.rigid_body.collision_margin = .002; o.select_set(False)
# 6 proxies: convex hull of each real cutlet
P = []
for i in range(6):
    v = ns['schnv'](40 + i)[0][::40]; h = ConvexHull(v); P.append((v, h.simplices))
g = np.random.default_rng(SEED); O = []; surf = lambda x, y: -.01 + h0 * (1 - min(1, math.hypot(x, y) / r0) ** PW)
pts = []; sp = .16
for L in range(14):                                                   # layers of a jittered hex grid, each layer shifted, dropped just above the one below
    ox, oy = g.uniform(0, sp, 2)
    for iy in range(-12, 13):
        for ix in range(-12, 13):
            x = ox + (ix + .5 * (iy % 2)) * sp + g.uniform(-.006, .006); y = oy + iy * sp * .866 + g.uniform(-.006, .006)
            if math.hypot(x, y) < r0 * .97 * (1 - .05 * L): pts.append((x, y, L))
g.shuffle(pts); pts = sorted(pts[:N] if len(pts) > N else pts, key=lambda p: p[2]); print('pieces', len(pts))
for i, (x, y, L) in enumerate(pts):
    v, f = P[i % 6]; o = mesh(f'p{i}', v, f); e = .01; gx = (surf(x + e, y) - surf(x - e, y)) / (2 * e); gy = (surf(x, y + e) - surf(x, y - e)) / (2 * e)
    import mathutils; nrm = mathutils.Vector((-gx, -gy, 1)).normalized(); q0 = mathutils.Vector((0, 0, 1)).rotation_difference(nrm); q1 = mathutils.Euler((math.radians(g.uniform(-8, 8)), math.radians(g.uniform(-8, 8)), g.uniform(0, 6.28))).to_quaternion()
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q0 @ q1; o.location = mathutils.Vector((x, y, surf(x, y))) + nrm * (.045 + .065 * L)
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.rigidbody.object_add(type='ACTIVE'); b = o.rigid_body; b.collision_shape = 'CONVEX_HULL'; b.mass = .12; b.friction = 1.0; b.restitution = 0; b.linear_damping = .6; b.angular_damping = .8; b.collision_margin = .0015
    b.use_deactivation = True; b.deactivate_linear_velocity = .12; b.deactivate_angular_velocity = .25; o.select_set(False); O.append(o)
import time; t0 = time.time(); Ls = [p[2] for p in pts]
for o in O: o.rigid_body.enabled = False; o.hide_viewport = True
for L in sorted(set(Ls)):                                            # one layer at a time: it falls onto the layers already resting, settles, then stays put
    act = [o for o, l in zip(O, Ls) if l == L]
    for o in act: o.rigid_body.enabled = True; o.hide_viewport = False
    rw.point_cache.frame_start = 1; sc.frame_set(1)
    for fr in range(1, 46): sc.frame_set(fr)
    M_ = [o.matrix_world.copy() for o in act]
    for o, m in zip(act, M_): o.rigid_body.type = 'PASSIVE'; o.rotation_mode = 'QUATERNION'; o.matrix_world = m
    bpy.context.view_layer.update(); print('layer', L, len(act), round(time.time() - t0, 1), flush=True)
    sc.frame_set(1)
T = np.array([np.array(o.matrix_world) for o in O]); B = np.array([i % 6 for i in range(len(O))])
z = T[:, 2, 3]; p = T[:, :3, 3]; d = np.hypot(p[:, 0], p[:, 1] - .03); r = np.hypot(p[:, 0], p[:, 1]); print('z max', z.max().round(3), 'top near seat', p[d < .15, 2].max().round(3) if (d < .15).any() else None, 'r hist', np.histogram(r, bins=[0, .3, .6, .855, 1.0, 1.3, 2])[0])
np.savez(FD + '/heap_sim.npz', T=T, B=B); print('saved', len(T))
