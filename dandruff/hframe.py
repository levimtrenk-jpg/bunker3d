# shared: scene reset, camera, light, still/frame loop (used by scenes.py and scenes_h.py)
import bpy, os, sys, math, time, numpy as np
from mathutils import Vector, Matrix
E = os.environ.get; RES = int(E("RES", "40")); SMP = int(E("SMP", "16")); OUT = E("OUT", "/tmp/d.png"); FPS = float(E("FPS", "30"))
def reset(world=(0.10, 0.045, 0.03), ws=1.0):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = SMP; c.use_denoising = True; c.device = 'CPU'
    c.use_light_tree = E('LTREE', '1') == '1'; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.05; c.adaptive_min_samples = 8; mb = int(E('MB', '5')); c.max_bounces = mb; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = mb; c.transparent_max_bounces = 12
    r = sc.render; r.resolution_x = 1080; r.resolution_y = 1920; r.resolution_percentage = RES; r.use_persistent_data = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.compression = 40; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'; c.denoising_quality = 'HIGH'
    if E('BORDER'): r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_min_y, r.border_max_x, r.border_max_y = [float(v) for v in E('BORDER').split(',')]          # test crops: only this part of the picture
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = float(E("EXPO", "0"))
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*world, 1); bg.inputs[1].default_value = ws
    return sc
def area(name, loc, aim, power, size, col):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = power; l.size = size; l.color = col; l.shape = 'DISK'; o = bpy.data.objects.new(name, l); o.location = loc; bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o
class Cam:
    """keys: [(t, loc, aim, lens, fstop, focus_point or None)] smooth between keys (Catmull-Rom on eased time)."""
    def __init__(s, keys, clip=(0.05, 400)):
        c = bpy.data.cameras.new("cam"); c.sensor_width = 36; c.clip_start, c.clip_end = clip; s.o = bpy.data.objects.new("cam", c); bpy.context.scene.collection.objects.link(s.o); bpy.context.scene.camera = s.o; c.dof.use_dof = True; s.k = keys; s.c = c
    def pose(s, t):
        K = s.k; i = 0
        while i < len(K) - 2 and t > K[i + 1][0]: i += 1
        a, b = K[i], K[min(i + 1, len(K) - 1)]; u = 0 if b[0] == a[0] else max(0, min(1, (t - a[0]) / (b[0] - a[0])))
        p, n = K[max(0, i - 1)], K[min(i + 2, len(K) - 1)]
        def cr(j):
            f = lambda k: np.array(k[j], float); P0, P1, P2, P3 = f(p), f(a), f(b), f(n); dt = b[0] - a[0] or 1
            m1 = (P2 - P0) / max(b[0] - p[0], 1e-6) * dt if i > 0 else np.zeros_like(P1); m2 = (P3 - P1) / max(n[0] - a[0], 1e-6) * dt if n is not b else np.zeros_like(P1); h = u
            return (2*h**3-3*h*h+1)*P1 + (h**3-2*h*h+h)*m1 + (-2*h**3+3*h*h)*P2 + (h**3-h*h)*m2
        loc, aim, foc = cr(1), cr(2), cr(5); l = float(cr(3)); f = float(cr(4))
        s.o.location = loc; s.o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); s.c.lens = l; s.c.dof.aperture_fstop = f; s.c.dof.focus_distance = max(0.02, (Vector(foc) - Vector(loc)).length)
WARM = (1.0, 0.76, 0.50); COOL = (0.55, 0.70, 1.0); NEUT = (1.0, 0.93, 0.85)
def run(SHOT, ANIM, cam, t0, frame_set=False):
    print("CAM", [tuple([k[0]] + [tuple(round(float(q), 3) for q in k[j]) for j in (1, 2)] + [k[3], k[4], tuple(round(float(q), 3) for q in k[5])]) for k in cam.k], flush=True)
    if E("CAMK"): import json; cam.k = json.loads(E("CAMK"))                 # another angle of the same scene, from the plan
    if E("CAMONLY"): return
    bpy.context.view_layer.update(); print("built", round(time.time() - t0, 1), flush=True); sc = bpy.context.scene
    def pose(t):
        if frame_set: f = 1 + t * 30.0; sc.frame_set(int(f), subframe=f - int(f))
        for a in ANIM: a.pose(t)
        cam.pose(t)
    if E("FR"):                      # FR="n0:n1" frame numbers at FPS
        a, b, *q_ = [int(v) for v in E("FR").split(":")]; os.makedirs(OUT, exist_ok=True)
        for f in range(a, b, q_[0] if q_ else 1):
            p = f"{OUT}/{E('TAG') or SHOT}_{f:04d}.png"
            if os.path.exists(p): continue
            pose(float(E('TA', '0')) + f / FPS * float(E('TS', '1'))); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
    else:
        for i, t in enumerate(E("T", "1.0").split(",")):
            pose(float(t)); sc.render.filepath = OUT if i == 0 else OUT.replace(".png", f"_{i}.png"); bpy.ops.render.render(write_still=True)
    print("done", round(time.time() - t0, 1), flush=True)
