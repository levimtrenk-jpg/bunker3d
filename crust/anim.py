# Animated action shots for the eye-crust video: ONE scene per shot, real keyframed motion, rendered frame by frame
# (no per-frame rebuild, so hair and skin never flicker). SHOT=<id> F0 F1 (30 fps frames) RES SMP OUT=<pattern %03d>
import bpy, os, sys, math
from mathutils import Vector
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); sys.path.insert(0, os.path.join(here, "..", "humans"))
import eyemacro as E, humanscene as HS, hacts, hface
SHOT = os.environ.get("SHOT", "alarm"); RES = int(os.environ.get("RES", "40")); SMP = int(os.environ.get("SMP", "16"))
OUT = os.environ.get("OUT", "/tmp/anim_%03d.png"); F0 = int(os.environ.get("F0", "1")); F1 = int(os.environ.get("F1", "48"))
ONLY = [int(x) for x in os.environ.get("ONLY", "").split(",") if x]

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = SMP; sc.cycles.use_denoising = True
    sc.render.resolution_x = 1080; sc.render.resolution_y = 1920; sc.render.resolution_percentage = RES; sc.render.fps = 30
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.cycles.max_bounces = 8; sc.cycles.transparent_max_bounces = 16; sc.cycles.seed = 7
    if os.environ.get("FAST"):
        sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 3; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.06
        sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get("THREADS", "1"))
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.018, 0.016, 1)
    return sc

def kf(obj, path, frame, value, index=-1):
    setattr(obj, path, value) if index < 0 else getattr(obj, path).__setitem__(index, value)
    obj.keyframe_insert(path, frame=frame, index=index)

def smooth_keys(obj):
    ad = obj.animation_data
    if not ad or not ad.action: return
    for fc in getattr(ad.action, "fcurves", []):
        for k in fc.keyframe_points: k.interpolation = 'BEZIER'

def alarm_clock(loc, yaw=0.0):
    """a classic twin-bell alarm clock: red body, two bells, hammer, white face with hands"""
    red = HS.mat("clockred", (0.55, 0.06, 0.05), 0.35); metal = HS.mat("chrome", (0.8, 0.8, 0.82), 0.15, **{"Metallic": 1.0})
    face = HS.mat("clockface2", (0.93, 0.92, 0.88), 0.5); blk = HS.mat("hands", (0.03, 0.03, 0.03), 0.4)
    root = bpy.data.objects.new("clock", None); HS.link(root); root.location = loc; root.rotation_euler = (0, 0, yaw)
    def add(o, m):
        o.data.materials.append(m); o.parent = root
        for p in o.data.polygons: p.use_smooth = True
        return o
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.055, depth=0.035, location=(0, 0, 0.075), rotation=(math.pi / 2, 0, 0))
    body = add(bpy.context.active_object, red); bv = body.modifiers.new("b", 'BEVEL'); bv.width = 0.008; bv.segments = 4
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.047, depth=0.004, location=(0, -0.0185, 0.075), rotation=(math.pi / 2, 0, 0)); add(bpy.context.active_object, face)
    for i in range(12):
        a = i / 12 * 2 * math.pi
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0.040 * math.sin(a), -0.021, 0.075 + 0.040 * math.cos(a)), rotation=(0, -a, 0))
        t = bpy.context.active_object; t.scale = (0.0015, 0.001, 0.006 if i % 3 == 0 else 0.0035); add(t, blk)
    for nm, L, ang in (("hh", 0.022, 40), ("mh", 0.034, 170)):
        a = math.radians(ang)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(L / 2 * math.sin(a), -0.0225, 0.075 + L / 2 * math.cos(a)), rotation=(0, -a, 0))
        t = bpy.context.active_object; t.scale = (0.0025, 0.001, L); add(t, blk)
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.028, location=(0.030 * sx, 0, 0.128))
        b = bpy.context.active_object; b.scale = (1, 1, 0.6); b.rotation_euler = (0, math.radians(-25 * sx), 0); add(b, metal)
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.004, depth=0.03, location=(0.040 * sx, 0, 0.022), rotation=(0, math.radians(20 * sx), 0)); add(bpy.context.active_object, metal)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.0025, depth=0.05, location=(0, 0.004, 0.130)); ham = add(bpy.context.active_object, metal)
    return root, ham

def shot_alarm():
    """morning: she sleeps, the alarm rings and shakes on the bedside table, she reaches out and slaps it, then her eyes crack open"""
    eyes = {"eyeBlinkLeft": 1.0, "eyeBlinkRight": 1.0, "mouthClose": 0.15}
    rig, cl, cr, rad, head = HS.sleeper(night=False, T=0.5, name="woman", eyes=eyes)
    HS.darken(rig, (0.84, 0.76, 0.72))
    hface.ensure_targets(rig)
    mid, fwd, up, side = HS.axes(rig, cl, cr)
    # bedside table right next to her head (her left side), clock on it
    for o in bpy.data.objects:
        if o.name in ("nightstand",): o.location = (0.98 + 0.22, head.y - 0.05, 0.28)
        if o.name.startswith("Cone"): o.location = (1.25, head.y + 0.12, 0.85)
    ck, ham = alarm_clock((0.92, head.y - 0.10, 0.56), yaw=math.radians(-35))
    # ringing: the clock buzzes on the table (fast small shakes), the hammer flicks between the bells, until her hand lands
    for f in range(F0 - 2, 21):
        s = 1 if f % 2 else -1
        kf(ck, "rotation_euler", f, math.radians(3.0 * s), 1); kf(ck, "location", f, ck.location.x + 0.0025 * s, 0)
        kf(ham, "rotation_euler", f, math.radians(25 * s), 1)
    for f in (22, 60):
        kf(ck, "rotation_euler", f, 0.0, 1); kf(ck, "location", f, 0.92, 0); kf(ham, "rotation_euler", f, 0.0, 1)
    # her face: annoyed squeeze while it rings, then relief, then eyes crack open
    hface.key(rig, 1, {"browDownLeft": 0.0, "browDownRight": 0.0, "eyeSquintLeft": 0.0, "eyeSquintRight": 0.0, "mouthFrownLeft": 0.0, "mouthFrownRight": 0.0, "noseSneerLeft": 0.0, "noseSneerRight": 0.0})
    hface.key(rig, 8, {"browDownLeft": 0.8, "browDownRight": 0.8, "eyeSquintLeft": 0.7, "eyeSquintRight": 0.7, "mouthFrownLeft": 0.5, "mouthFrownRight": 0.5, "noseSneerLeft": 0.4, "noseSneerRight": 0.4})
    hface.key(rig, 20, {"browDownLeft": 0.8, "browDownRight": 0.8, "eyeSquintLeft": 0.7, "eyeSquintRight": 0.7, "mouthFrownLeft": 0.5, "mouthFrownRight": 0.5, "noseSneerLeft": 0.4, "noseSneerRight": 0.4})
    hface.key(rig, 30, {"browDownLeft": 0.1, "browDownRight": 0.1, "eyeSquintLeft": 0.3, "eyeSquintRight": 0.3, "mouthFrownLeft": 0.0, "mouthFrownRight": 0.0, "noseSneerLeft": 0.0, "noseSneerRight": 0.0})
    hface.key(rig, 1, {"eyeBlinkLeft": 1.0, "eyeBlinkRight": 1.0}); hface.key(rig, 32, {"eyeBlinkLeft": 1.0, "eyeBlinkRight": 1.0})
    hface.key(rig, 42, {"eyeBlinkLeft": 0.45, "eyeBlinkRight": 0.55})
    # left arm: out from under the duvet, over the clock, slap down on it, stay, then slide back
    inv = rig.matrix_world.inverted()
    top = Vector((0.92, head.y - 0.10, 0.56 + 0.16))
    eo, ho = hacts.aim_arm(rig, "l", tuple(inv @ Vector((0.55, head.y - 0.32, 0.72))), tuple(inv @ (top + Vector((0, 0, 0.10)))), 4, 13, 34, 46, tag="slap")
    for f, p in ((4, top + Vector((-0.20, -0.10, 0.12))), (13, top + Vector((0, 0, 0.10))), (17, top + Vector((0, 0, 0.005))), (34, top + Vector((0, 0, 0.005)))):
        ho.location = inv @ p; ho.keyframe_insert("location", frame=f)
    hacts.fingers(rig, "l", "open", 6, 14, 34, 46)
    print("ALARM head", tuple(round(c,3) for c in head), "mid", tuple(round(c,3) for c in mid), "fwd", tuple(round(c,2) for c in fwd), "side", tuple(round(c,2) for c in side), "top", tuple(round(c,3) for c in top))
    camp = Vector((1.55, head.y - 0.30, 1.02)); aim = Vector((0.30, head.y - 0.02, 0.70))   # beyond the bedside table: the ringing clock in front, her face behind it
    if os.environ.get("WIDE"): camp = mid + Vector((0.3, -2.2, 1.6)); aim = mid
    cam = HS.camera(tuple(camp), tuple(aim), lens=38, fstop=5.6)
    kf(cam, "location", 1, cam.location.copy())
    kf(cam, "location", 48, cam.location + Vector((-0.03, 0.05, -0.03)))
    return rig

def rekey_influence(rig, names, keys):
    """re-key constraint influence (aim_arm keyed 1,2,100,101 full on): overwrite those frames too"""
    keys = sorted(dict([(1, 0.0), (2, 0.0), (100, 0.0), (101, 0.0)] + list(keys)).items())
    for pb in rig.pose.bones:
        for c in pb.constraints:
            if any(c.name.startswith(n) for n in names) or (pb.name == "hand_r" and c.type == 'DAMPED_TRACK' and "rub" in names):
                sc_ = 0.8 if (pb.name == "hand_r" and c.type == 'DAMPED_TRACK' and not c.name.startswith("rub")) else 1.0
                for f, v in keys:
                    c.influence = v * sc_; rig.keyframe_insert('pose.bones["%s"].constraints["%s"].influence' % (pb.name, c.name), frame=f)

def shot_yawn():
    """morning by the bed: she stretches both arms up over her head and yawns wide, eyes squeezed, then lowers her arms and blinks awake"""
    rig, mid, fwd, up, side, cr = HS.wake_scene(0.0)
    hface.ensure_targets(rig)
    inv = rig.matrix_world.inverted()
    Z = {"jawOpen": 0.04, "mouthFunnel": 0.0, "eyeSquintLeft": 0.0, "eyeSquintRight": 0.0, "browInnerUp": 0.0, "noseSneerLeft": 0.0, "noseSneerRight": 0.0, "eyeBlinkLeft": 1.0, "eyeBlinkRight": 1.0, "cheekSquintLeft": 0.0, "cheekSquintRight": 0.0}
    Y = {"jawOpen": 0.62, "mouthFunnel": 0.25, "eyeSquintLeft": 0.8, "eyeSquintRight": 0.8, "browInnerUp": 0.7, "noseSneerLeft": 0.35, "noseSneerRight": 0.35, "eyeBlinkLeft": 1.0, "eyeBlinkRight": 1.0, "cheekSquintLeft": 0.6, "cheekSquintRight": 0.6}
    A = dict(Z, eyeBlinkLeft=0.2, eyeBlinkRight=0.25, eyeSquintLeft=0.35, eyeSquintRight=0.35, browInnerUp=0.2)
    hface.key(rig, 1, Z); hface.key(rig, 8, Z); hface.key(rig, 18, Y); hface.key(rig, 30, Y); hface.key(rig, 40, dict(Z, eyeBlinkLeft=0.9, eyeBlinkRight=0.9)); hface.key(rig, 46, A)
    hd = rig.pose.bones["head"]; base = hd.rotation_euler.copy()
    for f, dx in ((1, 0), (8, 0), (18, -12), (30, -12), (42, 0)):
        hd.rotation_euler = (base.x + math.radians(dx), base.y, base.z); hd.keyframe_insert("rotation_euler", frame=f)
    hh = 1.75
    for s_, x in (("l", 0.20), ("r", -0.20)):
        eo, ho = hacts.aim_arm(rig, s_, (x * 1.4, -0.02, 1.72), (x * 0.55, -0.05, 2.05), 6, 17, 30, 42, tag="stretch")
        hacts.fingers(rig, s_, "open", 8, 17, 30, 42)
    cam = HS.camera(tuple(mid + fwd * 1.30 + side * 0.30 + up * 0.05), tuple(mid - up * 0.02), lens=42, fstop=2.8)   # wide enough for the arms over her head
    kf(cam, "location", 1, cam.location.copy()); kf(cam, "location", 48, cam.location - fwd * 0.08)
    return rig

def shot_rub():
    """her right fist comes up, rubs the right eye in small circles (knuckles on the closed lid), then drops and the eye blinks open"""
    rig, mid, fwd, up, side = HS.rub_scene(0.0)
    hface.ensure_targets(rig)
    cl, cr, rad, hb = HS.eye_info(rig); tonose = (cl - cr).normalized(); inv = rig.matrix_world.inverted()
    ho = bpy.data.objects[[o.name for o in bpy.data.objects if o.name.endswith("_rub_hand_r")][0]]
    c0 = rig.matrix_world @ ho.location - tonose * rad * 0.30          # circle centre (rub_scene placed the hand at angle 0)
    rest = c0 + fwd * 0.16 - up * 0.22 - tonose * 0.10
    ho.location = inv @ rest; ho.keyframe_insert("location", frame=1)
    for f in range(9, 39, 2):
        a = 2 * math.pi * (f - 9) / 15.0
        p = c0 + (up * math.sin(a) + tonose * math.cos(a)) * rad * 0.45
        ho.location = inv @ p; ho.keyframe_insert("location", frame=f)
    ho.location = inv @ rest; ho.keyframe_insert("location", frame=47)
    rekey_influence(rig, ["rub"], [(1, 0.0), (9, 1.0), (38, 1.0), (47, 0.0)])
    F = {"eyeBlinkRight": 0.9, "browDownRight": 0.4, "cheekSquintRight": 0.5, "eyeSquintLeft": 0.4}
    hface.key(rig, 38, F); hface.key(rig, 44, {"eyeBlinkRight": 1.0, "browDownRight": 0.2}); hface.key(rig, 48, {"eyeBlinkRight": 0.25, "browDownRight": 0.0, "cheekSquintRight": 0.1})
    _u = 0.5
    HS.camera(tuple(mid + fwd * 0.53 + side * 0.25 - up * 0.035), tuple(mid - up * 0.05 - side * 0.03), lens=75, fstop=5.0)
    return rig

def shot_openeye():
    """close on her right eye (nose and cheek in frame): the lids peel open, the dried crust in the inner corner cracks and bits fall down the cheek"""
    rig, mid, fwd, up, side, cr = HS.wake_scene(0.0)
    hface.ensure_targets(rig)
    cl, cr, rad, hb = HS.eye_info(rig); tn = (mid - cr).normalized()
    _ep = [v for v in HS.eval_pts(HS.part(rig, ".high-poly")) if (v - cr).length < 0.02]; er = max((v - cr).dot(tn) for v in _ep)
    hface.key(rig, 1, {"eyeBlinkRight": 1.0, "eyeBlinkLeft": 1.0, "eyeSquintRight": 0.0, "browInnerUp": 0.0})
    hface.key(rig, 8, {"eyeBlinkRight": 1.0, "eyeBlinkLeft": 1.0})
    hface.key(rig, 14, {"eyeBlinkRight": 0.75, "eyeBlinkLeft": 0.7, "eyeSquintRight": 0.4})     # sticky: opens a little...
    hface.key(rig, 17, {"eyeBlinkRight": 0.80, "eyeBlinkLeft": 0.75})                          # ...catches...
    hface.key(rig, 26, {"eyeBlinkRight": 0.12, "eyeBlinkLeft": 0.10, "eyeSquintRight": 0.25, "browInnerUp": 0.35})   # ...then pops open
    bpy.context.view_layer.update(); dg_ = bpy.context.evaluated_depsgraph_get()
    def onskin(p, lift=0.0004):
        o = p + fwd * 0.25
        for _ in range(6):
            hit, loc, nrm, idx, ob, mw = bpy.context.scene.ray_cast(dg_, o, -fwd)
            if not hit: return p
            if ob.name.endswith(".body"): return loc + fwd * lift
            o = loc - fwd * 0.0002
        return p
    cm = E.crust_mat(1.0)
    corner = onskin(cr + tn * er * 0.88 - up * er * 0.06, 0.0003)       # wedged right in the inner corner of the eye (Levi 13:37)
    E.crust_cluster(corner, 0.0036, cm, 3)
    import random as _r0
    r0 = _r0.Random(3)
    for k in range(6):     # small crumbs stuck along the lower lash line, thicker toward the corner
        q = onskin(cr + tn * er * (0.78 - 0.13 * k) - up * er * (0.30 + 0.02 * k), 0.0003)
        sz = 0.00055 * (1.0 - 0.1 * k) * r0.uniform(0.8, 1.2); E.blob("crumb%d" % k, tuple(q), (sz, sz * 0.8, sz * 0.7), cm, seed=60 + k, lump=0.6, subdiv=2)
    import random as _r
    rr = _r.Random(8)
    for k in range(7):     # bits that break off when the lids unstick, then fall down the cheek
        sz = rr.uniform(0.00045, 0.0009); p0 = corner + tn * rr.uniform(-0.002, 0.001) - up * rr.uniform(0.0, 0.0015) + fwd * 0.0008
        o = E.blob("bit%d" % k, tuple(p0), (sz, sz * 0.8, sz * 0.9), cm, seed=40 + k, lump=0.6, subdiv=2)
        f0 = 17 + rr.randint(0, 6)
        for f in (1, f0):
            o.location = p0; o.keyframe_insert("location", frame=f)
        for f in range(f0 + 2, 49, 2):
            t = (f - f0) / 30.0
            o.location = p0 - up * (4.9 * t * t) * 0.5 + fwd * (0.02 * t) - tn * (0.01 * t * rr.uniform(0.3, 1.0))
            o.keyframe_insert("location", frame=f)
            o.rotation_euler = (3 * t, 2 * t, 0); o.keyframe_insert("rotation_euler", frame=f)
    foc = cr + tn * er * 0.5 - up * er * 0.6
    cam = HS.camera(tuple(foc + fwd * 0.26 - tn * 0.10 + up * 0.005), tuple(foc + tn * 0.004), lens=85, fstop=16)   # deep focus: eye, crust and nose all sharp
    kf(cam, "location", 1, cam.location.copy()); kf(cam, "location", 60, cam.location - fwd * 0.03)
    return rig

def _face(rig):
    cl, cr, rad, hb = HS.eye_info(rig); mid, fwd, up, side = HS.axes(rig, cl, cr); tn = (mid - cr).normalized()
    _ep = [v for v in HS.eval_pts(HS.part(rig, ".high-poly")) if (v - cr).length < 0.02]; er = max((v - cr).dot(tn) for v in _ep)
    bpy.context.view_layer.update(); dg_ = bpy.context.evaluated_depsgraph_get()
    def onskin(p, lift=0.0004):
        o = p + fwd * 0.25
        for _ in range(6):
            hit, loc, nrm, idx, ob, mw = bpy.context.scene.ray_cast(dg_, o, -fwd)
            if not hit: return p, fwd
            if ob.name.endswith(".body"): return loc + fwd * lift, (nrm if nrm.dot(fwd) > 0 else -nrm)
            o = loc - fwd * 0.0002
        return p, fwd
    return cl, cr, mid, fwd, up, side, tn, er, onskin

def shot_drycheek():
    """'you'd think it's dried tears' (Levi 23.12 13:37): a big tear wells up on her lower lid, runs down the cheek toward the ear
    leaving a wet trail, then the trail dries within about a second and leaves a faint salty line. No steam."""
    rig, mid, fwd, up, side, cr = HS.wake_scene(1.0)
    hface.ensure_targets(rig)
    cl, cr, mid, fwd, up, side, tn, er, onskin = _face(rig)
    pts = []; nrm = []
    for k in range(48):         # the path: from under the lower lid, down the cheek and out toward the ear
        u = k / 47
        p, n = onskin(cr + tn * er * 0.30 - up * er * (0.80 + 1.9 * u ** 0.9) - tn * er * (1.7 * u ** 1.3) + up * er * 0.05 * math.sin(u * 7), 0.0002)
        pts.append(p); nrm.append(n)
    tm = E.newmat("tearwet", (0.70, 0.46, 0.40), 0.0); bw = tm.node_tree.nodes["Principled BSDF"]
    bw.inputs["Specular IOR Level"].default_value = 1.0; bw.inputs["Coat Weight"].default_value = 1.0; bw.inputs["Coat Roughness"].default_value = 0.01
    tm.blend_method = 'BLEND' if hasattr(tm, "blend_method") else None
    al = bw.inputs["Alpha"]
    for f, v in ((1, 0.24), (52, 0.24), (66, 0.10), (78, 0.0)): al.default_value = v; al.keyframe_insert("default_value", frame=f)   # the wet trail dries
    cu = bpy.data.curves.new("trail", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.00070; cu.bevel_resolution = 4
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for k, p in enumerate(pts): sp.points[k].co = (*p, 1); sp.points[k].radius = 0.6 + 0.5 * (k / 47)
    tr = bpy.data.objects.new("trail", cu); HS.link(tr); tr.data.materials.append(tm)
    for f, v in ((1, 0.0), (8, 0.0), (50, 1.0)): cu.bevel_factor_end = v; cu.keyframe_insert("bevel_factor_end", frame=f)   # the trail grows behind the drop
    salt = E.newmat("saltline", (0.93, 0.90, 0.84), 0.9); bs_ = salt.node_tree.nodes["Principled BSDF"]
    for f, v in ((1, 0.0), (60, 0.0), (84, 0.28)): bs_.inputs["Alpha"].default_value = v; bs_.inputs["Alpha"].keyframe_insert("default_value", frame=f)
    cu2 = cu.copy(); cu2.bevel_depth = 0.00026; cu2.animation_data_clear(); cu2.bevel_factor_end = 1.0; cu2.materials.clear()
    sl = bpy.data.objects.new("saltline", cu2); HS.link(sl); sl.data.materials.append(salt)
    gm = E.glass_mat("drop3", 1.33, 0.0)
    dr = E.blob("tdrop", tuple(pts[0]), (0.0046, 0.0046, 0.0024), gm, seed=3, lump=0.04, subdiv=4)   # big enough to read on a phone
    def dkey(f, k, sc):
        p = pts[k]; n = nrm[k]; dr.location = p + n * 0.0009 * sc; dr.rotation_euler = n.to_track_quat('Z', 'Y').to_euler()
        dr.scale = (sc, sc * (1.0 + 0.25 * (k > 0)), sc); dr.keyframe_insert("location", frame=f); dr.keyframe_insert("rotation_euler", frame=f); dr.keyframe_insert("scale", frame=f)
    dkey(1, 0, 0.35); dkey(6, 0, 1.0)                                   # wells up on the lid
    for f in range(9, 51, 2):
        u = (f - 9) / 41.0; dkey(f, min(47, int(round(47 * (u * u * (3 - 2 * u))))), 1.0 - 0.30 * u)   # runs down, losing water into the trail
    dkey(58, 47, 0.60); dkey(70, 47, 0.15); dkey(76, 47, 0.001)          # and dries up
    foc0 = cr - up * er * 1.4 - tn * er * 0.6; foc1 = cr - up * er * 1.6 - tn * er * 0.8
    HS.area("sun", tuple(foc0 + fwd * 0.6 - tn * 0.5 + up * 0.5), tuple(foc0), 55, 0.5, (1.0, 0.82, 0.55))
    HS.area("tearspec", tuple(foc0 + fwd * 0.5 - tn * 0.15 + up * 0.25), tuple(foc0), 6, 0.06, (1.0, 0.97, 0.92))
    cam = HS.camera(tuple(foc0 + fwd * 0.22 - tn * 0.06), tuple(foc0 + tn * 0.004), lens=85, fstop=16)
    print("DRY cam", tuple(round(c, 3) for c in cam.location), "fwd", tuple(round(c, 2) for c in fwd), "foc0", tuple(round(c, 3) for c in foc0))
    kf(cam, "location", 1, cam.location.copy()); kf(cam, "location", 60, cam.location + (foc1 - foc0)); kf(cam, "location", 99, cam.location + (foc1 - foc0) - fwd * 0.01)
    if os.environ.get("TRACK"):        # where the drop is on screen, per frame (for the label and the X)
        import json
        from bpy_extras.object_utils import world_to_camera_view
        trk = {}
        for f in range(1, 100):
            bpy.context.scene.frame_set(f); v = world_to_camera_view(bpy.context.scene, cam, dr.matrix_world.translation if f < 76 else Vector(pts[-1]))
            trk[f] = (round(v.x * 1080), round((1 - v.y) * 1920))
        json.dump(trk, open(os.environ["TRACK"], "w"))
    return rig

def shot_glance():
    """'the weird part': close on her open eyes, they glance to one side and come back"""
    rig, mid, fwd, up, side, cr = HS.wake_scene(1.0)
    hface.ensure_targets(rig)
    cl, cr, mid, fwd, up, side, tn, er, onskin = _face(rig)
    Z = {"browInnerUp": 0.0, "mouthFunnel": 0.0}
    G = {"browInnerUp": 0.8, "mouthFunnel": 0.25}
    hface.key(rig, 1, Z); hface.key(rig, 12, Z); hface.key(rig, 18, G); hface.key(rig, 54, G)
    # "the weird part": her eyes go wide, brows shoot up, a quick double blink (the eyeball mesh has no look keys)
    hface.key(rig, 12, {"eyeWideRight": 0.0, "eyeWideLeft": 0.0, "browOuterUpRight": 0.0, "browOuterUpLeft": 0.0})
    hface.key(rig, 18, {"eyeWideRight": 0.9, "eyeWideLeft": 0.9, "browOuterUpRight": 0.8, "browOuterUpLeft": 0.8})
    hface.key(rig, 40, {"eyeWideRight": 0.7, "eyeWideLeft": 0.7, "browOuterUpRight": 0.6, "browOuterUpLeft": 0.6})
    hface.key(rig, 44, {"eyeBlinkRight": 0.0, "eyeBlinkLeft": 0.0}); hface.key(rig, 47, {"eyeBlinkRight": 1.0, "eyeBlinkLeft": 1.0}); hface.key(rig, 51, {"eyeBlinkRight": 0.0, "eyeBlinkLeft": 0.0})
    foc = cr + tn * er * 0.2
    cam = HS.camera(tuple(foc + fwd * 0.24 - tn * 0.05), tuple(foc), lens=85, fstop=16)
    kf(cam, "location", 1, cam.location.copy()); kf(cam, "location", 54, cam.location - fwd * 0.025)
    return rig

from mathutils import Quaternion, Matrix
def _rot(rig, bone, axis, keys):
    """keys [(frame, deg)] of an extra rotation about a bone-local axis, on top of the pose"""
    pb = rig.pose.bones[bone]; pb.rotation_mode = 'QUATERNION'; base = pb.rotation_quaternion.copy(); ax = Vector(axis)
    for f, d in keys:
        pb.rotation_quaternion = base @ Quaternion(ax, math.radians(d)); pb.keyframe_insert("rotation_quaternion", frame=f)

def _blinks(rig, frames, base=0.12, keys=("eyeBlinkLeft", "eyeBlinkRight"), extra=None):
    for f in frames:
        hface.key(rig, f - 3, {k: base for k in keys}); hface.key(rig, f, {k: 0.96 for k in keys}); hface.key(rig, f + 3, {k: base for k in keys})

def wall_clock(cpos, fwd, up, side, R=0.16):
    """a round wall clock facing +fwd; returns the two hand hubs (minute, hour)"""
    rim = HS.mat("clockrim", (0.08, 0.08, 0.08), 0.35); face = HS.mat("clockface", (0.93, 0.92, 0.89), 0.45); blk = HS.mat("hand", (0.04, 0.04, 0.04), 0.4)
    q = fwd.to_track_quat('Z', 'Y').to_euler()
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=R, depth=0.035, location=tuple(cpos)); o = bpy.context.active_object; o.rotation_euler = q; o.data.materials.append(rim)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=R * 0.92, depth=0.04, location=tuple(cpos + fwd * 0.002)); o = bpy.context.active_object; o.rotation_euler = q; o.data.materials.append(face)
    for k in range(12):
        a_ = math.radians(30 * k); d = up * math.cos(a_) + side * math.sin(a_)
        bpy.ops.mesh.primitive_cube_add(size=1, location=tuple(cpos + fwd * 0.022 + d * R * 0.80)); t = bpy.context.active_object
        t.rotation_mode = 'QUATERNION'; t.rotation_quaternion = d.to_track_quat('Z', 'Y'); t.scale = (0.006, 0.003, 0.022 if k % 3 == 0 else 0.012); t.data.materials.append(blk)
    hubs = []
    for L, w, ang in ((R * 0.78, 0.008, 0.0), (R * 0.52, 0.012, 110.0)):
        e = bpy.data.objects.new("hub", None); HS.link(e); e.location = cpos + fwd * 0.026; e.rotation_mode = 'QUATERNION'
        bpy.ops.mesh.primitive_cube_add(size=1); h = bpy.context.active_object; h.data.materials.append(blk)
        h.parent = e; h.location = (0, 0, 0); h.scale = (w, L, 0.003); h.location = (0, L / 2 - 0.01, 0)
        base = Matrix((side, up, fwd)).transposed().to_quaternion()
        e.rotation_quaternion = base @ Quaternion((0, 0, 1), -math.radians(ang)); hubs.append((e, base, ang))
    return hubs

def shot_day(close=False):
    """'your eyes make it ALL DAY': her face by day as a time-lapse: the wall clock spins, the window light swings from morning to evening, she blinks and moves.
    close: 'so why doesn't it pile up by day?' a puzzled look"""
    rig, mid, fwd, up, side, cr = HS.wake_scene(1.0)
    hface.ensure_targets(rig)
    O = {"eyeBlinkLeft": 0.10, "eyeBlinkRight": 0.12, "eyeSquintLeft": 0.1, "eyeSquintRight": 0.1}
    hface.key(rig, 1, O)
    win = bpy.data.objects.get("window")
    if not close:
        hubs = wall_clock(mid - fwd * 0.95 + side * 0.34 + up * 0.26, fwd, up, side)
        for (e, base, ang), turns in zip(hubs, (6.0, 0.5)):
            for f in range(1, 112, 3):
                e.rotation_quaternion = base @ Quaternion((0, 0, 1), -math.radians(ang + 360 * turns * (f - 1) / 110)); e.keyframe_insert("rotation_quaternion", frame=f)
        if win:      # morning warm -> white noon -> orange evening
            for f, en, col in ((1, 200, (1.0, 0.82, 0.62)), (55, 300, (1.0, 0.97, 0.93)), (110, 210, (1.0, 0.58, 0.34))):
                win.data.energy = en; win.data.color = col; win.data.keyframe_insert("energy", frame=f); win.data.keyframe_insert("color", frame=f)
        _blinks(rig, (18, 52, 88), base=0.10)
        _rot(rig, "head", (0, 1, 0), ((1, -4), (40, 5), (80, -3), (110, 4)))
        cam = HS.camera(tuple(mid + fwd * 0.66 + side * 0.04 + up * 0.01), tuple(mid - fwd * 0.40 + side * 0.13 + up * 0.04), lens=45, fstop=8.0, focus=0.68)
        kf(cam, "location", 1, cam.location.copy()); kf(cam, "location", 110, cam.location - fwd * 0.06 + side * 0.02)
    else:
        _blinks(rig, (8, 50), base=0.10)
        hface.key(rig, 14, {"browInnerUp": 0.0, "browOuterUpLeft": 0.0, "browOuterUpRight": 0.0, "mouthPressLeft": 0.0, "mouthPressRight": 0.0})
        hface.key(rig, 26, {"browInnerUp": 0.6, "browOuterUpLeft": 0.7, "browOuterUpRight": 0.3, "mouthPressLeft": 0.4, "mouthPressRight": 0.4})
        _rot(rig, "head", (0, 0, 1), ((1, 0), (14, 0), (30, 6), (66, 6)))
        cam = HS.camera(tuple(mid + fwd * 0.46 + side * 0.10 + up * 0.01), tuple(mid - up * 0.01), lens=70, fstop=4.0)
        kf(cam, "location", 1, cam.location.copy()); kf(cam, "location", 66, cam.location - fwd * 0.05)
    return rig

def shot_sleep(view="wide"):
    """night, she sleeps on her back: slow breathing under the duvet, the head settles, eyes stay shut (no blinking); 'end' adds the dried crust"""
    rig, cl, cr, rad, head = HS.sleeper(True, 0.5, crust=(view == "end"), name="woman", eyes={"eyeBlinkLeft": 1.0, "eyeBlinkRight": 1.0, "mouthClose": 0.15})
    HS.darken(rig, (0.84, 0.76, 0.72)); hface.ensure_targets(rig)
    mid = (cl + cr) / 2
    for o in bpy.data.objects:
        if o.name.startswith("duvet"):
            for f in range(1, 140, 27):        # slow breaths: the duvet rises and falls
                o.scale.z = 1.0; o.keyframe_insert("scale", frame=f, index=2); o.scale.z = 1.012; o.keyframe_insert("scale", frame=f + 13, index=2)
    if view != "end":        # (the end keeps the head still: the crust sits on the skin and must not float off it)
        _rot(rig, "spine_03", (1, 0, 0), [(f + d, a) for f in range(1, 140, 27) for d, a in ((0, 0.0), (13, 1.4))])
        _rot(rig, "head", (0, 1, 0), ((1, 0), (40, 2.5), (100, 1.0), (140, 3.0)))
        hface.key(rig, 1, {"mouthClose": 0.15, "jawOpen": 0.0}); hface.key(rig, 60, {"mouthClose": 0.08, "jawOpen": 0.03}); hface.key(rig, 120, {"mouthClose": 0.15, "jawOpen": 0.0})
    else:
        hface.key(rig, 1, {"browInnerUp": 0.0, "noseSneerLeft": 0.0}); hface.key(rig, 70, {"browInnerUp": 0.12, "noseSneerLeft": 0.05}); hface.key(rig, 132, {"browInnerUp": 0.0, "noseSneerLeft": 0.0})
    if view == "wide":
        cam = HS.camera((mid.x + 0.10, mid.y - 0.42, mid.z + 0.78), (mid.x, mid.y + 0.04, mid.z - 0.02), lens=45, fstop=2.2)
        kf(cam, "location", 1, cam.location.copy()); kf(cam, "location", 112, cam.location + Vector((0.0, 0.10, -0.14)))
    elif view == "close":
        HS.area("facefill", (mid.x + 0.25, mid.y - 0.35, mid.z + 0.7), tuple(mid), 6, 0.8, (0.55, 0.65, 1.0))
        cam = HS.camera((mid.x + 0.03, mid.y - 0.12, mid.z + 0.42), (mid.x, mid.y, mid.z), lens=85, fstop=4.0)
        kf(cam, "location", 1, cam.location.copy()); kf(cam, "location", 132, cam.location + Vector((0.0, 0.03, -0.06)))
    else:      # the end: close over both closed eyes, the dried crust in the inner corners starts to glow
        HS.area("facefill", (mid.x + 0.25, mid.y - 0.20, mid.z + 0.7), tuple(mid), 8, 0.8, (0.55, 0.65, 1.0))
        for o in bpy.data.objects:
            for m in (o.data.materials if o.type == 'MESH' else []):
                if m and m.name.startswith("crust"):
                    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (1.0, 0.72, 0.30, 1)
                    for f, v in ((1, 0.0), (55, 0.0), (85, 2.2), (132, 2.2)): b.inputs["Emission Strength"].default_value = v; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
        cam = HS.camera((mid.x + 0.02, mid.y - 0.07, mid.z + 0.30), (mid.x, mid.y + 0.005, mid.z), lens=60, fstop=8.0)
        kf(cam, "location", 1, cam.location.copy()); kf(cam, "location", 132, cam.location + Vector((0.0, 0.015, -0.05)))
        c = cam.data.dof; c.focus_distance = (cam.location - mid).length; c.keyframe_insert("focus_distance", frame=132)
        bpy.context.scene.frame_set(1); c.focus_distance = (Vector((mid.x + 0.02, mid.y - 0.07, mid.z + 0.30)) - mid).length; c.keyframe_insert("focus_distance", frame=1)
    return rig

def shot_cry():
    """'that's why crying gives you a runny nose': a boy sobs, shoulders and head jerk with each sob, tears on the cheeks, nose running"""
    rig, mid, fwd, up, side, _c = HS.face_scene("cry", "boy", 0.5)
    hface.ensure_targets(rig)
    A = {"jawOpen": 0.10, "mouthLowerDownLeft": 0.3, "mouthLowerDownRight": 0.3, "eyeSquintLeft": 0.35, "eyeSquintRight": 0.35, "noseSneerLeft": 0.25, "noseSneerRight": 0.25}
    B = {"jawOpen": 0.30, "mouthLowerDownLeft": 0.6, "mouthLowerDownRight": 0.6, "eyeSquintLeft": 0.6, "eyeSquintRight": 0.6, "noseSneerLeft": 0.5, "noseSneerRight": 0.5}
    hk = []
    for f in range(1, 100, 18):
        hface.key(rig, f, A); hface.key(rig, f + 5, B); hface.key(rig, f + 11, A)
        hk += [(f, 0.0), (f + 5, -3.5), (f + 11, 0.5)]
    _rot(rig, "head", (1, 0, 0), hk)
    hface.key(rig, 1, {"eyeBlinkLeft": 0.2, "eyeBlinkRight": 0.2}); _blinks(rig, (40, 82), base=0.2, keys=("eyeBlinkLeft", "eyeBlinkRight"))
    cam = HS.camera(tuple(mid + fwd * 0.55 - up * 0.03), tuple(mid - up * 0.03), lens=85, fstop=2.8)
    kf(cam, "location", 1, cam.location.copy()); kf(cam, "location", 96, cam.location - fwd * 0.06 - up * 0.01)
    return rig

def run():
    sc = reset()
    {"alarm": shot_alarm, "yawn": shot_yawn, "rub": shot_rub, "openeye": shot_openeye, "drycheek": shot_drycheek, "glance": shot_glance, "day": shot_day, "whyday": lambda: shot_day(True),
     "sleepW": lambda: shot_sleep("wide"), "sleepC": lambda: shot_sleep("close"), "sleepend": lambda: shot_sleep("end"), "cry": shot_cry}[SHOT]()
    if os.environ.get("MAP"):
        pairs = [(float(a), int(b)) for a, b in (x.split(":") for x in os.environ["MAP"].split(","))]
    else:
        pairs = [(float(f), int(f)) for f in (ONLY or list(range(F0, F1 + 1)))]
    for f, o in pairs:
        sc.frame_set(int(f), subframe=f - int(f)); sc.render.filepath = OUT % o
        bpy.ops.render.render(write_still=True)
run()
