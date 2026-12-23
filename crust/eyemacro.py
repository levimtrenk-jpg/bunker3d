# Macro eye region, procedural, realistic. Units: 10x real (eyeball R=0.12 = 12 mm).
# Camera looks +Y. Nose/inner corner on +X (frame right), like the original reel.
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise
R = 0.12
def link(o, col=None): (col or bpy.context.scene.collection).objects.link(o); return o
def ss(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t

# ---------------------------------------------------------------- materials
def _p(m): return m.node_tree.nodes["Principled BSDF"]
def newmat(name, col, rough=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = _p(m)
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    return m
def nn(m, kind): return m.node_tree.nodes.new(kind)
def ln(m, a, b): m.node_tree.links.new(a, b)

def skin_mat(name="skin", col=(0.82, 0.56, 0.46), night=False):   # her skin tone (Levi: same face colour in every shot)
    m = newmat(name, col, 0.45); b = _p(m)
    b.inputs["Subsurface Weight"].default_value = 0.35
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.38, 0.22)
    b.inputs["Subsurface Scale"].default_value = 0.012
    tc = nn(m, "ShaderNodeTexCoord")
    # pores
    vo = nn(m, "ShaderNodeTexVoronoi"); vo.feature = 'SMOOTH_F1'; vo.inputs["Scale"].default_value = 900
    ln(m, tc.outputs["Object"], vo.inputs["Vector"])
    # fine skin lines (cells of a criss-cross grid)
    v2 = nn(m, "ShaderNodeTexVoronoi"); v2.feature = 'DISTANCE_TO_EDGE'; v2.inputs["Scale"].default_value = 420
    ln(m, tc.outputs["Object"], v2.inputs["Vector"])
    nz = nn(m, "ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 160; nz.inputs["Detail"].default_value = 8
    ln(m, tc.outputs["Object"], nz.inputs["Vector"])
    c1 = nn(m, "ShaderNodeMath"); c1.operation = 'MULTIPLY'; c1.inputs[1].default_value = 0.6
    ln(m, vo.outputs["Distance"], c1.inputs[0])
    lt = nn(m, "ShaderNodeMath"); lt.operation = 'SMOOTH_MIN'; lt.inputs[2].default_value = 0.02
    l2 = nn(m, "ShaderNodeMapRange"); l2.inputs[1].default_value = 0.0; l2.inputs[2].default_value = 0.06; l2.inputs[3].default_value = 0.0; l2.inputs[4].default_value = 1.0
    ln(m, v2.outputs["Distance"], l2.inputs[0])
    ad = nn(m, "ShaderNodeMath"); ad.operation = 'ADD'
    ln(m, c1.outputs[0], ad.inputs[0])
    m3 = nn(m, "ShaderNodeMath"); m3.operation = 'MULTIPLY'; m3.inputs[1].default_value = 0.18
    ln(m, l2.outputs[0], m3.inputs[0]); ln(m, m3.outputs[0], ad.inputs[1])
    a2 = nn(m, "ShaderNodeMath"); a2.operation = 'MULTIPLY_ADD'; a2.inputs[1].default_value = 0.25
    ln(m, nz.outputs["Fac"], a2.inputs[0]); ln(m, ad.outputs[0], a2.inputs[2])
    wr = nn(m, "ShaderNodeTexNoise"); wr.inputs["Scale"].default_value = 55; wr.inputs["Detail"].default_value = 4   # soft creases, stretched sideways
    wm_ = nn(m, "ShaderNodeMapping"); wm_.inputs["Scale"].default_value = (0.35, 1.0, 2.4); ln(m, tc.outputs["Object"], wm_.inputs["Vector"]); ln(m, wm_.outputs[0], wr.inputs["Vector"])
    wa = nn(m, "ShaderNodeMath"); wa.operation = 'MULTIPLY_ADD'; wa.inputs[1].default_value = 0.35
    ln(m, wr.outputs["Fac"], wa.inputs[0]); ln(m, a2.outputs[0], wa.inputs[2]); a2 = wa
    bp = nn(m, "ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.42; bp.inputs["Distance"].default_value = 0.0006
    ln(m, a2.outputs[0], bp.inputs["Height"]); ln(m, bp.outputs["Normal"], b.inputs["Normal"])
    # colour: blotches + redder near the eye (attribute "redness")
    n2 = nn(m, "ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 18; n2.inputs["Detail"].default_value = 6
    ln(m, tc.outputs["Object"], n2.inputs["Vector"])
    mx = nn(m, "ShaderNodeMix"); mx.data_type = 'RGBA'
    mx.inputs["A"].default_value = (*col, 1); mx.inputs["B"].default_value = (col[0] * 0.90, col[1] * 0.66, col[2] * 0.64, 1)
    ln(m, n2.outputs["Fac"], mx.inputs["Factor"])
    at = nn(m, "ShaderNodeAttribute"); at.attribute_name = "red"
    mr = nn(m, "ShaderNodeMix"); mr.data_type = 'RGBA'; mr.inputs["B"].default_value = (0.70, 0.30, 0.27, 1)
    ln(m, at.outputs["Fac"], mr.inputs["Factor"]); ln(m, mx.outputs[2], mr.inputs["A"])
    # pore darkening
    pd = nn(m, "ShaderNodeMapRange"); pd.inputs[1].default_value = 0.0; pd.inputs[2].default_value = 0.12; pd.inputs[3].default_value = 0.78; pd.inputs[4].default_value = 1.0
    ln(m, vo.outputs["Distance"], pd.inputs[0])
    mm = nn(m, "ShaderNodeMix"); mm.data_type = 'RGBA'; mm.blend_type = 'MULTIPLY'; mm.inputs["Factor"].default_value = 1.0
    ln(m, mr.outputs[2], mm.inputs["A"]); ln(m, pd.outputs[0], mm.inputs["B"])
    ln(m, mm.outputs[2], b.inputs["Base Color"])
    # roughness: oilier near the margin ("wet" attribute)
    aw = nn(m, "ShaderNodeAttribute"); aw.attribute_name = "wet"
    rr = nn(m, "ShaderNodeMapRange"); rr.inputs[3].default_value = 0.48; rr.inputs[4].default_value = 0.12
    ln(m, aw.outputs["Fac"], rr.inputs[0])
    rn = nn(m, "ShaderNodeTexNoise"); rn.inputs["Scale"].default_value = 30; ln(m, tc.outputs["Object"], rn.inputs["Vector"])   # oily / dry patches
    rv = nn(m, "ShaderNodeMath"); rv.operation = 'MULTIPLY_ADD'; rv.inputs[1].default_value = 0.22; rv.inputs[2].default_value = -0.11
    ln(m, rn.outputs["Fac"], rv.inputs[0])
    rs = nn(m, "ShaderNodeMath"); rs.operation = 'ADD'; rs.use_clamp = True
    ln(m, rr.outputs[0], rs.inputs[0]); ln(m, rv.outputs[0], rs.inputs[1]); ln(m, rs.outputs[0], b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.45
    return m

def sclera_mat():
    m = newmat("sclera", (0.90, 0.88, 0.86), 0.06); b = _p(m)
    b.inputs["Subsurface Weight"].default_value = 0.5; b.inputs["Subsurface Scale"].default_value = 0.01
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.5, 0.4)
    b.inputs["Coat Weight"].default_value = 1.0; b.inputs["Coat Roughness"].default_value = 0.02
    tc = nn(m, "ShaderNodeTexCoord")
    # veins: thin edges of a distorted voronoi, only away from the front (attribute via object Y)
    mp = nn(m, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, 1)
    ln(m, tc.outputs["Object"], mp.inputs["Vector"])
    dn = nn(m, "ShaderNodeTexNoise"); dn.inputs["Scale"].default_value = 12; dn.inputs["Detail"].default_value = 4
    ln(m, mp.outputs["Vector"], dn.inputs["Vector"])
    vm = nn(m, "ShaderNodeVectorMath"); vm.operation = 'MULTIPLY_ADD'; vm.inputs[1].default_value = (0.04, 0.04, 0.04)
    ln(m, dn.outputs["Color"], vm.inputs[0]); ln(m, mp.outputs["Vector"], vm.inputs[2])
    vo = nn(m, "ShaderNodeTexVoronoi"); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs["Scale"].default_value = 26
    ln(m, vm.outputs[0], vo.inputs["Vector"])
    th = nn(m, "ShaderNodeMapRange"); th.inputs[1].default_value = 0.0; th.inputs[2].default_value = 0.025; th.inputs[3].default_value = 1.0; th.inputs[4].default_value = 0.0
    ln(m, vo.outputs["Distance"], th.inputs[0])
    sp = nn(m, "ShaderNodeSeparateXYZ"); ln(m, tc.outputs["Object"], sp.inputs[0])
    fr = nn(m, "ShaderNodeMapRange"); fr.inputs[1].default_value = -0.105; fr.inputs[2].default_value = -0.05; fr.inputs[3].default_value = 0.0; fr.inputs[4].default_value = 0.9
    ln(m, sp.outputs["Y"], fr.inputs[0])
    mu = nn(m, "ShaderNodeMath"); mu.operation = 'MULTIPLY'
    ln(m, th.outputs[0], mu.inputs[0]); ln(m, fr.outputs[0], mu.inputs[1])
    pink = nn(m, "ShaderNodeMix"); pink.data_type = 'RGBA'
    pink.inputs["A"].default_value = (0.91, 0.90, 0.89, 1); pink.inputs["B"].default_value = (0.85, 0.72, 0.68, 1)
    ln(m, fr.outputs[0], pink.inputs["Factor"])
    mx = nn(m, "ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs["B"].default_value = (0.62, 0.08, 0.07, 1)
    ln(m, mu.outputs[0], mx.inputs["Factor"]); ln(m, pink.outputs[2], mx.inputs["A"])
    ln(m, mx.outputs[2], b.inputs["Base Color"])
    return m

def iris_mat(col=(0.25, 0.42, 0.22)):
    m = newmat("iris", col, 0.35); b = _p(m)
    tc = nn(m, "ShaderNodeTexCoord")
    sp = nn(m, "ShaderNodeSeparateXYZ"); ln(m, tc.outputs["Object"], sp.inputs[0])
    an = nn(m, "ShaderNodeMath"); an.operation = 'ARCTAN2'
    ln(m, sp.outputs["Y"], an.inputs[0]); ln(m, sp.outputs["X"], an.inputs[1])
    vl = nn(m, "ShaderNodeVectorMath"); vl.operation = 'LENGTH'
    cx = nn(m, "ShaderNodeCombineXYZ"); ln(m, sp.outputs["X"], cx.inputs[0]); ln(m, sp.outputs["Y"], cx.inputs[1])
    ln(m, cx.outputs[0], vl.inputs[0])
    rr = nn(m, "ShaderNodeMath"); rr.operation = 'DIVIDE'; rr.inputs[1].default_value = 0.050
    ln(m, vl.outputs["Value"], rr.inputs[0])
    # fibres: noise in (angle*k, r*s) space
    fc = nn(m, "ShaderNodeCombineXYZ")
    a2 = nn(m, "ShaderNodeMath"); a2.operation = 'MULTIPLY'; a2.inputs[1].default_value = 22.0
    ln(m, an.outputs[0], a2.inputs[0]); ln(m, a2.outputs[0], fc.inputs[0])
    r2 = nn(m, "ShaderNodeMath"); r2.operation = 'MULTIPLY'; r2.inputs[1].default_value = 1.6
    ln(m, rr.outputs[0], r2.inputs[0]); ln(m, r2.outputs[0], fc.inputs[1])
    fn = nn(m, "ShaderNodeTexNoise"); fn.inputs["Scale"].default_value = 3.0; fn.inputs["Detail"].default_value = 10; fn.inputs["Roughness"].default_value = 0.65
    ln(m, fc.outputs[0], fn.inputs["Vector"])
    # radial colour ramp: pupil-side amber, mid green, dark limbal ring
    cr = nn(m, "ShaderNodeValToRGB"); e = cr.color_ramp.elements
    e[0].position = 0.28; e[0].color = (0.42, 0.26, 0.07, 1)
    e[1].position = 0.97; e[1].color = (0.03, 0.06, 0.04, 1)
    x = e.new(0.48); x.color = (0.33, 0.45, 0.17, 1)
    y = e.new(0.78); y.color = (*col, 1)
    z = e.new(0.9); z.color = (0.10, 0.20, 0.10, 1)
    ln(m, rr.outputs[0], cr.inputs["Fac"])
    fr = nn(m, "ShaderNodeValToRGB"); fe = fr.color_ramp.elements
    fe[0].position = 0.35; fe[0].color = (0.25, 0.25, 0.25, 1); fe[1].position = 0.7; fe[1].color = (1.6, 1.6, 1.5, 1)
    ln(m, fn.outputs["Fac"], fr.inputs["Fac"])
    mx = nn(m, "ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs["Factor"].default_value = 0.85
    ln(m, cr.outputs["Color"], mx.inputs["A"]); ln(m, fr.outputs["Color"], mx.inputs["B"])
    ln(m, mx.outputs[2], b.inputs["Base Color"])
    bp = nn(m, "ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.8; bp.inputs["Distance"].default_value = 0.002
    ln(m, fn.outputs["Fac"], bp.inputs["Height"]); ln(m, bp.outputs["Normal"], b.inputs["Normal"])
    return m

def glass_mat(name="cornea", ior=1.376, rough=0.0, col=(1, 1, 1)):
    m = newmat(name, col, rough); b = _p(m)
    b.inputs["Transmission Weight"].default_value = 1.0; b.inputs["IOR"].default_value = ior
    return m

def wet_pink_mat(name, col=(0.78, 0.36, 0.34), rough=0.12):
    m = newmat(name, col, rough); b = _p(m)
    b.inputs["Subsurface Weight"].default_value = 0.6; b.inputs["Subsurface Scale"].default_value = 0.01
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.3, 0.25)
    b.inputs["Coat Weight"].default_value = 0.8; b.inputs["Coat Roughness"].default_value = 0.03
    tc = nn(m, "ShaderNodeTexCoord"); nz = nn(m, "ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 140; nz.inputs["Detail"].default_value = 6
    ln(m, tc.outputs["Object"], nz.inputs["Vector"])
    bp = nn(m, "ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.3; bp.inputs["Distance"].default_value = 0.001
    ln(m, nz.outputs["Fac"], bp.inputs["Height"]); ln(m, bp.outputs["Normal"], b.inputs["Normal"])
    return m

def hair_mat(name="lash", col=(0.03, 0.022, 0.018)):
    m = newmat(name, col, 0.38); b = _p(m)
    b.inputs["Coat Weight"].default_value = 0.3
    return m

def crust_mat(dry=1.0):
    """dry=0 wet translucent mucus, 1 dried yellow crust"""
    m = newmat("crust", (lerp(0.88, 0.80, dry), lerp(0.84, 0.59, dry), lerp(0.70, 0.25, dry)), lerp(0.08, 0.55, dry)); b = _p(m)
    b.inputs["Subsurface Weight"].default_value = lerp(0.2, 0.6, dry)
    b.inputs["Subsurface Scale"].default_value = 0.008; b.inputs["Subsurface Radius"].default_value = (1.0, 0.75, 0.4)
    b.inputs["Transmission Weight"].default_value = lerp(0.55, 0.0, dry); b.inputs["IOR"].default_value = 1.36
    b.inputs["Coat Weight"].default_value = lerp(0.9, 0.25, dry); b.inputs["Coat Roughness"].default_value = 0.3   # waxy sheen, not chalk
    tc = nn(m, "ShaderNodeTexCoord")
    vo = nn(m, "ShaderNodeTexVoronoi"); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs["Scale"].default_value = 900
    ln(m, tc.outputs["Object"], vo.inputs["Vector"])
    nz = nn(m, "ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 320; nz.inputs["Detail"].default_value = 12
    ln(m, tc.outputs["Object"], nz.inputs["Vector"])
    ad = nn(m, "ShaderNodeMath"); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.25 * dry
    ln(m, vo.outputs["Distance"], ad.inputs[0]); ln(m, nz.outputs["Fac"], ad.inputs[2])
    bp = nn(m, "ShaderNodeBump"); bp.inputs["Strength"].default_value = lerp(0.2, 0.75, dry); bp.inputs["Distance"].default_value = 0.002
    ln(m, ad.outputs[0], bp.inputs["Height"]); ln(m, bp.outputs["Normal"], b.inputs["Normal"])
    # darker cracks + brown flecks when dry
    cr = nn(m, "ShaderNodeMapRange"); cr.inputs[1].default_value = 0.0; cr.inputs[2].default_value = 0.05
    cr.inputs[3].default_value = 1.0 - 0.18 * dry; cr.inputs[4].default_value = 1.0
    ln(m, vo.outputs["Distance"], cr.inputs[0])
    mm = nn(m, "ShaderNodeMix"); mm.data_type = 'RGBA'; mm.blend_type = 'MULTIPLY'; mm.inputs["Factor"].default_value = 1.0
    mm.inputs["A"].default_value = b.inputs["Base Color"].default_value
    ln(m, cr.outputs[0], mm.inputs["B"]); ln(m, mm.outputs[2], b.inputs["Base Color"])
    return m

# ---------------------------------------------------------------- lid geometry
# aperture corners (x, z): lateral L (frame left), medial M (frame right, nose side)
LX, LZ = -0.114, 0.010
MX, MZ = 0.108, -0.008
HU, HL = 0.050, 0.036          # open heights of upper / lower margin
def margin(s, o_up=1.0, o_lo=1.0, pull=0.0):
    """points of the upper and lower lid margin at param s in [0,1] (lateral->medial)"""
    x = lerp(LX, MX, s); zb = lerp(LZ, MZ, s)
    fu = math.sin(math.pi * s) ** 0.8 * (1.0 + 0.18 * math.sin(math.pi * (s - 0.15)))
    fl = math.sin(math.pi * s) ** 1.05 * (1.0 + 0.10 * math.cos(math.pi * s))
    zc = zb - 0.018 * math.sin(math.pi * s)                   # closed line sits a bit low
    zu = lerp(zc, zb + HU * fu, o_up)
    zl = lerp(zc - 0.001, zb - HL * fl, o_lo) - pull * 0.05 * math.sin(math.pi * s) ** 0.6
    return x, zu, zl

def face_y(x, z):
    """depth (negative = toward camera) of the face around the eye; behind the globe near the lids"""
    y = -0.112
    y -= 0.080 * math.exp(-((z - 0.205) / 0.075) ** 2) * (1 - 0.35 * ss(-0.1, -0.4, x))   # brow ridge
    y -= 0.075 * math.exp(-((z + 0.30) / 0.12) ** 2 - ((x + 0.02) / 0.30) ** 2)            # cheekbone
    y += 0.055 * ss(-0.12, -0.42, x) * (1 - 0.5 * math.exp(-((z - 0.205) / 0.1) ** 2))   # temple falls back
    nz = ss(0.10, -0.50, z)                                                              # nose grows toward its tip
    y -= (0.10 + 0.22 * nz) * math.exp(-((x - 0.29) / (0.10 + 0.03 * nz)) ** 2) * ss(0.12, 0.22, x + 0.05 * nz) * ss(0.30, 0.12, z)   # nose: ridge on the midline
    y -= 0.05 * ss(0.14, 0.24, x) * ss(0.25, 0.05, z)                                     # bridge rises from the inner corner
    y += 0.010 * math.exp(-(((x - 0.15) / 0.04) ** 2 + ((z + 0.005) / 0.04) ** 2))      # inner-corner dip
    return y

def build_lids(o_up=1.0, o_lo=1.0, pull=0.0, NS=140, NT=70, red_amt=0.5):
    """one skin mesh: ring grid from the lid margin out to a big boundary"""
    verts = []; red = []; wet = []
    loop = []   # margin loop: upper L->M then lower M->L
    for i in range(NS + 1):
        s = i / NS; x, zu, zl = margin(s, o_up, o_lo, pull); loop.append((x, zu, 'u', s))
    for i in range(NS - 1, 0, -1):
        s = i / NS; x, zu, zl = margin(s, o_up, o_lo, pull); loop.append((x, zl, 'l', s))
    n = len(loop)
    cx, cz = (LX + MX) / 2, (LZ + MZ) / 2
    oloop = []
    for (x, z, side, s) in loop:
        xo, zuo, zlo = margin(s, 1.0, 1.0, 0.0); oloop.append((xo, zuo if side == 'u' else zlo))
    for j in range(NT + 1):
        t = (j / NT) ** 1.9
        for (x, z, side, s), (xo, zo) in zip(loop, oloop):
            dx, dz = xo - cx, zo - cz; L = math.hypot(dx, dz) + 1e-9
            out = 0.62 / max(abs(dx) / 1.0, abs(dz) / 0.95, 1e-6) * 1.0
            k = 0.62 / max(L, 1e-6)
            ox, oz = cx + dx / L * 0.80, cz + dz / L * 0.95
            X = lerp(x, ox, t); Z = lerp(z, oz, t)
            # lid thickness grows away from margin; first row = posterior edge, sits on the globe
            th = 0.002 + 0.014 * ss(0.0, 0.03, t) + 0.010 * ss(0.03, 0.4, t)
            rr = (R + th) ** 2 - X * X - Z * Z
            ysph = -math.sqrt(max(rr, 0.0)) if rr > 0 else -0.02
            yf = face_y(X, Z)
            w = ss(0.06, 0.45, t)
            if rr <= 0: w = 1.0
            k = 0.012                      # smooth min: lids hug the globe, then follow the face, never a pit
            h = max(0.0, min(1.0, 0.5 + 0.5 * (yf - ysph) / k)); Y = lerp(yf, ysph, h) - k * h * (1 - h)
            Y = lerp(Y, yf, ss(0.55, 1.0, t))
            # upper lid crease fold when open
            if side == 'u':
                cr = math.sin(math.pi * s) ** 0.6
                Y += 0.016 * (0.4 + 0.6 * o_up) * math.exp(-((t - 0.20) / 0.03) ** 2) * cr      # crease groove
                Y -= 0.010 * (0.4 + 0.6 * o_up) * math.exp(-((t - 0.30) / 0.06) ** 2) * cr      # fold of skin above it
            # lower lid: soft under-eye bag
            if side == 'l': Y -= 0.010 * math.exp(-((t - 0.16) / 0.07) ** 2) * math.sin(math.pi * s); Y += 0.006 * math.exp(-((t - 0.33) / 0.05) ** 2) * math.sin(math.pi * s)
            verts.append((X, Y, Z)); red.append(red_amt * 0.6 * math.exp(-t / 0.02) + 0.18 * math.exp(-t / 0.08) * ss(0.75, 1.0, s))
            wet.append(math.exp(-t / 0.025))
    faces = []
    for j in range(NT):
        for i in range(n):
            a = j * n + i; b = j * n + (i + 1) % n; c = (j + 1) * n + (i + 1) % n; d = (j + 1) * n + i
            faces.append((a, d, c, b))
    me = bpy.data.meshes.new("skin"); me.from_pydata(verts, [], faces); me.update()
    for nm, arr in (("red", red), ("wet", wet)):
        at = me.attributes.new(nm, 'FLOAT', 'POINT'); at.data.foreach_set("value", arr)
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new("skin", me); link(ob)
    return ob, loop, n

def margin_point(s, side, o_up, o_lo, pull, depth):
    x, zu, zl = margin(s, o_up, o_lo, pull); z = zu if side == 'u' else zl
    th = 0.002 + depth; rr = (R + th) ** 2 - x * x - z * z
    return Vector((x, -math.sqrt(max(rr, 1e-6)), z))

def lid_margin_rim(o_up, o_lo, pull, mat):
    """rounded lid edge (the grey line + mucocutaneous junction) as tubes along both margins"""
    for side in ('u', 'l'):
        cu = bpy.data.curves.new("rim" + side, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.009; cu.bevel_resolution = 4
        sp = cu.splines.new('POLY'); N = 80; sp.points.add(N)
        for i in range(N + 1):
            s = 0.02 + 0.96 * i / N; p = margin_point(s, side, o_up, o_lo, pull, 0.010)
            sp.points[i].co = (*p, 1); sp.points[i].radius = 0.25 + 0.75 * math.sin(math.pi * s) ** 0.3
        ob = bpy.data.objects.new("rim" + side, cu); ob.data.materials.append(mat); link(ob)

def lashes(o_up, o_lo, pull, mat, seed=3):
    rnd = random.Random(seed)
    cu = bpy.data.curves.new("lashes", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.00075; cu.bevel_resolution = 2
    for side, N, Lmin, Lmax in (('u', 240, 0.030, 0.052), ('l', 70, 0.012, 0.024)):
        for k in range(N):
            s = 0.04 + 0.90 * rnd.random()
            if side == 'u' and s > 0.85 and rnd.random() < 0.6: continue
            base = margin_point(s, side, o_up, o_lo, pull, 0.013)
            # direction: out of the face (-y) then curling up (u) / down (l)
            up = 1 if side == 'u' else -1
            closed = (1 - o_up) if side == 'u' else (1 - o_lo)
            Lh = rnd.uniform(Lmin, Lmax) * (0.55 + 0.45 * math.sin(math.pi * s))
            sp = cu.splines.new('POLY'); M = 10; sp.points.add(M - 1)
            lat = (s - 0.5) * 1.5 + rnd.uniform(-0.18, 0.18); jx = rnd.gauss(0, 0.004); jz = rnd.gauss(0, 0.004)
            for q in range(M):
                u = q / (M - 1)
                # out of the lid toward the camera first, then curling up (upper) / down (lower)
                fwd = (0.80 - 0.45 * u) * u * Lh; lift = up * (0.05 * u + 0.95 * u ** 2.0) * Lh * (1 - 0.5 * closed)
                d = Vector((lat * u * Lh + jx * u * u, -fwd, lift + jz * u * u))
                if side == 'u' and closed > 0.5: d.z = -abs(d.z) * 0.6 - 0.01 * u
                p = base + d
                sp.points[q].co = (*p, 1); sp.points[q].radius = 1.0 - 0.9 * u ** 1.5
    ob = bpy.data.objects.new("lashes", cu); ob.data.materials.append(mat); link(ob); return ob

def brows(mat, seed=5):
    rnd = random.Random(seed)
    cu = bpy.data.curves.new("brow", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0008
    for k in range(900):
        s = rnd.random(); x = lerp(0.17, -0.24, s)
        z = 0.172 + 0.035 * math.sin(math.pi * min(1, s * 1.15)) - 0.015 * s + rnd.gauss(0, 0.010) * (1 - 0.6 * s)
        if s < 0.12 and rnd.random() < 0.5: continue
        y = face_y(x, z) - 0.002
        L = rnd.uniform(0.022, 0.040)
        sp = cu.splines.new('POLY'); sp.points.add(4)
        dirx = -0.9 if s > 0.15 else -0.2; dirz = 0.45 if s > 0.15 else 0.95
        for q in range(5):
            u = q / 4
            p = (x + dirx * L * u, y - 0.012 * math.sin(math.pi * u * 0.8) - 0.004 * u, z + dirz * L * u - 0.01 * u * u)
            sp.points[q].co = (*p, 1); sp.points[q].radius = 1.0 - 0.8 * u
    ob = bpy.data.objects.new("brow", cu); ob.data.materials.append(hair_mat("browhair", (0.05, 0.035, 0.025))); link(ob)

def crust_cluster(c, size, mat, seed=1):
    """dried rheum as it really looks: a waxy, cream-yellow clump of fused soft lumps (not stony plates),
    a few dried crumbs around it and thin mucus strings gluing it to the lid"""
    rnd = random.Random(seed * 7 + 3)
    for k in range(14):        # fused soft lumps: overlapping, smooth, slightly flattened against the skin
        d = Vector((rnd.gauss(0, 0.45), rnd.gauss(0, 0.20), rnd.gauss(0, 0.32)))
        if d.length > 1.0: d = d.normalized() * 1.0
        sz = size * rnd.uniform(0.28, 0.55) * (1.2 - 0.5 * d.length)
        blob("crust%d" % k, c + Vector((d.x * size, d.y * size * 0.6, d.z * size * 0.7)), (sz, sz * rnd.uniform(0.45, 0.7), sz * rnd.uniform(0.6, 0.85)), mat, seed=seed + k, lump=0.42, subdiv=3)
    for k in range(9):         # small dry crumbs scattered at the edge
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-0.05, 0.15), rnd.uniform(-1, 0.2))).normalized() * rnd.uniform(0.9, 1.35)
        sz = size * rnd.uniform(0.06, 0.13)
        blob("ccrumb%d" % k, c + Vector((d.x * size, d.y * size, d.z * size * 0.8)), (sz, sz * 0.8, sz * 0.9), mat, seed=seed + 60 + k, lump=0.45, subdiv=2)
    sm = crust_mat(0.25)       # wetter, translucent mucus strings
    for k in range(2):
        a = Vector((rnd.uniform(-0.6, 0.6), rnd.uniform(-0.3, 0.0), rnd.uniform(0.2, 0.7))) * size
        b = Vector((rnd.uniform(-1.6, 1.6), rnd.uniform(-0.4, 0.1), rnd.uniform(-0.9, -0.2))) * size
        cu = bpy.data.curves.new("mstring%d" % k, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = size * rnd.uniform(0.012, 0.02); cu.bevel_resolution = 3
        sp = cu.splines.new('BEZIER'); sp.bezier_points.add(1)
        for q, (pp, sag) in enumerate(((a, 0.0), (b, 0.0))):
            bp_ = sp.bezier_points[q]; bp_.co = c + pp; bp_.handle_left_type = bp_.handle_right_type = 'AUTO'
        sp.bezier_points[0].radius = 0.8; sp.bezier_points[1].radius = 0.35
        ob = bpy.data.objects.new("mstring%d" % k, cu); link(ob); ob.data.materials.append(sm)

def blob(name, loc, size, mat, seed=1, lump=0.35, subdiv=4):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    off = Vector((seed * 3.1, seed * 1.7, seed * 2.3))
    for v in bm.verts:
        d = v.co.normalized(); n1 = noise.noise(d * 2.2 + off); n2 = noise.noise(d * 6.0 + off) * 0.35
        v.co = Vector((d.x * size[0], d.y * size[1], d.z * size[2])) * (1 + lump * (n1 + n2))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); ob.location = loc; ob.data.materials.append(mat); link(ob); return ob

def eyeball(look=(0.0, 0.0), iris_col=(0.25, 0.42, 0.22)):
    root = bpy.data.objects.new("eyeroot", None); link(root)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=96, radius=R, location=(0, 0, 0))
    sc = bpy.context.active_object; sc.name = "sclera"; sc.data.materials.append(sclera_mat())
    sc.data.transform(Matrix.Rotation(math.pi / 2, 4, 'X'))      # poles on the Y axis: the limbus cut is a clean circle
    bm = bmesh.new(); bm.from_mesh(sc.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.1075], context='VERTS')
    bm.to_mesh(sc.data); bm.free()
    for p in sc.data.polygons: p.use_smooth = True
    # iris disc (slightly concave) + pupil
    bpy.ops.mesh.primitive_circle_add(vertices=128, radius=0.050, fill_type='TRIFAN', location=(0, -0.1, 0), rotation=(math.pi / 2, 0, 0))
    ir = bpy.context.active_object; ir.name = "iris"; ir.data.materials.append(iris_mat(iris_col))
    bpy.ops.mesh.primitive_circle_add(vertices=64, radius=0.015, fill_type='NGON', location=(0, -0.1006, 0), rotation=(math.pi / 2, 0, 0))
    pu = bpy.context.active_object; pu.name = "pupil"; pm = newmat("pupil", (0.0, 0.0, 0.0), 1.0); _p(pm).inputs["Specular IOR Level"].default_value = 0.0; pu.data.materials.append(pm)   # matte: no grey sheen in the pupil
    # cornea cap
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=96, radius=0.078, location=(0, -0.05, 0))
    co = bpy.context.active_object; co.name = "cornea"; co.data.transform(Matrix.Rotation(math.pi / 2, 4, 'X'))
    bm = bmesh.new(); bm.from_mesh(co.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > -0.058], context='VERTS')
    bm.to_mesh(co.data); bm.free(); co.data.materials.append(glass_mat())
    for p in co.data.polygons: p.use_smooth = True
    for o in (sc, ir, pu, co): o.parent = root
    root.rotation_euler = (math.radians(-look[1]), 0, math.radians(look[0]))
    return root

def caruncle(o_up, o_lo, pull):
    m = wet_pink_mat("caruncle", (0.74, 0.30, 0.28), 0.18)
    x, zu, zl = margin(0.97, o_up, o_lo, pull)
    zc = (zu + zl) / 2
    blob("caruncle", (x - 0.004, -0.082 - 0.01 * (1 - max(o_up, 0.3)), zc + 0.002), (0.016, 0.008, 0.015 * max(0.4, o_up)), m, seed=4, lump=0.18, subdiv=4)
    # plica semilunaris: thin pink fold next to it
    blob("plica", (x - 0.020, -0.100, zc), (0.004, 0.005, 0.018 * max(0.4, o_up)), wet_pink_mat("plica", (0.78, 0.42, 0.40), 0.25), seed=7, lump=0.08, subdiv=3)

def puncta(o_up, o_lo, pull, show=True):
    """pale raised papilla with a dark opening on both lid margins, near the inner corner"""
    pm = wet_pink_mat("papilla", (0.88, 0.70, 0.66), 0.22); dm = newmat("hole", (0.015, 0.0, 0.0), 0.5)
    obs = []
    for side in ('u', 'l'):
        s = 0.86 if side == 'u' else 0.85
        sg = 1 if side == 'l' else -1
        p = margin_point(s, side, o_up, o_lo, pull, 0.006) + Vector((0, 0.001, sg * 0.0085))
        blob("papilla" + side, p, (0.0065, 0.0055, 0.0042), pm, seed=11, lump=0.05, subdiv=3)
        q = p + Vector((0, 0.0005, sg * 0.0040))
        bpy.ops.mesh.primitive_circle_add(vertices=24, radius=0.0022, fill_type='NGON', location=q)
        h = bpy.context.active_object; h.name = "punctum" + side
        nrm = Vector((0, 0.35, sg)).normalized()
        h.rotation_euler = nrm.to_track_quat('Z', 'Y').to_euler(); h.data.materials.append(dm)
        obs.append((side, q))
    return obs

def tear_meniscus(o_up, o_lo, pull):
    cu = bpy.data.curves.new("meniscus", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0028
    sp = cu.splines.new('POLY'); N = 60; sp.points.add(N)
    for i in range(N + 1):
        s = 0.05 + 0.9 * i / N; p = margin_point(s, 'l', o_up, o_lo, pull, 0.0005) + Vector((0, 0, 0.003))
        sp.points[i].co = (*p, 1)
    ob = bpy.data.objects.new("meniscus", cu); ob.data.materials.append(glass_mat("tearfilm", 1.336)); link(ob)

def build(o_up=1.0, o_lo=1.0, pull=0.0, look=(0, 0), crust=0.0, crust_dry=1.0, crumbs=0, night=False, seed=1):
    skin, loop, n = build_lids(o_up, o_lo, pull)
    skin.data.materials.append(skin_mat())
    sub = skin.modifiers.new("sub", 'SUBSURF'); sub.levels = 1; sub.render_levels = 1
    eyeball(look)
    rimm = wet_pink_mat("rim", (0.66, 0.38, 0.32), 0.32)
    if o_up > 0.15: lid_margin_rim(o_up, o_lo, pull, rimm)
    lashes(o_up, o_lo, pull, hair_mat())
    brows(None)
    caruncle(o_up, o_lo, pull)
    pts = puncta(o_up, o_lo, pull)
    blob("lcanthus", (LX + 0.006, -0.050, LZ), (0.010, 0.022, 0.005 + 0.004 * o_up), wet_pink_mat("lcan", (0.55, 0.26, 0.24), 0.3), seed=9, lump=0.1, subdiv=3)
    if o_up > 0.15: tear_meniscus(o_up, o_lo, pull)
    cm = crust_mat(crust_dry)
    if crust > 0:
        x, zu, zl = margin(0.985, o_up, o_lo, pull)
        cy = -0.090 if o_up > 0.3 else -0.128
        crust_cluster(Vector((x - 0.006, cy - 0.002, (zu + zl) / 2 - 0.003)), 0.016 * crust, cm, seed)
    rnd = random.Random(seed + 20)
    for k in range(crumbs):
        s = rnd.uniform(0.35, 0.95); p = margin_point(s, 'l', o_up, o_lo, pull, 0.018) + Vector((0, -0.004, -0.004))
        sz = rnd.uniform(0.0018, 0.0038)
        blob("crumb%d" % k, p, (sz, sz * 0.8, sz * 0.9), cm, seed=seed + k, lump=0.6, subdiv=2)
    return pts


# ---------------------------------------------------------------- finger (real finger builder, 10x)
def finger(tip, base, up=(0, -1, 0), name="finger"):
    import os as _o
    ns = {"bpy": bpy, "bmesh": bmesh, "math": math, "random": random, "Vector": Vector}
    here = _o.path.dirname(_o.path.abspath(__file__))
    src = open(_o.path.join(here, "..", "rice", "lib.py")).read()
    a = src.index("def mat("); b = src.index("def put(")
    exec(src[a:b], ns)
    ns["link"] = lambda o: link(o)
    src2 = open(_o.path.join(here, "..", "eye", "finger_lib.py")).read()
    exec(src2, ns)
    ns["SKIN"] = ns["skin_mat"]("fingerskin", col=(0.72, 0.48, 0.38), scale=1400, st=0.9, sss=0.25, rough=0.52, lines=0.8, wrinkle=0.4)
    tip = Vector(tip) / 10; base = Vector(base) / 10
    obs = ns["finger_obj"](name, base, tip, r0=0.0098, r1=0.0086, up=up, curl=0.002)
    for o in obs:
        o.scale = (8.5, 8.5, 8.5)
        for ms in o.material_slots:
            if ms.material and "nail" in ms.material.name:
                b = ms.material.node_tree.nodes["Principled BSDF"]; b.inputs["Coat Weight"].default_value = 0.15; b.inputs["Roughness"].default_value = 0.38
    return obs
