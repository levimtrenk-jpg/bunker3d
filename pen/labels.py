# where the part labels point: 3D anchor -> screen, sampled while the camera moves. writes labels.json   python3 labels.py [shots]
import sys, json, numpy as np; sys.argv = sys.argv[:1] + sys.argv[1:]
import film, look, bpy; from film import *; from bpy_extras.object_utils import world_to_camera_view as w2c
# shot, word, from, to, anchor(shot object, t in shot) -> room point, pill centre (px)
L = [('s05', 'קפיץ', T(7.56), T(9.05), lambda S, t: V(.20, -.16, PZ + 2.15 + .5 * (S.r.p.now[1] - REST)), (850, 1010)),
     ('s05', 'דיו', T(9.45), T(10.38), lambda S, t: V(.10, -.13, PZ + 3.72 + S.r.p.now[1] - REST), (860, 470)),
     ('s06', 'גלגל', T(11.62), T(12.42), lambda S, t: S.X + V(.12, -.18, 1.55), (800, 480)),
     ('s06', '4 כנפיים', T(12.50), T(13.30), lambda S, t: S.X + V(.40, -.05, .72), (815, 540))]
out = []
for sh in dict.fromkeys(x[0] for x in L):
    S = begin(sh, 108, 1); s0, s1 = shot(sh)[1:3]
    for n, w, a, b, f, (px, py) in [x for x in L if x[0] == sh]:
        P = []
        for t in np.arange(a, b + .001, 1 / 15): S.frame(t - s0, s1 - s0); bpy.context.view_layer.update(); q = w2c(look.S, look.S.camera, Vector(f(S, t - s0))); P.append([round(float(t), 3), px, py, round(q.x * 1080), round((1 - q.y) * 1920)])
        out.append([round(a, 3), round(b, 3), w, P]); print(w, P[0], P[-1])
json.dump(out, open(D0 + '/labels.json', 'w'), ensure_ascii=False)
