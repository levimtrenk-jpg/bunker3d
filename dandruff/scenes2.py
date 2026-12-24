# Rest of the film, micro shots. SHOT=gland|acid|split|layers|clump|flake|rinse|home
import bpy, os, sys, math, time, numpy as np
from mathutils import Vector, Matrix, Euler
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); os.environ.setdefault("SHOT", "gland")
src = open(here + "/scenes.py").read(); exec(compile(src[:src.index('ANIM = []; t0')], "scenes_head", "exec")); src2 = src[src.index("def knit("):src.index('if SHOT == "fabric"')]
ANIM = []; t0 = time.time(); exec(compile(src2, "scenes_knit", "exec"))
from scipy.spatial import cKDTree
G_ = np.random.default_rng(17)
def light(k=14500, f=900, r=28000, ks=5, col=(0.42, 0.80, 1.0), aim=(0, 4, 0)): area("key", (-17, -4, 26), aim, k, ks, WARM); area("fill", (22, -16, 10), aim, f, 16, COOL); area("rim", (10, 44, 20), aim, r, 9, col)
def section_mat():
    m, b = M.base("section", (0.7, 0.3, 0.25), 0.68, 0.30, (1, 0.35, 0.2), 0.35, haze=False); c = M.N(m, "ShaderNodeCombineColor")
    for i, k in enumerate(("cr", "cg", "cb")): M.L(m, M.attr(m, k), c.inputs[i])
    n = M.ntex(m, 4, 9, 0.7); q = M.N(m, "ShaderNodeMapRange"); q.inputs[1].default_value = .3; q.inputs[2].default_value = .72; q.inputs[3].default_value = 0.70; q.inputs[4].default_value = 1.18; M.L(m, n, q.inputs[0]); M.L(m, M.mixc(m, 1.0, c.outputs[0], q.outputs[0], 'MULTIPLY'), b.inputs["Base Color"])
    M.bump(m, b, M.ntex(m, 11, 10, 0.75), 0.6, 0.07); return m
def blobmesh(seed, m, sub=4, lump=0.22, f=1.1):
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); V = np.array([v.co for v in bm.verts]); d = 1 + lump * M.noise3(V[:, 0] * f, V[:, 1] * f, V[:, 2] * f + seed * 7) + 0.05 * M.noise3(V[:, 0] * 6, V[:, 1] * 6, V[:, 2] * 6 + seed)
    for v, k in zip(bm.verts, d): v.co *= k
    me = bpy.data.meshes.new("blob"); bm.to_mesh(me); bm.free(); me.materials.append(m); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); return me
def put(me, loc, s, rot=None, name="o"): o = M.link(bpy.data.objects.new(name, me)); o.matrix_world = Matrix.LocRotScale(Vector(loc), Euler(rot or (0, 0, 0)), Vector(s if hasattr(s, "__len__") else (s, s, s))); return o
if SHOT in ("gland", "layers", "clump", "flake"): M.HAZE.update(d0=48.0, d1=140.0)      # the subject itself stands far from the camera here
if SHOT == "gland":                       # line 5: the skin cut open: hair, its follicle, the lobed yellow gland that pumps oil up to the colony
    sc = reset((0.025, 0.055, 0.065)); FX = lambda z: 0.0 + 0.085 * z; WF = lambda z: 2.55 + 0.55 * np.exp(-((z + 24) / 2.6) ** 2) - 0.35 * np.exp(-((z + 5) / 3) ** 2)
    M.HAIRS[:] = [(0, 0.35, 1.75, 0, -0.085, 0.3, 0)]; xs = np.linspace(-15, 15, 560); zs = np.linspace(-31, 1.2, 620); X, Z = np.meshgrid(xs, zs); top = M.ground_h(xs, np.zeros_like(xs)) * 0.55; top = np.where(np.abs(xs) < 3.0, np.minimum(top, 0.9), top); Z = -31 + (Z + 31) / 32.2 * (31 + top[None])
    dep = top[None] - Z; ep = 5.2 + 1.15 * np.sin(X * 0.95 + 1.3 * M.noise3(X * .2, 1, 1)) + 0.7 * M.noise3(X * .5, 2, 5)                                       # wavy lower edge of the epidermis
    pts = np.stack([G_.uniform(-15.5, 15.5, 2300), -G_.uniform(-1.5, 7.8, 2300)], 1); tr = cKDTree(pts * [1, 1.35]); d, i = tr.query(np.stack([X.ravel(), Z.ravel() * 1.35], 1), k=2); edge = (d[:, 1] - d[:, 0]).reshape(X.shape); d1 = d[:, 0].reshape(X.shape); tint = G_.uniform(-.06, .06, 2300)[i[:, 0]].reshape(X.shape)
    ker = M.smooth(1.5, 0.7, dep); epi = M.smooth(0.25, -0.25, dep - ep); fat = M.smooth(-0.8, 0.8, dep - (24.5 + 1.6 * M.noise3(X * .16, Z * .1, 9)))
    fib = 0.5 + 0.5 * np.sin(9 * M.fbm(X * .22, Z * .75, 4, 4) * 2 + Z * 1.1); C = np.zeros(X.shape + (3,)); C[:] = np.array([0.74, 0.34, 0.27]) + (fib[..., None] - .5) * np.array([0.20, 0.17, 0.14])
    ec = np.array([0.86, 0.42, 0.34]) * (0.86 + 0.5 * tint[..., None] * 3) - 0.20 * np.exp(-(edge[..., None] / 0.06) ** 2) * np.array([.8, .9, .8]) - 0.34 * M.smooth(0.24, 0.15, d1)[..., None] * np.array([.7, .8, .4]); ec = ec * (1 - 0.35 * M.smooth(1.0, -0.2, ep - dep)[..., None] * np.array([.6, 1, .7])); C = C * (1 - epi[..., None]) + ec * epi[..., None]
    lam = 0.5 + 0.5 * np.sin(dep * 24 + 5 * M.noise3(X * .9, Z * .5, 2)); C = C * (1 - ker[..., None]) + (np.array([0.88, 0.68, 0.50]) - 0.22 * lam[..., None]) * ker[..., None]
    fc_, fi = cKDTree(np.stack([G_.uniform(-16, 16, 150), G_.uniform(-32, -21, 150)], 1)).query(np.stack([X.ravel(), Z.ravel()], 1), k=2); fe = (fc_[:, 1] - fc_[:, 0]).reshape(X.shape); C = C * (1 - fat[..., None]) + (np.array([0.93, 0.66, 0.20]) - 0.35 * np.exp(-(fe[..., None] / .10) ** 2)) * fat[..., None]
    Y = 0.35 * (1 - np.exp(-(edge / .10) ** 2)) * epi * (1 - ker) * -0.35 + 0.16 * lam * ker * -1 - 0.10 * fib * (1 - epi) * (1 - fat) - fat * 0.55 * (1 - np.exp(-(fe / .28) ** 2)) + 0.10 * M.fbm(X * 2, Z * 2, 6, 4)
    dx = X - FX(Z); w = WF(Z); ins = np.clip(1 - (dx / w) ** 2, 0, 1); sh = M.smooth(1.55, 1.0, np.abs(dx) / w) * M.smooth(27.5, 26.0, -Z); bot = M.smooth(-26.4, -25.2, Z); Y = Y + np.sqrt(ins) * w * 0.98 * bot; ln_ = 0.5 + 0.5 * np.sin(np.abs(dx) * 13); C = C * (1 - sh[..., None]) + (np.array([0.62, 0.22, 0.20]) + 0.16 * ln_[..., None]) * sh[..., None]; C = C * (1 - 0.35 * (ins ** .5 * bot)[..., None])
    GC = np.array([6.3, -11.2]); u = np.clip(((X - 2.2) * 1 + (Z + 7.2) * 0) / 3.0, 0, 1); duct = np.exp(-(((Z - (-7.0 - 1.05 * (X - 1.9))) / 0.62) ** 2)) * M.smooth(1.6, 2.4, X) * M.smooth(6.0, 5.0, X); Y += 0.9 * duct; C = C * (1 - 0.8 * duct[..., None]) + np.array([0.95, 0.62, 0.16]) * 0.8 * duct[..., None]
    sac = M.smooth(4.9, 4.3, np.hypot((X - GC[0]) * 0.86, (Z - GC[1]) * 0.80)); Y += 1.5 * sac; C = C * (1 - .6 * sac[..., None]) + np.array([0.55, 0.20, 0.13]) * .6 * sac[..., None]
    C = np.clip(C, 0.02, 1); M.link(bpy.data.objects.new("cut", M.mesh("cut", np.stack([X, Y, Z], -1).reshape(-1, 3), M.grid_faces(560, 620), section_mat(), True, dict(cr=C[..., 0], cg=C[..., 1], cb=C[..., 2]))))
    gm, gb = M.base("sebum", (0.95, 0.60, 0.14), 0.42, 0.6, (1, 0.6, 0.2), 0.5, haze=False, spec=0.45); v = M.N(gm, "ShaderNodeTexVoronoi", feature='DISTANCE_TO_EDGE'); v.inputs["Scale"].default_value = 3.4; tc = M.N(gm, "ShaderNodeTexCoord"); M.L(gm, tc.outputs["Object"], v.inputs[0]); r = M.ramp(gm, [(0, (0.80, 0.42, 0.08)), (0.06, (0.90, 0.54, 0.12)), (0.4, (0.98, 0.70, 0.22))]); M.L(gm, v.outputs[0], r.inputs[0]); M.L(gm, r.outputs[0], gb.inputs["Base Color"]); M.bump(gm, gb, v.outputs[0], 0.45, 0.10)
    lob = []; bms = [blobmesh(i, gm) for i in range(6)]
    for i in range(24): a = i * 2.4; rr = 3.35 * math.sqrt((i + .5) / 24); lob.append((put(bms[i % 6], (GC[0] + rr * math.cos(a) / .9, 0.75 - 0.35 * (1 - rr / 3.4) + G_.normal(0, .1), GC[1] + rr * math.sin(a) / .84), 1.05 * G_.uniform(.85, 1.15), tuple(G_.uniform(0, 6, 3))), G_.uniform(0, 6.28), rr))
    vm, vb = M.base("vessel", (0.42, 0.02, 0.02), 0.5, 0.3, haze=False); vb2 = M.base("vein", (0.12, 0.06, 0.18), 0.5, 0.3, haze=False)[0]
    for k in range(9): t = np.linspace(0, 1, 60); x0 = G_.uniform(-14, 13); zz = -22.5 + 15 * t * G_.uniform(.7, 1); xx = x0 + 2.2 * M.noise3(t * 2.4, k * 3, 1) * 2; M.tubes("v", [(np.stack([xx, np.full(60, -0.02) + 0.12 * M.noise3(t * 5, k, 2), zz], 1), 0.34 * (1 - .75 * t) + .03)], vm if k % 2 else vb2)
    hm = M.hair_mat(); hme = M.hair_mesh(hm, seed=1, length=62, bend=0.0, z0=-25); ho = put(hme, (0, 0.55, 0), 1.0, (0, 0.085, 0.4), "hairs"); bulb = put(blobmesh(9, M.base("bulb", (0.16, 0.06, 0.05), 0.6, 0.2, haze=False)[0], 4, .1), (FX(-25), 0.75, -24.6), (2.15, 1.7, 2.3)); pap = put(blobmesh(11, vm, 3, .1), (FX(-26), -0.55, -25.6), (0.8, 0.6, 1.0))
    pv = M.plate_variants(M.plate_mat()); M.CLEAR.clear(); gh = M.ground_h; M.ground_h = lambda x, y: gh(x, y) * 0.55 * (1 - 0) ; M.ground(-15, 15, 0.0, 26, M.ground_mat()); M.scatter_plates(pv, -15, 15, 0.35, 26, 0.95, 2); fm = M.fungus_mat(); cm = [M.cell_mesh(fm, i) for i in range(6)]; bm_ = [M.cell_mesh(fm, i, bud=True) for i in range(3)]
    for q, (cx, cy, n) in enumerate(((3.6, 1.0, 70), (-3.7, 1.2, 60), (0.4, 3.6, 50))): ANIM.append(M.Colony(M.grow_colony(cx, cy, n, 0.46, 1.2, 5 + q, floor=0.25), cm, bm_, 3 + q))
    om = M.oil_mat(); dr = [(put(blobmesh(30 + i % 4, om, 3, .12), (0, 0, 0), 1), i / 26, G_.uniform(-1, 1), G_.uniform(.28, .52)) for i in range(26)]
    class Flow:                                                   # lobes squeeze in turn, drops leave through the duct and climb along the hair
        def pose(s, t):
            for o, ph, rr in lob: k = 1 + 0.07 * math.sin(4.2 * t + ph); o.scale = (1.05 * k, 1.05 * k, 1.05 * k)
            for o, u0, sd, r in dr:
                u = (u0 + 0.16 * t) % 1.0
                if u < 0.22: q = u / .22; x = 5.6 - 3.7 * q; z = -10.9 + 3.6 * q + .3 * math.sin(3 * q); y = 0.35
                else: q = (u - .22) / .78; z = -7.0 + 8.6 * q; sdx = 1.95 if sd > -0.35 else -1.95; x = FX(z) + sdx * (1 if sd > -0.35 else 1); y = -0.15 + 0.1 * math.sin(20 * q)
                k = min(1, u / .05, (1 - u) / .04); o.matrix_world = Matrix.LocRotScale(Vector((x, y, z)), Euler((0, 0, 0)), Vector((r * k, r * k, r * 1.35 * k)))
    ANIM.append(Flow()); area("key", (-20, -26, 20), (1, 0, -8), 15000, 8, WARM); area("fill", (24, -26, -6), (1, 0, -10), 3600, 18, COOL); area("rim", (6, 34, 24), (0, 4, 0), 17000, 9, RIMC)
    cam = Cam([(0.0, (-3.0, -30, 8.5), (0.8, 0, -2.0), 40, 5.6, (0, 0, 0)), (1.6, (1.5, -34, -3.0), (1.9, 0, -8.0), 40, 5.6, (2, 0, -8)), (4.2, (3.0, -27, -5.0), (2.4, 0, -6.6), 40, 5.6, (3, 0, -7))])
if SHOT in ("acid", "split"):              # line 6: after the meal, drops of acid stay behind and bite the skin. line 7: calm half / stressed half
    sc = reset(); red = 0.62 if SHOT == "acid" else 0.0
    if SHOT == "acid": scalp(red=0.18)
    else:
        scalp(hairs=[(-5.4, 7.0, 1.75, -0.18, -0.12, 0.4, 0), (5.6, 7.6, 1.8, -0.2, 0.14, 2.0, 1), (-0.6, 17, 1.7, -.2, 0, 1, 0)]); rm = M.plate_mat(0.72, "plateR"); vr = {}
        for o in list(bpy.data.objects):
            if o.name.startswith("pl") and o.matrix_world.translation.x > 0.25 + 0.7 * math.sin(o.matrix_world.translation.y * .7):
                k = o.data.name
                if k not in vr: vr[k] = o.data.copy(); vr[k].materials.clear(); vr[k].materials.append(rm)
                o.data = vr[k]; o["st"] = 1
    am, ab = M.base("acid", (0.90, 1.0, 0.15), 0.04, spec=0.6); ab.inputs["Transmission Weight"].default_value = 0.93; ab.inputs["IOR"].default_value = 1.38; ab.inputs["Emission Color"].default_value = (0.72, 1.0, 0.06, 1); ab.inputs["Emission Strength"].default_value = 0.07
    rs = np.random.default_rng(12); drops = []; dm = [blobmesh(40 + i, am, 3, .10) for i in range(4)]
    def gz(x, y): return float(M.ground_h(np.array([x]), np.array([y]))[0])
    if SHOT == "acid":
        ANIM += fungi([(-1.0, 3.0, 150, 0.46, 1.7), (2.6, 1.8, 60, 0.45, 1.2), (3.0, 6.4, 90, 0.45, 1.5), (-7, 10, 80, .46, 1.5)], 3); P = [(rs.uniform(-3.4, 3.4), rs.uniform(-3.6, 1.4), rs.uniform(.13, .36)) for _ in range(42)]
        hm_, hb_ = M.base("burn", (0.75, 0.05, 0.02), 0.6, 0.5); 
        for x, y, r in P: M.link(bpy.data.objects.new("burn", M.mesh("burn", [((x + rr * r * math.cos(a) * 2.6), (y + rr * r * math.sin(a) * 2.6), gz(x + rr * r * math.cos(a) * 2.6, y + rr * r * math.sin(a) * 2.6) + 0.36 - .3 * rr) for rr in (0.0001, .5, 1) for a in np.linspace(0, 2 * np.pi, 20, endpoint=False)], M.grid_faces(20, 3, True), hm_)))
    else: P = [(rs.uniform(-6, 6), rs.uniform(-3.6, 6), rs.uniform(.16, .40)) for _ in range(34)]; ANIM += fungi([(-3.0, 3.2, 70, .46, 1.3), (3.2, 3.0, 70, .46, 1.3)], 3)
    bpy.context.view_layer.update(); dg_ = bpy.context.evaluated_depsgraph_get(); TOP = {}
    for x, y, r in P: h = bpy.context.scene.ray_cast(dg_, Vector((x, y, 40)), Vector((0, 0, -1))); TOP[(x, y)] = h[1].z if h[0] and h[1].z < 6 else gz(x, y) + .4
    for i, (x, y, r) in enumerate(P): drops.append((put(dm[i % 4], (x, y, gz(x, y) + .5), r), (x, y, r), rs.uniform(0, 1.2) if SHOT == "acid" else 0))
    class Drip:
        def pose(s, t):
            for o, (x, y, r), t1 in drops:
                k = M.ease((t - t1 + .4) / .5); w = 1 + .05 * math.sin(9 * t + x * 3); o.matrix_world = Matrix.LocRotScale(Vector((x, y, TOP[(x, y)] + r * .42 + 1.6 * (1 - k) ** 2)), Euler((0, 0, x)), Vector((r * w * max(k, .01), r / w * max(k, .01), r * .72 * max(k, .01))))
            if SHOT == "split":
                if not hasattr(s, "st"): s.st = [(o, o.matrix_world.copy(), rs.uniform(0, 6.28), rs.uniform(.35, 1.0), Vector((rs.normal(), rs.normal(), 0)).normalized()) for o in bpy.data.objects if "st" in o.keys()]
                p_ = M.ease((t - 1.9) / 1.6)          # the stressed half: plates swell, shiver and curl up at the rim
                for o, m0, ph, am_, ax_ in s.st: o.matrix_world = Matrix.Translation(m0.translation + Vector((0, 0, p_ * am_ * (.16 + .05 * math.sin(7.5 * t + ph))))) @ Matrix.Rotation(p_ * am_ * (.34 + .07 * math.sin(6 * t + ph)), 4, ax_) @ m0.to_3x3().to_4x4()
    ANIM.append(Drip()); light(aim=(0, 2, 0)); z = gz(0, 1)
    cam = Cam([(0.0, (1.6, -8.2, z + 5.0), (0.0, 1.0, z + 0.4), 34, 4.5, (0, -1.2, z + .5)), (2.2, (0.9, -6.4, z + 3.6), (0.1, 0.9, z + 0.4), 34, 4.5, (0, -1.4, z + .5))]) if SHOT == "acid" else Cam([(0.0, (0.1, -12.5, z + 8.4), (0.0, 1.6, z + 0.8), 34, 6, (0, -.5, z + .5)), (4.4, (0.1, -10.2, z + 7.0), (0.0, 1.4, z + 0.8), 34, 6, (0, -.5, z + .5))])
if SHOT in ("layers", "clump"):            # lines 9-11: skin cells ride up like an escalator: a month on the left, a week on the right; the fast ones do not let go and clump
    sc = reset((0.03, 0.065, 0.075)); rs = np.random.default_rng(21); n, k_ = 44, 22; u = np.linspace(-np.pi / 2, np.pi / 2, k_); th = np.linspace(0, 2 * np.pi, n, endpoint=False); pw = lambda a, p: np.sign(a) * np.abs(a) ** p
    def pillow(seed, m): 
        X = pw(np.cos(u), .45)[:, None] * pw(np.cos(th), .62); Y = pw(np.cos(u), .45)[:, None] * pw(np.sin(th), .62); Z = np.repeat(pw(np.sin(u), .55)[:, None], n, 1); V = np.stack([X, Y, Z], -1).reshape(-1, 3); V = V * (1 + .10 * M.noise3(V[:, 0] * 1.2, V[:, 1] * 1.2, V[:, 2] * 1.2 + seed * 5) + .025 * M.noise3(V[:, 0] * 6, V[:, 1] * 6, V[:, 2] * 6 + seed))[:, None]; return M.mesh("cell", V, M.grid_faces(n, k_, True), m)
    m, b = M.base("cellm", (.8, .3, .3), 0.6, 0.5, (1, .4, .3), .3, haze=False, spec=.35); oi = M.N(m, "ShaderNodeObjectInfo"); q = M.N(m, "ShaderNodeMapRange"); q.inputs[1].default_value = .3; q.inputs[2].default_value = .7; q.inputs[3].default_value = .68; q.inputs[4].default_value = 1.15; M.L(m, M.ntex(m, 3.5, 9, .7), q.inputs[0]); M.L(m, M.mixc(m, 1.0, oi.outputs["Color"], q.outputs[0], 'MULTIPLY'), b.inputs["Base Color"]); M.bump(m, b, M.ntex(m, 9, 10, .75), .7, .05)
    nm = M.base("nuc", (.20, .03, .10), .5, .3, haze=False)[0]; cel = [pillow(i, m) for i in range(6)]; shed = M.plate_variants(M.plate_mat(0, 'shed'), 10); nuc = blobmesh(3, nm, 3, .15); H0, H1 = 0.0, 15.0; cells = []
    prof = lambda z: 0.80 * (1 - M.ease((z - 4.5) / 7.5)) + 0.085; Hs = [0.0]
    while Hs[-1] < H1: Hs.append(Hs[-1] + 2.02 * prof(Hs[-1]))
    Hs = np.array(Hs); nr = len(Hs) - 1; zof = lambda r: np.interp(r, np.arange(nr + 1), Hs)
    for side in (0, 1):
        for c in range(6 if SHOT == 'clump' else 5):
            for d in range(4):
                for r in range(nr): cells.append((side, c, d, r, put(cel[int(rs.integers(6))], (0, 0, 0), 1), put(nuc, (0, 0, 0), 1), rs.uniform(-.12, .12), rs.uniform(-.12, .12), rs.uniform(0, 6.28), rs.uniform(0, 1)))
    col = lambda f: tuple(np.array([.70, .16, .17]) * (1 - f) + np.array([.90, .62, .42]) * f)
    class Lift:
        def pose(s, t):
            for side, c, d, r, o, nu, jx, jy, rot, sd in cells:
                sp = 0.55 if side == 0 else 3.3; rr = (r + sp * t + 0.5 * (c % 2)) ; rr = rr % nr; z = float(zof(rr)); h = prof(z); f = M.ease((z - 4) / 8.0); wd = 0.86 + 0.28 * f; x = (1 if side else -1) * (0.95 + 1.62 * c + .45) + jx + (0.8 * (int(rr + 100) % 2) if False else 0); y = d * 1.62 + jy
                end = M.ease((rr - nr + 1.6) / 1.6); lift_ = end * (1.5 if side == 0 else .5); tl = end * (sd - .5) * (2.4 if side == 0 else .9)
                if side: z += .35 * f * math.sin(3 * x + 2 * y + 5 * sd); tl += f * (sd - .5) * .9
                o.matrix_world = Matrix.LocRotScale(Vector((x + (sd - .5) * lift_, y - (.6 * lift_ if side == 0 else 0), z + h + lift_ * .8)), Euler((tl, tl * .7, .12 * math.sin(rot))), Vector((wd, wd, h * (1 if not side else 1 + .3 * f)))); kk = 1;
                if side == 0:
                    if "me0" not in o: o["me0"] = 1; s.keep = getattr(s, "keep", {}); s.keep[o.name] = o.data
                    fly = end > .02; o.data = shed[int(sd * 9.99)] if fly else s.keep[o.name]
                    if fly: o.matrix_world = o.matrix_world @ Matrix.Diagonal((.85, .85, 9.0, 1))
                o.color = (*col(f), 1)
                ns = .30 * (1 - f) * (1.0) + (.20 if side else 0) * f; nu.matrix_world = Matrix.LocRotScale(o.matrix_world.translation + Vector((0, -wd * .80, 0)), Euler((0, 0, 0)), Vector((ns + .001, .16 * min(1, ns * 5), min(ns, h * .8) + .001))); nu.hide_render = ns < .04
    ANIM.append(Lift())
    gm = M.ground_mat(); xg, yg = np.meshgrid(np.linspace(-16, 16, 200), np.linspace(-9, 12, 140)); g0 = M.link(bpy.data.objects.new('derm', M.mesh('derm', np.stack([xg, yg, .95 + .5 * M.fbm(xg * .5, yg * .5, 2, 4) - .05 * np.maximum(0, -1.5 - yg) ** 1.6], -1).reshape(-1, 3), M.grid_faces(200, 140), gm)))
    fm = flake_m = None; import groom as G; pm_ = M.plate_mat(.0, "crust", 0.45); pv = M.plate_variants(pm_, 12); big = []
    for i in range(300 if SHOT == "clump" else 190): x = rs.uniform(.6, 9.6); y = rs.uniform(-.6, 6); lay = rs.random(); hh = 1.9 * math.exp(-((x - 4.6) / 2.6) ** 2 - ((y - 2.0) / 2.4) ** 2) + .15; big.append((put(pv[int(rs.integers(12))], (0, 0, 0), 1), x, y, H1 + .2 + lay * hh * 1.7, tuple(rs.normal(0, .35, 2)) + (rs.uniform(0, 6.28),), rs.uniform(.7, 1.25), lay))
    class Pile:
        def pose(s, t):
            for o, x, y, z, e, sc_, lay in big:
                if SHOT == "clump":          # 40% are already stuck; the rest ride up from below, tug to get free, and are pulled back onto the pile
                    q = (lay * 7.77) % 1; a_ = -9 if q < .40 else .05 + 2.3 * (q - .40) / .60; k = M.ease((t - a_) / .55); u = max(0, t - a_ - .5); tug = math.exp(-2.4 * u) * math.sin(9.0 * u) if a_ > 0 else 0; sw = .035 * math.sin(3.1 * t + 9 * lay)
                    o.matrix_world = Matrix.LocRotScale(Vector((x + (1 - k) * .5 * math.sin(20 * lay), y - (1 - k) * 1.2, z - 2.4 * (1 - k) + .32 * tug + .5 * sw)), Euler((e[0] + (1 - k) * 1.1 + .30 * tug + sw, e[1] + .22 * tug - sw, e[2])), Vector((sc_, sc_, sc_)) * max(k, .001)); continue
                k = M.ease((t + 1.0 - 1.6 * lay) / .5) if SHOT == "layers" else 1; o.matrix_world = Matrix.LocRotScale(Vector((x, y, z - .8 * (1 - k))), Euler(e), Vector((sc_, sc_, sc_)) * max(k, .001))
    ANIM.append(Pile()); area("key", (-20, -24, 30), (0, 0, 8), 15000, 7, WARM); area("fill", (24, -26, 8), (0, 0, 8), 3400, 18, COOL); area("rim", (8, 30, 26), (0, 2, 12), 22000, 9, RIMC)
    cam = Cam([(0.0, (0.0, -27, 14), (0.0, 1, 8.6), 36, 6.3, (0, -.6, 9)), (4.0, (0.0, -24, 16.5), (0.0, 1, 9.4), 36, 6.3, (0, -.6, 10))]) if SHOT == "layers" else Cam([(0.0, (0.2, -12.5, 21.5), (4.6, 1.6, 15.2), 46, 5, (4.4, .2, 16.0)), (3.4, (2.4, -10.5, 20.0), (4.7, 1.6, 15.5), 46, 5, (4.5, .2, 16.2))])
if SHOT == "flake":                       # line 12: the flake up close: thousands of dead cells stuck together
    sc = reset((0.16, 0.24, 0.25), 0.35); gz = lambda x, y: 0.006 * np.maximum(0, np.asarray(y) - 4) ** 2 + 0.5 * M.noise3(np.asarray(x) * .06, np.asarray(y) * .10, 3.3); knit(30, 40, yarn_mat(), gz); under(50, gz); pm_ = M.plate_mat(0, "fl", 0.95); pv = M.plate_variants(pm_, 16); rs = np.random.default_rng(5); N_ = 3400; out = []
    for i in range(N_): a = rs.uniform(0, 6.28); r = math.sqrt(rs.random()); R_ = 4.0 * (1 + .22 * math.sin(3 * a + 1) + .12 * math.sin(7 * a)); x, y = R_ * r * math.cos(a), R_ * .78 * r * math.sin(a); lay = rs.random(); th_ = (1.5 * (1 - r ** 2.2) + .22) * (1 + .3 * math.sin(2.1 * x) * math.cos(1.7 * y)); s_ = rs.uniform(.16, .30); out.append(put(pv[int(rs.integers(16))], (x + .2, y + 1, .42 + lay * th_ + .25 * (r ** 6)), (s_, s_, s_ * 1.1), (rs.normal(0, .30) - .5 * r * math.sin(a) * .5, rs.normal(0, .30) + .5 * r * math.cos(a) * .5, rs.uniform(0, 6.28))))
    area("key", (-16, -16, 26), (0, 1, 0), 19000, 6, (1.0, 0.84, 0.64)); area("fill", (24, -20, 12), (0, 0, 0), 2200, 18, COOL); area("rim", (8, 26, 14), (0, 2, 0), 19000, 8, RIMC)
    piv = Vector((.2, 1.0, .4)); mm = [(o, o.matrix_world.copy(), rs.uniform(0, 6.28)) for o in out]; loose = [(put(pv[int(rs.integers(16))], (0, 0, 0), .001), rs.uniform(-4.5, 4.8), rs.uniform(-3.5, 5), rs.uniform(-1.2, 1.9), rs.uniform(.13, .26), rs.uniform(0, 6.28)) for _ in range(80)]
    class Rock:
        def pose(s, t):
            R_ = Matrix.Translation(piv) @ Euler((.030 * math.sin(2.3 * t), .036 * math.sin(1.9 * t + 1), .02 * math.sin(1.4 * t))).to_matrix().to_4x4() @ Matrix.Translation(-piv)
            for o, m0, ph in mm: o.matrix_world = R_ @ m0
            for o, x, y, t1, r, ph in loose:
                h = max(0.0, t1 + 1.2 - t); ins = ((x - .2) / 4.0) ** 2 + ((y - 1) / 3.1) ** 2; fl = float(gz(x, y)) + (.8 + 1.5 * max(0, 1 - ins)) if ins < 1 else float(gz(x, y)) + .55
                o.matrix_world = Matrix.LocRotScale(Vector((x + .35 * math.sin(3 * h + ph) * min(1, h), y, fl + 3.4 * h)), Euler((1.3 * h + .2, 1.7 * h * math.sin(ph), ph)), Vector((r, r, r * 1.1)))
    ANIM.append(Rock()); cam = Cam([(0.0, (1.0, -7.2, 5.4), (0.4, .3, 1.5), 55, 4.0, (.3, -1.2, 1.9)), (3.0, (1.9, -17.5, 11.6), (0.2, 1.2, .9), 48, 5.0, (.3, -.6, 1.6))])
if SHOT == "rinse":                       # line 14: foam and water sweep the oil away from between the hairs
    sc = reset((0.34, 0.33, 0.33), 0.55); scalp(); rs = np.random.default_rng(3); wf, wfb = M.base('foamw', (0.62, 0.63, 0.62), 0.35, 0.7, (1, 1, 1), 0.25, spec=.5); bmw = blobmesh(2, wf, 3, 0.0); fb, bb = M.base("bubble", (0.97, 0.98, 1.0), 0.03, spec=.6); bb.inputs["Transmission Weight"].default_value = 0.94; bb.inputs["IOR"].default_value = 1.12; bb.inputs["Coat Weight"].default_value = 1.0
    om = M.oil_mat(); bm = blobmesh(1, fb, 4, 0.0); bub = []; sc.cycles.transparent_max_bounces = 40          # soap film, not a glass ball: clear in the middle, bright rim
    Nd = fb.node_tree.nodes; fr = M.N(fb, "ShaderNodeLayerWeight"); fr.inputs[0].default_value = 0.16; gl = M.N(fb, "ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.03; tr = M.N(fb, "ShaderNodeBsdfTransparent"); mxs = M.N(fb, "ShaderNodeMixShader"); fr.inputs[0].default_value = 0.5; pw_ = M.N(fb, "ShaderNodeMath", operation="POWER"); pw_.inputs[1].default_value = 3.2; M.L(fb, fr.outputs["Facing"], pw_.inputs[0]); ml_ = M.N(fb, "ShaderNodeMath", operation="MULTIPLY"); ml_.inputs[1].default_value = 0.42; M.L(fb, pw_.outputs[0], ml_.inputs[0]); M.L(fb, ml_.outputs[0], mxs.inputs[0]); g2 = M.N(fb, "ShaderNodeBsdfGlossy"); g2.inputs["Roughness"].default_value = 0.06; g2.inputs[0].default_value = (.16, .17, .18, 1); as_ = M.N(fb, "ShaderNodeAddShader"); M.L(fb, tr.outputs[0], as_.inputs[0]); M.L(fb, g2.outputs[0], as_.inputs[1]); M.L(fb, as_.outputs[0], mxs.inputs[1]); tl = M.N(fb, "ShaderNodeBsdfTranslucent"); tl.inputs[0].default_value = (.72, .73, .72, 1); df = M.N(fb, "ShaderNodeBsdfDiffuse"); df.inputs[0].default_value = (.72, .73, .72, 1); m1 = M.N(fb, "ShaderNodeMixShader"); M.L(fb, tl.outputs[0], m1.inputs[1]); M.L(fb, df.outputs[0], m1.inputs[2]); m2 = M.N(fb, "ShaderNodeMixShader"); m2.inputs[0].default_value = 0.72; M.L(fb, gl.outputs[0], m2.inputs[1]); M.L(fb, m1.outputs[0], m2.inputs[2]); M.L(fb, m2.outputs[0], mxs.inputs[2]); ir = M.N(fb, "ShaderNodeValToRGB"); e_ = ir.color_ramp.elements; e_[0].color = (1, .86, .95, 1); e_[1].color = (.80, 1, .95, 1); q_ = ir.color_ramp.elements.new(.5); q_.color = (.9, .95, 1, 1); nz_ = M.ntex(fb, 1.6, 3); M.L(fb, nz_, ir.inputs[0]); M.L(fb, ir.outputs[0], gl.inputs[0]); M.L(fb, mxs.outputs[0], next(n for n in Nd if n.type == "OUTPUT_MATERIAL").inputs[0])
    P = []; 
    while len(P) < 24000:
        x, y = rs.uniform(-9, 9), rs.uniform(-4, 14); r = .040 + .075 * rs.random() ** 2.2 + .16 * rs.random() ** 9 + .62 * rs.random() ** 34; 
        if any(math.hypot(x - h[0], y - h[1]) < h[2] + r for h in M.HAIRS): continue
        P.append((x, y, r, rs.random()))
    zz = M.ground_h(np.array([p[0] for p in P]), np.array([p[1] for p in P]))
    for (x, y, r, l), z_ in zip(P, zz): bub.append((put(bm if r > .062 else bmw, (x, y, z_), r), x, y, z_ + .4 + r * .7 + l * (1.7 if r > .115 else 1.0) * max(0, 1 - abs(x + .25 * y) / 9), r, rs.uniform(0, 6)))
    wm, wb = M.base("water", (0.80, 0.93, 1.0), 0.02, spec=.6); wb.inputs["Transmission Weight"].default_value = .97; wb.inputs["IOR"].default_value = 1.33
    xs = np.linspace(-13, 13, 240); ys = np.linspace(-9, 24, 300); X, Y = np.meshgrid(xs, ys); film = M.link(bpy.data.objects.new("film", M.mesh("film", np.stack([X, Y, np.maximum(M.ground_h(X, Y) + .55, 0.75 + .45 * M.fbm(X * .5, Y * .35, 3, 4) + .16 * np.sin(Y * 1.6 + 3 * M.noise3(X * .6, Y * .2, 5)))], -1).reshape(-1, 3), M.grid_faces(240, 300), wm)))
    oils = [(put(blobmesh(50 + i % 4, om, 3, .15), (0, 0, 0), 1), rs.uniform(-6, 5), rs.uniform(-2, 10), rs.uniform(.18, .5)) for i in range(34)]; cl = fungi([(-1.4, 2.6, 60, .46, 1.6), (3.0, 6.0, 40, .46, 1.6)], 5); ANIM += cl
    class Flow:
        def pose(s, t):
            for o, x, y, z, r, ph in bub: q = ((y + 4 - 3.4 * t) % 18) - 4; o.location = (x + .15 * math.sin(3 * t + ph), q, z + .08 * math.sin(4 * t + ph))
            for o, x, y, r in oils: q = ((y + 4 - 3.0 * t) % 16) - 4; o.matrix_world = Matrix.LocRotScale(Vector((x + .2 * math.sin(2 * t + y), q, 1.15 + .1 * math.sin(3 * t + x))), Euler((0, 0, 0)), Vector((r * 1.5, r, r * .8)))
    ANIM.append(Flow()); light(6700, 2300, 11500, aim=(0, 3, 0)); z = float(M.ground_h(np.array([0.]), np.array([1.]))[0])
    cam = Cam([(0.0, (2.4, -9.0, z + 6.4), (-.4, 3.0, z + 1.6), 32, 5, (-.6, .8, z + 1.8)), (3.0, (1.2, -7.6, z + 5.2), (-.4, 3.0, z + 1.6), 32, 5, (-.6, .8, z + 1.8))])
if SHOT == "less":                        # end of line 14: rinsed skin, a last crumb of oil, and a colony that shrinks because there is nothing left to eat
    sc = reset(); scalp(); C_ = [(-1.0, 2.3, 130, 0.46, 1.9), (2.4, 1.2, 40, 0.44, 1.2), (3.0, 6.4, 60, 0.45, 1.5), (-7.0, 10.0, 60, 0.46, 1.5), (1.0, 13, 60, 0.46, 1.6)]; cs = fungi(C_, 8); rs = np.random.default_rng(6); om = M.oil_mat(); wm, wb = M.base("water", (0.80, 0.93, 1.0), 0.02, spec=.6); wb.inputs["Transmission Weight"].default_value = .97; wb.inputs["IOR"].default_value = 1.33
    gz = lambda x, y: float(M.ground_h(np.array([x]), np.array([y]))[0]); beads = [(put(blobmesh(60 + i % 4, wm, 3, .05), (0, 0, 0), 1), x, y, rs.uniform(.10, .34), rs.uniform(0, 6)) for i in range(46) for x, y in [(rs.uniform(-6, 6), rs.uniform(-4, 9))] if not any(math.hypot(x - h[0], y - h[1]) < h[2] + .4 for h in M.HAIRS)]
    last = put(blobmesh(70, om, 4, .08), (0, 0, 0), 1)
    for it in cs[0].items:
        if it["p"].z >= 2.09: it["o"].scale = (0, 0, 0); it["b"] and it["b"].__setattr__("scale", (0, 0, 0))
    cs[0].items = [it for it in cs[0].items if it["p"].z < 2.09]
    lo = {id(c.items): float(np.quantile([it["p"].z for it in c.items], .45)) for c in cs}
    class Starve:
        def pose(s, t):
            for c in cs: c.pose(t, 1.0 - .5 * M.ease(t / 1.6), grow=lambda it, t_, o=c.items: 1 - (.97 if it["p"].z > lo[id(o)] or (o.index(it) * 7919) % 10 < 5 else .22) * M.ease((t_ - .25 - 1.1 * ((o.index(it) * 7919) % 17) / 17) / .55))
            k = 1 - M.ease((t - .1) / 1.0); last.matrix_world = Matrix.LocRotScale(Vector((-.7, .1, gz(-.7, .1) + .45)), Euler((0, 0, t)), Vector((.55 * k + .001, .55 * k + .001, .38 * k + .001)))
            for o, x, y, r, ph in beads: o.matrix_world = Matrix.LocRotScale(Vector((x + .05 * t, y - .25 * t, gz(x, y - .25 * t) + .38 + r * .3)), Euler((0, 0, ph)), Vector((r * (1 + .05 * math.sin(6 * t + ph)), r * 1.15, r * .7)))
    for o in [o for o in bpy.data.objects if o.name.startswith("slime")]: o.hide_render = True
    ANIM.append(Starve()); area("key", (-17, -4, 26), (0, 4, 0), 14500, 5, WARM); area("fill", (22, -16, 10), (0, 4, 1), 900, 16, COOL); area("rim", (10, 44, 20), (0, 6, 2), 28800, 12, RIMC); z = gz(-1., 2.1)
    cam = Cam([(0.0, (1.0, -5.0, z + 3.4), (-.8, 2.2, z + .8), 34, 4.0, (-.8, .9, z + .9)), (2.2, (0.2, -5.8, z + 4.4), (-.9, 2.4, z + .7), 34, 4.0, (-.9, 1.2, z + .8))])
if SHOT == "home":                        # lines 15-16: a few cells survived, they bud again; pull out between the hairs (runs back into frame 1)
    sc = reset(); scalp(); C_ = [(-1.2, 2.3, 230, 0.46, 1.5), (1.9, 0.6, 60, 0.44, 1.2), (-4.6, 1.2, 60, 0.44, 1.2), (3.0, 6.4, 90, 0.45, 1.5), (-7.0, 10.0, 80, 0.46, 1.5), (1.0, 13, 90, 0.46, 1.6)]; cs = fungi(C_); M.crumbs(M.plate_mat(name="crumb"), -9, 9, -8, 14, 900)
    class Grow:
        def pose(s, t):
            for c in cs: c.pose(t, 1.0, grow=lambda it, t_, o=c.items: M.ease((t_ * 1.0 + .25 - 1.9 * o.index(it) / len(o)) / .35))
    for o in [o for o in bpy.data.objects if o.name.startswith("slime")]: o.hide_render = True
    ANIM.append(Grow()); area("key", (-17, -4, 26), (0, 4, 0), 14500, 5, WARM); area("fill", (22, -16, 10), (0, 4, 1), 900, 16, COOL); area("rim", (10, 44, 20), (0, 6, 2), 28800, 12, RIMC); z = float(M.ground_h(np.array([-1.0]), np.array([2.1]))[0])
    cam = Cam([(0.0, (0.9, -5.2, z + 3.1), (-0.8, 2.6, z + 1.1), 32, 4.0, (-1, 1.2, z + 1.0)), (2.2, (1.1, -6.4, 6.0), (-1.2, 4, 1.8), 29, 4.6, (-1, 1.8, z + 1)), (3.6, (2.5, -9, 21), (-1.5, 9, 6), 24, 5.6, (-3.6, 5, 8))])
[M.fleshy(m_, *q_) for m_, q_ in ((bpy.data.materials.get(n_), q_) for n_, q_ in (("vessel", (5.0, 1.0, .35, 1.1)), ("vein", (5.0, 1.0, .35, 1.1)), ("bulb", (1.5, .6, .15, .5)))) if m_]
BG = {"flake": "room", "gland": "skin", "layers": "skin", "clump": "skin"}.get(SHOT); BG and M.softbg(BG, min(k[3] for k in cam.k))
run(SHOT, ANIM, cam, t0)
