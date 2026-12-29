# shared start of every achoo shot: framework, people, clock
import os, sys, math, json
FD = os.path.dirname(os.path.abspath(__file__)); R1 = os.path.dirname(FD); sys.path[:0] = [R1 + '/pigeon', FD]
import numpy as np, bpy
import film as PF
from film import *
REG.clear(); PF.SHOTS.clear()
import hload, hmotion, hface, hacts
from times import S as TIMES, at, T, TB, rel, CIN, END
LIB = os.environ.get('HLIB', '/tmp/hlib'); MOC = R1 + '/humans/mocap/'
UP, DN = Vector((0, 0, 1)), Vector((0, 0, -1))
FACE = lambda *k: {**{q: 0 for d_ in (hface.SCARED, hface.SURPRISE, hface.FOCUS, hface.SMILE, hface.BLINK, BLAST, PRE) for q in d_}, **{a: b for d_ in k for a, b in d_.items()}}
PRE = dict(eyeBlinkLeft=.62, eyeBlinkRight=.55, eyeSquintLeft=.5, eyeSquintRight=.5, browInnerUp=1, noseSneerLeft=.6, noseSneerRight=.75, mouthUpperUpLeft=.35, mouthUpperUpRight=.45, jawOpen=.34, eyeLookUpLeft=.8, eyeLookUpRight=.8)
BLAST = dict(eyeBlinkLeft=1.05, eyeBlinkRight=1.05, eyeSquintLeft=1, eyeSquintRight=1, browDownLeft=.75, browDownRight=.75, noseSneerLeft=1.3, noseSneerRight=1.3, cheekSquintLeft=1.2, cheekSquintRight=1.2, jawOpen=.74, mouthStretchLeft=.55, mouthStretchRight=.55, mouthUpperUpLeft=.35, mouthUpperUpRight=.35, mouthLowerDownLeft=.5, mouthLowerDownRight=.5)
def verts(o):
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); a = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', a); a = a.reshape(-1, 3); Mw = np.array(ev.matrix_world); a = a @ Mw[:3, :3].T + Mw[:3, 3]; ev.to_mesh_clear(); return a
def bake(o, name, mat, keep=None):
    """the posed mesh as a plain one, with the parts that clothes normally hide"""
    for q in o.modifiers:
        if q.name == 'Hide covered' or q.name.startswith('Delete'): q.show_viewport = False
    bpy.context.view_layer.update()
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); a = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', a); a = a.reshape(-1, 3); Mw = np.array(ev.matrix_world); a = a @ Mw[:3, :3].T + Mw[:3, 3]; F = [tuple(p.vertices) for p in me.polygons]; ev.to_mesh_clear()
    if keep is not None: F = [f for f in F if all(keep[i] for i in f)]
    return poly(name, a, F, mat)
