# Head cut in half at the eye, seen from the side (medical-model look). Eye looks toward -Y, cut plane x=0,
# camera on +X. Rotational parts (sclera, choroid, retina, cornea, iris, lens, nerve, tear film shells) are
# half lathes; lids/fat/muscles/skin are extruded side profiles. Tear film is exaggerated so it reads,
# with cells, mucus strands and debris for the close-ups. Labels are never rendered (see compose_side.py).
import bpy, bmesh, math, random
from mathutils import Vector, noise
import eyemacro as E

R = 0.12; C_Y = -0.05; RC = 0.078              # globe radius, cornea sphere centre (y) and radius
TC = {"mucus": 0.0022, "water": 0.0060, "oil": 0.0074}   # outer radius offsets of the film over the cornea
GAP = 0.004

def surface(th):
    """eye surface distance from the globe centre, direction th from the front (-Y) toward +Z"""
    u = 0.05 * math.cos(th)
    t = u + math.sqrt(max(u * u - 0.05 ** 2 + RC ** 2, 0.0))
    return max(R, t)

def sock(th, g=GAP): d = surface(th) + g; return (-d * math.cos(th), d * math.sin(th))

def lathe(name, prof, m, steps=96, smooth=True):
    """prof: closed list of (y, r>=0); spun -180 deg about Y so the half sits at x<=0, cut face at x=0"""
    bm = bmesh.new(); vs = [bm.verts.new((0.0, y, r)) for y, r in prof]
    f = bm.faces.new(vs)
    res = bmesh.ops.spin(bm, geom=[f] + vs + list(f.edges), cent=(0, 0, 0), axis=(0, 1, 0), angle=-math.pi, steps=steps, use_duplicate=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-7)
    bmesh.ops.triangulate(bm, faces=[g for g in bm.faces if len(g.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth and abs(p.normal.x) < 0.95
    o = bpy.data.objects.new(name, me); E.link(o); o.data.materials.append(m); return o

def slab(name, pts, m, x0=-0.10, x1=0.0004):
    bm = bmesh.new(); vs = [bm.verts.new((x1, y, z)) for y, z in pts]
    f = bm.faces.new(vs)
    ex = bmesh.ops.extrude_face_region(bm, geom=[f])
    nv = [g for g in ex["geom"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=nv, vec=(x0 - x1, 0, 0))
    bmesh.ops.triangulate(bm, faces=[g for g in bm.faces if len(g.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); E.link(o); o.data.materials.append(m); return o

def arc(r0, r1, a0, a1, n=60, cy=0.0):
    """band between radii r0..r1 (r may be callables of angle) around (cy, 0) from angle a0..a1, as (y, z)"""
    f0 = r0 if callable(r0) else (lambda a: r0); f1 = r1 if callable(r1) else (lambda a: r1)
    A = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
    out = [(cy - f0(a) * math.cos(a), f0(a) * math.sin(a)) for a in A]
    return out + [(cy - f1(a) * math.cos(a), f1(a) * math.sin(a)) for a in reversed(A)]

def offset(pts, d):
    out = []
    for i, p in enumerate(pts):
        a = Vector(pts[max(i - 1, 0)]); b = Vector(pts[min(i + 1, len(pts) - 1)]); t = (b - a).normalized()
        n = Vector((t.y, -t.x)); out.append((p[0] + n.x * d, p[1] + n.y * d))
    return out

# ------------------------------------------------------------------ materials
def M(name, col, rough=0.55, sss=0.0, trans=0.0, ior=1.45, spec=0.3, dens=0.0):
    m = E.newmat(name, col, rough); b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Specular IOR Level"].default_value = spec
    if sss: b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Scale"].default_value = 0.004
    if trans: b.inputs["Transmission Weight"].default_value = trans; b.inputs["IOR"].default_value = ior
    if dens:
        va = m.node_tree.nodes.new("ShaderNodeVolumeAbsorption"); va.inputs["Color"].default_value = (*col, 1); va.inputs["Density"].default_value = dens
        m.node_tree.links.new(va.outputs[0], m.node_tree.nodes["Material Output"].inputs["Volume"])
    return m

def tex_mix(m, scale, c0, c1, kind="voronoi", lo=0.0, hi=0.08):
    t = m.node_tree; b = t.nodes["Principled BSDF"]; tc = t.nodes.new("ShaderNodeTexCoord")
    if kind == "voronoi":
        tx = t.nodes.new("ShaderNodeTexVoronoi"); tx.feature = 'DISTANCE_TO_EDGE'; tx.inputs["Scale"].default_value = scale; out = tx.outputs["Distance"]
    else:
        tx = t.nodes.new("ShaderNodeTexWave"); tx.inputs["Scale"].default_value = scale; tx.inputs["Distortion"].default_value = 4; tx.wave_type = 'BANDS'; out = tx.outputs["Fac"]
    t.links.new(tc.outputs["Object"], tx.inputs["Vector"])
    mr = t.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = lo; mr.inputs[2].default_value = hi; t.links.new(out, mr.inputs[0])
    mx = t.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs["A"].default_value = (*c0, 1); mx.inputs["B"].default_value = (*c1, 1)
    t.links.new(mr.outputs[0], mx.inputs["Factor"]); t.links.new(mx.outputs[2], b.inputs["Base Color"]); return m

def cornea_mat():
    """clear stroma; the outer 0.0012 is the epithelium: pink cobblestone cells with dark nuclei (visible on the cut)"""
    m = M("cornea_cut", (0.78, 0.86, 0.93), 0.35, trans=0.35, ior=1.2, spec=0.2, sss=0.3); t = m.node_tree
    b = t.nodes["Principled BSDF"]; out = t.nodes["Material Output"]
    cells = t.nodes.new("ShaderNodeBsdfPrincipled"); cells.inputs["Roughness"].default_value = 0.5
    cells.inputs["Subsurface Weight"].default_value = 0.4; cells.inputs["Subsurface Scale"].default_value = 0.0005
    tc = t.nodes.new("ShaderNodeTexCoord")
    vo = t.nodes.new("ShaderNodeTexVoronoi"); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs["Scale"].default_value = 1400
    t.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    v2 = t.nodes.new("ShaderNodeTexVoronoi"); v2.inputs["Scale"].default_value = 1400; t.links.new(tc.outputs["Object"], v2.inputs["Vector"])
    e = t.nodes.new("ShaderNodeMapRange"); e.inputs[2].default_value = 0.06; t.links.new(vo.outputs["Distance"], e.inputs[0])
    nu = t.nodes.new("ShaderNodeMapRange"); nu.inputs[1].default_value = 0.12; nu.inputs[2].default_value = 0.2; t.links.new(v2.outputs["Distance"], nu.inputs[0])
    c1 = t.nodes.new("ShaderNodeMix"); c1.data_type = 'RGBA'; c1.inputs["A"].default_value = (0.40, 0.10, 0.14, 1); c1.inputs["B"].default_value = (0.92, 0.50, 0.50, 1)
    t.links.new(e.outputs[0], c1.inputs["Factor"])
    c2 = t.nodes.new("ShaderNodeMix"); c2.data_type = 'RGBA'; c2.inputs["A"].default_value = (0.38, 0.14, 0.26, 1)
    t.links.new(nu.outputs[0], c2.inputs["Factor"]); t.links.new(c1.outputs[2], c2.inputs["B"]); t.links.new(c2.outputs[2], cells.inputs["Base Color"])
    # band mask: distance from the cornea sphere centre
    vm = t.nodes.new("ShaderNodeVectorMath"); vm.operation = 'DISTANCE'; vm.inputs[1].default_value = (0, C_Y, 0)
    t.links.new(tc.outputs["Object"], vm.inputs[0])
    band = t.nodes.new("ShaderNodeMapRange"); band.inputs[1].default_value = RC - 0.0019; band.inputs[2].default_value = RC - 0.0017
    t.links.new(vm.outputs["Value"], band.inputs[0])
    ms = t.nodes.new("ShaderNodeMixShader"); t.links.new(band.outputs[0], ms.inputs[0])
    t.links.new(b.outputs[0], ms.inputs[1]); t.links.new(cells.outputs[0], ms.inputs[2]); t.links.new(ms.outputs[0], out.inputs["Surface"])
    return m

# ------------------------------------------------------------------ parts
def globe():
    thl = math.asin(0.0533 / R); thn = math.pi - math.asin(0.018 / R)
    def ring(r0, r1, a0, a1, n=80):
        A = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
        return [(-r1 * math.cos(a), r1 * math.sin(a)) for a in A] + [(-r0 * math.cos(a), r0 * math.sin(a)) for a in reversed(A)]
    sc = tex_mix(M("sclera_cut", (0.93, 0.91, 0.87), 0.6, sss=0.3), 300, (0.86, 0.80, 0.74), (0.95, 0.93, 0.90), "wave", 0.2, 0.8)
    lathe("sclera", ring(0.1125, R, thl, thn), sc)
    lathe("choroid", ring(0.1060, 0.1125, 0.66, thn - 0.02), M("choroid", (0.22, 0.05, 0.04), 0.6, sss=0.2))
    lathe("retina", ring(0.1032, 0.1060, 0.70, thn - 0.03), M("retina", (0.90, 0.48, 0.36), 0.5, sss=0.4))
    # cornea: outer RC, inner RC-0.0062, from the apex to the limbus
    ph1 = math.asin(0.0533 / RC); A = [ph1 * i / 60 for i in range(61)]
    prof = [(C_Y - RC * math.cos(a), RC * math.sin(a)) for a in A]
    ri = RC - 0.0062; prof += [(C_Y - ri * math.cos(a), ri * math.sin(a)) for a in reversed(A)]
    lathe("cornea", prof, cornea_mat())
    # iris (with dark pigment back), ciliary body, lens
    ir = tex_mix(M("iris_cut", (0.30, 0.38, 0.16), 0.6, sss=0.2), 500, (0.18, 0.22, 0.10), (0.40, 0.46, 0.20), "wave", 0.2, 0.9)
    lathe("iris", [(-0.0985, 0.016), (-0.0985, 0.050), (-0.0945, 0.055), (-0.0950, 0.017)], ir)
    lathe("irisback", [(-0.0950, 0.0168), (-0.0945, 0.054), (-0.0932, 0.054), (-0.0938, 0.0175)], M("pigm", (0.05, 0.03, 0.03), 0.6))
    lathe("ciliary", [(-0.0945, 0.055), (-0.0920, 0.0680), (-0.0700, 0.0870), (-0.0780, 0.0700), (-0.0900, 0.0560)], M("ciliary", (0.40, 0.10, 0.08), 0.6, sss=0.3))
    A = [math.pi * i / 60 for i in range(61)]
    lathe("lens", [(-0.082 - 0.0175 * math.cos(a), 0.042 * math.sin(a)) for a in A], M("lens", (1.0, 0.95, 0.80), 0.08, trans=0.85, ior=1.15, spec=0.3, dens=4.0))
    lathe("nerve", [(0.116, 0.0), (0.116, 0.017), (0.32, 0.020), (0.32, 0.0)], tex_mix(M("nerve", (0.93, 0.88, 0.72), 0.6, sss=0.3), 400, (0.80, 0.72, 0.55), (0.95, 0.90, 0.76), "wave", 0.2, 0.8))

def film(show):
    """tear film shells over the cornea: mucus, tears, oil (exaggerated thickness)"""
    import tearsect as TS
    mats = {"mucus": TS.mat("mucus_s", (0.60, 0.90, 0.45), 0.10, trans=0.9, dens=40.0),
            "water": TS.mat("water_s", (0.45, 0.74, 1.0), 0.04, trans=1.0, dens=30.0),
            "oil": TS.mat("oil_s", (1.0, 0.50, 0.02), 0.40, trans=0.15, sss=0.2)}
    r0 = RC; ph = 0.66; A = [ph * i / 80 for i in range(81)]
    for nm in ("mucus", "water", "oil"):
        r1 = RC + TC[nm]
        if nm in show:
            prof = [(C_Y - r1 * math.cos(a), r1 * math.sin(a)) for a in A] + [(C_Y - r0 * math.cos(a), r0 * math.sin(a)) for a in reversed(A)]
            lathe("film_" + nm, prof, mats[nm], steps=128)
        r0 = r1

def strands(seed=3, n=220, span=0.30):
    rnd = random.Random(seed); sm = M("strand_s", (0.16, 0.50, 0.16), 0.55, sss=0.2)
    cu = bpy.data.curves.new("strands", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.000055; cu.bevel_resolution = 2
    top = RC + TC["mucus"] - 0.00015
    def P(a, r, x): return Vector((x, C_Y - r * math.cos(a), r * math.sin(a)))
    def grow(a, r, x, da, L, depth):
        sp = cu.splines.new('POLY'); K = 8; sp.points.add(K - 1)
        for q in range(K):
            sp.points[q].co = (*P(a, r, x), 1); sp.points[q].radius = 1.0 - 0.5 * q / K
            r = min(top, r + L / K * rnd.uniform(0.5, 1.0)); a += da + rnd.gauss(0, 0.0015); x += rnd.gauss(0, 0.00008)
        if depth < 2:
            for s in (-1, 1): grow(a, r, x, s * 0.004, L * 0.6, depth + 1)
    for k in range(n):
        grow(rnd.uniform(-span, span), RC, rnd.uniform(-0.0012, -0.0001), rnd.uniform(-0.002, 0.002), rnd.uniform(0.0012, 0.0019), 0)
    o = bpy.data.objects.new("strands", cu); E.link(o); o.data.materials.append(sm); return o

def head(seed=2):
    thu = math.atan2(0.0455, 0.1185); thl = -math.atan2(0.040, 0.1195)
    su, sl = sock(thu), sock(thl)
    fu = [(su[0] - 0.021, su[1] + 0.004), (-0.146, 0.062), (-0.149, 0.080), (-0.147, 0.096), (-0.153, 0.110), (-0.165, 0.128), (-0.172, 0.152), (-0.169, 0.19), (-0.163, 0.23), (-0.160, 0.27)]
    fl = [(sl[0] - 0.020, sl[1] - 0.003), (-0.144, -0.055), (-0.146, -0.071), (-0.142, -0.087), (-0.146, -0.108), (-0.154, -0.145), (-0.158, -0.20), (-0.156, -0.27)]
    thb = math.pi - math.asin(0.022 / (R + GAP))
    sock_u = [sock(thb + (thu - thb) * i / 90) for i in range(91)][:-1]
    sock_l = [sock(-thb + (thl + thb) * i / 90) for i in range(91)][:-1]
    fat = tex_mix(M("fat", (0.95, 0.62, 0.12), 0.5, sss=0.4), 160, (0.72, 0.38, 0.06), (0.96, 0.68, 0.16), "voronoi", 0.0, 0.07)
    skin = E.skin_mat("skin_side", (0.50, 0.30, 0.20))
    fu_in, fl_in = offset(fu, 0.006), offset(fl, -0.006)
    slab("fat_u", [su] + fu_in + [(0.26, 0.27), (0.26, 0.022)] + sock_u, fat)
    slab("fat_l", [sl] + fl_in + [(0.26, -0.27), (0.26, -0.022)] + sock_l, fat)
    slab("skin_u", fu + list(reversed(offset(fu, 0.0072))), skin, x1=0.0006)
    slab("skin_l", fl + list(reversed(offset(fl, -0.0072))), skin, x1=0.0006)
    orb = tex_mix(M("orbic", (0.55, 0.12, 0.09), 0.5, sss=0.3), 900, (0.42, 0.07, 0.05), (0.66, 0.17, 0.12), "wave", 0.2, 0.8)
    slab("orb_u", offset(fu[:6], 0.0068) + list(reversed(offset(fu[:6], 0.0135))), orb, x0=-0.02, x1=0.0006)
    slab("orb_l", offset(fl[:5], -0.0068) + list(reversed(offset(fl[:5], -0.0130))), orb, x0=-0.02, x1=0.0006)
    # lid lining (pink conjunctiva), tarsal plates (dense white), eye muscles (red, fibrous)
    conj = M("conj", (0.86, 0.46, 0.44), 0.35, sss=0.4)
    slab("conj_u", arc(lambda a: surface(a) + GAP, lambda a: surface(a) + GAP + 0.0028, thu, 1.15), conj, x0=-0.02, x1=0.0006)
    slab("conj_l", arc(lambda a: surface(a) + GAP, lambda a: surface(a) + GAP + 0.0028, thl, -1.10), conj, x0=-0.02, x1=0.0006)
    tars = M("tarsus", (0.92, 0.88, 0.80), 0.5, sss=0.3)
    slab("tars_u", arc(lambda a: surface(a) + GAP + 0.0034, lambda a: surface(a) + GAP + 0.0095, thu + 0.03, 0.78), tars, x0=-0.02, x1=0.0006)
    slab("tars_l", arc(lambda a: surface(a) + GAP + 0.0034, lambda a: surface(a) + GAP + 0.0080, thl - 0.03, -0.60), tars, x0=-0.02, x1=0.0006)
    mus = tex_mix(M("muscle", (0.55, 0.10, 0.08), 0.5, sss=0.3), 900, (0.40, 0.06, 0.05), (0.66, 0.16, 0.12), "wave", 0.2, 0.8)
    slab("rect_u", arc(R + GAP + 0.003, R + GAP + 0.017, 1.25, 2.65), mus, x0=-0.02, x1=0.0006)
    slab("rect_l", arc(R + GAP + 0.003, R + GAP + 0.017, -1.25, -2.65), mus, x0=-0.02, x1=0.0006)
    slab("levator", arc(R + GAP + 0.020, R + GAP + 0.026, 0.95, 2.4), mus, x0=-0.02, x1=0.0006)
    # lashes
    hm = E.hair_mat("lash_s"); rnd = random.Random(seed)
    for side, base, d0, L in (("u", fu[0], (-1.0, 0.35), 0.050), ("l", fl[0], (-1.0, -0.45), 0.030)):
        cu = bpy.data.curves.new("lash" + side, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0006; cu.bevel_resolution = 2
        for k in range(16):
            sp = cu.splines.new('BEZIER'); sp.bezier_points.add(1)
            x = rnd.uniform(-0.03, 0.002); y0, z0 = base[0] + rnd.uniform(0.001, 0.007), base[1] + rnd.uniform(-0.002, 0.002) * (1 if side == "u" else -1)
            l = L * rnd.uniform(0.75, 1.1); dx, dz = d0
            p0 = Vector((x, y0, z0)); p1 = p0 + Vector((0, dx * l, dz * l + (0.022 if side == "u" else -0.010) * l / L))
            b0, b1 = sp.bezier_points
            b0.co = p0; b0.handle_left = p0; b0.handle_right = p0 + Vector((0, dx * l * 0.5, dz * l * 0.2))
            b1.co = p1; b1.handle_left = p1 - Vector((0, dx * l * 0.3, 0.012 * (1 if side == "u" else -1))); b1.handle_right = p1
            b0.radius = 1.0; b1.radius = 0.25
        o = bpy.data.objects.new("lashes" + side, cu); E.link(o); o.data.materials.append(hm)

def debris(phase, a_list=(-0.055, -0.020, 0.012, 0.045, 0.075)):
    """phase 0 in the air in front of the film, 1 inside the tears, 2 caught in the mucus"""
    import tearsect as TS
    dm = TS.mat("dust_s", (0.045, 0.040, 0.036), 0.9); km = TS.skin_mat(); km.node_tree.nodes["Mix"].inputs["A"].default_value = (0.80, 0.60, 0.36, 1); out = []
    for i, a in enumerate(a_list):
        kind = i % 2; s = (0.0010 if kind == 0 else 0.0018) * (1.0 + 0.2 * ((i * 7) % 3))
        if phase == 0: r = RC + TC["oil"] + 0.0004 + 0.0006 * ((i * 37) % 3)
        elif phase == 1: r = RC + TC["mucus"] + 0.0012 + 0.0009 * ((i * 53) % 3)
        else: r = RC + 0.0011 + 0.0004 * (i % 2)
        p = Vector((0.00025, C_Y - r * math.cos(a), r * math.sin(a)))
        if kind == 0: E.blob("dust%d" % i, p, (s, s * 0.8, s * 0.75), dm, seed=i + 1, lump=0.55, subdiv=3)
        else:
            o = TS.skin_flake("skin%d" % i, p, s, km, i + 2, tilt=0.3); o.rotation_euler = (0.2, math.pi / 2 - 0.25, a + 0.3)
            o.modifiers["s"].thickness = 0.06
        out.append((kind, p))
    return out

def build(show=("mucus", "water", "oil"), phase=None, close=False):
    globe(); head(); film(show)
    if "mucus" in show: strands()
    return debris(phase) if phase is not None else []

def lights_world(sc):
    w = sc.world; t = w.node_tree; bg = t.nodes["Background"]
    tc = t.nodes.new("ShaderNodeTexCoord"); sep = t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(tc.outputs["Window"], sep.inputs[0])
    cr = t.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.010, 0.016, 0.030, 1); cr.color_ramp.elements[1].color = (0.06, 0.09, 0.14, 1)
    t.links.new(sep.outputs["Y"], cr.inputs[0])
    lp = t.nodes.new("ShaderNodeLightPath"); mx = t.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs["A"].default_value = (0.06, 0.065, 0.075, 1)
    t.links.new(lp.outputs["Is Camera Ray"], mx.inputs["Factor"]); t.links.new(cr.outputs[0], mx.inputs["B"]); t.links.new(mx.outputs[2], bg.inputs[0])
    def area(name, loc, aim, power, size, col=(1, 1, 1)):
        L = bpy.data.lights.new(name, 'AREA'); L.energy = power; L.size = size; L.color = col
        o = bpy.data.objects.new(name, L); o.location = loc; sc.collection.objects.link(o)
        o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    area("key", (0.9, -0.7, 0.8), (0, -0.05, 0), 45, 1.2, (1.0, 0.95, 0.88))
    area("fill", (1.1, 0.6, -0.3), (0, 0, 0), 14, 1.5, (0.75, 0.85, 1.0))
    area("rim", (-0.6, -0.8, 0.5), (0, -0.1, 0), 22, 0.8, (0.8, 0.9, 1.0))
