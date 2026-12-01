import bpy, bmesh, math, random, sys, os
from mathutils import Vector, Matrix, Euler

random.seed(7)
HERE = os.path.dirname(os.path.abspath(__file__))
MODE = sys.argv[1]
OUT = sys.argv[2]
RES = int(sys.argv[3]) if len(sys.argv) > 3 else 25
SMP = int(sys.argv[4]) if len(sys.argv) > 4 else 24

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene


# ---------------------------------------------------------------- helpers
def new_mat(name, col=(0.5, 0.5, 0.5), rough=0.5, metal=0.0, **kw):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    for k, v in kw.items():
        k = k.replace("_", " ")
        if k in b.inputs:
            if isinstance(v, tuple):
                b.inputs[k].default_value = (*v, 1) if len(v) == 3 else v
            else:
                b.inputs[k].default_value = v
    return m


def nodes_of(m):
    return m.node_tree.nodes, m.node_tree.links


def obj_from_bm(name, bm, mat=None, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    S.collection.objects.link(o)
    if mat:
        o.data.materials.append(mat)
    return o


def box(name, size, loc, mat, bevel=0.0, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    o = obj_from_bm(name, bm, mat, smooth=False)
    o.location = loc
    o.rotation_euler = rot
    if bevel > 0:
        bv = o.modifiers.new("bv", 'BEVEL')
        bv.width = bevel
        bv.segments = 3
        bv.limit_method = 'ANGLE'
        for p in o.data.polygons:
            p.use_smooth = True
    return o


def cyl(name, p1, p2, r, mat, seg=20):
    p1 = Vector(p1)
    p2 = Vector(p2)
    d = p2 - p1
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=d.length)
    o = obj_from_bm(name, bm, mat)
    o.location = (p1 + p2) / 2
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    return o


def torus(name, loc, R, r, mat, rot=(0, 0, 0), maj=96, mnr=20):
    bm = bmesh.new()
    verts = []
    for i in range(maj):
        a = 2 * math.pi * i / maj
        for j in range(mnr):
            b = 2 * math.pi * j / mnr
            x = (R + r * math.cos(b)) * math.cos(a)
            y = (R + r * math.cos(b)) * math.sin(a)
            z = r * math.sin(b)
            verts.append(bm.verts.new((x, y, z)))
    for i in range(maj):
        for j in range(mnr):
            a = verts[i * mnr + j]
            b = verts[i * mnr + (j + 1) % mnr]
            c = verts[((i + 1) % maj) * mnr + (j + 1) % mnr]
            d = verts[((i + 1) % maj) * mnr + j]
            bm.faces.new((a, b, c, d))
    o = obj_from_bm(name, bm, mat)
    o.location = loc
    o.rotation_euler = rot
    return o


def uvsphere(name, loc, r, mat, scale=(1, 1, 1), seg=24, rings=16):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    o = obj_from_bm(name, bm, mat)
    o.location = loc
    o.scale = scale
    return o


def add_bump_noise(m, scale=200, strength=0.1, stretch=(1, 1, 1), detail=8, link_to="Normal", coord="Object"):
    n, l = nodes_of(m)
    b = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = stretch
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    bm_ = n.new("ShaderNodeBump")
    bm_.inputs["Strength"].default_value = strength
    l.new(tc.outputs[coord], mp.inputs["Vector"])
    l.new(mp.outputs["Vector"], nz.inputs["Vector"])
    l.new(nz.outputs["Fac"], bm_.inputs["Height"])
    l.new(bm_.outputs["Normal"], b.inputs["Normal"])
    return nz


# ---------------------------------------------------------------- materials
def mat_wood_floor():
    m = new_mat("floor", (0.55, 0.35, 0.16), 0.38, Coat_Weight=0.35, Coat_Roughness=0.12)
    n, l = nodes_of(m)
    b = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1, 1, 1)
    br = n.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.offset_frequency = 2
    br.squash = 1.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = 1.25
    br.inputs["Row Height"].default_value = 0.075
    br.inputs["Mortar Size"].default_value = 0.004
    br.inputs["Mortar Smooth"].default_value = 0.1
    br.inputs["Bias"].default_value = 0
    br.inputs["Color1"].default_value = (0.56, 0.33, 0.11, 1)
    br.inputs["Color2"].default_value = (0.42, 0.24, 0.08, 1)
    br.inputs["Mortar"].default_value = (0.03, 0.02, 0.01, 1)
    # grain: wave texture stretched along planks (x)
    mp2 = n.new("ShaderNodeMapping")
    mp2.inputs["Scale"].default_value = (0.7, 55, 55)
    wv = n.new("ShaderNodeTexWave")
    wv.wave_type = 'BANDS'
    wv.bands_direction = 'Y'
    wv.inputs["Scale"].default_value = 3.0
    wv.inputs["Distortion"].default_value = 9
    wv.inputs["Detail"].default_value = 6
    wv.inputs["Detail Scale"].default_value = 1.5
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 7
    nz.inputs["Detail"].default_value = 3
    mix = n.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs["Factor"].default_value = 0.55
    gram = n.new("ShaderNodeValToRGB")
    gram.color_ramp.elements[0].color = (0.55, 0.5, 0.45, 1)
    gram.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1)
    mix2 = n.new("ShaderNodeMix")
    mix2.data_type = 'RGBA'
    mix2.blend_type = 'MULTIPLY'
    mix2.inputs["Factor"].default_value = 0.5
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    l.new(mp.outputs["Vector"], br.inputs["Vector"])
    l.new(tc.outputs["Object"], mp2.inputs["Vector"])
    l.new(mp2.outputs["Vector"], wv.inputs["Vector"])
    l.new(wv.outputs["Fac"], gram.inputs["Fac"])
    l.new(br.outputs["Color"], mix.inputs["A"])
    l.new(gram.outputs["Color"], mix.inputs["B"])
    l.new(tc.outputs["Object"], nz.inputs["Vector"])
    l.new(mix.outputs["Result"], mix2.inputs["A"])
    l.new(nz.outputs["Color"], mix2.inputs["B"])
    l.new(mix2.outputs["Result"], b.inputs["Base Color"])
    bmp = n.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.35
    bmp.inputs["Distance"].default_value = 0.002
    h = n.new("ShaderNodeMath")
    h.operation = 'MULTIPLY'
    l.new(wv.outputs["Fac"], h.inputs[0])
    h.inputs[1].default_value = 0.6
    h2 = n.new("ShaderNodeMath")
    h2.operation = 'ADD'
    l.new(h.outputs[0], h2.inputs[0])
    l.new(br.outputs["Fac"], h2.inputs[1])
    l.new(h2.outputs[0], bmp.inputs["Height"])
    l.new(bmp.outputs["Normal"], b.inputs["Normal"])
    # rougher in grain gaps
    return m



def mat_concrete():
    m = new_mat("concrete", (0.33, 0.32, 0.30), 0.34, Coat_Weight=0.25, Coat_Roughness=0.25)
    n, l = nodes_of(m)
    b = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord")
    nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.9; nz.inputs["Detail"].default_value = 8
    nz2 = n.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 14; nz2.inputs["Detail"].default_value = 10
    rp = n.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].color = (0.17, 0.165, 0.16, 1); rp.color_ramp.elements[1].color = (0.46, 0.44, 0.41, 1)
    mx = n.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs["Factor"].default_value = 0.45
    br = n.new("ShaderNodeTexBrick"); br.offset = 0.0; br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = 1.8; br.inputs["Row Height"].default_value = 1.8
    br.inputs["Mortar Size"].default_value = 0.003; br.inputs["Mortar Smooth"].default_value = 0.0
    br.inputs["Color1"].default_value = (1, 1, 1, 1); br.inputs["Color2"].default_value = (1, 1, 1, 1); br.inputs["Mortar"].default_value = (0.02, 0.02, 0.02, 1)
    mx2 = n.new("ShaderNodeMix"); mx2.data_type = 'RGBA'; mx2.blend_type = 'MULTIPLY'; mx2.inputs["Factor"].default_value = 1.0
    l.new(tc.outputs["Object"], nz.inputs["Vector"]); l.new(tc.outputs["Object"], nz2.inputs["Vector"]); l.new(tc.outputs["Object"], br.inputs["Vector"])
    l.new(nz.outputs["Fac"], rp.inputs["Fac"])
    l.new(rp.outputs["Color"], mx.inputs["A"]); l.new(nz2.outputs["Color"], mx.inputs["B"])
    l.new(mx.outputs["Result"], mx2.inputs["A"]); l.new(br.outputs["Color"], mx2.inputs["B"])
    l.new(mx2.outputs["Result"], b.inputs["Base Color"])
    bm_ = n.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value = 0.5; bm_.inputs["Distance"].default_value = 0.003
    hh = n.new("ShaderNodeMath"); hh.operation = 'ADD'
    l.new(nz2.outputs["Fac"], hh.inputs[0]); l.new(br.outputs["Fac"], hh.inputs[1])
    l.new(hh.outputs[0], bm_.inputs["Height"]); l.new(bm_.outputs["Normal"], b.inputs["Normal"])
    # glossier where the noise is low (worn / polished patches)
    mr = n.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.3; mr.inputs["From Max"].default_value = 0.7
    mr.inputs["To Min"].default_value = 0.2; mr.inputs["To Max"].default_value = 0.65
    l.new(nz.outputs["Fac"], mr.inputs["Value"]); l.new(mr.outputs["Result"], b.inputs["Roughness"])
    return m

def mat_paint_wall_UNUSED(col=(0.22, 0.42, 0.44)):
    m = new_mat("wall", col, 0.82, Sheen_Weight=0.1)
    add_bump_noise(m, scale=900, strength=0.12, detail=6)
    n, l = nodes_of(m)
    b = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord")
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.4
    nz.inputs["Detail"].default_value = 4
    mx = n.new("ShaderNodeMix")
    mx.data_type = 'RGBA'
    mx.blend_type = 'MULTIPLY'
    mx.inputs["Factor"].default_value = 0.22
    mx.inputs["A"].default_value = (*col, 1)
    l.new(tc.outputs["Object"], nz.inputs["Vector"])
    l.new(nz.outputs["Color"], mx.inputs["B"])
    l.new(mx.outputs["Result"], b.inputs["Base Color"])
    return m


def mat_paint_wall(col=(0.80, 0.72, 0.58)):
    m = new_mat("wall", col, 0.88, Sheen_Weight=0.1)
    n, l = nodes_of(m)
    b = n["Principled BSDF"]
    geo = n.new("ShaderNodeNewGeometry")
    sep = n.new("ShaderNodeSeparateXYZ")
    mr = n.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 1.02; mr.inputs["From Max"].default_value = 1.04
    mr.inputs["To Min"].default_value = 0.0; mr.inputs["To Max"].default_value = 1.0
    ramp = n.new("ShaderNodeMix"); ramp.data_type = 'RGBA'
    ramp.inputs["A"].default_value = (0.09, 0.20, 0.14, 1); ramp.inputs["B"].default_value = (*col, 1)
    nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 6
    mx = n.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs["Factor"].default_value = 0.3
    # trowel marks: plaster bump
    nb = n.new("ShaderNodeTexNoise"); nb.inputs["Scale"].default_value = 38; nb.inputs["Detail"].default_value = 9; nb.inputs["Distortion"].default_value = 0.4
    bm_ = n.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value = 0.55; bm_.inputs["Distance"].default_value = 0.004
    l.new(geo.outputs["Position"], sep.inputs["Vector"]); l.new(sep.outputs["Z"], mr.inputs["Value"])
    l.new(mr.outputs["Result"], ramp.inputs["Factor"])
    l.new(geo.outputs["Position"], nz.inputs["Vector"]); l.new(geo.outputs["Position"], nb.inputs["Vector"])
    l.new(ramp.outputs["Result"], mx.inputs["A"]); l.new(nz.outputs["Color"], mx.inputs["B"])
    l.new(mx.outputs["Result"], b.inputs["Base Color"])
    l.new(nb.outputs["Fac"], bm_.inputs["Height"]); l.new(bm_.outputs["Normal"], b.inputs["Normal"])
    return m


def mat_cardboard(light=False):
    c = (0.62, 0.45, 0.26) if not light else (0.70, 0.54, 0.34)
    m = new_mat("cardboard" + ("L" if light else ""), c, 0.88, Sheen_Weight=0.15)
    n, l = nodes_of(m)
    b = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord")
    # fibres: noise stretched in one axis
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1, 40, 1)
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 160
    nz.inputs["Detail"].default_value = 12
    nz.inputs["Roughness"].default_value = 0.7
    # mottling
    nz2 = n.new("ShaderNodeTexNoise")
    nz2.inputs["Scale"].default_value = 6
    nz2.inputs["Detail"].default_value = 5
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.40, 0.27, 0.14, 1)
    ramp.color_ramp.elements[1].color = (0.80, 0.62, 0.38, 1)
    mix = n.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.blend_type = 'MIX'
    mix.inputs["Factor"].default_value = 0.8
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    l.new(mp.outputs["Vector"], nz.inputs["Vector"])
    l.new(tc.outputs["Object"], nz2.inputs["Vector"])
    l.new(nz2.outputs["Fac"], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], mix.inputs["A"])
    mix.inputs["B"].default_value = (*c, 1)
    mix.inputs["Factor"].default_value = 0.65
    l.new(mix.outputs["Result"], b.inputs["Base Color"])
    bm_ = n.new("ShaderNodeBump")
    bm_.inputs["Strength"].default_value = 0.45
    bm_.inputs["Distance"].default_value = 0.0015
    l.new(nz.outputs["Fac"], bm_.inputs["Height"])
    l.new(bm_.outputs["Normal"], b.inputs["Normal"])
    return m


def mat_tape():
    m = new_mat("tape", (0.72, 0.52, 0.26), 0.12, Coat_Weight=0.6, Coat_Roughness=0.08, Specular_IOR_Level=0.7)
    add_bump_noise(m, scale=90, strength=0.08, stretch=(1, 3, 1), detail=3)
    return m


# ---------------------------------------------------------------- room
def build_room(win=True):
    wall = mat_teal()
    trim = new_mat("trim", (0.9, 0.9, 0.88), 0.35, Coat_Weight=0.2)
    add_bump_noise(trim, scale=700, strength=0.05)
    floor = mat_wood_floor()
    # floor (big plane)
    box("floor", (10, 8.5, 0.02), (0, -0.5, -0.01), floor)
    # walls: back (+y), front (-y behind camera), left (-x) with window, right (+x)
    box("wall_back", (10, 0.12, 3.2), (0, 2.2, 1.6), wall)
    box("wall_front", (10, 0.12, 3.2), (0, -4.56, 1.6), wall)
    box("wall_right", (0.12, 8.5, 3.2), (4.94, -0.5, 1.6), wall)
    box("ceiling", (10, 8.5, 0.1), (0, -0.5, 3.2), new_mat("ceil", (0.9, 0.9, 0.9), 0.9))
    # left wall with window opening: pieces around opening y in [-1.6,1.4], z in [0.75,2.35]
    x = -4.94
    box("lw_a", (0.12, 8.5, 0.75), (x, -0.5, 0.375), wall)
    box("lw_b", (0.12, 8.5, 0.85), (x, -0.5, 2.775), wall)
    cy0, cy1, cz0, cz1 = -2.6, 0.9, 0.75, 2.35
    box("lw_c", (0.12, cy0 - (-4.5), 1.6), (x, (cy0 - 4.5) / 2, 1.55), wall)
    box("lw_d", (0.12, 3.0 - cy1, 1.6), (x, (cy1 + 3.0) / 2, 1.55), wall)
    # window frame + mullions + glass
    frame = new_mat("wframe", (0.025, 0.027, 0.03), 0.38, 0.7)
    t = 0.06
    box("wf_b", (0.14, cy1 - cy0 + 0.1, 0.09), (x, (cy0 + cy1) / 2, cz0 + 0.02), frame, 0.004)
    box("wf_t", (0.14, cy1 - cy0 + 0.1, 0.07), (x, (cy0 + cy1) / 2, cz1 - 0.02), frame, 0.004)
    box("wf_l", (0.14, 0.07, cz1 - cz0), (x, cy0 + 0.02, (cz0 + cz1) / 2), frame, 0.004)
    box("wf_r", (0.14, 0.07, cz1 - cz0), (x, cy1 - 0.02, (cz0 + cz1) / 2), frame, 0.004)
    for k in (1, 2, 3, 4, 5):
        box(f"wm_v{k}", (0.1, 0.03, cz1 - cz0), (x, cy0 + (cy1 - cy0) * k / 6, (cz0 + cz1) / 2), frame, 0.002)
    for k in (1, 2):
        box(f"wm_h{k}", (0.1, cy1 - cy0, 0.03), (x, (cy0 + cy1) / 2, cz0 + (cz1 - cz0) * k / 3), frame, 0.002)
    glass = new_mat("wglass", (0.9, 0.95, 1.0), 0.02, Transmission_Weight=1.0, IOR=1.45)
    gl = box("wglass", (0.01, cy1 - cy0, cz1 - cz0), (x - 0.01, (cy0 + cy1) / 2, (cz0 + cz1) / 2), glass)
    gl.visible_shadow = False
    # sill
    box("sill", (0.32, cy1 - cy0 + 0.4, 0.05), (x + 0.16, (cy0 + cy1) / 2, cz0 - 0.03), trim, 0.006)
    # baseboards
    for nm, size, loc in (
        ("bb_back", (10, 0.03, 0.14), (0, 2.125, 0.07)),
        ("bb_right", (0.03, 8.5, 0.14), (4.875, -0.5, 0.07)),
        ("bb_left", (0.03, 8.5, 0.14), (-4.875, -0.5, 0.07)),
    ):
        box(nm, size, loc, trim, 0.004)


def build_plant_and_frame():
    pot = new_mat("pot", (0.86, 0.84, 0.79), 0.35, Coat_Weight=0.4)
    add_bump_noise(pot, scale=140, strength=0.35, detail=10)
    # terracotta pot
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=0.14, radius2=0.21, depth=0.36)
    p = obj_from_bm("pot", bm, pot)
    p.location = (-0.95, 1.80, 0.18)
    rim = torus("potrim", (-0.95, 1.80, 0.37), 0.215, 0.025, pot, maj=40, mnr=10)
    soil = new_mat("soil", (0.08, 0.05, 0.03), 0.95)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.2, radius2=0.2, depth=0.02)
    obj_from_bm("soil", bm, soil).location = (-0.95, 1.80, 0.36)
    leaf = new_mat("leaf", (0.07, 0.28, 0.07), 0.45, Subsurface_Weight=0.25, Sheen_Weight=0.3)
    n, l = nodes_of(leaf)
    b = n["Principled BSDF"]
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 5
    rp = n.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].color = (0.04, 0.2, 0.05, 1)
    rp.color_ramp.elements[1].color = (0.16, 0.42, 0.10, 1)
    tcc = n.new("ShaderNodeTexCoord")
    l.new(tcc.outputs["Object"], nz.inputs["Vector"])
    l.new(nz.outputs["Fac"], rp.inputs["Fac"])
    l.new(rp.outputs["Color"], b.inputs["Base Color"])
    # leaves: flattened ellipsoids on arching stems
    stem = new_mat("stem", (0.15, 0.25, 0.08), 0.6)
    for i in range(34):
        a = random.uniform(0, 2 * math.pi)
        h = random.uniform(0.4, 1.15)
        rad = random.uniform(0.04, 0.5) * (h)
        base = Vector((-0.95, 1.80, 0.38))
        tip = Vector((-0.95 + rad * math.cos(a), 1.80 + rad * math.sin(a), 0.38 + h))
        mid = (base + tip) / 2 + Vector((0, 0, 0.0))
        cyl(f"st{i}", base, tip, 0.006, stem, 6)
        lf = uvsphere(f"lf{i}", tip, 0.1, leaf, scale=(1.0, 0.45, 0.012) if False else (0.16, 0.5, 0.01), seg=16, rings=8)
        lf.scale = (random.uniform(0.9, 1.5), random.uniform(2.4, 3.6), 0.12)
        lf.scale = (lf.scale[0] * 0.55, lf.scale[1] * 0.55, 0.1)
        lf.rotation_euler = (random.uniform(-0.6, 0.6), random.uniform(-0.5, 0.5), a + math.pi / 2)
    # picture frame on back wall
    fr = new_mat("pframe", (0.03, 0.03, 0.03), 0.4, 0.2)
    box("pf", (0.34, 0.03, 0.44), (0.18, 2.12, 0.95), fr, 0.01)
    art = new_mat("art", (0.8, 0.5, 0.3), 0.7)
    nn, ll = nodes_of(art)
    bb = nn["Principled BSDF"]
    gr = nn.new("ShaderNodeTexGradient")
    tcx = nn.new("ShaderNodeTexCoord")
    rmp = nn.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].color = (0.85, 0.82, 0.74, 1)
    rmp.color_ramp.elements[1].color = (0.45, 0.30, 0.55, 1)
    ll.new(tcx.outputs["Generated"], gr.inputs["Vector"])
    ll.new(gr.outputs["Fac"], rmp.inputs["Fac"])
    ll.new(rmp.outputs["Color"], bb.inputs["Base Color"])
    box("art", (0.26, 0.005, 0.36), (0.18, 2.095, 0.95), art)
    # shelf-less: a rug under the scene for texture/depth
    rug = new_mat("rug", (0.55, 0.12, 0.10), 0.95, Sheen_Weight=0.8)
    add_bump_noise(rug, scale=220, strength=0.6, stretch=(1, 1, 1), detail=2)
    n, l = nodes_of(rug)
    wv = n.new("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value = 14
    wv.inputs["Distortion"].default_value = 1.5
    tcq = n.new("ShaderNodeTexCoord")
    rr = n.new("ShaderNodeValToRGB")
    rr.color_ramp.elements[0].color = (0.45, 0.07, 0.07, 1)
    rr.color_ramp.elements[1].color = (0.78, 0.55, 0.30, 1)
    l.new(tcq.outputs["Object"], wv.inputs["Vector"])
    l.new(wv.outputs["Fac"], rr.inputs["Fac"])
    l.new(rr.outputs["Color"], n["Principled BSDF"].inputs["Base Color"])


# ---------------------------------------------------------------- bike
def build_bike(origin=(0, 0, 0), scale=1.0, rotz=0.0, red=(0.80, 0.40, 0.012), tag=""):
    ox, oy, oz = origin
    parts = []
    paint = new_mat("bpaint" + tag, red, 0.3, Coat_Weight=0.7, Coat_Roughness=0.06, Specular_IOR_Level=0.5)
    add_bump_noise(paint, scale=300, strength=0.01, detail=2)
    chrome = new_mat("chrome" + tag, (0.85, 0.85, 0.88), 0.12, 1.0)
    steel = new_mat("steel" + tag, (0.5, 0.5, 0.55), 0.32, 1.0)
    rubber = new_mat("rubber" + tag, (0.012, 0.012, 0.012), 0.9)
    add_bump_noise(rubber, scale=320, strength=0.35, stretch=(1, 1, 8), detail=3)
    leather = new_mat("leather" + tag, (0.30, 0.15, 0.07), 0.5, Coat_Weight=0.3)
    add_bump_noise(leather, scale=60, strength=0.5, detail=6)
    grip = new_mat("grip" + tag, (0.05, 0.05, 0.05), 0.9)
    add_bump_noise(grip, scale=500, strength=0.4, stretch=(1, 1, 5))

    def P(x, y, z):
        return Vector((x, y, z))

    # side view: bike length along X, y = lateral. all coordinates in bike space
    R = 0.34
    rear = P(-0.5, 0, R)
    front = P(0.5, 0, R)
    bb = P(-0.03, 0, 0.28)
    st = P(-0.22, 0, 0.80)
    ht = P(0.36, 0, 0.80)
    hb = P(0.43, 0, 0.66)
    tubes = []
    # frame tubes
    tubes.append((bb, st, 0.017))
    tubes.append((st, ht, 0.016))
    tubes.append((bb, hb, 0.019))
    tubes.append((ht, hb, 0.022))
    for s in (-1, 1):
        tubes.append((bb + P(0, 0.055 * s, 0), rear + P(0, 0.055 * s, 0), 0.0105))
        tubes.append((st + P(0, 0.0, 0), rear + P(0, 0.055 * s, 0), 0.0095))
        tubes.append((hb, front + P(0, 0.055 * s, 0), 0.012))
    # seatpost + saddle
    tubes.append((st, st + P(-0.03, 0, 0.12), 0.0125))
    # stem and bars
    tubes.append((ht, ht + P(-0.015, 0, 0.12), 0.013))
    for s in (-1, 1):
        tubes.append((ht + P(-0.015, 0, 0.12), ht + P(-0.015, 0.215 * s, 0.12), 0.0105))
    for a, b, r in tubes:
        o = cyl("tube", a, b, r, paint if r > 0.0105 or True else paint, 16)
        parts.append(o)
    # joints: little spheres to hide gaps
    for pnt, rr in ((bb, 0.026), (st, 0.02), (ht, 0.026), (hb, 0.028)):
        parts.append(uvsphere("jt", pnt, rr, paint, seg=20, rings=12))
    # grips
    for s in (-1, 1):
        parts.append(cyl("grip", ht + P(-0.015, 0.2 * s, 0.12), ht + P(-0.015, 0.285 * s, 0.12), 0.0165, grip, 14))
    # saddle
    sad = uvsphere("saddle", st + P(-0.05, 0, 0.135), 0.1, leather, scale=(1.25, 0.62, 0.26), seg=28, rings=14)
    parts.append(sad)
    # wheels
    for ax in (rear, front):
        parts.append(torus("tire", ax, R - 0.02, 0.022, rubber, rot=(math.pi / 2, 0, 0), maj=96, mnr=18))
        parts.append(torus("rim", ax, R - 0.052, 0.009, chrome, rot=(math.pi / 2, 0, 0), maj=96, mnr=12))
        parts.append(cyl("hub", ax + P(0, -0.034, 0), ax + P(0, 0.034, 0), 0.015, chrome, 18))
        for s in (-1, 1):
            parts.append(cyl("hubfl", ax + P(0, 0.03 * s, 0), ax + P(0, 0.036 * s, 0), 0.027, chrome, 18))
        nsp = 32
        for i in range(nsp):
            a = 2 * math.pi * i / nsp
            side = 0.03 if i % 2 == 0 else -0.03
            tip = ax + P((R - 0.058) * math.cos(a), 0, (R - 0.058) * math.sin(a))
            hub = ax + P(0.01 * math.cos(a), side, 0.01 * math.sin(a))
            parts.append(cyl("spoke", hub, tip, 0.0012, steel, 5))
    # drive train: chainring, cranks, pedals, chain
    ring = torus("ring", bb + P(0, 0.052, 0), 0.085, 0.004, steel, rot=(math.pi / 2, 0, 0), maj=64, mnr=8)
    parts.append(ring)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=0.085, radius2=0.085, depth=0.002)
    disc = obj_from_bm("disc", bm, new_mat("ringdark"+tag,(0.08,0.08,0.09),0.35,0.9))
    disc.location = bb + P(0, 0.052, 0)
    disc.rotation_euler = (math.pi / 2, 0, 0)
    parts.append(disc)
    cr = 0.17
    ca = math.radians(-40)
    for s, ang in ((1, ca), (-1, ca + math.pi)):
        end = bb + P(cr * math.cos(ang), 0.07 * s, cr * math.sin(ang))
        parts.append(cyl("crank", bb + P(0, 0.07 * s, 0), end, 0.009, steel, 10))
        parts.append(box("pedal", (0.1, 0.05, 0.016), end + P(0, 0.035 * s, 0), steel, 0.003))
    # rear cog + chain
    top = bb + P(0, 0.052, 0.085)
    tr = rear + P(0, 0.052, 0.024)
    bot = bb + P(0, 0.052, -0.085)
    br = rear + P(0, 0.052, -0.024)
    chain = new_mat("chain" + tag, (0.12, 0.12, 0.12), 0.4, 0.9)
    parts.append(cyl("chain", top, tr, 0.004, chain, 6))
    parts.append(cyl("chain", bot, br, 0.004, chain, 6))
    parts.append(torus("cog", rear + P(0, 0.052, 0), 0.026, 0.006, chain, rot=(math.pi / 2, 0, 0), maj=24, mnr=6))
    # mudguard-free reflector (red) and a bell for detail
    bell = uvsphere("bell", ht + P(-0.015, -0.07, 0.14), 0.024, chrome, scale=(1, 1, 0.7), seg=20, rings=10)
    parts.append(bell)
    # parent to empty
    em = bpy.data.objects.new("bike" + tag, None)
    S.collection.objects.link(em)
    for o in parts:
        o.parent = em
    em.location = origin
    em.rotation_euler = (0, 0, rotz)
    em.scale = (scale, scale, scale)
    return em


# ---------------------------------------------------------------- cardboard box
def build_box(loc=(0.7, 0.2, 0), size=(0.62, 0.6, 0.5), closed=True, open_face=None, pinhole=True, stamp=True, tag="", tape=True):
    """size x,y,z. pinhole in -Y wall. open_face: '+x' / '-y' etc removes that wall"""
    card = mat_cardboard()
    cardL = mat_cardboard(True)
    sx, sy, sz = size
    t = 0.006
    x, y, z0 = loc
    zc = z0 + sz / 2
    objs = []
    # bottom
    objs.append(box("bx_bot" + tag, (sx, sy, t), (x, y, z0 + t / 2), cardL, 0.0015))
    walls = {
        "-y": ((sx, t, sz), (x, y - sy / 2 + t / 2, zc)),
        "+y": ((sx, t, sz), (x, y + sy / 2 - t / 2, zc)),
        "-x": ((t, sy - 2 * t, sz), (x - sx / 2 + t / 2, y, zc)),
        "+x": ((t, sy - 2 * t, sz), (x + sx / 2 - t / 2, y, zc)),
    }
    for k, (sz_, lc) in walls.items():
        if open_face == k:
            continue
        o = box("bx_w" + k + tag, sz_, lc, card, 0.0012)
        objs.append(o)
        if k == "-y" and pinhole:
            hole = cyl("hole" + tag, (x, y - sy / 2 - 0.02, zc + 0.02), (x, y - sy / 2 + 0.05, zc + 0.02), 0.0055, card, 24)
            hole.rotation_mode = 'QUATERNION'
            bpy.context.view_layer.objects.active = o
            md = o.modifiers.new("hole", 'BOOLEAN')
            md.object = hole
            md.operation = 'DIFFERENCE'
            md.solver = 'EXACT'
            hole.hide_render = True
            hole.hide_viewport = True
    if closed:
        # two flaps meeting in the middle with a gap, slightly sagging
        fl = 0.5 * sx
        gap = 0.004
        for s in (-1, 1):
            f = box("flap" + tag, (fl - gap, sy - 0.008, t), (x + s * (fl / 2 + gap / 2) - s * 0.0, y, z0 + sz + t / 2), card, 0.0012)
            f.rotation_euler = (0, math.radians(-1.2 * s), 0)
            objs.append(f)
        if tape:
            tp = mat_tape()
            tw = 0.048
            tape_top = box("tape" + tag, (tw, sy * 0.99, 0.0012), (x, y, z0 + sz + t + 0.0007), tp, 0.0003)
            objs.append(tape_top)
            tape_f = box("tape_f" + tag, (tw, 0.0012, 0.12), (x, y - sy / 2 - 0.0007, z0 + sz - 0.056), tp, 0.0003)
            objs.append(tape_f)
    # label / stamps on the +x and -y faces (rendered via text objects)
    if stamp:
        ink = new_mat("ink" + tag, (0.05, 0.05, 0.05), 0.8)
        lab = new_mat("label" + tag, (0.93, 0.92, 0.87), 0.85)
        add_bump_noise(lab, scale=300, strength=0.05)
        # shipping label on the -y face, lower left
        if not (open_face == "-y"):
            objs.append(box("label" + tag, (0.16, 0.0008, 0.11), (x + 0.18, y - sy / 2 - 0.0005, z0 + 0.12), lab))
            for i, txt in enumerate(("PAPER GOODS", "NO. 2   QTY 1", "|| ||| | |||| || |||")):
                cu = bpy.data.curves.new("txt", 'FONT')
                cu.body = txt
                cu.size = 0.014 if i < 2 else 0.011
                cu.extrude = 0.0002
                to = bpy.data.objects.new("t", cu)
                S.collection.objects.link(to)
                to.data.materials.append(ink)
                to.location = (x + 0.115, y - sy / 2 - 0.0012, z0 + 0.15 - i * 0.026)
                to.rotation_euler = (math.pi / 2, 0, 0)
                objs.append(to)
            cu = bpy.data.curves.new("txt2", 'FONT')
            cu.body = "THIS SIDE UP"
            cu.size = 0.032
            cu.extrude = 0.0003
            to = bpy.data.objects.new("t2", cu)
            S.collection.objects.link(to)
            to.data.materials.append(ink)
            to.location = (x - 0.27, y - sy / 2 - 0.0013, z0 + 0.34)
            to.rotation_euler = (math.pi / 2, 0, 0)
            objs.append(to)
    return objs, (x, y, z0, sx, sy, sz)


# ---------------------------------------------------------------- lighting / camera / render
def sky_world(strength=1.0, sun_elev=38, sun_rot=95, turb=2.2):
    w = bpy.data.worlds.new("w")
    S.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    sk = nt.nodes.new("ShaderNodeTexSky")
    sk.sky_type = 'MULTIPLE_SCATTERING'
    sk.sun_elevation = math.radians(sun_elev)
    sk.sun_rotation = math.radians(sun_rot)
    sk.sun_disc = False
    sk.sun_intensity = 0.0
    nt.links.new(sk.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    return sk


def add_sun(elev=38, rot=85, energy=4.5, color=(1.0, 0.92, 0.8), angle=0.6):
    ld = bpy.data.lights.new("sun", 'SUN')
    ld.energy = energy
    ld.color = color
    ld.angle = math.radians(angle)
    o = bpy.data.objects.new("sun", ld)
    S.collection.objects.link(o)
    # direction pointing from +x? we want sun coming through left window (-x) heading +x and down
    o.rotation_euler = Euler((math.radians(90 - elev), 0, math.radians(rot)), 'XYZ')
    return o


MV = {'s1':((0.8,0.9,0.0),(0,0,0.06)),'s2':((-0.14,0.09,0.0),(0.06,0.0,0.0)),'s3':((-0.3,0.55,-0.3),(0,0,0)),'s4':((-0.03,0.13,-0.025),(0,0,0))}
def add_camera(pos, look, lens=32, fstop=None, focus=None, roll=0.0):
    import os
    T=float(os.environ.get('TT','0'))
    cams=os.environ.get('CAMS')
    if cams:
        P0,P1,L0,L1=[tuple(float(v) for v in q.split(',')) for q in cams.split('|')]
        u=T
        pos=tuple(a+(b-a)*u for a,b in zip(P0,P1)); look=tuple(a+(b-a)*u for a,b in zip(L0,L1))
    elif T:
        t=T*T*(3-2*T)
        mp,ml=MV[MODE]
        pos=tuple(p+t*d for p,d in zip(pos,mp)); look=tuple(p+t*d for p,d in zip(look,ml))
        if focus: focus=max(0.05,focus-t*(sum(d*d for d in mp)**.5)*0.9)
    cd = bpy.data.cameras.new("cam")
    cd.lens = lens
    cd.sensor_fit = 'HORIZONTAL'
    cd.sensor_width = 36
    if fstop:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop
        cd.dof.focus_distance = focus if focus else (Vector(pos) - Vector(look)).length
    o = bpy.data.objects.new("cam", cd)
    S.collection.objects.link(o)
    o.location = pos
    d = Vector(look) - Vector(pos)
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = d.to_track_quat('-Z', 'Y')
    S.camera = o
    return o


def setup_render(w=1620, h=2880):
    S.render.engine = 'CYCLES'
    S.cycles.device = 'CPU'
    S.cycles.samples = SMP
    S.cycles.use_denoising = True
    S.cycles.max_bounces = 7
    S.cycles.diffuse_bounces = 3
    S.cycles.glossy_bounces = 4
    S.cycles.transmission_bounces = 6
    S.cycles.volume_bounces = 1
    S.cycles.caustics_reflective = False
    S.cycles.caustics_refractive = False
    S.cycles.sample_clamp_indirect = 8
    S.cycles.sample_clamp_direct = 0
    S.render.resolution_x = w
    S.render.resolution_y = h
    S.render.resolution_percentage = RES
    S.view_settings.view_transform = 'AgX'
    S.view_settings.look = 'AgX - Medium High Contrast'
    S.view_settings.exposure = -0.15
    S.render.image_settings.file_format = 'PNG'
    S.render.image_settings.color_depth = '8'
    S.render.threads_mode = 'AUTO'


def dust_volume(center, size, density=0.02, aniso=0.55):
    m = bpy.data.materials.new("dustvol")
    m.use_nodes = True
    n = m.node_tree.nodes
    l = m.node_tree.links
    for x in list(n):
        n.remove(x)
    out = n.new("ShaderNodeOutputMaterial")
    pv = n.new("ShaderNodeVolumeScatter")
    pv.inputs["Density"].default_value = density
    pv.inputs["Anisotropy"].default_value = aniso
    l.new(pv.outputs[0], out.inputs["Volume"])
    o = box("dust", size, center, m)
    o.display_type = 'WIRE'
    return o


# =================================================================== MODES
if MODE == "tex":
    # render bike side-view (ortho) to make the projected image for the cardboard screen
    setup_render(1600, 1000)
    S.render.film_transparent = True
    S.view_settings.look = 'None'
    bike = build_bike((0, 0, 0))
    add_sun(elev=55, rot=0, energy=2.2)
    # sun from the front, slightly above
    sk = sky_world(0.35)
    cd = bpy.data.cameras.new("c")
    cd.type = 'ORTHO'
    cd.ortho_scale = 1.7
    co = bpy.data.objects.new("c", cd)
    S.collection.objects.link(co)
    co.location = (0.0, -4, 0.45)
    co.rotation_euler = (math.pi / 2, 0, 0)
    S.camera = co
    S.render.resolution_percentage = 100
    S.render.filepath = OUT
    bpy.ops.render.render(write_still=True)
    sys.exit(0)

# common lighting & room

# ---------------------------------------------------------------- shots

def build_workshop():
    oak = new_mat("oak", (0.50, 0.33, 0.17), 0.45, Coat_Weight=0.2)
    add_bump_noise(oak, scale=140, strength=0.12, stretch=(1, 14, 1), detail=8)
    dark = new_mat("legs", (0.07, 0.07, 0.075), 0.45, 0.8)
    cx, cy = 1.8, 2.5
    box("bench_top", (2.4, 0.72, 0.06), (cx, cy, 0.9), oak, 0.004)
    for sx_ in (-1, 1):
        for sy_ in (-1, 1):
            box("bench_leg", (0.07, 0.07, 0.87), (cx + sx_ * 1.12, cy + sy_ * 0.3, 0.435), dark, 0.002)
    box("bench_shelf", (2.3, 0.62, 0.03), (cx, cy, 0.26), oak, 0.003)
    # pegboard with holes
    pb = new_mat("pegb", (0.46, 0.35, 0.22), 0.8)
    add_bump_noise(pb, scale=420, strength=0.2, detail=4)
    box("pegboard", (2.5, 0.02, 1.1), (cx, 2.98, 1.72), pb)
    bm = bmesh.new()
    for i in range(62):
        for j in range(27):
            r = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.0045, radius2=0.0045, depth=0.004)
            bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, 'X'), verts=r["verts"])
            bmesh.ops.translate(bm, vec=(cx - 1.2 + i * 0.04, 2.965, 1.2 + j * 0.04), verts=r["verts"])
    obj_from_bm("pegholes", bm, new_mat("holes", (0.02, 0.015, 0.01), 0.9), smooth=False)
    steel = new_mat("wrench", (0.62, 0.64, 0.68), 0.25, 1.0)
    red = new_mat("hndl", (0.75, 0.10, 0.05), 0.55)
    # hanging tools (side view): wrenches + a hammer
    for k, xo in enumerate((-0.9, -0.55, -0.2)):
        L = 0.3 - 0.03 * k
        box("wr", (0.022, 0.006, L), (cx + xo, 2.955, 1.78), steel, 0.002)
        h = cyl("wrh", (cx + xo, 2.953, 1.78 + L / 2), (cx + xo, 2.953, 1.78 + L / 2 + 0.004), 0.022, steel, 20)
    box("hm_handle", (0.03, 0.02, 0.32), (cx + 0.35, 2.955, 1.7), red, 0.004)
    box("hm_head", (0.12, 0.03, 0.04), (cx + 0.35, 2.955, 1.89), steel, 0.004)
    # bench items: mug, books, tape roll, small plant cutting jar
    cer = new_mat("mug", (0.92, 0.90, 0.84), 0.2, Coat_Weight=0.6)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=0.04, radius2=0.044, depth=0.09)
    mg = obj_from_bm("mug", bm, cer)
    mg.location = (cx - 0.5, cy - 0.1, 0.93 + 0.045)
    torus("mugh", (cx - 0.5 + 0.043, cy - 0.1, 0.975), 0.02, 0.005, cer, rot=(math.pi / 2, 0, 0), maj=24, mnr=8)
    covers = ((0.55, 0.12, 0.10), (0.10, 0.28, 0.38), (0.82, 0.72, 0.30))
    for k, c_ in enumerate(covers):
        bk = box("book", (0.21 - 0.01 * k, 0.15, 0.03), (cx + 0.55, cy + 0.05, 0.93 + 0.015 + 0.03 * k), new_mat("bk%d" % k, c_, 0.6), 0.002)
        bk.rotation_euler = (0, 0, math.radians(8 * (k - 1)))
        box("pages", (0.2 - 0.01 * k, 0.135, 0.022), (cx + 0.555, cy + 0.045, 0.93 + 0.015 + 0.03 * k), new_mat("pg", (0.92, 0.9, 0.82), 0.9), 0.001).rotation_euler = (0, 0, math.radians(8 * (k - 1)))
    torus("tape", (cx - 0.15, cy + 0.05, 0.945), 0.032, 0.014, new_mat("tpe", (0.75, 0.55, 0.28), 0.12, Coat_Weight=0.5), maj=36, mnr=12)
    # stool next to the bench
    wood = new_mat("stool", (0.35, 0.22, 0.12), 0.55)
    add_bump_noise(wood, scale=100, strength=0.2, stretch=(1, 1, 12))
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=36, radius1=0.17, radius2=0.17, depth=0.04)
    st_ = obj_from_bm("stool", bm, wood)
    st_.location = (cx - 1.0, 1.7, 0.5)
    for a_ in range(3):
        an = a_ * 2 * math.pi / 3
        cyl("sl", (cx - 1.0 + 0.11 * math.cos(an), 1.7 + 0.11 * math.sin(an), 0.5), (cx - 1.0 + 0.2 * math.cos(an), 1.7 + 0.2 * math.sin(an), 0.0), 0.016, wood, 12)

BX, BY = -1.2, 0.5          # box centre (x,y)
BSZ = (0.62, 0.6, 0.5)
BIKE = (-0.9, -2.1, 0.0)

# ======================================================================
# cam4: one warm room, one hero box that transforms in place (matches the reference film)
# env: SH shot name, T local 0..1, G global seconds, FRAME index, P json extras
# ======================================================================
import json
from PIL import Image, ImageFilter, ImageDraw, ImageFont
import numpy as np

SH = os.environ.get("SH", MODE)
T = float(os.environ.get("T", "0"))
G = float(os.environ.get("G", "0"))
FR = int(os.environ.get("FRAME", "0"))
PX = json.loads(os.environ.get("P", "{}"))
ease = lambda u: u * u * (3 - 2 * u)
clamp = lambda v, a=0.0, b=1.0: max(a, min(b, v))
lerp = lambda a, b, u: a + (b - a) * u
lerpv = lambda a, b, u: tuple(p + (q - p) * u for p, q in zip(a, b))
TMPD = os.path.join(HERE, "tmp"); os.makedirs(TMPD, exist_ok=True)


def mat_teal():
    m = new_mat("wall", (0.055, 0.25, 0.285), 0.9, Sheen_Weight=0.1)
    add_bump_noise(m, scale=60, strength=0.18, detail=8)
    return m


BC = (0.0, 1.0)                      # box centre x,y
EX, EY, EZ = 0.50, 0.50, 0.40        # world extents (hole wall at +x, open face at -y, image on the +y wall)
BS = (EY, EX, EZ)                    # build_box frame (rotated 90 deg afterwards)
TW = 0.006
XW = BC[0] + EX / 2                  # outer face of the hole wall
HOLE = Vector((XW, BC[1], 0.22))
YIN = BC[1] + EY / 2 - TW            # inner face of the image wall
BK = (1.80, 1.0, 0.0)                # bike origin (side view, length along y)
SCR_Y = YIN - 0.009
IMG_W, IMG_H = 0.38, 0.28
IMG_C = (BC[0], 0.17)
BIKE_ROT = math.pi / 2


def R(p):
    d = Vector(p) - Vector((BC[0], BC[1], 0)); return Vector((BC[0] - d.y, BC[1] + d.x, d.z))


def finalize_wall():
    em2 = bpy.data.objects.new("imgwall", None); S.collection.objects.link(em2); em2.location = (BC[0], BC[1], 0.0); bpy.context.view_layer.update()
    inv = em2.matrix_world.inverted()
    for o in list(bpy.data.objects):
        if o.parent is None and o.name.startswith(("screen", "plate", "spool", "hub", "strip", "pcb", "pin", "sens")):
            o.parent = em2; o.matrix_parent_inverse = inv
    em2.rotation_euler = (0, 0, math.pi / 2)


def bike_pt(lx, lz):
    return Vector((BK[0], BK[1] + lx, BK[2] + lz))


def screen_pt(lx, lz):
    return Vector((IMG_C[0] - lx / 1.7 * IMG_W * 0.9, SCR_Y, IMG_C[1] - (lz - 0.45) / 1.0625 * IMG_H * 0.9))


def lights_and_room():
    sky_world(0.34, 30, 95)
    add_sun(21, -88, 12.0, (1.0, 0.80, 0.58))
    build_room()
    build_plant_and_frame()
    rug = new_mat("rug", (0.30, 0.20, 0.18), 0.95); add_bump_noise(rug, scale=900, strength=0.15)
    box("rug", (1.1, 0.80, 0.008), (0.05, 1.0, 0.004), rug, 0.003)
    rug2 = new_mat("rug2", (0.16, 0.36, 0.40), 0.95)
    for k, (cc, ww, dd, hh) in enumerate((((0.75, 0.18, 0.14), 0.24, 0.17, 0.035), ((0.18, 0.30, 0.45), 0.22, 0.16, 0.03), ((0.85, 0.65, 0.12), 0.21, 0.15, 0.028))):
        bk = new_mat("book%d" % k, cc, 0.55); z0 = 0.0 + sum(h for h in (0.035, 0.03, 0.028)[:k]) + hh / 2
        o = box("book", (ww, dd, hh), (-0.62 + 0.01 * k, 1.62, z0), bk, 0.002); o.rotation_euler = (0, 0, math.radians(8 * k - 6))
    ld = bpy.data.lights.new("fill", 'AREA'); ld.shape = 'RECTANGLE'; ld.size = 3.4; ld.size_y = 1.6; ld.energy = 300; ld.color = (0.80, 0.88, 1.0)
    fo = bpy.data.objects.new("fill", ld); S.collection.objects.link(fo); fo.location = (-4.7, -0.85, 1.55); fo.rotation_euler = (0, math.radians(-90), 0)
    k = bpy.data.lights.new("key", 'AREA'); k.shape = 'RECTANGLE'; k.size = 1.2; k.size_y = 1.2; k.energy = 90; k.color = (1.0, 0.92, 0.82)
    ko = bpy.data.objects.new("key", k); S.collection.objects.link(ko); ko.location = (1.6, -1.2, 1.4)
    ko.rotation_mode = 'QUATERNION'; ko.rotation_quaternion = (Vector((0, 0.9, 0.2)) - Vector((1.6, -1.2, 1.4))).to_track_quat('-Z', 'Y')


def cam(p0, p1, l0, l1, lens=30, fstop=3.2, f0=None, f1=None, u=None):
    u = T if u is None else u
    pos = lerpv(p0, p1, u); look = lerpv(l0, l1, u)
    d = (Vector(pos) - Vector(look)).length
    foc = lerp(f0, f1, u) if f0 is not None else d
    add_camera(pos, look, lens=lens, fstop=fstop, focus=foc)


def bike_png(blur, mode="color", rot180=True):
    src = Image.open(os.path.join(HERE, "bike_tex.png")).convert("RGBA")
    bgc = Image.new("RGBA", src.size, (150, 170, 195, 255)); bgc.alpha_composite(src)
    bgc = bgc.convert("RGB")
    if blur > 0: bgc = bgc.filter(ImageFilter.GaussianBlur(blur))
    a = np.asarray(bgc).astype(np.float32) / 255.0
    if mode == "sepia":
        g = a.mean(axis=2, keepdims=True); g = np.clip((g - 0.5) * 1.5 + 0.55, 0, 1)
        a = np.concatenate([g * 1.05, g * 0.9, g * 0.7], axis=2)
    hh, ww = a.shape[:2]
    yy, xx = np.mgrid[0:hh, 0:ww]
    r2 = ((xx - ww / 2) / (ww / 2)) ** 2 + ((yy - hh / 2) / (hh / 2)) ** 2
    a = np.clip(a * np.clip(1.0 - 0.28 * r2, 0.4, 1.0)[..., None], 0, 1)
    im = Image.fromarray((a * 255).astype(np.uint8))
    if rot180: im = im.rotate(180)
    p = os.path.join(TMPD, "img_%d.png" % FR); im.save(p); return p


def emissive_plane(name, png, size, loc, strength=1.8, alpha=1.0, rot=(0, 0, 0), transparent=True):
    img = bpy.data.images.load(png)
    sm = bpy.data.materials.new(name); sm.use_nodes = True
    nn, ll = nodes_of(sm)
    for k_ in list(nn): nn.remove(k_)
    out_ = nn.new("ShaderNodeOutputMaterial"); ti = nn.new("ShaderNodeTexImage"); ti.image = img
    em_ = nn.new("ShaderNodeEmission"); em_.inputs["Strength"].default_value = strength
    tr_ = nn.new("ShaderNodeBsdfTransparent"); ad_ = nn.new("ShaderNodeAddShader")
    ll.new(ti.outputs["Color"], em_.inputs["Color"])
    if transparent:
        ll.new(tr_.outputs[0], ad_.inputs[0]); ll.new(em_.outputs[0], ad_.inputs[1]); ll.new(ad_.outputs[0], out_.inputs["Surface"])
    else:
        ll.new(em_.outputs[0], out_.inputs["Surface"])
    bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    w, h = size
    vs = [bm.verts.new(v) for v in ((-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2))]
    f = bm.faces.new(vs)
    for lp, uvv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uv].uv = uvv
    o = obj_from_bm(name, bm, sm, smooth=False)
    o.location = loc; o.rotation_euler = rot
    return o


def light_cone(alpha=0.10):
    m = bpy.data.materials.new("cone"); m.use_nodes = True
    nn, ll = nodes_of(m)
    for k_ in list(nn): nn.remove(k_)
    out_ = nn.new("ShaderNodeOutputMaterial"); em = nn.new("ShaderNodeEmission"); tr = nn.new("ShaderNodeBsdfTransparent"); mx = nn.new("ShaderNodeMixShader")
    em.inputs["Color"].default_value = (1.0, 0.93, 0.78, 1); em.inputs["Strength"].default_value = 2.0
    mx.inputs["Fac"].default_value = alpha
    ll.new(tr.outputs[0], mx.inputs[1]); ll.new(em.outputs[0], mx.inputs[2]); ll.new(mx.outputs[0], out_.inputs["Surface"])
    bm = bmesh.new()
    h = bm.verts.new(HOLE - Vector((0.004, 0, 0)))
    cx, cz = IMG_C
    cs = [bm.verts.new(R(Vector((cx + sx * IMG_W / 2, SCR_Y, cz + sz * IMG_H / 2)))) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4): bm.faces.new((h, cs[i], cs[(i + 1) % 4]))
    o = obj_from_bm("cone", bm, m, smooth=False); o.visible_shadow = False


def rays(thick=0.0007, outside=True, inside=True):
    beam = new_mat("beam", (1, 0.95, 0.8), 1.0, Emission_Color=(1.0, 0.93, 0.75), Emission_Strength=7.0)
    for (lx, lz) in [(-0.2, 0.95), (0.55, 0.0), (-0.84, 0.34), (0.84, 0.34)]:
        P0 = bike_pt(lx, lz)
        if outside: cyl("beam1", P0, HOLE, thick, beam, 6)
        if inside: cyl("beam2", HOLE, R(screen_pt(lx, lz)), thick, beam, 6)


def make_box(open_=False, hole=True, lens=0.0, stamp=True, scale=1.0, tape=True):
    sz = tuple(v * scale for v in BS)
    objs, info = build_box((BC[0], BC[1], 0.0), sz, closed=not open_, open_face=("-x" if open_ else None), stamp=stamp and scale == 1.0, pinhole=False, tape=tape)
    em = bpy.data.objects.new("boxroot", None); S.collection.objects.link(em); em.location = (BC[0], BC[1], 0.0); bpy.context.view_layer.update()
    for o in objs:
        o.parent = em; o.matrix_parent_inverse = em.matrix_world.inverted()
    for o in bpy.data.objects:
        if o.name.startswith("hole") and o.parent is None and o.type == 'MESH':
            o.parent = em; o.matrix_parent_inverse = em.matrix_world.inverted()
    em.rotation_euler = (0, 0, math.pi / 2)
    if hole:
        blk = new_mat("holeblk", (0.01, 0.008, 0.006), 0.5)
        cyl("holedisc", (BC[0] + EX / 2 * scale - 0.003, BC[1], 0.22 * scale), (BC[0] + EX / 2 * scale + 0.0009, BC[1], 0.22 * scale), 0.0065 * scale, blk, 16)
    if lens > 0:
        brass = new_mat("brass", (0.78, 0.55, 0.22), 0.28, 1.0)
        add_bump_noise(brass, scale=300, strength=0.03)
        dk = new_mat("lensdark", (0.02, 0.02, 0.025), 0.4, 0.5)
        xw = BC[0] + EX / 2 * scale
        zc = 0.22 * scale if scale != 1 else 0.22
        torus("lring", (xw + 0.004 * scale, BC[1], zc), 0.058 * lens * scale, 0.011 * lens * scale, brass, rot=(0, math.pi / 2, 0), maj=64, mnr=16)
        cyl("lbarrel", (xw + 0.002 * scale, BC[1], zc), (xw + 0.016 * scale, BC[1], zc), 0.052 * lens * scale, dk, 48)
        gl = new_mat("lglass", (0.85, 0.95, 1.0), 0.02, 0.0, Transmission_Weight=1.0, IOR=1.5, Specular_IOR_Level=0.9)
        cyl("lglass", (xw + 0.0155 * scale, BC[1], zc), (xw + 0.0175 * scale, BC[1], zc), 0.049 * lens * scale, gl, 48)
    return objs, info


def annulus(name, loc, r_out, r_in, mat, seg=48, thick=0.004):
    bm = bmesh.new()
    vo = [bm.verts.new((r_out * math.cos(2 * math.pi * i / seg), 0, r_out * math.sin(2 * math.pi * i / seg))) for i in range(seg)]
    vi = [bm.verts.new((r_in * math.cos(2 * math.pi * i / seg), 0, r_in * math.sin(2 * math.pi * i / seg))) for i in range(seg)]
    for i in range(seg): bm.faces.new((vo[i], vo[(i + 1) % seg], vi[(i + 1) % seg], vi[i]))
    o = obj_from_bm(name, bm, mat, smooth=True)
    md = o.modifiers.new("s", 'SOLIDIFY'); md.thickness = thick
    o.location = loc
    return o


def strip_png():
    PITCH, NF, H = 300, 6, 200
    im = Image.new("RGBA", (PITCH * NF, H), (22, 14, 10, 255)); d = ImageDraw.Draw(im)
    src = Image.open(os.path.join(HERE, "bike_tex.png")).convert("RGBA")
    sky = Image.new("RGBA", src.size, (150, 170, 195, 255)); sky.alpha_composite(src); sky = sky.convert("RGB")
    for k in range(NF):
        x0, x1 = k * PITCH + 20, k * PITCH + PITCH - 20
        im.paste(sky.resize((x1 - x0, H - 70)), (x0, 35))
    for k in range(NF * 3):
        for yc in (15, H - 15):
            x0 = k * (PITCH // 3) + 28
            d.rounded_rectangle((x0, yc - 7, x0 + 34, yc + 7), radius=4, fill=(235, 230, 215, 255))
    p = os.path.join(TMPD, "strip.png"); im.save(p); return p


def grid_png(p, tint, cells, size, fn):
    cw, ch = cells
    W, H = size
    base = Image.open(os.path.join(HERE, "bike_tex.png")).convert("RGBA")
    sky = Image.new("RGBA", base.size, (150, 170, 195, 255)); sky.alpha_composite(base)
    g = np.asarray(sky.convert("L").resize((cw, ch), Image.LANCZOS)).astype(np.float32) / 255.0
    rng = np.random.default_rng(3)
    g = np.clip(g + rng.normal(0, 0.05, g.shape), 0, 1)
    img = Image.new("RGB", (W, H), (10, 10, 12)); d = ImageDraw.Draw(img)
    cwp, chp = W / cw, H / ch
    fnt = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(min(cwp, chp) * 0.38)) if os.path.exists("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf") else ImageFont.load_default()
    mult = {"R": (1.0, 0.22, 0.2), "G": (0.25, 0.95, 0.3), "B": (0.25, 0.4, 1.0)}
    for j in range(ch):
        for i in range(cw):
            v = g[j, i] * p
            x0, y0 = i * cwp + cwp * 0.07, j * chp + chp * 0.07; x1, y1 = (i + 1) * cwp - cwp * 0.07, (j + 1) * chp - chp * 0.07
            k = "R" if (i % 2 == 0 and j % 2 == 0) else ("B" if (i % 2 == 1 and j % 2 == 1) else "G")
            m = mult[k]
            gray = 0.07 + 0.85 * v
            col = [gray * (1 - tint) + gray * m[c] * 1.5 * tint for c in range(3)]
            col = tuple(int(255 * clamp(c)) for c in col)
            d.rectangle((x0, y0, x1, y1), fill=col)
            num = str(int(255 * v))
            tc = (240, 240, 240) if gray < 0.5 else (25, 25, 25)
            d.text(((x0 + x1) / 2, (y0 + y1) / 2), num, font=fnt, fill=tc, anchor="mm")
    pth = os.path.join(TMPD, fn % FR); img.save(pth); return pth


def textured_plane(name, png, size, loc, rot, strength=0.9):
    img = bpy.data.images.load(png)
    m = new_mat(name, (0.5, 0.5, 0.5), 0.35)
    n, l = nodes_of(m)
    b = n["Principled BSDF"]
    ti = n.new("ShaderNodeTexImage"); ti.image = img
    l.new(ti.outputs["Color"], b.inputs["Base Color"]); l.new(ti.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = strength
    bm = bmesh.new(); uv = bm.loops.layers.uv.new(); w, h = size
    vs = [bm.verts.new(v) for v in ((-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2))]
    f = bm.faces.new(vs)
    for lp, uvv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uv].uv = uvv
    o = obj_from_bm(name, bm, m, smooth=False); o.location = loc; o.rotation_euler = rot
    return o


HERO0 = ((0.88, 0.02, 0.27), (0.72, 0.16, 0.25))        # 3/4 low camera, front-right of the box
HEROL = ((-0.02, 1.0, 0.18), (-0.04, 1.0, 0.18))

setup_render(1080, 1920)
S.view_settings.exposure = -0.75

def pencil(tip, d, sc=1.0):
    wood = new_mat("pwood", (0.86, 0.66, 0.42), 0.55); lead = new_mat("plead", (0.06, 0.06, 0.07), 0.35, 0.3)
    body = new_mat("pbody", (0.95, 0.72, 0.05), 0.3, Coat_Weight=0.5); ferr = new_mat("pferr", (0.75, 0.76, 0.8), 0.25, 1.0); er = new_mat("per", (0.85, 0.35, 0.40), 0.7)
    D = Vector(d)
    cyl("p_lead", tip, tip + D * 0.006, 0.0007, lead, 12)
    bm = bmesh.new(); r = bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.0002, radius2=0.0035, depth=0.016)
    c = obj_from_bm("p_cone", bm, wood, smooth=True); c.location = tip + D * 0.008
    c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = D.to_track_quat('Z', 'Y')
    cyl("p_body", tip + D * 0.016, tip + D * 0.19, 0.0036, body, 6)
    cyl("p_ferr", tip + D * 0.19, tip + D * 0.2, 0.0037, ferr, 20); cyl("p_er", tip + D * 0.2, tip + D * 0.21, 0.0036, er, 20)

if SH in ("macro_grid", "macro_color"):
    # separate dark studio: sensor surface, steep angle, numbers rising
    w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.01, 0.012, 0.016, 1)
    if SH == "macro_grid":
        pth = grid_png(ease(T), 0.0, (14, 22), (1400, 2200), "grid_%d.png")
    else:
        pth = grid_png(1.0, ease(clamp(T * 1.6)), (14, 22), (1400, 2200), "grid_%d.png")
    textured_plane("grid", pth, (0.80, 1.26), (0, 0.0, 0.0), (0, 0, 0), 1.0 if SH == "macro_grid" else 1.3)
    for nm, loc, en in (("k1", (-0.5, -0.7, 0.8), 160), ("k2", (0.5, -0.9, 0.5), 90)):
        ld = bpy.data.lights.new(nm, 'AREA'); ld.size = 0.7; ld.energy = en
        o = bpy.data.objects.new(nm, ld); S.collection.objects.link(o); o.location = loc
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat('-Z', 'Y')
    cam((-0.10, -0.52, 0.10), (0.10, -0.40, -0.06), (-0.02, 0.0, 0.02), (0.04, 0.0, -0.02), lens=38, fstop=4.0, f0=0.52, f1=0.40)
else:
    lights_and_room()
    if SH == "wide":
        make_box(False, False)
        cam((1.02, -0.30, 0.26), (0.84, 0.02, 0.24), (0.0, 1.0, 0.21), (0.0, 1.0, 0.20), lens=34, fstop=2.8, f0=1.6, f1=1.2)
    elif SH == "pencil":
        make_box(False, hole=(T >= 0.58))
        def d_of(t):
            if t < 0.12: return -0.20
            if t < 0.52: return -0.20 + 0.20 * ease((t - 0.12) / 0.40)
            if t < 0.64: return 0.0 + 0.012 * ease((t - 0.52) / 0.12)
            if t < 0.92: return 0.012 - 0.19 * ease((t - 0.64) / 0.28)
            return -0.178
        d = d_of(T); tip = Vector((XW - d, HOLE.y, HOLE.z))
        pencil(tip, (1, 0, 0))
        if T >= 0.6:
            gl = new_mat("glow", (1, 0.95, 0.8), 1.0, Emission_Color=(1.0, 0.93, 0.78), Emission_Strength=60.0 * ease(min(1, (T - 0.6) / 0.15)))
            cyl("glow", (XW - 0.0045, HOLE.y, HOLE.z), (XW - 0.0055, HOLE.y, HOLE.z), 0.0042, gl, 16)
        cam((XW + 0.34, HOLE.y - 0.10, HOLE.z + 0.06), (XW + 0.24, HOLE.y - 0.02, HOLE.z + 0.035), (XW - 0.02 - d * 0.3, HOLE.y, HOLE.z), (XW - 0.02 - d * 0.3, HOLE.y, HOLE.z), lens=62, fstop=2.8, f0=0.40, f1=0.30)
    elif SH == "holeopen":
        make_box(True, True)
        pth = bike_png(PX.get("blur", 3)); emissive_plane("screen", pth, (IMG_W, IMG_H), (IMG_C[0], SCR_Y, IMG_C[1]), 0.8 * ease(clamp(T * 3)))
        light_cone(0.08 * ease(clamp(T * 3)))
        cam(*HERO0, *HEROL, lens=30, fstop=3.2, f0=1.0, f1=0.95)
    elif SH == "outside":
        make_box(True, True)
        build_bike((BK[0], BK[1], BK[2]), rotz=BIKE_ROT)
        rays(0.0009, True, True)
        pth = bike_png(PX.get("blur", 3)); emissive_plane("screen", pth, (IMG_W, IMG_H), (IMG_C[0], SCR_Y, IMG_C[1]), 0.8); light_cone(0.08)
        cam((0.55, -0.75, 0.30), (0.95, -0.70, 0.30), (1.15, 1.0, 0.30), (1.15, 1.0, 0.30), lens=26, fstop=5.0, f0=1.9, f1=1.9)
    elif SH == "inside":
        make_box(True, True)
        rays(0.0008, False, True)
        pth = bike_png(PX.get("blur", 3)); emissive_plane("screen", pth, (IMG_W, IMG_H), (IMG_C[0], SCR_Y, IMG_C[1]), 0.8); light_cone(0.09)
        cam((0.62, -0.30, 0.28), (0.50, -0.05, 0.26), (0.05, 1.0, 0.20), (0.05, 1.0, 0.20), lens=26, fstop=3.5, f0=1.4, f1=1.1)
    elif SH == "dim":
        make_box(True, True)
        rays(0.0008, False, True)
        pth = bike_png(PX.get("blur", 8)); emissive_plane("screen", pth, (IMG_W, IMG_H), (IMG_C[0], SCR_Y, IMG_C[1]), 0.7); light_cone(0.07)
        cam((0.62, 0.00, 0.27), (0.45, 0.18, 0.24), (0.0, 1.0, 0.18), (0.0, 1.0, 0.17), lens=34, fstop=3.2, f0=1.05, f1=0.85)
    elif SH in ("lens", "plate", "burn"):
        make_box(True, True, lens=PX.get("lens", 1.0) if SH != "lens" else ease(clamp(T * 2.5)))
        bl = (8 - 7 * ease(T)) if SH == "lens" else 1
        mode = "sepia" if SH == "burn" or (SH == "plate" and T > 0.75) else "color"
        pth = bike_png(bl, mode); emissive_plane("screen", pth, (IMG_W, IMG_H), (IMG_C[0], SCR_Y, IMG_C[1]), 0.8, transparent=(SH != "burn"))
        light_cone(0.10 if SH != "burn" else 0.04)
        rays(0.0007, False, True)
        if SH in ("plate", "burn"):
            pew = new_mat("pewter", (0.16, 0.17, 0.19), 0.35, 1.0); add_bump_noise(pew, scale=400, strength=0.05)
            zc = 0.95 - (0.95 - IMG_C[1]) * ease(clamp(T * 1.2)) if SH == "plate" else IMG_C[1]
            box("plate", (IMG_W + 0.03, 0.006, IMG_H + 0.03), (IMG_C[0], YIN - 0.004, zc), pew, 0.001)
        if SH == "lens": cam((1.02, -0.22, 0.25), (0.90, -0.12, 0.24), (0.14, 0.95, 0.22), (0.20, 0.97, 0.22), lens=32, fstop=3.2, f0=1.1, f1=0.95)
        elif SH == "plate": cam((0.90, 0.02, 0.34), (0.76, 0.12, 0.36), (0.0, 1.0, 0.28), (0.0, 1.0, 0.24), lens=30, fstop=3.5, f0=1.0, f1=0.9)
        else: cam((0.66, 0.06, 0.27), (0.50, 0.22, 0.25), (-0.03, 1.0, 0.18), (-0.03, 1.0, 0.18), lens=36, fstop=3.2, f0=0.9, f1=0.7)
    elif SH == "shutter":
        make_box(True, True, lens=1.0)
        blk = new_mat("iris", (0.015, 0.015, 0.018), 0.35, 0.6)
        pulses = (0.20, 0.55)
        op = ease(clamp(sum(max(0, 1 - abs(T - c) / 0.10) for c in pulses)))
        io = annulus("iris", (XW + 0.020, BC[1], 0.22), 0.066, 0.002 + 0.050 * op, blk, 48, 0.004); io.rotation_euler = (0, 0, math.pi / 2)
        pth = bike_png(1, "color"); emissive_plane("screen", pth, (IMG_W, IMG_H), (IMG_C[0], SCR_Y, IMG_C[1]), 0.8 * (0.55 + 0.45 * op)); light_cone(0.06 + 0.06 * op)
        cam((XW + 0.40, BC[1] - 0.30, 0.27), (XW + 0.30, BC[1] - 0.20, 0.25), (XW, BC[1], 0.22), (XW, BC[1], 0.22), lens=45, fstop=3.2, f0=0.55, f1=0.42)
    elif SH == "film":
        make_box(True, True, lens=1.0)
        steel = new_mat("spool", (0.10, 0.10, 0.11), 0.4, 0.8)
        for sx in (-0.20, 0.20):
            cyl("spool", (sx, YIN - 0.03, 0.20), (sx, YIN - 0.08, 0.20), 0.050, steel, 36)
            cyl("hub", (sx, YIN - 0.08, 0.20), (sx, YIN - 0.085, 0.20), 0.018, new_mat("hub", (0.7, 0.7, 0.72), 0.3, 1.0), 24)
        sp = strip_png(); img = bpy.data.images.load(sp)
        m = new_mat("filmstrip", (0.5, 0.5, 0.5), 0.35); n, l = nodes_of(m); b = n["Principled BSDF"]
        ti = n.new("ShaderNodeTexImage"); ti.image = img; ti.extension = 'REPEAT'
        mp = n.new("ShaderNodeMapping"); tc = n.new("ShaderNodeTexCoord")
        mp.inputs["Location"].default_value = (T * 0.6, 0, 0); mp.inputs["Scale"].default_value = (0.5, 1, 1)
        l.new(tc.outputs["UV"], mp.inputs["Vector"]); l.new(mp.outputs["Vector"], ti.inputs["Vector"])
        l.new(ti.outputs["Color"], b.inputs["Base Color"]); l.new(ti.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.9
        bm = bmesh.new(); uv = bm.loops.layers.uv.new(); w, h = 0.40, 0.12
        vs = [bm.verts.new(v) for v in ((-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2))]
        f = bm.faces.new(vs)
        for lp, uvv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uv].uv = uvv
        so = obj_from_bm("strip", bm, m, smooth=False); so.location = (0, YIN - 0.05, 0.20); so.rotation_euler = (0, 0, 0)
        cam((0.70, -0.05, 0.28), (0.52, 0.12, 0.26), (0.0, 1.0, 0.20), (0.0, 1.0, 0.20), lens=28, fstop=3.2, f0=1.05, f1=0.8)
    elif SH == "swap":
        make_box(True, True, lens=1.0)
        u = ease(clamp((T - 0.15) / 0.55))
        steel = new_mat("spool", (0.10, 0.10, 0.11), 0.4, 0.8)
        for sx in (-0.20, 0.20): cyl("spool", (sx, YIN - 0.03, 0.20 + 0.7 * u), (sx, YIN - 0.08, 0.20 + 0.7 * u), 0.050, steel, 36)
        sp = strip_png(); imgf = bpy.data.images.load(sp)
        pth = grid_png(0.6, 0.0, (14, 10), (1400, 1000), "gridfull_%d.png")
        zc = 0.20
        textured_plane("sens", pth, (0.46, 0.33), (0, YIN - 0.012 - 0.7 * (1 - u) * 0, zc), (0, 0, 0), 0.8)
        cam((0.70, -0.05, 0.30), (0.54, 0.12, 0.27), (0.0, 1.0, 0.22), (0.0, 1.0, 0.20), lens=28, fstop=3.2, f0=0.95, f1=0.8)
    elif SH == "sensorbox":
        make_box(True, True, lens=1.0)
        pcb = new_mat("pcb", (0.02, 0.18, 0.08), 0.35, 0.2)
        box("pcb", (0.50, 0.010, 0.36), (0, YIN - 0.012, 0.20), pcb, 0.002)
        gold = new_mat("gold", (0.85, 0.65, 0.2), 0.25, 1.0)
        for k in range(16): box("pin", (0.014, 0.004, 0.012), (-0.21 + k * 0.028, YIN - 0.018, 0.36), gold, 0.001)
        pth = grid_png(1.0, 1.0, (28, 20), (1400, 1000), "gridfull_%d.png"); textured_plane("sens", pth, (0.44, 0.30), (0, YIN - 0.019, 0.19), (math.pi / 2, 0, 0), 0.9)
        cam((0.52, 0.10, 0.26), (0.86, -0.12, 0.28), (0.0, 1.0, 0.20), (0.0, 1.0, 0.22), lens=30, fstop=3.5, f0=0.9, f1=1.2)
    elif SH == "shrink":
        s = lerp(1.0, 0.10, ease(T))
        make_box(False, True, lens=1.0, stamp=False, scale=s)
        cam((0.90, -0.10, 0.28), (0.55, -0.15, 0.14), (0.0, 1.0, 0.18), (0.0, BC[1] - 0.1, 0.03), lens=30, fstop=3.2, f0=1.3, f1=1.0)
    elif SH in ("phone", "end"):
        build_bike((0.0, 0.25, 0.0))
        # phone leaning on the floor, bike behind
        py = -0.95
        body = new_mat("pframe", (0.28, 0.62, 0.55), 0.22, 0.4, Coat_Weight=0.8)
        tilt = math.radians(-14)
        pb = box("pbody", (0.155, 0.008, 0.072), (0.0, py, 0.036 * math.cos(tilt) + 0.002), body, 0.0035); pb.rotation_euler = (tilt, 0, 0)
        # screen texture: camera app
        W_, H_ = 1240, 576
        ui = Image.new("RGB", (W_, H_), (8, 8, 10)); d = ImageDraw.Draw(ui)
        src = Image.open(os.path.join(HERE, "bike_tex.png")).convert("RGBA"); sky = Image.new("RGBA", src.size, (150, 170, 195, 255)); sky.alpha_composite(src); sky = sky.convert("RGB")
        ui.paste(sky.resize((980, H_)), (0, 0))
        d.rectangle((980, 0, W_, H_), fill=(22, 22, 26))
        d.ellipse((1030, 208, 1190, 368), outline=(255, 255, 255), width=10); d.ellipse((1048, 226, 1172, 350), fill=(255, 255, 255))
        for yy in (60, 288, 500): d.ellipse((1085, yy - 16, 1117, yy + 16), outline=(190, 190, 190), width=4)
        d.rectangle((60, 60, 120, 64), fill=(255, 255, 255)); d.rectangle((60, 60, 64, 120), fill=(255, 255, 255))
        d.rectangle((860, 456, 920, 460), fill=(255, 255, 255)); d.rectangle((916, 400, 920, 460), fill=(255, 255, 255))
        pu = os.path.join(TMPD, "ui.png"); ui.save(pu)
        sc = emissive_plane("pscreen", pu, (0.146, 0.063), (0, py - 0.0048 * math.cos(tilt) - 0.0, 0.036 * math.cos(tilt) + 0.002 - 0.0048 * math.sin(tilt) * 0), 2.2, transparent=False)
        sc.rotation_euler = (tilt, 0, 0)
        sc.location = (0.0, py - 0.0115 * math.cos(tilt), 0.036 * math.cos(tilt) + 0.002 - 0.0115 * math.sin(tilt))
        if SH == "phone": cam((0.07, py - 0.36, 0.12), (0.02, py - 0.19, 0.075), (0.0, py, 0.045), (0.0, py, 0.045), lens=36, fstop=2.2, f0=0.36, f1=0.19)
        else: cam((0.02, py - 0.19, 0.075), (0.0, py - 0.17, 0.07), (0.0, py, 0.045), (0.0, py, 0.045), lens=36, fstop=2.2, f0=0.19, f1=0.17)
    S.render.film_transparent = False

if SH not in ("macro_grid", "macro_color", "phone", "end"): finalize_wall()
S.render.filepath = OUT
bpy.ops.render.render(write_still=True)
