# the whole plane as thin slices that peel off one by one from the nose, each showing a full cross section
import bmesh
from mathutils import Vector, Matrix
from film import *
from model import surf, grid, rad, cen, T, tube, rbox, sphere, mesh, M
Y0, DS, NS = -16.2, 1.3, 30                       # root-local y of station 0, slice thickness, number of slices
BOUNDS = [-30.0] + [Y0 + DS * k for k in range(1, NS)] + [40.0]
S_ = []; OFF_ = []; FAN = []
SOLID = ('fuel', 'wing', 'b', 'bag', 'pyl', 'fin')      # cut faces of these are closed, so nothing looks like a torn paper shell

def up(o):
    r = []
    while o: r.append(o); o = o.parent
    return r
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
        m = inv @ e.matrix_world; c = D.objects.new('pax', None); C.collection.objects.link(c); c.parent = S_[slab_of(m.translation.y)]; c.matrix_basis = m
        for o in e.children: q = o.copy(); C.collection.objects.link(q); q.parent = c; q.hide_render = False
    for o in src:
        wm = inv @ o.matrix_world; bys = [(wm @ Vector(c)).y for c in o.bound_box]
        if o.type != 'MESH' or max(bys) - min(bys) <= 1.6:      # small things (seats, bags, gear) stay whole
            q = o.copy(); C.collection.objects.link(q); q.parent = S_[slab_of((max(bys) + min(bys)) / 2)]; q.matrix_parent_inverse = Matrix(); q.matrix_basis = wm; q.hide_render = False
            if any(f in up(o) for f in P.spin): FAN.append((q, o))
            continue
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
                    if o.name.split('.')[0] in SOLID:
                        ed = [e_ for e_ in bm.edges if e_.is_boundary and all(abs(v_.co.y - y) < 1e-4 for v_ in e_.verts)]
                        if ed: bmesh.ops.holes_fill(bm, edges=ed, sides=0)
                if not bm.faces: bm.free(); continue
                piece = bpy.data.meshes.new('s'); bm.to_mesh(piece); bm.free()
                for m in me.materials: piece.materials.append(m)
            q = D.objects.new('sl', piece); C.collection.objects.link(q); q.parent = S_[k]
    # the cut face of the hull: metal rim, insulation, lining
    for k in range(NS):
        for s, sg in ((BOUNDS[k] - Y0, 1), (BOUNDS[k + 1] - Y0, -1)):
            if not 2.0 < s < 33.0: continue
            th = np.linspace(-np.pi, np.pi, 129)
            for u0, u1, mt, push in ((-.01, .03, 'alu', .006), (.03, T - .02, 'insul', .003), (T - .02, T + .01, 'alu', .006)):
                v = np.concatenate([surf(np.full(129, s), th, -u0), surf(np.full(129, s), th, -u1)]) + V3(0, Y0 - sg * push, 0)
                q = mesh('rim', v, grid(2, 129), [M[mt]], smooth=False); q.parent = S_[k]
    # bins and ceiling: a clean closed section with bags, air ducts and cables in it
    g = np.random.default_rng(4); zz = np.linspace
    for k in range(NS):
        for s, sg in ((BOUNDS[k] - Y0, 1), (BOUNDS[k + 1] - Y0, -1)):
            if not (4.6 < s < 30.5): continue
            y = Y0 + s + sg * .004; r = float(rad(s)) - T; cz = float(cen(s)); zt = min(1.545, cz + 1.03 * math.sqrt(r * r - .64) - .012); a0 = math.acos((.98 - cz) / 1.03 / r)
            arc = [(r * math.sin(q), cz + r * math.cos(q) * 1.03) for q in zz(a0, -a0, 60)]
            pl = arc + [(-1.45, .86), (-1.10, .86), (-.92, .98), (-.88, 1.22), (-.80, zt), (.80, zt), (.88, 1.22), (.92, .98), (1.10, .86), (1.45, .86)]
            me = D.meshes.new('capx'); me.from_pydata([(x, y, z) for x, z in pl], [], [tuple(range(len(pl)))]); me.materials.append(M['lining']); me.update()
            q = D.objects.new('capx', me); C.collection.objects.link(q); q.parent = S_[k]
            def add(o, loc=None, rot=(0, 0, 0)):
                o.parent = S_[k]
                if loc: o.location = loc
                o.rotation_euler = rot
            f = y - sg * .012
            for x in (1, -1):
                hole = [(x * a_, b_) for a_, b_ in ((.97, 1.01), (1.12, .91), (1.40, .91), (1.52, 1.00), (1.46, 1.16), (1.30, 1.32), (.97, 1.36), (.94, 1.22))]
                me = D.meshes.new('hole'); me.from_pydata([(a_, y - sg * .004, b_) for a_, b_ in hole], [], [tuple(range(8))]); me.materials.append(M['dark']); o = D.objects.new('hole', me); C.collection.objects.link(o); add(o)
                add(tube('lipb', [(a_, f, b_) for a_, b_ in hole], .012, 'alu', closed=True, seg=6))
                w = float(g.uniform(.30, .40)); add(rbox('bb', (w, .05, .22), f'bag{int(g.integers(8))}', .02), (x * 1.20, y + sg * .010, 1.04), (0, float(g.uniform(-.05, .05)), 0))
                if g.random() < .6: add(rbox('bb', (w * .7, .05, .10), f'bag{int(g.integers(8))}', .02), (x * 1.14, y + sg * .010, 1.215))
                add(tube('ductx', [(x * .38 + .085 * math.cos(p), f, 1.665 + .060 * math.sin(p)) for p in zz(0, 2 * np.pi, 28, endpoint=False)], .013, 'alu', closed=True, seg=6))
                for j, m_ in enumerate(('orange', 'blue', 'orange', 'dark')): add(sphere('wire', .014, m_, 10), (x * (.10 + .045 * j), f, 1.64 + .02 * (j % 2)))
def on(P):
    build(P)
    if OFF_: return
    slabs = {o for e in S_ for o in e.children_recursive}
    for o in P.root.children_recursive:
        if o not in slabs and o not in S_: OFF_.append((o, o.hide_render)); o.hide_render = True
def off(P):
    for o, h in OFF_: o.hide_render = h
    if OFF_:
        for e in S_:
            for o in e.children_recursive: o.hide_render = True
    OFF_.clear()
def fly(P, v_of):
    """v_of(k): 0 = slice k sits in the plane, 1 = it has flown away"""
    on(P); C.view_layer.update(); inv = P.root.matrix_world.inverted(); T_ = {}
    for q, o in FAN: b = q.parent; T_[q] = inv @ o.matrix_world
    for q, m in T_.items(): q.matrix_basis = m
    for k, e in enumerate(S_):
        v = max(0.0, min(1.0, v_of(k))); v2 = v * v * (.35 + .65 * v); sd = 1 if k % 2 else -1
        e.location = (sd * 11 * v2, -5.0 * v, 15 * v2); e.rotation_euler = (math.radians(-34 * v), math.radians(sd * 42 * v2), 0)
        for o in e.children_recursive: o.hide_render = v >= 1

def peel(P, times, t):
    """times[k] = when slice k leaves. returns how many slices are gone"""
    on(P); gone = 0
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
