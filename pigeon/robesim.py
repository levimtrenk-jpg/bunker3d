# real cloth for the watchman: a wide wool tunic and a hooded shoulder cape are dropped on his body in the rest pose and gathered by a rope; the result is saved
# python3 robesim.py OUT.npz [preview.png]        (about 2 minutes, once; the render only reads the file)
import sys, os, time; from kit import *; from people import *
def mesh_at_rest(rig, names):
    rig.data.pose_position = 'REST'; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); L = []
    for o in rig.children_recursive:
        if o.type != 'MESH' or not any(k in o.name for k in names): continue
        sv = [(m, m.show_viewport) for m in o.modifiers]
        for m in o.modifiers: m.show_viewport = m.type in ('ARMATURE', 'MASK')
        bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); mx = rig.matrix_world.inverted() @ o.matrix_world; v = np.array([tuple(mx @ q.co) for q in me.vertices]); f = [tuple(p.vertices) for p in me.polygons]; L.append((v, f)); e.to_mesh_clear(); [setattr(m, 'show_viewport', x) for m, x in sv]
    n = 0; V_, F_ = [], []
    for v, f in L: V_.append(v); F_ += [tuple(i + n for i in q) for q in f]; n += len(v)
    return np.vstack(V_), F_
def mk(name, v, f): me = D.meshes.new(name); me.from_pydata([tuple(map(float, q)) for q in v], [], [tuple(map(int, q)) for q in f]); me.update(); return link(D.objects.new(name, me))
def apply(o): bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = D.meshes.new_from_object(e); o.modifiers.clear(); o.data = me; return o
def arr(o): v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', v); return v.reshape(-1, 3)
def loft(C, A, B, k=48):
    """closed tube of ellipses: centres, half widths in x and y (lying in the plane across the path)"""
    C = np.asarray(C, float); t = np.gradient(C, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; a = np.linspace(0, 2 * np.pi, k, endpoint=False); L = []
    for c, d, x, y in zip(C, t, A, B): u = np.cross((0, 1., 0), d); u /= np.linalg.norm(u); w = np.cross(d, u); L.append(c + np.outer(np.cos(a) * x, u) + np.outer(np.sin(a) * y, w))
    v = np.vstack(L); n = len(C); i = np.arange(n * k).reshape(n, k); f = [tuple(q) for q in np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)]; f += [tuple(i[0][::-1]), tuple(i[-1])]; return v, f
def cloth(o, frames, bend=.6, shrink=None, pin=None, mass=.35, self_=True, damp=1.0, q=8):
    m = o.modifiers.new('c', 'CLOTH'); s, c = m.settings, m.collision_settings; s.quality = q; s.mass = mass; s.air_damping = damp; s.tension_stiffness = s.compression_stiffness = 14; s.shear_stiffness = 5; s.bending_stiffness = bend; s.tension_damping = s.compression_damping = 8; s.bending_damping = .6; c.distance_min = .007; c.collision_quality = 3; c.use_self_collision = self_; c.self_distance_min = .005; c.friction = 18; c.self_friction = 5
    if shrink: s.vertex_group_shrink = shrink[0]; s.shrink_min = 0; s.shrink_max = shrink[1]
    if pin: s.vertex_group_mass = pin; s.pin_stiffness = 1
    m.point_cache.frame_start = 1; m.point_cache.frame_end = frames + 2; t = time.time()
    for f in range(1, frames + 1):
        look.S.frame_set(f)
        if f % 10 == 0: print(f, f'{time.time() - t:.0f}s', len(o.data.vertices), flush=True)
    bpy.context.view_layer.update(); apply(o); look.S.frame_set(1); print('cloth', o.name, len(o.data.vertices), f'{time.time() - t:.0f}s', flush=True)
def group(o, name, w): g = o.vertex_groups.new(name=name); [g.add([int(i)], float(w[i]), 'REPLACE') for i in np.nonzero(w > .001)[0]]; return name
def collide(o, th=.004): m = o.modifiers.new('col', 'COLLISION'); o.collision.thickness_outer = th; o.collision.thickness_inner = .03; o.collision.cloth_friction = 20
def remesh(v, f, vox): o = mk('g', v, f); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = vox; m.use_smooth_shade = True; q = o.modifiers.new('s', 'SMOOTH'); q.iterations = 6; q.factor = .5; return apply(o)
def cutv(o, keep):
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[v for v in b.verts if not keep(np.array(v.co))], context='VERTS'); b.to_mesh(o.data); b.free()
def tunic(L, k, h, hd, cuffs_):
    v, f, n = [], [], 0
    for a, b in L: v.append(a); f += [tuple(i + n for i in q) for q in b]; n += len(a)
    o = remesh(np.vstack(v), f, float(os.environ.get("VOX", .0125)) * k); cuffs = [(hd('hand_' + s) + (hd('hand_' + s) - hd('lowerarm_' + s)) * .16, hd('hand_' + s) - hd('lowerarm_' + s)) for s in 'lr']; cutv(o, lambda c: .055 * h < c[2] < .868 * h and not any(((c - p) @ d) > 0 and np.linalg.norm(c - p) < .2 for p, d in cuffs)); V0 = arr(o)
    bz = .605 * h; tors = np.abs(V0[:, 0]) < .30 * k; w = np.exp(-((V0[:, 2] - bz) / (.018 * h)) ** 2) * tors; neck = np.exp(-((V0[:, 2] - .868 * h) / (.018 * h)) ** 2) * (np.abs(V0[:, 0]) < .13 * k) * .55; cloth(o, 75, .35, (group(o, 'waist', np.maximum(w, neck)), .42)); T1 = arr(o); TF = [tuple(p.vertices) for p in o.data.polygons]; m = o.modifiers.new('sm', 'SMOOTH'); m.iterations = 1; m.factor = .35; apply(o); T1 = arr(o); collide(o, .004)
    return T1, V0, TF
def sim(rig, h, seed=1):
    bones = rig.data.bones; hd = lambda n: np.array(bones[n].head_local); B, F_ = mesh_at_rest(rig, ('.body', 'suit', 'shoes')); body = mk('body_col', B, F_); dm = body.modifiers.new('d', 'DECIMATE'); dm.ratio = .22; apply(body); print('body', len(body.data.vertices), flush=True); [o.hide_set(True) for o in rig.children_recursive]; [setattr(m, 'show_viewport', False) for o in rig.children_recursive for m in o.modifiers]; collide(body); g = np.random.default_rng(seed); k = h / 1.684
    # tunic = body tube + two sleeves melted into one piece, cut open at the neck, the wrists and the hem
    zz = np.array([.03, .10, .30, .50, .62, .72, .79, .835, .865, .89]) * h; rx = np.array([.37, .36, .325, .29, .265, .255, .235, .175, .105, .085]) * k; ry = np.array([.33, .32, .285, .245, .215, .205, .185, .140, .100, .085]) * k; y0 = np.array([.01, .01, .01, .015, .02, .025, .025, .010, -.005, -.010]) * k
    from scipy.interpolate import PchipInterpolator as Pc; z = np.linspace(zz[0], zz[-1], 60); L = [loft(np.stack([0 * z, Pc(zz, y0)(z), z], -1), Pc(zz, rx)(z), Pc(zz, ry)(z), 72)]
    for sd in 'lr': p0, p1, p2 = hd('upperarm_' + sd), hd('lowerarm_' + sd), hd('hand_' + sd); P = np.array([p0 + (p0 - p1) * .30, p0, (p0 + p1) / 2, p1, (p1 + p2) / 2, p2, p2 + (p2 - p1) * .28]); t = np.linspace(0, 1, len(P)); u = np.linspace(0, 1, 40); C = np.stack([Pc(t, P[:, i])(u) for i in range(3)], -1); R = Pc(t, np.array([.085, .100, .098, .095, .105, .122, .130]) * k)(u); C[:, 2] -= .02 * u; L.append(loft(C, R, R, 40))
    if os.environ.get('TUNIC'): q = np.load(os.environ['TUNIC']); T1, V0, TF = q['tv'].astype(float), q['t0'], [tuple(int(x) for x in p if x >= 0) for p in q['tf']]; o = mk('g', T1, TF); collide(o, .004)
    else: T1, V0, TF = tunic(L, k, h, hd, cuffs_=None)
    # hood and cape: a cone over the shoulders that closes round the head; pinned at the crown, the rest falls
    q = B[(B[:, 2] > hd('head')[2] + .02) & (np.abs(B[:, 0]) < .14)]; ztop = q[:, 2].max(); cy = (q[:, 1].max() + q[:, 1].min()) / 2 + .012; hx = np.abs(q[:, 0]).max(); hy = (q[:, 1].max() - q[:, 1].min()) / 2; m_, kk = 58, 104; zc = ztop - .075; ph = np.linspace(.06, np.pi / 2, 20); Zd, Rx, Ry = zc + .112 * np.cos(ph), (hx + .034) * np.sin(ph), (hy + .042) * np.sin(ph); u = np.linspace(0, 1, m_ - 19)[1:]          # a real dome over the skull, then the neck, then the wide cape
    ts = np.array([0, .16, .34, .46, .60, .80, 1]); Z = np.r_[Zd, Pc(ts, zc - np.array([0, .07, .16, .215, .260, .325, .395]))(u)]; RX = np.r_[Rx, Pc(ts, [hx + .034, hx + .036, hx + .034, .135, .200, .280, .335])(u)]; RY = np.r_[Ry, Pc(ts, [hy + .042, hy + .040, hy + .020, .135, .185, .240, .285])(u)]; t = np.r_[np.linspace(0, .3, 20), .3 + .7 * u]; op = np.radians(np.interp(t, [0, .12, .22, .30, .42, .54, .64, .8, 1], [6, 28, 46, 52, 52, 40, 22, 14, 12])); vs = []
    for i in range(m_): an = np.linspace(op[i], 2 * np.pi - op[i], kk); back = np.exp(-((an - np.pi) / .7) ** 2) * (.055 * np.exp(-((t[i] - .20) / .10) ** 2)); vs.append(np.stack([np.sin(an) * RX[i], cy - np.cos(an) * RY[i] + back, np.full(kk, Z[i]) + back * .25], -1))
    vs = np.concatenate(vs); i = np.arange(m_ * kk).reshape(m_, kk); fs = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); hood = mk('hood', vs, fs); tt = np.repeat(t, kk); wn = np.exp(-((tt - .60) / .04) ** 2); cloth(hood, 45, 1.6, (group(hood, 'nk', wn), .06), group(hood, 'pin', .5 * np.clip((.26 - tt) / .10, 0, 1)), damp=3, q=6); H1 = arr(hood); m = hood.modifiers.new('sm', 'SMOOTH'); m.iterations = 1; m.factor = .3; apply(hood); H1 = arr(hood)
    return dict(tv=T1, tf=np.array([q + (-1,) * (4 - len(q)) for q in TF]), t0=V0, hv=H1, hf=fs, h0=vs, h=h), body
if __name__ == '__main__':
    begin(520, 24, .05, 0, None); g = Guy('dold', (0, 0, 0), 0); t = time.time(); r, body = sim(g.rig, g.h); np.savez_compressed(sys.argv[1], **{k: np.asarray(v, np.float32 if k[1:] in ('v', '0', '') else np.int32) for k, v in r.items()}); print('total', f'{time.time() - t:.0f}s', len(r['tv']), len(r['hv']))
    if len(sys.argv) > 2:
        plain('wl', (.20, .11, .06), .95, sc=30); [setattr(o, 'hide_render', True) for o in g.rig.children_recursive if 'hair' in o.name]; [setattr(o, 'hide_render', True) for o in D.objects if o.name.startswith(('g', 'hood', 'body_col')) and o.type == 'MESH']
        for a, b in (('tv', 'tf'), ('hv', 'hf')): poly('x', r[a], [tuple(int(x) for x in q if x >= 0) for q in r[b]], 'wl')
        sky(light=.5, view=.4); sun(200, 28, 4, (1, .8, .6), 2)
        for i, a in enumerate((200, 30, 110)): e = math.radians(a - 90); cam((3.4 * math.cos(e), 3.4 * math.sin(e), 1.3), (0, 0, .86), 50); render(f'{sys.argv[2]}{i}.png')
