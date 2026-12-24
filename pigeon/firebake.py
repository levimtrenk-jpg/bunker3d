# bonfire simulated with Blender's own fluid solver (Mantaflow), then flattened to camera-facing heat pictures.
# python3 firebake.py OUT.npz [frames] [res]   -> heat uint8 [n,H,W], smoke uint8 [n,H/2,W/2]
import bpy, sys, os, math, shutil, numpy as np, random
OUT, N, RES = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 60, int(sys.argv[3]) if len(sys.argv) > 3 else 96
SEED = int(os.environ.get('SEED', 1)); WARM = 45; C = f'/tmp/fluid{SEED}_{RES}'; shutil.rmtree(C, ignore_errors=True)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.fps = 30; S.frame_start = 1; S.frame_end = N + WARM
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 1.75)); d = bpy.context.object; d.scale = (2.0, 2.0, 3.5); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
m = d.modifiers.new('f', 'FLUID'); m.fluid_type = 'DOMAIN'; s = m.domain_settings; s.domain_type = 'GAS'; s.resolution_max = RES; s.use_adaptive_domain = False; s.cache_directory = C; s.cache_type = 'ALL'; s.cache_frame_start = 1; s.cache_frame_end = N + WARM; s.cache_data_format = 'OPENVDB'
s.alpha = 0.6; s.beta = 2.2; s.vorticity = .28; s.use_dissolve_smoke = True; s.dissolve_speed = 34; s.burning_rate = .62; s.flame_smoke = .7; s.flame_vorticity = .75; s.flame_max_temp = 2.6; s.flame_ignition = 1.2; s.time_scale = .95
for k in ('left', 'right', 'front', 'back', 'top', 'bottom'): setattr(s, f'use_collision_border_{k}', k == 'bottom')
s.use_noise = False
g = random.Random(SEED)
for i in range(11):                                             # burning spots between the logs, each breathing on its own
    a = i * 2.4; r = .40 * math.sqrt(i / 11); bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=g.uniform(.09, .15), location=(r * math.cos(a), r * math.sin(a), .20 + g.uniform(0, .16))); e = bpy.context.object
    q = e.modifiers.new('f', 'FLUID'); q.fluid_type = 'FLOW'; w = q.flow_settings; w.flow_type = 'FIRE'; w.flow_behavior = 'INFLOW'; w.surface_distance = .5; w.fuel_amount = 1.0; w.use_initial_velocity = True; w.velocity_coord = (0, 0, .5)
    ph = g.uniform(0, 6.3); sp = g.uniform(4, 9)
    for f in range(1, N + WARM + 1, 3): w.fuel_amount = max(.25, .95 + .55 * math.sin(sp * f / 30 + ph) + .25 * math.sin(2.7 * sp * f / 30)); w.keyframe_insert('fuel_amount', frame=f)
bpy.ops.object.effector_add(type='TURBULENCE', location=(0, 0, 1)); t = bpy.context.object; t.field.strength = 2.2; t.field.size = .55; t.field.flow = 0; t.field.noise = 1; t.keyframe_insert('location', frame=1); t.location.z = 1 + (N + WARM) / 30 * 1.4; t.keyframe_insert('location', frame=N + WARM)
bpy.ops.object.effector_add(type='WIND', location=(-3, 0, 1), rotation=(0, math.pi / 2, 0)); t = bpy.context.object; t.field.strength = .35
bpy.context.view_layer.objects.active = d; d.select_set(True)
print(bpy.ops.fluid.bake_all()); H = []; K = []
dg = bpy.context.evaluated_depsgraph_get()
for f in range(WARM + 1, WARM + N + 1):
    S.frame_set(f); e = d.evaluated_get(bpy.context.evaluated_depsgraph_get()).modifiers['f'].domain_settings; r = tuple(e.domain_resolution); fl = np.array(e.flame_grid, np.float32); de = np.array(e.density_grid, np.float32)
    if len(fl) == 0: print('empty', f); continue
    H.append(fl.reshape(r[2], r[1], r[0])); K.append(de.reshape(r[2], r[1], r[0]))
H = np.array(H); K = np.array(K); print(H.shape, H.max(), K.max()); np.savez_compressed(OUT, flame=(np.clip(H / max(H.max(), 1e-6), 0, 1) * 255).astype(np.uint8), dens=(np.clip(K, 0, 1) * 255).astype(np.uint8))
