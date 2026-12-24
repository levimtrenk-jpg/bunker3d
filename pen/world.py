# the channel's table (common/stage.py), the notebook, the lab stand, and the hand that clicks
import bpy, math, os, sys, numpy as np
import look, parts
from look import D, M, mesh, area
from parts import lathe, bezel, empty, block, merge, A
from mathutils import Vector, Matrix, Euler, Quaternion
D0 = os.path.dirname(os.path.abspath(__file__)); R0 = os.path.dirname(D0); sys.path.insert(0, R0 + '/common'); sys.path.insert(0, R0 + '/humans')
def table(k=.07, keep=()):
    """the signature wooden table and pine-green studio; its own strong lights are turned down, small props that do not belong are removed"""
    import stage; W = bpy.data.worlds.new('W'); W.use_nodes = True; look.S.world = W; bpy.context.view_layer.update(); mats = {}
    def mat(n, c, r=.5, metal=0.0, coat=0.0, **q):
        if n in mats: return mats[n]
        m = D.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = max(r, .45); b.inputs['Metallic'].default_value = metal; b.inputs['Specular IOR Level'].default_value = .3; mats[n] = m; return m
    def put(o, m): o.data.materials.clear(); o.data.materials.append(m)
    def light(ty, loc, e, col, size=1, rot=(0, 0, 0)):
        l = D.lights.new('st', ty); l.energy = e; l.color = col; l.size = size; o = D.objects.new('st', l); look.S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o
    old = set(D.objects); stage.build_stage(W, look.S, mat, put, light)
    for o in set(D.objects) - old:
        if o.type == 'LIGHT': o.data.energy *= k; o.visible_camera = False; continue
        x, y, z = o.location; ms = o.data.materials[0].name.split('.')[0] if getattr(o.data, 'materials', None) and len(o.data.materials) else ''
        if ms in ('pen', 'wd', 'coin', 'eras', 'pp', 'stain', 'stain2', 'clip', 'rub', 'scr', 'scr2', 'shav', 'crack') and ms not in keep: D.objects.remove(o)
        elif ms.startswith('pl') and ms[2:].isdigit(): b = o.data.materials[0].node_tree.nodes['Principled BSDF'].inputs; b['Coat Weight'].default_value = 0; b['Specular IOR Level'].default_value = .28
    W.node_tree.nodes['Background'].inputs[1].default_value = float(os.environ.get('WORLD', .16)); return mats
def notebook(loc=(3.2, -2.5, 0), rot=-9, w=15, h=21):
    """open squared notebook: a thick stack of slightly uneven pages with a soft curl at the corner, cloth-tape spine, dark cover under it"""
    rg = np.random.default_rng(3); O = []
    def sheet(z, dx, dy, cur, mat, th=.012, n=26, m=36):
        X = np.linspace(-w / 2, w / 2, n); Y = np.linspace(-h / 2, h / 2, m); v = []; f = []
        for i, y in enumerate(Y):
            for x in X: c = max(0, (x + w / 2 - 9) / 6) * max(0, (-y - 3) / 7.5); v.append((x + dx, y + dy, z + cur * c ** 2 + .035 * math.exp(-((x + w / 2) / 1.3) ** 2)))
        k = len(v); v += [(a, b, c - th) for a, b, c in v]
        for i in range(m - 1):
            for j in range(n - 1): a = i * n + j; f += [(a, a + 1, a + n + 1, a + n), (k + a, k + a + n, k + a + n + 1, k + a + 1)]
        for i in range(m - 1): a = i * n; f += [(a, a + n, k + a + n, k + a), (a + n - 1, k + a + n - 1, k + a + 2 * n - 1, a + 2 * n - 1)]
        for j in range(n - 1): a = (m - 1) * n + j; f += [(j, k + j, k + j + 1, j + 1), (a, a + 1, k + a + 1, k + a)]
        O.append(mesh('sheet', v, f, mat))
    for i in range(9): sheet(.05 + .034 * i, rg.uniform(-.05, .05), rg.uniform(-.05, .05), .03 * i, 'paper', .026)
    sheet(.05 + .034 * 9, 0, 0, .55, 'paper'); v, f = block(0, 1, 0, 1, lambda a: 0, lambda a: 1); b = [(-w / 2 - .25, -h / 2 - .22), (w / 2 + .22, -h / 2 - .22), (w / 2 + .22, h / 2 + .22), (-w / 2 - .25, h / 2 + .22)]
    O.append(mesh('cover', [(x, y, z) for z in (0, .045) for x, y in b], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], 'cover', .012)); e = empty('nb', O); e.location = loc; e.rotation_euler.z = math.radians(rot); return e
NB = .36                                     # height of the top page
def tube(name, pts, r, mat, k=20):
    p = A(pts); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; u = np.cross(t, (.13, .97, .2)); u /= np.linalg.norm(u, axis=1)[:, None]; w = np.cross(t, u); th = np.arange(k) * 2 * np.pi / k; r = np.broadcast_to(r, len(p)); v = (p[:, None] + r[:, None, None] * (np.cos(th)[None, :, None] * u[:, None] + np.sin(th)[None, :, None] * w[:, None])).reshape(-1, 3); n = len(p)
    return mesh(name, v, [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)] + [tuple(range(k))[::-1], tuple((n - 1) * k + j for j in range(k))], mat, .0)
def box(name, c, s, mat, bev=.05, rot=(0, 0, 0)):
    c, s = A(c), A(s) / 2; v = [(x * s[0], y * s[1], z * s[2]) for z in (-1, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; o = mesh(name, v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat, bev, 3); o.location = c; o.rotation_euler = rot; return o
def cyl(name, a, b, r, mat, bev=.03, n=48):
    a, b = Vector(a), Vector(b); L = (b - a).length; o = lathe(name, bezel([(0, 0), (r, 0), (r, L), (0, L)], 4, bev), mat, n); o.matrix_world = Matrix.Translation(a) @ (b - a).to_track_quat('Z', 'Y').to_matrix().to_4x4(); return o
def stand(px=0, py=0, z=8.05, back=3.2):
    """lab stand behind the pen: cast iron foot, steel rod, clamp with a knurled screw and two cork-lined jaws around the barrel"""
    O = [box('foot', (px, py + back + 1.2, .45), (8.4, 6.0, .9), 'iron', .16), cyl('rod', (px, py + back, .8), (px, py + back, 17.5), .30, 'rod', .06), cyl('nut', (px, py + back, .9), (px, py + back, 1.45), .62, 'iron', .08, 6)]
    O += [box('boss', (px, py + back, z), (1.15, 1.25, 1.35), 'iron', .10), cyl('scr', (px + .5, py + back, z + .1), (px + 1.7, py + back, z + .1), .13, 'rod'), cyl('knob', (px + 1.5, py + back, z + .1), (px + 2.0, py + back, z + .1), .42, 'iron', .05, 14), cyl('arm', (px, py + back - .5, z), (px, py + 1.0, z), .20, 'rod')]
    for s, a0, a1 in ((1, 8, 86), (-1, 94, 172)):
        q = [lathe('jaw', bezel([(.72, -.34), (.88, -.34), (.88, .34), (.72, .34)], 3, .04), 'iron', 40, a0, a1, bevel=.02), lathe('cork', bezel([(.56, -.29), (.725, -.29), (.725, .29), (.56, .29)], 3, .02), 'cork', 40, a0 + 3, a1 - 3, bevel=.01)]
        for o in q: o.location = (px, py, z)
        O += q
    O.append(box('yoke', (px, py + .98, z), (.46, .34, .50), 'iron', .05)); return empty('stand', O)
def extra():
    P = look.plastic; P('book1', (.30, .035, .030), (.15, .015, .015), (.50, .16, .12), .72, 18, 1.5, False, 4, .25, var=.6); P('book2', (.42, .24, .035), (.24, .12, .015), (.62, .42, .16), .72, 18, 1.5, False, 4, .25, var=.6); P('book3', (.03, .075, .17), (.012, .03, .08), (.14, .22, .36), .72, 18, 1.5, False, 4, .25, var=.6); P('pages', (.62, .54, .40), (.44, .36, .24), (.74, .67, .54), .9, 9, 2.5, False, 4, .15, .1, var=.6); P('goldp', (.55, .36, .10), (.30, .18, .04), (.7, .5, .2), .5, 30, 1, False, 2)
    P('mug', (.62, .56, .44), (.42, .35, .24), (.10, .08, .07), .5, 14, 1.4, False, 3, .35, var=.5); P('pcl1', (.62, .30, .015), (.42, .18, .01), (.72, .48, .2), .5, 40, 1, False, 1.5); P('pcl2', (.42, .02, .02), (.25, .01, .01), (.6, .25, .2), .5, 40, 1, False, 1.5); P('pcl3', (.02, .16, .10), (.01, .08, .05), (.2, .4, .3), .5, 40, 1, False, 1.5); P('woodp', (.56, .36, .19), (.40, .23, .10), (.66, .48, .30), .85, 45, 1.4, False, .5, .15); P('print', (.80, .78, .72), (.55, .56, .60), (.12, .28, .62), .6, 60, .6, False, .5, .3, 1.2, var=.4)
    look.plastic('cork', (.42, .23, .10), (.20, .09, .035), (.60, .38, .20), .85, 26, 2.5, False, .7, .2, var=.6); look.plastic('cover', (.045, .085, .16), (.02, .04, .085), (.12, .17, .26), .7, 30, 1.6, False, 3, .25)
def arrow(u, a0, a1, z, r=.66, w=.034):
    """a flat white arrow that grows around the wheel in the direction it turns. u = how much of it is drawn"""
    a = np.radians(a0 + (a1 - a0) * u * np.linspace(0, 1, 40)); H = min(.55, .16 / r); s = 1 if a1 > a0 else -1; e = a[-1]; q = np.stack([r * np.cos(a), r * np.sin(a), z + 0 * a], 1); o = [tube('arr', q, w, 'arrow', 14)]; h = np.linspace(0, 1, 9); a = e + s * H * h; o.append(tube('arr', np.stack([r * np.cos(a), r * np.sin(a), z + 0 * a], 1), np.maximum(.002, w * 2.7 * min(1, .35 + u) * (1 - h)), 'arrow', 20)); return o
def books(x, y, rot=12):
    """a pile of school books at the back of the desk: covers, page blocks, worn edges"""
    rg = np.random.default_rng(5); z = 0; O = []
    for i, (w, d, h, m) in enumerate(((17, 23, 2.6, 'book1'), (16, 22, 1.9, 'book2'), (14.5, 21, 3.1, 'book3'), (13, 19, 1.5, 'book1'))):
        a = rot + rg.uniform(-9, 9); q = [box('pg', (.25, 0, z + h / 2), (w - .5, d - .55, h - .44), 'pages', .06), box('c0', (0, 0, z + .11), (w, d, .22), m, .07), box('c1', (0, 0, z + h - .11), (w, d, .22), m, .07), box('sp', (-w / 2 + .05, 0, z + h / 2), (.26, d, h), m, .10)]
        for k in (-.36, .36): q.append(box('bd', (-w / 2 - .09, d * k, z + h / 2), (.10, .5, h * .96), 'goldp', .03))
        e = empty('bk', q); e.location = (x + rg.uniform(-.6, .6), y + rg.uniform(-.5, .5), 0); e.rotation_euler.z = math.radians(a); O.append(e); z += h
    return O
def cup(x, y):
    """tin mug with pencils, a brush and a ruler"""
    O = [lathe('mug', bezel([(0, 0), (3.5, 0), (3.6, .25), (3.55, 9.0), (3.72, 9.25), (3.40, 9.25), (3.32, .4), (0, .4)], 4, .06), 'mug', 90)]; rg = np.random.default_rng(2)
    for i, m in enumerate(('pcl1', 'pcl2', 'pcl3', 'pcl1', 'pcl2')):
        a = i * 1.27 + .4; b = V3((1.2 * math.cos(a), 1.2 * math.sin(a), .5)); t = V3((3.4 * math.cos(a + .5), 3.4 * math.sin(a + .5), 15.0 + rg.uniform(-1.5, 3))); u = (t - b).normalized(); L = (t - b).length; O += [cyl('p', b, b + u * (L - 1.6), .37, m, .03, 6)]
        c = lathe('con', [(0, 0), (.37, 0), (.09, 1.35), (0, 1.36)], 'woodp', 24, closed=False); c.matrix_world = Matrix.Translation(b + u * (L - 1.6)) @ u.to_track_quat('Z', 'Y').to_matrix().to_4x4(); O.append(c); O.append(cyl('ld', b + u * (L - .30), b + u * L, .085, 'iron', .02, 14))
    e = empty('cup', O); e.location = (x, y, 0); return e
V3 = Vector
def logo(z=9.6, r=.549, size=.50):
    """pad-printed name along the barrel, wrapped on the plastic, worn in places. returns the object, to be parented to the pen"""
    import subprocess; c = D.curves.new('lg', 'FONT'); c.body = 'the.dan.studio'; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.resolution_u = 6; f = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    if os.path.exists(f): c.font = D.fonts.load(f, check_existing=True)
    o = D.objects.new('lg', c); look.S.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = D.meshes.new_from_object(o.evaluated_get(dg)); D.objects.remove(o); import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.triangulate(b, faces=b.faces[:])
    for _ in range(2): bmesh.ops.subdivide_edges(b, edges=[e for e in b.edges if e.calc_length() > .06], cuts=1); bmesh.ops.triangulate(b, faces=b.faces[:])
    for v in b.verts: x, y = v.co.x, v.co.y; a = math.radians(270) + y / r; rr = float(np.interp(z - x, [q[1] for q in parts.OUT], [q[0] for q in parts.OUT])) + .0035; v.co = (rr * math.cos(a), rr * math.sin(a), z - x)
    b.to_mesh(me); b.free(); v = [tuple(q.co) for q in me.vertices]; fc = [tuple(p.vertices) for p in me.polygons]; return mesh('logo', v, fc, 'print', smooth=True)
# ---------- hand
LIB = os.environ.get('HLIB', '/tmp/hlib')
class Hand:
    """right hand of the library man, scaled to cm. aim(d, n): d = where the index finger points, n = where the back of the hand faces. put(p) brings the finger pad to p"""
    CURL = dict(index=(14, 18, 10), middle=(52, 62, 40), ring=(60, 70, 45), pinky=(62, 72, 45), thumb=(18, 12, 20))
    def __init__(s, side='r', curl=None, who='man', wrist=(0, 0, 0)):
        import hload; s.sd = side; before = set(D.objects); s.rig = rig = hload.load_character(who, LIB); s.root = empty('hand', []); rig.parent = s.root; rig.scale = (100,) * 3; s.kids = [o for o in D.objects if o not in before and o not in (rig, s.root)]
        for o in s.kids:
            if o.type != 'MESH' or not (o.name.endswith('body') or 'suit' in o.name): o.hide_render = o.hide_viewport = True; continue
            g = [x.index for x in o.vertex_groups if x.name.endswith('_' + side) and any(k in x.name for k in ('lowerarm', 'hand', 'index', 'middle', 'ring', 'pinky', 'thumb'))]; vg = o.vertex_groups.new(name='armonly')
            for v in o.data.vertices:
                w = sum(q.weight for q in v.groups if q.group in g)
                if w > .5: vg.add([v.index], 1.0, 'REPLACE')
            m = o.modifiers.new('armonly', 'MASK'); m.vertex_group = 'armonly'; o.modifiers.move(len(o.modifiers) - 1, 1)
            for q in o.modifiers:
                if q.type == 'SUBSURF': q.levels = q.render_levels = 2
        s.skin()
        for fn, a in {**s.CURL, **(curl or {})}.items():
            for k in range(3):
                b = rig.pose.bones[f'{fn}_0{k + 1}_{side}']; b.rotation_mode = 'XYZ'; b.rotation_euler = (math.radians(a[k]), 0, 0)
        b = rig.pose.bones['hand_' + side]; b.rotation_mode = 'XYZ'; b.rotation_euler = tuple(math.radians(x) for x in wrist); bpy.context.view_layer.update()
    def marks(s, o):
        """where things are on the skin, in cm of the rest pose: distance to both finger joints and to the tip, back / palm side, nail, place along the nail"""
        me = o.data; n = len(me.vertices); co = np.empty(n * 3, np.float32); kb = o.shape_key_add(name='mixnow', from_mix=True) if me.shape_keys else None; (kb.data if kb else me.vertices).foreach_get('co', co)
        if kb: o.shape_key_remove(kb)
        mw = np.array(s.rig.matrix_world.inverted() @ o.matrix_world); co = (co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]) * 100; me.calc_loop_triangles(); tr = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', tr); tr = tr.reshape(-1, 3); fn = np.cross(co[tr[:, 1]] - co[tr[:, 0]], co[tr[:, 2]] - co[tr[:, 0]]); no = np.zeros((n, 3)); [np.add.at(no, tr[:, k], fn) for k in range(3)]; no /= np.linalg.norm(no, axis=1, keepdims=True) + 1e-9; gi = {g.index: g.name for g in o.vertex_groups}; own = np.zeros(n, int) - 1; best = np.zeros(n); nl = np.zeros(n, np.float32); F = ('index', 'middle', 'ring', 'pinky', 'thumb')
        for v in me.vertices:
            for g in v.groups:
                q = gi[g.group]
                if q == 'fingernails': nl[v.index] = g.weight
                for k, f in enumerate(F):
                    if q.startswith(f) and q.endswith('_' + s.sd) and g.weight > best[v.index]: best[v.index] = g.weight; own[v.index] = k
        A_ = {k: np.full(n, 9, np.float32) for k in ('dip', 'pip', 'tipd')}; dor = np.zeros(n, np.float32); nu = np.zeros(n, np.float32); B = s.rig.data.bones; P = lambda q: np.array(q) * 100
        for k, f in enumerate(F):
            m = own == k; j2, j3, e = P(B[f'{f}_02_{s.sd}'].head_local), P(B[f'{f}_03_{s.sd}'].head_local), P(B[f'{f}_03_{s.sd}'].tail_local); u = (e - j3) / np.linalg.norm(e - j3); w = (j3 - j2) / np.linalg.norm(j3 - j2); q = m & (nl > .5)
            if not q.any(): continue
            c = co[q].mean(0); d = c - j3; d -= u * d.dot(u); d /= np.linalg.norm(d); t = co[m] @ u; far = t.max(); A_['dip'][m] = (co[m] - j3) @ u; A_['pip'][m] = (co[m] - j2) @ w; A_['tipd'][m] = far - t; dor[m] = no[m] @ d; z = co[q] @ u; nu[q] = (z - z.min()) / (z.max() - z.min())
        for k, a in (('dip', A_['dip']), ('pip', A_['pip']), ('tipd', A_['tipd']), ('dor', dor), ('nail', nl), ('nu', nu)): q = me.attributes.new('h_' + k, 'FLOAT', 'POINT'); q.data.foreach_set('value', a)
        q = me.attributes.new('h_rest', 'FLOAT_VECTOR', 'POINT'); q.data.foreach_set('vector', co.astype(np.float32).ravel()); s.co = co
    def skin(s):
        """a real finger, after photographs: pink tip, red knuckles, tan between them; folds over both joints, a net of fine lines on the back, ridges on the pad, a nail with moon and free edge"""
        for o in s.kids:
            if o.hide_render or not o.name.endswith('body'): continue
            s.marks(o); m = o.material_slots[0].material = o.material_slots[0].material.copy(); g = next(n for n in m.node_tree.nodes if n.type == 'GROUP'); im = next(n.image for n in g.node_tree.nodes if n.type == 'TEX_IMAGE' and 'diffuse' in n.image.name); m.node_tree.nodes.clear(); n = look.NT(m); A1 = lambda k: n.attr('h_' + k); X = n.m
            v = n.attr('h_rest', True); base = n('ShaderNodeTexImage', image=im); n.link(n('ShaderNodeUVMap').outputs[0], base.inputs[0]); dip, pip, tip, nail, nu = (A1(k) for k in ('dip', 'pip', 'tipd', 'nail', 'nu')); back = n.ramp(A1('dor'), -.15, .35); palm = X('SUBTRACT', 1.0, back); w1 = X('MULTIPLY', X('SUBTRACT', n.noise(v, 2.4, 3, .6), .5), .24); w2 = X('MULTIPLY', X('SUBTRACT', n.noise(v, 6, 1, .5), .5), .05); wob = X('ADD', w1, w2); H = 0
            def fold(x, at_, w, d, mask):          # one crease across the finger, wandering and broken
                nonlocal H
                q = X('ABSOLUTE', X('SUBTRACT', X('ADD', x, wob), at_)); H = X('ADD', H, X('MULTIPLY', X('MULTIPLY', n.ramp(q, w, 0), d), X('MULTIPLY', mask, n.ramp(n.noise(v, 3.0 + 5 * abs(at_), 2), .32, .52, .35, 1))))
            for at_, w, d in ((-.30, .045, .5), (-.17, .055, .8), (-.03, .060, 1.0), (.10, .050, .8), (.22, .040, .5)): fold(dip, at_, w, d, back)
            for at_, w, d in ((-.52, .05, .45), (-.36, .06, .75), (-.20, .07, 1.0), (-.04, .07, 1.0), (.12, .065, .9), (.28, .055, .6), (.44, .045, .4)): fold(pip, at_, w, d, back)
            for x in (dip, pip): fold(x, .0, .06, 1.0, palm); fold(x, .14, .04, .5, palm)
            net = n('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE', i={'Scale': 11.0}); mp = n('ShaderNodeVectorMath', operation='ADD', i={0: v, 1: n.sc(n('ShaderNodeTexNoise', i={'Scale': 4.0, 'Detail': 2, 'Vector': v}).outputs['Color'], (.10, .10, .10))}).outputs[0]; n.link(mp, net.inputs['Vector']); L = n.ramp(net.outputs['Distance'], .10, 0); ne2 = n('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE', i={'Scale': 25.0}); n.link(mp, ne2.inputs['Vector']); L2 = n.ramp(ne2.outputs['Distance'], .12, 0); skin_ = X('SUBTRACT', 1.0, n.ramp(nail, .35, .65))
            tp = s.rig.data.bones['index_03_' + s.sd].tail_local * 100; rel = n('ShaderNodeVectorMath', operation='SUBTRACT', i={0: v, 1: tuple(tp)}).outputs[0]; wa = n('ShaderNodeTexWave', wave_type='RINGS', rings_direction='SPHERICAL', i={'Scale': 7.6, 'Distortion': 3.0, 'Detail': 1.0, 'Detail Scale': .35}); n.link(rel, wa.inputs['Vector']); ri = X('MULTIPLY', wa.outputs['Fac'], X('MULTIPLY', palm, n.ramp(tip, 2.2, 1.4))); po = n('ShaderNodeTexVoronoi', i={'Scale': 17.0}); n.link(v, po.inputs['Vector']); pore = X('MULTIPLY', n.ramp(po.outputs['Distance'], .22, .05), back)
            red = X('MAXIMUM', n.ramp(tip, 2.3, .7), X('MULTIPLY', back, X('MAXIMUM', n.ramp(X('ABSOLUTE', X('ADD', dip, wob)), .55, .10, 0, .5), n.ramp(X('ABSOLUTE', X('ADD', pip, wob)), .75, .15, 0, .62)))); mot = n.ramp(n.noise(v, 2.6, 4, .65), .34, .68); bl = n.ramp(n.noise(v, 7.5, 3, .7), .52, .72)
            c = n.mix(1.0, base.outputs[0], (1.14, 1.20, 1.24), blend='MULTIPLY'); c = n.mix(X('MULTIPLY', red, .85), c, n.mix(1.0, c, (1.10, .72, .70), blend='MULTIPLY')); c = n.mix(1.0, c, n.mix(mot, (.88, .80, .76), (1.07, 1.07, 1.04)), blend='MULTIPLY'); c = n.mix(X('MULTIPLY', bl, .30), c, n.mix(1.0, c, (1.05, .70, .66), blend='MULTIPLY')); c = n.mix(X('MULTIPLY', H, .55), c, n.mix(1.0, c, (.60, .43, .38), blend='MULTIPLY')); c = n.mix(X('MULTIPLY', X('ADD', X('MULTIPLY', L, .6), X('MULTIPLY', L2, .4)), .40), c, n.mix(1.0, c, (.62, .42, .36), blend='MULTIPLY')); c = n.mix(X('MULTIPLY', pore, .18), c, (.30, .13, .08))
            s.pr = n('ShaderNodeValue'); s.pr.outputs[0].default_value = 0; cp = n('ShaderNodeVectorMath', operation='LENGTH', i={0: rel}).outputs['Value']; c = n.mix(X('MULTIPLY', s.pr.outputs[0], n.ramp(cp, .75, .15, 0, .65)), c, (.86, .66, .50)); c = n.mix(X('MULTIPLY', s.pr.outputs[0], X('MULTIPLY', n.ramp(cp, .55, .85), n.ramp(cp, 1.7, .9, 0, .5))), c, n.mix(1.0, c, (1.05, .58, .52), blend='MULTIPLY'))
            rd = n('ShaderNodeTexNoise', i={'Scale': 1.0, 'Detail': 2}); n.link(n.sc(n('ShaderNodeUVMap').outputs[0], (1400, 1400, 1)), rd.inputs['Vector']); moon = n.ramp(X('ADD', nu, X('MULTIPLY', X('SUBTRACT', n.noise(v, 6, 2), .5), .10)), .30, .16); edge = n.ramp(X('ADD', nu, X('MULTIPLY', X('SUBTRACT', n.noise(v, 14, 2), .5), .05)), .86, .91); nc = n.mix(n.noise(v, 7, 3), (.62, .30, .25), (.74, .42, .35)); nc = n.mix(X('MULTIPLY', moon, .7), nc, (.80, .58, .50)); nc = n.mix(X('MULTIPLY', edge, .85), nc, (.76, .68, .55)); rim = X('MULTIPLY', n.ramp(nail, .15, .45), n.ramp(nail, .85, .55)); c = n.mix(n.ramp(nail, .45, .60), c, nc); c = n.mix(X('MULTIPLY', rim, .55), c, (.30, .11, .08))
            h = X('SUBTRACT', X('SUBTRACT', X('SUBTRACT', X('MULTIPLY', n.noise(v, 30, 3, .6), .35), X('MULTIPLY', L, .55)), X('MULTIPLY', L2, .30)), X('MULTIPLY', pore, .5)); h = X('MULTIPLY', X('ADD', X('ADD', h, X('MULTIPLY', ri, .8)), X('MULTIPLY', n.noise(v, 6, 3), .8)), skin_); b1 = n('ShaderNodeBump', i={'Strength': .8, 'Distance': .011}); n.link(h, b1.inputs['Height']); b2 = n('ShaderNodeBump', i={'Strength': .9, 'Distance': .030}); n.link(X('SUBTRACT', X('MULTIPLY', H, -1.0), X('MULTIPLY', rim, .5)), b2.inputs['Height']); n.link(b1.outputs[0], b2.inputs['Normal'])
            oil = n.ramp(n.noise(v, 3.3, 4, .6), .35, .68, .40, .62); ro = n.mix(n.ramp(nail, .45, .6), X('ADD', oil, X('MULTIPLY', H, .12)), X('ADD', .24, X('MULTIPLY', rd.outputs[0], .14)), 'FLOAT'); b = n('ShaderNodeBsdfPrincipled', i={'Specular IOR Level': .42, 'Subsurface Weight': .85, 'Subsurface Radius': (1.0, .32, .16), 'Subsurface Scale': .11}); [n.link(x, b.inputs[y]) for x, y in ((c, 'Base Color'), (ro, 'Roughness'), (b2.outputs[0], 'Normal'))]; look.out(n, b.outputs[0])
    def bone(s, n, tail=False): b = s.rig.pose.bones[f'{n}_{s.sd}']; return s.rig.matrix_world @ (b.tail if tail else b.head)
    def aim(s, d, n):
        s.root.matrix_world = Matrix(); bpy.context.view_layer.update(); a, b, c = s.bone('index_01'), s.bone('index_03', True), s.bone('pinky_01'); u = (b - a).normalized(); w = (c - a); w = (w - u * w.dot(u)).normalized(); k = u.cross(w) * (1 if s.sd == 'r' else -1)
        U = Vector(d).normalized(); N = Vector(n); N = (N - U * N.dot(U)).normalized(); Wd = N.cross(U) * (1 if s.sd == 'r' else -1); src = Matrix((u, w, k)).transposed(); dst = Matrix((U, Wd, N)).transposed(); s.R = (dst @ src.transposed()).to_4x4(); s.root.matrix_world = s.R; bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get(); o = next(q for q in s.kids if q.name.endswith('body') and not q.hide_render); e = o.evaluated_get(dg); me = e.to_mesh(); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); mw = np.array(o.matrix_world); v = v @ mw[:3, :3].T + mw[:3, 3]; t = np.array(s.bone('index_03', True)); q = v[np.linalg.norm(v - t, axis=1) < 1.6]; s.low = q[np.argmin(q[:, 2])]; e.to_mesh_clear(); s.v = v
    def put(s, p, rx=0.0, ry=0.0): s.root.matrix_world = Matrix.Translation(Vector(p)) @ Euler((math.radians(rx), math.radians(ry), 0)).to_matrix().to_4x4() @ Matrix.Translation(-Vector(s.low.tolist())) @ s.R
