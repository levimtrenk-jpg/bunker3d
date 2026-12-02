"""Blender scenes for the swallowed-gum short.
usage: gum.py SHOT OUT.png RES SAMPLES     (env: T = 0..1 inside the shot, FRAME)
Glossy rounded 3D, faceless figure, soft light. Every shot moves.
"""
import bpy, bmesh, math, os, sys, random
from mathutils import Vector

random.seed(11)
HERE = os.path.dirname(os.path.abspath(__file__))
SH = sys.argv[1]
OUT = sys.argv[2]
RES = int(sys.argv[3]) if len(sys.argv) > 3 else 45
SMP = int(sys.argv[4]) if len(sys.argv) > 4 else 10
T = float(os.environ.get("T", "0"))

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene

ease = lambda u: u * u * (3 - 2 * u)
clamp = lambda v, a=0.0, b=1.0: max(a, min(b, v))
lerp = lambda a, b, u: a + (b - a) * u
lerpv = lambda a, b, u: tuple(p + (q - p) * u for p, q in zip(a, b))
# eased ramp from a to b over the window [u0,u1] of T
def ramp(u0, u1, a=0.0, b=1.0, u=None):
    u = T if u is None else u
    return lerp(a, b, ease(clamp((u - u0) / max(1e-6, u1 - u0))))

# ------------------------------------------------------------------ palette
PINK   = (0.95, 0.28, 0.50)
PINK_D = (0.80, 0.28, 0.42)
TAR    = (0.11, 0.065, 0.042)
ACID   = (0.72, 0.84, 0.22)
RED    = (0.88, 0.16, 0.19)
GREEN  = (0.16, 0.76, 0.44)
YEL    = (1.00, 0.81, 0.20)
SHELL  = (0.50, 0.62, 0.76)
ORGAN  = (0.90, 0.42, 0.35)
ORGAN2 = (0.94, 0.54, 0.45)
SKIN   = (0.98, 0.76, 0.60)
SHIRT  = (0.26, 0.52, 0.76)
PANTS  = (0.22, 0.26, 0.34)
BLUE_EYE = (0.22, 0.56, 0.86)


# ------------------------------------------------------------------ helpers
def new_mat(name, col=(0.5, 0.5, 0.5), rough=0.35, metal=0.0, **kw):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    for k, v in kw.items():
        k = k.replace("_", " ")
        if k in b.inputs:
            sock = b.inputs[k]
            if isinstance(v, (tuple, list)):
                try:
                    want = len(sock.default_value)
                except TypeError:
                    want = len(v)
                v = tuple(v)[:want] + (1,) * max(0, want - len(v))
            sock.default_value = v
    return m


def glossy(name, col, rough=0.28, coat=0.6, **kw):
    return new_mat(name, col, rough, Coat_Weight=coat, Coat_Roughness=0.08, **kw)


def translucent(name, col, alpha=0.22):
    m = glossy(name, col, 0.14, 0.9)
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = alpha
    m.blend_method = 'BLEND' if hasattr(m, "blend_method") else m.blend_method
    return m


def emissive(name, col, strength=3.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    for x in list(n):
        n.remove(x)
    out = n.new("ShaderNodeOutputMaterial")
    em = n.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*col, 1)
    em.inputs["Strength"].default_value = strength
    l.new(em.outputs[0], out.inputs["Surface"])
    return m


def nodes_of(m):
    return m.node_tree.nodes, m.node_tree.links


def add_bump(m, scale=200, strength=0.12, detail=6):
    n, l = nodes_of(m)
    b = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord")
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    bp = n.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = strength
    l.new(tc.outputs["Object"], nz.inputs["Vector"])
    l.new(nz.outputs["Fac"], bp.inputs["Height"])
    l.new(bp.outputs["Normal"], b.inputs["Normal"])
    return nz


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
    o.location, o.rotation_euler = loc, rot
    if bevel > 0:
        bv = o.modifiers.new("bv", 'BEVEL')
        bv.width, bv.segments, bv.limit_method = bevel, 4, 'ANGLE'
        for p in o.data.polygons:
            p.use_smooth = True
    return o


def sphere(name, loc, r, mat, scale=(1, 1, 1), seg=32, rings=20, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    o = obj_from_bm(name, bm, mat)
    o.location, o.scale, o.rotation_euler = loc, scale, rot
    return o


def cyl(name, p1, p2, r, mat, seg=24, caps=True):
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=caps, segments=seg, radius1=r, radius2=r, depth=max(1e-4, d.length))
    o = obj_from_bm(name, bm, mat)
    o.location = (p1 + p2) / 2
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    return o


def capsule(name, p1, p2, r, mat, seg=24):
    o = cyl(name, p1, p2, r, mat, seg)
    sphere(name + "_a", p1, r, mat, seg=seg, rings=14)
    sphere(name + "_b", p2, r, mat, seg=seg, rings=14)
    return o


def tube(name, pts, r, mat, seg=18, taper=None):
    """sweep a circular profile along a polyline"""
    bm = bmesh.new()
    rings = []
    n = len(pts)
    for i, p in enumerate(pts):
        p = Vector(p)
        d = (Vector(pts[min(i + 1, n - 1)]) - Vector(pts[max(i - 1, 0)]))
        if d.length < 1e-7:
            d = Vector((0, 0, 1))
        d.normalize()
        up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
        a = d.cross(up).normalized()
        b = d.cross(a).normalized()
        rr = r * (taper(i / max(1, n - 1)) if taper else 1.0)
        rings.append([bm.verts.new(p + a * (rr * math.cos(2 * math.pi * j / seg)) + b * (rr * math.sin(2 * math.pi * j / seg))) for j in range(seg)])
    for i in range(n - 1):
        for j in range(seg):
            k = (j + 1) % seg
            bm.faces.new((rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j]))
    o = obj_from_bm(name, bm, mat)
    return o


def half_shell(name, centre, scale, mat, keep_far=True, seg=64, rings=40, cut_z=None):
    """half of an ellipsoid cut at the y plane — the cutaway body.
    cut_z (local) trims the bottom flat so the rim reads as a clean window edge."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                           plane_co=(0, 0, 0), plane_no=(0, 1, 0),
                           clear_outer=not keep_far, clear_inner=keep_far)
    if cut_z is not None:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                               plane_co=(0, 0, cut_z), plane_no=(0, 0, 1), clear_inner=True)
    o = obj_from_bm(name, bm, mat)
    o.location = centre
    return o


def add_camera(pos, look, lens=35, fstop=4.0, focus=None):
    cd = bpy.data.cameras.new("cam")
    cd.lens = lens
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop
    cd.dof.focus_distance = focus if focus else (Vector(pos) - Vector(look)).length
    o = bpy.data.objects.new("cam", cd)
    S.collection.objects.link(o)
    o.location = pos
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = (Vector(pos) - Vector(look)).to_track_quat('Z', 'Y')
    S.camera = o
    return o


def cam(p0, p1, l0, l1, lens=35, fstop=4.0, u=None):
    u = ease(T) if u is None else u
    add_camera(lerpv(p0, p1, u), lerpv(l0, l1, u), lens=lens, fstop=fstop)


def area(loc, look, energy, size=3.0, col=(1, 1, 1)):
    ld = bpy.data.lights.new("a", 'AREA')
    ld.size, ld.energy, ld.color = size, energy, col
    o = bpy.data.objects.new("a", ld)
    S.collection.objects.link(o)
    o.location = loc
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = (Vector(loc) - Vector(look)).to_track_quat('Z', 'Y')
    return o


def world_bg(top=(0.16, 0.20, 0.28), bot=(0.05, 0.06, 0.09), strength=1.0):
    w = bpy.data.worlds.new("w")
    S.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    for x in list(n):
        n.remove(x)
    out = n.new("ShaderNodeOutputWorld")
    bg = n.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    ramp_n = n.new("ShaderNodeValToRGB")
    ramp_n.color_ramp.elements[0].color = (*bot, 1)
    ramp_n.color_ramp.elements[1].color = (*top, 1)
    sep = n.new("ShaderNodeSeparateXYZ")
    tc = n.new("ShaderNodeTexCoord")
    mr = n.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -0.6
    mr.inputs["From Max"].default_value = 0.9
    l.new(tc.outputs["Generated"], sep.inputs[0])
    l.new(sep.outputs["Z"], mr.inputs["Value"])
    l.new(mr.outputs["Result"], ramp_n.inputs["Fac"])
    l.new(ramp_n.outputs["Color"], bg.inputs["Color"])
    l.new(bg.outputs[0], out.inputs[0])


def studio(warm=True, floor_col=(0.14, 0.17, 0.23), key=900, backdrop=True):
    """soft 3-point light + seamless backdrop — the OUT look"""
    world_bg((0.17, 0.21, 0.30) if warm else (0.10, 0.14, 0.22), (0.04, 0.05, 0.08), 0.9)
    if backdrop:
        fm = glossy("floor", floor_col, 0.42, 0.25)
        box("floor", (26, 26, 0.3), (0, 0, -0.15), fm)
        bw = glossy("bwall", (0.10, 0.13, 0.19), 0.7, 0.0)
        # curved seamless join
        c = cyl("cove", (-13, 3.0, 1.45), (13, 3.0, 1.45), 1.45, bw, seg=48, caps=False)
        c.rotation_mode = 'XYZ'
        box("bwall", (26, 0.3, 14), (0, 4.3, 7.0), bw)
    area((-3.2, -3.4, 4.2), (0, 0, 1.0), key, 5.0, (1.0, 0.95, 0.88))
    area((4.0, -2.0, 2.2), (0, 0, 1.0), key * 0.32, 4.0, (0.80, 0.88, 1.0))
    area((1.2, 4.0, 3.2), (0, 0, 1.2), key * 0.42, 3.0, (0.75, 0.85, 1.0))


def inner_light(centre=(0, 0, 0.4), energy=240):
    """soft warm light inside the body for the cutaway shots"""
    S.view_settings.exposure = -0.10
    world_bg((0.09, 0.12, 0.18), (0.03, 0.04, 0.06), 0.8)
    area((-1.6, -2.0, 1.9), centre, energy, 3.0, (1.0, 0.93, 0.86))
    area((1.8, -1.4, 1.0), centre, energy * 0.40, 2.5, (0.80, 0.88, 1.0))
    area((0.0, 2.2, 1.4), centre, energy * 0.45, 2.0, (1.0, 0.72, 0.62))


# ------------------------------------------------------------------ builders
def gum_mat(dark=False, glow=0.0):
    m = glossy("gum", PINK_D if dark else PINK, 0.22, 0.85)
    if glow > 0:
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value = (*PINK, 1)
        b.inputs["Emission Strength"].default_value = glow
    add_bump(m, 420, 0.05)
    return m


def gum_piece(name, loc, r=0.055, mat=None, rot=(0, 0, 0), squash=0.78):
    return sphere(name, loc, r, mat or gum_mat(), scale=(1.15, 1.0, squash), rot=rot, seg=26, rings=16)


def figure(base=(0, 0, 0), arm_lift=0.0, head_tilt=0.0, shell=False, gap=0.0):
    """faceless rounded figure. shell=True builds the far half only (cutaway)."""
    bx, by, bz = base
    sk = glossy("skin", SKIN, 0.40, 0.3)
    sh = glossy("shirt", SHIRT, 0.48, 0.25)
    pa = glossy("pants", PANTS, 0.55, 0.2)
    # legs
    for s in (-1, 1):
        capsule("leg%d" % s, (bx + 0.085 * s, by, bz + 0.44), (bx + 0.095 * s, by, bz + 0.06), 0.070, pa, 20)
        sphere("shoe%d" % s, (bx + 0.10 * s, by - 0.04, bz + 0.045), 0.075, pa, (1.0, 1.5, 0.6), seg=20, rings=12)
    # torso
    if shell:
        body_shell(base, gap)
    else:
        sphere("torso", (bx, by, bz + 0.72), 1.0, sh, (0.232, 0.168, 0.335), seg=36, rings=24)
    # arms: elbow bends out and up as arm_lift rises (a shrug, not a T-pose)
    for s in (-1, 1):
        sh_z = bz + 0.95 + 0.035 * arm_lift
        a0 = (bx + 0.205 * s, by, sh_z)
        ang = math.radians(26 + 88 * arm_lift) * s
        el = (bx + 0.205 * s + 0.165 * math.sin(ang), by - 0.025, sh_z - 0.165 * math.cos(ang))
        ang2 = math.radians(26 + 150 * arm_lift) * s
        a1 = (el[0] + 0.150 * math.sin(ang2), by - 0.055 - 0.03 * arm_lift, el[2] - 0.150 * math.cos(ang2))
        capsule("arm%d" % s, a0, el, 0.052, sh, 16)
        sphere("elb%d" % s, el, 0.050, sh, seg=16, rings=10)
        capsule("fore%d" % s, el, a1, 0.046, sk, 16)
        sphere("hand%d" % s, a1, 0.055, sk, (1.1, 0.8, 1.0), seg=18, rings=12)
    # head
    hz = bz + 1.145
    nk = capsule("neck", (bx, by, bz + 1.00), (bx, by, hz - 0.055), 0.044, sk, 16)
    h = sphere("head", (bx, by, hz), 0.118, sk, (1.0, 0.95, 1.08), seg=32, rings=22)
    h.rotation_euler = (math.radians(-18 * head_tilt), 0, 0)
    hr = sphere("hair", (bx, by + 0.010, hz + 0.030), 0.113, glossy("hair", (0.17, 0.12, 0.10), 0.5, 0.4), (1.04, 1.0, 0.92), seg=28, rings=18)
    hr.rotation_euler = h.rotation_euler
    return (bx, by, bz)


def body_shell(base=(0, 0, 0), gap=0.0):
    """translucent blue-grey front-half-removed torso shell"""
    bx, by, bz = base
    m = translucent("shellmat", SHELL, 0.20)
    far = half_shell("shell_far", (bx, by, bz + 0.72), (0.232, 0.168, 0.335), m, keep_far=True, cut_z=-0.225)
    # hips close the bottom of the cutaway window (far half only — nothing blocks the view)
    half_shell("hips", (bx, by, bz + 0.47), (0.180, 0.128, 0.108),
               glossy("hipm", PANTS, 0.52, 0.2), keep_far=True, seg=40, rings=26)
    if gap < 0.999:
        near = half_shell("shell_near", (bx - gap * 1.05, by - gap * 0.06, bz + 0.72 - gap * 0.18),
                          (0.232, 0.168, 0.335), glossy("shirt_n", SHIRT, 0.48, 0.25), keep_far=False,
                          cut_z=-0.225)
        near.rotation_euler = (0, 0, -gap * 0.5)
    # cut rim catches the light
    rim = glossy("rim", (0.80, 0.86, 0.94), 0.2, 0.8)
    t = tube("rimring", [(bx + 0.232 * math.cos(a), by, bz + 0.72 + 0.335 * math.sin(a)) for a in
                         [math.pi * i / 48 for i in range(97)]], 0.006, rim, seg=10)
    return far


def intestine_path(base=(0, 0, 0), n=160):
    """coiled path from the stomach exit downwards; returns a list of points"""
    bx, by, bz = base
    pts = []
    for i in range(n):
        s = i / (n - 1)
        turns = 1.85
        rad = lerp(0.145, 0.090, s)
        a = 2 * math.pi * turns * s - math.pi * 0.35
        x = bx + rad * math.cos(a)
        y = by + 0.055 * math.sin(a) + 0.012
        z = bz + lerp(0.80, 0.585, s) - 0.012 * math.sin(4 * math.pi * s)
        pts.append((x, y, z))
    return pts


def stomach(base=(0, 0, 0), fill=1.0, alpha=1.0):
    bx, by, bz = base
    m = glossy("stom", ORGAN, 0.30, 0.7, Alpha=alpha)
    o = sphere("stomach", (bx - 0.015, by + 0.012, bz + 0.90), 1.0, m, (0.105, 0.072, 0.082), seg=32, rings=22)
    o.rotation_euler = (0, math.radians(14), math.radians(-10))
    tube("oeso", [(bx, by + 0.01, bz + 1.12 - 0.05 * i) for i in range(5)], 0.024,
         glossy("oes", ORGAN2, 0.4, 0.4, Alpha=alpha), seg=14)
    if fill > 0:
        am = glossy("acid", ACID, 0.10, 0.9)
        a = sphere("acidpool", (bx - 0.015, by + 0.012, bz + 0.862), 1.0, am,
                   (0.090, 0.060, 0.040 * fill), seg=28, rings=16)
    return o


def bread(loc, dissolve=0.0):
    """a slice of bread that shrinks and crumbles away"""
    k = clamp(1.0 - dissolve)
    if k <= 0.02:
        return None
    m = glossy("bread", (0.86, 0.68, 0.42), 0.72, 0.1)
    add_bump(m, 300, 0.35)
    b = box("bread", (0.052 * k, 0.015 * k, 0.050 * k), loc, m, bevel=0.007 * k,
            rot=(0.3, 0.6 * dissolve * 3, 0.2))
    for i in range(5):
        if dissolve > 0.15 + 0.1 * i:
            sphere("crumb%d" % i, (loc[0] + 0.03 * math.cos(i * 2.1), loc[1] + 0.012 * math.sin(i * 1.7),
                                   loc[2] - 0.015 - 0.012 * i), 0.005 * k + 0.002, m, seg=10, rings=7)
    return b


def gum_blob(loc, r=0.075):
    """several pieces fused into one lump — the blockage"""
    m = gum_mat(glow=0.5)
    o = sphere("blob", loc, r, m, (1.25, 0.85, 0.95), seg=28, rings=18)
    for i in range(6):
        a = i * 1.05
        sphere("blobp%d" % i, (loc[0] + r * 0.72 * math.cos(a), loc[1] + r * 0.30 * math.sin(a * 1.6),
                               loc[2] + r * 0.52 * math.sin(a)), r * 0.46, m, seg=16, rings=10)
    return o


def mud_ground(z=0.0, wet=1.0, size=5.0):
    m = glossy("mud", (0.075, 0.056, 0.038), lerp(0.60, 0.20, wet), lerp(0.1, 0.8, wet))
    add_bump(m, 24, 0.55, 8)
    return box("mud", (size, size, 0.3), (0, 0, z - 0.15), m)


def dna_helix(centre=(0, 0, 1.0), h=1.05, r=0.16, turns=2.1, build=1.0):
    a_m = glossy("dnaA", (0.30, 0.68, 0.95), 0.25, 0.8)
    b_m = glossy("dnaB", YEL, 0.25, 0.8)
    rung = glossy("rung", (0.85, 0.89, 0.95), 0.3, 0.6)
    n = 46
    top = int(n * clamp(build))
    cx, cy, cz = centre
    for i in range(top):
        s = i / (n - 1)
        a = 2 * math.pi * turns * s
        z = cz - h / 2 + h * s
        p1 = (cx + r * math.cos(a), cy + r * math.sin(a), z)
        p2 = (cx - r * math.cos(a), cy - r * math.sin(a), z)
        sphere("d1_%d" % i, p1, 0.022, a_m, seg=12, rings=8)
        sphere("d2_%d" % i, p2, 0.022, b_m, seg=12, rings=8)
        if i % 2 == 0:
            cyl("r_%d" % i, p1, p2, 0.008, rung, seg=8)


def head_portrait(loc, grow=1.0, eyes=1.0):
    k = clamp(grow)
    if k < 0.02:
        return
    sk = glossy("pskin", SKIN, 0.40, 0.3)
    sphere("phead", loc, 0.20 * k, sk, (1.0, 0.95, 1.06), seg=32, rings=22)
    sphere("phair", (loc[0], loc[1] + 0.016 * k, loc[2] + 0.062 * k), 0.191 * k,
           glossy("phair", (0.26, 0.17, 0.10), 0.5, 0.4), (1.03, 1.0, 0.80), seg=28, rings=18)
    if eyes > 0.02:
        em = glossy("eye", BLUE_EYE, 0.08, 1.0, Emission_Color=BLUE_EYE, Emission_Strength=0.6 * eyes)
        wm = glossy("eyew", (0.95, 0.96, 0.98), 0.1, 0.9)
        for s in (-1, 1):
            p = (loc[0] + 0.072 * s * k, loc[1] - 0.175 * k, loc[2] + 0.022 * k)
            sphere("ew%d" % s, p, 0.034 * k * eyes, wm, seg=16, rings=10)
            sphere("ei%d" % s, (p[0], p[1] - 0.018 * k, p[2]), 0.021 * k * eyes, em, seg=16, rings=10)


def setup_render(w=1620, h=2880):
    S.render.engine = 'CYCLES'
    S.cycles.device = 'CPU'
    S.cycles.samples = SMP
    S.cycles.use_denoising = True
    S.cycles.max_bounces = 6
    S.cycles.diffuse_bounces = 3
    S.cycles.glossy_bounces = 3
    S.cycles.transmission_bounces = 4
    S.cycles.volume_bounces = 0
    S.cycles.caustics_reflective = False
    S.cycles.caustics_refractive = False
    S.cycles.sample_clamp_indirect = 8
    S.cycles.blur_glossy = 1.5
    S.render.resolution_x, S.render.resolution_y = w, h
    S.render.resolution_percentage = RES
    S.view_settings.view_transform = 'AgX'
    S.view_settings.look = 'AgX - Medium High Contrast'
    S.view_settings.exposure = 0.25
    S.render.image_settings.file_format = 'PNG'
    S.render.image_settings.color_depth = '8'
    S.render.threads_mode = 'AUTO'


setup_render()

# =================================================================== SHOTS
if SH == "class":
    # a desk behind, a figure front and centre, the gum goes in. Camera pushes in, drifts right.
    studio(key=1100, floor_col=(0.16, 0.19, 0.25))
    swallow = ease(clamp((T - 0.30) / 0.22))
    figure((0, 0, 0), arm_lift=0.16 * (1 - swallow), head_tilt=0.9 * math.sin(math.pi * swallow))
    wd = glossy("desk", (0.52, 0.36, 0.22), 0.44, 0.35)
    box("desktop", (1.15, 0.58, 0.05), (-1.08, 0.62, 0.74), wd, bevel=0.012)
    for sx, sy in ((-1.58, 0.38), (-0.60, 0.38), (-1.58, 0.86), (-0.60, 0.86)):
        box("dleg", (0.05, 0.05, 0.72), (sx, sy, 0.36), glossy("dlegm", (0.30, 0.33, 0.40), 0.4, 0.3))
    if swallow < 0.98:
        p0 = (0.26, -0.26, 0.86)
        p1 = (0.02, -0.08, 1.10)
        gum_piece("gum", lerpv(p0, p1, ease(clamp(T / 0.30))), 0.036, rot=(T * 5, T * 3, 0))
    cam((-0.42, -2.70, 1.08), (0.30, -2.15, 0.98), (0, 0, 0.78), (0, 0, 0.86), lens=40, fstop=3.2)

elif SH == "slice":
    # a plane of light sweeps through; the near half slides off; the camera moves in on the throat
    inner_light((0, 0, 0.90), 320)
    figure((0, 0, 0), shell=True, gap=clamp((T - 0.15) / 0.55))
    stomach((0, 0, 0), fill=1.0, alpha=0.55)
    tube("gut", intestine_path((0, 0, 0)), 0.030, glossy("gutm", ORGAN2, 0.36, 0.6, Alpha=0.80), seg=14)
    gum_piece("gum", (0.0, -0.01, 1.06 - 0.12 * ease(T)), 0.030, gum_mat(glow=0.6))
    if T < 0.42:
        pl = box("slicepl", (0.95, 0.95, 0.004), (0, -0.34 + 0.74 * ease(clamp(T / 0.34)), 0.72),
                 emissive("slm", (0.86, 0.94, 1.0), 10.0 * (1 - clamp(T / 0.42))))
        pl.rotation_euler = (math.pi / 2, 0, 0)
    cam((0.08, -2.10, 1.34), (0.02, -1.40, 1.10), (0, 0, 0.88), (-0.02, 0, 0.86), lens=40, fstop=4.0)

elif SH == "stretch":
    # gum pulled like rubber between two grips; camera orbits round it
    studio(key=1000)
    pull = 0.18 + 0.17 * ease(clamp(T / 0.65))
    gm = gum_mat()
    pts = []
    for i in range(41):
        s_ = i / 40
        x = lerp(-pull, pull, s_)
        z = 1.0 - 0.075 * math.sin(math.pi * s_) * (1.0 - 0.5 * ease(clamp(T / 0.65)))
        pts.append((x, 0.0, z))
    tube("strand", pts, 0.047, gm, seg=20, taper=lambda s_: 0.5 + 0.5 * math.sin(math.pi * s_) ** 0.6)
    grip = glossy("grip", (0.80, 0.84, 0.90), 0.3, 0.7)
    for s_ in (-1, 1):
        sphere("grip%d" % s_, (s_ * (pull + 0.030), 0, 1.0), 0.066, grip, (1.0, 1.0, 0.82), seg=24, rings=14)
    a = lerp(math.radians(-32), math.radians(20), ease(T))
    d = lerp(1.52, 1.28, ease(T))
    add_camera((d * math.sin(a), -d * math.cos(a), lerp(1.30, 1.06, ease(T))), (0, 0, 1.00), lens=38, fstop=2.6)

elif SH == "stomach":
    # inside: acid, bread dissolving, gum untouched. Camera pushes into the stomach.
    inner_light((0, 0, 0.90), 340)
    figure((0, 0, 0), shell=True, gap=1.0)
    stomach((0, 0, 0), fill=1.0, alpha=0.55)
    tube("gut", intestine_path((0, 0, 0)), 0.030, glossy("gutm", ORGAN2, 0.36, 0.6, Alpha=0.80), seg=14)
    bread((-0.046, -0.022, 0.876), dissolve=clamp(T * 1.45))
    wob = 0.004 * math.sin(T * 14)
    gum_piece("gum", (0.030, -0.022, 0.874 + wob), 0.032, gum_mat(glow=0.55), rot=(0.4 + T, 0.2, 0.3))
    for i in range(7):
        s_ = (T * 0.9 + i * 0.137) % 1.0
        sphere("bub%d" % i, (-0.06 + 0.022 * i, -0.02 + 0.012 * math.sin(i * 2.0), 0.845 + 0.055 * s_),
               0.004 + 0.003 * (1 - s_), glossy("bubm", (0.85, 0.92, 0.6), 0.1, 1.0), seg=10, rings=7)
    cam((0.16, -0.92, 1.02), (0.05, -0.47, 0.955), (0.0, 0, 0.82), (-0.015, 0, 0.898), lens=40, fstop=2.6)

elif SH == "intestine":
    # travel along the gut with the gum
    inner_light((0, 0, 0.65), 320)
    figure((0, 0, 0), shell=True, gap=1.0)
    stomach((0, 0, 0), fill=0.7, alpha=0.5)
    P = intestine_path((0, 0, 0), 200)
    tube("gut", P, 0.032, glossy("gutm", ORGAN2, 0.36, 0.6, Alpha=0.58), seg=16)
    i = int(clamp(ease(T)) * (len(P) - 1))
    g = P[i]
    gum_piece("gum", g, 0.027, gum_mat(glow=0.7), rot=(T * 7, T * 4, T * 2))
    d = lerp(0.86, 0.60, ease(T))
    add_camera((g[0] * 0.30, -d, g[2] + 0.085), (g[0] * 0.45, 0.0, g[2]), lens=38, fstop=2.6)

elif SH == "numbers":
    # clean stage, one piece of gum, slow drift — the numbers are drawn on top
    studio(key=950, floor_col=(0.13, 0.17, 0.24))
    cyl("plinth", (0, 0, 0.0), (0, 0, 0.26), 0.30, glossy("plinth", (0.20, 0.25, 0.33), 0.35, 0.5), seg=48)
    gum_piece("gum", (0, 0, 0.36 + 0.012 * math.sin(T * 5)), 0.105, rot=(0.3 + T * 0.8, T * 0.5, 0.2))
    cam((0.26, -1.22, 0.70), (-0.18, -1.08, 0.60), (0, 0, 0.36), (0, 0, 0.35), lens=44, fstop=2.8)

elif SH == "pile":
    # ten pieces heaped up; camera orbits and pushes in
    studio(key=1000, floor_col=(0.15, 0.13, 0.17))
    cyl("plate", (0, 0, 0.0), (0, 0, 0.09), 0.46, glossy("plate", (0.24, 0.26, 0.32), 0.3, 0.6), seg=48)
    gm = gum_mat()
    random.seed(4)
    placed = [(0, 0, 0.135), (0.085, 0.03, 0.135), (-0.082, 0.045, 0.135), (0.02, -0.09, 0.135),
              (-0.05, -0.07, 0.135), (0.10, -0.05, 0.135), (0.042, 0.075, 0.22), (-0.045, 0.02, 0.225),
              (0.0, -0.035, 0.225), (0.005, 0.015, 0.305)]
    for i, p in enumerate(placed):
        gum_piece("g%d" % i, p, 0.052, gm, rot=(random.uniform(0, 3), random.uniform(0, 3), random.uniform(0, 3)))
    a = lerp(math.radians(-26), math.radians(24), ease(T))
    d = lerp(1.05, 0.82, ease(T))
    add_camera((d * math.sin(a), -d * math.cos(a), lerp(0.62, 0.44, ease(T))), (0, 0, 0.19), lens=48, fstop=2.4)

elif SH == "jam":
    # the gut narrows where the lump sits; camera pushes in on the blockage
    inner_light((0, 0, 0.62), 320)
    figure((0, 0, 0), shell=True, gap=1.0)
    stomach((0, 0, 0), fill=0.55, alpha=0.5)
    P = intestine_path((0, 0, 0), 200)
    jam_i = 112
    jp = P[jam_i]
    def tp(s_):
        d_ = abs(s_ - jam_i / 199.0)
        return 1.0 + 0.85 * math.exp(-(d_ / 0.045) ** 2)
    tube("gut", P, 0.032, glossy("gutm", ORGAN2, 0.36, 0.6, Alpha=0.58), seg=16, taper=tp)
    gum_blob(jp, 0.048)
    for i, k in enumerate((86, 94, 102)):
        q = P[k]
        gum_piece("inq%d" % i, q, 0.018, gum_mat(glow=0.6), rot=(T * 3 + i, i, 0))
    d = lerp(0.78, 0.36, ease(T))
    ang = lerp(math.radians(-14), math.radians(11), ease(T))
    add_camera((jp[0] + d * math.sin(ang), jp[1] - d * math.cos(ang), jp[2] + lerp(0.17, 0.07, ease(T))),
               jp, lens=40, fstop=2.4)

elif SH == "shrug":
    # relief: the figure shrugs, camera eases back
    studio(key=1100, floor_col=(0.13, 0.19, 0.22))
    lift = ease(clamp((T - 0.10) / 0.40))
    figure((0, 0, 0), arm_lift=lift, head_tilt=0.10 * lift)
    gum_piece("gum", (0.52, -0.40, 0.055 + 0.015 * math.sin(T * 6)), 0.038, rot=(T, 0.4, 0.2))
    cam((0.06, -2.25, 1.00), (-0.14, -2.85, 1.10), (0, 0, 0.80), (0, 0, 0.78), lens=40, fstop=3.2)

elif SH == "mud":
    # the tar-dark lump falls into Danish mud
    world_bg((0.14, 0.16, 0.19), (0.03, 0.035, 0.04), 0.7)
    area((-1.8, -2.2, 2.2), (0, 0, 0.1), 300, 3.5, (1.0, 0.92, 0.80))
    area((2.0, -1.2, 1.0), (0, 0, 0.1), 95, 2.5, (0.76, 0.84, 1.0))
    S.view_settings.exposure = -0.35
    mud_ground(0.0, wet=0.85)
    drop = ease(clamp(T / 0.46))
    z = lerp(0.62, 0.026, drop)
    tm = glossy("tar", TAR, 0.30, 0.75)
    add_bump(tm, 300, 0.22)
    sphere("lump", (0, 0, z), 0.058, tm, (1.2, 1.0, 0.84 - 0.26 * drop), seg=26, rings=16,
           rot=(T * 2.0, T * 1.2, 0))
    if T > 0.46:
        k = clamp((T - 0.46) / 0.46)
        rm = glossy("ripple", (0.095, 0.072, 0.050), 0.25, 0.7)
        for i in range(3):
            kk = clamp(k - i * 0.18)
            if kk > 0:
                rr = 0.08 + 0.22 * kk
                tube("rip%d" % i, [(rr * math.cos(a), rr * math.sin(a), 0.006) for a in
                                   [2 * math.pi * j / 48 for j in range(49)]],
                     0.0045 * (1 - kk) + 0.0012, rm, seg=8)
        random.seed(3)
        for i in range(7):
            a = i * 0.92 + 0.4
            ph = clamp(k * 1.5 - 0.1 * i)
            h = (0.10 + 0.05 * random.random()) * math.sin(math.pi * ph)
            rr = 0.055 + 0.09 * ph
            sphere("spl%d" % i, (rr * math.cos(a), rr * math.sin(a), 0.012 + h),
                   0.006 + 0.004 * random.random(), tm, seg=10, rings=7)
    cam((0.30, -0.62, 0.50), (0.14, -0.42, 0.26), (0, 0, 0.34), (0, 0, 0.05), lens=46, fstop=2.2)

elif SH == "lapse":
    # time passes: a cutaway block of earth, strata piling up over the buried lump
    k = ease(T)
    world_bg((lerp(0.20, 0.09, k), lerp(0.22, 0.12, k), lerp(0.25, 0.19, k)), (0.03, 0.035, 0.05), 0.75)
    ang = math.radians(lerp(-55, 55, k))
    area((2.2 * math.sin(ang), -2.0, 1.9 + 0.6 * math.cos(ang)), (0, 0, 0.18), 300, 3.0,
         lerpv((1.0, 0.84, 0.62), (0.82, 0.89, 1.0), abs(math.sin(ang))))
    area((-2.2, -1.6, 1.2), (0, 0, 0.18), 80, 2.5, (0.78, 0.86, 1.0))
    S.view_settings.exposure = -0.25
    # base layer with the lump pressed into it
    bm_ = glossy("base", (0.095, 0.070, 0.048), 0.62, 0.12)
    add_bump(bm_, 55, 0.4)
    box("base", (0.90, 0.52, 0.075), (0, 0, 0.037), bm_, bevel=0.004)
    tm = glossy("tar", (0.16, 0.10, 0.065), 0.16, 1.0)
    sphere("lump", (-0.05, -0.262, 0.056), 0.050, tm, (1.3, 0.5, 0.70), seg=24, rings=14)
    # strata stacking on top, each a slightly different earth tone
    nl = int(1 + 8 * k)
    h = 0.034
    for i in range(nl):
        c = (0.085 + 0.030 * (i % 3), 0.062 + 0.020 * (i % 2), 0.042 + 0.012 * (i % 4))
        lm = glossy("lay%d" % i, c, 0.64, 0.10)
        add_bump(lm, 50, 0.45)
        box("lay%d" % i, (0.90, 0.52, h), (0, 0, 0.075 + i * h + h / 2), lm, bevel=0.003)
    top = 0.075 + nl * h
    cam((0.30, -1.00, 0.46), (0.52, -1.40, 0.72), (0, -0.10, 0.12), (0, -0.10, lerp(0.10, 0.22, k)), lens=44, fstop=3.0)

elif SH == "dna":
    # the DNA is read and a face is built from it — blue eyes. Vertical composition.
    world_bg((0.07, 0.12, 0.23), (0.02, 0.03, 0.06), 0.9)
    area((-1.8, -2.2, 2.2), (0, 0, 1.0), 460, 3.0, (0.86, 0.92, 1.0))
    area((2.0, -1.4, 1.2), (0, 0, 0.9), 170, 2.5, (1.0, 0.86, 0.72))
    area((0, 2.2, 1.5), (0, 0, 1.1), 240, 2.2, (0.40, 0.62, 1.0))
    build = clamp(T / 0.42)
    grow = ease(clamp((T - 0.42) / 0.34))
    dna_helix((0, 0.06, 0.58), 0.95, 0.14, 2.1, build)
    head_portrait((0, 0.0, 1.30), grow=grow, eyes=ease(clamp((T - 0.64) / 0.26)))
    mm = emissive("mote", (0.55, 0.78, 1.0), 2.5)
    for i in range(14):
        s_ = (T * 0.55 + i * 0.0714) % 1.0
        sphere("m%d" % i, (-0.22 + 0.44 * (i % 5) / 4.0 + 0.05 * math.sin(i), 0.20 + 0.04 * math.cos(i * 2.0),
                           0.45 + 0.95 * s_), 0.006, mm, seg=8, rings=6)
    cam((0.10, -1.95, 1.08), (-0.06, -1.72, 1.14), (0, 0, 0.88), (0, 0, 1.02), lens=40, fstop=2.8)

elif SH == "split":
    # top: the lump still in the mud. bottom: the figure. the numbers go on top in 2D
    world_bg((0.12, 0.15, 0.21), (0.03, 0.04, 0.06), 0.9)
    area((-2.0, -2.6, 2.6), (0, 0, 0.9), 720, 4.0, (1.0, 0.94, 0.88))
    area((2.2, -1.6, 1.4), (0, 0, 0.9), 240, 3.0, (0.80, 0.88, 1.0))
    md = glossy("mudd", (0.082, 0.060, 0.041), 0.42, 0.35)
    add_bump(md, 40, 0.5)
    cyl("mudpad", (0, 0, 1.18), (0, 0, 1.33), 0.34, md, seg=40)
    tm = glossy("tar", (0.17, 0.11, 0.072), 0.16, 1.0)
    sphere("lump", (0, -0.10, 1.350), 0.064, tm, (1.2, 1.0, 0.85), seg=24, rings=14, rot=(T, 0.4, 0))
    box("div", (1.4, 0.01, 0.005), (0, 0.22, 0.98), emissive("divm", YEL, 2.4))
    cyl("figpad", (0, 0, 0.26), (0, 0, 0.40), 0.34, glossy("padm", (0.20, 0.25, 0.33), 0.35, 0.5), seg=40)
    sphere("fbody", (0, 0, 0.60), 1.0, glossy("shirt2", SHIRT, 0.48, 0.25), (0.120, 0.086, 0.175), seg=28, rings=18)
    sphere("fhead", (0, 0, 0.845), 0.078, glossy("skin2", SKIN, 0.40, 0.3), (1, 0.95, 1.08), seg=24, rings=16)
    sphere("fhair", (0, 0.008, 0.865), 0.075, glossy("hair2", (0.17, 0.12, 0.10), 0.5, 0.4), (1.04, 1.0, 0.9), seg=20, rings=14)
    gum_piece("gum", (0.19, -0.17, 0.425), 0.028, rot=(T * 2, 0.3, 0))
    cam((0.0, -2.30, 0.98), (0.0, -2.12, 0.94), (0, 0, 0.92), (0, 0, 0.90), lens=34, fstop=4.0)

else:   # endcard
    world_bg((0.14, 0.18, 0.27), (0.04, 0.05, 0.08), 0.9)
    area((-1.9, -2.3, 2.3), (0, 0, 0.8), 620, 3.5, (1.0, 0.94, 0.88))
    area((2.1, -1.4, 1.2), (0, 0, 0.8), 230, 2.5, (0.80, 0.88, 1.0))
    cyl("plinth", (0, 0, 0.0), (0, 0, 0.24), 0.30, glossy("plinth", (0.20, 0.25, 0.33), 0.35, 0.5), seg=48)
    gum_piece("gum", (0, 0, 0.34 + 0.014 * math.sin(T * 4)), 0.100, rot=(0.2 + T * 1.1, T * 0.6, 0.1))
    ring = emissive("glow", PINK, 1.6)
    tube("halo", [(0.30 * math.cos(a), 0.22, 0.34 + 0.30 * math.sin(a)) for a in
                  [2 * math.pi * j / 60 for j in range(61)]], 0.009, ring, seg=8)
    cam((0.0, -1.20, 0.56), (0.0, -1.06, 0.50), (0, 0, 0.34), (0, 0, 0.335), lens=44, fstop=2.8)

S.render.filepath = OUT
bpy.ops.render.render(write_still=True)
