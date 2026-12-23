import os
# Human scenes for the eye-crust video: sleeper in bed (night), day face + wall clock, crying face, x-ray face.
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix, bvhtree, noise
here = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.join(here, "..")
sys.path.insert(0, os.path.join(REPO, "humans")); sys.path.insert(0, here)
import hload
import eyemacro as E
HL = os.path.join(REPO, "humans", "lib"); MC = os.path.join(REPO, "humans", "mocap")

def link(o): bpy.context.scene.collection.objects.link(o); return o

def keys(rig, vals):
    for o in rig.children_recursive:
        if o.type == 'MESH' and o.data.shape_keys:
            kb = o.data.shape_keys.key_blocks
            for k, v in vals.items():
                if k in kb: kb[k].value = v

def eyes_green(rig, hue=0.62, sat=0.8):
    """tint the irises toward the macro eye's green (same woman in every shot); a hue shift leaves the white sclera white"""
    for o in rig.children_recursive:
        if o.type != 'MESH' or not o.name.endswith(".high-poly"): continue
        for ms in o.material_slots:
            nt = ms.material.node_tree; tree = [nt] + [n.node_tree for n in nt.nodes if n.type == 'GROUP']
            for t in tree:
                for b in [n for n in t.nodes if n.type == 'BSDF_PRINCIPLED']:
                    inp = b.inputs["Base Color"]
                    if not inp.links: continue
                    src = inp.links[0].from_socket; hs = t.nodes.new("ShaderNodeHueSaturation")
                    hs.inputs["Hue"].default_value = hue; hs.inputs["Saturation"].default_value = sat
                    t.links.new(src, hs.inputs["Color"]); t.links.new(hs.outputs["Color"], inp)

def darken(rig, mul=(0.74, 0.64, 0.58)):
    """deeper, warmer skin tone (Levi 22.12: faces a bit darker): multiply the skin base colour inside the body group"""
    if not rig.get("eyes_green"): eyes_green(rig); rig["eyes_green"] = 1     # same green eyes as the macro eye in every shot (once)
    done = set()
    for o in rig.children_recursive:
        if o.type != 'MESH' or not o.name.endswith(".body"): continue
        for ms in o.material_slots:
            for nd in ms.material.node_tree.nodes:
                if nd.type != 'GROUP' or nd.node_tree.name in done: continue
                t = nd.node_tree; done.add(t.name)
                for b in [n for n in t.nodes if n.type == 'BSDF_PRINCIPLED']:
                    inp = b.inputs["Base Color"]
                    mx = t.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs["Factor"].default_value = 1.0
                    mx.inputs["B"].default_value = (*mul, 1)
                    if inp.links:
                        src = inp.links[0].from_socket; t.links.new(src, mx.inputs["A"])
                    else:
                        mx.inputs["A"].default_value = inp.default_value
                    t.links.new(mx.outputs[2], inp)
                    if not b.inputs["Normal"].links and not any(n.name == "poreBump" for n in t.nodes):   # pores + fine lines: less waxy skin
                        tc = t.nodes.new("ShaderNodeTexCoord"); vo = t.nodes.new("ShaderNodeTexVoronoi"); vo.feature = 'SMOOTH_F1'; vo.inputs["Scale"].default_value = 2600
                        nz = t.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 900; nz.inputs["Detail"].default_value = 6
                        t.links.new(tc.outputs["Object"], vo.inputs["Vector"]); t.links.new(tc.outputs["Object"], nz.inputs["Vector"])
                        ad = t.nodes.new("ShaderNodeMath"); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.4
                        t.links.new(nz.outputs["Fac"], ad.inputs[0]); t.links.new(vo.outputs["Distance"], ad.inputs[2])
                        bp = t.nodes.new("ShaderNodeBump"); bp.name = "poreBump"; bp.inputs["Strength"].default_value = 0.22; bp.inputs["Distance"].default_value = 0.00025
                        t.links.new(ad.outputs[0], bp.inputs["Height"]); t.links.new(bp.outputs["Normal"], b.inputs["Normal"])
                        rn = t.nodes.new("ShaderNodeTexNoise"); rn.inputs["Scale"].default_value = 60; t.links.new(tc.outputs["Object"], rn.inputs["Vector"])
                        if not b.inputs["Roughness"].links:
                            rm = t.nodes.new("ShaderNodeMapRange"); rm.inputs[3].default_value = 0.36; rm.inputs[4].default_value = 0.58
                            t.links.new(rn.outputs["Fac"], rm.inputs[0]); t.links.new(rm.outputs[0], b.inputs["Roughness"])

def load(name="man", vals=None, loc=(0, 0, 0), yaw=0.0):
    rig = hload.load_character(name, lib=HL, location=loc, yaw=yaw)
    darken(rig)
    hload.hold(rig, os.path.join(MC, "82_08.bvh"), 30)
    bpy.context.scene.frame_set(1)
    if vals: keys(rig, vals)
    bpy.context.view_layer.update()
    return rig

def part(rig, suffix):
    for o in rig.children_recursive:
        if o.name.endswith(suffix): return o

def eval_pts(o):
    dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); me = ev.to_mesh()
    pts = [o.matrix_world @ v.co for v in me.vertices]; ev.to_mesh_clear(); return pts

def body_bvh(rig, extra=("suit", "shirt", "short", "pants", "jeans")):
    bm = bmesh.new(); dg = bpy.context.evaluated_depsgraph_get()
    for o in rig.children_recursive:
        if o.type != 'MESH': continue
        if not (o.name.endswith(".body") or any(k in o.name for k in extra)): continue
        ev = o.evaluated_get(dg); me = ev.to_mesh(); b2 = bmesh.new(); b2.from_mesh(me); b2.transform(o.matrix_world)
        tmp = bpy.data.meshes.new("tmp"); b2.to_mesh(tmp); b2.free(); bm.from_mesh(tmp); bpy.data.meshes.remove(tmp); ev.to_mesh_clear()
    t = bvhtree.BVHTree.FromBMesh(bm); return t, bm

def eye_info(rig):
    """world centres of both eyes (left/right of the character) and their radius"""
    pts = eval_pts(part(rig, ".high-poly"))
    hb = rig.matrix_world @ rig.pose.bones["head"].matrix
    side = hb.to_3x3().col[0]
    c = sum(pts, Vector()) / len(pts)
    L = [p for p in pts if (p - c).dot(side) > 0]; Rr = [p for p in pts if (p - c).dot(side) <= 0]
    cl = sum(L, Vector()) / len(L); cr = sum(Rr, Vector()) / len(Rr)
    rad = max((p - cl).length for p in L)
    return cl, cr, rad, hb

def area(name, loc, aim, power, size, col, shape='DISK'):
    L = bpy.data.lights.new(name, 'AREA'); L.energy = power; L.size = size; L.color = col; L.shape = shape
    o = bpy.data.objects.new(name, L); link(o); o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o

def camera(loc, aim, lens=50, fstop=2.8, focus=None):
    c = bpy.data.cameras.new("cam"); c.lens = lens; c.sensor_width = 36; c.clip_start = 0.01
    o = bpy.data.objects.new("cam", c); link(o); o.location = loc
    d = Vector(aim) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = focus or d.length
    bpy.context.scene.camera = o; return o

def mat(name, col, rough=0.5, **kw):
    m = E.newmat(name, col, rough); b = m.node_tree.nodes["Principled BSDF"]
    for k, v in kw.items(): b.inputs[k].default_value = v
    return m

def fabric(name, col, scale=900, rough=0.85, stripe=None):
    m = mat(name, col, rough, **{"Sheen Weight": 0.6})
    t = m.node_tree; b = t.nodes["Principled BSDF"]; tc = t.nodes.new("ShaderNodeTexCoord")
    wv = t.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = scale; wv.inputs["Distortion"].default_value = 0.3
    w2 = t.nodes.new("ShaderNodeTexWave"); w2.bands_direction = 'Y'; w2.inputs["Scale"].default_value = scale; w2.inputs["Distortion"].default_value = 0.3
    t.links.new(tc.outputs["Object"], wv.inputs["Vector"]); t.links.new(tc.outputs["Object"], w2.inputs["Vector"])
    ad = t.nodes.new("ShaderNodeMath"); ad.operation = 'ADD'; t.links.new(wv.outputs["Fac"], ad.inputs[0]); t.links.new(w2.outputs["Fac"], ad.inputs[1])
    bp = t.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25; bp.inputs["Distance"].default_value = 0.0005
    t.links.new(ad.outputs[0], bp.inputs["Height"]); t.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    if stripe:
        st = t.nodes.new("ShaderNodeTexWave"); st.bands_direction = 'X'; st.inputs["Scale"].default_value = stripe; st.inputs["Distortion"].default_value = 0
        cr = t.nodes.new("ShaderNodeValToRGB"); e = cr.color_ramp.elements; e[0].position = 0.45; e[0].color = (*col, 1); e[1].position = 0.55; e[1].color = (col[0] * 0.8, col[1] * 0.85, col[2] * 0.95, 1)
        t.links.new(tc.outputs["Object"], st.inputs["Vector"]); t.links.new(st.outputs["Fac"], cr.inputs["Fac"]); t.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    return m

def box(name, loc, size, m, bevel=0.01):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.active_object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        bv = o.modifiers.new("b", 'BEVEL'); bv.width = bevel; bv.segments = 4
    o.data.materials.append(m); return o

def duvet(rig, mattress_top, x0, x1, y0, y1, m, seed=2):
    """quilt draped over the lying body: raycast down onto body/mattress, soft folds"""
    tree, bm = body_bvh(rig)
    nx, ny = 90, 110
    verts = []; faces = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx; y = y0 + (y1 - y0) * j / ny
            hit = tree.ray_cast(Vector((x, y, 3.0)), Vector((0, 0, -1)))
            z = mattress_top
            if hit[0] is not None: z = max(z, hit[0].z)
            verts.append([x, y, z])
    # smooth the height field (fabric bridges gaps), then lift + folds
    W = nx + 1
    zs = [v[2] for v in verts]
    for it in range(12):
        nz = zs[:]
        for j in range(1, ny):
            for i in range(1, nx):
                k = j * W + i
                nz[k] = max(zs[k], (zs[k - 1] + zs[k + 1] + zs[k - W] + zs[k + W]) / 4.0 * 0.6 + zs[k] * 0.4)
        zs = nz
    for k, v in enumerate(verts):
        x, y = v[0], v[1]
        edge = min(x - x0, x1 - x, 0.3) / 0.3
        fold = 0.012 * math.sin(x * 23 + 3 * noise.noise(Vector((x * 2, y * 2, seed)))) + 0.02 * noise.noise(Vector((x * 3.0, y * 3.0, seed + 1)))
        z = zs[k] + 0.045 + fold
        # hang over the mattress sides
        if edge < 1: z = lerp_(mattress_top - 0.25, z, edge ** 0.5)
        v[2] = z
    for j in range(ny):
        for i in range(nx):
            a = j * W + i; faces.append((a, a + 1, a + W + 1, a + W))
    me = bpy.data.meshes.new("duvet"); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new("duvet", me); link(o); sd = o.modifiers.new("s", 'SOLIDIFY'); sd.thickness = 0.03
    sb = o.modifiers.new("sub", 'SUBSURF'); sb.levels = 1; sb.render_levels = 1
    o.data.materials.append(m); bm.free(); return o

def lerp_(a, b, t): return a + (b - a) * t

def bedroom(night=True):
    """bed, pillow, headboard, wall with window (moon outside), bedside table + lamp"""
    wall = mat("wall", (0.55, 0.52, 0.48), 0.9)
    box("wallback", (0, 2.6, 1.5), (3.0, 0.05, 1.6), wall, 0)
    box("wallside", (-1.6, 0.8, 1.5), (0.05, 2.0, 1.6), wall, 0)
    box("floor", (0, 0.8, -0.02), (3.0, 2.5, 0.02), mat("floor", (0.30, 0.20, 0.13), 0.45), 0)
    wood = mat("wood", (0.22, 0.14, 0.09), 0.5)
    box("headboard", (0, 2.18, 0.85), (0.95, 0.05, 0.42), wood, 0.02)
    box("bedframe", (0, 1.0, 0.20), (0.95, 1.18, 0.12), wood, 0.02)
    box("mattress", (0, 1.0, 0.43), (0.90, 1.13, 0.11), fabric("mattress", (0.80, 0.80, 0.78)), 0.05)
    # window on the side wall with the moon outside
    box("winframe", (-1.56, 1.2, 1.35), (0.04, 0.55, 0.55), mat("alu", (0.75, 0.75, 0.74), 0.35), 0.005)
    sky = mat("sky", (0.0, 0.0, 0.0), 1.0, **{"Emission Color": (0.05, 0.08, 0.18, 1), "Emission Strength": 1.0 if night else 6.0})
    box("sky", (-1.62, 1.2, 1.35), (0.01, 0.50, 0.50), sky, 0)
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=0.06, fill_type='NGON', location=(-1.60, 1.05, 1.55), rotation=(0, math.pi / 2, 0))
    mo = bpy.context.active_object; mo.data.materials.append(mat("moon", (0, 0, 0), 1, **{"Emission Color": (0.9, 0.92, 1.0, 1), "Emission Strength": 25.0}))
    # curtains
    cm = fabric("curtain", (0.35, 0.38, 0.45), 600)
    for k, yy in enumerate((0.55, 1.85)):
        bm = bmesh.new(); W, H = 24, 30
        vs = [[bm.verts.new((-1.50 + 0.025 * math.sin(i * 1.3), yy - 0.18 + 0.36 * i / W, 0.55 + 1.5 * j / H)) for i in range(W + 1)] for j in range(H + 1)]
        for j in range(H):
            for i in range(W): bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
        me = bpy.data.meshes.new("cur%d" % k); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("cur%d" % k, me); link(o); o.data.materials.append(cm)
        for p in me.polygons: p.use_smooth = True
    # bedside table + lamp (off at night)
    box("nightstand", (0.75 + 0.45, 1.9, 0.28), (0.22, 0.2, 0.28), wood, 0.01)
    bpy.ops.mesh.primitive_cone_add(radius1=0.12, radius2=0.08, depth=0.18, location=(1.2, 1.9, 0.85))
    sh = bpy.context.active_object; sh.data.materials.append(fabric("shade", (0.85, 0.80, 0.70), 700))
    return

def pillow(center, m):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * 0.72, v.co.y * 0.46, v.co.z * 0.14))
    me = bpy.data.meshes.new("pillow"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("pillow", me); link(o); o.location = center
    s = o.modifiers.new("s", 'SUBSURF'); s.levels = 3; s.render_levels = 3
    # puffy: cast to sphere a bit + dent where the head lies
    c = o.modifiers.new("c", 'CAST'); c.factor = 0.35
    d = o.modifiers.new("d", 'DISPLACE'); tx = bpy.data.textures.new("pw", 'CLOUDS'); tx.noise_scale = 0.08; d.texture = tx; d.strength = 0.012
    o.data.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return o

def sleeper(night=True, T=0.5, crust=False, xray=False, name="man", eyes=None):
    bedroom(night)
    rig = load(name, eyes if eyes is not None else {"eyeBlinkLeft": 1.0, "eyeBlinkRight": 1.0, "mouthClose": 0.2})
    # lie on the back: head toward +Y, face up
    rig.rotation_euler = (math.radians(-90), 0, 0)
    rig.location = (0, 0.25, 0.68)
    pb = rig.pose.bones
    for b, ax, deg in (("upperarm_l", 'Y', 0), ("head", 'X', 8)):
        pb[b].rotation_mode = 'XYZ'; e = list(pb[b].rotation_euler); e['XYZ'.index(ax)] += math.radians(deg); pb[b].rotation_euler = e
    bpy.context.view_layer.update()
    cl, cr, rad, hb = eye_info(rig)
    head = hb.translation
    pil = pillow((head.x, head.y + 0.04, 0.60), fabric("pillowcase", (0.70, 0.73, 0.80), 900))
    duvet(rig, 0.54, -0.92, 0.92, -0.95, head.y - 0.19, fabric("duvet", (0.42, 0.50, 0.66), 700, stripe=6))
    for o in rig.children_recursive:
        if "suit" in o.name or "shoes" in o.name: o.hide_render = True
    # breathing: T moves the chest a little (handled by duvet height in film); slight head turn
    if night:
        area("moon", (-1.45, 1.6, 1.35), (head.x, head.y, head.z), 60, 0.25, (0.50, 0.64, 1.0))
        area("fill", (1.2, 0.0, 2.0), (0, 1.0, 0.6), 2.5, 2.0, (0.30, 0.36, 0.62))
    else:
        area("sun", (-1.45, 1.2, 1.5), (head.x, head.y, head.z), 900, 0.9, (1.0, 0.82, 0.6))
    if xray:
        mid, fwd, upv, side = axes(rig, cl, cr)
        tree, bm = body_bvh(rig)
        xray_skin(rig, mid - upv * 0.025 + fwd * 0.01, r0=0.035, r1=0.058, amt=0.62)
        ducts(cl, cr, rad, fwd, upv, side, glow=0.6, flow=T)
        E.blob("cavity", mid - upv * 0.03 - fwd * 0.03, (0.026, 0.03, 0.04), mat("cavity", (0.10, 0.03, 0.03), 0.6), seed=1, lump=0.1, subdiv=3)
    if crust:
        mid, fwd, upv, side = axes(rig, cl, cr); tree, bm = body_bvh(rig)
        cm = E.crust_mat(1.0); b = cm.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.55, 0.40, 0.16, 1)
        b.inputs["Emission Color"].default_value = (1.0, 0.72, 0.28, 1); b.inputs["Emission Strength"].default_value = 2.0 if xray else 0.0
        for c, sg in ((cl, -1), (cr, 1)):
            q, n = on_skin(tree, c + side * sg * rad * 0.95 - upv * rad * 0.15 + fwd * rad * 0.4, 0.0010)
            E.blob("crust", q, (0.0018, 0.0015, 0.0016), cm, seed=4, lump=0.5, subdiv=3)
    return rig, cl, cr, rad, head

# ---------------------------------------------------------------- face close-ups
def axes(rig, cl, cr):
    mid = (cl + cr) / 2; hb = rig.matrix_world @ rig.pose.bones["head"].matrix
    up0 = hb.to_3x3().col[1].normalized(); side = (cl - cr).normalized()
    fwd = up0.cross(side).normalized()
    if (mid - hb.translation).dot(fwd) < 0: fwd = -fwd
    up = side.cross(fwd).normalized()
    if up.dot(up0) < 0: up = -up
    return mid, fwd, up, side

def on_skin(tree, p, off=0.0012):
    loc, nrm, idx, d = tree.find_nearest(p)
    return loc + nrm * off, nrm

def tube(name, pts, rad, m, taper=True):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = rad; cu.bevel_resolution = 4
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1); sp.points[i].radius = (0.55 + 0.45 * math.sin(math.pi * i / (len(pts) - 1))) if taper else 1.0
    o = bpy.data.objects.new(name, cu); link(o); o.data.materials.append(m); return o

def tears(rig, cl, cr, rad, fwd, up, side, tree, nose_drip=True):
    gm = E.newmat("tearwet2", (0.85, 0.70, 0.66), 0.0); _b = gm.node_tree.nodes["Principled BSDF"]   # clear wet streaks: glossy, see-through, never brown
    _b.inputs["Specular IOR Level"].default_value = 1.0; _b.inputs["Coat Weight"].default_value = 1.0; _b.inputs["Coat Roughness"].default_value = 0.01; _b.inputs["Alpha"].default_value = 0.16
    for c, sg in ((cl, 1), (cr, -1)):
        for start_off, length in ((0.35, 0.075), (-0.45, 0.055)):
            p = c - up * rad * 1.05 + side * sg * rad * start_off + fwd * rad * 0.9
            pts = []
            for k in range(22):
                q, n = on_skin(tree, p, 0.0004); pts.append(q)
                p = q - up * (length / 21) + side * sg * 0.0006 * math.sin(k * 0.7)
            to = tube("tear", pts, 0.0017, gm); to.data.bevel_resolution = 2
            E.blob("drop", pts[-1] - up * 0.002, (0.0028, 0.0028, 0.0036), gm, seed=3, lump=0.05, subdiv=3)
    if nose_drip:
        mid = (cl + cr) / 2
        q, n = on_skin(tree, mid - up * 0.072 + fwd * 0.045, 0.0)
        E.blob("nosedrip", q - up * 0.004 + fwd * 0.001, (0.0035, 0.0035, 0.006), gm, seed=6, lump=0.05, subdiv=3)

def xray_skin(rig, centre, r0=0.03, r1=0.05, amt=0.85):
    """skin turns see-through inside a circle around the nose (world-space mask)"""
    for o in rig.children_recursive:
        if o.type != 'MESH' or not o.name.endswith(".body"): continue
        for ms in o.material_slots:
            m = ms.material; t = m.node_tree
            out = [n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'][0]
            src = out.inputs["Surface"].links[0].from_socket
            geo = t.nodes.new("ShaderNodeNewGeometry"); vd = t.nodes.new("ShaderNodeVectorMath"); vd.operation = 'DISTANCE'
            vd.inputs[1].default_value = centre; t.links.new(geo.outputs["Position"], vd.inputs[0])
            mr = t.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = r0; mr.inputs[2].default_value = r1
            mr.inputs[3].default_value = amt; mr.inputs[4].default_value = 0.0
            t.links.new(vd.outputs["Value"], mr.inputs[0])
            tr = t.nodes.new("ShaderNodeBsdfTransparent"); mx = t.nodes.new("ShaderNodeMixShader")
            t.links.new(mr.outputs[0], mx.inputs[0]); t.links.new(src, mx.inputs[1]); t.links.new(tr.outputs[0], mx.inputs[2])
            t.links.new(mx.outputs[0], out.inputs["Surface"])

def ducts(cl, cr, rad, fwd, up, side, glow=6.0, flow=0.5, tree=None, depth=0.004):
    """tear drainage: punctum -> canaliculus -> lacrimal sac -> nasolacrimal duct -> under the nose"""
    em = mat("duct", (0.2, 0.5, 1.0), 0.3, **{"Emission Color": (0.15, 0.45, 1.0, 1), "Emission Strength": glow,
                                                "Transmission Weight": 0.6})
    dm = mat("ductflow", (0.6, 0.85, 1.0), 0.1, **{"Emission Color": (0.6, 0.85, 1.0, 1), "Emission Strength": glow * 2.0})
    paths = []
    for c, sg in ((cl, -1), (cr, 1)):          # sg points toward the nose (midline)
        corner = c + side * sg * rad * 0.62 - up * rad * 0.12 + fwd * rad * 0.30
        sac = corner + side * sg * 0.002 - fwd * 0.010 - up * 0.002
        bottom = sac - up * 0.030 - fwd * 0.004 - side * sg * 0.002
        exitp = bottom - up * 0.007 + fwd * 0.010
        upP = corner + up * 0.0035; loP = corner - up * 0.0035
        def under(p, dd):
            if tree is None: return p
            q, n, i, d = tree.find_nearest(p); return q - n * dd
        for a in (upP, loP):
            pts = [under(a.lerp(sac, k / 8), 0.0025 + 0.002 * k / 8) for k in range(9)]
            tube("canal", pts, 0.0014, em, taper=False)
        pts = [under(sac.lerp(bottom, k / 14), depth) for k in range(15)] + [under(bottom.lerp(exitp, k / 6), depth + 0.004 * k / 6) for k in range(1, 7)]
        for it in range(4):
            pts = [pts[0]] + [(pts[i - 1] + pts[i] * 2 + pts[i + 1]) / 4 for i in range(1, len(pts) - 1)] + [pts[-1]]
        sac = pts[0]
        tube("nld", pts, 0.0024, em, taper=False)
        E.blob("sac", sac, (0.003, 0.003, 0.005), em, seed=2, lump=0.1, subdiv=3)
        paths.append(pts)
        # droplets flowing down the duct
        for k in range(5):
            u = (k / 5 + flow) % 1.0; i = int(u * (len(pts) - 1)); p = pts[i]
            E.blob("flow", p, (0.0016, 0.0016, 0.0024), dm, seed=k, lump=0.05, subdiv=2)
    return paths

def face_scene(kind="day", name="man", T=0.5):
    vals = {}
    if kind == "day": vals = {"eyeBlinkLeft": 0.12 + 0.8 * max(0, 1 - abs(T - 0.8) * 12), "eyeBlinkRight": 0.12 + 0.8 * max(0, 1 - abs(T - 0.8) * 12), "mouthSmileLeft": 0.15, "mouthSmileRight": 0.15}
    if kind == "cry": vals = {"browInnerUp": 1.0, "mouthFrownLeft": 1.0, "mouthFrownRight": 1.0, "eyeSquintLeft": 0.7, "eyeSquintRight": 0.7, "mouthLowerDownLeft": 0.4, "mouthLowerDownRight": 0.4, "jawOpen": 0.12, "cheekSquintLeft": 0.5, "cheekSquintRight": 0.5,
                             "browDownLeft": 0.2, "browDownRight": 0.2, "mouthShrugLower": 0.5, "noseSneerLeft": 0.3, "noseSneerRight": 0.3}
    if kind in ("xray", "xsleep"): vals = {"eyeBlinkLeft": 1.0 if kind == "xsleep" else 0.0, "eyeBlinkRight": 1.0 if kind == "xsleep" else 0.0}
    rig = load(name, vals)
    cl, cr, rad, hb = eye_info(rig)
    mid, fwd, up, side = axes(rig, cl, cr)
    tree, bm = body_bvh(rig)
    cam_loc = mid + fwd * 0.62 + up * 0.01
    wall = mat("wall2", (0.50, 0.47, 0.43), 0.9)
    # background room behind the head
    back = mid - fwd * 1.6
    bpy.ops.mesh.primitive_plane_add(size=6, location=back); wp = bpy.context.active_object
    wp.rotation_euler = fwd.to_track_quat('Z', 'Y').to_euler(); wp.data.materials.append(wall)
    if kind == "day":
        # wall clock behind, hands sweep with T
        cpos = mid - fwd * 1.3 + side * 0.19 + up * 0.27
        bpy.ops.mesh.primitive_cylinder_add(radius=0.19, depth=0.04, location=cpos); ck = bpy.context.active_object
        ck.rotation_euler = fwd.to_track_quat('Z', 'Y').to_euler(); ck.data.materials.append(mat("clockrim", (0.08, 0.08, 0.08), 0.35))
        bpy.ops.mesh.primitive_cylinder_add(radius=0.175, depth=0.045, location=cpos + fwd * 0.002); cf = bpy.context.active_object
        cf.rotation_euler = ck.rotation_euler; cf.data.materials.append(mat("clockface", (0.92, 0.91, 0.88), 0.4))
        for L, w, ang in ((0.13, 0.010, 360 * T * 6), (0.09, 0.014, 360 * T * 0.5 + 40)):
            a = math.radians(ang); d = up * math.cos(a) + side * math.sin(a)
            hp = cpos + fwd * 0.03 + d * L / 2
            bpy.ops.mesh.primitive_cube_add(location=hp); h = bpy.context.active_object; h.scale = (w / 2, 0.002, L / 2)
            h.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); h.rotation_mode = 'QUATERNION'
            h.rotation_quaternion = Matrix((side.cross(d).normalized(), fwd, d)).transposed().to_quaternion()
            h.data.materials.append(mat("hand", (0.05, 0.05, 0.05), 0.4))
        for k in range(12):
            a = math.radians(30 * k); d = up * math.cos(a) + side * math.sin(a)
            E.blob("tick", cpos + fwd * 0.025 + d * 0.15, (0.009, 0.009, 0.009), mat("tickm", (0.1, 0.1, 0.1), 0.5), seed=k, lump=0.0, subdiv=2)
        area("key", tuple(mid + side * 0.9 + fwd * 0.6 + up * 0.4), tuple(mid), 55, 0.8, (1.0, 0.85, 0.7))
        area("fill", tuple(mid - side * 0.9 + fwd * 0.7), tuple(mid), 25, 1.2, (0.75, 0.82, 1.0))
        area("bg", tuple(back + fwd * 0.8 + up * 0.8), tuple(back), 80, 2.0, (1.0, 0.92, 0.82))
        area("clocklight", tuple(cpos + fwd * 0.6 + up * 0.2), tuple(cpos), 25, 0.4, (1.0, 0.95, 0.9))
    else:
        area("key", tuple(mid + side * 0.8 + fwd * 0.6 + up * 0.5), tuple(mid), 70 if kind == "cry" else 40, 0.7, (0.75, 0.82, 1.0) if kind != "cry" else (1.0, 0.88, 0.78))
        area("fill", tuple(mid - side * 0.9 + fwd * 0.7), tuple(mid), 10, 1.2, (0.5, 0.6, 0.9))
        area("rim", tuple(mid - fwd * 0.6 + up * 0.5 - side * 0.4), tuple(mid), 40, 0.6, (0.8, 0.85, 1.0))
    if kind == "cry": tears(rig, cl, cr, rad, fwd, up, side, tree)
    if kind in ("xray", "xsleep"):
        xray_skin(rig, mid - up * 0.016 + fwd * 0.01, r0=0.024, r1=0.042, amt=0.80)
        ducts(cl, cr, rad, fwd, up, side, glow=1.8, flow=T, tree=tree)
        dk = mat("cavity", (0.06, 0.02, 0.025), 0.6)
        E.blob("cavity", mid - up * 0.035 - fwd * 0.050, (0.040, 0.030, 0.065), dk, seed=1, lump=0.1, subdiv=3)
        if kind == "xsleep":
            cm = E.crust_mat(1.0)
            cm.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.75, 0.3, 1)
            cm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.5
            for c, sg in ((cl, -1), (cr, 1)):
                q, n = on_skin(tree, c + side * sg * rad * 1.1 + fwd * rad * 0.6, 0.0015)
                E.blob("crust", q, (0.0035, 0.003, 0.0035), cm, seed=4, lump=0.45, subdiv=3)
    return rig, mid, fwd, up, side, cam_loc


# ---------------------------------------------------------------- morning eye rub (Levi 22.12)
def wake_scene(T=0.5, name="woman"):
    """the same woman in the morning light, eyes opening (T 0 closed -> 1 open), a sleepy squint; no arm"""
    bedroom(False)
    o = max(0.0, min(1.0, T))
    rig = load(name, {"eyeBlinkRight": 1.0 - 0.85 * o, "eyeBlinkLeft": 1.0 - 0.80 * o, "eyeSquintLeft": 0.35 * o, "eyeSquintRight": 0.35 * o,
                      "browInnerUp": 0.25 * o, "jawOpen": 0.04, "cheekSquintRight": 0.2 * o})
    rig.location = (0.35, 0.65, 0.0); rig.rotation_euler = (0, 0, math.radians(-15))
    darken(rig, (0.84, 0.76, 0.72))
    hd = rig.pose.bones["head"]; hd.rotation_mode = 'XYZ'; hd.rotation_euler = (math.radians(4 - 4 * o), math.radians(-6), math.radians(3))
    bpy.context.scene.frame_set(50); bpy.context.view_layer.update()
    cl, cr, rad, hb = eye_info(rig)
    mid, fwd, up, side = axes(rig, cl, cr)
    area("window", tuple(mid + side * 1.4 + fwd * 0.6 + up * 0.5), tuple(mid), 260, 0.9, (1.0, 0.86, 0.68))
    area("fill", tuple(mid - side * 1.0 + fwd * 0.9), tuple(mid), 18, 1.5, (0.7, 0.78, 1.0))
    area("rim", tuple(mid - fwd * 0.8 + up * 0.6 - side * 0.5), tuple(mid), 60, 0.6, (1.0, 0.9, 0.8))
    return rig, mid, fwd, up, side, cr

def rub_scene(T=0.5, name="woman"):
    """waking man rubs the inner corner of his right eye with the knuckle of a loose fist; T drives a small circle"""
    import hacts
    bedroom(False)
    rig = load(name, {"eyeBlinkRight": 0.9, "eyeBlinkLeft": 0.55, "eyeSquintLeft": 0.4, "browDownRight": 0.4,
                      "browInnerUp": 0.3, "jawOpen": 0.10, "mouthPressRight": 0.2, "cheekSquintRight": 0.5})
    rig.location = (0.35, 0.65, 0.0); rig.rotation_euler = (0, 0, math.radians(-15))
    darken(rig, (0.84, 0.76, 0.72))      # match the macro eye's skin tone (same woman in every shot)
    a = 2 * math.pi * T
    hd = rig.pose.bones["head"]; hd.rotation_mode = 'XYZ'; hd.rotation_euler = (math.radians(6), math.radians(-8), math.radians(4))
    bpy.context.scene.frame_set(50); bpy.context.view_layer.update()
    cl, cr, rad, hb = eye_info(rig)
    mid, fwd, up, side = axes(rig, cl, cr)
    inv = rig.matrix_world.inverted()
    # the knuckle goes ON the right eye (inner half), a small circle, never on the nose
    tonose = (cl - cr).normalized()
    contact = cr - tonose * rad * 1.05 - up * rad * 0.40 + (up * math.sin(a) + tonose * math.cos(a)) * rad * 0.30   # the fist reaches toward the nose, so aim it outward: knuckles land on the lid
    out = 0.035                      # start in front of the face, then walk in until the knuckles just touch
    hand_w = lambda o: contact + fwd * o
    eo, ho = hacts.aim_arm(rig, "r", (-0.15, -0.25, float(os.environ.get("RUBELZ", "1.27"))), tuple(inv @ hand_w(out)), 1, 2, 100, 101, tag="rub")
    con = rig.pose.bones["hand_r"].constraints.new('DAMPED_TRACK'); con.target = ho; con.track_axis = 'TRACK_Y'; con.influence = 0.8
    hacts.fingers(rig, "r", "grip", 1, 2, 100, 101)
    body = part(rig, ".body"); vg = {g.index: g.name for g in body.vertex_groups}
    def groups(v):
        return [(vg[g.group], g.weight) for g in v.groups if g.weight > 0.3]
    hand_ix = [v.index for v in body.data.vertices if any(("hand_r" in n or n.endswith("_r") and any(f in n for f in ("index", "middle", "ring", "pinky", "thumb"))) for n, w in groups(v))]
    head_ix = [v.index for v in body.data.vertices if any(n in ("head",) for n, w in groups(v))]
    from mathutils import kdtree
    off = [m for m in body.modifiers if m.type != 'ARMATURE' and m.show_viewport]
    for m in off: m.show_viewport = False
    for it in range(10):
        ho.location = inv @ hand_w(out); bpy.context.scene.frame_set(50); bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); me = ev.to_mesh(); mw = body.matrix_world
        kd = kdtree.KDTree(len(head_ix))
        for i, ix in enumerate(head_ix): kd.insert(mw @ me.vertices[ix].co, i)
        kd.balance()
        pen = 1.0; near = 1.0
        for ix in hand_ix[::3]:
            h = mw @ me.vertices[ix].co; co, j, dist = kd.find(h)
            if dist > 0.05: continue
            n = (mw.to_3x3() @ me.vertices[head_ix[j]].normal).normalized()
            sd = (h - co).dot(n); pen = min(pen, sd); near = min(near, dist)
        ev.to_mesh_clear()
        if pen < 0.002: out += 0.006           # knuckles inside the face: back off
        elif near > 0.010: out -= 0.005        # not touching yet: move in
        else: break
    for m in off: m.show_viewport = True
    print("RUB contact out=%.3f pen=%.4f near=%.4f iters=%d cr_local=%s" % (out, pen, near, it, tuple(round(c, 3) for c in inv @ cr)))
    area("window", tuple(mid + side * 1.4 + fwd * 0.6 + up * 0.5), tuple(mid), 260, 0.9, (1.0, 0.86, 0.68))
    area("fill", tuple(mid - side * 1.0 + fwd * 0.9), tuple(mid), 18, 1.5, (0.7, 0.78, 1.0))
    area("rim", tuple(mid - fwd * 0.8 + up * 0.6 - side * 0.5), tuple(mid), 60, 0.6, (1.0, 0.9, 0.8))
    return rig, mid, fwd, up, side
