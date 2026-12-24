# micro shots. SHOT=<id> T=<sec in shot> RES SMP OUT ; or FR="0:12" to render frames (fps FPS) into OUT dir, building the scene once.
import bpy, os, sys, math, time, numpy as np
from mathutils import Vector, Matrix
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import micro as M
from hframe import *
SHOT = E("SHOT", "hook")
RIMC = (0.42, 0.80, 1.0)
def scalp(front=-14, seed=4, hairs=None, back=70, red=0.0, step=0.95):
    g = np.random.default_rng(seed); M.HAIRS.clear()
    M.HAIRS += hairs or [(-3.6, 5.0, 1.75, -0.18, -0.10, 0.4, 0), (4.6, 10.5, 1.8, -0.22, 0.10, 2.0, 1), (-8.5, 15, 1.7, -0.15, -0.14, 4.0, 1)]
    tries = 0
    while len(M.HAIRS) < 36 and tries < 4000:
        tries += 1; x = g.uniform(-34, 34); y = g.uniform(14, back)
        if abs(x) > 8 + y * 0.42: continue
        if min(math.hypot(x - h[0], y - h[1]) for h in M.HAIRS) < 6.6: continue
        M.HAIRS.append((x, y, g.uniform(1.5, 1.95), -0.2 + g.uniform(-0.1, 0.1), g.uniform(-0.16, 0.16), g.uniform(0, 6.28), int(g.integers(2))))
    M.ground(-46, 46, front - 6, back + 6, M.ground_mat(red)); pv = M.plate_variants(M.plate_mat(red))
    M.scatter_plates(pv, -15, 15, front, 26, step, 2, near=lambda x, y: np.abs(x) < 9 + np.maximum(0, y + 6) * 0.4)
    M.scatter_plates(pv, -40, 40, 26, back, 1.7, 1, seed=8, near=lambda x, y: np.abs(x) < 9 + y * 0.45)
    bd, bb = M.base("haze", (0, 0, 0), 1, haze=False, spec=0); bb.inputs["Emission Color"].default_value = (*M.HAZE["col"], 1); bb.inputs["Emission Strength"].default_value = 0.92; tc_ = M.N(bd, "ShaderNodeTexCoord"); mp_ = M.N(bd, "ShaderNodeMapping"); mp_.inputs["Scale"].default_value = (0.055, 1, 0.012); n_ = M.N(bd, "ShaderNodeTexNoise"); n_.inputs["Detail"].default_value = 6; M.L(bd, tc_.outputs["Object"], mp_.inputs[0]); M.L(bd, mp_.outputs[0], n_.inputs[0]); r_ = M.N(bd, "ShaderNodeValToRGB"); e_ = r_.color_ramp.elements; e_[0].position = 0.36; e_[1].position = 0.66; e_[0].color = (0.0015, 0.013, 0.016, 1); e_[1].color = (0.010, 0.082, 0.092, 1); M.L(bd, n_.outputs[0], r_.inputs[0]); M.L(bd, r_.outputs[0], bb.inputs["Emission Color"])      # nothing but warm haze behind the last hair
    o = M.link(bpy.data.objects.new("haze", M.mesh("haze", [(-160, 96, -60), (160, 96, -60), (160, 96, 160), (-160, 96, 160)], [(0, 1, 2, 3)], bd))); o.visible_diffuse = o.visible_glossy = o.visible_shadow = False
    M.motes(); hm = M.hair_mat(); M.plant_hairs([M.hair_mesh(hm, seed=1, bend=0.10), M.hair_mesh(hm, seed=2, bend=-0.08)]); return pv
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
    area("key", (-17, -4, 26), (0, 4, 0), 14500, 5, WARM); area("fill", (22, -16, 10), (0, 4, 1), 900, 16, COOL); area("rim", (10, 44, 20), (0, 6, 2), 28800, 12, RIMC)
    M.crumbs(M.plate_mat(name='crumb'), -9, 9, -8, 14, 900)
    z = float(M.ground_h(np.array([-1.0]), np.array([2.1]))[0])
    cam = Cam([(0.0, (2.5, -9, 21), (-1.5, 9, 6), 24, 5.6, (-3.6, 5, 8)), (0.7, (1.4, -7.5, 7.5), (-1.4, 5, 2.0), 27, 5.0, (-1, 2, z + 1)), (1.6, (0.9, -5.2, z + 3.1), (-0.8, 2.6, z + 1.1), 32, 4.0, (-1, 1.2, z + 1.0))])

def knit(nx, ny, m, gz, w=0.92, h=0.70, r=0.150, plies=3, seed=1):
    """jersey knit: columns of V stitches, every yarn = 3 twisted plies + loose fibres. units mm"""
    g = np.random.default_rng(seed); t = np.linspace(0, 1, 25); paths = []; fuzz = []
    for j in range(ny):
        row = []                                             # one yarn runs along a whole row of loops
        for i in range(nx):
            x0 = (i - nx / 2) * w; y0 = (j - ny / 2) * h; a = 2 * np.pi * t
            x = x0 + w * t + 0.235 * w * np.sin(2 * a); y = y0 - 0.98 * h * np.cos(a) * 0.78; z = 0.155 * np.cos(2 * a) + 0.05 * g.normal(); row.append(np.stack([x, y, z], 1)[:-1])
        P = np.concatenate(row); P += 0.022 * np.stack([M.noise3(P[:, 0] * .8, P[:, 1] * .8, j + k * 9) for k in range(3)], 1) * 2; P[:, 2] += gz(P[:, 0], P[:, 1]); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N1 = np.cross(T, [0.1, 0.2, 1.0]); N1 /= np.linalg.norm(N1, axis=1, keepdims=True); N2 = np.cross(T, N1); s_ = np.cumsum(np.r_[0, np.linalg.norm(np.diff(P, axis=0), axis=1)])
        for k in range(plies * 5):
            ph = 2 * np.pi * k / (plies * 5) + g.normal(0, .15); rr = r * g.uniform(0.62, 0.90); a = ph + s_ * 5.2; paths.append((P + N1 * (np.cos(a) * rr)[:, None] + N2 * (np.sin(a) * rr)[:, None], np.full(len(P), r * 0.27)))
        for _ in range(nx * 8):
            k = int(g.integers(len(P) - 6)); d = N1[k] * g.normal() + N2[k] * g.normal() + T[k] * g.normal() * .8 + np.array([0, 0, 0.7]); d /= np.linalg.norm(d); c = np.cross(d, g.normal(size=3)); u = np.linspace(0, 1, 9)[:, None]; L_ = g.uniform(0.25, 0.9); (P[k, 0] - .3) ** 2 + (P[k, 1] - .1) ** 2 > 4.6 and fuzz.append((P[k] + d * r * 0.8 + d * u * L_ + c * (u ** 2) * L_ * g.uniform(-.6, .6), np.full(9, 0.0105) * (1 - 0.6 * u[:, 0])))
    M.tubes("yarn", paths, m, res=1); M.tubes("fuzz", fuzz, m, res=0)
def yarn_mat(col=(0.030, 0.031, 0.042)):
    m, b = M.base("yarn", col, 0.9, haze=False, spec=0.2); b.inputs["Sheen Weight"].default_value = 0.35; b.inputs["Sheen Roughness"].default_value = 0.4; n = M.ntex(m, 9, 6); q = M.N(m, "ShaderNodeMapRange"); q.inputs[3].default_value = 0.6; q.inputs[4].default_value = 1.6; M.L(m, n, q.inputs[0]); M.L(m, M.mixc(m, 1.0, col, q.outputs[0], 'MULTIPLY'), b.inputs["Base Color"]); return m
def under(R, gz):
    xg, yg = np.meshgrid(np.linspace(-R, R, 90), np.linspace(-R, 13, 110)); m = M.base("under", (0.012, 0.011, 0.012), 0.95, haze=False, spec=0.05)[0]
    return M.link(bpy.data.objects.new("under", M.mesh("under", np.stack([xg, yg, np.vectorize(lambda a, b: float(gz(a, b)))(xg, yg) - 0.75], -1).reshape(-1, 3), M.grid_faces(90, 110), m)))
def flake_solid(seed, size, m, layers=7, cells=0):
    """one dandruff flake: stacked, torn, translucent sheets of dead cells. returns empty-parented group"""
    root = bpy.data.objects.new("flake", None); M.link(root); g = np.random.default_rng(seed)
    pv = M.plate_variants(m, 9, 22, 90)
    for l in range(layers):
        o = bpy.data.objects.new("fs", pv[int(g.integers(9))]); s = size * (1 - 0.07 * l) * g.uniform(0.62, 1.0); o.matrix_world = Matrix.LocRotScale(Vector((g.normal(0, .16) * size, g.normal(0, .16) * size, (0.05 * l + 0.03) * size)), M.Euler((g.normal(0, .16), g.normal(0, .16), g.uniform(0, 6.28))), Vector((s, s * g.uniform(.65, 1), s * 0.75))); M.link(o); o.parent = root
    return root
if SHOT == "fabric":                     # a flake drops onto the dark T-shirt; the camera falls with it to thread level (units: mm)
    sc = reset((0.16, 0.24, 0.25), 0.35); gz = lambda x, y: 0.0045 * np.maximum(0, np.asarray(y) - 2) ** 2 + 0.9 * M.noise3(np.asarray(x) * .06, np.asarray(y) * .10, 3.3) * 2 - 0.006 * np.asarray(y) ** 2 * 0.12
    knit(34, 58, yarn_mat(), gz); under(60, gz); import groom as G
    fm = G.flake_mat("flakeBig"); fb = fm.node_tree.nodes["Principled BSDF"]; fb.inputs["Subsurface Scale"].default_value = 0.35; fb.inputs["Base Color"].default_value = (0.80, 0.68, 0.50, 1)
    for n in fm.node_tree.nodes:
        if n.type == 'BUMP': n.inputs["Distance"].default_value = 0.05
        if n.type == 'MAP_RANGE': n.inputs[3].default_value = 0.72
    big = flake_solid(3, 1.75, fm); rs = np.random.default_rng(9); small = []
    for i in range(16): x, y = rs.uniform(-7, 7), rs.uniform(-6, 12); f = flake_solid(20 + i, rs.uniform(0.25, 0.8), fm, 3); f.location = (x, y, float(gz(x, y)) + 0.36); f.rotation_euler = tuple(rs.normal(0, .25, 3)); small.append(f)
    zb = float(gz(0.3, 0.2)) + 0.42
    class Fall:
        def pose(s, t):
            k = min(1.0, t / 0.42); h = 9.0 * (1 - k) ** 1.35; b = 0 if t < 0.42 else 0.16 * math.exp(-9 * (t - 0.42)) * abs(math.sin(16 * (t - 0.42))); w = (1 - k)
            big.location = (0.3 + 1.6 * w * math.sin(5 * k), 0.2 - 0.8 * w, zb + h + b); big.rotation_euler = (0.10 + 1.1 * w * math.sin(7 * k), -0.08 + 0.9 * w * math.cos(6 * k), 0.5 + 1.6 * w)
    ANIM.append(Fall()); area("key", (24, -8, 26), (0, 1, 0), 12500, 8, (1.0, 0.84, 0.66)); area("fill", (-26, -20, 12), (0, 0, 0), 2600, 18, COOL); area("rim", (-6, 30, 14), (0, 2, 0), 17000, 9, RIMC)
    cam = Cam([(0.0, (3.4, -15, 13), (0.2, 1.0, 2.2), 45, 4.0, (0.3, 0.2, zb + 3)), (0.45, (2.6, -11.5, 8.0), (0.2, 0.8, 0.7), 45, 4.0, (0.3, -0.3, zb)), (1.3, (1.9, -8.8, 5.6), (0.2, 0.7, 0.5), 45, 4.0, (0.3, -0.5, zb))])
if SHOT == "eat":                        # line 4: the colony crowds a drop of skin oil at the root and drinks it
    sc = reset(); D0 = np.array([0.5, 1.0]); M.CLEAR.append((D0[0], D0[1], 2.75)); scalp(); om = M.oil_mat(); z = float(M.ground_h(D0[:1], D0[1:])[0])
    def lens_mesh(R, H, seed=0, n=72, k=26):
        th = np.linspace(0, 2 * np.pi, n, endpoint=False); t = np.linspace(0, 1, k); rr = R * (1 + 0.13 * M.noise3(np.cos(th) * 1.5, np.sin(th) * 1.5, seed)); X = t[:, None] * rr * np.cos(th); Y = t[:, None] * rr * np.sin(th); Zt = H * np.sqrt(np.clip(1 - t ** 2.4, 0, 1))[:, None] * np.ones(n); V = np.stack([X, Y, Zt], -1).reshape(-1, 3); V2 = np.stack([X, Y, -0.35 * Zt - 0.0], -1).reshape(-1, 3); F_ = M.grid_faces(n, k, True); return M.mesh("drop", np.concatenate([V, V2]), np.concatenate([F_, F_[:, ::-1] + n * k]), om)
    drop = M.link(bpy.data.objects.new("drop", lens_mesh(1.55, 1.35, 2))); rs = np.random.default_rng(4); minis = []
    for i in range(16): x, y = rs.uniform(-5, 6), rs.uniform(-3.5, 7); R = rs.uniform(0.18, 0.5); o = M.link(bpy.data.objects.new("mini", lens_mesh(R, R * 0.75, i + 5, 40, 14))); o.location = (x, y, float(M.ground_h(np.array([x]), np.array([y]))[0]) + 0.42); minis.append(o)
    cells = M.grow_colony(D0[0] - 1.9, D0[1] + 0.4, 190, 0.46, 2.2, 5); ring = []
    g = np.random.default_rng(8)
    for k in range(4):
        for a in np.linspace(0, 2 * np.pi, 21 + 5 * k, endpoint=False) + 0.2 * k: r = 1.72 + 0.42 * k + g.normal(0, .04); x, y = D0[0] + r * math.cos(a), D0[1] + r * math.sin(a); d = Vector((-math.cos(a), -math.sin(a), 0.15 + 0.2 * g.normal())).normalized(); ring.append((Vector((x, y, float(M.ground_h(np.array([x]), np.array([y]))[0]) + 0.30 + (0.16 if k == 0 else 0))), d, 0.46 * g.uniform(.85, 1.15)))
    cells = [c for c in cells if math.hypot(c[0].x - D0[0], c[0].y - D0[1]) > 3.15]; fm = M.fungus_mat(); cm = [M.cell_mesh(fm, i) for i in range(6)]; bm = [M.cell_mesh(fm, i, bud=True) for i in range(3)]; ANIM.append(M.Colony(cells, cm, bm, 3)); eaters = M.Colony(ring, cm, bm, 4, budrate=0.2); ANIM += fungi([(3.0, 6.4, 90, 0.45, 1.5), (-7, 10, 80, .46, 1.5), (1, 13, 90, .46, 1.6)], 9); M.crumbs(M.plate_mat(name="crumb"), -9, 9, -8, 14, 900)
    base = [(it["p"].copy(), it["s"], it["ph"]) for it in eaters.items]; T0 = 0.95
    class Eat:
        def pose(s, t):
            u = M.ease((t - T0) / 1.5); k = 1 - 0.66 * u; wob = 1 + 0.018 * math.sin(11 * t) + 0.012 * math.sin(17 * t + 1); drop.location = (D0[0], D0[1], z + 0.22); drop.scale = (k ** 0.55 * wob, k ** 0.55 / wob, k ** 1.1)
            for it, (p, sz, ph) in zip(eaters.items, base):
                c = Vector((D0[0], D0[1], p.z)); d = (c - p); L_ = d.length; bite = 0.5 + 0.5 * math.sin(9.5 * t + ph); shrink = 1.55 * (1 - k ** 0.55); it["p"] = p + d / L_ * (shrink + 0.10 * bite * (t > 0.3)); it["s"] = sz * (1 + 0.24 * u + 0.05 * bite); q = u * (0.62 if L_ < 2.0 else 0.30 if L_ < 2.5 else 0.1); it["o"].color = (0.92, 0.52, 0.06, 1 - q)
            eaters.pose(t, 0.6)
    ANIM.append(Eat()); area("key", (-17, -4, 26), (0, 3, 0), 14500, 5, WARM); area("fill", (22, -16, 10), (0, 3, 1), 900, 16, COOL); area("rim", (10, 44, 20), (0, 4, 2), 33600, 9, RIMC)
    cam = Cam([(0.0, (3.2, -8.0, z + 6.2), (-0.2, 1.8, z + 0.9), 34, 4.5, (D0[0], D0[1] - 1.2, z + 0.9)), (0.9, (2.2, -5.6, z + 3.9), (0.1, 1.5, z + 0.7), 36, 4.0, (D0[0], D0[1] - 1.2, z + 0.9)), (2.4, (1.3, -4.1, z + 3.9), (0.3, 1.0, z + 0.4), 36, 4.0, (D0[0], D0[1] - 1.0, z + 0.7))])
if SHOT == "lens":                       # round "microscope" insert: the colony, wobbling and budding (square, loops back and forth)
    sc = reset(); sc.render.resolution_y = 1080; scalp(); ANIM += fungi([(-1.2, 2.3, 230, 0.46, 1.5), (1.9, 0.6, 60, 0.44, 1.2)]); z = float(M.ground_h(np.array([-1.0]), np.array([1.6]))[0])
    area("key", (-17, -4, 26), (0, 3, 0), 17000, 5, WARM); area("fill", (22, -16, 10), (0, 3, 1), 1600, 16, COOL); area("rim", (10, 44, 20), (0, 4, 2), 33600, 9, RIMC)
    cam = Cam([(0.0, (0.2, -4.0, z + 4.4), (-0.9, 1.5, z + 0.9), 44, 5.0, (-0.9, 1.0, z + 1)), (2.0, (-0.6, -3.6, z + 4.2), (-0.8, 1.5, z + 0.9), 46, 5.0, (-0.9, 1.0, z + 1))])
BG = {"fabric": "room"}.get(SHOT); BG and M.softbg(BG, min(k[3] for k in cam.k))
run(SHOT, ANIM, cam, t0)
