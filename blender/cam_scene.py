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
    br.inputs["Row Height"].default_value = 0.16
    br.inputs["Mortar Size"].default_value = 0.004
    br.inputs["Mortar Smooth"].default_value = 0.1
    br.inputs["Bias"].default_value = 0
    br.inputs["Color1"].default_value = (0.62, 0.40, 0.17, 1)
    br.inputs["Color2"].default_value = (0.47, 0.29, 0.12, 1)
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
    wall = mat_paint_wall()
    trim = new_mat("trim", (0.9, 0.9, 0.88), 0.35, Coat_Weight=0.2)
    add_bump_noise(trim, scale=700, strength=0.05)
    floor = mat_concrete()
    # floor (big plane)
    box("floor", (10, 8.5, 0.02), (0, -0.5, -0.01), floor)
    # walls: back (+y), front (-y behind camera), left (-x) with window, right (+x)
    box("wall_back", (10, 0.12, 3.2), (0, 3.06, 1.6), wall)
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
        ("bb_back", (10, 0.03, 0.14), (0, 2.995, 0.07)),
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
    p.location = (-3.5, 2.3, 0.18)
    rim = torus("potrim", (-3.5, 2.3, 0.37), 0.215, 0.025, pot, maj=40, mnr=10)
    soil = new_mat("soil", (0.08, 0.05, 0.03), 0.95)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.2, radius2=0.2, depth=0.02)
    obj_from_bm("soil", bm, soil).location = (-3.5, 2.3, 0.36)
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
        base = Vector((-3.5, 2.3, 0.38))
        tip = Vector((-3.5 + rad * math.cos(a), 2.3 + rad * math.sin(a), 0.38 + h))
        mid = (base + tip) / 2 + Vector((0, 0, 0.0))
        cyl(f"st{i}", base, tip, 0.006, stem, 6)
        lf = uvsphere(f"lf{i}", tip, 0.1, leaf, scale=(1.0, 0.45, 0.012) if False else (0.16, 0.5, 0.01), seg=16, rings=8)
        lf.scale = (random.uniform(0.9, 1.5), random.uniform(2.4, 3.6), 0.12)
        lf.scale = (lf.scale[0] * 0.55, lf.scale[1] * 0.55, 0.1)
        lf.rotation_euler = (random.uniform(-0.6, 0.6), random.uniform(-0.5, 0.5), a + math.pi / 2)
    # picture frame on back wall
    fr = new_mat("pframe", (0.03, 0.03, 0.03), 0.4, 0.2)
    box("pf", (0.46, 0.03, 0.58), (1.9, 2.97, 1.95), fr, 0.01)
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
    box("art", (0.36, 0.005, 0.48), (1.9, 2.945, 1.95), art)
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

def common_scene(bike=True, open_face=None, closed=True, stamp=True, pinhole=True):
    sky_world(0.30, 30, 95)
    add_sun(21, -88, 11.0, (1.0, 0.78, 0.55))
    build_room()
    build_plant_and_frame()
    build_workshop()
    objs, info = build_box((BX, BY, 0.0), BSZ, closed=closed, open_face=open_face, stamp=stamp, pinhole=pinhole)
    b = build_bike(BIKE) if bike else None
    # soft fill through the window: a big area light just inside the opening
    ld = bpy.data.lights.new("fill", 'AREA')
    ld.shape = 'RECTANGLE'
    ld.size = 3.4
    ld.size_y = 1.6
    ld.energy = 260
    ld.color = (0.75, 0.85, 1.0)
    fo = bpy.data.objects.new("fill", ld)
    S.collection.objects.link(fo)
    fo.location = (-4.7, -0.85, 1.55)
    fo.rotation_euler = (0, math.radians(-90), 0)
    return objs, info, b


if MODE == "s1":
    # wide hook shot: sunlit room, bike + sealed box, low dolly angle, light shaft
    setup_render()
    common_scene()
    dust_volume((-2.5, -0.8, 1.45), (5.2, 3.9, 2.9), 0.012, 0.7)
    add_camera((-2.45, -3.35, 0.32), (-0.95, -0.9, 0.22), lens=28, fstop=2.8, focus=3.0)
    S.render.filepath = OUT
    bpy.ops.render.render(write_still=True)

elif MODE == "s2":
    # cutaway: open +x side, beams from the bike through the pin-hole, inverted image on the back wall
    setup_render()
    objs, info, bike = common_scene(open_face="+x", closed=False, stamp=False)
    x, y, z0, sx, sy, sz = info
    t = 0.006
    hole = Vector((x, y - sy / 2, z0 + sz / 2 + 0.02))
    yb = y + sy / 2 - t
    m = (yb - hole.y) / (hole.y - BIKE[1])
    # image screen
    from PIL import Image
    src = Image.open(os.path.join(HERE, "bike_tex.png")).convert("RGBA")
    import numpy as np
    from PIL import ImageFilter
    bgc = Image.new("RGBA", src.size, (150, 170, 195, 255))
    bgc.alpha_composite(src)
    bgc = bgc.convert("RGB").filter(ImageFilter.GaussianBlur(5))
    a = np.asarray(bgc).astype(np.float32) / 255.0
    hh, ww = a.shape[:2]
    yy, xx = np.mgrid[0:hh, 0:ww]
    r2 = ((xx - ww / 2) / (ww / 2)) ** 2 + ((yy - hh / 2) / (hh / 2)) ** 2
    vig = np.clip(1.0 - 0.28 * r2, 0.4, 1.0)[..., None]
    a = np.clip(a * vig, 0, 1)
    bg = Image.fromarray((a * 255).astype(np.uint8)).rotate(180)
    p = os.path.join(HERE, "bike_img_blur.png")
    bg.save(p)
    img = bpy.data.images.load(p)
    sm = bpy.data.materials.new("screen")
    sm.use_nodes = True
    nn, ll = nodes_of(sm)
    for k_ in list(nn):
        nn.remove(k_)
    out_ = nn.new("ShaderNodeOutputMaterial")
    ti = nn.new("ShaderNodeTexImage")
    ti.image = img
    tc = nn.new("ShaderNodeTexCoord")
    em_ = nn.new("ShaderNodeEmission")
    em_.inputs["Strength"].default_value = 1.9
    tr_ = nn.new("ShaderNodeBsdfTransparent")
    ad_ = nn.new("ShaderNodeAddShader")
    ll.new(tc.outputs["UV"], ti.inputs["Vector"])
    ll.new(ti.outputs["Color"], em_.inputs["Color"])
    ll.new(tr_.outputs[0], ad_.inputs[0])
    ll.new(em_.outputs[0], ad_.inputs[1])
    ll.new(ad_.outputs[0], out_.inputs["Surface"])
    # plane facing -y at the back wall
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new()
    w_, h_ = 1.7 * m, 1.0625 * m
    vs = [bm.verts.new(v) for v in ((-w_ / 2, 0, -h_ / 2), (w_ / 2, 0, -h_ / 2), (w_ / 2, 0, h_ / 2), (-w_ / 2, 0, h_ / 2))]
    f = bm.faces.new(vs)
    # we look at it from -y: u runs along +x
    for lp, uvv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp[uv].uv = uvv
    scr = obj_from_bm("screen", bm, sm, smooth=False)
    cx = hole.x - (BIKE[0] - hole.x) * m
    cz = hole.z - (0.45 - hole.z) * m
    scr.location = (cx, yb - 0.0006, cz)
    scr.rotation_euler = (0, 0, 0)   # faces -y already
    # beams through the hole (emissive thin cylinders)
    beam = new_mat("beam", (1, 0.95, 0.8), 1.0, Emission_Color=(1.0, 0.93, 0.75), Emission_Strength=5.0)
    bw = (BIKE[0], BIKE[1], BIKE[2])
    pts = [(-0.25, 0.95), (0.35, 0.92), (-0.5, 0.0), (0.5, 0.0), (0.84, 0.34), (-0.84, 0.34)]
    for (lx, lz) in pts:
        P0 = Vector((bw[0] + lx, bw[1], bw[2] + lz))
        tgt = Vector((hole.x - (P0.x - hole.x) * m, yb - 0.001, hole.z - (P0.z - hole.z) * m))
        cyl("beam1", P0, hole, 0.0006, beam, 6)
        cyl("beam2", hole, tgt, 0.0006, beam, 6)
    add_camera((x + 0.62, y - 0.34, 0.33), (x - 0.12, y + 0.26, 0.19), lens=22, fstop=5.6, focus=0.95)
    S.render.filepath = OUT
    bpy.ops.render.render(write_still=True)

elif MODE == "film":
    # 10 s sample, 300 frames @30: A wide push-in | B pencil pierces the box | C light draws the image inside | D side cutaway: bike -> hole -> wall
    FR = int(os.environ.get("FRAME", "0"))
    shot, t = int(os.environ.get("SHOT", "0")), float(os.environ.get("T", "0"))
    FADE = float(os.environ.get("F", "1")); BLUR = float(os.environ.get("BL", "5")); LENSF = float(os.environ.get("LENS", "0")); SEPIA = float(os.environ.get("SEPIA", "0"))
    ease = lambda u: u * u * (3 - 2 * u)
    lerp = lambda a, b, u: tuple(p + (q - p) * u for p, q in zip(a, b))
    setup_render()
    if shot < 2:
        objs, info, bike = common_scene(open_face=None, closed=True, stamp=True, pinhole=(shot == 0 or t >= 0.58))
    else:
        objs, info, bike = common_scene(open_face="+x", closed=False, stamp=False)
    x, y, z0, sx, sy, sz = info
    zc = z0 + sz / 2
    tw = 0.006
    hole = Vector((x, y - sy / 2, zc + 0.02))
    if shot == 0:
        dust_volume((-2.5, -0.8, 1.45), (5.2, 3.9, 2.9), 0.012, 0.7)
        u = t
        add_camera(lerp((-2.9, -3.3, 0.36), (-2.0, -1.05, 0.28), u), lerp((-1.2, -0.7, 0.25), (x, y - 0.25, 0.30), u), lens=28, fstop=2.8, focus=max(0.6, 3.2 - 2.0 * u))
    elif shot == 1:
        ywall = y - sy / 2
        # patch of cardboard in the hole until the pencil goes through
        card = mat_cardboard()
        # pencil along +y; tip distance d from the wall face (negative = in front)
        def d_of(t):
            if t < 0.12: return -0.20
            if t < 0.52: return -0.20 + 0.20 * ease((t - 0.12) / 0.40)
            if t < 0.64: return 0.0 + 0.012 * ease((t - 0.52) / 0.12)
            if t < 0.92: return 0.012 - 0.19 * ease((t - 0.64) / 0.28)
            return -0.178
        d = d_of(t)
        tip = Vector((hole.x, ywall + d, hole.z))
        wood = new_mat("pwood", (0.86, 0.66, 0.42), 0.55)
        lead = new_mat("plead", (0.06, 0.06, 0.07), 0.35, 0.3)
        body = new_mat("pbody", (0.95, 0.72, 0.05), 0.3, Coat_Weight=0.5)
        ferr = new_mat("pferr", (0.75, 0.76, 0.8), 0.25, 1.0)
        er = new_mat("per", (0.85, 0.35, 0.40), 0.7)
        cyl("p_lead", tip, tip - Vector((0, 0.006, 0)), 0.0007, lead, 12)
        cone = bpy.data.objects  # placeholder to keep names unique
        bm = bmesh.new()
        r = bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.0002, radius2=0.0035, depth=0.016)
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(-math.pi / 2, 3, 'X'), verts=r["verts"])
        bmesh.ops.translate(bm, vec=(0, -0.008, 0), verts=r["verts"])
        c = obj_from_bm("p_cone", bm, wood, smooth=True)
        c.location = tip
        cyl("p_body", tip - Vector((0, 0.016, 0)), tip - Vector((0, 0.19, 0)), 0.0036, body, 6)
        cyl("p_ferr", tip - Vector((0, 0.19, 0)), tip - Vector((0, 0.2, 0)), 0.0037, ferr, 20)
        cyl("p_er", tip - Vector((0, 0.2, 0)), tip - Vector((0, 0.21, 0)), 0.0036, er, 20)
        # pinpoint of daylight behind the hole once it is open
        if t >= 0.6:
            gl = new_mat("glow", (1, 0.95, 0.8), 1.0, Emission_Color=(1.0, 0.93, 0.78), Emission_Strength=60.0 * ease(min(1, (t - 0.6) / 0.15)))
            cyl("glow", (hole.x, ywall + 0.0045, hole.z), (hole.x, ywall + 0.0055, hole.z), 0.0042, gl, 16)
        u = t
        add_camera(lerp((x - 0.26, ywall - 0.34, hole.z + 0.06), (x - 0.15, ywall - 0.24, hole.z + 0.035), u), (hole.x, ywall - 0.02 + d * 0.3, hole.z), lens=62, fstop=2.8, focus=0.40 - 0.1 * u)
    else:
        yb = y + sy / 2 - tw
        m = (yb - hole.y) / (hole.y - BIKE[1])
        from PIL import Image, ImageFilter
        import numpy as np
        src = Image.open(os.path.join(HERE, "bike_tex.png")).convert("RGBA")
        bgc = Image.new("RGBA", src.size, (150, 170, 195, 255)); bgc.alpha_composite(src)
        bgc = bgc.convert("RGB").filter(ImageFilter.GaussianBlur(BLUR))
        a = np.asarray(bgc).astype(np.float32) / 255.0
        if SEPIA:
            g_ = a.mean(axis=2, keepdims=True); a = np.concatenate([g_ * 1.05, g_ * 0.88, g_ * 0.66], axis=2) * 0.8
        hh, ww = a.shape[:2]
        yy, xx = np.mgrid[0:hh, 0:ww]
        r2 = ((xx - ww / 2) / (ww / 2)) ** 2 + ((yy - hh / 2) / (hh / 2)) ** 2
        a = np.clip(a * np.clip(1.0 - 0.28 * r2, 0.4, 1.0)[..., None], 0, 1)
        p = os.path.join(HERE, "bike_img_blur_%d.png" % FR)
        Image.fromarray((a * 255).astype(np.uint8)).rotate(180).save(p)
        img = bpy.data.images.load(p)
        fade = FADE
        sm = bpy.data.materials.new("screen"); sm.use_nodes = True
        nn, ll = nodes_of(sm)
        for k_ in list(nn): nn.remove(k_)
        out_ = nn.new("ShaderNodeOutputMaterial"); ti = nn.new("ShaderNodeTexImage"); ti.image = img
        tc = nn.new("ShaderNodeTexCoord"); em_ = nn.new("ShaderNodeEmission"); em_.inputs["Strength"].default_value = 1.9 * fade
        tr_ = nn.new("ShaderNodeBsdfTransparent"); ad_ = nn.new("ShaderNodeAddShader")
        ll.new(tc.outputs["UV"], ti.inputs["Vector"]); ll.new(ti.outputs["Color"], em_.inputs["Color"])
        ll.new(tr_.outputs[0], ad_.inputs[0]); ll.new(em_.outputs[0], ad_.inputs[1]); ll.new(ad_.outputs[0], out_.inputs["Surface"])
        bm = bmesh.new(); uv = bm.loops.layers.uv.new()
        w_, h_ = 1.7 * m, 1.0625 * m
        vs = [bm.verts.new(v) for v in ((-w_ / 2, 0, -h_ / 2), (w_ / 2, 0, -h_ / 2), (w_ / 2, 0, h_ / 2), (-w_ / 2, 0, h_ / 2))]
        f = bm.faces.new(vs)
        for lp, uvv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uv].uv = uvv
        scr = obj_from_bm("screen", bm, sm, smooth=False)
        scr.location = (hole.x - (BIKE[0] - hole.x) * m, yb - 0.0006, hole.z - (0.45 - hole.z) * m)
        bs = 5.0 * (0.35 + 0.65 * fade)
        beam = new_mat("beam", (1, 0.95, 0.8), 1.0, Emission_Color=(1.0, 0.93, 0.75), Emission_Strength=bs)
        br = 0.0010 if shot in (2, 4, 5) else 0.0016
        for (lx, lz) in [(-0.2, 0.95), (0.55, 0.0), (-0.84, 0.34), (0.84, 0.34)]:
            P0 = Vector((BIKE[0] + lx, BIKE[1], BIKE[2] + lz))
            tgt = Vector((hole.x - (P0.x - hole.x) * m, yb - 0.001, hole.z - (P0.z - hole.z) * m))
            if shot == 3 or shot == 4: cyl("beam1", P0, hole, br, beam, 6)
            cyl("beam2", hole, tgt, br, beam, 6)
        u = t
        if shot == 4 and LENSF > 0.001:
            gl_ = new_mat("lensglass", (1, 1, 1), 0.02, 0.0, Transmission_Weight=1.0, IOR=1.52, Specular_IOR_Level=0.9)
            uvsphere("lens", (hole.x, hole.y + 0.035, hole.z), 0.032, gl_, scale=(LENSF, 0.38 * LENSF, LENSF), seg=48, rings=24)
            ring_ = new_mat("lensring", (0.12, 0.12, 0.13), 0.35, 1.0)
            cyl("lring", (hole.x, hole.y + 0.0065, hole.z), (hole.x, hole.y + 0.0105, hole.z), 0.0345 * LENSF, ring_, 48)
        if shot == 5:
            pew = new_mat("pewter", (0.18, 0.18, 0.19), 0.35, 1.0)
            add_bump_noise(pew, scale=400, strength=0.05)
            box("plate", (w_ + 0.05, 0.0004, h_ + 0.05), (scr.location.x, yb - 0.0003, scr.location.z), pew, 0.0001)
        if shot == 2:
            add_camera(lerp((x + 0.60, y - 0.30, 0.31), (x + 0.36, y - 0.02, 0.29), u), lerp((x - 0.1, y + 0.3, 0.2), (x - 0.12, y + 0.3, 0.2), u), lens=22, fstop=5.6, focus=lerp((0.95,), (0.55,), u)[0])
        elif shot == 4:
            add_camera(lerp((x + 0.50, y + 0.08, 0.30), (x + 0.40, y + 0.02, 0.29), u), lerp((x - 0.02, y - 0.30, 0.27), (x - 0.03, y - 0.25, 0.26), u), lens=24, fstop=5.6, focus=0.55)
        elif shot == 5:
            cv = int(os.environ.get("CAMV", "0")); ul = float(os.environ.get("UL", t)); sl = scr.location
            if cv == 0:
                add_camera(lerp((x + 0.45, y - 0.12, 0.30), (x + 0.28, y + 0.04, 0.26), ul), (x - 0.12, y + 0.3, 0.2), lens=22, fstop=5.6, focus=0.55)
            elif cv == 1:
                add_camera(lerp((sl.x + 0.34, yb - 0.22, sl.z + 0.03), (sl.x + 0.20, yb - 0.17, sl.z + 0.01), ul), (sl.x - 0.05, yb, sl.z), lens=40, fstop=4.0, focus=0.3)
            else:
                add_camera(lerp((sl.x - 0.12, yb - 0.60, sl.z + 0.06), (sl.x - 0.02, yb - 0.40, sl.z + 0.02), ul), (sl.x, yb, sl.z), lens=34, fstop=5.6, focus=0.5)
        else:
            dust_volume((-2.5, -0.8, 0.0), (5.2, 3.9, 2.9), 0.006, 0.7)
            add_camera(lerp((x + 2.1, y - 1.5, 0.62), (x + 1.35, y - 0.8, 0.45), u), lerp((x - 0.3, y - 1.35, 0.34), (x - 0.15, y - 0.6, 0.28), u), lens=21, fstop=8.0, focus=2.2)
    S.render.filepath = OUT
    bpy.ops.render.render(write_still=True)

elif MODE == "f_shutter":
    lerp3 = lambda a, b, u: tuple(p + (q - p) * u for p, q in zip(a, b))
    # shutter (XZ plane) -> light flashes through -> film strip pushed through a gate, advancing one frame per flash
    setup_render()
    t = float(os.environ.get("T", "0"))
    ease = lambda u: u * u * (3 - 2 * u)
    clamp = lambda v: max(0.0, min(1.0, v))
    from PIL import Image, ImageDraw, ImageFilter
    import numpy as np
    w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.02, 0.02, 0.025, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    def pulse(c, wd): return max(0.0, 1 - abs(t - c) / wd)
    PUL = (0.18, 0.38, 0.58)
    op = ease(min(1, sum(pulse(c, 0.06) for c in PUL)))
    # --- shutter: 6 steel blades + ring, ring plane = XZ
    steel = new_mat("blade", (0.34, 0.35, 0.38), 0.25, 1.0)
    add_bump_noise(steel, scale=500, strength=0.03)
    ringm = new_mat("sring", (0.10, 0.10, 0.11), 0.35, 1.0)
    for i in range(6):
        th = i * math.pi / 3
        r = 0.06 + 0.22 * op
        bb = box("sb%d" % i, (0.30, 0.006, 0.10), (r * math.cos(th), 0.004 * i, r * math.sin(th)), steel, 0.001)
        bb.rotation_euler = (0, -(th + math.pi / 2), 0)
    torus("shouter", (0, 0.012, 0.0), 0.40, 0.04, ringm, rot=(math.pi / 2, 0, 0), maj=64, mnr=16)
    # --- film strip texture (35 mm look: orange-brown base, perforations, real photos, edge numbers)
    PITCH, NF, HPX = 420, 14, 620
    strip = Image.new("RGBA", (PITCH * NF, HPX), (58, 34, 18, 255))
    dr = ImageDraw.Draw(strip)
    src = Image.open(os.path.join(HERE, "bike_tex.png")).convert("RGBA")
    sky = Image.new("RGBA", src.size, (150, 170, 195, 255)); sky.alpha_composite(src); sky = sky.convert("RGB")
    tints = [(1.0, 1.0, 1.0), (1.1, 0.95, 0.8), (0.85, 0.95, 1.1), (1.05, 1.0, 0.85)]
    for k in range(NF):
        fx0, fy0, fx1, fy1 = k * PITCH + 24, 120, k * PITCH + PITCH - 24, HPX - 120
        cw, ch = fx1 - fx0, fy1 - fy0
        sw, sh = sky.size
        zoom = 1.0 + 0.12 * (k % 3)
        cwid = int(sw / zoom); chei = int(cwid * ch / cw)
        cx0 = (sw - cwid) // 2 + (k % 4 - 1) * 20; cy0 = max(0, (sh - chei) // 2)
        crop = sky.crop((cx0, cy0, cx0 + cwid, min(sh, cy0 + chei))).resize((cw, ch))
        arr = np.asarray(crop).astype(np.float32) * np.array(tints[k % 4])
        strip.paste(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), (fx0, fy0))
    for k in range(NF * 4):                      # perforations are real holes (alpha 0)
        for yc in (50, HPX - 50):
            x0 = k * (PITCH // 4) + 38
            dr.rounded_rectangle((x0, yc - 17, x0 + 44, yc + 17), radius=8, fill=(0, 0, 0, 0))
    from PIL import ImageFont
    try: fnt = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    except Exception: fnt = ImageFont.load_default()
    for k in range(NF):
        dr.text((k * PITCH + 150, 96), "%d  \u25b6" % (k + 1), fill=(232, 160, 40, 255), font=fnt)
        dr.text((k * PITCH + 150, HPX - 124), "%dA" % (k + 1), fill=(232, 160, 40, 255), font=fnt)
    p = os.path.join(HERE, "strip_tex.png"); strip.save(p)
    img = bpy.data.images.load(p)
    fm = bpy.data.materials.new("filmstrip"); fm.use_nodes = True
    nn, ll = nodes_of(fm)
    for k_ in list(nn): nn.remove(k_)
    out_ = nn.new("ShaderNodeOutputMaterial"); ti = nn.new("ShaderNodeTexImage"); ti.image = img
    bs = nn.new("ShaderNodeBsdfPrincipled"); tr_ = nn.new("ShaderNodeBsdfTransparent"); mx = nn.new("ShaderNodeMixShader")
    bs.inputs["Roughness"].default_value = 0.35
    ll.new(ti.outputs["Color"], bs.inputs["Base Color"]); ll.new(ti.outputs["Alpha"], mx.inputs["Fac"])
    ll.new(tr_.outputs[0], mx.inputs[1]); ll.new(bs.outputs[0], mx.inputs[2]); ll.new(mx.outputs[0], out_.inputs["Surface"])
    SL, SH = 5.88, 0.62
    bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    vs = [bm.verts.new(v) for v in ((-SL / 2, 0, -SH / 2), (SL / 2, 0, -SH / 2), (SL / 2, 0, SH / 2), (-SL / 2, 0, SH / 2))]
    f = bm.faces.new(vs)
    for lp, uvv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uv].uv = uvv
    sobj = obj_from_bm("strip", bm, fm, smooth=False)
    adv = 0.42 * sum(ease(clamp((t - c - 0.02) / 0.09)) for c in PUL)
    sobj.location = (-0.7 + 0.42 * 3 / 2 - adv, 0.30, 0.0)
    # --- gate plate in front of the strip with a window, pressure plate behind
    gate = new_mat("gate", (0.07, 0.07, 0.08), 0.4, 1.0)
    add_bump_noise(gate, scale=300, strength=0.03)
    hx, hz, OX, OZ = 0.21, 0.165, 0.62, 0.52
    box("g_top", (2 * OX, 0.025, OZ - hz), (0, 0.255, hz + (OZ - hz) / 2), gate, 0.003)
    box("g_bot", (2 * OX, 0.025, OZ - hz), (0, 0.255, -hz - (OZ - hz) / 2), gate, 0.003)
    box("g_l", (OX - hx, 0.025, 2 * hz), (-hx - (OX - hx) / 2, 0.255, 0), gate, 0.003)
    box("g_r", (OX - hx, 0.025, 2 * hz), (hx + (OX - hx) / 2, 0.255, 0), gate, 0.003)
    box("g_back", (2 * OX, 0.02, 2 * OZ), (0, 0.36, 0), gate, 0.003)
    # --- lights: low constant kicker + a flash through the open shutter onto the film
    for nm, loc, en, col in (("key", (-1.2, -1.4, 1.0), 120, (1, 0.96, 0.9)), ("rim", (1.4, -0.6, 1.0), 80, (0.7, 0.8, 1.0)), ("flash", (0, -1.8, 0.1), 700 * op, (1, 0.97, 0.9))):
        ld = bpy.data.lights.new(nm, 'AREA'); ld.shape = 'RECTANGLE'; ld.size = 1.2; ld.size_y = 1.2; ld.energy = en; ld.color = col
        o = bpy.data.objects.new(nm, ld); S.collection.objects.link(o); o.location = loc
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector((0, 0.25, 0)) - Vector(loc)).to_track_quat('-Z', 'Y')
    # one steady move: slide right along the strip while orbiting slightly
    cv = int(os.environ.get("CAMV", "0")); ul = float(os.environ.get("UL", t))
    if cv == 0:
        add_camera(lerp3((-0.50, -0.95, 0.16), (-0.12, -0.80, 0.22), ul), lerp3((0.0, 0.1, 0.0), (0.0, 0.1, 0.0), ul), lens=45, fstop=3.2, focus=0.9)
    else:
        add_camera(lerp3((0.15, -1.45, 0.30), (0.95, -1.30, 0.22), ul), lerp3((0.15, 0.28, 0.0), (0.55, 0.28, 0.0), ul), lens=40, fstop=4.0, focus=1.5)
    S.render.filepath = OUT
    bpy.ops.render.render(write_still=True)

elif MODE == "s3":
    # macro: image sensor - micro lenses over a Bayer mosaic of colour filters
    setup_render()
    w = bpy.data.worlds.new("w")
    S.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.01, 0.012, 0.02, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    cols, rows, pitch = 20, 36, 0.1
    sub = new_mat("silicon", (0.03, 0.035, 0.06), 0.28, 0.9)
    add_bump_noise(sub, scale=60, strength=0.05)
    box("sub", (cols * pitch + 0.6, rows * pitch + 0.6, 0.02), (0, 0, -0.012), sub)
    alu = new_mat("alu", (0.55, 0.57, 0.62), 0.28, 1.0)
    add_bump_noise(alu, scale=250, strength=0.04)
    # wiring lattice
    bm = bmesh.new()
    for i in range(cols + 1):
        x_ = (i - cols / 2) * pitch
        c = bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(0.012, rows * pitch, 0.07), verts=c["verts"])
        bmesh.ops.translate(bm, vec=(x_, 0, 0.02), verts=c["verts"])
    for j in range(rows + 1):
        y_ = (j - rows / 2) * pitch
        c = bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(cols * pitch, 0.012, 0.045), verts=c["verts"])
        bmesh.ops.translate(bm, vec=(0, y_, 0.01), verts=c["verts"])
    obj_from_bm("lattice", bm, alu, smooth=False)
    fcol = {"R": (0.9, 0.06, 0.05), "G": (0.08, 0.7, 0.12), "B": (0.07, 0.18, 0.95)}
    _cf = float(os.environ.get("COLORF", "1"))
    fcol = {k: tuple(0.5 * (1 - _cf) + vv * _cf for vv in v) for k, v in fcol.items()}
    fm = {k: new_mat("f" + k, v, 0.18, 0.0, Transmission_Weight=0.0, Emission_Color=v, Emission_Strength=0.35) for k, v in fcol.items()}
    bms = {k: bmesh.new() for k in fcol}
    bml = bmesh.new()
    pits = []
    for j in range(rows):
        for i in range(cols):
            x_ = (i - cols / 2 + 0.5) * pitch
            y_ = (j - rows / 2 + 0.5) * pitch
            # RGGB
            k = "R" if (i % 2 == 0 and j % 2 == 0) else ("B" if (i % 2 == 1 and j % 2 == 1) else "G")
            c = bmesh.ops.create_cube(bms[k], size=1.0)
            bmesh.ops.scale(bms[k], vec=(pitch - 0.016, pitch - 0.016, 0.014), verts=c["verts"])
            bmesh.ops.translate(bms[k], vec=(x_, y_, 0.03), verts=c["verts"])
            r = bmesh.ops.create_uvsphere(bml, u_segments=10, v_segments=6, radius=0.049)
            bmesh.ops.scale(bml, vec=(1, 1, 0.5), verts=r["verts"])
            bmesh.ops.translate(bml, vec=(x_, y_, 0.047), verts=r["verts"])
    for k in fcol:
        obj_from_bm("flt" + k, bms[k], fm[k], smooth=False)
    lens_m = new_mat("ulens", (0.9, 0.92, 0.95), 0.05, 0.0, Coat_Weight=1.0, Coat_Roughness=0.02, Specular_IOR_Level=0.9)
    pass  # micro-lenses left out: they hid the colour filters
    # photons: thin bright shafts falling into a few pixels
    beam = new_mat("ph", (1, 1, 1), 1.0, Emission_Color=(1.0, 0.95, 0.8), Emission_Strength=14.0)
    random.seed(3)
    for _ in range(14):
        i = random.randrange(4, cols - 4)
        j = random.randrange(6, rows - 6)
        x_ = (i - cols / 2 + 0.5) * pitch
        y_ = (j - rows / 2 + 0.5) * pitch
        cyl("photon", (x_ + 0.0, y_ - 0.35, 1.6), (x_, y_, 0.06), 0.0006, beam, 6)
    # lights: big soft top light + warm rim
    for nm, loc, en, col, sz in (("top", (0, -0.6, 3.2), 900, (1, 0.97, 0.92), 3.0), ("rim", (-2.2, 1.6, 1.0), 400, (0.7, 0.8, 1.0), 1.5)):
        ld = bpy.data.lights.new(nm, 'AREA')
        ld.shape = 'RECTANGLE'
        ld.size = sz
        ld.size_y = sz
        ld.energy = en
        ld.color = col
        o = bpy.data.objects.new(nm, ld)
        S.collection.objects.link(o)
        o.location = loc
        d = Vector((0, 0, 0)) - Vector(loc)
        o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = d.to_track_quat('-Z', 'Y')
    add_camera((0.55, -2.05, 0.82), (0.0, 0.05, 0.02), lens=48, fstop=2.4, focus=float(os.environ.get('FOCUS', '2.25')))
    S.render.filepath = OUT
    bpy.ops.render.render(write_still=True)

elif MODE == "s4":
    # the payoff: a phone lying on the floor, camera lenses in macro, our cardboard box behind
    setup_render()
    common_scene(bike=False)
    px, py = -0.6, -1.4
    frame = new_mat("pframe2", (0.62, 0.64, 0.68), 0.22, 1.0)
    glassb = new_mat("pglass", (0.16, 0.07, 0.30), 0.28, 0.0, Coat_Weight=0.8, Coat_Roughness=0.05, Specular_IOR_Level=0.8)
    add_bump_noise(glassb, scale=900, strength=0.01)
    body = box("pbody", (0.0762, 0.1562, 0.0082), (px, py, 0.0041 + 0.0003), frame, 0.0032)
    body.rotation_euler = (0, 0, math.radians(-18))
    back = box("pback", (0.0736, 0.1536, 0.0012), (0, 0, 0.0041 + 0.0003), glassb, 0.003)
    back.location = (px, py, 0.0082 + 0.0003 - 0.0004)
    back.rotation_euler = (0, 0, math.radians(-18))
    # camera island (rounded square) near the top-left corner
    isl = box("isl", (0.036, 0.036, 0.0032), (0, 0, 0), new_mat("islm", (0.02, 0.02, 0.03), 0.1, 0.0, Coat_Weight=1.0, Coat_Roughness=0.02), 0.009)
    ring_m = new_mat("lring", (0.6, 0.62, 0.66), 0.2, 1.0)
    blk = new_mat("lblack", (0.003, 0.003, 0.004), 0.3)
    cglass = new_mat("lglass", (0.02, 0.02, 0.05), 0.03, 0.0, Coat_Weight=1.0, Coat_Roughness=0.01, Specular_IOR_Level=1.0, Coat_Tint=(0.5, 0.35, 0.9))
    # build island parts in a parent so we can place and rotate as one
    em = bpy.data.objects.new("island", None)
    S.collection.objects.link(em)
    isl.parent = em
    for (lx, ly) in ((-0.0075, 0.0075), (-0.0075, -0.0075), (0.0075, 0.0)):
        c1 = cyl("ring", (lx, ly, 0.0016), (lx, ly, 0.0036), 0.0066, ring_m, 40)
        c2 = cyl("blk", (lx, ly, 0.0036), (lx, ly, 0.0040), 0.0054, blk, 40)
        c3 = uvsphere("lens", (lx, ly, 0.0040), 0.0044, cglass, scale=(1, 1, 0.3), seg=32, rings=12)
        for o in (c1, c2, c3):
            o.parent = em
    led = cyl("led", (-0.0072, -0.0135 + 0.0, 0.0016), (-0.0072, -0.0135, 0.0021), 0.0017, new_mat("led", (1, 0.9, 0.7), 0.3, Emission_Color=(1, 0.9, 0.7), Emission_Strength=0.6), 16)
    led.parent = em
    # place island relative to the phone (top-left of the back, viewed from above)
    a = math.radians(-18)
    ox, oy = -0.0235, 0.0585
    em.location = (px + ox * math.cos(a) - oy * math.sin(a), py + ox * math.sin(a) + oy * math.cos(a), 0.0082 + 0.0003 + 0.0006)
    em.rotation_euler = (0, 0, a)
    # camera: low, macro, shallow DoF focusing on the lenses
    add_camera((px + 0.045, py - 0.27, 0.085), (em.location.x + 0.0, em.location.y, 0.012), lens=45, fstop=3.2, focus=float(os.environ.get('FOCUS', '0.28')))
    S.render.filepath = OUT
    bpy.ops.render.render(write_still=True)
