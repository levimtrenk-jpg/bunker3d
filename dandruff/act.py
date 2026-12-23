# Real two-bone arm IK with palm orientation: arm.key(frame, wrist, fingers_dir, palm_dir, elbow_hint) in world space.
import bpy, math, sys, os, numpy as np
from mathutils import Vector, Matrix, Quaternion
def empty(name):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o); return o
class Arm:
    def __init__(s, rig, side, tag="a"):
        s.rig = rig; s.side = side; pb = rig.pose.bones; mw = rig.matrix_world; bpy.context.view_layer.update()
        s.t = empty(f"{rig.name}_{tag}_{side}_t"); s.p = empty(f"{rig.name}_{tag}_{side}_p"); s.t.rotation_mode = 'QUATERNION'
        h = pb["hand_" + side]; H = (mw @ h.matrix).to_3x3().normalized(); hp = (mw @ h.matrix).translation
        mid = mw @ pb["middle_01_" + side].head; ix = mw @ pb["index_01_" + side].head; pk = mw @ pb["pinky_01_" + side].head
        y = (mid - hp).normalized(); a = (ix - pk); a = (a - y * a.dot(y)).normalized(); n = y.cross(a) * (1 if side == "l" else -1)      # palm normal: out of the palm
        th = mw @ pb["thumb_03_" + side].tail; s.hl = (mid - hp).length
        B = Matrix((y, n, y.cross(n))).transposed(); s.rel = B.inverted() @ H; s.rest = (hp.copy(), y.copy(), n.copy(), (mw @ pb["lowerarm_" + side].matrix).translation.copy())
        ik = pb["lowerarm_" + side].constraints.new('IK'); ik.target = s.t; ik.pole_target = s.p; ik.chain_count = 2; ik.use_stretch = False; s.ik = ik
        cr = h.constraints.new('COPY_ROTATION'); cr.target = s.t; s.cr = cr; s.cal = False
    def basis(s, f, n):
        y = Vector(f).normalized(); n = Vector(n); n = (n - y * n.dot(y)).normalized(); return (Matrix((y, n, y.cross(n))).transposed() @ s.rel).to_quaternion()
    def key(s, fr, wrist, f, n, elbow, infl=1.0):
        s.t.location = wrist; q = s.basis(f, n)
        if hasattr(s, "lq") and s.lq.dot(q) < 0: q.negate()
        s.lq = q; s.t.rotation_quaternion = q; s.p.location = elbow
        for o, pth in ((s.t, "location"), (s.t, "rotation_quaternion"), (s.p, "location")): o.keyframe_insert(pth, frame=fr)
        for c, b in ((s.ik, "lowerarm_"), (s.cr, "hand_")): c.influence = infl; c.keyframe_insert("influence", frame=fr)
        if not s.cal and infl >= 1: s.calibrate(fr, Vector(elbow))
    def calibrate(s, fr, e):
        ms = [o for o in bpy.data.objects if o.type in ('MESH', 'CURVES', 'CURVE') and not o.hide_viewport]           # only the skeleton needs solving: 20x faster
        for o in ms: o.hide_viewport = True
        r = s._cal(fr, e)
        for o in ms: o.hide_viewport = False
        return r
    def _cal(s, fr, e):
        s.cal = True; best = None; sc = bpy.context.scene
        for a in range(-180, 180, 15):
            s.ik.pole_angle = math.radians(a); sc.frame_set(int(round(fr))); bpy.context.view_layer.update(); el = (s.rig.matrix_world @ s.rig.pose.bones["lowerarm_" + s.side].matrix).translation; d = (el - e).length
            if best is None or d < best[0]: best = (d, a)
        s.ik.pole_angle = math.radians(best[1]); return best
def curl(rig, side, amt, fr, thumb=None, spread=0.0):
    """finger curl in degrees per joint at a frame (relative to the straight rest pose)"""
    for fn, k in (("index", 0.85), ("middle", 1.0), ("ring", 1.08), ("pinky", 1.15), ("thumb", 0.0)):
        for i in range(1, 4):
            b = rig.pose.bones.get(f"{fn}_0{i}_{side}")
            if not b: continue
            b.rotation_mode = 'XYZ'; v = (thumb if thumb is not None else amt * 0.5) if fn == "thumb" else amt * k; b.rotation_euler = (math.radians(v), 0, math.radians(spread * {"index": -1, "middle": -.2, "ring": .5, "pinky": 1.2}.get(fn, 0)) if i == 1 else 0); b.keyframe_insert("rotation_euler", frame=fr)
def bone_rot(rig, bone, keys):
    """extra rotation keys on top of the held pose: [(frame, (rx, ry, rz) deg)]"""
    b = rig.pose.bones[bone]; q0 = b.matrix_basis.to_quaternion(); b.rotation_mode = 'QUATERNION'
    from mathutils import Euler
    for fr, r in keys: b.rotation_quaternion = q0 @ Euler([math.radians(v) for v in r]).to_quaternion(); b.keyframe_insert("rotation_quaternion", frame=fr)
