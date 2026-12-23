# Eye-crust stills/frames. SHOT=<id> T=<0..1> RES=<%> SMP=<n> OUT=<png>
import bpy, os, sys, math, time
from mathutils import Vector
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import eyemacro as E
SHOT = os.environ.get("SHOT", "1a"); T = float(os.environ.get("T", "0.5"))
RES = int(os.environ.get("RES", "50")); SMP = int(os.environ.get("SMP", "32")); OUT = os.environ.get("OUT", "/tmp/c.png")

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = SMP; sc.cycles.use_denoising = True
    sc.render.resolution_x = 1080; sc.render.resolution_y = 1920; sc.render.resolution_percentage = RES
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.cycles.max_bounces = 8; sc.cycles.transparent_max_bounces = 16
    if os.environ.get("FAST"):      # previews/samples: fewer bounces, adaptive noise, one thread per process
        sc.cycles.max_bounces = 8; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 8; sc.cycles.transparent_max_bounces = 8
        sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.06; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = True   # light reaches the iris through the cornea
        sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get("THREADS", "1"))
    try: sc.cycles.device = 'CPU'
    except Exception: pass
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.018, 0.016, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    return sc

def area(name, loc, aim, power, size, col):
    L = bpy.data.lights.new(name, 'AREA'); L.energy = power; L.size = size; L.color = col; L.shape = 'DISK'
    o = bpy.data.objects.new(name, L); o.location = loc; bpy.context.scene.collection.objects.link(o)
    d = Vector(aim) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); return o

def camera(loc, aim, lens=100, fstop=8.0, focus=None):
    c = bpy.data.cameras.new("cam"); c.lens = lens; c.sensor_width = 36; c.clip_start = 0.005; c.clip_end = 50
    o = bpy.data.objects.new("cam", c); bpy.context.scene.collection.objects.link(o)
    o.location = loc; d = Vector(aim) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = focus if focus else d.length
    bpy.context.scene.camera = o; return o

WARM = (1.0, 0.80, 0.60); COOL = (0.62, 0.74, 1.0); NEUT = (1.0, 0.95, 0.9)

def morning_light():
    ks = float(os.environ.get("KEYSIDE", "1"))
    area("key", (1.3 * ks, -0.45, 0.7), (0.0, -0.1, 0.0), 70, 0.6, WARM)      # window light from the nose side, high
    area("fill", (-1.2, -0.9, -0.1), (0, -0.1, 0), 3, 1.5, COOL)
    area("catch", (0.15, -1.6, 0.25), (0, -0.1, 0), 4, 0.25, NEUT)
    area("rim", (-0.6, 0.2, 0.9), (0, -0.05, 0.1), 15, 0.6, WARM)

def night_light():
    area("moon", (-0.9, -0.6, 0.9), (0, -0.1, 0), 22, 0.8, COOL)
    area("fill", (1.0, -1.0, -0.3), (0, -0.1, 0), 4, 1.5, (0.5, 0.55, 0.8))
    area("catch", (0.1, -1.5, 0.3), (0, -0.1, 0), 1.0, 0.2, COOL)

S = SHOT
t0 = time.time()
sc = reset()
if S in ("1a", "1b", "2", "3", "5", "6a", "8", "11", "12", "13", "14", "15a", "dry", "8d", "blink", "13t", "14t", "15t"):
    o_up = 1.0; o_lo = 1.0; pull = 0.0; crust = 0.0; dry = 1.0; crumbs = 0; night = False; look = (0, 0)
    if S == "1a": o_up = o_lo = max(0.0, (T - 0.35) / 0.65); crust = 1.1; crumbs = 9
    if S in ("1b", "2"): crust = 1.1; crumbs = 9; o_up = 0.85
    if S == "11": o_up = o_lo = 0.0; crust = 0.4 + 0.6 * T; dry = T; crumbs = int(7 * T); night = True
    if S == "12": crust = 0.0; look = (float(os.environ.get("LOOKX", "-8")), float(os.environ.get("LOOKY", "0")))
    if S == "dry": crust = 0.0; o_up = o_lo = 1.0
    if S == "13": look = (-18, 0)
    if S == "14": look = (0, 12); pull = 1.0
    if S == "3": look = (-6, 4)
    if S == "8": o_up = 0.42; o_lo = 0.95; crust = 0.0
    if S == "15a": look = (-18, 0)
    if S == "5": look = (0, 0); crust = 0.0
    if S == "6a":
        look = (0, 0); crust = 0.0
    def _sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
    def _blinks(u, cs, w=0.055):       # lid opening (1 open, 0 shut) for blinks centred at cs (fractions of the shot)
        o = 1.0
        for c in cs: o = min(o, min(1.0, abs(u - c) / w) ** 1.6)
        return o
    WIPE = 0.0
    if S == "8d": crust = 0.0; look = (-3 + 6 * T, 1.0)                 # open eye, faint wet threads drift slowly to the inner corner
    if S == "blink":                                                 # every blink sweeps the threads a step toward the inner corner
        crust = 0.0; BL = (0.16, 0.42, 0.68, 0.90); o_up = _blinks(T, BL); o_lo = 0.85 + 0.15 * o_up
        WIPE = sum(_sm((T - c + 0.03) / 0.08) for c in BL) / len(BL)
    if S == "13t": crust = 0.0; look = (-18 * _sm(T / 0.6), 0)            # the eye turns away: the inner corner and its two tiny holes show
    if S == "14t": look = (0, 12 * _sm(T / 0.5)); pull = _sm((T - 0.25) / 0.45)   # a finger pulls the lower lid down: the lower hole shows
    if S == "15t": look = (-18, 0); o_up = _blinks(T, (0.55,), 0.07); o_lo = 0.9 + 0.1 * o_up
    E.build(o_up, o_lo, pull, look, crust, dry, crumbs, night)
    if S == "1a" and T > 0.5:      # the lids unstick: bits of the dried crust break off and fall down past the lashes
        import random as _r
        rr = _r.Random(5); fall = (T - 0.5) / 0.5; cm_ = E.crust_mat(1.0)
        x0, zu0, zl0 = E.margin(0.985, o_up, o_lo, pull)
        for k in range(8):
            d = rr.uniform(0.0, 1.0); ft = max(0.0, fall - 0.25 * d) / (1 - 0.25 * d)
            p0 = Vector((x0 - 0.010 - rr.uniform(0, 0.03), -0.095, (zu0 + zl0) / 2 - 0.006))
            p = p0 + Vector((rr.uniform(-0.01, 0.01) * ft, -0.035 * ft, -0.16 * ft * ft))
            sz = rr.uniform(0.0025, 0.0045)
            o_ = E.blob("fall%d" % k, tuple(p), (sz, sz * 0.8, sz * 0.9), cm_, seed=30 + k, lump=0.6, subdiv=2)
    if S == "dry":       # "you'd think it's dried tears": a tear drop on the cheek dries in the sun, steam rises, a salt ring is left
        import random as _r
        gm = E.glass_mat("drydrop", 1.33, 0.0)
        cx, cz = 0.02, -0.20; cy = E.face_y(cx, cz)
        bpy.context.view_layer.update(); _dg0 = bpy.context.evaluated_depsgraph_get()
        _h0, _l0, *_x0 = bpy.context.scene.ray_cast(_dg0, Vector((cx, -0.6, cz)), Vector((0, 1, 0)))
        if _h0: cy = _l0.y
        k_ = max(0.0, 1.0 - 1.15 * T)
        if k_ > 0.02: E.blob("drop", (cx, cy - 0.006 * k_, cz), (0.016 * (0.4 + 0.6 * k_), 0.009 * k_ + 0.0008, 0.014 * (0.4 + 0.6 * k_)), gm, seed=3, lump=0.03, subdiv=4)
        if T > 0.35:   # salt / protein ring left behind
            bpy.ops.mesh.primitive_torus_add(major_radius=0.0125, minor_radius=0.0008, major_segments=96, minor_segments=6, location=(cx, cy - 0.0045, cz), rotation=(math.pi / 2, 0, 0))
            ring = bpy.context.active_object
            _e = 0.004; gx = (E.face_y(cx + _e, cz) - E.face_y(cx - _e, cz)) / (2 * _e); gz = (E.face_y(cx, cz + _e) - E.face_y(cx, cz - _e)) / (2 * _e)
            bpy.context.view_layer.update(); _dg = bpy.context.evaluated_depsgraph_get()
            _h, _loc, _n, *_x = bpy.context.scene.ray_cast(_dg, Vector((cx, -0.6, cz)), Vector((0, 1, 0)))
            nrm_ = (_n if _n.y < 0 else -_n).normalized() if _h else Vector((gx, -1.0, gz)).normalized()
            ring.rotation_euler = nrm_.to_track_quat('Z', 'Y').to_euler(); ring.location = (_loc if _h else Vector((cx, cy, cz))) + nrm_ * 0.0006
            ring.scale = (1.0, 0.85 * ring.scale[1], 1.0)
            print("RING", _h, tuple(round(c, 4) for c in _loc), round(cy, 4))   # lie flat on the cheek
            sm = E.newmat("salt", (0.97, 0.95, 0.90), 0.9); ring.data.materials.append(sm)
            ring.scale = (1, 1, min(1.0, (T - 0.35) / 0.3)); dm = ring.modifiers.new("d", 'DISPLACE'); tx = bpy.data.textures.new("st", 'CLOUDS'); tx.noise_scale = 0.002; dm.texture = tx; dm.strength = 0.0016
        st = E.newmat("steam", (1, 1, 1), 1.0); b_ = st.node_tree.nodes["Principled BSDF"]
        b_.inputs["Alpha"].default_value = 0.28; b_.inputs["Emission Color"].default_value = (1, 1, 1, 1); b_.inputs["Emission Strength"].default_value = 1.4
        rr = _r.Random(2)
        for w in range(6):       # wisps of vapour rising and curling, drifting up with T
            ph = rr.uniform(0, 1); x_ = cx + rr.uniform(-0.01, 0.01); lift = (T * 1.4 + ph) % 1.0
            cu = bpy.data.curves.new("wisp%d" % w, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0035 * (0.5 + lift); cu.bevel_resolution = 3
            sp = cu.splines.new('NURBS'); sp.points.add(7); sp.use_endpoint_u = True; sp.order_u = 4
            for q in range(8):
                f_ = q / 7; z_ = cz + 0.01 + (0.02 + 0.10 * lift) * f_ + 0.06 * lift
                sp.points[q].co = (x_ + 0.012 * math.sin(f_ * 5 + ph * 6 + T * 4), cy - 0.010 - 0.02 * f_, z_, 1); sp.points[q].radius = math.sin(math.pi * f_) * (1.0 - lift)
            ob = bpy.data.objects.new("wisp%d" % w, cu); bpy.context.scene.collection.objects.link(ob); ob.data.materials.append(st)
        area("sun", (0.6, -0.9, 0.9), (cx, cy, cz), 160, 0.4, (1.0, 0.82, 0.55))
    if S == "3":   # a tear rolling from the lower lid onto the cheek, warm sun
        gm = E.glass_mat("tear3", 1.33, 0.0)      # the drop
        wm3 = E.newmat("wetfilm", (0.62, 0.38, 0.27), 0.04); _b = wm3.node_tree.nodes["Principled BSDF"]   # wet streak: skin-coloured, glossy
        _b.inputs["Coat Weight"].default_value = 1.0; _b.inputs["Coat Roughness"].default_value = 0.02; _b.inputs["Specular IOR Level"].default_value = 0.8
        pts = []
        for k in range(46):     # from the inner corner (where tears really gather), down beside the nose onto the cheek
            z = -0.017 - 0.0040 * k; x = 0.094 + 0.010 * (k / 45) ** 1.3 + 0.0018 * math.sin(k * 0.25)
            bpy.context.view_layer.update(); dg_ = bpy.context.evaluated_depsgraph_get()
            hit, loc_, nrm_, *_ = bpy.context.scene.ray_cast(dg_, Vector((x, -0.6, z)), Vector((0, 1, 0)))
            if hit: pts.append(tuple(loc_ + Vector((0, -0.0012, 0)))); continue   # toward the camera (skin normals can face inward)
            ys = -math.sqrt(max((E.R + 0.03) ** 2 - x * x - z * z, 1e-6)); y = min(ys, E.face_y(x, z)) - 0.0007
            pts.append((x, y, z))
        import bmesh as _bm
        bmr = _bm.new(); rows = []
        for k, p in enumerate(pts):     # a flat wet ribbon lying ON the skin (catches the light like a real tear track)
            a_ = Vector(pts[max(0, k - 1)]); b_ = Vector(pts[min(len(pts) - 1, k + 1)]); t_ = (b_ - a_).normalized()
            sd = t_.cross(Vector((0, -1, 0))).normalized(); w = 0.0017 + 0.0013 * (k / 45) + 0.0006 * math.sin(k * 0.7)
            P = Vector(p); rows.append([bmr.verts.new(P - sd * w + Vector((0, 0.0007, 0))), bmr.verts.new(P + Vector((0, -0.0002, 0))), bmr.verts.new(P + sd * w + Vector((0, 0.0007, 0)))])
        for k in range(len(rows) - 1):
            for j in range(2): bmr.faces.new((rows[k][j], rows[k][j + 1], rows[k + 1][j + 1], rows[k + 1][j]))
        mer = bpy.data.meshes.new("trail"); bmr.to_mesh(mer); bmr.free()
        for pp in mer.polygons: pp.use_smooth = True
        to = bpy.data.objects.new("trail", mer); bpy.context.scene.collection.objects.link(to)
        tm = E.newmat("tearfilm", (0.49, 0.28, 0.20), 0.03); _t = tm.node_tree.nodes["Principled BSDF"]   # wet skin: a bit darker and glossy
        _t.inputs["Specular IOR Level"].default_value = 0.9; _t.inputs["Coat Weight"].default_value = 1.0; _t.inputs["Coat Roughness"].default_value = 0.02
        _t.inputs["Subsurface Weight"].default_value = 0.3; _t.inputs["Subsurface Scale"].default_value = 0.01
        to.data.materials.append(tm)
        lk = bpy.data.curves.new("tlake", 'CURVE'); lk.dimensions = '3D'; lk.bevel_depth = 0.0026; lk.bevel_resolution = 5
        lsp = lk.splines.new('NURBS'); ss_ = [0.70 + 0.29 * q / 11 for q in range(12)]; lsp.points.add(len(ss_) - 1); lsp.use_endpoint_u = True; lsp.order_u = 4
        for q, s_ in enumerate(ss_):     # tear lake: one smooth bead of clear liquid along the lower lid, fattest at the inner corner
            px, pzu, pzl = E.margin(s_, 1.0, 1.0, 0.0)
            lsp.points[q].co = (px, E.face_y(px, pzl) - 0.0022, pzl - 0.0012, 1); lsp.points[q].radius = 0.35 + 0.9 * ((q / 11) ** 2)
        lo_ = bpy.data.objects.new("tlake", lk); bpy.context.scene.collection.objects.link(lo_); lo_.data.materials.append(gm)
        x, y, z = pts[-1]; E.blob("tdrop", (x, y - 0.0015, z - 0.003), (0.0050, 0.0036, 0.0068), gm, seed=2, lump=0.03, subdiv=4)
        area("nosekey", (-0.9, -0.55, 0.35), (0.15, -0.2, -0.08), 40, 0.5, (1.0, 0.88, 0.74))   # from the temple side: the nose shades its far side and reads as a nose
        area("tearspec", (0.06, -0.95, 0.06), (x, y, z + 0.07), 14, 0.10, (1.0, 0.97, 0.92))   # near the lens: the wet streak mirrors it
    if S == "5":   # dust and skin flakes drifting in the air in front of the eye
        import tearfilm as TF
        rr = __import__("random").Random(9); dm = E.newmat("dust5", (0.30, 0.28, 0.26), 0.8); sm = E.crust_mat(0.7)
        for k in range(26):
            p = (rr.uniform(-0.12, 0.12), rr.uniform(-0.30, -0.16), rr.uniform(-0.08, 0.14))
            if k % 2: TF.flake("f5_%d" % k, p, rr.uniform(0.004, 0.007), sm, k)
            else: E.blob("d5_%d" % k, p, (0.003, 0.0026, 0.0024), dm, seed=k, lump=0.5, subdiv=2)
        area("beam", (-0.5, -0.6, 0.6), (0, -0.2, 0.03), 60, 0.15, (1.0, 0.9, 0.75))
    if S in ("8", "12", "15a", "8d", "blink", "15t"):   # wet mucus threads / tear droplets drifting toward the inner corner
        wm = E.crust_mat(0.0)
        rr = __import__("random").Random(4)
        for k in range(9 if S not in ("15a", "15t") else 6):
            s_ = 0.45 + 0.05 * k if S not in ("15a", "15t") else 0.72 + 0.022 * k
            sc_ = 1.0
            if S == "8d": s_ = min(0.97, s_ + 0.10 * T)
            if S == "blink": s_ = min(0.975, s_ + 0.30 * WIPE * (1.0 - 0.3 * (k / 8)))
            if S == "15t":                       # the drops slide along the lid margin and vanish into the hole at the corner
                s_ = 0.72 + 0.022 * k + 0.30 * _sm(T / 0.95) * (0.6 + 0.08 * k)
                if s_ > 0.975: sc_ = max(0.02, 1 - (s_ - 0.975) / 0.03); s_ = 0.975
            p = E.margin_point(s_, 'l', o_up, o_lo, pull, 0.003) + E.Vector((0, -0.002, 0.006))
            E.blob("thread%d" % k, p, (0.006 * sc_, 0.0025 * sc_, 0.0025 * sc_), wm, seed=k, lump=0.3, subdiv=2)
    if S in ("14", "14t"):
        if S == "14t":       # the fingertip comes in, lands under the lid, then drags the skin down
            ap = _sm(T / 0.25); fz = -0.085 - 0.015 * pull - 0.05 * (1 - ap); fy = -0.205 - 0.09 * (1 - ap)
            E.finger((0.05, fy, fz), (0.16, -0.30, -0.95 - 0.05 * (1 - ap)), up=(1.0, -0.35, 0.0))
        else: E.finger((0.05, -0.205, -0.10), (0.16, -0.30, -0.95), up=(1.0, -0.35, 0.0))
        # mirror frame (dark wood + bevelled edge) in the foreground, left and bottom, out of focus
        for loc, sz in (((-0.26, -0.60, 0.0), (0.03, 0.03, 1.2)), ((0.0, -0.60, -0.42), (0.6, 0.03, 0.03))):
            bpy.ops.mesh.primitive_cube_add(location=loc); fr = bpy.context.active_object; fr.scale = sz
            fr.data.materials.append(E.newmat("frame", (0.12, 0.08, 0.05), 0.4))
    (night_light if night else morning_light)()
    if S in ("1a", "2") and crust > 0: area("crustfill", (0.22, -0.42, 0.10), (0.098, -0.128, -0.012), 1.0, 0.10, (1.0, 0.92, 0.80))
    if S in ("1a", "1b", "11"): camera((0.02, -1.75, 0.10), (0.02, -0.1, 0.075), lens=100, fstop=16)
    if S == "2": camera((0.10, -0.80, 0.01), (0.075, -0.10, -0.012), lens=100, fstop=16)
    if S == "12": camera((0.02, -1.3, 0.03), (0.0, -0.1, 0.0), lens=85, fstop=11)
    if S == "dry": camera((0.05, -0.62, -0.13), (0.02, -0.14, -0.19), lens=100, fstop=14)
    if S == "3": camera((0.0, -1.05, -0.12), (0.0, -0.12, -0.08), lens=100, fstop=22)
    if S == "5": camera((0.03, -0.95, 0.03), (0.0, -0.15, 0.02), lens=100, fstop=16)
    if S == "6a": camera((0.015, -0.42, 0.012), (0.0, -0.125, 0.0), lens=100, fstop=22)
    if S == "8": camera((0.0, -1.25, 0.02), (0.0, -0.1, 0.0), lens=100, fstop=14)
    if S in ("8d", "blink"): camera((0.0, -1.25 + 0.15 * T, 0.02), (0.02 * T, -0.1, 0.0), lens=100, fstop=14)
    if S in ("13t", "15t"): camera((0.16 + 0.03 * T, -0.62 + 0.08 * T, 0.01), (0.085, -0.10, -0.005), lens=100, fstop=18)
    if S == "14t": camera((0.06, -1.10 + 0.10 * T, -0.05), (0.03, -0.10, -0.04 - 0.02 * T), lens=100, fstop=14)
    if S == "15a": camera((0.16, -0.55, 0.01), (0.085, -0.10, -0.005), lens=100, fstop=18)
    if S == "13": camera((0.16, -0.55, 0.01), (0.085, -0.10, -0.005), lens=100, fstop=18)
    if S == "14": camera((0.06, -1.10, -0.05), (0.03, -0.10, -0.04), lens=100, fstop=14)
if S in ("10", "17"):
    import humanscene as HS
    rig, cl, cr, rad, head = HS.sleeper(True, T, crust=(S == "17"), xray=False)
    mid = (cl + cr) / 2
    if S == "10": HS.camera((mid.x + 0.10, mid.y - 0.42, mid.z + 0.78), (mid.x, mid.y + 0.04, mid.z - 0.02), lens=45, fstop=2.2)
    else: HS.camera((mid.x + 0.03, mid.y - 0.12, mid.z + 0.42), (mid.x, mid.y + 0.0, mid.z), lens=85, fstop=2.8)
    bpy.context.scene.world.node_tree.nodes['Background'].inputs[0].default_value = (0.004, 0.006, 0.012, 1)
if S == "1b":     # her real face: the eyes open (clear that it is a face)
    import humanscene as HS
    rig, mid, fwd, up, side, cr = HS.wake_scene(T)
    _u = float(os.environ.get("CAMT", "0.5"))
    HS.camera(tuple(mid + fwd * (0.42 - 0.10 * _u) + side * 0.16 + up * 0.02), tuple(mid - up * 0.02 - side * 0.01), lens=70, fstop=2.4)
if S == "3h":     # a real tear on her real face: wells up in the inner corner, runs down beside the nose onto the cheek
    import humanscene as HS, bmesh as _bm
    rig, mid, fwd, up, side, cr = HS.wake_scene(1.0)
    cl_, cr_, rad, _hb = HS.eye_info(rig)
    tn = (mid - cr).normalized()                     # toward the nose
    bpy.context.view_layer.update(); dg_ = bpy.context.evaluated_depsgraph_get()
    def onskin(p, lift=0.00035):
        o = p + fwd * 0.25
        for _ in range(6):
            hit, loc, nrm, idx, ob, mw = bpy.context.scene.ray_cast(dg_, o, -fwd)
            if not hit: return p
            if ob.name.endswith(".body"): return loc + fwd * lift
            o = loc - fwd * 0.0002
        return p
    gm = E.glass_mat("tear3h", 1.33, 0.0)
    tm = E.newmat("tearfilm3h", (0.70, 0.46, 0.40), 0.0); _t = tm.node_tree.nodes["Principled BSDF"]   # wet film: mostly see-through, glossy edges
    _t.inputs["Specular IOR Level"].default_value = 1.0; _t.inputs["Coat Weight"].default_value = 1.0; _t.inputs["Coat Roughness"].default_value = 0.01
    _t.inputs["Alpha"].default_value = 0.30
    _ep = [v for v in HS.eval_pts(HS.part(rig, ".high-poly")) if (v - cr).length < 0.02]
    inner = max(_ep, key=lambda v: (v - cr).dot(tn)); er = max((v - cr).dot(tn) for v in _ep)   # medial edge of the eyeball, and its radius
    print("TEAR eye radius", round(er, 4), "inner", tuple(round(c, 3) for c in inner))
    rad = er
    p0 = onskin(cr + tn * er * 0.92 - up * er * 0.30)
    pts = []
    for k in range(40):
        u = k / 39
        pts.append(onskin(p0 - up * (0.034 * u) - tn * (0.004 * u + 0.004 * u * u) + tn * 0.00015 * math.sin(k * 0.5)))
    bmr = _bm.new(); rows = []
    for k, P in enumerate(pts):
        a_ = pts[max(0, k - 1)]; b_ = pts[min(len(pts) - 1, k + 1)]; t_ = (b_ - a_).normalized(); sd = t_.cross(fwd).normalized()
        w = 0.00060 + 0.00040 * (k / 39)
        rows.append([bmr.verts.new(P - sd * w - fwd * 0.00015), bmr.verts.new(P + fwd * 0.00022), bmr.verts.new(P + sd * w - fwd * 0.00015)])
    for k in range(len(rows) - 1):
        for j in range(2): bmr.faces.new((rows[k][j], rows[k][j + 1], rows[k + 1][j + 1], rows[k + 1][j]))
    mer = bpy.data.meshes.new("trail3h"); bmr.to_mesh(mer); bmr.free()
    for pp in mer.polygons: pp.use_smooth = True
    to = bpy.data.objects.new("trail3h", mer); bpy.context.scene.collection.objects.link(to); to.data.materials.append(tm)   # clear water over the skin
    lk = bpy.data.curves.new("tlake3h", 'CURVE'); lk.dimensions = '3D'; lk.bevel_depth = 0.00045; lk.bevel_resolution = 5
    lsp = lk.splines.new('NURBS'); NQ = 12; lsp.points.add(NQ - 1); lsp.use_endpoint_u = True; lsp.order_u = 4
    for q in range(NQ):             # tear lake along the lower lid, fattest at the inner corner
        f = q / (NQ - 1); ang = math.radians(-60 + 55 * f)
        P = onskin(cr + tn * rad * (0.45 + 0.47 * f) - up * rad * (0.38 - 0.08 * f), 0.0002)
        lsp.points[q].co = (*P, 1); lsp.points[q].radius = 0.15 + 1.25 * f ** 2
    lo_ = bpy.data.objects.new("tlake3h", lk); bpy.context.scene.collection.objects.link(lo_); lo_.data.materials.append(tm)
    E.blob("tdrop3h", tuple(pts[-1] - up * 0.0008 + fwd * 0.0004), (0.0016, 0.0011, 0.0021), tm, seed=2, lump=0.03, subdiv=4)
    _u = float(os.environ.get("CAMT", "0.5"))
    foc = p0 - up * (0.004 + 0.022 * _u)
    HS.area("tearspec", tuple(foc + fwd * 0.5 - tn * 0.15 + up * 0.25), tuple(foc), 7, 0.06, (1.0, 0.97, 0.92))
    HS.camera(tuple(foc + fwd * 0.24 - tn * 0.11 - up * 0.02), tuple(foc + tn * 0.002), lens=85, fstop=5.0)
if S == "1c":
    import humanscene as HS
    rig, mid, fwd, up, side = HS.rub_scene(T)
    _u = float(os.environ.get("CAMT", "0.5"))     # slow arc from her side toward the front while she rubs
    HS.camera(tuple(mid + fwd * (0.50 + 0.06 * _u) + side * (0.34 - 0.18 * _u) - up * (0.02 + 0.03 * _u)), tuple(mid - up * 0.05 - side * 0.03), lens=75, fstop=5.0)
if S in ("4", "15b", "16"):
    import humanscene as HS
    kind = {"4": "day", "15b": "xray", "16": "cry"}[S]; who = {"4": "woman", "15b": "man", "16": "boy"}[S]
    rig, mid, fwd, up, side, cl_ = HS.face_scene(kind, who, T)
    dist = 0.55 if S != "15b" else 0.45
    if S == "4":
        HS.camera(tuple(mid + fwd * 0.85 + side * 0.02 + up * 0.0), tuple(mid + side * 0.09 + up * 0.08), lens=60, fstop=11.0, focus=1.2)
    else:
        HS.camera(tuple(mid + fwd * dist - up * 0.03), tuple(mid - up * 0.03), lens=85, fstop=2.8)
if S in ("6", "7", "6b", "6c", "7a", "7b"):
    import tearfilm as TF
    show = {"6b": ("mucus",), "6c": ("mucus", "water")}.get(S, ("mucus", "water", "oil"))
    settle = 1.0 if S == "7" else 0.0
    sink = {"7b": 0.5}.get(S, 0.0)
    if S == "7b": settle = 1.0
    ztop, placed = TF.build({"7a": 0.55, "7": 1.0, "7b": 1.0}.get(S, 0.0), settle=settle, show=show, dust=S.startswith("7"), sink=sink)
    TF.lights_and_world()
    area("key", (-2.2, 1.4, 1.2), (0, 0.2, 0), 380, 3.5, (1.0, 0.93, 0.85))
    area("rim", (0.8, 2.5, 1.2), (0, 0.2, 0), 260, 1.5, (0.6, 0.75, 1.0))
    area("fill", (1.5, -2.0, 0.2), (0, 0, -0.2), 120, 2.0, (0.7, 0.8, 1.0))
    if S in ("6", "6b", "6c"): camera((0.75, -2.7, 1.45), (0.0, -0.25, 0.0), lens=40, fstop=8.0)
    if S == "7a": camera((0.30, -2.6, 1.10), (0.0, -0.3, 0.45), lens=40, fstop=8.0)
    if S == "7b": camera((0.20, -2.15, 0.42), (0.0, -0.60, 0.10), lens=55, fstop=11.0)
    if S == "7": camera((0.20, -2.15, 0.42), (0.0, -0.60, 0.10), lens=55, fstop=11.0)
    from bpy_extras.object_utils import world_to_camera_view
    import json
    bpy.context.view_layer.update()
    lab = {}
    for nm, zz in (("oil", 0.46), ("water", 0.27), ("mucus", 0.06), ("eye", -0.25)):
        if S in ("7", "7b") and nm in ("oil", "eye"): continue
        if S == "7a": continue
        if S == "6b" and nm in ("oil", "water"): continue
        if S == "6c" and nm == "oil": continue
        for xx in (0.30, 0.10, -0.15):
            p = Vector((xx, -0.60, TF.curv(xx, -0.6) + zz)); v = world_to_camera_view(bpy.context.scene, bpy.context.scene.camera, p)
            if 0.08 < v.x < 0.92 and 0.05 < v.y < 0.95: lab[nm] = (v.x, 1 - v.y); break
    if S in ("7", "7a"):
        for kind, nm, want in ((0, "dust", 0.68), (1, "skin", 0.32)):
            best = None
            for kk, pp in placed:
                if kk != kind: continue
                v = world_to_camera_view(bpy.context.scene, bpy.context.scene.camera, Vector(pp))
                if 0.1 < v.x < 0.9 and 0.1 < v.y < 0.9 and (best is None or abs(v.x - want) < abs(best.x - want)): best = v
            if best: lab[nm] = (best.x, 1 - best.y - 0.07)
        if "mucus" in lab: lab["mucus"] = (0.5, lab["mucus"][1] + 0.05)
    json.dump(lab, open(OUT + ".labels.json", "w"))
if S == "eyeplate":   # clean frontal eye high in a vertical frame, for the zoom-box shots (5, 6*, 7*)
    E.build(1.0, 1.0, 0.0, (0, 0), 0.0, 1.0, 0, False)
    morning_light()
    dz = float(os.environ.get("EYEDZ", "-0.13")); camera((0.02, -1.25, dz + 0.03), (0.0, -0.1, dz), lens=85, fstop=11, focus=1.15)
    from bpy_extras.object_utils import world_to_camera_view
    import json
    bpy.context.view_layer.update()
    lab = {}
    for nm, p in (("marker", (0.030, -0.128, 0.022)), ("pupil", (0.0, -0.128, 0.0))):
        v = world_to_camera_view(sc, sc.camera, Vector(p)); lab[nm] = (v.x, 1 - v.y)
    json.dump(lab, open(OUT + ".labels.json", "w"))
if S.startswith("sec"):     # textbook cut of the tear film, square
    import tearsect as TS, json
    st = S[3:]
    show = {"6b": ("mucus",), "6c": ("mucus", "water")}.get(st, ("mucus", "water", "oil"))
    phase = {"7a": 0, "7b": 1, "7": 2}.get(st)
    placed = TS.build(show, phase)
    TS.lights_world(sc)
    sc.render.resolution_x = 1000; sc.render.resolution_y = 1000
    sc.view_settings.look = 'AgX - Base Contrast'
    camera((0.0, -6.6, 1.35), (0.0, 0.3, 0.45), lens=85, fstop=32)
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update()
    lab = {}
    def pr(p):
        v = world_to_camera_view(sc, sc.camera, Vector(p)); return (round(v.x, 4), round(1 - v.y, 4))
    for nm, (z0, z1) in TS.Z.items():
        if nm == "cells" or nm in show: lab[nm] = pr((TS.X0 + 0.35, TS.Y0, (z0 + z1) / 2)); lab[nm + "_top"] = pr((0, TS.Y0, z1)); lab[nm + "_bot"] = pr((0, TS.Y0, z0))
    for i, (kind, p) in enumerate(placed): lab["deb%d_%s" % (i, "dust" if kind == 0 else "skin")] = pr(p)
    json.dump(lab, open(OUT + ".labels.json", "w"))
if S.startswith("side"):     # head cut in half at the eye, seen from the side, then a dive into the tear film
    import halfeye as HE, json
    st = S[4:]
    show = {"6b": ("mucus",), "6c": ("mucus", "water")}.get(st, ("mucus", "water", "oil"))
    phase = {"7a": 0, "7b": 1, "7": 2}.get(st)
    if st == "7t": phase = -0.1 + 2.3 * T        # animated: dust and skin fall in, sink through the tears, stick in the mucus
    placed = HE.build(show, phase, close=st not in ("5", "6a"))
    HE.lights_world(sc)
    sc.view_settings.look = 'AgX - Punchy'
    sc.cycles.volume_step_rate = 0.5; sc.cycles.volume_max_steps = 256
    if st in ("5", "6a"): sc.view_settings.exposure = -0.7
    if st == "5": camera((0.72, -0.16, 0.07), (0.0, -0.045, 0.0), lens=50, fstop=64)
    elif st == "6a": camera((0.30, -0.165, 0.035), (0.0, -0.105, 0.0), lens=100, fstop=64)
    else: camera((0.078, -0.1402, 0.010), (0.0, -0.1301, 0.002), lens=100, fstop=14, focus=0.0788)
    if st not in ("5", "6a"):
        area("closekey", (0.10, -0.20, 0.08), (0, -0.13, 0), 1.6, 0.06, (1.0, 0.86, 0.66))
        area("closerim", (-0.03, -0.15, 0.06), (0, -0.13, 0), 0.8, 0.04, (0.5, 0.8, 1.0))
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update()
    lab = {}
    def pr(p):
        v = world_to_camera_view(sc, sc.camera, Vector(p)); return (round(v.x, 4), round(1 - v.y, 4))
    rr = {"cells": (HE.RC - 0.0012, HE.RC), "mucus": (HE.RC, HE.RC + HE.TC["mucus"]), "water": (HE.RC + HE.TC["mucus"], HE.RC + HE.TC["water"]), "oil": (HE.RC + HE.TC["water"], HE.RC + HE.TC["oil"])}
    for nm, (r0, r1) in rr.items():
        if nm != "cells" and nm not in show: continue
        for a in (0.10, 0.14, 0.18):
            r = (r0 + r1) / 2; lab["%s_%.2f" % (nm, a)] = pr((0, HE.C_Y - r * math.cos(a), r * math.sin(a)))
    lab["apex"] = pr((0, HE.C_Y - HE.RC, 0)); lab["lens"] = pr((0, -0.082, 0.0)); lab["cornea"] = pr((0, -0.120, 0.03))
    for i, (kind, p) in enumerate(placed): lab["deb%d_%s" % (i, "dust" if kind == 0 else "skin")] = pr(p)
    json.dump(lab, open(OUT + ".labels.json", "w"))
_K = [tuple(float(v) for v in k.split(",")) for k in os.environ.get("CAMK", "").split(";") if k.strip()]
def camk(u):
    """camera keyframes 'x,y,z,ax,ay,az;...' spread evenly over the shot, eased between keys"""
    n = len(_K) - 1; f = min(n - 1e-9, max(0.0, u * n)); i = int(f); w = f - i; w = w * w * (3 - 2 * w)
    a, b = _K[i], _K[i + 1]; L = [a[j] + (b[j] - a[j]) * w for j in range(min(len(a), len(b)))]
    return Vector(L[:3]), Vector(L[3:6]), (L[6] if len(L) > 6 else None)
def setcam(u):
    cam = bpy.context.scene.camera; loc, aim, ln = camk(u); cam.location = loc
    if ln: cam.data.lens = ln
    cam.rotation_euler = (aim - loc).to_track_quat('-Z', 'Y').to_euler(); cam.data.dof.focus_distance = (aim - loc).length
    if os.environ.get("LENS"): cam.data.lens = float(os.environ["LENS"])
if _K and bpy.context.scene.camera: setcam(float(os.environ.get("CAMT", "0")))
_cp = float(os.environ.get("CAMPUSH", "0")); _ct = float(os.environ.get("CAMT", "0"))
if _cp and bpy.context.scene.camera:      # dolly-in along the view for animated shots (eased by the caller)
    _cam = bpy.context.scene.camera; _f = _cam.matrix_world.to_quaternion() @ Vector((0, 0, -1)); _d = _cam.data.dof.focus_distance
    _cam.location = _cam.location + _f * _d * _cp * _ct; _cam.data.dof.focus_distance = _d * (1 - _cp * _ct)
NF = int(os.environ.get("FRAMES", "0"))
if NF and bpy.context.scene.camera:    # static scene, moving camera: build once, render every frame
    _cam = bpy.context.scene.camera; _f = _cam.matrix_world.to_quaternion() @ Vector((0, 0, -1)); _d = _cam.data.dof.focus_distance
    _L0 = _cam.location.copy(); _push = float(os.environ.get("NPUSH", "0.1"))
    for _i in range(int(os.environ.get("FSTART", "0")), min(NF, int(os.environ.get("FEND", str(NF))))):
        if os.path.exists(OUT % _i): continue
        _u = _i / max(1, NF - 1); _e = _u * _u * (3 - 2 * _u)
        if _K: setcam(_u)
        else: _cam.location = _L0 + _f * _d * _push * _e; _cam.data.dof.focus_distance = _d * (1 - _push * _e)
        bpy.context.scene.render.filepath = OUT % _i; bpy.ops.render.render(write_still=True)
    print("TIMING frames", NF, time.time() - t0); sys.exit(0)
bpy.context.scene.render.filepath = OUT
t1 = time.time(); bpy.ops.render.render(write_still=True)
print("TIMING build %.1fs render %.1fs" % (t1 - t0, time.time() - t1))
