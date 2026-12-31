# the whole plane as thin slices that peel off one by one from the nose, each showing a full cross section
import bmesh
from mathutils import Vector, Matrix
from film import *
Y0, DS, NS = -16.2, 1.3, 30                       # root-local y of station 0, slice thickness, number of slices
BOUNDS = [-30.0] + [Y0 + DS * k for k in range(1, NS)] + [40.0]
S_ = []

def build(P):
    if S_: return
    P.explode(0); spin(P, 0); P.hinge.rotation_euler = (0, 0, 0); P.radar.rotation_euler = (0, 0, 0)
    P.root.location = (0, 0, 0); P.root.rotation_euler = (0, 0, 0); C.view_layer.update()
    dg = C.evaluated_depsgraph_get(); src = []
    pax = set(P.ppl); stack = list(P.root.children)
    while stack:
        o = stack.pop()
        if o in pax: continue                 # passengers move whole (hair is a curves object, legs must not be hollow)
        stack += list(o.children)
        if o.type in ('MESH', 'CURVE', 'CURVES') and not o.hide_render: src.append(o)
    for k in range(NS):
        e = D.objects.new(f'slab{k}', None); C.collection.objects.link(e); e.parent = P.root; S_.append(e)
    inv = P.root.matrix_world.inverted()
    slab_of = lambda y: min(NS - 1, sum(1 for b_ in BOUNDS[1:-1] if y > b_))
    for e in P.ppl:
        m = inv @ e.matrix_world; e.parent = S_[slab_of(m.translation.y)]; e.matrix_parent_inverse = Matrix(); e.matrix_basis = m
    for o in src:
        wm = inv @ o.matrix_world; bys = [(wm @ Vector(c)).y for c in o.bound_box]
        if o.type != 'MESH' or max(bys) - min(bys) <= 1.6:      # small things (seats, bags, gear) stay whole
            q = o.copy(); C.collection.objects.link(q); q.parent = S_[slab_of((max(bys) + min(bys)) / 2)]; q.matrix_parent_inverse = Matrix(); q.matrix_basis = wm; continue
        ev = o.evaluated_get(dg)
        try: me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
        except RuntimeError: continue
        if not me.polygons: continue
        me.transform(inv @ o.matrix_world)
        ys = [v.co.y for v in me.vertices]; a, b = min(ys), max(ys)
        for k in range(NS):
            lo, hi = BOUNDS[k], BOUNDS[k + 1]
            if b < lo or a > hi: continue
            if a >= lo - 1e-4 and b <= hi + 1e-4: piece = me
            else:
                bm = bmesh.new(); bm.from_mesh(me)
                for y, out_ in ((lo, False), (hi, True)):
                    geo = bm.verts[:] + bm.edges[:] + bm.faces[:]
                    bmesh.ops.bisect_plane(bm, geom=geo, plane_co=(0, y, 0), plane_no=(0, 1, 0), clear_outer=out_, clear_inner=not out_)
                if not bm.faces: bm.free(); continue
                piece = bpy.data.meshes.new('s'); bm.to_mesh(piece); bm.free()
                for m in me.materials: piece.materials.append(m)
            q = D.objects.new('sl', piece); C.collection.objects.link(q); q.parent = S_[k]
    for o in src: o.hide_render = True
    # the cut face of the hull: metal rim, insulation, lining
    for k in range(NS):
        for s, sg in ((BOUNDS[k] - Y0, 1), (BOUNDS[k + 1] - Y0, -1)):
            if not 2.0 < s < 33.0: continue
            th = np.linspace(-np.pi, np.pi, 129)
            for u0, u1, mt, push in ((-.01, .03, 'alu', .006), (.03, T - .02, 'insul', .003), (T - .02, T + .01, 'alu', .006)):
                v = np.concatenate([surf(np.full(129, s), th, -u0), surf(np.full(129, s), th, -u1)]) + V3(0, Y0 - sg * push, 0)
                q = mesh('rim', v, grid(2, 129), [M[mt]], smooth=False); q.parent = S_[k]

def peel(P, times, t):
    """times[k] = when slice k leaves. returns how many slices are gone"""
    build(P); gone = 0
    for k, e in enumerate(S_):
        u = (t - times[k]) / .55
        if u <= 0: e.location = (0, 0, 0); e.rotation_euler = (0, 0, 0); hide = False
        else:
            v = min(1.0, u); v2 = v * v; side = 1 if k % 2 else -1
            e.location = (side * 7.0 * v2, -3.2 * v, 9.0 * v2); e.rotation_euler = (math.radians(-28 * v), math.radians(side * 35 * v2), 0)
            hide = u >= 1; gone += 1
        for o in e.children_recursive: o.hide_render = hide
    return gone

def still(n):
    """slice n is just leaving: camera close to the open face, the rest of the plane behind it"""
    def f(P):
        peel(P, [(k - n) * .14 + .30 for k in range(NS)], .45)
        y = BOUNDS[n + 1]
        cam((-5.0, y - 14.5, 3.4), (.2, y + .8, 1.15), 46, roll=-5); fill((-3, y - 6, 2.5), (0, y + 1, -.3), 160)
    return f
