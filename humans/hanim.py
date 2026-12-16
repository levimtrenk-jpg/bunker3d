# Preview render of an animated character blend (frames -> mp4).  usage: python3 hanim.py BLEND OUTDIR RES SMP [STEP] [CAMANG]
import sys, os, math, bpy
from mathutils import Vector
blend, outd, res, smp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
step = int(sys.argv[5]) if len(sys.argv) > 5 else 1
ang = math.radians(float(sys.argv[6]) if len(sys.argv) > 6 else 35)
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
rig = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
pel = "pelvis" if "pelvis" in rig.pose.bones else "Hips"
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
fl = bpy.context.object
m = bpy.data.materials.new("bg"); m.use_nodes = True
b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.3, 0.29, 0.26, 1); b.inputs["Roughness"].default_value = 0.85
tx = m.node_tree.nodes.new("ShaderNodeTexChecker"); tx.inputs["Scale"].default_value = 30
tx.inputs["Color1"].default_value = (0.31, 0.3, 0.27, 1); tx.inputs["Color2"].default_value = (0.27, 0.26, 0.24, 1)
m.node_tree.links.new(tx.outputs[0], b.inputs["Base Color"]); fl.data.materials.append(m)
def area(name, loc, en, size):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = en; l.size = size
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, 0, 1)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
sun = bpy.data.lights.new("sun", 'SUN'); sun.energy = 3.0; sun.angle = math.radians(8)
so = bpy.data.objects.new("sun", sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(-35))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.35, 0.37, 0.4, 1); w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
cd = bpy.data.cameras.new("cam"); cd.lens = 40; cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = smp; sc.cycles.use_denoising = True
sc.render.resolution_x = res * 9 // 16; sc.render.resolution_y = res
sc.view_settings.view_transform = 'AgX'
prop = os.environ.get("PROP", "")
camdist = float(os.environ.get("CAMDIST", "4.2"))
if prop == "stool":
    lo = None
    for f in range(sc.frame_start, sc.frame_end + 1, 2):
        sc.frame_set(f); hp = rig.matrix_world @ rig.pose.bones[pel].head
        if lo is None or hp.z < lo.z: lo = hp.copy()
    seat = lo.z - 0.09
    bpy.ops.mesh.primitive_cylinder_add(radius=0.19, depth=0.04, location=(lo.x, lo.y + 0.03, seat - 0.02), vertices=48)
    top = bpy.context.object
    bv = top.modifiers.new('bev', 'BEVEL'); bv.width = 0.012; bv.segments = 3
    wm = bpy.data.materials.new("wood"); wm.use_nodes = True
    wb = wm.node_tree.nodes["Principled BSDF"]; wb.inputs["Base Color"].default_value = (0.32, 0.18, 0.08, 1); wb.inputs["Roughness"].default_value = 0.5
    wn = wm.node_tree.nodes.new("ShaderNodeTexWave"); wn.inputs["Scale"].default_value = 6; wn.inputs["Distortion"].default_value = 4
    wr = wm.node_tree.nodes.new("ShaderNodeValToRGB"); wr.color_ramp.elements[0].color = (0.22, 0.11, 0.05, 1); wr.color_ramp.elements[1].color = (0.42, 0.25, 0.12, 1)
    wm.node_tree.links.new(wn.outputs[1], wr.inputs[0]); wm.node_tree.links.new(wr.outputs[0], wb.inputs["Base Color"])
    top.data.materials.append(wm)
    import math as mm
    for k in range(4):
        a_ = k * mm.pi / 2 + mm.pi / 4; lx, ly = lo.x + 0.13 * mm.cos(a_), lo.y + 0.03 + 0.13 * mm.sin(a_)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.018, depth=seat - 0.04, location=(lx, ly, (seat - 0.04) / 2), vertices=16)
        bpy.context.object.data.materials.append(wm)
if prop == "pickup":
    hn = [n for n in ("hand_r", "RightHand") if n in rig.pose.bones][0]
    hl = [n for n in ("hand_l", "LeftHand") if n in rig.pose.bones][0]
    best = None
    for f in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(f)
        pr = rig.matrix_world @ rig.pose.bones[hn].tail; pl = rig.matrix_world @ rig.pose.bones[hl].tail
        z = (pr.z + pl.z) / 2
        if best is None or z < best[0]: best = (z, f, (pr + pl) / 2)
    gz, gf, gp = best
    sz = 0.16
    sc.frame_set(gf)
    hp_ = rig.matrix_world @ rig.pose.bones[hn].tail
    bc = Vector((hp_.x, hp_.y, hp_.z - sz * 0.45))
    bpy.ops.mesh.primitive_cube_add(size=sz, location=bc)
    box = bpy.context.object
    tz = bc.z - sz / 2
    if tz > 0.05:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(bc.x, bc.y, tz / 2)); tb = bpy.context.object
        tb.scale = (0.45, 0.35, tz); bpy.ops.object.transform_apply(scale=True)
        bv = tb.modifiers.new('bev', 'BEVEL'); bv.width = 0.01; bv.segments = 3
        tm = bpy.data.materials.new("table"); tm.use_nodes = True
        tm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.3, 0.17, 0.08, 1); tm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.45
        tb.data.materials.append(tm)
    bv = box.modifiers.new('bev', 'BEVEL'); bv.width = 0.006; bv.segments = 2
    cm = bpy.data.materials.new("card"); cm.use_nodes = True
    cb = cm.node_tree.nodes["Principled BSDF"]; cb.inputs["Base Color"].default_value = (0.55, 0.38, 0.2, 1); cb.inputs["Roughness"].default_value = 0.85
    box.data.materials.append(cm)
    con = box.constraints.new('CHILD_OF'); con.target = rig; con.subtarget = hn
    sc.frame_set(gf)
    con.inverse_matrix = (rig.matrix_world @ rig.pose.bones[hn].matrix).inverted()
    con.influence = 0.0; con.keyframe_insert("influence", frame=gf - 1)
    con.influence = 1.0; con.keyframe_insert("influence", frame=gf)
    print("PICKUP frame", gf)
os.makedirs(outd, exist_ok=True)
for f in range(sc.frame_start, sc.frame_end + 1, step):
    sc.frame_set(f)
    hp = rig.matrix_world @ rig.pose.bones[pel].head
    tgt = Vector((hp.x, hp.y, 0.95))
    cam.location = tgt + Vector((math.sin(ang) * camdist, -math.cos(ang) * camdist, 0.35))
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(outd, "f%04d.png" % f)
    bpy.ops.render.render(write_still=True)
