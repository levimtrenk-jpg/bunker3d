import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix, Euler
random.seed(7)
RES = int(os.environ.get("RES", "55")); SMP = int(os.environ.get("SMP", "32"))
OUT = os.environ.get("OUT", "still.png")

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
col = sc.collection

# ---------- helpers ----------
def link(o):
    col.objects.link(o); return o

def principled(name, base=(0.8,0.8,0.8,1), rough=0.5, metal=0.0, trans=0.0, ior=1.45, alpha=1.0, coat=0.0,
                emis=None, emis_str=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = base
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["IOR"].default_value = ior
    b.inputs["Alpha"].default_value = alpha
    try: b.inputs["Transmission Weight"].default_value = trans
    except KeyError: pass
    try: b.inputs["Coat Weight"].default_value = coat
    except KeyError: pass
    if emis:
        b.inputs["Emission Color"].default_value = emis
        b.inputs["Emission Strength"].default_value = emis_str
    return m

def add_noise_bump(m, scale=60, strength=0.1, stretch=(1,1,1), detail=8):
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = stretch
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = strength
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    return nz

def color_ramp_noise(m, c1, c2, scale=8, stretch=(1,1,1), wave=False, wscale=6, dist=4):
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = stretch
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    if wave:
        t = nt.nodes.new("ShaderNodeTexWave"); t.inputs["Scale"].default_value = wscale
        t.inputs["Distortion"].default_value = dist; t.inputs["Detail"].default_value = 4
        out = t.outputs["Fac"]
    else:
        t = nt.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = scale; out = t.outputs["Fac"]
    nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = c1; cr.color_ramp.elements[1].color = c2
    nt.links.new(out, cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    return t

def box(name, size, loc, mat, rot=(0,0,0), bevel=0.003):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc; o.rotation_euler = rot
    o.data.materials.append(mat); link(o)
    if bevel:
        md = o.modifiers.new("bev", "BEVEL"); md.width = min(bevel, min(size)*0.45); md.segments = 3
    return o

def cyl(p1, p2, r, mat, verts=10):
    p1 = Vector(p1); p2 = Vector(p2); d = p2 - p1; L = d.length
    me = bpy.data.meshes.new("cyl"); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=L)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("cyl", me)
    o.location = (p1 + p2) / 2
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    o.data.materials.append(mat); link(o)
    for p in me.polygons: p.use_smooth = True
    return o

def lathe(name, prof, mat, loc=(0,0,0), rot=(0,0,0), seg=56, solid=0.0):
    verts = []; faces = []; n = len(prof)
    for i in range(seg):
        a = 2*math.pi*i/seg
        for (r, z) in prof: verts.append((max(r,1e-4)*math.cos(a), max(r,1e-4)*math.sin(a), z))
    for i in range(seg):
        j = (i+1) % seg
        for k in range(n-1): faces.append((i*n+k, j*n+k, j*n+k+1, i*n+k+1))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); o.location = loc; o.rotation_euler = rot
    o.data.materials.append(mat); link(o)
    if solid:
        md = o.modifiers.new("sol", "SOLIDIFY"); md.thickness = solid
    return o

def tube(points, r, mat, closed=False):
    cu = bpy.data.curves.new("tube", "CURVE"); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(len(points)-1)
    for i, p in enumerate(points): sp.points[i].co = (p[0], p[1], p[2], 1)
    sp.use_cyclic_u = closed
    o = bpy.data.objects.new("tube", cu); o.data.materials.append(mat); link(o); return o

# ---------- materials ----------
steel = principled("steel", (0.75,0.76,0.78,1), 0.28, 1.0); add_noise_bump(steel, 80, 0.05, (1,70,1))
steel_dark = principled("steel_dark", (0.35,0.36,0.38,1), 0.35, 1.0); add_noise_bump(steel_dark, 60, 0.05, (1,60,1))
plastic_grey = principled("rackplastic", (0.12,0.13,0.15,1), 0.4, 0.0, coat=0.3)
white_plastic = principled("whiteplastic", (0.9,0.9,0.88,1), 0.35)
black_rubber = principled("rubber", (0.02,0.02,0.02,1), 0.7)
ceramic = principled("ceramic", (0.55,0.42,0.28,1), 0.35, coat=0.4); add_noise_bump(ceramic, 150, 0.15)
sauce = color_ramp_noise(ceramic, (0.6,0.47,0.32,1), (0.25,0.08,0.03,1), scale=34)
# make the ramp sharper: stains only in places
cr = [n for n in ceramic.node_tree.nodes if n.type == 'VALTORGB'][0]
cr.color_ramp.elements[0].position = 0.5; cr.color_ramp.elements[1].position = 0.56
STAIN=cr
glass = principled("glass", (0.6,0.75,0.8,1), 0.06, 0, trans=0.8, ior=1.45)
water_pool = principled("pool", (0.55,0.8,1,1), 0.02, 0, trans=1.0, ior=1.33)
water_jet = principled("jet", (0.9,0.97,1,1), 0.08, 0, trans=0.6, ior=1.33, alpha=0.6, emis=(0.6,0.8,1,1), emis_str=1.4)
droplet = principled("drop", (0.9,0.97,1,1), 0.02, 0, trans=1.0, ior=1.33)
heater = principled("heater", (0.2,0.05,0.02,1), 0.4, 0.5, emis=(1.0,0.28,0.04,1), emis_str=7.0)
filter_m = principled("filter", (0.08,0.08,0.09,1), 0.55); add_noise_bump(filter_m, 120, 0.3)
tile = principled("tile", (0.12,0.12,0.13,1), 0.35, coat=0.2)
nt = tile.node_tree; b = nt.nodes["Principled BSDF"]
tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1,1,1); mp.inputs["Rotation"].default_value = (math.pi/2,0,0)
br = nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 9; br.inputs["Mortar Size"].default_value = 0.02
br.inputs["Color1"].default_value = (0.13,0.13,0.14,1); br.inputs["Color2"].default_value = (0.09,0.09,0.1,1)
br.inputs["Mortar"].default_value = (0.03,0.03,0.03,1); br.inputs["Brick Width"].default_value = 0.5; br.inputs["Row Height"].default_value = 0.25
nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = 0.6
nt.links.new(br.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
wood = principled("wood", (0.8,0.75,0.65,1), 0.3, coat=0.4)
_nt=wood.node_tree; _ck=_nt.nodes.new("ShaderNodeTexChecker"); _ck.inputs["Scale"].default_value=7; _ck.inputs["Color1"].default_value=(0.55,0.55,0.53,1); _ck.inputs["Color2"].default_value=(0.18,0.18,0.18,1)
_tc=_nt.nodes.new("ShaderNodeTexCoord"); _nt.links.new(_tc.outputs["Object"],_ck.inputs["Vector"]); _nt.links.new(_ck.outputs["Color"],_nt.nodes["Principled BSDF"].inputs["Base Color"])
cab = principled("cabinet", (0.4,0.22,0.1,1), 0.35, coat=0.3); color_ramp_noise(cab, (0.22,0.11,0.05,1), (0.5,0.3,0.15,1), stretch=(1,14,1), wave=True, wscale=4, dist=7); add_noise_bump(cab, 60, 0.05, (1,14,1)); add_noise_bump(cab, 200, 0.03)
counter = principled("counter", (0.8,0.8,0.78,1), 0.2, coat=0.3); color_ramp_noise(counter, (0.62,0.62,0.6,1), (0.93,0.93,0.9,1), scale=60)
wall = principled("wall", (0.85,0.38,0.25,1), 0.9); add_noise_bump(wall, 50, 0.15)
window_m = principled("window", (1,1,1,1), 1.0, emis=(1,1,1,1), emis_str=0.5)
led = principled("led", (1,1,1,1), 1.0, emis=(1,0.82,0.55,1), emis_str=8.0)
leaf = principled("leaf", (0.12,0.4,0.12,1), 0.5)
detergent_c = principled("tablet", (0.1,0.45,0.9,1), 0.3, coat=0.5)

# ---------- room ----------
box("floor", (6,4,0.05), (0,-1.6,-0.025), wood, bevel=0)
box("wall", (6,0.06,3.2), (0,0.37,1.6), tile, bevel=0)
box("wallpaint", (6,0.07,1.2), (0,0.375,2.6), wall, bevel=0)
# cabinets left / right
for sx in (-1, 1):
    box(f"cab{sx}", (0.6,0.6,0.82), (sx*0.6, 0.05, 0.41), cab, bevel=0.006)
    box(f"cabdoor{sx}", (0.58,0.02,0.78), (sx*0.6, -0.26, 0.41), cab, bevel=0.01)
    box(f"handle{sx}", (0.012,0.02,0.2), (sx*0.6 - sx*0.22, -0.285, 0.6), steel, bevel=0.004)
    box(f"cabinet_up{sx}", (0.6,0.34,0.7), (sx*0.6, 0.17, 1.75), cab, bevel=0.006)
for sx in (-1,1): box(f"countertop{sx}", (0.65,0.64,0.04), (sx*0.625,0.02,0.84), counter, bevel=0.004)
box("kick", (1.8,0.02,0.1), (0,-0.25,0.05), black_rubber, bevel=0)
# window glow + LED strips under upper cabinets
box("window", (0.62,0.01,0.7), (0,0.335,1.75), window_m, bevel=0)
box("frame_t", (0.66,0.03,0.02), (0,0.335,2.12), white_plastic, bevel=0.002)
box("frame_b", (0.66,0.05,0.025), (0,0.33,1.4), white_plastic, bevel=0.002)
for sx in (-1,1): box(f"led{sx}", (0.55,0.012,0.012), (sx*0.6, 0.0, 1.395), led, bevel=0)

# ---------- dishwasher tub ----------
T = 0.02
box("tub_back", (0.62,T,0.86), (0,0.31,0.43), steel_dark, bevel=0.003)
box("tub_L", (T,0.6,0.86), (-0.3,0.0,0.43), steel_dark, bevel=0.003)
box("tub_R", (T,0.6,0.86), (0.3,0.0,0.43), steel_dark, bevel=0.003)
box("tub_floor", (0.62,0.6,T), (0,0.0,0.02), steel_dark, bevel=0.003)
box("tub_roof", (0.62,0.6,T), (0,0.0,0.83), steel_dark, bevel=0.003)
box("front_frame_L", (0.03,0.04,0.86), (-0.29,-0.3,0.43), steel, bevel=0.004)
box("front_frame_R", (0.03,0.04,0.86), (0.29,-0.3,0.43), steel, bevel=0.004)
# water pool + heating element + filter
box("pool", (0.56,0.54,0.05), (0,0.0,0.055), water_pool, bevel=0.0)
pts = []
cx, cy = 0.0, 0.0
for ang in range(0, 360, 12):
    a = math.radians(ang); rx, ry = 0.22, 0.2
    pts.append((cx + rx*math.cos(a)*(1+0.12*math.cos(2*a)), cy + ry*math.sin(a)*(1+0.12*math.cos(2*a)), 0.062))
tube(pts, 0.007, heater, closed=True)
for p in (pts[0], pts[15]): cyl((p[0],p[1],0.062),(p[0],p[1],0.03), 0.009, steel)
lathe("filter", [(0.0,0.042),(0.05,0.042),(0.058,0.05),(0.058,0.085),(0.052,0.09),(0.0,0.09)], filter_m, loc=(0.02,0.02,0.0), seg=40)

# ---------- spray arms with jets ----------
ARMS=[]
def spray_arm(zc, ang, length, jets_up_len):
    d = Vector((math.cos(ang), math.sin(ang), 0))
    a = Vector((0,0,zc)) - d*length/2; b = Vector((0,0,zc)) + d*length/2
    cyl((0,0,0.04), (0,0,zc), 0.012, white_plastic)      # post
    arm = cyl(a, b, 0.016, white_plastic, verts=12); arm.scale = (1.0, 1.0, 1.0)
    cyl(a + Vector((0,0,0.0)), b, 0.0, white_plastic) if False else None
    n = 9
    for i in range(n):
        t = (i + 0.5) / n; p = a + (b - a) * t
        side = -1 if i % 2 else 1
        tilt = Vector((side*0.25, -0.45, 1)).normalized()
        base = p + Vector((0,0,0.016))
        tip = base + tilt * jets_up_len * (0.65 + 0.35*random.random())
        cyl(base, base + tilt*0.012, 0.006, black_rubber, verts=8)
        # jet: slim cone built by hand
        me = bpy.data.meshes.new("jet"); bm = bmesh.new()
        L = (tip - base).length
        bmesh.ops.create_cone(bm, cap_ends=False, segments=10, radius1=0.004, radius2=0.02, depth=L)
        bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new("jet", me); o.location = (base + tip) / 2
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (tip - base).to_track_quat('Z', 'Y')
        o.data.materials.append(water_jet); link(o)
        for p2 in me.polygons: p2.use_smooth = True
        # droplets along jet
        for k in range(70):
            u = random.random()
            pos = base + (tip - base) * u + Vector((random.uniform(-1,1), random.uniform(-1,1), random.uniform(-1,1))) * (0.006 + 0.05*u)
            r = random.uniform(0.002, 0.005)
            me2 = bpy.data.meshes.new("dr"); bm2 = bmesh.new(); bmesh.ops.create_uvsphere(bm2, u_segments=10, v_segments=6, radius=r)
            bm2.to_mesh(me2); bm2.free()
            for p3 in me2.polygons: p3.use_smooth = True
            d_o = bpy.data.objects.new("dr", me2); d_o.location = pos; d_o.data.materials.append(droplet); link(d_o)

_b=set(bpy.data.objects); spray_arm(0.14, math.radians(25), 0.46, 0.34)
ARMS.append((0.14,[o for o in bpy.data.objects if o not in _b and o.name.split('.')[0] in ('cyl','jet','dr') and o.location.z>0.1]))

_b=set(bpy.data.objects); spray_arm(0.53, math.radians(-30), 0.4, 0.22)
ARMS.append((0.53,[o for o in bpy.data.objects if o not in _b and o.name.split('.')[0] in ('cyl','jet','dr')]))


# ---------- racks ----------
def rack(z, w=0.54, d=0.52, xs=13, ys=7):
    for i in range(xs):
        x = -w/2 + w*i/(xs-1); cyl((x,-d/2,z),(x,d/2,z), 0.0028, plastic_grey, verts=6)
    for j in range(ys):
        y = -d/2 + d*j/(ys-1); cyl((-w/2,y,z+0.004),(w/2,y,z+0.004), 0.0028, plastic_grey, verts=6)
    for (x1,y1,x2,y2) in [(-w/2,-d/2,w/2,-d/2),(-w/2,d/2,w/2,d/2),(-w/2,-d/2,-w/2,d/2),(w/2,-d/2,w/2,d/2)]:
        cyl((x1,y1,z+0.012),(x2,y2,z+0.012), 0.005, plastic_grey, verts=8)
        for (px,py) in [(x1,y1)]: cyl((px,py,z),(px,py,z+0.012), 0.005, plastic_grey, verts=8)
rack(0.2); rack(0.585)
# plate tines (lower rack)
n_dir = Vector((math.cos(math.radians(22)), math.sin(math.radians(22)), 0))
t_dir = Vector((-n_dir.y, n_dir.x, 0))
for k in range(8):
    base = n_dir * (-0.245 + k*0.07) - t_dir * 0.0
    for s in (-0.15, 0.0, 0.15):
        p = base + t_dir * s
        cyl((p.x,p.y,0.2),(p.x,p.y,0.3), 0.0035, plastic_grey, verts=6)

# ---------- plates (dirty, ceramic) ----------
plate_prof = [(0.0,0.008),(0.07,0.008),(0.105,0.012),(0.122,0.02),(0.126,0.018),(0.124,0.014),(0.1,0.003),(0.07,0.0),(0.0,0.0)]
for k in range(7):
    p = n_dir * (-0.21 + k*0.07) + Vector((0.0, 0.0, 0.2 + 0.131))
    lathe(f"plate{k}", plate_prof, ceramic, loc=p, rot=(0, math.pi/2, math.radians(22)), seg=64)
# bowl and glasses on upper rack
glass_prof = [(0.0,0.0),(0.03,0.0),(0.036,0.02),(0.042,0.13)]
for i, (gx, gy) in enumerate([(-0.18,-0.12),(-0.05,-0.1),(0.08,-0.12),(0.2,-0.08),(-0.14,0.12),(0.0,0.14),(0.14,0.13)]):
    lathe(f"glass{i}", glass_prof, glass, loc=(gx,gy,0.59), seg=40, solid=0.0025)
bowl_prof = [(0.0,0.0),(0.045,0.0),(0.085,0.04),(0.11,0.09),(0.112,0.092),(0.108,0.09),(0.082,0.04),(0.04,0.004),(0.0,0.004)]
lathe("bowl", bowl_prof, ceramic, loc=(-0.12,0.02,0.59), seg=56)

# ---------- door (open, hinged at the bottom) ----------
th = math.radians(78); hinge = Vector((0,-0.31,0.1))
R = Matrix.Rotation(th, 3, 'X')
def door_part(name, size, local, mat, bevel=0.004):
    loc = hinge + R @ Vector(local)
    return box(name, size, loc, mat, rot=(th,0,0), bevel=bevel)
door_part("door_outer", (0.6,0.04,0.78), (0,-0.0,0.39), steel_dark)
door_part("door_inner", (0.56,0.012,0.74), (0,0.024,0.39), steel_dark, 0.005)
door_part("gasket", (0.57,0.014,0.01), (0,0.03,0.0), black_rubber, 0.003)
door_part("disp_body", (0.16,0.03,0.12), (-0.12,0.045,0.62), white_plastic, 0.006)
DLID=door_part("disp_lid", (0.07,0.006,0.1), (-0.07,0.062,0.62), white_plastic, 0.004); DLID0=DLID.location.copy()
door_part("tablet", (0.04,0.012,0.03), (-0.15,0.058,0.62), detergent_c, 0.005)
door_part("rinse_cap", (0.04,0.012,0.04), (0.08,0.045,0.62), steel, 0.005)
door_part("ctrl", (0.5,0.01,0.06), (0,-0.025,0.72), black_rubber, 0.004)
door_part("handle_bar", (0.46,0.03,0.022), (0,-0.045,0.755), steel, 0.008)
door_part("led", (0.12,0.004,0.014), (0.14,-0.032,0.72), principled("ledg",(0,0,0,1),0.3,emis=(0.2,1,0.5,1),emis_str=6), 0.001)
for _i in range(7):
    door_part(f"rib{_i}", (0.008,0.006,0.62), (-0.24+_i*0.08,0.032,0.34), steel, 0.002)
door_part("seal_L", (0.012,0.02,0.74), (-0.285,0.03,0.39), black_rubber, 0.004)
door_part("seal_R", (0.012,0.02,0.74), (0.285,0.03,0.39), black_rubber, 0.004)
door_part("seal_T", (0.57,0.02,0.012), (0,0.03,0.755), black_rubber, 0.004)
door_part("button1", (0.03,0.012,0.02), (-0.18,-0.03,0.74), steel, 0.002)
door_part("button2", (0.03,0.012,0.02), (-0.12,-0.03,0.74), steel, 0.002)

# ---------- counter props ----------
lathe("jar", [(0.0,0.0),(0.045,0.0),(0.05,0.02),(0.05,0.16),(0.045,0.17),(0.0,0.17)], glass, loc=(-0.65,0.1,0.86), seg=40, solid=0.003)
lathe("kettle", [(0.0,0.0),(0.07,0.0),(0.085,0.05),(0.07,0.15),(0.04,0.2),(0.0,0.21)], steel, loc=(0.65,0.12,0.86), seg=48)
for i in range(11):
    a = i*0.57; lathe(f"leaf{i}", [(0.0,0.0),(0.02,0.1),(0.0,0.2)], leaf, loc=(-0.65+0.015*math.cos(a), 0.1+0.015*math.sin(a), 1.06), rot=(0.5*math.cos(a), 0.5*math.sin(a), 0), seg=8)
box("board", (0.3,0.2,0.025), (0.65,-0.1,0.875), wood, bevel=0.004)

# ---------- lights ----------
def light(name, kind, loc, energy, color=(1,1,1), size=0.3, rot=None, shape=None):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if kind == 'AREA': ld.size = size; ld.shape = shape or 'RECTANGLE'; ld.size_y = size
    if kind == 'SUN': ld.angle = math.radians(2.0)
    if kind == 'POINT': ld.shadow_soft_size = size
    o = bpy.data.objects.new(name, ld); o.location = loc
    if rot: o.rotation_euler = rot
    link(o); return o
light("inside", 'AREA', (0.0, 0.0, 0.8), 25, (1,0.95,0.88), size=0.45, rot=(0,0,0))   # points down
light("key_left", 'AREA', (-1.6, -1.4, 1.6), 60, (1.0,0.7,0.5), size=1.2, rot=(math.radians(60),0,math.radians(-38)))
light("fill_right", 'AREA', (1.5, -1.5, 1.2), 90, (0.9,0.92,1.0), size=1.5, rot=(math.radians(75),0,math.radians(40)))
light("window_glow", 'AREA', (0.0, 0.0, 1.75), 10, (0.85,0.93,1.0), size=0.6, rot=(math.radians(90),0,0))
light("rim", 'AREA', (0.0, 0.2, 0.7), 6, (1,0.5,0.15), size=0.2, rot=(0,0,0))

w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
bgn = w.node_tree.nodes["Background"]; bgn.inputs["Color"].default_value = (0.09,0.11,0.15,1); bgn.inputs["Strength"].default_value = 0.2

# ---------- camera ----------
cam_d = bpy.data.cameras.new("cam"); cam_d.lens = 38; cam_d.sensor_fit = 'HORIZONTAL'
cam = bpy.data.objects.new("cam", cam_d); cam.location = (0.35, -1.15, 0.95); link(cam)
tgt = bpy.data.objects.new("tgt", None); tgt.location = (0.0, 0.0, 0.42); link(tgt)
tc_ = cam.constraints.new('TRACK_TO'); tc_.target = tgt; tc_.track_axis = 'TRACK_NEGATIVE_Z'; tc_.up_axis = 'UP_Y'
cam_d.dof.use_dof = True; cam_d.dof.focus_object = tgt; cam_d.dof.aperture_fstop = 4.0
sc.camera = cam

# ---------- extra props: faucet + stream, flow arrows ----------
chrome = principled("chrome",(0.9,0.9,0.92,1),0.12,1.0)
FX,FY=-0.62,0.2
cyl((FX,FY,0.86),(FX,FY,1.12),0.016,chrome,verts=16)
tube([(FX,FY,1.12),(FX,FY-0.03,1.2),(FX,FY-0.12,1.2),(FX,FY-0.19,1.15),(FX,FY-0.2,1.1)],0.014,chrome)
box("tap_knob",(0.02,0.02,0.07),(FX+0.04,FY,0.93),chrome,bevel=0.004)
# --- real sink: boolean-cut the left countertop + cabinet, steel basin inside ---
SXc,SYc=-0.62,0.0
cutter=box("sinkcut",(0.38,0.30,0.30),(SXc,SYc,0.76),steel,bevel=0.0); cutter.hide_render=True; cutter.hide_viewport=True
for nm in ("countertop-1","cab-1"):
    ob=bpy.data.objects[nm]; md=ob.modifiers.new("hole","BOOLEAN"); md.operation='DIFFERENCE'; md.object=cutter
sk=principled("sinksteel",(0.8,0.82,0.85,1),0.22,1.0); add_noise_bump(sk,90,0.04,(1,60,1))
FLOOR=0.63
box("basin_floor",(0.38,0.30,0.012),(SXc,SYc,FLOOR),sk,bevel=0.002)
for nm,sz,loc in [("bw_l",(0.012,0.30,0.25),(SXc-0.185,SYc,FLOOR+0.12)),("bw_r",(0.012,0.30,0.25),(SXc+0.185,SYc,FLOOR+0.12)),
                  ("bw_f",(0.38,0.012,0.25),(SXc,SYc-0.145,FLOOR+0.12)),("bw_b",(0.38,0.012,0.25),(SXc,SYc+0.145,FLOOR+0.12))]:
    box(nm,sz,loc,sk,bevel=0.002)
for nm,sz,loc in [("rim_l",(0.03,0.34,0.012),(SXc-0.205,SYc,0.866)),("rim_r",(0.03,0.34,0.012),(SXc+0.205,SYc,0.866)),
                  ("rim_f",(0.44,0.03,0.012),(SXc,SYc-0.165,0.866)),("rim_b",(0.44,0.03,0.012),(SXc,SYc+0.165,0.866))]:
    box(nm,sz,loc,chrome,bevel=0.004)
cyl((SXc,SYc+0.06,FLOOR+0.007),(SXc,SYc+0.06,FLOOR+0.012),0.03,black_rubber,verts=24)
SINKW=box("sinkwater",(0.36,0.28,0.3),(SXc,SYc,FLOOR+0.157),water_pool,bevel=0.0)   # scaled in z over time
# dirty dishes waiting in the sink
for k in range(4):
    lathe(f"sdish{k}",plate_prof,ceramic,loc=(SXc-0.05+0.03*k,SYc+0.0,FLOOR+0.02+0.012*k),rot=(0.08*k,0.05*k,0),seg=48)
lathe("sglass",glass_prof,glass,loc=(SXc+0.1,SYc-0.05,FLOOR+0.014),seg=32,solid=0.0025)
# soap pump + sponge beside the sink
lathe("soapb",[(0.0,0.0),(0.032,0.0),(0.036,0.02),(0.036,0.13),(0.02,0.16),(0.0,0.16)],principled("soapm",(0.2,0.6,0.9,1),0.25,coat=0.5),loc=(SXc+0.3,0.12,0.86),seg=32)
cyl((SXc+0.3,0.12,1.02),(SXc+0.3,0.12,1.06),0.006,chrome,verts=10); cyl((SXc+0.3,0.12,1.06),(SXc+0.27,0.12,1.06),0.005,chrome,verts=10)
box("sponge",(0.09,0.06,0.03),(SXc+0.27,-0.1,0.875),principled("spongem",(0.95,0.8,0.2,1),0.9),bevel=0.008)
box("spongeg",(0.09,0.06,0.012),(SXc+0.27,-0.1,0.866),principled("spongeg",(0.1,0.5,0.2,1),0.9),bevel=0.004)
STREAM=cyl((FX,SYc,1.1),(FX,SYc,FLOOR+0.12),0.009,water_jet,verts=12)
# the plant (jar + leaves) steps aside while the sink is on screen
PLANT=[(o,o.location.copy()) for o in bpy.data.objects if o.name.startswith(("jar","leaf"))]
SPL=[]
for k in range(26):
    me=bpy.data.meshes.new("sp"); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=8,v_segments=5,radius=random.uniform(0.003,0.006)); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new("sp",me); o.data.materials.append(droplet); link(o); SPL.append((o,random.uniform(0,6.28),random.uniform(0.02,0.07)))
arrow_m=principled("arrow",(0.2,0.8,1,1),0.3,emis=(0.2,0.8,1,1),emis_str=9.0)
PATH=[Vector(p) for p in [(0.2,0.27,0.1),(0.2,0.27,0.72),(-0.2,0.27,0.72),(-0.2,0.27,0.1),(0.2,0.27,0.1)]]
ARR=[]
for i in range(14):
    me=bpy.data.meshes.new("ar"); bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=12,radius1=0.022,radius2=0.0,depth=0.06); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new("ar",me); o.data.materials.append(arrow_m); o.rotation_mode='QUATERNION'; link(o); ARR.append(o)
SEGL=[(PATH[i+1]-PATH[i]).length for i in range(4)]; TOT=sum(SEGL)
def path_at(u):
    d=(u%1.0)*TOT
    for i,L in enumerate(SEGL):
        if d<=L: return PATH[i]+(PATH[i+1]-PATH[i])*(d/L),(PATH[i+1]-PATH[i]).normalized()
        d-=L
    return PATH[0],(PATH[1]-PATH[0]).normalized()

# ---------- animation ----------
FPS=int(os.environ.get('FPS','24')); DUR=float(os.environ.get('DUR','44.6'))
emps=[]
for zc,objs in ARMS:
    e=bpy.data.objects.new('arm_e',None); e.location=(0,0,zc); link(e); emps.append(e); bpy.context.view_layer.update()
    for o in objs: o.parent=e; o.matrix_parent_inverse=e.matrix_world.inverted()
hn=heater.node_tree.nodes["Principled BSDF"]
dispW=hinge+R@Vector((-0.12,0.045,0.62))
def L(a,b,u): return a+(b-a)*u
V=Vector
# (t0,t1, cam0, cam1, tgt0, tgt1, lens)
SHOTS=[
 (0.0,5.3, V((-0.25,-0.6,1.2)),V((-0.48,-0.42,1.12)), V((-0.62,0.02,0.9)),V((-0.62,0.0,0.88)),45),
 (5.3,9.6, V((0.5,-1.4,1.0)),V((0.15,-1.0,0.75)), V((0,-0.1,0.45)),V((0,-0.1,0.45)),38),
 (9.6,12.5, V((0.1,-0.5,0.2)),V((0.05,-0.35,0.13)), V((0,0.05,0.06)),V((0,0.05,0.06)),35),
 (12.5,15.5, V((0.35,-0.45,0.25)),V((-0.1,-0.45,0.3)), V((0,0.0,0.12)),V((0,0.0,0.14)),35),
 (15.5,18.5, V((0.0,-0.5,0.5)),V((0.2,-0.5,0.62)), V((0,0,0.5)),V((0,0,0.5)),35),
 (18.5,21.7, V((0.0,-1.2,0.6)),V((0.0,-1.0,0.55)), V((0,0.0,0.4)),V((0,0.0,0.4)),30),
 (21.7,25.3, V((0.2,-0.35,0.2)),V((0.1,-0.25,0.14)), V((0.02,0.02,0.07)),V((0.02,0.02,0.07)),35),
 (25.3,29.7, V((-0.25,-0.4,0.22)),V((0.15,-0.4,0.2)), V((0,0,0.07)),V((0,0,0.07)),35),
 (29.7,37.4, dispW+V((0.12,-0.2,0.28)),dispW+V((0.06,-0.14,0.2)), dispW,dispW,40),
 (37.4,99.0, V((0.1,-0.9,0.7)),V((0.6,-1.7,1.1)), V((0,-0.1,0.5)),V((0,-0.1,0.5)),36),
]
def pose(f):
    t=f/FPS; tn=t/DUR
    for i,e in enumerate(emps): e.rotation_euler=(0,0,(1 if i==0 else -1)*t*math.radians(150)*(0.4+0.6*min(1,t/10)))
    STAIN.color_ramp.elements[0].position=0.5+0.45*max(0,(t-12.0)/26.0); STAIN.color_ramp.elements[1].position=STAIN.color_ramp.elements[0].position+0.06
    for a,b,c0,c1,g0,g1,ln in SHOTS:
        if a<=t<b:
            u=(t-a)/min(b-a,DUR-a); cam.location=L(c0,c1,u); tgt.location=L(g0,g1,u); cam_d.lens=ln; break
    # faucet stream wobble + splashes
    on = 1.0 if t<5.4 else 0.0
    STREAM.hide_render = not on
    SINKW.scale.z = 0.2+0.6*min(1,t/5.3); SINKW.location.z = FLOOR+0.007+0.15*SINKW.scale.z
    for o,l0 in PLANT: o.location = l0+(Vector((-0.23,0.1,0)) if t<5.35 else Vector((0,0,0)))
    for o,ph,r in SPL:
        o.hide_render = not on
        k=(t*3+ph)%1.0
        o.location=(FX+math.cos(ph*5+t*20)*r*(0.4+k),SYc+math.sin(ph*7+t*20)*r*(0.4+k),0.70+0.1*math.sin(k*math.pi))
    # flow arrows only in explainer shot
    show = 12.4<=t<21.7
    for i,o in enumerate(ARR):
        o.hide_render = not show
        if show:
            p,d=path_at(i/len(ARR)+t*0.09); o.location=p; o.rotation_quaternion=d.to_track_quat('Z','Y')
    # heater warming up
    hu=max(0,min(1,(t-25.3)/4.0)); hn.inputs["Emission Strength"].default_value=0.4+9.0*hu
    # dispenser lid opens ~ when water hot
    lu=max(0,min(1,(t-33.0)/1.5)); DLID.location=DLID0+R@Vector((0.075*lu,0.0,0.0))
    bpy.context.view_layer.update()
# ---------- render ----------
sc.render.engine = 'CYCLES'
cy = sc.cycles; cy.samples = SMP; cy.use_denoising = True; cy.device = 'CPU'
cy.max_bounces = 6; cy.transmission_bounces = 12; cy.transparent_max_bounces = 16; cy.glossy_bounces = 4; cy.diffuse_bounces = 3
sc.render.resolution_x = 1080; sc.render.resolution_y = 1920; sc.render.resolution_percentage = RES
sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = -0.4
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
sc.render.image_settings.file_format = 'PNG'
os.makedirs('frames',exist_ok=True)
for f in [int(x) for x in os.environ['FL'].split(',')]:
    pose(f); sc.render.filepath=os.path.abspath(f'frames/f{f:04d}.png'); bpy.ops.render.render(write_still=True); print('FRAME',f,flush=True)
print("DONE")
