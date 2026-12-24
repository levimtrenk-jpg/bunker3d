# Scalp micro-world: skin plates, hair trunks with cuticle scales, Malassezia cells, sebum. 1 unit = 20 micron.
# Real proportions: hair 70 um = r 1.75; skin cell ~35 um = r 0.9; fungus cell 5 um, drawn 2x so it reads on a phone.
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix, Euler
RNG = np.random.default_rng(11)
_perm = np.random.default_rng(5).permutation(512); _perm = np.concatenate([_perm, _perm, _perm, _perm])
_g = np.random.default_rng(6).uniform(-1, 1, 2048)
def _h(i, j, k): return _g[(_perm[(_perm[(_perm[i & 511] + j) & 511] + k) & 511]) & 2047]
def noise3(x, y, z):
    x, y, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), np.asarray(z, float))
    xi, yi, zi = [np.floor(v).astype(int) for v in (x, y, z)]; f = [x - xi, y - yi, z - zi]; u = [t * t * t * (t * (t * 6 - 15) + 10) for t in f]
    r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                r = r + _h(xi + a, yi + b, zi + c) * (u[0] if a else 1 - u[0]) * (u[1] if b else 1 - u[1]) * (u[2] if c else 1 - u[2])
    return r
def fbm(x, y, z, o=4):
    r = 0; a = 0.5
    for i in range(o): r = r + a * noise3(np.asarray(x) * 2 ** i, np.asarray(y) * 2 ** i, np.asarray(z) * 2 ** i + 17 * i); a *= 0.5
    return r
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def link(o, col=None): (col or bpy.context.scene.collection).objects.link(o); return o
def mesh(name, V, F, m=None, smooth_=True, attrs=None):
    me = bpy.data.meshes.new(name); V = np.asarray(V, np.float32); F = np.asarray(F, np.int32)
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); n = F.shape[1]
    me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel()); me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(0, F.size, n, dtype=np.int32))
    for k, a in (attrs or {}).items(): at = me.attributes.new(k, 'FLOAT', 'POINT'); at.data.foreach_set("value", np.asarray(a, np.float32).ravel())
    me.update(calc_edges=True); me.validate(); me.polygons.foreach_set("use_smooth", np.full(len(F), smooth_)); me.update()
    if m: me.materials.append(m)
    return me
def grid_faces(nu, nv, wrap=False):
    i = np.arange(nv - 1)[:, None]; j = np.arange(nu if wrap else nu - 1)[None, :]; k = (j + 1) % nu
    return np.stack([i * nu + j, i * nu + k, (i + 1) * nu + k, (i + 1) * nu + j], -1).reshape(-1, 4)

# ---------------------------------------------------------------- materials (every one gets warm depth haze: cheap, no volume)
HAZE = dict(col=(0.0065, 0.052, 0.060), d0=13.0, d1=60.0, amt=0.93)      # like the anglerfish: warm subject, deep pine-teal distance
def N(m, k, **kw):
    n = m.node_tree.nodes.new(k)
    for a, v in kw.items(): setattr(n, a, v)
    return n
def L(m, a, b): m.node_tree.links.new(a, b)
def base(name, col, rough=0.6, sss=0.0, rad=(1, 0.4, 0.25), scale=0.4, haze=True, spec=0.28):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = spec
    if sss: b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = rad; b.inputs["Subsurface Scale"].default_value = scale
    if haze:
        o = m.node_tree.nodes["Material Output"]; cd = N(m, "ShaderNodeCameraData"); mr = N(m, "ShaderNodeMapRange", interpolation_type='SMOOTHSTEP')
        mr.inputs[1].default_value = HAZE["d0"]; mr.inputs[2].default_value = HAZE["d1"]; mr.inputs[4].default_value = HAZE["amt"]
        L(m, cd.outputs["View Z Depth"], mr.inputs[0]); e = N(m, "ShaderNodeEmission"); e.inputs[0].default_value = (*HAZE["col"], 1); e.inputs[1].default_value = 1.0
        lp = N(m, "ShaderNodeLightPath"); mu = N(m, "ShaderNodeMath", operation='MULTIPLY'); L(m, mr.outputs[0], mu.inputs[0]); L(m, lp.outputs["Is Camera Ray"], mu.inputs[1])
        mx = N(m, "ShaderNodeMixShader"); L(m, mu.outputs[0], mx.inputs[0]); L(m, b.outputs[0], mx.inputs[1]); L(m, e.outputs[0], mx.inputs[2]); L(m, mx.outputs[0], o.inputs["Surface"])
    return m, b
def ramp(m, stops):
    r = N(m, "ShaderNodeValToRGB"); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(0.5)
    for i, (p, c) in enumerate(stops): e[i].position = p; e[i].color = (*c, 1)
    return r
def attr(m, n): a = N(m, "ShaderNodeAttribute"); a.attribute_name = n; return a.outputs["Fac"]
def ntex(m, scale, detail=6, rough=0.6, coord="Object"):
    t = N(m, "ShaderNodeTexCoord"); n = N(m, "ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough
    L(m, t.outputs[coord], n.inputs["Vector"]); return n.outputs["Fac"]
def bump(m, b, src, s=0.4, d=0.05):
    bp = N(m, "ShaderNodeBump"); bp.inputs["Strength"].default_value = s; bp.inputs["Distance"].default_value = d; L(m, src, bp.inputs["Height"]); L(m, bp.outputs[0], b.inputs["Normal"]); return bp
def mixc(m, fac, a, b_, mode='MIX'):
    x = N(m, "ShaderNodeMix", data_type='RGBA', blend_type=mode)
    for i, v in (("Factor", fac), ("A", a), ("B", b_)):
        if isinstance(v, (int, float)): x.inputs[i].default_value = v
        elif isinstance(v, tuple): x.inputs[i].default_value = (*v, 1)
        else: L(m, v, x.inputs[i])
    return x.outputs[2]

def plate_mat(red=0.0, name="plate", pale=0.0):
    m, b = base(name, (0.8, 0.5, 0.38), 0.72, 0.35, (1, 0.42, 0.25), 0.22)
    oi = N(m, "ShaderNodeObjectInfo"); r = ramp(m, [(0, (0.52, 0.20, 0.14)), (0.35, (0.70, 0.33, 0.23)), (0.7, (0.80, 0.46, 0.33)), (1, (0.88, 0.63, 0.47))]); L(m, oi.outputs["Random"], r.inputs[0])
    c = r.outputs[0]
    c = mixc(m, attr(m, "rim"), c, (0.97, 0.84, 0.68))                                    # thin edges are paler
    n = ntex(m, 3.2, 8, 0.65); q = N(m, "ShaderNodeMapRange"); q.inputs[1].default_value = 0.35; q.inputs[2].default_value = 0.7; q.inputs[3].default_value = 0.55; q.inputs[4].default_value = 1.15; L(m, n, q.inputs[0])
    c = mixc(m, 1.0, c, q.outputs[0], 'MULTIPLY')
    if red: c = mixc(m, red, c, (0.80, 0.13, 0.08))
    if pale: c = mixc(m, pale, c, (0.96, 0.85, 0.66))
    L(m, c, b.inputs["Base Color"])
    f = ntex(m, 14, 10, 0.72); w = N(m, "ShaderNodeTexVoronoi", feature='DISTANCE_TO_EDGE'); w.inputs["Scale"].default_value = 5.5; t = N(m, "ShaderNodeTexCoord"); L(m, t.outputs["Object"], w.inputs[0])
    ad = N(m, "ShaderNodeMath", operation='MULTIPLY_ADD'); L(m, w.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = 0.7; L(m, f, ad.inputs[2])
    w2 = N(m, "ShaderNodeTexVoronoi", feature='DISTANCE_TO_EDGE'); w2.inputs["Scale"].default_value = 17; L(m, t.outputs["Object"], w2.inputs[0]); a2 = N(m, "ShaderNodeMath", operation='MULTIPLY_ADD'); L(m, w2.outputs[0], a2.inputs[0]); a2.inputs[1].default_value = 1.1; L(m, ad.outputs[0], a2.inputs[2])
    bump(m, b, a2.outputs[0], 1.0, 0.075); return m
def ground_mat(red=0.0):
    m, b = base("ground", (0.55, 0.20, 0.14), 0.75, 0.4, (1, 0.35, 0.2), 0.5)
    c = mixc(m, ntex(m, 0.6, 8), (0.42, 0.12, 0.08), (0.74, 0.36, 0.25))
    if red: c = mixc(m, red, c, (0.72, 0.07, 0.045))
    L(m, c, b.inputs["Base Color"]); bump(m, b, ntex(m, 6, 10, 0.7), 0.8, 0.12); return m
def hair_mat(dark=1.0):
    m, b = base("hair", (0.10, 0.045, 0.022), 0.5, spec=0.35)
    c = ramp(m, [(0, (0.022, 0.009, 0.005)), (0.5, (0.055, 0.022, 0.010)), (1, (0.105, 0.045, 0.020))]); L(m, attr(m, "sid"), c.inputs[0])
    k = mixc(m, attr(m, "edge"), c.outputs[0], (0.115, 0.055, 0.028))
    n = ntex(m, 2.0, 8, 0.7); q = N(m, "ShaderNodeMapRange"); q.inputs[3].default_value = 0.55; q.inputs[4].default_value = 1.35; L(m, n, q.inputs[0])
    L(m, mixc(m, 1.0, k, q.outputs[0], 'MULTIPLY'), b.inputs["Base Color"])
    rr = N(m, "ShaderNodeMapRange"); rr.inputs[3].default_value = 0.42; rr.inputs[4].default_value = 0.75; L(m, ntex(m, 1.1, 5), rr.inputs[0]); L(m, rr.outputs[0], b.inputs["Roughness"])
    t = N(m, "ShaderNodeTexCoord"); mp = N(m, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (16, 16, 3.0); L(m, t.outputs["Object"], mp.inputs[0]); st = N(m, "ShaderNodeTexNoise"); st.inputs["Scale"].default_value = 1.0; st.inputs["Detail"].default_value = 8; L(m, mp.outputs[0], st.inputs[0])
    bump(m, b, st.outputs["Fac"], 0.35, 0.03); return m
def fungus_mat():
    m, b = base("fungus", (0.10, 0.42, 0.20), 0.44, 0.55, (0.35, 1.0, 0.45), 0.10, spec=0.42); b.inputs["Coat Weight"].default_value = 0.10; b.inputs["Coat Roughness"].default_value = 0.22
    oi = N(m, "ShaderNodeObjectInfo"); r = ramp(m, [(0, (0.045, 0.25, 0.16)), (0.5, (0.12, 0.38, 0.19)), (1, (0.33, 0.50, 0.19))]); L(m, oi.outputs["Random"], r.inputs[0])
    n = ntex(m, 7, 8, 0.7); q = N(m, "ShaderNodeMapRange"); q.inputs[1].default_value = 0.3; q.inputs[2].default_value = 0.72; q.inputs[3].default_value = 0.6; q.inputs[4].default_value = 1.2; L(m, n, q.inputs[0])
    c = mixc(m, 1.0, r.outputs[0], q.outputs[0], 'MULTIPLY'); c = mixc(m, attr(m, "dirt"), c, (0.055, 0.22, 0.12)); c = mixc(m, attr(m, "scar"), c, (0.42, 0.54, 0.27))
    lw = N(m, "ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.35; fz = N(m, "ShaderNodeMath", operation='MULTIPLY'); fz.inputs[1].default_value = 0.35; L(m, lw.outputs["Facing"], fz.inputs[0])
    c = mixc(m, fz.outputs[0], c, (0.55, 0.80, 0.42)); inv = N(m, "ShaderNodeMath", operation='SUBTRACT'); inv.inputs[0].default_value = 1.0; L(m, oi.outputs["Alpha"], inv.inputs[1]); c = mixc(m, inv.outputs[0], c, oi.outputs["Color"]); L(m, c, b.inputs["Base Color"])      # object.color alpha < 1: the cell fills up with oil
    bump(m, b, ntex(m, 17, 12, 0.8), 1.0, 0.060); return m
def oil_mat(name="oil", col=(1.0, 0.60, 0.13)):
    m, b = base(name, col, 0.05, spec=0.5); b.inputs["Transmission Weight"].default_value = 0.86; b.inputs["IOR"].default_value = 1.46; return m

# ---------------------------------------------------------------- terrain
CLEAR = []          # (x, y, r): bare hollow without loose plates
HAIRS = []          # (x, y, r, tiltx, tilty, rot, variant)
def ground_h(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float)
    z = 2.2 * fbm(x * 0.09, y * 0.09, 3.1, 3) + 0.9 * fbm(x * 0.33, y * 0.33, 7.7, 3)
    fx = np.abs(fbm(x * 0.075 + 4, y * 0.075, 21, 2)); z = z - 1.5 * np.exp(-(fx / 0.035) ** 2)      # skin furrows
    for hx, hy, r, *_ in HAIRS:
        d = np.hypot(x - hx, y - hy) / r
        z = z + 1.0 * np.exp(-((d - 2.1) / 0.55) ** 2) - 2.6 * np.exp(-(d / 1.35) ** 4)              # raised rim, then the follicle hole
    for cx, cy, cr in CLEAR: k = np.exp(-(np.hypot(x - cx, y - cy) / cr) ** 4); z = z * (1 - 0.75 * k) + k * (0.75 * ground_c(cx, cy) - 0.35)
    return z
_gc = {}
def ground_c(cx, cy):
    if (cx, cy) not in _gc: sv = CLEAR[:]; CLEAR.clear(); _gc[(cx, cy)] = float(ground_h(np.array([cx]), np.array([cy]))[0]); CLEAR.extend(sv)
    return _gc[(cx, cy)]
def normal(x, y, e=0.25):
    dx = (ground_h(x + e, y) - ground_h(x - e, y)) / (2 * e); dy = (ground_h(x, y + e) - ground_h(x, y - e)) / (2 * e)
    n = np.stack([-dx, -dy, np.ones_like(dx)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)
def ground(x0, x1, y0, y1, m, step=0.35):
    xs = np.arange(x0, x1, step); ys = np.arange(y0, y1, step); X, Y = np.meshgrid(xs, ys); Z = ground_h(X, Y) + 0.12 * fbm(X * 1.7, Y * 1.7, 2, 4)
    return link(bpy.data.objects.new("ground", mesh("ground", np.stack([X, Y, Z], -1).reshape(-1, 3), grid_faces(len(xs), len(ys)), m)))

def plate_variants(m, n=26, nr=11, nt=40):
    out = []
    for s in range(n):
        g = np.random.default_rng(100 + s); th = np.linspace(0, 2 * np.pi, nt, endpoint=False); k = g.integers(4, 7)
        ang = np.sort(g.uniform(0, 2 * np.pi, k)); rad = np.ones(nt)
        for a in np.linspace(0, 2 * np.pi, k, endpoint=False) + g.uniform(-0.35, 0.35, k): rad = np.minimum(rad, g.uniform(0.72, 0.98) / np.maximum(0.2, np.cos(np.angle(np.exp(1j * (th - a))))))   # polygon with straight broken sides
        rad = rad * (1 + 0.10 * noise3(np.cos(th) * 3, np.sin(th) * 3, s) + 0.09 * noise3(np.cos(th) * 9, np.sin(th) * 9, s))
        t = np.linspace(0, 1, nr) ** 0.8; R = t[:, None] * rad[None]; X = R * np.cos(th); Y = R * np.sin(th)
        curl = np.clip(0.5 + 1.4 * noise3(np.cos(th) * 1.1, np.sin(th) * 1.1, s + 40), 0.0, 1.6) * g.uniform(0.10, 0.42)
        Z = curl[None] * (t[:, None] ** 3.2) + 0.10 * fbm(X * 1.6, Y * 1.6, s, 4) + 0.05 * np.sin(X * g.uniform(3, 7) + Y * g.uniform(-4, 4) + s) * t[:, None]
        top = np.stack([X, Y, Z], -1).reshape(-1, 3); th_ = 0.035 * (1 - 0.75 * t[:, None] ** 2) * np.ones_like(X); bot = np.stack([X * 0.995, Y * 0.995, Z - th_], -1).reshape(-1, 3)
        F = grid_faces(nt, nr, True); F2 = F[:, ::-1] + nr * nt; j = np.arange(nt); e = (nr - 1) * nt; F3 = np.stack([e + j, e + (j + 1) % nt, e + (j + 1) % nt + nr * nt, e + j + nr * nt], -1)[:, ::-1]
        rim = np.repeat(smooth(0.72, 1.0, t)[:, None], nt, 1).ravel()
        out.append(mesh(f"plate{s}", np.concatenate([top, bot]), np.concatenate([F, F2, F3]), m, True, dict(rim=np.concatenate([rim, rim]))))
    return out
def scatter_plates(var, x0, x1, y0, y1, step=0.95, layers=2, lift=0.18, near=None, seed=3, col=None, peel=0.10):
    g = np.random.default_rng(seed); objs = []
    for l in range(layers):
        st = step * (1 + 0.15 * l); X, Y = np.meshgrid(np.arange(x0, x1, st), np.arange(y0, y1, st)); X = (X + g.uniform(-.45, .45, X.shape) * st).ravel(); Y = (Y + g.uniform(-.45, .45, Y.shape) * st).ravel()
        keep = np.ones(len(X), bool)
        for hx, hy, r, *_ in HAIRS: keep &= np.hypot(X - hx, Y - hy) > r * 1.18
        for cx, cy, cr in CLEAR: keep &= np.hypot(X - cx, Y - cy) > cr
        if near is not None: keep &= near(X, Y)
        X, Y = X[keep], Y[keep]; Z = ground_h(X, Y); Nn = normal(X, Y)
        for x, y, z, n in zip(X, Y, Z, Nn):
            o = bpy.data.objects.new("pl", var[int(g.integers(len(var)))]); n = Vector(n); tl = g.uniform(0.04, 0.26); up = 0.0
            for hx, hy, r, *_ in HAIRS:                                          # ragged collar: plates stand up around the hair
                d = math.hypot(x - hx, y - hy) / r
                if d < 1.9: up = (1.9 - d) * g.uniform(0.7, 1.7); dirv = Vector((x - hx, y - hy, 0)).normalized(); n = (n - dirv * up).normalized(); break
            if g.random() < peel: tl = g.uniform(0.45, 0.95)
            ax = Vector((g.uniform(-1, 1), g.uniform(-1, 1), 0)); ax = ax.normalized() if ax.length > 1e-3 else Vector((1, 0, 0))
            q = n.to_track_quat('Z', 'Y') @ Euler((0, 0, g.uniform(0, 6.28))).to_quaternion(); q = Matrix.Rotation(tl, 3, ax).to_quaternion() @ q
            s = g.uniform(0.75, 1.25); o.matrix_world = Matrix.LocRotScale(Vector((x, y, z)) + n * (0.06 + lift * l + abs(math.sin(tl)) * s * 0.55), q, Vector((s, s, s * g.uniform(0.8, 1.4)))); link(o, col); objs.append(o)
    return objs

# ---------------------------------------------------------------- hair trunk with real overlapping cuticle scales
def hair_mesh(m, r=1.75, length=70, z0=-3, nt=260, dz=0.045, h=0.40, seed=0, bend=0.0):
    zs = np.arange(z0, z0 + length, dz); th = np.linspace(0, 2 * np.pi, nt, endpoint=False); K = int(length / h) + 8; g = np.random.default_rng(seed)
    E = np.zeros((K, nt)); tw = 0.33 * h * np.sin(th + g.uniform(0, 6))
    for k in range(K):
        n = int(g.integers(5, 9)); cuts = np.sort(g.uniform(0, 2 * np.pi, n)); seg = np.searchsorted(cuts, th) % n; off = g.uniform(-0.62, 0.62, n); slp = g.uniform(-0.75, 0.75, n)
        mid = (cuts + np.roll(cuts, -1)) / 2; loc = np.angle(np.exp(1j * (th - np.roll(mid, 1)[seg])))
        E[k] = z0 - 1 + k * h + tw + (off[seg] + slp[seg] * loc) * h * 0.8 + 0.10 * noise3(np.cos(th) * 7, np.sin(th) * 7, k * 5.1) + 0.05 * noise3(np.cos(th) * 24, np.sin(th) * 24, k * 2.3)
    E = np.maximum.accumulate(E, 0)
    Rr = np.zeros((len(zs), nt)); sid = np.zeros_like(Rr); edge = np.zeros_like(Rr); idr = g.uniform(0, 1, (K + 1, 64)); liftn = 0.55 + 0.9 * np.clip(noise3(np.cos(th)[None] * 1.5, np.sin(th)[None] * 1.5, np.arange(K)[:, None] * 1.9), -0.4, 1)
    for j in range(nt):
        k = np.clip(np.searchsorted(E[:, j], zs), 1, K - 1); a = E[k - 1, j]; b = E[k, j]; f = np.clip((zs - a) / np.maximum(b - a, 1e-3), 0, 1)
        Rr[:, j] = 0.034 * f ** 1.2 * liftn[k, j]; sid[:, j] = idr[k, 0] * 0.7 + 0.3 * f; edge[:, j] = smooth(0.86, 1.0, f)
    Z = np.repeat(zs[:, None], nt, 1); rad = r + Rr + 0.03 * noise3(np.cos(th)[None] * 2, np.sin(th)[None] * 2, zs[:, None] * 0.5)
    bx = bend * ((zs - z0) / length) ** 2 * length; X = rad * np.cos(th) + bx[:, None]; Y = rad * np.sin(th) * 0.93
    return mesh(f"hair{seed}", np.stack([X, Y, Z], -1).reshape(-1, 3), grid_faces(nt, len(zs), True), m, True, dict(sid=sid, edge=edge))
def plant_hairs(meshes, col=None):
    out = []
    for i, (x, y, r, tx, ty, rot, v) in enumerate(HAIRS):
        o = bpy.data.objects.new("hairs", meshes[v % len(meshes)]); s = r / 1.75; z = float(ground_h(np.array([x + 2.6 * r]), np.array([y]))[0])
        o.matrix_world = Matrix.Translation((x, y, z - 1.0)) @ Matrix.Rotation(ty, 4, 'Y') @ Matrix.Rotation(tx, 4, 'X') @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((s, s, s, 1)); link(o, col); out.append(o)
    return out

# ---------------------------------------------------------------- fungus: bottle-shaped yeast with a collar and a bud
def cell_mesh(m, seed=0, nt=88, nz=72, bud=False):
    t = np.linspace(0, 1, nz); th = np.linspace(0, 2 * np.pi, nt, endpoint=False)
    body = np.sqrt(np.clip(1 - (2 * t - 1) ** 2, 0, 1)) * (1.0 - 0.20 * t)          # egg, narrower at the budding end
    z = (t - 0.5) * 1.0; col = np.zeros(nz)
    if not bud: ring = np.exp(-((t - 0.93) / 0.022) ** 2); body = body + 0.05 * ring; col = np.maximum(ring, smooth(0.95, 1, t))
    R = 0.37 * body[:, None] * (1 + 0.09 * noise3(np.cos(th)[None] * 1.4, np.sin(th)[None] * 1.4, t[:, None] * 2.5 + seed * 9) + 0.05 * noise3(np.cos(th)[None] * 4, np.sin(th)[None] * 4, t[:, None] * 6 + seed) - 0.045 * np.exp(-(noise3(np.cos(th)[None] * 2.2 + 3 * t[:, None], np.sin(th)[None] * 2.2, t[:, None] * 5 + seed * 3) / 0.09) ** 2) * 0.55 + 0.035 * np.abs(noise3(np.cos(th)[None] * 11, np.sin(th)[None] * 11, t[:, None] * 16 + seed)))
    V = np.stack([R * np.cos(th), R * np.sin(th), np.repeat(z[:, None], nt, 1)], -1).reshape(-1, 3)
    return mesh(f"yeast{seed}{'b' if bud else ''}", V, grid_faces(nt, nz, True), m, True, dict(scar=np.repeat(col[:, None], nt, 1), dirt=np.exp(-(noise3(np.cos(th)[None] * 2.2 + 3 * t[:, None], np.sin(th)[None] * 2.2, t[:, None] * 5 + seed * 3) / 0.12) ** 2) * np.ones((nz, nt))))
def grow_colony(cx, cy, n, size=0.5, spread=1.0, seed=1, floor=0.12, avoid=True):
    """Pile of cells: each new cell touches older ones and settles as low as it can. Returns [(pos, axis, size)]."""
    g = np.random.default_rng(seed); P = []; r = size * 0.42
    def gz(x, y): return float(ground_h(np.array([x]), np.array([y]))[0]) + floor
    P.append(np.array([cx, cy, gz(cx, cy) + r])); tries = 0
    while len(P) < n and tries < n * 60:
        tries += 1; A = np.array(P); best = None
        for _ in range(7):
            p = A[int(g.integers(len(A)) if g.random() < 0.6 else max(0, len(A) - 1 - int(g.integers(min(len(A), 12)))))]
            a = g.uniform(0, 6.28); u = g.uniform(-0.3, 0.75); d = np.array([math.cos(a) * math.sqrt(1 - u * u), math.sin(a) * math.sqrt(1 - u * u), u]); q = p + d * 2.02 * r * g.uniform(1.0, 1.12)
            if avoid and any(math.hypot(q[0] - h[0], q[1] - h[1]) < h[2] * 1.05 + r for h in HAIRS): continue
            q[2] = max(q[2], gz(q[0], q[1]) + r * 0.8)
            if np.min(np.linalg.norm(A - q, axis=1)) < 1.86 * r: continue
            sc = (q[2] - gz(q[0], q[1])) * 1.1 + 0.32 / spread * math.hypot(q[0] - cx, q[1] - cy) + g.uniform(0, 0.25)
            if best is None or sc < best[0]: best = (sc, q)
        if best: P.append(best[1])
    out = []
    for p in P:
        d = Vector((g.uniform(-1, 1), g.uniform(-1, 1), g.uniform(-0.15, 1.0))).normalized(); out.append((Vector(p), d, size * g.uniform(0.82, 1.18)))
    return out
class Colony:
    def __init__(s, cells, meshes, buds, seed=2, col=None, budrate=0.45):
        g = random.Random(seed); s.items = []
        for p, d, sz in cells:
            o = link(bpy.data.objects.new("y", g.choice(meshes)), col); b = None
            if g.random() < budrate: b = link(bpy.data.objects.new("yb", g.choice(buds)), col)
            s.items.append(dict(o=o, b=b, p=p, d=d, s=sz, ph=g.uniform(0, 6.28), fr=g.uniform(0.7, 1.4), t0=g.uniform(-1.6, 1.4), roll=g.uniform(0, 6.28), bt=g.uniform(-0.5, 0.5)))
    def pose(s, t, wob=1.0, grow=None):
        for it in s.items:
            w = 2.6 * it["fr"]; tilt = Euler((0.13 * wob * math.sin(w * t + it["ph"]), 0.13 * wob * math.cos(w * 0.8 * t + it["ph"] * 1.7), 0)).to_quaternion()
            q = tilt @ it["d"].to_track_quat('Z', 'Y') @ Euler((0, 0, it["roll"])).to_quaternion(); k = 1.0 if grow is None else grow(it, t)
            br = 1 + 0.045 * wob * math.sin(w * 1.7 * t + it["ph"]); sc = it["s"] * max(k, 0.001)
            it["o"].matrix_world = Matrix.LocRotScale(it["p"], q, Vector((sc * br, sc * br, sc * (2 - br)))); it["o"].hide_render = k <= 0.01
            if it["b"]:
                u = ease((t - it["t0"]) / 2.4); bs = sc * (0.16 + 0.58 * u); ax = q @ Vector((0.35 * math.sin(it["bt"]), 0, 1)).normalized()
                it["b"].matrix_world = Matrix.LocRotScale(it["p"] + ax * (sc * 0.47 + bs * 0.40), ax.to_track_quat('Z', 'Y'), Vector((bs, bs, bs))); it["b"].hide_render = k <= 0.01

def tubes(name, paths, m, col=None, res=2):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1.0; cu.bevel_resolution = res
    for P, R in paths:
        sp = cu.splines.new('POLY'); sp.points.add(len(P) - 1); sp.points.foreach_set("co", np.concatenate([np.asarray(P, np.float32), np.ones((len(P), 1), np.float32)], 1).ravel()); sp.points.foreach_set("radius", np.asarray(R, np.float32))
    cu.materials.append(m); return link(bpy.data.objects.new(name, cu), col)
def slime_threads(cells, m, n=160, seed=5):
    g = np.random.default_rng(seed); P = np.array([c[0] for c in cells]); out = []
    for _ in range(n):
        i = int(g.integers(len(P))); d = np.linalg.norm(P - P[i], axis=1); js = np.where((d > 0.35) & (d < 1.5))[0]
        if len(js) == 0: continue
        j = int(g.choice(js)); t = np.linspace(0, 1, 9)[:, None]; q = P[i] * (1 - t) + P[j] * t; q[:, 2] -= (np.sin(np.pi * t) * 0.18 * d[j])[:, 0]; r = g.uniform(0.008, 0.020) * (0.6 + 1.8 * (2 * t[:, 0] - 1) ** 4); out.append((q, r))
    return tubes("slime", out, m)
def crumbs(m, x0, x1, y0, y1, n, seed=6, size=(0.05, 0.20)):
    g = np.random.default_rng(seed); vs = []
    for s in range(6):
        import bmesh
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
        for v in bm.verts: p = v.co; k = 1 + 0.5 * float(noise3(p.x * 1.3, p.y * 1.3, p.z * 1.3 + s * 5)); v.co = p * k
        me = bpy.data.meshes.new("cr"); bm.to_mesh(me); bm.free(); me.materials.append(m); vs.append(me)
    X = g.uniform(x0, x1, n); Y = g.uniform(y0, y1, n); Z = ground_h(X, Y)
    for x, y, z in zip(X, Y, Z):
        s = g.uniform(*size) ** 1.0; o = bpy.data.objects.new("cr", vs[int(g.integers(6))]); o.matrix_world = Matrix.LocRotScale(Vector((x, y, z + 0.32)), Euler(tuple(g.uniform(0, 6.28, 3))), Vector((s, s * g.uniform(0.5, 1), s * g.uniform(0.3, 0.8)))); link(o)

def softbg(kind="skin", lens=30.0, dist=150.0, gain=1.0, seed=2):
    """out-of-focus world behind a close-up, fixed to the camera: 'skin' = far hair trunks in warm haze, 'room' = the book shelf"""
    from PIL import Image, ImageDraw, ImageFilter
    g = np.random.default_rng(seed); W, H = 540, 900; im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); c8 = lambda c: tuple(int(255 * min(1, max(0, x))) for x in c)
    if kind == "skin":
        for y in range(H): k = np.exp(-((y - 0.52 * H) / (0.30 * H)) ** 2); d.line((0, y, W, y), fill=c8((0.02 + 0.03 * k, 0.09 + 0.24 * k, 0.11 + 0.25 * k)))
        for i, x in enumerate(g.permutation(np.linspace(-20, W + 20, 9))): w = g.uniform(26, 58); q = g.uniform(-45, 45); sh = g.uniform(0.55, 1.15); d.polygon([(x - w / 2 + q, 0), (x + w / 2 + q, 0), (x + w * .6, H), (x - w * .6, H)], fill=c8((0.035 * sh, 0.105 * sh, 0.12 * sh))); d.polygon([(x + w * .22 + q, 0), (x + w / 2 + q, 0), (x + w * .6, H), (x + w * .3, H)], fill=c8((0.07 * sh, 0.30 * sh, 0.34 * sh)))
        im = im.filter(ImageFilter.GaussianBlur(11)); n = 60; col = [(0.30, 0.75, 0.80), (0.95, 0.62, 0.36), (0.20, 0.55, 0.60)]
    else:
        d.rectangle((0, 0, W, H), fill=c8((0.50, 0.30, 0.17))); pal = [(0.52, 0.16, 0.10), (0.14, 0.30, 0.32), (0.62, 0.42, 0.18), (0.20, 0.32, 0.17), (0.66, 0.56, 0.42), (0.34, 0.18, 0.24), (0.12, 0.18, 0.34)]; y = 40
        while y < H:
            x = g.uniform(-30, 10)
            while x < W: w = g.uniform(16, 38); h = g.uniform(95, 150); d.rectangle((x, y + 160 - h, x + w, y + 160), fill=c8(np.array(pal[g.integers(7)]) * g.uniform(.6, 1.1))); x += w + (g.uniform(10, 60) if g.random() < .15 else 2)
            d.rectangle((0, y + 160, W, y + 176), fill=c8((0.42, 0.22, 0.10))); y += 196
        im = im.filter(ImageFilter.GaussianBlur(13)); n = 26; col = [(1.0, 0.74, 0.42), (0.95, 0.55, 0.25), (0.6, 0.7, 0.7)]
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)                       # bokeh discs, a little brighter on the rim
    for _ in range(n): x, y, r = g.uniform(0, W), g.uniform(0, H), g.uniform(7, 24); c = col[g.integers(3)]; a = int(g.uniform(14, 48)); d.ellipse((x - r, y - r, x + r, y + r), fill=(*c8(c), a), outline=(*c8(c), int(a * 1.6)), width=2)
    im = Image.alpha_composite(im.convert("RGBA"), ov.filter(ImageFilter.GaussianBlur(1.3))).convert("RGB"); A = (np.asarray(im, float)[::-1] / 255) ** 2.2; A = A if kind == 'skin' else A @ np.array([.3, .59, .11])[:, None] * np.array([[0.72, 1.02, 1.0]]) * 0.52 + A * 0.48; A = A * 1.15 + g.normal(0, .0006, (H, W, 1)); px = np.ones((H, W, 4), np.float32); px[..., :3] = np.clip(A, 0, 4)
    bi = bpy.data.images.new("softbg", W, H, float_buffer=True); bi.pixels.foreach_set(px.ravel()); bi.pack(); m, b = base("softbg", (0, 0, 0), 1, haze=False, spec=0); t = N(m, "ShaderNodeTexImage", image=bi); L(m, t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = gain
    cam = bpy.context.scene.camera; h = dist * 18.0 / lens * 1.10; w = h * W / H; me = bpy.data.meshes.new("softbg"); me.from_pydata([(-w, -h, -dist), (w, -h, -dist), (w, h, -dist), (-w, h, -dist)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[i], "uv", q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    me.materials.append(m); o = link(bpy.data.objects.new("softbg", me)); o.parent = cam; o.visible_diffuse = o.visible_glossy = o.visible_shadow = o.visible_transmission = False; cam.data.clip_end = max(cam.data.clip_end, dist * 2); return o

def fleshy(m, scale=6.0, strength=0.5, dist=0.06, tone=0.35):
    """fine folds, blotches and uneven wetness on a plain soft-tissue material"""
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); tc = N(m, "ShaderNodeTexCoord"); a = N(m, "ShaderNodeTexNoise"); a.inputs["Scale"].default_value = scale; a.inputs["Detail"].default_value = 8; a.inputs["Distortion"].default_value = 0.6; c = N(m, "ShaderNodeTexNoise"); c.inputs["Scale"].default_value = scale * 0.25; c.inputs["Detail"].default_value = 4
    L(m, tc.outputs["Object"], a.inputs[0]); L(m, tc.outputs["Object"], c.inputs[0]); bp = N(m, "ShaderNodeBump"); bp.inputs["Strength"].default_value = strength; bp.inputs["Distance"].default_value = dist; L(m, a.outputs["Fac"], bp.inputs["Height"])
    if b.inputs["Normal"].links: L(m, b.inputs["Normal"].links[0].from_socket, bp.inputs["Normal"])
    L(m, bp.outputs[0], b.inputs["Normal"]); bc = b.inputs["Base Color"]; vs = N(m, "ShaderNodeVectorMath", operation='SCALE'); ad = N(m, "ShaderNodeMath", operation='MULTIPLY_ADD'); ad.inputs[1].default_value = tone * 2.4; ad.inputs[2].default_value = 1 - tone * 1.2; sm = N(m, "ShaderNodeMath", operation='ADD'); L(m, a.outputs["Fac"], sm.inputs[0]); L(m, c.outputs["Fac"], sm.inputs[1]); hf = N(m, "ShaderNodeMath", operation='MULTIPLY'); hf.inputs[1].default_value = 0.5; L(m, sm.outputs[0], hf.inputs[0]); L(m, hf.outputs[0], ad.inputs[0])
    if bc.links: L(m, bc.links[0].from_socket, vs.inputs[0])
    else: vs.inputs[0].default_value = bc.default_value[:3]
    L(m, ad.outputs[0], vs.inputs["Scale"]); L(m, vs.outputs[0], bc); return m

def motes(n=260, seed=6, box=(-9, 9, -7, 22, 1.5, 16)):
    """dust and skin crumbs hanging in the air, lit by the key: depth between the camera and the far trunks"""
    g = np.random.default_rng(seed); m = base("mote", (0.85, 0.66, 0.50), 0.8, 0.3)[0]; pv = plate_variants(m, 5)
    for _ in range(n):
        o = link(bpy.data.objects.new("mote", pv[int(g.integers(5))])); s_ = 0.012 + 0.05 * g.random() ** 3; o.location = (g.uniform(box[0], box[1]), g.uniform(box[2], box[3]), g.uniform(box[4], box[5])); o.scale = (s_, s_ * g.uniform(.5, 1), s_); o.rotation_euler = tuple(g.uniform(0, 6.3, 3)); o.visible_shadow = False
