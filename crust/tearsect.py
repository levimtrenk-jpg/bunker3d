# Clean side-view cut of the tear film, the way textbook explainers show it (BioRender "Tear Film Structure"):
# a square slab seen from the front: eye-surface cells at the bottom, mucus net, tears, a thin oil skin, air on top.
# Soft even light, matte surfaces: no shiny blobs that read as "light". Debris is big and recognisable.
# Labels are NOT rendered: positions go to OUT.labels.json and compose_inset.py draws them (swap HE/EN there).
import bpy, bmesh, math, random
from mathutils import Vector, noise
import eyemacro as E

X0, X1 = -1.6, 1.6; Y0, Y1 = 0.0, 1.0
Z = {"cells": (-0.55, 0.0), "mucus": (0.0, 0.34), "water": (0.34, 1.22), "oil": (1.22, 1.34)}

def box(name, x0, x1, y0, y1, z0, z1, m, bevel=0.0, wav=0.0, seed=0):
    bm = bmesh.new(); N = 48 if wav else 1
    top = []
    for j in range(N + 1):
        row = []
        for i in range(N + 1):
            x = x0 + (x1 - x0) * i / N; y = y0 + (y1 - y0) * j / N
            z = z1 + (wav * noise.noise(Vector((x * 1.6, y * 1.6, seed))) if wav else 0)
            row.append(bm.verts.new((x, y, z)))
        top.append(row)
    for j in range(N):
        for i in range(N): bm.faces.new((top[j][i], top[j][i + 1], top[j + 1][i + 1], top[j + 1][i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); E.link(o)
    sd = o.modifiers.new("s", 'SOLIDIFY'); sd.thickness = z1 - z0; sd.offset = -1; sd.use_rim = True
    if bevel:
        bv = o.modifiers.new("b", 'BEVEL'); bv.width = bevel; bv.segments = 3
    o.data.materials.append(m); return o

def mat(name, col, rough=0.6, trans=0.0, sss=0.0, dens=0.0, alpha=1.0, emit=0.0):
    m = E.newmat(name, col, rough); b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Transmission Weight"].default_value = trans; b.inputs["IOR"].default_value = 1.05 if trans else 1.45
    b.inputs["Specular IOR Level"].default_value = 0.15      # almost no mirror highlights
    if sss: b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Scale"].default_value = 0.05
    if alpha < 1: b.inputs["Alpha"].default_value = alpha
    if emit: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    if dens:
        va = m.node_tree.nodes.new("ShaderNodeVolumeAbsorption"); va.inputs["Color"].default_value = (*col, 1); va.inputs["Density"].default_value = dens
        m.node_tree.links.new(va.outputs[0], m.node_tree.nodes["Material Output"].inputs["Volume"])
    return m

def cells():
    """two rows of soft cobblestone cells with a dark nucleus on the cut face"""
    cm = mat("cell", (0.86, 0.55, 0.52), 0.55, sss=0.5); nm = mat("nucleus", (0.36, 0.14, 0.24), 0.6)
    rnd = random.Random(5); z0, z1 = Z["cells"]
    for row, (zc, off) in enumerate(((z1 - 0.15, 0.0), (z0 + 0.13, 0.21))):
        x = X0 - 0.2 + off
        while x < X1 + 0.2:
            w = rnd.uniform(0.36, 0.46); y = Y0
            while y < Y1:
                d = rnd.uniform(0.32, 0.42)
                o = E.blob("cell", (x + w / 2, y + d / 2, zc), (w / 2 * 1.02, d / 2 * 1.02, 0.15 if row == 0 else 0.14), cm, seed=rnd.randint(0, 999), lump=0.06, subdiv=3)
                if y == Y0:     # nucleus pushed onto the cut face
                    E.blob("nuc", (x + w / 2, Y0 - 0.02, zc + 0.01), (w * 0.17, 0.03, 0.06), nm, seed=rnd.randint(0, 999), lump=0.1, subdiv=2)
                y += d
            x += w
    # cornea stroma below (pale fibres)
    box("stroma", X0 - 0.5, X1 + 0.5, Y0, Y1, -1.6, z0 - 0.02, mat("stroma", (0.78, 0.62, 0.62), 0.7, sss=0.3))

def mucus_net(seed=3, n=70):
    """branching mucus strands rising from the cells: reads as a sticky net"""
    rnd = random.Random(seed); sm = mat("strand", (0.16, 0.50, 0.16), 0.55, sss=0.2)
    cu = bpy.data.curves.new("strands", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.010; cu.bevel_resolution = 3
    z0, z1 = Z["mucus"]
    def grow(p, d, L, depth):
        sp = cu.splines.new('POLY'); M = 9; sp.points.add(M - 1)
        for q in range(M):
            sp.points[q].co = (*p, 1); sp.points[q].radius = 1.0 - 0.6 * q / M
            d = (d + Vector((rnd.gauss(0, 0.35), rnd.gauss(0, 0.15), rnd.gauss(0, 0.2)))).normalized()
            if d.z < 0.15: d.z = 0.15; d.normalize()
            p = p + d * L / M
            p.z = min(p.z, z1 - 0.03)
        if depth < 2:
            for _ in range(2): grow(p.copy(), Vector((rnd.uniform(-1, 1), 0, 1)).normalized(), L * 0.6, depth + 1)
    for k in range(n):
        p = Vector((rnd.uniform(X0, X1), rnd.uniform(0.04, 0.45), z0 + 0.01))
        grow(p, Vector((rnd.uniform(-0.5, 0.5), 0, 1)).normalized(), rnd.uniform(0.18, 0.28), 0)
    o = bpy.data.objects.new("strands", cu); E.link(o); o.data.materials.append(sm); return o

def grain(name, loc, s, m, seed):
    return E.blob(name, loc, (s, s * 0.8, s * 0.7), m, seed=seed, lump=0.55, subdiv=3)

def skin_flake(name, loc, s, m, seed, tilt=0.3):
    """dead skin: a flat, ragged, slightly curled sheet with faint cell outlines"""
    rnd = random.Random(seed); bm = bmesh.new(); N = 22
    c = bm.verts.new((0, 0, 0)); ring = []
    for k in range(N):
        a = 2 * math.pi * k / N; r = 0.75 + 0.25 * rnd.random()
        x, y = math.cos(a) * r, math.sin(a) * r * 0.65
        ring.append(bm.verts.new((x, y, 0.22 * x * x)))
    for k in range(N): bm.faces.new((c, ring[k], ring[(k + 1) % N]))
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); E.link(o); o.location = loc; o.scale = (s, s, s)
    o.rotation_euler = (math.pi / 2 - tilt, rnd.uniform(-0.4, 0.4), rnd.uniform(-0.3, 0.3))   # face the camera
    sd = o.modifiers.new("s", 'SOLIDIFY'); sd.thickness = 0.05
    o.data.materials.append(m); return o

def skin_mat():
    m = mat("deadskin", (0.93, 0.86, 0.70), 0.7, sss=0.6); t = m.node_tree; b = t.nodes["Principled BSDF"]
    tc = t.nodes.new("ShaderNodeTexCoord"); vo = t.nodes.new("ShaderNodeTexVoronoi"); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs["Scale"].default_value = 5
    t.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    mr = t.nodes.new("ShaderNodeMapRange"); mr.inputs[2].default_value = 0.05; mr.inputs[3].default_value = 0.72; mr.inputs[4].default_value = 1.0
    t.links.new(vo.outputs["Distance"], mr.inputs[0])
    mx = t.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs["Factor"].default_value = 1.0
    mx.inputs["A"].default_value = (0.86, 0.72, 0.52, 1); t.links.new(mr.outputs[0], mx.inputs["B"]); t.links.new(mx.outputs[2], b.inputs["Base Color"])
    return m

# debris plan: (kind, x, size, seed). kind 0 dust grain, 1 dead-skin flake
DEBRIS = [(0, -1.10, 0.20, 1), (1, -0.40, 0.40, 2), (0, 0.35, 0.16, 3), (1, 1.00, 0.34, 4), (0, 1.38, 0.12, 5)]

def debris(phase):
    """phase 0: falling in the air above; 1: sinking through the tears; 2: caught in the mucus net"""
    dm = mat("dust", (0.14, 0.12, 0.11), 0.9); km = skin_mat(); out = []
    for i, (kind, x, s, sd) in enumerate(DEBRIS):
        if phase == 0: z = Z["oil"][1] + 0.22 + 0.16 * ((i * 37) % 3)
        elif phase == 1: z = Z["water"][0] + 0.30 + 0.12 * ((i * 53) % 4)
        else: z = Z["mucus"][0] + 0.17 + 0.03 * (i % 2)
        y = 0.10 if phase < 2 else 0.0
        if kind == 0: grain("dust%d" % i, (x, y, z), s, dm, sd)
        else: skin_flake("skin%d" % i, (x, y, z), s, km, sd, tilt=0.35 if phase < 2 else 0.6)
        out.append((kind, (x, y - s, z)))
    return out

def build(show=("cells", "mucus", "water", "oil"), phase=None):
    cells()
    if "mucus" in show:
        box("mucus", X0 - 0.5, X1 + 0.5, Y0, Y1, *Z["mucus"], mat("mucus", (0.60, 0.90, 0.45), 0.10, trans=0.95, dens=0.6), wav=0.015, seed=2)
        mucus_net()
    if "water" in show:
        box("water", X0 - 0.5, X1 + 0.5, Y0, Y1, *Z["water"], mat("water", (0.45, 0.74, 1.0), 0.04, trans=1.0, dens=0.9), wav=0.012, seed=3)
    if "oil" in show:
        box("oil", X0 - 0.5, X1 + 0.5, Y0, Y1, *Z["oil"], mat("oil", (1.0, 0.66, 0.08), 0.45, trans=0.2, sss=0.3), wav=0.012, seed=4)
    return debris(phase) if phase is not None else []

def lights_world(sc):
    w = sc.world; bg = w.node_tree.nodes["Background"]
    # air: pale sky-blue gradient (top lighter), so the cut reads as a diagram, not a dark void
    t = w.node_tree; tc = t.nodes.new("ShaderNodeTexCoord"); sep = t.nodes.new("ShaderNodeSeparateXYZ")
    t.links.new(tc.outputs["Window"], sep.inputs[0])
    cr = t.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.62, 0.74, 0.86, 1); cr.color_ramp.elements[1].color = (0.86, 0.92, 0.98, 1)
    t.links.new(sep.outputs["Y"], cr.inputs[0])
    lp = t.nodes.new("ShaderNodeLightPath"); mx = t.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'
    mx.inputs["A"].default_value = (0.75, 0.78, 0.82, 1)
    t.links.new(lp.outputs["Is Camera Ray"], mx.inputs["Factor"]); t.links.new(cr.outputs[0], mx.inputs["B"])
    t.links.new(mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = 0.9
    def area(name, loc, aim, power, size):
        L = bpy.data.lights.new(name, 'AREA'); L.energy = power; L.size = size
        o = bpy.data.objects.new(name, L); o.location = loc; sc.collection.objects.link(o)
        o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    area("soft_front", (-1.5, -5.0, 3.0), (0, 0.3, 0.4), 900, 6.0)     # big softbox: even light on the cut face
    area("soft_top", (0.5, 0.5, 5.0), (0, 0.5, 0.5), 500, 6.0)
