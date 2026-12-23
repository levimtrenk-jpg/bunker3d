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
    corner = onskin(cr + tn * er * 0.98 - up * er * 0.12, 0.0006)
    E.crust_cluster(corner, 0.0042, cm, 3)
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
    """'you'd think it's dried tears': a tear drop on HER cheek (eye and nose in frame) dries in the warm sun, steam curls up, a thin salt ring is left"""
    rig, mid, fwd, up, side, cr = HS.wake_scene(1.0)
    hface.ensure_targets(rig)
    cl, cr, mid, fwd, up, side, tn, er, onskin = _face(rig)
    p, n = onskin(cr - up * er * 2.3 + tn * er * 0.25, 0.0002)
    gm = E.glass_mat("drop3", 1.33, 0.0)
    dr = E.blob("tdrop", tuple(p), (0.0026, 0.0026, 0.0012), gm, seed=3, lump=0.04, subdiv=4)
    dr.rotation_euler = n.to_track_quat('Z', 'Y').to_euler()
    for f, k in ((1, 1.0), (20, 0.95), (55, 0.45), (72, 0.08), (76, 0.0)):
        dr.scale = (0.4 + 0.6 * k, 0.4 + 0.6 * k, max(0.02, k)) if k > 0 else (0.001, 0.001, 0.001); dr.keyframe_insert("scale", frame=f)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.0021, minor_radius=0.00016, major_segments=96, minor_segments=6, location=tuple(p - n * 0.00005))
    ring = bpy.context.active_object; ring.rotation_euler = n.to_track_quat('Z', 'Y').to_euler(); sm = E.newmat("salt3", (0.95, 0.93, 0.88), 0.85); ring.data.materials.append(sm)
    dm = ring.modifiers.new("d", 'DISPLACE'); tx = bpy.data.textures.new("st3", 'CLOUDS'); tx.noise_scale = 0.0006; dm.texture = tx; dm.strength = 0.0003
    for f, k in ((1, 0.001), (45, 0.001), (70, 1.0)):
        ring.scale = (k, k, k); ring.keyframe_insert("scale", frame=f)
    st = E.newmat("steam3", (1, 1, 1), 1.0); b_ = st.node_tree.nodes["Principled BSDF"]
    b_.inputs["Alpha"].default_value = 0.22; b_.inputs["Emission Color"].default_value = (1, 1, 1, 1); b_.inputs["Emission Strength"].default_value = 1.2
    import random as _r
    rr = _r.Random(2)
    for w in range(5):     # wisps rise off the drop and drift up past the eye
        cu = bpy.data.curves.new("wisp%d" % w, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0006; cu.bevel_resolution = 3
        sp = cu.splines.new('NURBS'); sp.points.add(7); sp.use_endpoint_u = True; sp.order_u = 4; ph = rr.uniform(0, 6)
        for q in range(8):
            f_ = q / 7; sp.points[q].co = (0.003 * math.sin(f_ * 5 + ph), 0.0, 0.012 * f_, 1); sp.points[q].radius = math.sin(math.pi * f_)
        ob = bpy.data.objects.new("wisp%d" % w, cu); HS.link(ob); ob.data.materials.append(st)
        ob.rotation_euler = up.to_track_quat('Z', 'Y').to_euler()
        f0 = 4 + w * 12
        for f in range(1, 100, 3):
            t = ((f - f0) % 60) / 60.0 if f >= f0 else 0.0
            ob.location = p + n * 0.0015 + up * (0.0015 + 0.010 * t) + tn * (0.001 * (w - 2)); ob.keyframe_insert("location", frame=f)
            s_ = math.sin(math.pi * t) if f >= f0 and f < 72 + w * 4 else 0.001; ob.scale = (s_ + 0.001,) * 3; ob.keyframe_insert("scale", frame=f)
    foc = p + up * er * 0.9
    HS.area("sun", tuple(foc + fwd * 0.6 - tn * 0.5 + up * 0.5), tuple(foc), 55, 0.5, (1.0, 0.82, 0.55))
    cam = HS.camera(tuple(foc + fwd * 0.20 - tn * 0.07), tuple(foc + tn * 0.004), lens=85, fstop=16)
    kf(cam, "location", 1, cam.location.copy()); kf(cam, "location", 99, cam.location - fwd * 0.03)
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

def run():
    sc = reset()
    {"alarm": shot_alarm, "yawn": shot_yawn, "rub": shot_rub, "openeye": shot_openeye, "drycheek": shot_drycheek, "glance": shot_glance}[SHOT]()
    if os.environ.get("MAP"):
        pairs = [(float(a), int(b)) for a, b in (x.split(":") for x in os.environ["MAP"].split(","))]
    else:
        pairs = [(float(f), int(f)) for f in (ONLY or list(range(F0, F1 + 1)))]
    for f, o in pairs:
        sc.frame_set(int(f), subframe=f - int(f)); sc.render.filepath = OUT % o
        bpy.ops.render.render(write_still=True)
run()
