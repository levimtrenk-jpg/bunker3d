# Human-size shots. SHOT=shirt|head|lift, T=<sec> or FR=a:b (30 fps), RES SMP OUT
import bpy, os, sys, math, time, random, numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, here + "/../crust", here + "/../humans"]
E = os.environ.get; SHOT = E("SHOT", "shirt"); os.environ.setdefault("SHOT", SHOT)
import cloth, micro as M, cast as C, humanscene as HS, groom as G, act as A, hface, hacts, hload
from hframe import *
t0 = time.time(); F = lambda s: 1 + s * FPS          # seconds -> frame
def headpos(rig, off=(0, 0, 0)): return (rig.matrix_world @ rig.pose.bones["head"].matrix).translation + Vector(off)
def bpos(rig, b, tail=False): p = rig.pose.bones[b]; return rig.matrix_world @ (p.tail if tail else p.head)
def pm(name, col, rough=0.75, scale=12, amt=0.25, bump=0.3, dist=0.002, spec=0.25):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = spec
    tc = N.new("ShaderNodeTexCoord"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 10; n.inputs["Roughness"].default_value = 0.65; L.new(tc.outputs["Object"], n.inputs[0])
    r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position = 0.3; e[1].position = 0.7; e[0].color = (*[c * (1 - amt) for c in col], 1); e[1].color = (*[min(1, c * (1 + amt)) for c in col], 1); L.new(n.outputs["Fac"], r.inputs[0]); L.new(r.outputs[0], b.inputs["Base Color"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = dist; L.new(n.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"]); return m
def wood(name, col=(0.30, 0.15, 0.07)):
    m = pm(name, col, 0.6, 3, 0.35, 0.3); N = m.node_tree.nodes; L = m.node_tree.links; n = [x for x in N if x.type == 'TEX_NOISE'][0]; tc = [x for x in N if x.type == 'TEX_COORD'][0]
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (14, 14, 0.9); L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], n.inputs[0]); return m
def emit(name, col, s): m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = s; return m
def plant(loc, m, n=26, h=0.6, seed=1):
    g = random.Random(seed); V = []; Fs = []
    for k in range(n):
        a = g.uniform(0, 6.28); L = h * g.uniform(0.6, 1.1); w = 0.035 * g.uniform(0.7, 1.3); lean = g.uniform(0.25, 0.9); b = len(V)
        for i in range(9):
            t = i / 8; r = lean * L * t * t + 0.02; z = L * (t - 0.35 * lean * t ** 3); ww = w * math.sin(math.pi * min(1, 0.08 + 0.92 * t)) ** 0.8
            c = Vector((math.cos(a) * r, math.sin(a) * r, z)); s = Vector((-math.sin(a), math.cos(a), 0)) * ww
            V += [tuple(c - s + Vector((0, 0, ww * .3))), tuple(c), tuple(c + s + Vector((0, 0, ww * .3)))]
            if i: j = b + 3 * i; Fs += [(j - 3, j - 2, j + 1, j), (j - 2, j - 1, j + 2, j + 1)]
    o = M.link(bpy.data.objects.new("plant", M.mesh("plant", np.array(V) + np.array(loc), Fs, m))); return o
def room():
    """entry hall in the afternoon: plaster wall, oak shelf with books, plant, framed print, table lamp, coat hooks"""
    wall = pm("plaster", (0.045, 0.135, 0.125), 0.9, 5, 0.22, 0.6, 0.005); wd = wood("oak"); HS.box("wall", (0, 1.9, 1.4), (3.2, 0.05, 1.6), wall, 0); HS.box("floor", (0, 0.4, -0.03), (3.2, 2.6, 0.03), wood("fl", (0.24, 0.12, 0.06)), 0); HS.box("skirt", (0, 1.83, 0.06), (3.2, 0.02, 0.06), wd, 0.004)
    HS.box("wallR", (-2.2, 0, 1.4), (0.05, 2.6, 1.6), wall, 0)
    g = random.Random(4); cols = [(0.24, 0.05, 0.035), (0.05, 0.10, 0.11), (0.36, 0.20, 0.06), (0.07, 0.11, 0.06), (0.36, 0.29, 0.20), (0.13, 0.06, 0.07), (0.04, 0.05, 0.09)]
    for k, z in enumerate((1.05, 1.42, 1.79)):
        HS.box(f"sh{k}", (-0.75, 1.72, z), (0.62, 0.13, 0.014), wd, 0.003); x = -1.33
        while x < -0.25:
            w = g.uniform(0.012, 0.028); h = g.uniform(0.10, 0.145)
            if g.random() < 0.12: x += g.uniform(0.05, 0.12); continue
            b = HS.box("bk", (x + w, 1.70 + g.uniform(-.015, .015), z + 0.014 + h), (w, 0.085, h), pm("bk", g.choice(cols), 0.85, 20, 0.15), 0.003); b.rotation_euler = (0, math.radians(g.uniform(-2, 5)), 0); x += 2 * w + 0.002
    HS.box("fr", (0.62, 1.84, 1.62), (0.24, 0.014, 0.32), wd, 0.004); HS.box("pr", (0.62, 1.822, 1.62), (0.205, 0.006, 0.285), pm("print", (0.72, 0.55, 0.32), 0.8, 2.2, 0.75), 0.001)
    HS.box("tb", (1.05, 1.55, 0.86), (0.42, 0.20, 0.02), wd, 0.006); [HS.box("lg", (1.05 + sx * 0.38, 1.55 + sy * 0.16, 0.42), (0.02, 0.02, 0.42), wd, 0.004) for sx in (-1, 1) for sy in (-1, 1)]
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=0.15, radius2=0.10, depth=0.20, location=(1.18, 1.55, 1.30)); s = bpy.context.active_object; s.data.materials.append(emit("shade", (1.0, 0.55, 0.22), 3.2)); bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.016, depth=0.34, location=(1.18, 1.55, 1.04)); bpy.context.active_object.data.materials.append(wd); bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=(1.18, 1.55, 0.94)); bpy.context.active_object.data.materials.append(pm("cer", (0.10, 0.22, 0.20), 0.6))
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.09, depth=0.15, location=(0.82, 1.52, 0.95)); bpy.context.active_object.data.materials.append(pm("pot", (0.45, 0.18, 0.09), 0.85)); plant((0.82, 1.52, 1.0), pm("leaf", (0.07, 0.17, 0.05), 0.6, 9, 0.35), 30, 0.45)
    p = bpy.data.lights.new("lamp", 'POINT'); p.energy = 14; p.color = (1, 0.6, 0.3); p.shadow_soft_size = 0.1; o = bpy.data.objects.new("lamp", p); o.location = (1.18, 1.45, 1.32); o.visible_camera = False; M.link(o)
def raise_on(rig, names, p, d, maxd=0.5):
    dg = bpy.context.evaluated_depsgraph_get(); best = None
    for o in rig.children_recursive:
        if o.type != 'MESH' or not any(n in o.name for n in names): continue
        ev = o.evaluated_get(dg); inv = o.matrix_world.inverted(); h = ev.ray_cast(inv @ p, (inv.to_3x3() @ d).normalized(), distance=maxd)
        if h[0]: q = o.matrix_world @ h[1]; n = (o.matrix_world.to_3x3() @ h[2]).normalized(); dd = (q - p).length
        if h[0] and (best is None or dd < best[0]): best = (dd, q, n)
    return best
def hairlight(rig, loc, aim, power, size=0.35, col=(1.0, 0.88, 0.74)):          # a soft light that only the hair sees, so dark hair keeps its strands and its shape
    l = area("hairl", loc, aim, power, size, col); c = bpy.data.collections.new("hair_only"); [c.objects.link(o) for o in rig.children_recursive if o.type == "CURVES"]; l.light_linking.receiver_collection = c; return l
def nohair(rig, *names):          # these lights skip the hair (it gets its own, weaker copies): a skin-strength key turns fine dark hair grey
    c = bpy.data.collections.new("no_hair"); [c.objects.link(o) for o in rig.children_recursive if o.type == "CURVES"]
    for x in c.collection_objects: x.light_linking.link_state = "EXCLUDE"
    for n in names: bpy.data.objects[n].light_linking.receiver_collection = c
def flakes_var(): return M.plate_variants(G.flake_mat(), 14, 7, 26)
class Flakes:
    """flakes with their own little life: func(i) -> position, rotation, scale at time t"""
    def __init__(s): s.it = []
    def add(s, me, fn): o = M.link(bpy.data.objects.new("fl", me)); s.it.append((o, fn)); return o
    def pose(s, t):
        for o, fn in s.it: m = fn(t); o.hide_render = m is None; o.matrix_world = m if m is not None else Matrix.Scale(0.0001, 4)
def flutter(p0, t1, p1, q1, sc, seed, t_start=-9):
    """falls from p0 and settles at p1 at time t1, rocking like a leaf"""
    g = random.Random(seed); v = g.uniform(0.33, 0.5); a, b = g.uniform(3, 7), g.uniform(0, 6.28); amp = g.uniform(0.008, 0.02)
    def f(t):
        d = t1 - t
        if d <= 0: return Matrix.LocRotScale(p1, q1, sc)
        z = p1.z + v * d
        if z > p0.z: return None
        k = min(1, d / 0.25); p = Vector((p1.x + (p0.x - p1.x) * min(1, (z - p1.z) / max(1e-3, p0.z - p1.z)) + amp * k * math.sin(a * d + b), p1.y + (p0.y - p1.y) * min(1, (z - p1.z) / max(1e-3, p0.z - p1.z)) + amp * k * math.cos(a * 0.8 * d + b), z))
        r = q1.slerp(q1 @ Euler((2.2 * math.sin(a * d + b), 1.8 * math.cos(a * d), 3 * d)).to_quaternion(), k); return Matrix.LocRotScale(p, r, sc)
    return f
ANIM = []
def tee_detail(rig, key="casualsuit06", s=1.0, mul=(0.55, 0.55, 0.60)):
    """jersey knit + pilling on the T-shirt cloth"""
    for o in rig.children_recursive:
        if key not in o.name: continue
        sb = o.modifiers.new("sb", 'SUBSURF'); sb.levels = 2; sb.render_levels = 2
        for k, (d, ns, st) in enumerate((((0.55, 0.1, 1.0), 0.040, 0.0085), ((-0.45, 0.2, 1.0), 0.055, 0.0070), ((0.9, 0.0, 0.35), 0.030, 0.0030))):      # long soft drapes, not lumps: noise stretched 5x along the fold
            tx = bpy.data.textures.new("fold", 'CLOUDS'); tx.noise_scale = ns; tx.noise_depth = 1; tx.noise_basis = 'IMPROVED_PERLIN'; tx.contrast = 1.5
            e = bpy.data.objects.new("foldax", None); M.link(e); e.rotation_mode = 'QUATERNION'; e.rotation_quaternion = Vector(d).to_track_quat('Z', 'Y'); e.scale = (1, 1, 6); e.location = (0.03 * k, 0.4 * k, 0); e.parent = rig
            dd = o.modifiers.new("fold", 'DISPLACE'); dd.texture = tx; dd.texture_coords = 'OBJECT'; dd.texture_coords_object = e; dd.strength = st * s; dd.mid_level = 0.30
        for ms in o.material_slots:
            m = ms.material; N = m.node_tree.nodes; L = m.node_tree.links
            for b in [n for n in N if n.type == 'BSDF_PRINCIPLED']:
                b.inputs["Roughness"].default_value = 0.92 if not b.inputs["Roughness"].links else b.inputs["Roughness"].default_value; b.inputs["Specular IOR Level"].default_value = 0.15; b.inputs["Sheen Weight"].default_value = 0.25; b.inputs["Sheen Roughness"].default_value = 0.4
                if mul and b.inputs["Base Color"].links:
                    mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs["Factor"].default_value = 1; mx.inputs["B"].default_value = (*mul, 1); L.new(b.inputs["Base Color"].links[0].from_socket, mx.inputs["A"]); L.new(mx.outputs[2], b.inputs["Base Color"])
                tc = N.new("ShaderNodeTexCoord"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 900; n.inputs["Detail"].default_value = 8; L.new(tc.outputs["Object"], n.inputs["Vector"])
                mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 0.8, 0.30); mp.inputs["Rotation"].default_value = (0.2, 0.75, 0.0); L.new(tc.outputs["Object"], mp.inputs[0])
                fo = N.new("ShaderNodeTexNoise"); fo.noise_type = 'RIDGED_MULTIFRACTAL'; fo.inputs["Scale"].default_value = 13; fo.inputs["Detail"].default_value = 2.0; fo.inputs["Distortion"].default_value = 0.7; L.new(mp.outputs[0], fo.inputs["Vector"])
                b0 = N.new("ShaderNodeBump"); b0.inputs["Strength"].default_value = 0.16; b0.inputs["Distance"].default_value = 0.006; L.new(fo.outputs["Fac"], b0.inputs["Height"])
                bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6; bp.inputs["Distance"].default_value = 0.0007; L.new(n.outputs["Fac"], bp.inputs["Height"]); L.new(b0.outputs[0], bp.inputs["Normal"]); bp = (b0, bp)
                if b.inputs["Normal"].links: L.new(b.inputs["Normal"].links[0].from_socket, bp[0].inputs["Normal"])
                L.new(bp[1].outputs[0], b.inputs["Normal"])
    cloth.fabric(rig)

if SHOT == "shirt":                       # line 2: flakes fall on the dark T-shirt, he looks and brushes them off
    sc = reset((0.020, 0.040, 0.045)); room()
    rig, sk, W = C.load("dman", count=120000, rad=(0.000075, 0.000028), melanin=0.92, redness=0.12, rough=0.30); tee_detail(rig); hface.ensure_targets(rig)
    hp = headpos(rig); sh = bpos(rig, "upperarm_l"); neck = bpos(rig, "neck_01")
    top = raise_on(rig, ("casualsuit06",), Vector((sh.x - 0.035, sh.y, sh.z + 0.3)), Vector((0, 0, -1))); S = top[1]; print("shoulder", S, "head", hp, flush=True)
    A.bone_rot(rig, "head", [(1, (0, 0, 0)), (F(0.35), (4, -10, 6)), (F(0.7), (3, 8, -4)), (F(1.05), (5, 24, 5)), (F(2.4), (6, 27, 6))]) if E("HEADTEST") is None else None
    at = hacts.look_at(rig, tuple(rig.matrix_world.inverted() @ (S + Vector((0.12, -0.35, 0.0)))), 1, int(F(1.0)), 400, 401, amount=0.62); at.influence = 0
    r = A.Arm(rig, "r"); rw = r.rest; P0 = rw[0]
    front = Vector((0.02, -0.36, 1.18)); eh = Vector((-0.36, -0.44, 1.24))
    k = [(0.0, P0, rw[1], rw[2], rw[3] + Vector((-.1, .3, 0)), 0.0), (0.45, Vector((-0.16, -0.36, 1.10)), (0.5, -0.4, 0.75), (0.4, 0.7, -0.3), eh, 1.0)]
    palm = 0.030; H0 = S + Vector((-0.055, -0.095, 0.055)); H1 = S + Vector((0.015, -0.105, 0.030)); f = (0.72, 0.62, -0.10); n = (0.10, 0.15, -1.0)
    H0 = S + Vector((-0.095, -0.102, 0.050)); H1 = S + Vector((-0.015, -0.092, 0.018)); up_ = Vector((-0.02, -0.045, 0.030)); f0 = (0.90, 0.42, -0.16); f1 = (0.86, 0.34, -0.42); n0 = (-0.05, 0.12, -1.0)
    k += [(1.02, H0 + up_, f0, n0, eh, 1.0), (1.16, H0, f0, n0, eh, 1.0), (1.36, H1, f1, n0, eh, 1.0), (1.50, H1 + Vector((-0.01, -0.03, 0.07)), f0, n0, eh, 1.0), (1.62, H0 + up_ * 0.6, f0, n0, eh, 1.0), (1.72, H0, f0, n0, eh, 1.0), (1.92, H1 + Vector((0.01, 0, -0.005)), f1, n0, eh, 1.0), (2.35, S + Vector((-0.17, -0.22, -0.02)), (0.7, 0.1, 0.5), (0.3, 0.8, -0.4), eh, 1.0), (2.8, front, (0.5, -0.4, 0.75), (0.4, 0.7, -0.3), eh, 1.0)]
    for t, p, ff, nn, el, inf in k: r.key(F(t), p, ff, nn, el, inf)
    for t, c in ((0, 22), (0.45, 22), (0.95, 4), (1.14, 30), (1.22, 4), (1.36, 30), (1.50, 6), (1.68, 30), (1.78, 4), (1.92, 28), (2.35, 24)): A.curl(rig, "r", c, F(t), thumb=10, spread=7)           # the fingers do the flicking
    A.curl(rig, "l", 22, 1)
    hface.key(rig, 1, {"eyeBlinkLeft": 0.05, "eyeBlinkRight": 0.05}); hface.key(rig, int(F(0.9)), {"browInnerUp": 0.0, "browDownLeft": 0.0, "browDownRight": 0.0}); hface.key(rig, int(F(1.2)), {"browDownLeft": 0.45, "browDownRight": 0.45, "mouthFrownLeft": 0.35, "mouthFrownRight": 0.35, "eyeLookDownLeft": 0.55, "eyeLookDownRight": 0.55, "eyeLookOutLeft": 0.5, "eyeLookInRight": 0.5, "eyeBlinkLeft": 0.15, "eyeBlinkRight": 0.15})
    hface.blinks(rig, 4, 12, seed=4)
    fv = flakes_var(); g = random.Random(3); FL = Flakes(); ANIM.append(FL)
    def rest_on(x, y):
        h = raise_on(rig, ("casualsuit06",), Vector((x, y, S.z + 0.25)), Vector((0, 0, -1)))
        return h if h and h[2].z > 0.35 else None
    def landed(i, t1, swept=True):
        for _ in range(20):
            x = S.x + g.gauss(-0.01, 0.040); y = S.y + g.gauss(-0.008, 0.032); h = rest_on(x, y)
            if h: break
        if not h: return
        s = 0.0006 + 0.0021 * g.random() ** 2.4; q = h[2].to_track_quat('Z', 'Y') @ Euler((g.uniform(-.35, .35), g.uniform(-.35, .35), g.uniform(0, 6.3))).to_quaternion(); sc3 = Vector((s, s * g.uniform(0.6, 1.0), s * 0.7)); p1 = h[1] + h[2] * 0.0007
        p0 = Vector((hp.x + g.uniform(0.02, 0.10), hp.y + g.uniform(-0.06, 0.05), hp.z + g.uniform(0.02, 0.14))); fl = flutter(p0, t1, p1, q, sc3, i) if t1 > 0 else (lambda t, m=Matrix.LocRotScale(p1, q, sc3): m)
        u = (p1.x - S.x + 0.06) / 0.15; ts = 1.18 + 0.17 * max(0, min(1, u)); keep = g.random() < 0.16
        if g.random() < 0.35: ts += 0.56
        vx, vy, vz = g.uniform(0.35, 0.9), g.uniform(-0.45, -0.05), g.uniform(0.15, 0.6); w = Vector((g.uniform(-9, 9), g.uniform(-9, 9), g.uniform(-9, 9)))
        def fn(t):
            if keep or not swept or t < ts: return fl(t)
            d = t - ts; k = (1 - math.exp(-3.2 * d)) / 3.2; return Matrix.LocRotScale(p1 + Vector((vx * k, vy * k, vz * k - 0.42 * max(0, d - 0.10) - 0.0 * d)), q @ Euler(tuple(w * d * 0.6)).to_quaternion(), sc3)
        FL.add(fv[g.randrange(14)], fn)
    for i in range(70): landed(i, -1)
    for i in range(46): landed(100 + i, g.uniform(0.05, 1.15))
    for i in range(26):                    # a few pass in front of the shirt and miss the shoulder
        x0 = Vector((hp.x + g.uniform(-0.10, 0.12), hp.y - g.uniform(0.06, 0.13), hp.z + 0.12)); p1 = Vector((x0.x + g.uniform(-.03, .06), x0.y - 0.05, 1.0)); s = 0.0006 + 0.0009 * g.random(); FL.add(fv[g.randrange(14)], flutter(x0, g.uniform(0.7, 2.6), p1, Quaternion(), Vector((s, s, s)), 300 + i))
    Wn = W[:, 4:]; idx = np.random.default_rng(5).integers(0, len(Wn), 260); hb = sk.hb; hbi = hb.inverted()              # flakes caught in the hair
    for j in idx:
        p = Vector(Wn[j, int(g.randrange(Wn.shape[1]))]); 
        if p.z < hp.z + 0.04: continue
        o = bpy.data.objects.new("hf", fv[g.randrange(14)]); s = 0.0005 + 0.0011 * g.random() ** 2; M.link(o); o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = sk.hn; bpy.context.view_layer.update() if j == idx[0] else None
        o.matrix_parent_inverse = Matrix(); o.matrix_basis = Matrix.Translation((0, -rig.pose.bones[sk.hn].length, 0)) @ hbi @ Matrix.LocRotScale(p, Euler((g.uniform(0, 6), g.uniform(0, 6), 0)), Vector((s, s, s)))
    area("key", (1.7, -1.0, 2.25), (0.08, 0, 1.45), 88, 0.45, (1.0, 0.86, 0.70)); area("fill", (-1.8, -1.6, 1.5), (0, 0, 1.4), 20, 1.6, COOL); area("rim", (-0.95, 1.15, 1.95), (0, 0, 1.45), 48, 0.5, (0.62, 0.86, 1.0)); nohair(rig, "key", "rim"); hairlight(rig, (1.7, -1.0, 2.25), hp, 24, 0.45, (1.0, 0.90, 0.78)); hairlight(rig, (-0.95, 1.15, 1.95), hp, 9, 0.5, (0.75, 0.88, 1.0)); hairlight(rig, hp + Vector((0.10, -0.95, 0.55)), hp + Vector((0, -0.05, 0.10)), 60, 0.30, (1.0, 0.97, 0.92)); area("wallw", (0.6, 0.6, 2.6), (0, 1.9, 1.3), 9, 0.8, WARM)
    c = S + Vector((-0.05, 0, 0.06)); cam = Cam([(0.0, S + Vector((0.36, -0.92, 0.21)), S + Vector((-0.080, 0.0, 0.075)), 50, 7.0, S + Vector((-.05, -.03, .08))), (1.1, S + Vector((0.35, -0.80, 0.25)), S + Vector((-0.060, 0.0, 0.045)), 50, 7.0, S + Vector((-.05, -.03, .08))), (2.4, S + Vector((0.32, -0.68, 0.26)), S + Vector((-0.045, 0.0, 0.025)), 50, 7.0, S + Vector((-.04, -.03, .06)))])
def steel(name="steel", col=(0.52, 0.47, 0.41), rough=0.38):
    m = pm(name, col, rough, 6, 0.12, 0.12, 0.0006, 0.3); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Metallic"].default_value = 0.85; N = m.node_tree.nodes; L = m.node_tree.links; n = [x for x in N if x.type == 'TEX_NOISE'][0]; tc = [x for x in N if x.type == 'TEX_COORD'][0]
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (60, 60, 1.0); L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], n.inputs[0]); return m
FONT = E("HFONT", os.path.join(here, '..', 'popcorn', 'rubik-he.ttf'))
def cabin():
    st = steel(); wd = wood("laminate", (0.017, 0.056, 0.053)); W, D, H_ = 1.02, 0.95, 2.35
    HS.box("fl", (0, 0, -0.02), (W, D, 0.02), pm("terrazzo", (0.30, 0.25, 0.20), 0.6, 60, 0.6), 0); HS.box("ceil", (0, -0.6, H_ + 0.02), (W, D + 0.6, 0.02), st, 0)
    for sx in (-1, 1):
        for k in range(3): HS.box("pan", (sx * W, -D + D / 3 + k * 2 * D / 3, 1.42), (0.015, D / 3 - 0.008, 0.90), wd, 0.004)
        HS.box("low", (sx * W, 0, 0.25), (0.015, D, 0.24), st, 0.003)
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.017, depth=1.5, location=(sx * (W - 0.065), 0, 0.95), rotation=(math.pi / 2, 0, 0)); bpy.context.active_object.data.materials.append(st); bpy.ops.object.shade_smooth()
        for yy in (-0.6, 0, 0.6): HS.box("br", (sx * (W - 0.035), yy, 0.95), (0.035, 0.012, 0.012), st, 0.003)
    for k in range(3): HS.box("panb", (-W + W / 3 + k * 2 * W / 3, D, 1.42), (W / 3 - 0.008, 0.015, 0.90), wd, 0.004)
    HS.box("lowb", (0, D, 0.25), (W, 0.015, 0.24), st, 0.003)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.017, depth=1.8, location=(0, D - 0.065, 0.95), rotation=(0, math.pi / 2, 0)); bpy.context.active_object.data.materials.append(st)
    br = pm("brass", (0.52, 0.34, 0.13), 0.42, 40, 0.25, 0.25, 0.0005); br.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0; dk = pm("dark", (0.03, 0.028, 0.026), 0.8, 30, 0.3)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.0075, depth=0.006, location=(0, 0, -5)); sc0 = bpy.context.active_object; sc0.data.materials.append(br); slot = HS.box("slot", (0, 0, -5), (0.005, 0.001, 0.0008), dk, 0); g_ = random.Random(3)
    for k in range(3):                                                    # brass screws in every panel corner, a brass strip between panels
        cx = -W + W / 3 + k * 2 * W / 3
        for ax in (-1, 1):
            for z in (0.60, 1.12, 1.72, 2.24):
                for src, dy in ((sc0, 0.018), (slot, 0.0215)): q = src.copy(); M.link(q); q.location = (cx + ax * (W / 3 - 0.045), D - dy, z); q.rotation_euler = (math.pi / 2, 0, 0) if src is sc0 else (0, g_.uniform(0, 3), 0)
    for x in (-W / 3, W / 3): HS.box("strip", (x, D - 0.004, 1.42), (0.0065, 0.010, 0.90), br, 0.002)
    HS.box("disp", (0, D - 0.022, 2.12), (0.115, 0.010, 0.060), st, 0.004); HS.box("dispg", (0, D - 0.033, 2.12), (0.095, 0.002, 0.043), dk, 0.001); fnt = bpy.data.fonts.load(FONT); fl_ = bpy.data.fonts.load(FONT.replace('-he', '-la'))
    def txt(s_, loc, size, mt_, al='CENTER'):
        c = bpy.data.curves.new("t", 'FONT'); c.body = s_; c.font = fl_ if s_.isascii() else fnt; c.size = size; c.align_x = al; c.align_y = 'CENTER'; c.extrude = 0.0004; o = M.link(bpy.data.objects.new("t", c)); o.location = loc; o.rotation_euler = (math.pi / 2, 0, 0); c.materials.append(mt_); return o
    txt("4", (-0.030, D - 0.0358, 2.12), 0.075, emit("led", (1.0, 0.16, 0.04), 6)); tri = M.link(bpy.data.objects.new("up", M.mesh("up", [(0.020, 0, 2.105), (0.066, 0, 2.105), (0.043, 0, 2.142)], [(0, 1, 2)], emit("led2", (1.0, 0.16, 0.04), 6)))); tri.location.y = D - 0.0358
    HS.box("sign", (0.50, D - 0.020, 1.93), (0.125, 0.004, 0.075), br, 0.003)       # engraved load plate
    txt("630 kg", (0.50, D - 0.0246, 1.962), 0.040, dk); txt("8 x", (0.462, D - 0.0246, 1.900), 0.040, dk)                                   # language-neutral: weight, eight people, no smoking
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.0085, depth=0.0008, location=(0.520, D - 0.0246, 1.920), rotation=(math.pi / 2, 0, 0)); bpy.context.active_object.data.materials.append(dk)
    HS.box("man", (0.520, D - 0.0246, 1.893), (0.0125, 0.0005, 0.0145), dk, 0.0)
    for i in range(27):                                                   # ribbed steel ceiling
        HS.box("rib", (-W + 0.038 + i * 0.0772, -0.6, H_ - 0.002), (0.030, D + 0.6, 0.004), st, 0.0025)
    for sx in (-0.55, 0.55):                                             # ceiling lamps in a frame
        for yy in (-0.45, 0.45): HS.box("lampf", (sx, yy, H_ - 0.005), (0.20, 0.20, 0.012), st, 0.004); HS.box("lamp", (sx, yy, H_ - 0.018), (0.165, 0.165, 0.004), emit("lm", (1.0, 0.80, 0.56), 7.0), 0.002); area("dl", (sx, yy, H_ - 0.03), (sx * 0.8, yy * 0.8, 0), 15, 0.32, (1.0, 0.84, 0.66))
if SHOT == "head":                        # frame 1: his hair with flakes, he scratches, the camera dives between the hairs
    sc = reset((0.020, 0.040, 0.045)); room(); rig, sk, W = C.load("dman", count=110000, rad=(0.000085, 0.000030) if E("TAG") == "headout" else (0.000045, 0.000020), steps=14); tee_detail(rig); hface.ensure_targets(rig); hp = headpos(rig); A.bone_rot(rig, "head", [(1, (16, 0, 0)), (F(0.4), (17, 3, -3)), (F(0.9), (16, 0, 2))]); bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    fv = flakes_var(); g = random.Random(7); hb1 = (rig.matrix_world @ rig.pose.bones[sk.hn].matrix); mv = hb1 @ sk.hb.inverted(); P = Vector(sk.c + sk.ax.T @ np.array([0.01, 0.035, 0.105])); P1 = mv @ P; print("target", P1)
    Wn = W; idx = np.random.default_rng(5).permutation(len(Wn))[:9000]; k = 0
    for j in idx:
        w = Vector(Wn[j, int(g.randrange(4, Wn.shape[1]))]); d = (w - P).length
        if d > 0.10 or g.random() > (0.40 if d < 0.03 else 0.13) or k > 330: continue
        k += 1; s = 0.0005 + 0.0019 * g.random() ** 2.5; o = M.link(bpy.data.objects.new("hf", fv[g.randrange(14)])); o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = sk.hn; o.matrix_parent_inverse = Matrix()
        o.matrix_basis = Matrix.Translation((0, -rig.pose.bones[sk.hn].length, 0)) @ sk.hb.inverted() @ Matrix.LocRotScale(w, Euler((g.uniform(-.8, .8), g.uniform(-.8, .8), g.uniform(0, 6))), Vector((s, s * .8, s * .7)))
    r = A.Arm(rig, "r"); eh = hp + (Vector((-0.46, 0.02, 0.10)) if E("TAG") == "headout" else Vector((-0.42, -0.15, 0.0))); PH = P1 + Vector((-0.050, 0.020, -0.012)); A1 = PH + Vector((-0.120, -0.075, 0.050)); A2 = PH + Vector((-0.103, -0.052, 0.053)); P1 = P1 + Vector((0.022, 0.0, -0.002))
    for i in range(24): t = i * 0.15; r.key(F(t), A2 if i % 2 else A1, (0.72, 0.52, 0.10 - 0.25), (0.25, 0.1, -1), eh, 1.0); A.curl(rig, "r", 38 if i % 2 else 24, F(t), thumb=10, spread=6)
    area("key", (1.5, -1.1, 2.5), P1, 60, 0.35, (1.0, 0.86, 0.70)); area("dive", P1 + Vector((0.10, -0.12, 0.34)), P1, 4.5, 0.05, (1.0, 0.80, 0.58)); area("fill", (-1.8, -1.6, 1.9), P1, 14, 1.4, COOL); area("rim", (-0.5, 1.1, 2.6), P1, 26, 0.4, (0.74, 0.90, 1.0)); area("wallw", (0.6, 0.6, 2.6), (0, 1.9, 1.3), 9, 0.8, WARM)
    hairlight(rig, P1 + Vector((0.45, -0.85, 0.10)), P1, 15, 0.35, (0.95, 0.96, 1.0))
    if E("TAG") == "headout": [hface.key(rig, F(t_), {"browDownLeft": a_, "browDownRight": a_ * .8, "eyeSquintLeft": .45 * a_, "eyeSquintRight": .5 * a_, "mouthFrownLeft": .3 * a_, "mouthPressLeft": .5 * a_, "mouthPressRight": .4 * a_}) for t_, a_ in ((0, .25), (1.2, .55), (2.0, .85), (3.4, .7))]
    q = lambda k, t: (t, P1 + Vector((0.30, -0.56, 0.52)).normalized() * k + Vector((0, 0, 0)), P1, 45, min(24, 5.6 * 0.52 / k), P1); kk = list(q(0.52, 0.0)); kk[2] = P1 + Vector((-0.02, 0, -0.06)); cam = Cam([tuple(kk), q(0.42, 0.28), q(0.25, 0.55), q(0.11, 0.78), q(0.075, 0.9)], clip=(0.002, 50))
if SHOT == "lift":                        # line 3: five different people in a lift, the same dweller on every head
    sc = reset((0.014, 0.022, 0.025)); cabin(); LOOK = {}
    CAST = [("dman", (0.33, -0.42), 6, 1.0), ("dafw", (-0.36, -0.32), -8, 1.0), ("dold", (0.27, 0.52), 8, 1.0), ("dred", (-0.12, 0.22), 0, 1.08), ("dafm", (-0.58, 0.46), -10, 0.93)]
    for i, (nm, (x, y), yaw, sc_) in enumerate(CAST):
        rig, sk, W = C.load(nm, (x, y, 0), yaw, seed=i + 1); rig.scale = (sc_,) * 3; hface.ensure_targets(rig); g = random.Random(i * 7 + 1); a = g.uniform(0.6, 1.2)
        tee_detail(rig) if nm == "dman" else cloth.fabric(rig)
        if nm == "dafw":
            for o in rig.children_recursive:
                if "sweater" in o.name: dd = o.modifiers.new("puff", 'DISPLACE'); dd.strength = 0.009; dd.mid_level = 0.0
        keys = {"dman": [(0, (3, -14, 4)), (0.7, (8, 16, 6)), (1.5, (6, 10, 4)), (2.2, (-9, -4, 0)), (3.9, (-14, -8, -3))], "dafw": [(0, (2, 16, 5)), (0.9, (0, 20, 4)), (1.7, (-4, 5, 0)), (2.6, (-13, -6, -4)), (3.9, (-15, -9, -4))],
                "dold": [(0, (6, -20, -6)), (1.0, (5, -22, -5)), (1.9, (0, -6, 0)), (2.9, (-10, 6, 4)), (3.9, (-13, 9, 4))], "dred": [(0, (8, 4, 2)), (1.1, (6, 10, 3)), (2.0, (-2, 2, 0)), (3.0, (-11, -5, -3)), (3.9, (-14, -4, -2))], "dafm": [(0, (6, 14, 3)), (1.2, (4, 18, 4)), (2.1, (0, 8, 0)), (3.1, (-9, 5, 2)), (3.9, (-12, 7, 3))]}[nm]
        A.bone_rot(rig, "head", [(F(t), r) for t, r in keys]); A.bone_rot(rig, "neck_01", [(F(t), tuple(v * 0.35 for v in r)) for t, r in keys]); A.bone_rot(rig, "spine_02", [(F(t), (1.6 * math.sin(a * t * 2 + i), 1.5 * math.sin(a * t * 1.3 + i * 2), 1.2 * math.cos(a * t + i))) for t in np.linspace(0, 4, 9)])
        for sd in "lr":
            A.curl(rig, sd, 16 + 5 * i, 1, thumb=6); sg = 1 if sd == "l" else -1
            if nm == "dman" and sd == "r": continue
            ar = A.Arm(rig, sd); ch = lambda v: rig.matrix_world.to_3x3().normalized() @ Vector(v); shp = bpos(rig, "upperarm_" + sd); L_ = (bpos(rig, "upperarm_" + sd) - bpos(rig, "lowerarm_" + sd)).length + (bpos(rig, "lowerarm_" + sd) - bpos(rig, "hand_" + sd)).length
            REST = lambda t, b=0.0: (shp + ch((sg * (0.085 + 0.004 * math.sin(a * t + i)), -0.05 - 0.05 * b + 0.006 * math.sin(a * 1.4 * t + i), -L_ * (0.965 - 0.05 * b))), ch((sg * -0.05, -0.28, -1)), ch((-sg, -0.15 + 0.1 * i % 0.3, 0.1)), shp + ch((sg * 0.35, 0.30, -0.28)))
            if (i, sd) == (3, "l"):                       # one of them holds the strap of her bag / touches her own hair on "every head"
                hp_ = headpos(rig); up_k = (hp_ + ch((0.135, -0.055, 0.045)), ch((-0.40, 0.25, 0.85)), ch((-0.9, 0.3, 0.2)), hp_ + ch((0.42, -0.10, -0.20)))
                for t, u in ((0, 0), (1.9, 0), (2.7, 1), (3.9, 1)): q = up_k if u else REST(t); ar.key(F(t), *q, 1.0)
            else:
                for t in np.linspace(0, 4, 6): ar.key(F(t), *REST(t, 0.3 * (i % 2)), 1.0)
        hface.blinks(rig, 8 + 5 * i, 118, seed=i + 2)
        hface.key(rig, int(F(1.9)), {"browInnerUp": 0.0, "eyeLookUpLeft": 0.0, "eyeLookUpRight": 0.0, "eyeWideLeft": 0.0, "eyeWideRight": 0.0}); hface.key(rig, int(F(2.8 + 0.1 * i)), {"browInnerUp": 0.8, "eyeLookUpLeft": 0.75, "eyeLookUpRight": 0.75, "eyeWideLeft": 0.35, "eyeWideRight": 0.35, "jawOpen": 0.05 if i % 2 else 0.0})
        if nm == "dman":                   # self-conscious: his hand goes to his hair, then drops
            r = A.Arm(rig, "r"); P0, y0, n0, e0 = r.rest; hp = headpos(rig); eh = hp + Vector((-0.38, -0.12, -0.12))
            T1 = hp + Vector((-0.135, -0.055, 0.075)); T2 = hp + Vector((-0.120, -0.030, 0.100))
            REST = (bpos(rig, "upperarm_r") + Vector((-0.09, -0.07, -0.50)), (0.05, -0.28, -1), (1, -0.1, 0.1), bpos(rig, "upperarm_r") + Vector((-0.35, 0.30, -0.28)))
            for t, p, ff, nn, el, inf in [(0, T1, (0.35, 0.25, 0.9), (0.93, 0.2, -0.3), eh, 1.0), (0.25, T2, (0.40, 0.30, 0.86), (0.92, 0.2, -0.32), eh, 1.0), (0.5, T1, (0.35, 0.25, 0.9), (0.93, 0.2, -0.3), eh, 1.0), (0.75, T2, (0.40, 0.30, 0.86), (0.92, 0.2, -0.32), eh, 1.0), (1.0, T1, (0.35, 0.25, 0.9), (0.93, 0.2, -0.3), eh, 1.0), (1.28, Vector((P0.x - 0.12, P0.y - 0.20, 1.30)), (0.10, -0.75, 0.35), (0.75, 0.30, -0.35), bpos(rig, "upperarm_r") + Vector((-0.38, 0.05, -0.22)), 1.0), (1.6, Vector((P0.x - 0.02, P0.y - 0.22, 1.12)), (0.1, -0.6, 0.6), (0.6, 0.5, 0.0), eh + Vector((0, 0, -0.35)), 1.0), (2.2, *REST, 1.0), (4.0, *REST, 1.0)]: r.key(F(t), p, ff, nn, el, inf)
            for t, c in ((0, 22), (0.25, 34), (0.5, 22), (0.75, 34), (1.0, 20), (1.28, 14), (1.6, 18), (2.0, 24)): A.curl(rig, "r", c, F(t), thumb=6, spread=3)
    c0 = Vector((0.27, -0.42, 1.60))
    area("front", (0.6, -2.0, 2.1), (0, 0, 1.45), 26, 0.7, (1.0, 0.88, 0.74)); area("frontc", (-1.6, -2.2, 1.6), (0, 0, 1.4), 9, 1.2, COOL); area("rimb", (0.0, 0.86, 2.25), (0, -0.3, 1.4), 26, 0.55, (0.45, 0.82, 1.0)); area("rims", (-0.95, 0.1, 2.2), (0.2, -0.2, 1.4), 14, 0.4, (0.45, 0.82, 1.0))
    cam = Cam([(0.0, (0.22, -1.42, 1.80), (0.26, -0.40, 1.60), 42, 2.8, (0.33, -0.50, 1.66)), (1.3, (0.14, -1.62, 1.95), (0.16, -0.25, 1.56), 38, 4.0, (0.26, -0.42, 1.62)), (2.4, (0.02, -2.02, 2.24), (-0.03, 0.05, 1.42), 33, 7.0, (0, -0.1, 1.6)), (3.9, (0.0, -2.10, 2.28), (-0.04, 0.06, 1.42), 33, 7.0, (0, -0.1, 1.6))])
    HEADS = lambda: {nm: tuple(headpos(o, (0, 0, 0.16))) for nm in ("dman", "dafw", "dold", "dred", "dafm") for o in bpy.data.objects if o.type == 'ARMATURE' and o.name.startswith(nm)}
if SHOT == "wash":                        # lines 13-14: he shampoos: both hands knead the foam, water runs down
    sc = reset((0.05, 0.045, 0.045)); tile = pm("tile", (0.055, 0.15, 0.125), 0.30, 3, 0.30, 0.15, 0.002, 0.4); gr = pm("grout", (0.40, 0.35, 0.28), 0.95); HS.box("w0", (0, 0.92, 1.4), (1.6, 0.02, 1.3), gr, 0); HS.box("w1", (-0.95, 0, 1.4), (0.02, 1.2, 1.3), gr, 0); g = random.Random(2)
    b0 = HS.box("t", (0, 0, 0), (0.072, 0.010, 0.036), tile, 0.004); b1 = HS.box("t", (0, 0, 0), (0.010, 0.072, 0.036), tile, 0.004)
    for r in range(28):
        for c in range(-9, 10):
            for b, ax in ((b0, 0), (b1, 1)):
                o = b.copy(); M.link(o); q = c * 0.150 + (0.075 if r % 2 else 0); z = 0.3 + r * 0.078; o.location = (q, 0.893 + g.uniform(-.0012, .0012), z) if ax == 0 else (-0.92 + g.uniform(-.0012, .0012), q, z); o.rotation_euler = (g.uniform(-.008, .008), g.uniform(-.008, .008), 0)
    st = steel("chrome", (0.62, 0.60, 0.57), 0.22); bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.095, depth=0.018, location=(0.12, 0.30, 2.13), rotation=(0.25, 0, 0)); bpy.context.active_object.data.materials.append(st); bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.011, depth=0.62, location=(0.12, 0.62, 2.16), rotation=(math.pi / 2 - 0.05, 0, 0)); bpy.context.active_object.data.materials.append(st)
    rig, sk, W = C.load("dbath"); hface.ensure_targets(rig); hp = headpos(rig); A.bone_rot(rig, "head", [(F(t), (-7 + 2 * math.sin(4 * t), 3 * math.sin(5 * t), 2 * math.sin(5 * t + 1))) for t in np.linspace(0, 5, 26)]); bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    hface.key(rig, 1, {"eyeBlinkLeft": 1.0, "eyeBlinkRight": 1.0, "mouthSmileLeft": 0.35, "mouthSmileRight": 0.35, "browInnerUp": 0.2, "cheekSquintLeft": 0.3, "cheekSquintRight": 0.3}); hb1 = rig.matrix_world @ rig.pose.bones[sk.hn].matrix; mv = hb1 @ sk.hb.inverted()
    # lather: a soft body of foam with a fine-bubble skin, thousands of tiny bubbles half sunk in it, a few clear ones on top
    wm, wb_ = M.base("foam", (0.78, 0.775, 0.755), 0.62, 0.55, (1, .95, .88), 0.0035, haze=False, spec=0.30); v1 = M.N(wm, "ShaderNodeTexVoronoi"); v1.inputs["Scale"].default_value = 620; tc_ = M.N(wm, "ShaderNodeTexCoord"); M.L(wm, tc_.outputs["Object"], v1.inputs["Vector"])
    v2 = M.N(wm, "ShaderNodeTexVoronoi"); v2.inputs["Scale"].default_value = 260; M.L(wm, tc_.outputs["Object"], v2.inputs["Vector"]); ad = M.N(wm, "ShaderNodeMath", operation="ADD"); mu_ = M.N(wm, "ShaderNodeMath", operation="MULTIPLY"); mu_.inputs[1].default_value = .55; M.L(wm, v1.outputs["Distance"], mu_.inputs[0]); M.L(wm, mu_.outputs[0], ad.inputs[0]); M.L(wm, v2.outputs["Distance"], ad.inputs[1])
    inv_ = M.N(wm, "ShaderNodeMath", operation="SUBTRACT"); inv_.inputs[0].default_value = 1; M.L(wm, ad.outputs[0], inv_.inputs[1]); M.bump(wm, wb_, inv_.outputs[0], 0.35, 0.0006); cr_ = M.ramp(wm, [(0.2, (0.83, 0.825, 0.81)), (1.0, (0.74, 0.74, 0.73))]); M.L(wm, ad.outputs[0], cr_.inputs[0]); M.L(wm, cr_.outputs[0], wb_.inputs["Base Color"])
    bmt, bb_ = M.base('bubw', (0.90, 0.895, 0.88), 0.32, haze=False, spec=0.45)
    import bmesh
    def ball(name, mt, sub=2):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mt); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); return me
    fm, fb_ = M.base("film", (0.97, 0.98, 1.0), 0.04, haze=False); nt_ = fm.node_tree; lw = M.N(fm, "ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; pw = M.N(fm, "ShaderNodeMath", operation="POWER"); pw.inputs[1].default_value = 2.6; M.L(fm, lw.outputs["Facing"], pw.inputs[0]); m8 = M.N(fm, "ShaderNodeMath", operation="MULTIPLY_ADD"); m8.inputs[1].default_value = .55; m8.inputs[2].default_value = .05; M.L(fm, pw.outputs[0], m8.inputs[0]); tr_ = M.N(fm, "ShaderNodeBsdfTransparent"); gl_ = M.N(fm, "ShaderNodeBsdfGlossy"); gl_.inputs["Roughness"].default_value = .05; mx_ = M.N(fm, "ShaderNodeMixShader"); M.L(fm, m8.outputs[0], mx_.inputs[0]); M.L(fm, tr_.outputs[0], mx_.inputs[1]); M.L(fm, gl_.outputs[0], mx_.inputs[2]); M.L(fm, mx_.outputs[0], next(n for n in nt_.nodes if n.type == "OUTPUT_MATERIAL").inputs[0])
    ar = np.random.default_rng(4); hinv = sk.hb.inverted(); Mi = np.array(hinv); L_ = rig.pose.bones[sk.hn].length; tohead = lambda V: V @ Mi[:3, :3].T + Mi[:3, 3]
    def lump(q):          # rounded clouds: |noise| hills with creases between them, no spikes
        n = lambda f, s_: M.noise3(q[..., 0] * f + s_, q[..., 1] * f, q[..., 2] * f); return (0.62 + .50 * n(3.0, 0)) * (1 + .24 * (2.6 * np.sqrt(n(5.5, 5) ** 2 + .010) - .6) + .11 * (2.6 * np.sqrt(n(13, 9) ** 2 + .010) - .6) + .03 * (2.6 * np.sqrt(n(27, 3) ** 2 + .006) - .6))
    def thick(q): hl_ = G.hairline((q * sk.look(sk.R, q)[..., None]).reshape(-1, 3)).reshape(q.shape[:-1]); t_ = (0.013 + 0.044 * np.clip(lump(q), 0, 1.6) * np.clip(q[..., 2] * 1.1 + .35, .15, 1)); return t_ * M.smooth(-.001, 0.016, hl_) - 0.006 * (1 - M.smooth(-.003, 0.004, hl_)), hl_
    NTf, NPf = 520, 900; thg, phg = np.meshgrid(np.linspace(0.001, np.pi * .92, NTf), np.linspace(0, 2 * np.pi, NPf, endpoint=False), indexing="ij"); dg3 = np.stack([np.sin(thg) * np.sin(phg), np.sin(thg) * np.cos(phg), np.cos(thg)], -1); tk, hl2 = thick(dg3)
    Vf = tohead((dg3 * (sk.look(sk.R, dg3) + tk)[..., None]).reshape(-1, 3) @ sk.ax + sk.c); Ff = M.grid_faces(NPf, NTf, True); Ff = Ff[hl2.ravel()[Ff].min(1) > -0.001]
    def onhead(o): o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = sk.hn; o.matrix_parent_inverse = Matrix(); o.matrix_basis = Matrix.Translation((0, -L_, 0)); return o
    onhead(M.link(bpy.data.objects.new("foamb", M.mesh("foamb", Vf, Ff, wm))))
    def sprinkle(name, me, n_, size, sink):          # one ball per tiny square of a hidden carrier mesh
        d = G.nrm(ar.normal(size=(n_ * 4, 3))); tk_, hl_ = thick(d); ok = np.flatnonzero((hl_ > .003) & (tk_ > .004))[:n_]; d = d[ok]; s = size(ar.random(len(d))); c = tohead((d * (sk.look(sk.R, d) + tk_[ok] + s * sink)[:, None]) @ sk.ax + sk.c); e1 = G.nrm(np.cross(d, [.3, .5, .8])); e2 = np.cross(d, e1)
        V = np.stack([c + (e1 * a_ + e2 * b_) * (s / 2)[:, None] for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1).reshape(-1, 3); car = onhead(M.link(bpy.data.objects.new(name, M.mesh(name, V, np.arange(len(V)).reshape(-1, 4), wm)))); car.instance_type = 'FACES'; car.use_instance_faces_scale = True; car.show_instancer_for_render = False; car.show_instancer_for_viewport = False
        b_ = M.link(bpy.data.objects.new(name + "b", me)); b_.parent = car
    sprinkle("fine", ball("fineb", bmt, 2), 36000, lambda u: .0004 + .0007 * u ** 3, -.35); sprinkle("mid", ball("midb", bmt, 3), 700, lambda u: .0012 + .0012 * u ** 2, -.5); sprinkle("clear", ball("clearb", fm, 4), 420, lambda u: .0016 + .0040 * u ** 3, .25); sp = bpy.data.meshes["fineb"]
    for sd, sg in (("l", 1), ("r", -1)):
        ar_ = A.Arm(rig, sd); eh = hp + Vector((sg * 0.42, -0.10, 0.06))
        for i in range(21):
            t = i * 0.24; k = math.sin(i * math.pi / 2 + (0 if sd == "l" else 1.2)); k2 = math.cos(i * math.pi / 2 + (0 if sd == "l" else 1.2)); c = hp + Vector((sg * (0.150 + 0.006 * k), -0.055 + 0.022 * k2, 0.066 + 0.022 * k)); ar_.key(F(t), c, (-sg * 0.42, 0.12, 0.90), (-sg * 0.9, 0.1, -0.35), eh, 1.0); A.curl(rig, sd, 20 + 11 * k, F(t), thumb=10, spread=9)
    hd = [(put_ := M.link(bpy.data.objects.new("fh", sp)), side, ar.normal(size=3)) for side in ("l", "r") for _ in range(0)]
    wt = bpy.data.materials.new("water"); wt.use_nodes = True; b = wt.node_tree.nodes["Principled BSDF"]; b.inputs["Transmission Weight"].default_value = 1; b.inputs["Roughness"].default_value = 0.02; b.inputs["IOR"].default_value = 1.33; b.inputs["Base Color"].default_value = (0.95, 0.98, 1, 1)
    dm = M.mesh("drop", [(0.001 * math.sin(math.pi * v / 9) * math.cos(u * math.pi / 4) * (1 - .4 * v / 9), 0.001 * math.sin(math.pi * v / 9) * math.sin(u * math.pi / 4) * (1 - .4 * v / 9), 0.010 * v / 9) for v in range(10) for u in range(8)], M.grid_faces(8, 10, True), wt)
    WD_ = [(M.link(bpy.data.objects.new("wd", dm)), 0.12 + g.gauss(0, .085), 0.22 + g.gauss(0, .10), g.uniform(0, 1), g.uniform(.8, 1.9), g.uniform(1, 2.6)) for _ in range(620)]
    class Water:
        def pose(s, t):
            for o, x, y, u, k, ln_ in WD_:
                q = (u + t * 1.9) % 1.0; z = 2.10 - 1.25 * q - .25 * q * q; X = x * (1 + .5 * q); Y = y - .06 * q
                inside = (X - hp.x) ** 2 + (Y - hp.y) ** 2 < 0.018 and z < hp.z + .15; o.hide_render = inside; o.matrix_world = Matrix.LocRotScale(Vector((X, Y, z)), None, Vector((k, k, ln_ * (1 + 2.5 * q))))
            for o, sd, n in hd: m = rig.matrix_world @ rig.pose.bones[("middle_01_", "hand_", "index_02_")[int(abs(n[0] * 10)) % 3] + sd].matrix; o.matrix_world = m @ Matrix.Translation((n[0] * .010, .012 + abs(n[1]) * .012, n[2] * .012)) @ Matrix.Scale(0.0015 + .0025 * abs(n[1]), 4)
    ANIM.append(Water()); area("key", (1.5, -1.1, 2.3), (0, 0, 1.7), 62, 0.4, (1.0, 0.86, 0.68)); area("fill", (-0.7, -1.8, 1.6), (0, 0, 1.6), 24, 1.2, NEUT); area("foamf", (0.75, -0.9, 1.95), (0.10, 0, 1.75), 14, 0.5, NEUT); area("rim", (0.35, 0.55, 2.35), (0, 0, 1.78), 40, 0.35, (0.92, 0.96, 1.0))
    cam = Cam([(0.0, (0.30, -1.00, 1.84), (0.0, 0, 1.74), 45, 4.0, (0, -.08, 1.72)), (4.5, (0.10, -0.78, 1.88), (0.0, 0, 1.76), 45, 4.0, (0, -.08, 1.75))])
run(SHOT, ANIM, cam, t0, frame_set=True)
