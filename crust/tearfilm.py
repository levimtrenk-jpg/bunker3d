# Magnified tear film on the eye surface: cells, mucus (with strands), watery layer, oil film. Cut face toward -Y.
import bpy, bmesh, math, random
from mathutils import Vector, noise
import eyemacro as E
RS = 5.0
def curv(x, y): return -(x * x + y * y) / (2 * RS)

def layer(name, z0, th, m, wav=0.0, sc=1.0, res=160, x0=-1.4, x1=1.4, y0=-0.6, y1=1.8, seed=0):
    bm = bmesh.new(); vs = []
    for j in range(res + 1):
        row = []
        for i in range(res + 1):
            x = x0 + (x1 - x0) * i / res; y = y0 + (y1 - y0) * j / res
            z = curv(x, y) + z0 + th + wav * noise.noise(Vector((x * sc, y * sc, seed)))
            row.append(bm.verts.new((x, y, z)))
        vs.append(row)
    for j in range(res):
        for i in range(res): bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); E.link(o)
    sd = o.modifiers.new("s", 'SOLIDIFY'); sd.thickness = th; sd.offset = -1; sd.use_rim = True; sd.use_even_offset = True
    o.data.materials.append(m); return o

def volmat(name, col, dens, ior=1.34, rough=0.0, sss=False, thin=0.0):
    m = E.newmat(name, col, rough); b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Transmission Weight"].default_value = 1.0; b.inputs["IOR"].default_value = ior
    if thin > 0:
        try: b.inputs["Thin Film Thickness"].default_value = thin; b.inputs["Thin Film IOR"].default_value = 1.47
        except Exception: pass
    if dens > 0:
        va = m.node_tree.nodes.new("ShaderNodeVolumeAbsorption"); va.inputs["Color"].default_value = (*col, 1); va.inputs["Density"].default_value = dens
        out = m.node_tree.nodes["Material Output"]; m.node_tree.links.new(va.outputs[0], out.inputs["Volume"])
    return m

def cells_mat():
    m = E.newmat("cells", (0.86, 0.62, 0.58), 0.35); b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Subsurface Weight"].default_value = 0.8; b.inputs["Subsurface Scale"].default_value = 0.08; b.inputs["Subsurface Radius"].default_value = (1, 0.5, 0.4)
    t = m.node_tree; tc = t.nodes.new("ShaderNodeTexCoord")
    vo = t.nodes.new("ShaderNodeTexVoronoi"); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs["Scale"].default_value = 13
    t.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    v2 = t.nodes.new("ShaderNodeTexVoronoi"); v2.feature = 'F1'; v2.inputs["Scale"].default_value = 13
    t.links.new(tc.outputs["Object"], v2.inputs["Vector"])
    cr = t.nodes.new("ShaderNodeMapRange"); cr.inputs[1].default_value = 0.0; cr.inputs[2].default_value = 0.06
    t.links.new(vo.outputs["Distance"], cr.inputs[0])
    mx = t.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs["A"].default_value = (0.42, 0.16, 0.15, 1); mx.inputs["B"].default_value = (0.80, 0.50, 0.44, 1)
    t.links.new(cr.outputs[0], mx.inputs["Factor"]); t.links.new(mx.outputs[2], b.inputs["Base Color"])
    # nucleus dots
    nd = t.nodes.new("ShaderNodeMapRange"); nd.inputs[1].default_value = 0.0; nd.inputs[2].default_value = 0.12; nd.inputs[3].default_value = 0.6; nd.inputs[4].default_value = 1.0
    t.links.new(v2.outputs["Distance"], nd.inputs[0])
    mm = t.nodes.new("ShaderNodeMix"); mm.data_type = 'RGBA'; mm.blend_type = 'MULTIPLY'; mm.inputs["Factor"].default_value = 1.0
    t.links.new(mx.outputs[2], mm.inputs["A"]); t.links.new(nd.outputs[0], mm.inputs["B"]); t.links.new(mm.outputs[2], b.inputs["Base Color"])
    bp = t.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6; bp.inputs["Distance"].default_value = 0.02
    t.links.new(cr.outputs[0], bp.inputs["Height"]); t.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m

def strands(z0, z1, n, m, seed=3, x0=-1.3, x1=1.3, y0=-0.55, y1=1.6):
    rnd = random.Random(seed)
    cu = bpy.data.curves.new("strands", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0035; cu.bevel_resolution = 2
    for k in range(n):
        p = Vector((rnd.uniform(x0, x1), rnd.uniform(y0, y1), 0)); d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)).normalized()
        sp = cu.splines.new('POLY'); M = 14; sp.points.add(M - 1)
        for q in range(M):
            zz = curv(p.x, p.y) + rnd.uniform(z0, z1)
            sp.points[q].co = (p.x, p.y, zz, 1); sp.points[q].radius = rnd.uniform(0.5, 1.2)
            d = (d + Vector((rnd.gauss(0, 0.5), rnd.gauss(0, 0.5), 0))).normalized(); p = p + d * 0.05
    o = bpy.data.objects.new("strands", cu); E.link(o); o.data.materials.append(m); return o

def flake(name, loc, size, m, seed):
    """dead skin flake: thin, curled, ragged"""
    rnd = random.Random(seed); bm = bmesh.new(); N = 18; R0 = 1.0
    c = bm.verts.new((0, 0, 0)); ring = []
    for k in range(N):
        a = 2 * math.pi * k / N; r = R0 * (0.6 + 0.4 * rnd.random())
        ring.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r * 0.7, 0.15 * (math.cos(a) * r) ** 2)))
    for k in range(N): bm.faces.new((c, ring[k], ring[(k + 1) % N]))
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); E.link(o); o.location = loc; o.scale = (size, size, size)
    o.rotation_euler = (rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), rnd.uniform(0, 6.28))
    sd = o.modifiers.new("s", 'SOLIDIFY'); sd.thickness = 0.04
    o.data.materials.append(m); return o

TH = {"cornea": 0.45, "mucus": 0.12, "water": 0.30, "oil": 0.08}
ZM = (0.0, 0.12); ZW = (0.12, 0.42); ZO = (0.42, 0.50)

def gel(name, col, trans, rough, sss=0.0, thin=0.0, dens=0.0):
    m = E.newmat(name, col, rough); b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Transmission Weight"].default_value = trans; b.inputs["IOR"].default_value = 1.34
    if sss: b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Scale"].default_value = 0.08
    if thin:
        try: b.inputs["Thin Film Thickness"].default_value = thin; b.inputs["Thin Film IOR"].default_value = 1.47
        except Exception: pass
    if dens:
        va = m.node_tree.nodes.new("ShaderNodeVolumeAbsorption"); va.inputs["Color"].default_value = (*col, 1); va.inputs["Density"].default_value = dens
        m.node_tree.links.new(va.outputs[0], m.node_tree.nodes["Material Output"].inputs["Volume"])
    return m

def lerp_(a, b, t): return a + (b - a) * t

def build(T=0.5, falling=True, settle=0.0, seed=1, show=("mucus", "water", "oil"), dust=True, sink=0.0):
    """layer cake on the eye: the iris shows through the clear cornea, then mucus, tears, oil; cut face toward -Y"""
    # iris under the cornea (so it reads as an eye at once)
    bpy.ops.mesh.primitive_circle_add(vertices=256, radius=0.05, fill_type='TRIFAN', location=(0, 0.45, -0.47))
    ir = bpy.context.active_object; ir.scale = (34, 34, 34); ir.data.materials.append(E.iris_mat((0.22, 0.42, 0.20)))
    bpy.ops.mesh.primitive_circle_add(vertices=128, radius=0.015, fill_type='NGON', location=(0, 0.45, -0.465))
    pu = bpy.context.active_object; pu.scale = (34, 34, 34); pu.data.materials.append(E.newmat("pupil2", (0, 0, 0), 0.4))
    cor = gel("cornea", (0.92, 0.94, 0.95), 0.95, 0.03)
    layer("cornea", -TH["cornea"], TH["cornea"], cor, wav=0.0, sc=1, seed=1)
    if "mucus" in show:
        mm = gel("mucus", (0.42, 0.78, 0.26), 0.50, 0.22, sss=0.45)
        layer("mucus", ZM[0], TH["mucus"], mm, wav=0.012, sc=4, seed=2)
        strands(ZM[0] + 0.015, ZM[1] - 0.01, 90, E.newmat("strandm", (0.85, 0.97, 0.70), 0.3), seed=seed)
    if "water" in show:
        wm = gel("water", (0.62, 0.84, 1.0), 0.95, 0.0, dens=0.35)
        layer("water", ZW[0], TH["water"], wm, wav=0.006, sc=2, seed=3)
    if "oil" in show:
        om = gel("oil", (1.0, 0.72, 0.20), 0.40, 0.06, thin=520, dens=3.0)
        layer("oil", ZO[0], TH["oil"], om, wav=0.005, sc=2.5, seed=4)
    rnd = random.Random(seed + 7); pm = E.newmat("pt", (0.9, 0.95, 1.0), 0.3)
    for k in range(90 if "water" in show else 0):
        x, y = rnd.uniform(-1.3, 1.3), rnd.uniform(-0.58, 1.6)
        E.blob("pt%d" % k, (x, y, curv(x, y) + rnd.uniform(ZW[0] + 0.03, ZW[1] - 0.03)), (0.006, 0.006, 0.006), pm, seed=k, lump=0.2, subdiv=1)
    # dust (dark grains) + dead skin flakes: falling (T) or stuck in the mucus (settle)
    dm = E.newmat("dust", (0.20, 0.18, 0.16), 0.85); sm = E.crust_mat(0.7)
    rnd = random.Random(seed + 11); placed = []
    for k in range(22 if dust else 0):
        x, y = rnd.uniform(-0.9, 0.9), rnd.uniform(-0.55, 0.9)
        if settle > 0.5: y = rnd.uniform(-0.63, -0.57); x = rnd.uniform(-0.55, 0.55)
        hz = rnd.uniform(0.25, 1.5) * (1 - T)
        zc = curv(x, y) + (ZO[1] + hz) * (1 - settle) + rnd.uniform(ZM[0] + 0.03, ZM[1] - 0.01) * settle
        if sink > 0:     # on the way down: inside the oil / tears
            zc = curv(x, y) + lerp_(ZO[1] + 0.05, ZM[1] + 0.03, sink) + rnd.uniform(-0.04, 0.04)
        big = 1.8 if settle > 0.5 else 1.0
        if k % 2 == 0: o = E.blob("dust%d" % k, (x, y, zc), (0.035 * big, 0.03 * big, 0.026 * big), dm, seed=k, lump=0.5, subdiv=2)
        else: o = flake("flake%d" % k, (x, y, zc), rnd.uniform(0.05, 0.08) * big, sm, k)
        placed.append((k % 2, (x, y, zc)))
    return ZO[1], placed

def lights_and_world():
    sc = bpy.context.scene; w = sc.world; w.node_tree.nodes["Background"].inputs[0].default_value = (0.006, 0.010, 0.025, 1)
