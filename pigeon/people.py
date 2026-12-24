# characters of the film: world-axis posing on top of a held stance, planted feet, hands that really hold things
from kit import *
import cast, act, hload, hface
from act import Arm, curl
def _face_forward():
    """the groom took 'forward' from the body, but a held stance turns the head a little: the hairline slid off one temple. Take it from the head itself."""
    import groom as G, inspect, textwrap; q = textwrap.dedent(inspect.getsource(G.Skull.__init__)); a = 'f = rig.matrix_world.to_3x3() @ Vector((0, -1, 0))'; assert a in q
    ns = dict(G.__dict__); exec(q.replace(a, 'f = s.hb.to_3x3() @ rig.data.bones[hn].matrix_local.to_3x3().inverted() @ Vector((0, -1, 0))'), ns); i0 = ns['__init__']
    def init(s, *k):
        i0(s, *k); th = np.pi * np.arange(s.NT)[:, None] / (s.NT - 1); ph = 2 * np.pi * np.arange(s.NP)[None] / s.NP; d = np.stack([np.sin(th) * np.sin(ph), np.sin(th) * np.cos(ph), np.cos(th) * np.ones_like(ph)], -1); az = np.degrees(np.arctan2(np.abs(d[..., 0]), d[..., 1])); hl = G.hairline((d * s.R[..., None]).reshape(-1, 3)).reshape(az.shape); s.M = np.maximum(s.M, np.clip(hl / .006, 0, 1) * (az < 84))          # the hair card stops short at the temples
    G.Skull.__init__ = init
    def hairline(p, recede=0.0, nz=0.0035): az = np.degrees(np.arctan2(np.abs(p[:, 0]), p[:, 1])); return p[:, 2] - np.interp(az, [0, 25, 42, 55, 66, 76, 84, 92, 180], [0.048, 0.051, 0.054, 0.043, 0.020, -0.008, -0.034, -0.05, -0.06]) - recede * 0.03 * np.clip(1 - az / 75, 0, 1) - nz * G.noise3(p[:, 0] * 170, p[:, 1] * 170, p[:, 2] * 170 + 3)
    G.hairline = hairline          # lower, fuller temples and sideburns
_face_forward()
def islands(me):
    """number of the loose piece each vertex belongs to"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; n = len(me.vertices); e = np.zeros(len(me.edges) * 2, int); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); return connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False)[1]
class Guy:
    def __init__(s, name, loc, yaw, hold=(0, 0), seed=1, **kw):
        # stance is made at the origin: turning first would twist the legs against the body
        s.t0 = 0.0; s.nm = name
        s.rig, s.sk, s.W = cast.load(name, (0, 0, 0), 0, seed=seed, **kw); r = s.rig; s.yaw = yaw; r.location = loc; r.rotation_euler = (0, 0, math.radians(yaw)); bpy.context.view_layer.update(); s.mw = r.matrix_world.copy(); s.pb = r.pose.bones; s.base = {b.name: b.matrix_basis.copy() for b in s.pb}; s.h = (s.mw @ s.pb['head'].tail).z - loc[2]; s.arms = {}; s.legs = {}
        for q in s.pb: q.rotation_mode = 'QUATERNION'
        for sd in 'lr':
            t = act.empty(f'{r.name}_ft_{sd}'); p = act.empty(f'{r.name}_kn_{sd}'); f = s.mw @ s.pb['foot_' + sd].matrix; t.rotation_mode = 'QUATERNION'; t.location = f.translation; t.rotation_quaternion = f.to_quaternion(); k = (s.mw @ s.pb['calf_' + sd].matrix).translation; p.location = k + s.mw.to_3x3() @ Vector((0, -1.2, 0))
            ik = s.pb['calf_' + sd].constraints.new('IK'); ik.target = t; ik.pole_target = p; ik.chain_count = 2; ik.use_stretch = False; c = s.pb['foot_' + sd].constraints.new('COPY_ROTATION'); c.target = t; s.legs[sd] = (t, p, ik, f.translation.copy()); best = None
            for a in range(-180, 180, 15): ik.pole_angle = math.radians(a); bpy.context.view_layer.update(); e = ((s.mw @ s.pb['calf_' + sd].matrix).translation - k).length; best = min(best or (9, 0), (e, a))
            ik.pole_angle = math.radians(best[1])
        s.shoes()
        if name == 'dafm': s.cap('casualsuit', .26); s.recolor('casualsuit', .56, top=(.115, .165, .235), k=.55)
    def shoes(s):
        """plain canvas shoes: no stripes, no maker's marks; light rubber sole"""
        for o in s.rig.children_recursive:
            if o.type != 'MESH' or 'shoes' not in o.name: continue
            hem = [min((q.matrix_world @ v.co).z for v in q.data.vertices) for q in s.rig.children_recursive if q.type == 'MESH' and 'suit' in q.name]
            if hem: import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if (o.matrix_world @ v.co).z > min(hem) + .045], context='VERTS'); bm.to_mesh(o.data); bm.free()          # the boot's tall shaft poked through the trousers when the knee bent
            z = np.array([(o.matrix_world @ v.co).z for v in o.data.vertices]); a = o.data.attributes.new('sole', 'FLOAT', 'POINT'); a.data.foreach_set('value', (z - z.min()).astype(np.float32))
            dk = s.rig.name.startswith('dafm') or getattr(s, 'nm', '') == 'dafm'; sh = 'shoeB' if dk else 'shoe'; c0, c1 = ((.105, .042, .016), (.165, .072, .030)) if dk else ((.055, .060, .070), (.095, .100, .110))
            if sh not in M: m, n = look.new(sh); uv = n('ShaderNodeTexCoord').outputs['Object']; wv = n.noise(uv, 400, 3, .6); c = n.mix(n.ramp(n.attr('sole'), .024, .027), (.52, .50, .45), n.mix(n.ramp(n.noise(uv, 30, 4), .35, .65), c0, c1)); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(uv, 14, 5, .7), .5, .7), .35), c, (.26, .19, .11)); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .85, 'Specular IOR Level': .2}); n.link(c, b.inputs['Base Color']); q = n('ShaderNodeBump', i={'Strength': .5, 'Distance': .001}); n.link(wv, q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); out(n, b.outputs[0], False)
            o.data.materials.clear(); o.data.materials.append(M[sh])
    def pores(s, k):
        """skin detail was tuned for faces; on a hand that fills the frame the same pores are far too big"""
        for o in s.rig.children_recursive:
            if o.type != 'MESH' or '.body' not in o.name: continue
            for m in {q.material for q in o.material_slots if q.material}:
                for t in [m.node_tree] + [q.node_tree for q in m.node_tree.nodes if q.type == 'GROUP']:
                    for q in t.nodes:
                        if q.type == 'BUMP' and abs(q.inputs['Distance'].default_value - .0009) < 2e-4 and not q.get('sf'): q.inputs['Strength'].default_value *= k; q['sf'] = 1
                        if q.type == 'TEX_VORONOI' and not q.get('sf'): q.inputs['Scale'].default_value *= 2.4; q['sf'] = 1
    def realskin(s, sides='lr', tone=(1.14, 1.20, 1.24)):
        """hands that fill the frame: folds, knuckles, pad ridges and nails (material of pen/world.py), one copy per hand"""
        import importlib.util, types; sp = importlib.util.spec_from_file_location('pen_world', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pen', 'world.py')); src = open(sp.origin).read(); i0 = src.index('class Hand:'); i1 = src.index('    def marks(s, o):'); i2 = src.index('    def bone(s, n, tail=False):'); pl = open(os.path.join(os.path.dirname(sp.origin), 'look.py')).read(); q = dict(bpy=bpy, Sock=bpy.types.NodeSocket); exec(pl[pl.index('class NT:'):pl.index('def new(name)')], q); ns = dict(bpy=bpy, np=np, math=math, D=D, M=M, look=types.SimpleNamespace(NT=q['NT'], out=lambda n, sh: out(n, sh, False))); src = src[i1:i2]
        if s.nm == 'dafm':          # nails that belong to darker skin
            for u, v in (('(.62, .30, .25)', '(.30, .145, .10)'), ('(.74, .42, .35)', '(.37, .20, .14)'), ('(.80, .58, .50)', '(.42, .27, .20)'), ('(.76, .68, .55)', '(.46, .36, .27)')): assert u in src; src = src.replace(u, v)
        exec('class H:\n' + src, ns)
        o = next(q for q in s.rig.children_recursive if q.type == 'MESH' and q.name.endswith('.body')); keep = [q.material for q in o.material_slots]
        for sd in sides:
            h = ns['H'](); h.sd = sd; h.rig = s.rig; h.kids = [o]; o.material_slots[0].material = keep[0]; h.skin(); m = o.material_slots[0].material; o.material_slots[0].material = keep[0]; m.name = 'hand_' + sd
            for a in ('h_dip', 'h_pip', 'h_tipd', 'h_dor', 'h_nail', 'h_nu', 'h_rest'): o.data.attributes[a].name = a + '_' + sd
            for q in m.node_tree.nodes:
                if q.type == 'BUMP': q.inputs['Distance'].default_value /= 100          # that scene is in centimetres
                if q.type == 'BSDF_PRINCIPLED': q.inputs['Subsurface Scale'].default_value /= 100
                if q.type == 'ATTRIBUTE' and q.attribute_name.startswith('h_'): q.attribute_name += '_' + sd
            o.data.materials.append(m); k = len(o.data.materials) - 1; gi = {g.index for g in o.vertex_groups if g.name.endswith('_' + sd) and any(x in g.name for x in ('lowerarm', 'upperarm', 'hand', 'index', 'middle', 'ring', 'pinky', 'thumb'))}; w = np.array([sum(e.weight for e in v.groups if e.group in gi) for v in o.data.vertices])
            for f in o.data.polygons:
                if f.material_index == 0 and min(w[i] for i in f.vertices) > .5: f.material_index = k
    def cap(s, part, hi):
        """no glaring white patches in a clothes photo"""
        for o in s.rig.children_recursive:
            if part in o.name:
                for m in {q.material for q in o.material_slots if q.material}: n = NT(m); b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); src = b.inputs['Base Color'].links[0].from_socket; n.link(n.mix(1.0, src, (hi, hi * 1.05, hi * 1.15), blend='DARKEN'), b.inputs['Base Color'])
    def w(s, p): return s.mw @ Vector(p)                                         # character space (x left, -y forward, z up) -> world
    def d(s, p): return s.mw.to_3x3() @ Vector(p)
    def pose(s, keys):
        """keys: (time, {bone: (rx, ry, rz)}, (pelvis offset)); rotations are degrees about the character's own axes: +x = bend forward, +z = turn left"""
        R3 = s.mw.to_3x3(); inv = s.mw.inverted()
        for t, rot_, *off in keys:
            f = 1 + (t + s.t0) * 30
            for q in ('pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head', 'clavicle_l', 'clavicle_r', 'upperarm_l', 'upperarm_r', 'lowerarm_l', 'lowerarm_r'):
                b = s.pb[q]; b.matrix_basis = s.base[q]; bpy.context.view_layer.update(); m = s.mw @ b.matrix; tr = m.translation.copy()
                if q in rot_: e = R3 @ Euler([math.radians(a) for a in rot_[q]]).to_matrix() @ R3.inverted(); m = e.to_4x4() @ Matrix.Translation(-tr) @ m; m = Matrix.Translation(tr) @ m
                if q == 'pelvis' and off: m.translation = tr + R3 @ Vector(off[0])
                b.matrix = inv @ m
                if q in rot_ or q in ('pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head'): b.keyframe_insert('rotation_quaternion', frame=f); b.keyframe_insert('location', frame=f) if q == 'pelvis' else None
    def step(s, side, keys):
        """keys: (time, dx, dy, dz) of the ankle from its rest place, character space"""
        t, p, ik, r0 = s.legs[side]
        for tm, *o in keys: t.location = r0 + s.d(o); t.keyframe_insert('location', frame=1 + (tm + s.t0) * 30)
    def arm(s, side, keys):
        """keys: (time, wrist, fingers dir, palm dir, elbow hint, influence) in world space"""
        a = s.arms.get(side) or Arm(s.rig, side); s.arms[side] = a
        for t, w, f, n, e, *i in keys: a.key(1 + (t + s.t0) * 30, Vector(w), f, n, Vector(e), *(i or [1.0]))
        return a
    def stick(s, side, keys, elbow=None):
        """hold a stick / torch: (time, wrist, point it aims at) in world space; the hand turns as a fist around it"""
        K, Q = [], []; sh, el0, wr0 = [Vector(s.pt(f'{q}_{side}')) for q in ('upperarm', 'lowerarm', 'hand')]; la, lb = (el0 - sh).length, (wr0 - el0).length
        for t, w, aim, *e in keys: w = Vector(w); d = (Vector(aim) - w).normalized(); h = Vector(e[0]) if e else s.w(elbow or ((-.62 if side == 'r' else .62), .25, .95)); v = w - sh; L = min(v.length, (la + lb) * .999); v.normalize(); x = (la * la - lb * lb + L * L) / (2 * L); o = h - sh; o = (o - v * o.dot(v)).normalized(); Q.append((t, w, d, h, (w - (sh + v * x + o * math.sqrt(max(0, la * la - x * x)))).normalized()))
        A = [math.degrees(q[4].angle(q[2])) for q in Q]; s.beta = B = max(0, min(44, 90 - (min(A) + max(A)) / 2)); sb, cb = math.sin(math.radians(B)), math.cos(math.radians(B))          # the stick lies diagonally across the palm, as in a real fist, so the wrist hardly has to bend
        for t, w, d, h, fa in Q: q = Vector((0, 0, -1)) if abs(d.z) < .93 else -s.d((0, 1, 0)); q = (q - d * q.dot(d)).normalized(); u = fa - d * fa.dot(d); u = (u + q * .35).normalized(); f = u * cb + d * sb; ac = (d - f * d.dot(f)).normalized(); K.append((t, w, f, f.cross(ac) * (1 if side == 'l' else -1), h))
        return s.arm(side, K)
    def grip(s, side, amt, thumb=None, t=0, spread=0): curl(s.rig, side, amt, 1 + (t + s.t0) * 30, thumb, spread)
    def fingers(s, side, d, t=0, spread=0):
        """one curl value per finger (or a triple, one per joint), e.g. dict(index=0, middle=85)"""
        for fn in ('thumb', 'index', 'middle', 'ring', 'pinky'):
            q = d.get(fn, 40)
            for i in range(1, 4): b = s.pb[f'{fn}_0{i}_{side}']; b.rotation_mode = 'XYZ'; b.rotation_euler = (math.radians(q[i - 1] if isinstance(q, tuple) else q), 0, math.radians(spread * {'index': -1, 'middle': -.2, 'ring': .5, 'pinky': 1.2}.get(fn, 0)) if i == 1 else 0); b.keyframe_insert('rotation_euler', frame=1 + (t + s.t0) * 30)
    def tips(s, side, t, names=('thumb', 'index')):
        look.S.frame_set(int(1 + (t + s.t0) * 30)); bpy.context.view_layer.update(); return [s.pt(f'{n}_03_{side}', True) for n in names]
    def fix(s, side, objs, t=0):
        """objects already placed in the world at time t stay with the hand from there on"""
        look.S.frame_set(int(1 + (t + s.t0) * 30)); bpy.context.view_layer.update()
        for o in objs: m = o.matrix_world.copy(); o.parent = s.rig; o.parent_type = 'BONE'; o.parent_bone = 'hand_' + side; o.matrix_world = m
        bpy.context.view_layer.update()
    def face(s, keys): [hface.key(s.rig, 1 + (t + s.t0) * 30, v) for t, v in keys]
    def hold(s, side, objs, t, axis_len=0.0, off=(.085, .028), flip=1):
        """fix objects (built along +Z with the grip at the origin) into the closed hand at time t: they lie across the palm, thumb side = +Z"""
        look.S.frame_set(int(1 + (t + s.t0) * 30)); bpy.context.view_layer.update(); a = s.arms[side]; dg = bpy.context.evaluated_depsgraph_get(); q = s.rig.evaluated_get(dg); hb = q.pose.bones['hand_' + side]; hm = s.rig.matrix_world @ hb.matrix; mid = s.rig.matrix_world @ q.pose.bones['middle_01_' + side].head; y = (mid - hm.translation).normalized(); ix = s.rig.matrix_world @ q.pose.bones['index_01_' + side].head; pk = s.rig.matrix_world @ q.pose.bones['pinky_01_' + side].head; z = (ix - pk); z = (z - y * z.dot(y)).normalized() * flip; n = y.cross(ix - pk) * (1 if side == 'l' else -1); n.normalize(); c = hm.translation + y * off[0] + n * off[1]; bt = math.radians(getattr(s, 'beta', 0)); z, y = z * math.cos(bt) + y * math.sin(bt) * flip, y * math.cos(bt) - z * math.sin(bt) * flip; x = y; yy = z.cross(x); Mx = Matrix((x, yy, z)).transposed().to_4x4(); Mx.translation = c
        for o in objs: L = o.matrix_basis.copy(); o.parent = s.rig; o.parent_type = 'BONE'; o.parent_bone = 'hand_' + side; o.matrix_world = Mx @ L
        bpy.context.view_layer.update(); return Mx
    def recolor(s, part, z0, top=None, bottom=None, k=.9, cre=.45):
        """dye the clothes above / below a height (share of the body) without losing folds and weave"""
        o = [q for q in s.rig.children_recursive if part in q.name][0]; me = o.data; zz = np.array([(o.matrix_world @ v.co).z - s.mw.translation.z for v in me.vertices]) / s.h; isl = islands(me); up_ = (np.array([zz[isl == k].max() for k in range(isl.max() + 1)]) > .72)[isl]; up_ = up_ if up_.any() and not up_.all() else zz > z0; a = me.attributes.new('up', 'FLOAT', 'POINT'); a.data.foreach_set('value', up_.astype(np.float32))         # the shirt is its own piece of cloth: dye it down to the hem
        for m in {q.material for q in o.material_slots if q.material}:
            n = NT(m); b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); src = b.inputs['Base Color'].links[0].from_socket; g = hsv(n, src, .5, 0, 1); up = n.attr('up')
            for c, f in ((top, up), (bottom, n.m('SUBTRACT', 1, up))):
                if c: src = n.mix(n.m('MULTIPLY', f, k), src, n.mix(1.0, n.mix(.55, g, (.5, .5, .5)), tuple(2 * x for x in c), blend='MULTIPLY'))
            uv = n('ShaderNodeTexCoord').outputs['UV']; wv = tx(n, uv, 'Fabric086_disp', .055, True, flat=True); src = n.mix(1.0, src, n.mix(wv, (.62, .62, .64), (1.22, 1.2, 1.16)), blend='MULTIPLY'); ob = n('ShaderNodeTexCoord').outputs['Generated']; mp = n('ShaderNodeMapping', i={'Scale': (1, 1, 1)}); n.link(ob, mp.inputs[0]); fo = n.noise(mp.outputs[0], 4.2, 3, .5, .35); m2 = n('ShaderNodeMapping', i={'Scale': (1.0, 1.0, .42), 'Rotation': (0, .5, .3)}); n.link(ob, m2.inputs[0]); w1 = n.noise(m2.outputs[0], 6.5, 2, .4, 1.6); cr = n.m('POWER', n.m('SUBTRACT', 1.0, n.m('MULTIPLY', n.m('ABSOLUTE', n.m('SUBTRACT', w1, .5)), 4.0)), 3.0); cr = n.m('MULTIPLY', n.m('MAXIMUM', cr, 0), n.ramp(n.noise(ob, 3.1, 2), .38, .62)); fo = n.m('ADD', fo, n.m('MULTIPLY', cr, .16)); src = n.mix(n.m('MULTIPLY', cr, .12), src, n.mix(1.0, src, (1.7, 1.5, 1.5), blend='MULTIPLY')); src = n.mix(n.m('MULTIPLY', n.ramp(n.noise(ob, 5.5, 5, .65), .55, .78), .14), src, (.30, .19, .10))       # creases that catch the light, dust
            n.link(src, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .92; [n.l.remove(l) for l in list(b.inputs['Roughness'].links)]; old = b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].links else None; q1 = n('ShaderNodeBump', i={'Strength': cre, 'Distance': .055}); n.link(fo, q1.inputs['Height']); q2 = n('ShaderNodeBump', i={'Strength': .6, 'Distance': .0016}); n.link(wv, q2.inputs['Height']); n.link(q1.outputs[0], q2.inputs['Normal']); n.link(old, q1.inputs['Normal']) if old else None; n.link(q2.outputs[0], b.inputs['Normal'])
    def pt(s, bone, tail=False):
        q = s.rig.evaluated_get(bpy.context.evaluated_depsgraph_get()).pose.bones[bone]; return np.array(s.rig.matrix_world @ (q.tail if tail else q.head))
def rest_points(rig):
    """all body and clothes points in the rest pose, with the bone that rules each one"""
    P, B = [], []; iv = rig.matrix_world.inverted()
    for o in rig.children_recursive:
        if o.type != 'MESH' or not any(k in o.name for k in ('.body', 'suit', 'shirt', 'pants', 'shoes')): continue
        mx = iv @ o.matrix_world; gn = [q.name for q in o.vertex_groups]
        for v in o.data.vertices:
            if v.groups: q = max(v.groups, key=lambda e: e.weight * (gn[e.group] in rig.data.bones)); P.append(tuple(mx @ v.co)); B.append(gn[q.group])
    return np.array(P), np.array(B)
def robe(g, mat, seed=1, hood=True, belt='rope'):
    """the watchman's wool tunic, rope and hooded cape: cloth that was really dropped and gathered (robesim.py), skinned to the same bones, with worn, thready edges"""
    from scipy.sparse import coo_matrix, diags; from scipy.spatial import cKDTree
    rig = g.rig; q = np.load(D0 + '/robe.npz'); k = g.h / float(q['h']); P, B = rest_points(rig); B = np.array([('lowerarm_' + b[-1]) if b.startswith(('hand', 'thumb', 'index', 'middle', 'ring', 'pinky')) else b for b in B]); names = sorted(set(B)); ix = {b: i for i, b in enumerate(names)}; bi = np.array([ix[b] for b in B]); rg = np.random.default_rng(seed); R_ = []
    def adj(n, F): e = np.array([(p[i], p[(i + 1) % len(p)]) for p in F for i in range(len(p))]); A = coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); A.data[:] = 1; return diags(1 / np.maximum(1, A.sum(1).A1)) @ A
    def rim(F): from collections import Counter; c = Counter(tuple(sorted((p[i], p[(i + 1) % len(p)]))) for p in F for i in range(len(p))); return [e for e, n in c.items() if n == 1]
    def skin(name, v, F, W, m_, th=0):
        o = poly(name, v, F, m_); o.parent = rig; a = o.data.attributes.new('hem', 'FLOAT', 'POINT'); a.data.foreach_set('value', (v[:, 2] / g.h).astype(np.float32))
        for i, b in enumerate(names):
            u = np.nonzero(W[:, i] > .004)[0]
            if len(u): vg = o.vertex_groups.new(name=b); [vg.add([int(x)], float(W[x, i]), 'REPLACE') for x in u]
        if th: z = o.modifiers.new('s', 'SOLIDIFY'); z.thickness = th; z.offset = 1
        z = o.modifiers.new('a', 'ARMATURE'); z.object = rig; z = o.modifiers.new('sub', 'SUBSURF'); z.levels = 0; z.render_levels = 1 if th else 0; o.data.shade_smooth(); R_.append(o); return o
    def threads(v, F, W, keep):
        L, ws = [], []
        for a, b in rim(F):
            if not keep(v[a]): continue
            for _ in range(int(rg.integers(3, 7))): u = rg.random(); p = v[a] * (1 - u) + v[b] * u; l = rg.uniform(.006, .020) * (2.0 if rg.random() < .10 else 1); d = V(*(rg.normal(size=2) * .45), -1.0); c = np.array([p + V(0, 0, .004), p + d * l * .5, p + d * l + V(*(rg.normal(size=2) * .004), 0)]); L.append(tube(c, [.0011, .0009, .0005], 4, False)); ws.append(np.repeat(W[a:a + 1], 12, 0))
        vv, ff = merge(L); skin('threads', vv, ff, np.vstack(ws), mat)
    v = q['tv'].astype(float) * k; F = [tuple(int(x) for x in p if x >= 0) for p in q['tf']]; A = adj(len(v), F); nn = cKDTree(P).query(v, k=10)[1]; W = np.zeros((len(v), len(names)))
    for c in range(10): np.add.at(W, (np.arange(len(v)), bi[nn[:, c]]), .1)
    low = np.clip((.52 - v[:, 2] / g.h) / .10, 0, 1)[:, None] * .55; W = W * (1 - low); W[:, ix['pelvis']] += low[:, 0]
    for _ in range(9): W = .3 * W + .7 * (A @ W)
    skin('robe', v, F, W, mat, .004); threads(v, F, W, lambda p: p[2] < .80 * g.h)
    if belt:
        z0 = .605 * g.h; q0 = v[(np.abs(v[:, 2] - z0) < .012) & (np.abs(v[:, 0]) < .24)]; cy = np.median(q0[:, 1]); a = np.arctan2(q0[:, 1] - cy, q0[:, 0]); r = np.hypot(q0[:, 0], q0[:, 1] - cy); a2 = np.linspace(0, 2 * np.pi, 90); from scipy.ndimage import gaussian_filter1d as gf; ro = np.array([r[np.abs((a - x + np.pi) % (2 * np.pi) - np.pi) < .16].max() for x in a2 - np.pi]); ro = gf(ro, 2, mode='wrap') + .004; a2 = a2 - np.pi; bl = []
        for j in range(2): bl.append(tube(np.stack([ro * np.cos(a2), cy + ro * np.sin(a2), z0 - .008 + .016 * j + .004 * np.sin(3 * a2 + j)], -1), .0085, 8, False, 40))
        fy = cy - ro[np.abs(a2 + np.pi / 2).argmin()] - .010
        for j, (dx, l) in enumerate(((-.02, .34), (.025, .27))): z = np.linspace(0, 1, 12); bl.append(tube(np.stack([.03 + dx * z, fy - .022 * np.sin(np.pi * z * .8) - .03 * z, z0 - l * z], -1), [.008] * 10 + [.013, .010], 8, True, 20))
        bv, bf = merge(bl); Wb = np.zeros((len(bv), len(names))); Wb[:, ix['spine_01']] = Wb[:, ix['pelvis']] = .5; skin('rope', bv, bf, Wb, 'rope')
    if hood:
        v = q['hv'].astype(float) * k; F = [tuple(int(x) for x in p) for p in q['hf']]; A = adj(len(v), F); edge = np.zeros(len(v), bool); edge[np.array(rim(F)).ravel()] = True; hd_ = np.clip((v[:, 2] / g.h - .84) / .05, 0, 1) * ~edge
        for _ in range(16): v = v + (.6 * hd_ + .10 * ~edge)[:, None] * (A @ v - v)          # comb-like pleats at the back of the head melt into a few soft ones
        u = np.clip((v[:, 2] / g.h - .865) / .05, 0, 1); near = cKDTree(P).query(v, k=1)[1]; W = np.zeros((len(v), len(names))); W[:, ix['head']] += u; W[:, ix['neck_01']] += (1 - u) * .15; W[:, ix['spine_03']] += (1 - u) * .45; np.add.at(W, (np.arange(len(v)), bi[near]), (1 - u) * .40)
        for _ in range(8): W = .3 * W + .7 * (A @ W)
        skin('cape', v, F, W, mat, .005); threads(v, F, W, lambda p: p[2] < .84 * g.h)
    for o in rig.children_recursive:
        if any(p in o.name for p in ('suit', 'pants')): o.hide_render = True
        if hood and any(p in o.name for p in ('hair', 'short02')): o.hide_render = True
        if 'shoes' in o.name: o.data.materials.clear(); o.data.materials.append(M['sandal'])
    return R_
def wornwool():
    """undyed homespun: uneven yarn, faded where it rubs, dark and muddy toward the hem"""
    m = M['wool']; n = NT(m); b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); c = b.inputs['Base Color'].links[0].from_socket; v = coord(n, 'rest'); st = n('ShaderNodeMapping', i={'Scale': (1, 1, .22)}); n.link(v, st.inputs[0]); c = n.mix(1.0, c, n.mix(n.ramp(n.noise(st.outputs[0], 130, 3, .6), .35, .65), (.88, .88, .89), (1.10, 1.08, 1.05)), blend='MULTIPLY'); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, 5.5, 5, .62, .8), .52, .72), .45), c, n.mix(1.0, c, (1.7, 1.55, 1.35), blend='MULTIPLY'))
    # coarse homespun: thick uneven yarns both ways, big enough to read from three metres
    W_ = []
    for sc in ((.16, 1, 1), (1, 1, .13)): mp = n('ShaderNodeMapping', i={'Scale': sc}); n.link(v, mp.inputs[0]); W_.append(n.noise(mp.outputs[0], 150, 3, .55))
    wv = n.m('MULTIPLY', n.m('ADD', W_[0], W_[1]), .5); bp = next(q for q in m.node_tree.nodes if q.type == 'BUMP'); h0 = bp.inputs['Height'].links[0].from_socket; n.link(n.m('ADD', h0, n.m('MULTIPLY', wv, 1.5)), bp.inputs['Height']); c = n.mix(1.0, c, n.mix(n.ramp(wv, .40, .60), (.66, .65, .64), (1.28, 1.25, 1.20)), blend='MULTIPLY'); h = n.m('ADD', n.attr('hem'), n.m('MULTIPLY', n.m('SUBTRACT', n.noise(v, 9, 5, .65), .5), .22)); c = n.mix(n.m('MULTIPLY', n.ramp(h, .24, .05), .75), c, (.040, .027, .017)); n.link(c, b.inputs['Base Color'])
def robemats(): plain('sandal', (.10, .045, .02), .7, sc=40, kind='obj'); scan('wool', 'Fabric086', .085, 'rest', tint=(.50, .30, .165), sat=.40, val=.80, bump=1.0, dist=.0042, dirt=(.075, .048, .028), dk=.6, dsc=.35, sheen=.12); wornwool(); scan('linen', 'Fabric085', .16, 'rest', tint=(2.2, 1.9, 1.45), sat=.12, bump=1.0, dist=.004, dirt=(.16, .11, .07), dk=.5, dsc=.8); scan('rope', 'Fabric086', .03, 'rest', tint=(1.1, .8, .45), sat=.5, bump=1, dist=.002)
def torch(L=.62, seed=3):
    """stick through the fist, head wrapped in pitch-soaked cloth; grip at the origin, +Z = burning end"""
    from world import log
    o = log((0, 0, -.16), (0, 0, L), .0155, seed, k=16, crook=.012); g = np.random.default_rng(seed); q = [o]
    for i in range(3):
        t = np.linspace(0, 1, 90); a = t * 2 * np.pi * 5 + i * 2.1; r = .024 + .012 * np.sin(np.pi * t) + .004 * i; P = np.stack([r * np.cos(a), r * np.sin(a), L - .12 + .135 * t + .006 * np.sin(9 * t + i)], -1); v, f = tube(P, np.array([[.0045 if abs(math.sin(x)) < .5 else .013 for x in np.linspace(0, 2 * np.pi, 8, endpoint=False)]] * 90) * (1 + .15 * pn(t[:, None] * 9, np.arange(8)[None] * .7 + i)), 8); q.append(poly('wrap', v, f, 'rag'))
    return q
def ragmat(): scan('rag', 'Fabric086', .10, 'rest', tint=(.55, .42, .28), dirt=(.02, .014, .010), dk=.9, dsc=.6, bump=.8, dist=.002, haze=False)
