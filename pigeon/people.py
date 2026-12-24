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
        s.t0 = 0.0
        s.rig, s.sk, s.W = cast.load(name, (0, 0, 0), 0, seed=seed, **kw); r = s.rig; s.yaw = yaw; r.location = loc; r.rotation_euler = (0, 0, math.radians(yaw)); bpy.context.view_layer.update(); s.mw = r.matrix_world.copy(); s.pb = r.pose.bones; s.base = {b.name: b.matrix_basis.copy() for b in s.pb}; s.h = (s.mw @ s.pb['head'].tail).z - loc[2]; s.arms = {}; s.legs = {}
        for q in s.pb: q.rotation_mode = 'QUATERNION'
        for sd in 'lr':
            t = act.empty(f'{r.name}_ft_{sd}'); p = act.empty(f'{r.name}_kn_{sd}'); f = s.mw @ s.pb['foot_' + sd].matrix; t.rotation_mode = 'QUATERNION'; t.location = f.translation; t.rotation_quaternion = f.to_quaternion(); k = (s.mw @ s.pb['calf_' + sd].matrix).translation; p.location = k + s.mw.to_3x3() @ Vector((0, -1.2, 0))
            ik = s.pb['calf_' + sd].constraints.new('IK'); ik.target = t; ik.pole_target = p; ik.chain_count = 2; ik.use_stretch = False; c = s.pb['foot_' + sd].constraints.new('COPY_ROTATION'); c.target = t; s.legs[sd] = (t, p, ik, f.translation.copy()); best = None
            for a in range(-180, 180, 15): ik.pole_angle = math.radians(a); bpy.context.view_layer.update(); e = ((s.mw @ s.pb['calf_' + sd].matrix).translation - k).length; best = min(best or (9, 0), (e, a))
            ik.pole_angle = math.radians(best[1])
        s.shoes()
        if name == 'dafm': s.cap('casualsuit', .26)
    def shoes(s):
        """plain canvas shoes: no stripes, no maker's marks; light rubber sole"""
        for o in s.rig.children_recursive:
            if o.type != 'MESH' or 'shoes' not in o.name: continue
            z = np.array([(o.matrix_world @ v.co).z for v in o.data.vertices]); a = o.data.attributes.new('sole', 'FLOAT', 'POINT'); a.data.foreach_set('value', (z - z.min()).astype(np.float32))
            if 'shoe' not in M: m, n = look.new('shoe'); uv = n('ShaderNodeTexCoord').outputs['Object']; wv = n.noise(uv, 400, 3, .6); c = n.mix(n.ramp(n.attr('sole'), .024, .027), (.52, .50, .45), n.mix(n.ramp(n.noise(uv, 30, 4), .35, .65), (.055, .060, .070), (.095, .100, .110))); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(uv, 14, 5, .7), .5, .7), .35), c, (.26, .19, .11)); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .85, 'Specular IOR Level': .2}); n.link(c, b.inputs['Base Color']); q = n('ShaderNodeBump', i={'Strength': .5, 'Distance': .001}); n.link(wv, q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); out(n, b.outputs[0], False)
            o.data.materials.clear(); o.data.materials.append(M['shoe'])
    def pores(s, k):
        """skin detail was tuned for faces; on a hand that fills the frame the same pores are far too big"""
        for o in s.rig.children_recursive:
            if o.type != 'MESH' or '.body' not in o.name: continue
            for m in {q.material for q in o.material_slots if q.material}:
                for t in [m.node_tree] + [q.node_tree for q in m.node_tree.nodes if q.type == 'GROUP']:
                    for q in t.nodes:
                        if q.type == 'BUMP' and abs(q.inputs['Distance'].default_value - .0009) < 2e-4 and not q.get('sf'): q.inputs['Strength'].default_value *= k; q['sf'] = 1
                        if q.type == 'TEX_VORONOI' and not q.get('sf'): q.inputs['Scale'].default_value *= 2.4; q['sf'] = 1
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
        K = []
        for t, w, aim, *e in keys: w = Vector(w); d = (Vector(aim) - w).normalized(); q = Vector((0, 0, -1)) if abs(d.z) < .93 else -s.d((0, 1, 0)); f = (q - d * q.dot(d)).normalized(); K.append((t, w, f, d.cross(f) * (1 if side == 'r' else -1), Vector(e[0]) if e else s.w(elbow or ((-.62 if side == 'r' else .62), .25, .95))))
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
        look.S.frame_set(int(1 + (t + s.t0) * 30)); bpy.context.view_layer.update(); a = s.arms[side]; dg = bpy.context.evaluated_depsgraph_get(); q = s.rig.evaluated_get(dg); hb = q.pose.bones['hand_' + side]; hm = s.rig.matrix_world @ hb.matrix; mid = s.rig.matrix_world @ q.pose.bones['middle_01_' + side].head; y = (mid - hm.translation).normalized(); ix = s.rig.matrix_world @ q.pose.bones['index_01_' + side].head; pk = s.rig.matrix_world @ q.pose.bones['pinky_01_' + side].head; z = (ix - pk); z = (z - y * z.dot(y)).normalized() * flip; n = y.cross(ix - pk) * (1 if side == 'l' else -1); n.normalize(); c = hm.translation + y * off[0] + n * off[1]; x = y; yy = z.cross(x); Mx = Matrix((x, yy, z)).transposed().to_4x4(); Mx.translation = c
        for o in objs: L = o.matrix_basis.copy(); o.parent = s.rig; o.parent_type = 'BONE'; o.parent_bone = 'hand_' + side; o.matrix_world = Mx @ L
        bpy.context.view_layer.update(); return Mx
    def recolor(s, part, z0, top=None, bottom=None, k=.9):
        """dye the clothes above / below a height (share of the body) without losing folds and weave"""
        o = [q for q in s.rig.children_recursive if part in q.name][0]; me = o.data; zz = np.array([(o.matrix_world @ v.co).z - s.mw.translation.z for v in me.vertices]) / s.h; isl = islands(me); up_ = (np.array([zz[isl == k].max() for k in range(isl.max() + 1)]) > .72)[isl]; up_ = up_ if up_.any() and not up_.all() else zz > z0; a = me.attributes.new('up', 'FLOAT', 'POINT'); a.data.foreach_set('value', up_.astype(np.float32))         # the shirt is its own piece of cloth: dye it down to the hem
        for m in {q.material for q in o.material_slots if q.material}:
            n = NT(m); b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); src = b.inputs['Base Color'].links[0].from_socket; g = hsv(n, src, .5, 0, 1); up = n.attr('up')
            for c, f in ((top, up), (bottom, n.m('SUBTRACT', 1, up))):
                if c: src = n.mix(n.m('MULTIPLY', f, k), src, n.mix(1.0, n.mix(.55, g, (.5, .5, .5)), tuple(2 * x for x in c), blend='MULTIPLY'))
            uv = n('ShaderNodeTexCoord').outputs['UV']; wv = tx(n, uv, 'Fabric086_disp', .055, True, flat=True); src = n.mix(1.0, src, n.mix(wv, (.62, .62, .64), (1.22, 1.2, 1.16)), blend='MULTIPLY'); ob = n('ShaderNodeTexCoord').outputs['Generated']; mp = n('ShaderNodeMapping', i={'Scale': (1, 1, 1)}); n.link(ob, mp.inputs[0]); fo = n.noise(mp.outputs[0], 4.2, 3, .5, .35); m2 = n('ShaderNodeMapping', i={'Scale': (1.0, 1.0, .42), 'Rotation': (0, .5, .3)}); n.link(ob, m2.inputs[0]); w1 = n.noise(m2.outputs[0], 6.5, 2, .4, 1.6); cr = n.m('POWER', n.m('SUBTRACT', 1.0, n.m('MULTIPLY', n.m('ABSOLUTE', n.m('SUBTRACT', w1, .5)), 4.0)), 3.0); cr = n.m('MULTIPLY', n.m('MAXIMUM', cr, 0), n.ramp(n.noise(ob, 3.1, 2), .38, .62)); fo = n.m('ADD', fo, n.m('MULTIPLY', cr, .16)); src = n.mix(n.m('MULTIPLY', cr, .22), src, n.mix(1.0, src, (1.7, 1.5, 1.5), blend='MULTIPLY')); src = n.mix(n.m('MULTIPLY', n.ramp(n.noise(ob, 5.5, 5, .65), .55, .78), .14), src, (.30, .19, .10))       # creases that catch the light, dust
            n.link(src, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .92; [n.l.remove(l) for l in list(b.inputs['Roughness'].links)]; old = b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].links else None; q1 = n('ShaderNodeBump', i={'Strength': .55, 'Distance': .05}); n.link(fo, q1.inputs['Height']); q2 = n('ShaderNodeBump', i={'Strength': .6, 'Distance': .0016}); n.link(wv, q2.inputs['Height']); n.link(q1.outputs[0], q2.inputs['Normal']); n.link(old, q1.inputs['Normal']) if old else None; n.link(q2.outputs[0], b.inputs['Normal'])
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
def robe(g, mat, seed=1, hood=True, belt='rope', k=9, open_=58):
    """wool tunic to the ankles with sleeves, rope belt and hood: fitted to the body in its rest pose, folds deepen toward the hem, skinned to the same bones"""
    rig = g.rig; P, B = rest_points(rig); P = P.astype(float); zt = lambda f: f * g.h; core = np.array([b.startswith(('pelvis', 'spine', 'thigh', 'calf', 'foot', 'clav', 'neck')) for b in B]); C = P[core]; cy = np.median(C[:, 1]); N, Kk = 74, 128; zz = np.linspace(zt(.055), zt(.862), N); a = np.linspace(0, 2 * np.pi, Kk, endpoint=False); dr = np.stack([np.cos(a), np.sin(a)], -1); R = np.zeros((N, Kk))
    for i, z in enumerate(zz): q = C[np.abs(C[:, 2] - z) < .035 * g.h / 1.75 + .01]; R[i] = (np.stack([q[:, 0], q[:, 1] - cy], -1) @ dr.T).max(0) if len(q) else R[i - 1]
    own = R + .020; zn = zz / g.h; out_ = own.copy()
    for i in range(N - 2, -1, -1): out_[i] = np.maximum(own[i], out_[i + 1] * (.992 if zn[i] > .6 else 1.004))
    bz = .605; cin = np.exp(-((zn - bz) / .028) ** 2)[:, None]; R = out_ * (1 - cin) + (own + .004) * cin; R = np.minimum(R, .245 * g.h / 1.75 * (1 + .35 * np.clip(.6 - zn, 0, 1))[:, None]); from scipy.ndimage import gaussian_filter1d as gf; R = gf(gf(R, 2.0, axis=0, mode='nearest'), 2.5, axis=1, mode='wrap'); top = ss(zn, .80, .850)[:, None]; R = R * (1 - top) + .072 * g.h / 1.75 * top
    rg = np.random.default_rng(seed); ph = rg.uniform(0, 6.28, 6); low = ss(zn, .60, .08)[:, None]; up = ss(zn, .62, .78)[:, None]; wa = a[None] + .10 * np.sin(3 * a[None] + ph[0] + 3 * zn[:, None]); fo = np.sin(k * wa + ph[1] + 1.5 * zn[:, None]) * .55 + np.sin((k * 2 - 3) * wa + ph[2]) * .30 + np.sin(5 * wa + ph[3] - 4 * zn[:, None]) * .5; nearb = np.exp(-((zn - bz) / .07) ** 2)[:, None]; R = R + fo * (.006 + .042 * low + .014 * nearb) + .012 * low * np.sin(3 * a + ph[4])
    v = np.stack([R * dr[:, 0], cy + R * dr[:, 1], np.repeat(zz[:, None], Kk, 1) + .012 * low * np.sin(4 * a + ph[5])], -1).reshape(-1, 3); i = np.arange(N * Kk).reshape(N, Kk); f = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4); from scipy.spatial import cKDTree; kd = cKDTree(C); nn = kd.query(v, k=12)[1]; Bn = B[core]; W = [{} for _ in v]
    for j, q in enumerate(nn):
        for b in Bn[q]: W[j][b] = W[j].get(b, 0) + 1 / 12
        if v[j, 2] < zt(.52): u = min(1, (zt(.52) - v[j, 2]) / zt(.10)) * .55; W[j] = {b: w * (1 - u) for b, w in W[j].items()}; W[j]['pelvis'] = W[j].get('pelvis', 0) + u
    parts = [(v, f)]; wt = W; bones = rig.data.bones
    for sd in 'lr':
        p0, p1, p2 = (np.array(bones[b].head_local) for b in ('upperarm_' + sd, 'lowerarm_' + sd, 'hand_' + sd)); d1, d2 = p1 - p0, p2 - p1; n = 46; t = np.linspace(-.10, 1.93, n); c = np.array([p0 + d1 * x if x < 1 else p1 + d2 * (x - 1) for x in t]); c = gf(c, 2, axis=0, mode='nearest'); hang = ss(t, 1.2, 1.95); r = .072 - .010 * ss(t, 0, .8) + .050 * hang; c[:, 2] -= .030 * hang; aa = np.linspace(0, 2 * np.pi, 40, endpoint=False); rr = r[:, None] * (1 + .10 * np.sin(5 * aa[None] + 7 * t[:, None] + ph[1]) * (.4 + hang[:, None]) + .07 * np.sin(16 * t[:, None] + 2 * aa[None] + ph[2])); vs, fs = tube(c, rr, 40, cap=False); parts.append((vs, fs))
        for x in t: u = float(ss(x, .86, 1.14)); s0 = float(ss(x, .22, -.10)); wt = wt + [{'upperarm_' + sd: (1 - u) * (1 - .5 * s0), 'lowerarm_' + sd: u, 'clavicle_' + sd: .5 * s0}] * 40
    vv, ff = merge(parts); L = [(vv, ff, wt, mat, .005)]
    a2 = np.linspace(0, 2 * np.pi, 80); ro = np.array([np.interp(x % (2 * np.pi), a, R[np.abs(zn - bz).argmin()], period=2 * np.pi) for x in a2]) + .008
    if belt:
        bl = []
        for j in range(2): bl.append(tube(np.stack([ro * np.cos(a2), cy + ro * np.sin(a2), zt(bz) + .014 * j + .004 * np.sin(3 * a2 + j)], -1), .0085, 8, False, 40))
        fr = V(.03, cy - ro.max() * .62 - .015, zt(bz)); fr[1] = cy - np.interp(3 * np.pi / 2, a2, ro) - .008
        for j, (dx, l) in enumerate(((-.02, .34), (.025, .27))): z = np.linspace(0, 1, 12); bl.append(tube(np.stack([fr[0] + dx * z, fr[1] - .022 * np.sin(np.pi * z * .8) - .03 * z, fr[2] - l * z], -1), [.008] * 10 + [.013, .010], 8, True, 20))
        bv, bf = merge(bl); L.append((bv, bf, [{'spine_01': .5, 'pelvis': .5}] * len(bv), 'rope', 0))
    if hood:
        hb = np.array(bones['head'].head_local); ht = np.array(bones['head'].tail_local); q = P[np.array([b == 'head' for b in B])]; q = q[q[:, 2] > hb[2]]; ztop = q[:, 2].max() + .062; hc = np.array([0, np.median(q[:, 1]) + .012]); m, kk = 44, 72; t = np.linspace(0, 1, m); z = ztop - (ztop - zt(.795)) * t ** 1.05; an = np.linspace(math.radians(open_), 2 * np.pi - math.radians(open_), kk); hr = q[:, 0].max() + .034; vs = []; ws = []
        for x, zv in zip(t, z):
            cap = min(1, (max(0, ztop - zv) / .115)) ** .5; cl = float(ss(zv / g.h, .885, .80)); r = hr * cap * (1 - .06 * float(ss(x, .35, .55))) + .105 * cl; op = 1 - .55 * float(ss(zv / g.h, .90, .83)); op *= 1 - .72 * float(ss(zv / g.h, .962, .985)); an_ = np.pi + (an - np.pi) * (np.pi - math.radians(open_) * op) / (np.pi - math.radians(open_)); fr = -np.cos(an_)
            peak = .035 * math.exp(-((x - .16) / .16) ** 2); yy = hc[1] + (-np.cos(an_)) * r * (1.18 + .10 * cl) * 1.0; xx = np.sin(an_) * r; wav = .012 * cl * np.sin(9 * an_ + ph[0]) + .006 * np.sin(5 * an_ + 12 * x); xx = xx * (1 + wav * 4); yy = yy * 1 + wav + peak * (an_ > 0) * np.exp(-((an_ - np.pi) / .7) ** 2) + (.030 if True else 0) * -np.exp(-((np.abs(an_ - np.pi) - np.pi * .7) / .35) ** 2) * (1 - cl); vs.append(np.stack([xx, yy, np.full(kk, zv) - .02 * cl * np.cos(an_ * 1)], -1)); u = float(ss(zv / g.h, .855, .905)); ws += [{'head': u, 'neck_01': (1 - u) * .4, 'spine_03': (1 - u) * .6}] * kk
        vs = np.concatenate(vs); i = np.arange(m * kk).reshape(m, kk); fs = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); L.append((vs, fs, ws, mat, .007))
    R_ = []
    for v, f, w, m_, th in L:
        o = poly('robe', v, f, m_); o.parent = rig; gs = {}
        for j, d in enumerate(w):
            for b, x in d.items():
                if x > .003: (gs.get(b) or gs.setdefault(b, o.vertex_groups.new(name=b))).add([j], x, 'REPLACE')
        if th: q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = th; q.offset = 1
        q = o.modifiers.new('a', 'ARMATURE'); q.object = rig; q = o.modifiers.new('sub', 'SUBSURF'); q.levels = 0; q.render_levels = 1; R_.append(o)
    for o in rig.children_recursive:
        if any(q in o.name for q in ('suit', 'pants')): o.hide_render = True
        if hood and any(q in o.name for q in ('hair', 'short02')): o.hide_render = True
        if 'shoes' in o.name: o.data.materials.clear(); o.data.materials.append(M['sandal'])
    return R_
def robemats(): plain('sandal', (.10, .045, .02), .7, sc=40, kind='obj'); scan('wool', 'Fabric085', .20, 'rest', tint=(.62, .40, .23), sat=.35, val=.9, bump=1.0, dist=.006, dirt=(.05, .032, .02), dk=.5, dsc=.8, sheen=.15); scan('linen', 'Fabric085', .16, 'rest', tint=(2.2, 1.9, 1.45), sat=.12, bump=1.0, dist=.004, dirt=(.16, .11, .07), dk=.5, dsc=.8); scan('rope', 'Fabric086', .03, 'rest', tint=(1.1, .8, .45), sat=.5, bump=1, dist=.002)
def torch(L=.62, seed=3):
    """stick through the fist, head wrapped in pitch-soaked cloth; grip at the origin, +Z = burning end"""
    from world import log
    o = log((0, 0, -.16), (0, 0, L), .0155, seed, k=16, crook=.012); g = np.random.default_rng(seed); q = [o]
    for i in range(3):
        t = np.linspace(0, 1, 90); a = t * 2 * np.pi * 5 + i * 2.1; r = .024 + .012 * np.sin(np.pi * t) + .004 * i; P = np.stack([r * np.cos(a), r * np.sin(a), L - .12 + .135 * t + .006 * np.sin(9 * t + i)], -1); v, f = tube(P, np.array([[.0045 if abs(math.sin(x)) < .5 else .013 for x in np.linspace(0, 2 * np.pi, 8, endpoint=False)]] * 90) * (1 + .15 * pn(t[:, None] * 9, np.arange(8)[None] * .7 + i)), 8); q.append(poly('wrap', v, f, 'rag'))
    return q
def ragmat(): scan('rag', 'Fabric086', .10, 'rest', tint=(.55, .42, .28), dirt=(.02, .014, .010), dk=.9, dsc=.6, bump=.8, dist=.002, haze=False)
