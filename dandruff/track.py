# SHOT=lift python3 track.py : 2D head-top positions of everybody per output frame -> track_lift.json (only skeletons are evaluated)
import os, sys, json; os.environ["SHOT"] = "lift"; os.environ["TRACKONLY"] = "1"
import hframe
def trk(SHOT, ANIM, cam, t0, frame_set=True):
    import bpy, plan; from bpy_extras.object_utils import world_to_camera_view as w2c; from mathutils import Vector
    sc = bpy.context.scene; s = [x for x in plan.SHOTS if x[0] == "lift"][0]; out = {}
    for o in bpy.data.objects:
        if o.type in ('MESH', 'CURVES'): o.hide_viewport = True
    R = [o for o in bpy.data.objects if o.type == 'ARMATURE']
    for f in range(plan.nf(s)):
        t = s[3] + f / 30 * (s[4] - s[3]) / (s[2] - s[1]); fr = 1 + t * 30; sc.frame_set(int(fr), subframe=fr - int(fr)); cam.pose(t); bpy.context.view_layer.update()
        for r in R: p = (r.matrix_world @ r.pose.bones["head"].matrix) @ Vector((0, r.pose.bones["head"].length * 1.05, 0)); q = w2c(sc, cam.o, p); out.setdefault(r.name.split(".")[0], []).append((round(q.x * 1080), round((1 - q.y) * 1920)))
    json.dump(out, open("track_lift.json", "w")); print({k: (v[0], v[-1]) for k, v in out.items()})
hframe.run = trk
exec(open("scenes_h.py").read())
