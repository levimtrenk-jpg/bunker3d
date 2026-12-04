import bpy, bmesh, math, os, random
import numpy as np
from mathutils import Vector

random.seed(11)
SCN = int(os.environ.get("SCN", "1"))
RES = int(os.environ.get("RES", "40"))
SMP = int(os.environ.get("SMP", "24"))
OUT = os.environ.get("OUT", f"s{SCN:02d}.png")

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
col = sc.collection


def link(o):
    col.objects.link(o)
    return o


def setin(b, name, val):
    try:
        b.inputs[name].default_value = val
    except KeyError:
        pass


def mat(name, base, rough=0.5, metal=0.0, sss=0.0, sss_rad=(1.0, 0.35, 0.2), sss_scale=0.12, coat=0.0,
        coat_rough=0.2, sheen=0.0, emis=None, emis_str=0.0, spec=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    setin(b, "Base Color", base)
    setin(b, "Roughness", rough)
    setin(b, "Metallic", metal)
    setin(b, "Subsurface Weight", sss)
    setin(b, "Subsurface Radius", sss_rad)
    setin(b, "Subsurface Scale", sss_scale)
    setin(b, "Coat Weight", coat)
    setin(b, "Coat Roughness", coat_rough)
    setin(b, "Sheen Weight", sheen)
    setin(b, "Specular IOR Level", spec)
    if emis:
        setin(b, "Emission Color", emis)
        setin(b, "Emission Strength", emis_str)
    return m


def bump(m, scale=300, strength=0.1, detail=10, dist=0.003):
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    bm = nt.nodes.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value = strength
    bm.inputs["Distance"].default_value = dist
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], bm.inputs["Height"])
    nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])


def skin_mat(name, base=(0.98, 0.62, 0.56, 1), tint_attrs=True):
    m = mat(name, base, rough=0.34, sss=0.5, sss_rad=(1.0, 0.3, 0.15), sss_scale=0.26, coat=0.4,
            coat_rough=0.18, sheen=0.2)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    bump(m, 420, 0.07, 14, 0.004)
    if tint_attrs:
        def attr(n):
            a = nt.nodes.new("ShaderNodeAttribute")
            a.attribute_name = n
            return a.outputs["Fac"]
        mix1 = nt.nodes.new("ShaderNodeMix")
        mix1.data_type = 'RGBA'
        mix1.inputs[6].default_value = base
        mix1.inputs[7].default_value = (0.92, 0.40, 0.38, 1)  # cheeks blush
        nt.links.new(attr("cheek"), mix1.inputs[0])
        mix2 = nt.nodes.new("ShaderNodeMix")
        mix2.data_type = 'RGBA'
        nt.links.new(mix1.outputs[2], mix2.inputs[6])
        mix2.inputs[7].default_value = (0.86, 0.36, 0.37, 1)  # lips
        nt.links.new(attr("lip"), mix2.inputs[0])
        mix3 = nt.nodes.new("ShaderNodeMix")
        mix3.data_type = 'RGBA'
        nt.links.new(mix2.outputs[2], mix3.inputs[6])
        mix3.inputs[7].default_value = (0.18, 0.01, 0.02, 1)  # cleft depth
        nt.links.new(attr("cleft"), mix3.inputs[0])
        mix4 = nt.nodes.new("ShaderNodeMix")
        mix4.data_type = 'RGBA'
        nt.links.new(mix3.outputs[2], mix4.inputs[6])
        mix4.inputs[7].default_value = (0.34, 0.16, 0.12, 1)
        nt.links.new(attr("brow"), mix4.inputs[0])
        nt.links.new(mix4.outputs[2], b.inputs["Base Color"])
    return m


def add_bump(m, kind, scale, strength, dist, dist_amt=4.0, detail=2.0):
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    prev = b.inputs["Normal"].links[0].from_socket if b.inputs["Normal"].links else None
    tc = nt.nodes.new("ShaderNodeTexCoord")
    if kind == 'wave':
        tx = nt.nodes.new("ShaderNodeTexWave")
        tx.wave_type = 'BANDS'
        tx.bands_direction = 'Z'
        tx.inputs["Scale"].default_value = scale
        tx.inputs["Distortion"].default_value = dist_amt
        tx.inputs["Detail"].default_value = detail
        tx.inputs["Detail Scale"].default_value = 1.5
    else:
        tx = nt.nodes.new("ShaderNodeTexNoise")
        tx.inputs["Scale"].default_value = scale
        tx.inputs["Detail"].default_value = detail
        tx.inputs["Distortion"].default_value = dist_amt
    nt.links.new(tc.outputs["Object"], tx.inputs["Vector"])
    bm = nt.nodes.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value = strength
    bm.inputs["Distance"].default_value = dist
    nt.links.new(tx.outputs["Fac"], bm.inputs["Height"])
    if prev is not None:
        nt.links.new(prev, bm.inputs["Normal"])
    nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])


def fat_mat(name, folds_scale, noise_scale):
    m = skin_mat(name, tint_attrs=False)
    add_bump(m, 'noise', noise_scale, 0.06, 0.03, dist_amt=1.0, detail=2.0)     # soft dimples
    return m


# ---------------- scene table ----------------
# cam, look, lens, fstop, yaw(head), m (merge 0..1), pieces?, finger?, env, cleft?, embryo?
S = {
    1: dict(cam=(0.3, -6.0, -3.4), look=(0, 0, -1.1), lens=50, fs=2.8, yaw=7, pitch=26, roll=-5, m=1, pieces=False, finger=True, env='womb'),
    2: dict(cam=(0.0, -2.7, -1.1), look=(0, -1.0, -0.40), lens=70, fs=2.0, yaw=0, pitch=20, roll=0, m=1, pieces=False, finger=True, env='womb'),
    3: dict(cam=(0.0, -4.4, 0.05), look=(0, 0, 0.0), lens=70, fs=4.0, yaw=0, m=1, pieces=False, finger=False, env='blue'),
    4: dict(cam=(0.5, -4.5, 0.15), look=(0, 0, -0.05), lens=70, fs=4.0, yaw=-18, m=0.0, pieces=True, finger=False, env='blue', pitch=28),
    5: dict(cam=(0.0, -4.4, 0.0), look=(0, 0, 0), lens=60, fs=3.5, yaw=0, m=1, pieces=False, finger=False, env='blue', embryo=True),
    6: dict(cam=(-3.7, -2.5, 0.2), look=(-0.4, -0.2, 0.1), lens=60, fs=2.8, yaw=-48, m=0.0, pieces=True, finger=False, env='blue', pitch=12),
    7: dict(cam=(0.0, -5.2, -0.05), look=(0, 0, -0.1), lens=70, fs=4.0, yaw=0, m=0.3, pieces=True, finger=False, env='blue', pitch=28),
    8: dict(cam=(0.0, -5.0, -0.05), look=(0, 0, -0.15), lens=70, fs=4.0, yaw=0, m=0.75, pieces=True, finger=False, env='blue', pitch=20),
    9: dict(cam=(0.0, -4.1, -0.25), look=(0, 0, -0.2), lens=70, fs=4.0, yaw=0, m=1, pieces=False, finger=False, env='blue', cleft=True),
    10: dict(cam=(0.2, -4.3, -2.3), look=(0, -0.3, -0.6), lens=60, fs=2.4, yaw=5, pitch=22, roll=-4, m=1, pieces=False, finger=True, env='womb'),
}[SCN]
M = S['m']
CLEFT = S.get('cleft', False)

# ---------------- head geometry ----------------
def build_head():
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=384, v_segments=256, radius=1.0)
    lay_l = bm.verts.layers.float.new("lip")
    lay_c = bm.verts.layers.float.new("cheek")
    lay_k = bm.verts.layers.float.new("cleft")
    lay_b = bm.verts.layers.float.new("brow")
    bm.verts.ensure_lookup_table()
    bm.verts.index_update()
    verts = list(bm.verts)
    P = np.array([v.co[:] for v in verts])
    x, y, z = P[:, 0], P[:, 1], P[:, 2]

    def G(cx, cz, sx, sz, amp, sy=0.45):
        cy = -math.sqrt(max(1e-4, 1 - cx * cx - cz * cz))
        return amp * np.exp(-(((x - cx) / sx) ** 2 + ((z - cz) / sz) ** 2 + ((y - cy) / sy) ** 2))

    W = 0.0 if S['pieces'] else 1.0
    s = np.zeros(len(x))
    # chubby baby, matched to the reference: tall forehead, wide soft nose, small mouth, big cheeks + jowls
    s += G(0, -0.20, 0.125, 0.09, 0.15)             # wide round nose tip
    s += G(0, -0.08, 0.09, 0.12, 0.04)              # soft bridge
    for sg in (-1, 1):
        s += G(sg * 0.14, -0.23, 0.08, 0.06, 0.07)     # nose wings
        s += G(sg * 0.075, -0.27, 0.03, 0.03, -0.05)   # nostril dimples
        s += G(sg * 0.33, 0.03, 0.16, 0.10, -0.06)     # eye sockets
        s += G(sg * 0.33, 0.115, 0.14, 0.018, -0.012 * W)   # upper eyelid crease
        s += G(sg * 0.33, -0.075, 0.14, 0.04, 0.03 * W)    # under-eye puff
        s += G(sg * 0.58, 0.00, 0.03, 0.07, -0.025 * W)    # crow's feet fold
        s += G(sg * 0.58, 0.03, 0.03, 0.05, -0.02 * W)
        s += G(sg * 0.55, -0.30, 0.30, 0.24, 0.18)     # big cheeks
        s += G(sg * 0.56, -0.54, 0.20, 0.14, 0.11)     # jowls
        s += G(sg * 0.26, -0.31, 0.05, 0.12, -0.035 * W)   # nasolabial fold
        s += G(sg * 0.30, 0.22, 0.2, 0.05, 0.015)       # brow ridge
    s += G(0, -0.42, 0.15, 0.045, 0.062)             # upper lip
    s += G(0, -0.505, 0.15, 0.055, 0.07)            # lower lip
    s += G(0, -0.457, 0.17, 0.011, -0.03)          # mouth line
    s += G(0, -0.60, 0.10, 0.04, -0.03)             # chin crease
    s += G(0, -0.69, 0.17, 0.11, 0.07)              # small round chin
    s += G(0, -0.32, 0.03, 0.05, -0.03)             # philtrum
    for sg in (-1, 1):
        s += G(sg * 0.065, -0.33, 0.027, 0.05, 0.024)
    s += G(0, 0.62, 0.7, 0.4, 0.10, sy=1.0)         # big cranium
    s += G(0, 0.40, 0.38, 0.2, 0.05)                # tall forehead

    cleft_w = np.zeros(len(x))
    if CLEFT:
        cx = 0.055
        gw = np.exp(-(((x - cx) / 0.017) ** 2 + ((z + 0.32) / 0.14) ** 2 + ((y + 1) / 0.5) ** 2))
        s += -0.10 * gw
        cleft_w = gw
        # lip notch + widen the gap
        gn = np.exp(-(((x - cx) / 0.05) ** 2 + ((z + 0.42) / 0.06) ** 2 + ((y + 1) / 0.5) ** 2))
        s += -0.03 * gn
        shift = -np.sign(x - cx) * 0.028 * np.exp(-(((x - cx) / 0.09) ** 2 + ((z + 0.33) / 0.14) ** 2))
        x = x + shift
    # attributes
    lip = np.exp(-((z + 0.42) / 0.04) ** 2 - (x / 0.15) ** 2 - ((y + 1) / 0.5) ** 2) + \
          np.exp(-((z + 0.505) / 0.05) ** 2 - (x / 0.14) ** 2 - ((y + 1) / 0.5) ** 2)
    cheek = np.clip(np.exp(-(((np.abs(x) - 0.52) / 0.25) ** 2 + ((z + 0.30) / 0.2) ** 2 + ((y + 0.8) / 0.5) ** 2)), 0, 1)

    brow = np.exp(-(((np.abs(x) - 0.34) / 0.15) ** 2 + ((z - 0.20) / 0.022) ** 2 + ((y + 1) / 0.5) ** 2))
    sc_x = 0.98
    taper = np.where(z < -0.3, 1 - 0.05 * np.clip((-0.3 - z) / 0.7, 0, 1), 1.0)
    r = 1 + s
    top = np.clip((z - 0.25) / 0.75, 0, 1)
    cheekw = 1 + 0.07 * np.exp(-((z + 0.3) / 0.3) ** 2)
    X = x * r * sc_x * taper * (1 - 0.15 * top) * cheekw
    Y = y * r
    Z = z * r * 1.07
    for i, v in enumerate(verts):
        v.co = (X[i], Y[i], Z[i])
    for i, v in enumerate(verts):
        v[lay_l] = float(min(1, lip[i] * 1.3))
        v[lay_c] = float(cheek[i] * 0.32)
        v[lay_k] = float(min(1, cleft_w[i] * 1.4))
        v[lay_b] = float(min(1, brow[i] * 0.8))
    bm.normal_update()
    return bm, P


bm_full, P0 = build_head()
SKIN = skin_mat("skin")


def mesh_obj(bm, name, material):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    ob = bpy.data.objects.new(name, me)
    link(ob)
    ob.data.materials.append(material)
    for p in me.polygons:
        p.use_smooth = True
    return ob


head_root = bpy.data.objects.new("headroot", None)
link(head_root)
head_root.rotation_euler = (math.radians(S.get('pitch', 0)), math.radians(S.get('roll', 0)), math.radians(S['yaw']))

pieces_info = []
if not S['pieces']:
    h = mesh_obj(bm_full, "head", SKIN)
    h.parent = head_root
    sub = h.modifiers.new("s", 'SUBSURF'); sub.levels = 1; sub.render_levels = 1
else:
    cols = {
        'front': (1.0, 0.47, 0.18, 1), 'max': (1.0, 0.22, 0.40, 1), 'mand': (0.60, 0.26, 0.98, 1),
    }
    mats = {k: skin_mat(f"p_{k}", v, tint_attrs=False) for k, v in cols.items()}
    for k, mm in mats.items():
        setin(mm.node_tree.nodes["Principled BSDF"], "Coat Weight", 0.3)
        setin(mm.node_tree.nodes["Principled BSDF"], "Subsurface Weight", 0.12)
    def region(c):
        cx, cy, cz = c
        if cy < 0.55 and cz < -0.52 + 0.35 * cx * cx:
            return 'mandL' if cx >= 0 else 'mandR'
        stem = 0.17 + 0.03 * max(0.0, -cz)
        wing = ((abs(cx) - 0.62) / 0.42) ** 2 + ((cz + 0.18) / 0.38) ** 2
        if cy < 0.55 and abs(cx) > stem and wing < 1.0:
            return 'maxL' if cx >= 0 else 'maxR'
        return 'front'
    d0 = 1 - M
    offs = {
        'front': (0, 0, 0.06 * d0), 'maxL': (0.20 * d0, -0.02 * d0, 0), 'maxR': (-0.20 * d0, -0.02 * d0, 0),
        'mandL': (0.09 * d0, -0.02 * d0, -0.14 * d0), 'mandR': (-0.09 * d0, -0.02 * d0, -0.14 * d0),
    }

    def smooth_boundary(bmx, iters=40):
        for _ in range(iters):
            moves = {}
            for v in bmx.verts:
                if not v.is_boundary:
                    continue
                nb = []
                for e in v.link_edges:
                    if e.is_boundary:
                        nb.append(e.other_vert(v))
                if len(nb) == 2:
                    moves[v] = (nb[0].co + nb[1].co) * 0.5
            for v, c in moves.items():
                v.co = v.co * 0.5 + c * 0.5

    for rname in ['front', 'maxL', 'maxR', 'mandL', 'mandR']:
        b2 = bm_full.copy()
        kill = []
        for f in b2.faces:
            c = sum((P0[v.index] for v in f.verts), np.zeros(3)) / len(f.verts)
            if region(c) != rname:
                kill.append(f)
        bmesh.ops.delete(b2, geom=kill, context='FACES')
        smooth_boundary(b2)
        key = 'front' if rname == 'front' else ('max' if rname.startswith('max') else 'mand')
        o = mesh_obj(b2, rname, mats[key])
        o.parent = head_root
        o.location = offs[rname]
        so = o.modifiers.new("sol", 'SOLIDIFY'); so.thickness = 0.10; so.offset = -1
        sm = o.modifiers.new("smo", 'SMOOTH'); sm.factor = 1.0; sm.iterations = 6
        pieces_info.append(o)
    bm_full.free()

# ears (prominent, like the reference)
for sg in (-1, 1):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=48, ring_count=24, location=(sg * 0.96, 0.02, -0.08))
    e = bpy.context.object
    e.scale = (0.06, 0.15, 0.22)
    e.rotation_euler = (0, 0, sg * math.radians(-16))
    e.data.materials.append(SKIN if not S['pieces'] else bpy.data.materials['p_max'])
    for p in e.data.polygons:
        p.use_smooth = True
    e.parent = head_root
    bpy.ops.mesh.primitive_torus_add(major_radius=0.115, minor_radius=0.024, major_segments=48, minor_segments=16,
                                     location=(sg * 1.0, 0.0, -0.075), rotation=(0, math.radians(90), 0))
    hx = bpy.context.object
    hx.scale = (1.0, 0.8, 1.4)
    hx.rotation_euler = (0, math.radians(90), sg * math.radians(-16))
    hx.data.materials.append(SKIN if not S['pieces'] else bpy.data.materials['p_max'])
    for p in hx.data.polygons:
        p.use_smooth = True
    hx.parent = head_root

# nostril holes
if not S['pieces'] and not S.get('embryo'):
    for sg in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=24, ring_count=12, location=(sg * 0.075, -1.045, -0.28))
        nh = bpy.context.object
        nh.scale = (0.04, 0.035, 0.026)
        nh.data.materials.append(mat("nostril", (0.12, 0.02, 0.02, 1), rough=0.6))
        nh.parent = head_root

# ---------------- eyes ----------------
def eye_mat():
    m = bpy.data.materials.new("eye")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    setin(b, "Roughness", 0.12)
    setin(b, "Coat Weight", 1.0)
    setin(b, "Coat Roughness", 0.02)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nm = nt.nodes.new("ShaderNodeVectorMath"); nm.operation = 'NORMALIZE'
    nt.links.new(tc.outputs["Object"], nm.inputs[0])
    dt = nt.nodes.new("ShaderNodeVectorMath"); dt.operation = 'DOT_PRODUCT'
    dt.inputs[1].default_value = (0, -1, 0)
    nt.links.new(nm.outputs[0], dt.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ce = ramp.color_ramp
    ce.interpolation = 'LINEAR'
    # sclera -> limbal ring -> iris -> pupil by cos(angle)
    ce.elements[0].position = 0.78; ce.elements[0].color = (0.95, 0.93, 0.94, 1)
    ce.elements[1].position = 1.0; ce.elements[1].color = (0.01, 0.01, 0.012, 1)
    for pos, c in ((0.82, (0.93, 0.9, 0.9, 1)), (0.85, (0.03, 0.06, 0.12, 1)), (0.88, (0.20, 0.42, 0.70, 1)),
                   (0.925, (0.42, 0.66, 0.90, 1)), (0.945, (0.10, 0.22, 0.40, 1)), (0.955, (0.005, 0.005, 0.008, 1))):
        el = ce.elements.new(pos)
        el.color = c
    nt.links.new(dt.outputs["Value"], ramp.inputs["Fac"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 40; nz.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs[0].default_value = 0.18
    nt.links.new(ramp.outputs["Color"], mx.inputs[6])
    nt.links.new(nz.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    return m


EYE = eye_mat()
BEAD = mat('bead', (0.01, 0.01, 0.012, 1), rough=0.12, coat=1.0, coat_rough=0.02)
mp = min(1.0, max(0.0, (M - 0.15) / 0.65)) if S['pieces'] else 1.0
for sg in (-1, 1):
    lat = Vector((sg * 0.93, -0.32, 0.10))
    fro = Vector((sg * 0.32, -0.865, 0.03))
    pos = lat.lerp(fro, mp)
    # eyes ride on the maxillary wing offset while parts are apart
    if S['pieces']:
        pos = pos + Vector((sg * 0.20 * (1 - M), 0, 0))
    bead = S['pieces'] and M < 0.55
    bpy.ops.mesh.primitive_uv_sphere_add(radius=(0.085 if bead else 0.108), segments=64, ring_count=32, location=pos)
    eb = bpy.context.object
    eb.data.materials.append(BEAD if bead else EYE)
    for p in eb.data.polygons:
        p.use_smooth = True
    eb.rotation_euler = (0, 0, sg * math.radians(78 * (1 - mp)) + math.radians(sg * -3))
    eb.parent = head_root
    for (cx_, cz_, rr_, st_) in ((-0.045, 0.05, 0.025, 10), (0.045, -0.045, 0.012, 6)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=rr_, segments=16, ring_count=8, location=(0, 0, 0))
        cl = bpy.context.object
        cl.data.materials.append(mat("catch", (1, 1, 1, 1), emis=(1, 1, 1, 1), emis_str=st_))
        cl.parent = eb
        cl.location = (cx_ * (0.7 if bead else 0.85), -(0.083 if bead else 0.104), cz_ * (0.7 if bead else 0.85))
    # eyelids (upper, lower) as open shells
    for kind in (() if bead else ('up', 'lo')):
        b3 = bmesh.new()
        bmesh.ops.create_uvsphere(b3, u_segments=48, v_segments=24, radius=0.123)
        kill = [v for v in b3.verts if (v.co.z < 0.02 if kind == 'up' else v.co.z > -0.07)]
        bmesh.ops.delete(b3, geom=kill, context='VERTS')
        lid = mesh_obj(b3, f"lid{kind}", SKIN)
        lid.location = pos
        lid.rotation_euler = eb.rotation_euler
        lid.rotation_euler.x = math.radians(-5 if kind == 'up' else 4)
        so = lid.modifiers.new("sol", 'SOLIDIFY'); so.thickness = 0.012
        lid.parent = head_root
        lid.scale = (1.02, 1.02, 1.0)

# nasal pits (glowing yellow) when parts are apart
if S['pieces'] and M < 0.95:
    for sg in (-1, 1):
        px = sg * (0.20 + 0.20 * (1 - M))
        pz = -0.14
        py = -math.sqrt(1 - px * px - pz * pz) * 1.0
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, segments=32, ring_count=16, location=(px * 0.9, py + 0.012, pz))
        pit = bpy.context.object
        pit.scale = (0.8, 0.45, 1.25)
        pit.data.materials.append(mat("pit", (1, 0.85, 0.35, 1), rough=0.3, emis=(1, 0.75, 0.25, 1), emis_str=2.2))
        pit.parent = head_root

# ---------------- finger / hand / body (metaballs) ----------------
def metaball(name, elems, material, res=0.012):
    mb = bpy.data.metaballs.new(name)
    mb.resolution = res
    mb.render_resolution = res
    mb.threshold = 0.25
    for (co, r, st) in elems:
        e = mb.elements.new(type='BALL')
        e.co = co
        e.radius = r
        e.stiffness = st
    ob = bpy.data.objects.new(name, mb)
    link(ob)
    ob.data.materials.append(material)
    return ob


if S['finger']:
    tipz = -0.30
    PIT = math.radians(S.get('pitch', 0))

    def rx(p):
        y = p[1] * math.cos(PIT) - p[2] * math.sin(PIT)
        z = p[1] * math.sin(PIT) + p[2] * math.cos(PIT)
        return (p[0], y, z)

    def chain(pts, r0, r1, n=8):
        out = []
        P = [np.array(p) for p in pts]
        segs = len(P) - 1
        for i in range(n * segs + 1):
            t = i / (n * segs)
            k = min(int(t * segs), segs - 1)
            u = t * segs - k
            c = P[k] * (1 - u) + P[k + 1] * u
            out.append((tuple(c), r0 + (r1 - r0) * t, 2.0))
        return out
    # small delicate hand: tapering index finger up to the philtrum, thumb tucked, curled fingers
    f_el = []
    for i in range(9):
        t = i / 8
        f_el.append((rx((0.0 + 0.03 * t, -1.07 - 0.20 * t, tipz - 0.62 * t)), 0.125 + 0.035 * t, 2.0))
    hand = [(rx((0.10, -1.30, -1.12)), 0.33, 2), (rx((-0.05, -1.23, -1.0)), 0.15, 2), (rx((-0.12, -1.20, -0.93)), 0.12, 2)]
    for k in range(3):
        zz = -1.05 - 0.14 * k
        hand += [(rx((0.27, -1.34, zz)), 0.14, 2), (rx((0.42, -1.39, zz)), 0.125, 2), (rx((0.50, -1.33, zz + 0.02)), 0.11, 2)]
    wrist_a, wrist_b = rx((0.40, -1.35, -1.45)), rx((0.28, -1.30, -1.2))
    ALL = f_el + hand + chain([wrist_a, wrist_b], 0.27, 0.26, 4)
    metaball("handall", ALL, fat_mat("fat_hand", 2.6, 9.0), res=0.011)
    # baby body seen from below/front: sloped shoulders, big belly, chest, knees
    BODY = [((0.0, 0.1, -1.15), 0.45, 2),
            ((1.05, 0.15, -1.75), 0.55, 2), ((-1.05, 0.15, -1.75), 0.55, 2),
            ((0.0, -0.05, -2.2), 0.95, 2), ((0.0, -0.55, -3.0), 1.05, 2), ((0.0, -0.2, -4.0), 0.9, 2),
            ((1.05, -1.55, -3.4), 0.72, 2), ((-1.0, -1.4, -3.7), 0.6, 2)]
    BODY += chain([(0.6, -0.3, -3.8), (1.0, -1.1, -3.5), (1.05, -1.55, -3.4)], 0.6, 0.55, 5)
    BODY += chain([(-1.05, 0.15, -1.75), (-1.5, -0.8, -2.7), wrist_a], 0.5, 0.28, 10)     # arm from lower-left up to the face
    BODY += chain([(1.05, 0.15, -1.75), (1.4, -0.35, -2.8), (0.9, -1.0, -3.15)], 0.46, 0.3, 8)  # resting arm
    metaball("bodyall", BODY, fat_mat("fat_body", 1.6, 2.5), res=0.024)
    # nipples + areolae, navel, striped umbilical cord
    areola_m = mat("areola", (0.88, 0.45, 0.43, 1), rough=0.4, sss=0.3)
    for sg in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=24, ring_count=12, location=(sg * 0.42, -0.70, -2.12))
        ar = bpy.context.object
        ar.scale = (0.12, 0.04, 0.12)
        ar.data.materials.append(areola_m)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, segments=24, ring_count=12, location=(sg * 0.42, -0.73, -2.12))
        bpy.context.object.data.materials.append(areola_m)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, segments=24, ring_count=12, location=(0.0, -1.42, -3.0))
    bpy.context.object.data.materials.append(mat("navel", (0.55, 0.2, 0.2, 1), rough=0.5))
    cu = bpy.data.curves.new("cord", 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = 0.085
    cu.bevel_resolution = 6
    sp = cu.splines.new('BEZIER')
    pts = [(0.0, -1.45, -3.0), (0.9, -2.0, -2.9), (1.9, -1.6, -2.3), (3.3, -1.0, -1.9)]
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = 'AUTO'
    cord = bpy.data.objects.new("cord", cu)
    link(cord)
    cm = mat("cordm", (0.3, 0.3, 0.9, 1), rough=0.25, coat=0.8)
    nt = cm.node_tree
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = 'BANDS'; wv.bands_direction = 'DIAGONAL'
    wv.inputs["Scale"].default_value = 9.0; wv.inputs["Distortion"].default_value = 1.0
    tcc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tcc.outputs["Object"], wv.inputs["Vector"])
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.interpolation = 'CONSTANT'
    rp.color_ramp.elements[0].color = (0.25, 0.35, 0.95, 1)
    rp.color_ramp.elements[1].position = 0.5
    rp.color_ramp.elements[1].color = (0.85, 0.1, 0.12, 1)
    nt.links.new(wv.outputs["Fac"], rp.inputs["Fac"])
    nt.links.new(rp.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    cord.data.materials.append(cm)
    # fingernail
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=32, ring_count=16, location=rx((0.0, -1.17, tipz - 0.02)))
    nail = bpy.context.object
    nail.scale = (0.06, 0.018, 0.08)
    nail.rotation_euler = (PIT, 0, 0)
    nail.data.materials.append(mat("nail", (1.0, 0.88, 0.78, 1), rough=0.25, sss=0.3, coat=0.5))
    for p in nail.data.polygons:
        p.use_smooth = True
elif S['env'] == 'womb':
    pass

# ---------------- embryo + blueberry (scene 5) ----------------
if S.get('embryo'):
    for ob in list(bpy.data.objects):
        if ob.parent == head_root or ob.name.startswith('headroot'):
            ob.hide_render = True
    N = 24
    el = []
    for i in range(N):
        t = i / (N - 1)
        a = math.radians(60 + 240 * t)
        r = 0.36 - 0.25 * t ** 1.3
        el.append(((0.6 * math.cos(a), 0.0, 0.6 * math.sin(a)), r, 3))
    emb_m = skin_mat("emb", (0.92, 0.42, 0.38, 1), tint_attrs=False)
    emb = metaball("embryo", el, emb_m, res=0.01)
    emb.location = (0.55, 0, 0)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.27, segments=64, ring_count=32, location=(0.55 + 0.30, -0.02, 0.60))
    hd = bpy.context.object
    hd.scale = (1.0, 0.9, 0.95)
    hd.data.materials.append(skin_mat("emb_head", (1.0, 0.52, 0.22, 1), tint_attrs=False))
    for p in hd.data.polygons:
        p.use_smooth = True
    for sg, colr in ((0, (0.02, 0.02, 0.03, 1)),):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.045, segments=24, ring_count=12, location=(0.55 + 0.50, -0.22, 0.62))
        bpy.context.object.data.materials.append(mat("embeye", colr, rough=0.1, coat=1.0))
    # somite ridges along the back
    for i in range(4, N - 3):
        t = i / (N - 1)
        a = math.radians(60 + 240 * t)
        r = 0.2 - 0.15 * t ** 1.5
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.035, segments=16, ring_count=8,
            location=(0.55 + (0.6 + r * 0.9) * math.cos(a), -0.02, (0.6 + r * 0.9) * math.sin(a)))
        bpy.context.object.data.materials.append(emb_m)
    # limb buds
    for (px, pz) in ((0.55 + 0.2, 0.02), (0.55 + 0.3, -0.25)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, segments=24, ring_count=12, location=(px, -0.18, pz))
        bpy.context.object.data.materials.append(emb_m)
    # blueberry
    bb = mat("berry", (0.03, 0.05, 0.16, 1), rough=0.38, coat=0.15)
    nt = bb.node_tree
    tcn = nt.nodes.new("ShaderNodeTexCoord")
    nzz = nt.nodes.new("ShaderNodeTexNoise"); nzz.inputs["Scale"].default_value = 90; nzz.inputs["Detail"].default_value = 8
    nt.links.new(tcn.outputs["Object"], nzz.inputs["Vector"])
    ram = nt.nodes.new("ShaderNodeValToRGB")
    ram.color_ramp.elements[0].position = 0.45; ram.color_ramp.elements[0].color = (0.03, 0.05, 0.16, 1)
    ram.color_ramp.elements[1].position = 0.62; ram.color_ramp.elements[1].color = (0.45, 0.55, 0.75, 1)
    nt.links.new(nzz.outputs["Fac"], ram.inputs["Fac"])
    nt.links.new(ram.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    bump(bb, 40, 0.15, 6, 0.01)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.62, segments=96, ring_count=48, location=(-0.85, 0.0, -0.18))
    berry = bpy.context.object
    berry.scale = (1, 1, 0.93)
    berry.data.materials.append(bb)
    for p in berry.data.polygons:
        p.use_smooth = True
    # calyx crown: 5 small fins
    for k in range(5):
        a = k * 2 * math.pi / 5
        bpy.ops.mesh.primitive_cone_add(radius1=0.09, radius2=0.01, depth=0.17, location=(-0.85 + 0.15 * math.cos(a), 0.15 * math.sin(a), -0.18 + 0.56))
        c = bpy.context.object
        c.rotation_euler = (math.sin(a) * -0.8, math.cos(a) * 0.8, 0)
        c.data.materials.append(mat("calyx", (0.1, 0.12, 0.25, 1), rough=0.5))

# ---------------- environment ----------------
world = bpy.data.worlds.new("w")
sc.world = world
world.use_nodes = True
wn = world.node_tree
bg = wn.nodes["Background"]
if S['env'] == 'blue':
    tcw = wn.nodes.new("ShaderNodeTexCoord")
    sep = wn.nodes.new("ShaderNodeSeparateXYZ")
    wn.links.new(tcw.outputs["Generated"], sep.inputs[0])
    rr = wn.nodes.new("ShaderNodeValToRGB")
    rr.color_ramp.elements[0].position = 0.35; rr.color_ramp.elements[0].color = (0.45, 0.82, 1.0, 1)
    rr.color_ramp.elements[1].position = 0.65; rr.color_ramp.elements[1].color = (0.10, 0.52, 0.95, 1)
    wn.links.new(sep.outputs["Z"], rr.inputs["Fac"])
    wn.links.new(rr.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.22
else:
    # cut-away womb bowl under a blue sky (as in the reference)
    tcw = wn.nodes.new("ShaderNodeTexCoord")
    sep = wn.nodes.new("ShaderNodeSeparateXYZ")
    wn.links.new(tcw.outputs["Generated"], sep.inputs[0])
    rr = wn.nodes.new("ShaderNodeValToRGB")
    rr.color_ramp.elements[0].position = 0.35; rr.color_ramp.elements[0].color = (0.55, 0.85, 1.0, 1)
    rr.color_ramp.elements[1].position = 0.7; rr.color_ramp.elements[1].color = (0.10, 0.55, 0.98, 1)
    wn.links.new(sep.outputs["Z"], rr.inputs["Fac"])
    wn.links.new(rr.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0
    bpy.ops.mesh.primitive_uv_sphere_add(radius=16, segments=160, ring_count=80, location=(0, 8, -4))
    wall = bpy.context.object
    bpy.ops.object.shade_smooth()
    wm = mat("wall", (0.70, 0.03, 0.04, 1), rough=0.3, sss=0.6, sss_rad=(1.0, 0.1, 0.05), sss_scale=0.5, coat=0.3)
    nt = wm.node_tree
    tcn = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.feature = 'DISTANCE_TO_EDGE'; vor.inputs["Scale"].default_value = 0.35
    nt.links.new(tcn.outputs["Object"], vor.inputs["Vector"])
    nzw = nt.nodes.new("ShaderNodeTexNoise"); nzw.inputs["Scale"].default_value = 0.5; nzw.inputs["Detail"].default_value = 6
    nt.links.new(tcn.outputs["Object"], nzw.inputs["Vector"])
    vr = nt.nodes.new("ShaderNodeValToRGB")
    vr.color_ramp.elements[0].position = 0.0; vr.color_ramp.elements[0].color = (0.30, 0.0, 0.01, 1)
    vr.color_ramp.elements[1].position = 0.10; vr.color_ramp.elements[1].color = (0.92, 0.07, 0.07, 1)
    nt.links.new(vor.outputs["Distance"], vr.inputs["Fac"])
    mxw = nt.nodes.new("ShaderNodeMix"); mxw.data_type = 'RGBA'; mxw.inputs[0].default_value = 0.3
    nt.links.new(vr.outputs["Color"], mxw.inputs[6])
    nt.links.new(nzw.outputs["Color"], mxw.inputs[7])
    nt.links.new(mxw.outputs[2], nt.nodes["Principled BSDF"].inputs["Base Color"])
    wall.data.materials.append(wm)
    bm2 = bmesh.new(); bm2.from_mesh(wall.data)
    bmesh.ops.reverse_faces(bm2, faces=bm2.faces)
    bmesh.ops.delete(bm2, geom=[v for v in bm2.verts if v.co.z > 8.0], context='VERTS')
    bm2.to_mesh(wall.data); bm2.free()
    # thick pink layered rim
    bpy.ops.mesh.primitive_torus_add(major_radius=11.5, minor_radius=1.3, major_segments=160, minor_segments=32,
                                     location=(0, 7.5, -6.5), rotation=(math.radians(90), 0, 0))
    rim = bpy.context.object
    rim.scale = (1, 1, 0.55)
    bpy.ops.object.shade_smooth()
    rm = mat("rim", (0.97, 0.58, 0.55, 1), rough=0.4, sss=0.6, sss_scale=0.4, coat=0.2)
    add_bump(rm, 'wave', 14.0, 0.12, 0.05, dist_amt=0.6, detail=1.0)
    rim.data.materials.append(rm)
    # dark blood vessels on the wall
    vm = mat("vessel", (0.22, 0.0, 0.01, 1), rough=0.35)
    for vi in range(7):
        cu2 = bpy.data.curves.new("v%d" % vi, 'CURVE')
        cu2.dimensions = '3D'
        cu2.bevel_depth = random.uniform(0.18, 0.4)
        sp2 = cu2.splines.new('BEZIER')
        n = 5
        sp2.bezier_points.add(n - 1)
        x0, z0 = random.uniform(-8, 8), random.uniform(-9, 2)
        for k, bp in enumerate(sp2.bezier_points):
            bp.co = (x0 + random.uniform(-2.5, 2.5) * k, 23.0, z0 + 1.8 * k + random.uniform(-1, 1))
            bp.handle_left_type = bp.handle_right_type = 'AUTO'
        vo = bpy.data.objects.new("v%d" % vi, cu2)
        link(vo)
        vo.data.materials.append(vm)
    pm = mat("part", (1, 0.85, 0.8, 1), rough=0.5, emis=(1, 0.8, 0.7, 1), emis_str=2.0)
    for _ in range(160):
        r = random.uniform(0.01, 0.035)
        loc = (random.uniform(-4, 4), random.uniform(-2.5, 3.0), random.uniform(-4.5, 2.5))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=12, ring_count=8, location=loc)
        bpy.context.object.data.materials.append(pm)

# lights
def area(name, loc, power, size, color=(1, 1, 1), look=(0, 0, 0)):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.energy = power
    ld.size = size
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    link(lo)
    lo.location = loc
    d = Vector(look) - Vector(loc)
    lo.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return lo


if S['env'] == 'blue':
    area("key", (-3.5, -5, 3.2), 330, 4.0, (1.0, 0.9, 0.82))
    area("fill", (4.5, -4, 0.0), 70, 5.0, (0.85, 0.92, 1.0))
    area("rim", (1.5, 4.5, 3.5), 380, 3.0, (0.7, 0.9, 1.0))
    area("under", (0, -3.5, -3.5), 50, 4.0, (1.0, 0.9, 0.9))
else:
    area("key", (-2.5, -5, 3.0), 380, 3.0, (1.0, 0.85, 0.78))
    area("fill", (3.5, -4, -0.5), 45, 4.0, (1.0, 0.6, 0.55))
    area("rim", (0.5, 3.0, 2.8), 320, 2.5, (1.0, 0.4, 0.3))

# camera
cd = bpy.data.cameras.new("cam")
cd.lens = S['lens']
cd.sensor_width = 36
cd.sensor_fit = 'HORIZONTAL'
cd.dof.use_dof = True
cd.dof.aperture_fstop = S['fs']
tgt = bpy.data.objects.new("tgt", None)
link(tgt)
tgt.location = S['look']
cd.dof.focus_object = tgt
co = bpy.data.objects.new("cam", cd)
link(co)
co.location = S['cam']
co.rotation_euler = (Vector(S['look']) - Vector(S['cam'])).to_track_quat('-Z', 'Y').to_euler()
sc.camera = co

sc.render.engine = 'CYCLES'
cy = sc.cycles
cy.samples = SMP
cy.use_denoising = True
cy.device = 'CPU'
cy.max_bounces = 8
sc.render.resolution_x = 1080
sc.render.resolution_y = 1920
sc.render.resolution_percentage = RES
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'Standard'

sc.render.filepath = os.path.abspath(OUT)
bpy.ops.render.render(write_still=True)
print("DONE", OUT, flush=True)
