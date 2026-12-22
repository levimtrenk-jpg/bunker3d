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

def build(T=0.5, falling=True, settle=0.0, seed=1):
    TH = {"cells": 0.70, "mucus": 0.09, "water": 0.26, "oil": 0.05}
    z = -TH["cells"]
    layer("cells", z, TH["cells"], cells_mat(), wav=0.02, sc=3); z += TH["cells"]
    mm = volmat("mucus", (0.55, 0.80, 0.45), 1.5, 1.36, 0.25)
    layer("mucus", z, TH["mucus"], mm, wav=0.012, sc=4, seed=2); zm = z; z += TH["mucus"]
    strands(zm + 0.01 - TH["mucus"] * 0, zm + TH["mucus"] - 0.01, 60, E.newmat("strandm", (0.75, 0.88, 0.62), 0.3), seed=seed)
    wm = volmat("water", (0.55, 0.78, 1.0), 0.6, 1.333, 0.0)
    layer("water", z, TH["water"], wm, wav=0.008, sc=2, seed=3); zw = z; z += TH["water"]
    om = volmat("oil", (1.0, 0.62, 0.15), 9.0, 1.47, 0.03, thin=520)
    layer("oil", z, TH["oil"], om, wav=0.006, sc=2.5, seed=4); ztop = z + TH["oil"]
    # tiny particles in the water
    rnd = random.Random(seed + 7); pm = E.newmat("pt", (0.9, 0.95, 1.0), 0.3)
    for k in range(140):
        x, y = rnd.uniform(-1.3, 1.3), rnd.uniform(-0.58, 1.6)
        E.blob("pt%d" % k, (x, y, curv(x, y) + rnd.uniform(zw + 0.02, zw + TH["water"] - 0.02)), (0.006, 0.006, 0.006), pm, seed=k, lump=0.2, subdiv=1)
    # dust (grey rocks) + dead skin flakes: falling (T) or caught in the mucus (settle)
    dm = E.newmat("dust", (0.16, 0.15, 0.14), 0.85); sm = E.crust_mat(0.6)
    rnd = random.Random(seed + 11)
    for k in range(26):
        x, y = rnd.uniform(-1.0, 1.0), rnd.uniform(-0.4, 1.4)
        hz = rnd.uniform(0.25, 1.6) * (1 - T) + 0.0
        zc = curv(x, y) + (ztop + hz) * (1 - settle) + (zm + 0.04) * settle
        if k % 2 == 0: E.blob("dust%d" % k, (x, y, zc), (0.03, 0.025, 0.022), dm, seed=k, lump=0.5, subdiv=2)
        else: flake("flake%d" % k, (x, y, zc), rnd.uniform(0.04, 0.07), sm, k)
    return ztop

def lights_and_world():
    sc = bpy.context.scene; w = sc.world; w.node_tree.nodes["Background"].inputs[0].default_value = (0.006, 0.010, 0.025, 1)
