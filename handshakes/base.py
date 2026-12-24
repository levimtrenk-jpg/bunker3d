# "six handshakes": the shared world. 1967, real size in metres. Runs on the tools of the pigeon film (people, cameras, scanned materials).
import os, sys, math, json, re; D1 = os.path.dirname(os.path.abspath(__file__)); R1 = os.path.dirname(D1); sys.path[:0] = [R1 + '/pigeon']
from film import *; import film as PF, kit; REG.clear(); PF.SHOTS.clear(); sys.path.insert(0, D1)
from act import Arm
import cast; cast.HAIR['dman'].update(mess=.15, lift=.28, clump=18, low=-.062); cast.HAIR['dafw'].update(count=46000, steps=16, rad=(.00007, .00005)); cast.HAIR.update(hmil=dict(top=.046, side=.020, melanin=.90, mess=.12, lift=.22, clump=18, low=-.062), hgent=dict(top=.030, side=.016, melanin=.05, redness=0.0, grey=.2, recede=1.0, thin=.35, mess=.4), hcas=dict(top=.052, side=.020, melanin=.98, mess=.22, lift=.35, low=-.062))
A1 = D1 + '/assets'; HEF, LAF = R1 + '/popcorn/rubik-he.ttf', R1 + '/popcorn/rubik-la.ttf'; WARM, COLD = (1.0, .74, .48), (.50, .72, 1.0); UP, DN = Vector((0, 0, 1)), Vector((0, 0, -1))
def _img(name, nc=False):
    p = next(q for q in (f'{A1}/tex/{name}.jpg', f'{A1}/tex/{name}.png', f'{kit.AS}/tex/{name}.jpg') if os.path.exists(q)); k = name + ('_nc' if nc else ''); im = D.images.get(k)
    if not im: im = D.images.load(p); im.name = k; im.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'
    return im
kit.img = _img
_scan = scan
def scan(name, tex, size, kind='world', **k): k.setdefault('haze', False); return _scan(name, tex, size, kind, **k)
_plain = plain
def plain(name, col, rough=.6, *a, **k): k.setdefault('haze', False); return _plain(name, col, rough, *a, **k)
def pano(name, rot=0, light=1.0, view=1.0, tint=(1, 1, 1), sat=1.0, gam=1.0, flip=False):
    """a photographed place all around: it lights the scene and, out of focus, it is the far background"""
    w = D.worlds.new('pano'); look.S.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); n = NT(w); tc = n('ShaderNodeTexCoord'); mp = n('ShaderNodeMapping', i={'Rotation': (0, 0, math.radians(rot)), 'Scale': (-1 if flip else 1, 1, 1)}); n.link(tc.outputs['Generated'], mp.inputs[0]); t = n('ShaderNodeTexEnvironment'); p = f'{A1}/hdr/{name}.hdr'; t.image = D.images.load(p if os.path.exists(p) else f'{kit.AS}/hdr/{name}.hdr', check_existing=True); n.link(mp.outputs[0], t.inputs[0]); c = hsv(n, t.outputs[0], .5, sat, 1.0); c = n.mix(1.0, c, tint, blend='MULTIPLY'); g = n('ShaderNodeGamma', i={'Gamma': gam}); n.link(c, g.inputs[0])
    a, b = (n('ShaderNodeBackground', i={'Strength': k}) for k in (light, view)); n.link(c, a.inputs[0]); n.link(g.outputs[0], b.inputs[0]); lp = n('ShaderNodeLightPath'); q = n('ShaderNodeMixShader'); n.link(lp.outputs['Is Camera Ray'], q.inputs[0]); n.link(a.outputs[0], q.inputs[1]); n.link(b.outputs[0], q.inputs[2]); o = n('ShaderNodeOutputWorld'); n.link(q.outputs[0], o.inputs[0]); w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 1024
_GL = {}
def model(name, pick=None, loc=(0, 0, 0), rz=0, sc=1.0, tint=None, val=1.0, sat=1.0, rough=None):
    """a scanned object of the period (Poly Haven, CC0). pick = part of the name of the pieces wanted"""
    if name not in _GL or _GL[name][0] is not look.S:
        old = set(D.objects); bpy.ops.object.select_all(action='DESELECT') if bpy.context.view_layer.objects.active else None; bpy.ops.import_scene.gltf(filepath=f'{A1}/models/{name}/{name}.gltf'); bpy.context.view_layer.update(); L = []
        for o in set(D.objects) - old:
            if o.type == 'MESH': m = o.matrix_world.copy(); o.parent = None; o.matrix_world = m; L.append(o)
        for o in set(D.objects) - old - set(L): D.objects.remove(o)
        for o in L: o.hide_render = True; o.hide_viewport = True
        _GL[name] = (look.S, sorted(L, key=lambda o: o.name))
    R = []; e = link(D.objects.new(name, None)); e.location = loc; e.rotation_euler = (0, 0, math.radians(rz)); e.scale = (sc,) * 3
    for o in _GL[name][1]:
        if pick and not any(p in o.name for p in ([pick] if isinstance(pick, str) else pick)): continue
        q = link(D.objects.new(o.name, o.data)); q.matrix_basis = o.matrix_world.copy(); q.parent = e; R.append(q)
        if tint or val != 1 or sat != 1 or rough:
            q.data = o.data.copy()
            for i, m in enumerate(q.data.materials):
                m = m.copy(); q.data.materials[i] = m; n = NT(m); b = next((x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)
                if b and b.inputs['Base Color'].links: s_ = b.inputs['Base Color'].links[0].from_socket; n.link(n.mix(1.0, hsv(n, s_, .5, sat, val), tint or (1, 1, 1), blend='MULTIPLY'), b.inputs['Base Color'])
                if b and rough: [n.l.remove(l) for l in list(b.inputs['Roughness'].links)]; b.inputs['Roughness'].default_value = rough
    return e, R
def bx(c, s, mat, bev=.004, R=None, rest=None): v, f = box(c, s, R, bev); return poly('bx', v, f, mat, rest=v if rest is None else v + V(*rest))
def cyl(c, r, h, mat, k=24, axis=2, r2=None):
    P = np.zeros((2, 3)); P[0, axis] = -h / 2; P[1, axis] = h / 2; r2 = r if r2 is None else r2; e = min(.12 * r, .3 * h); q = np.zeros((4, 3)); q[:, axis] = [-h / 2, -h / 2 + e, h / 2 - e, h / 2]; return poly('cyl', *[x if i else x + V(*c) for i, x in enumerate(tube(q, [r - e, r, r2, r2 - e], k))], mat)
FACE = lambda *k: {**{q: 0 for d_ in (hface.SCARED, hface.SURPRISE, hface.FOCUS, hface.SMILE, hface.BLINK) for q in d_}, **{a: b for d_ in k for a, b in d_.items()}}
CALM = FACE(dict(eyeBlinkLeft=0, eyeBlinkRight=0, mouthSmileLeft=.25, mouthSmileRight=.25)); WARMF = FACE(dict(eyeBlinkLeft=.05, eyeBlinkRight=.05, mouthSmileLeft=.62, mouthSmileRight=.62, cheekSquintLeft=.3, cheekSquintRight=.3)); BLINK = lambda f: {**f, 'eyeBlinkLeft': 1, 'eyeBlinkRight': 1}

_t = open(R1 + '/shoptag/film.py').read(); exec(_t[_t.index('def tuck('):_t.index('def you(')])          # clothes that do not poke through each other at the waist
_Guy = Guy
class Guy(_Guy):
    """people of 1967: woven cloth with creases, real strands of hair; wear = (top, bottom) colours"""
    def __init__(s, name, loc, yaw, wear=None, hair=None, **k):
        super().__init__(name, loc, yaw, **k); k0 = {'hmil': 'elegantsuit', 'hgent': 'elegantsuit', 'hlady': 'elegantsuit', 'hasw': 'elegantsuit', 'hcas': 'casualsuit', 'dold': 'worksuit', 'man': 'suit', 'dman': 'casualsuit', 'girl': 't-shirt'}.get(name); w = wear or {'hlady': ((.60, .33, .09), (.055, .075, .13)), 'hasw': ((.13, .30, .33), (.26, .060, .050)), 'hgent': (None, None), 'dman': ((.030, .115, .20), None)}.get(name, (None, None))
        if k0 and name != 'dafm':
            try: s.recolor(k0, .56, top=w[0], bottom=w[1], k=.9, cre=.30)
            except Exception as e: print('cloth', name, e)
        if name in ('hmil', 'hgent', 'hcas', 'hlady', 'hasw', 'dafm'): s.wrists()
        if name in ('dafw', 'dred'): tuck(s, name == 'dafw')
        bob = next((o for o in s.rig.children_recursive if 'bob' in o.name and not o.name.endswith('strands')), None)
        if name in ('hlady', 'hasw'):          # nylon stockings of the time: legs less orange, a little even
            o = next(q for q in s.rig.children_recursive if '.body' in q.name); a = o.data.attributes.new('leg', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.array([float((o.matrix_world @ v.co).z - s.mw.translation.z < .52 * s.h) for v in o.data.vertices], np.float32))
            for m in {q.material for q in o.material_slots if q.material}:
                n = NT(m); b = next((q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'), None)
                if b and b.inputs['Base Color'].links: src = b.inputs['Base Color'].links[0].from_socket; n.link(n.mix(n.m('MULTIPLY', n.attr('leg'), .8), src, n.mix(1.0, hsv(n, src, .5, .55, 1.0), (.92, .84, .80), blend='MULTIPLY')), b.inputs['Base Color'])
        if bob and name in ('hlady', 'hasw', 'girl'):
            import skin as SK; [setattr(o, 'hide_render', True) for o in s.rig.children_recursive if '.strands' in o.name]; q = hair or {'hlady': (.20, .45, (.23, .125, .045)), 'hasw': (.97, .2, (.012, .009, .007)), 'girl': (.72, .45, (.050, .022, .011))}[name]; SK.longhair(s.rig, bob, name + '_h', n=24000, zcut=-.115 if name != 'girl' else -.105, melanin=q[0], redness=q[1]); SK.hhair.darken_card(bob, q[2])
    def wrists(s, up=.075):
        """the skin under the clothes is masked away; give the wrist back, or a bent hand shows a hole in the cuff"""
        o = next(q for q in s.rig.children_recursive if '.body' in q.name); B = s.rig.data.bones; V_ = np.array([tuple(v.co) for v in (o.data.shape_keys.key_blocks[0].data if o.data.shape_keys else o.data.vertices)]); M_ = np.array(s.rig.matrix_world.inverted() @ o.matrix_world); V_ = V_ @ M_[:3, :3].T + M_[:3, 3]; ix = []
        for sd in 'lr': a, h = np.array(B['lowerarm_' + sd].head_local), np.array(B['hand_' + sd].head_local); d = (h - a) / np.linalg.norm(h - a); q = V_ - h; t = q @ d; r = np.linalg.norm(q - t[:, None] * d, axis=1); ix += [int(i) for i in np.nonzero((t > -up) & (t < .14) & (r < .075))[0]]
        for m in o.modifiers:
            if m.type == 'MASK' and m.vertex_group in o.vertex_groups and (m.vertex_group == 'covered' or 'suit' in m.vertex_group): o.vertex_groups[m.vertex_group].remove(ix)
# ---------- hands that really hold a letter
GR = json.load(open(D1 + '/grip.json'))['0']; LL, LW = .215, .123; IN = .034; OY = .014          # letter size; how deep it sits in the fingers
def _mir(rig, g=None):
    """the solved grip belongs to the right hand; the left one is its mirror image in the rest pose"""
    S_ = Matrix.Diagonal((-1, 1, 1)); B = rig.data.bones; r = lambda n: B[n].matrix_local.to_3x3(); o = {}
    for f in ('thumb', 'index', 'middle', 'ring', 'pinky'):
        for i in range(3):
            a = GR['fl'][f][i] if f != 'thumb' else 0; e = Euler((math.radians(_th(g, i)), math.radians(GR['th'][3]) if i == 0 else 0, math.radians(GR['th'][4]) if i == 0 else 0)) if f == 'thumb' else Euler((math.radians(a), 0, 0)); n = f'{f}_0{i + 1}_'; M_ = r(n + 'r') @ e.to_matrix() @ r(n + 'r').inverted(); o[n + 'l'] = (r(n + 'l').inverted() @ (S_ @ M_ @ S_) @ r(n + 'l')).to_euler()
    h = r('hand_l').inverted() @ S_ @ r('hand_r'); return o, [h @ Vector(GR[k]) for k in ('c', 'n', 'd')]
def _fit(g):
    """every hand has its own size and thickness: the paper lies on the front of this person's four fingers and the thumb comes down on it. returns (along d, along n), sets g._dth"""
    if hasattr(g, '_go'): return g._go
    F4 = ('index', 'middle', 'ring', 'pinky'); L = [g.pb[f'{f}_0{i}_r'] for f in ('thumb',) + F4 for i in (1, 2, 3)]; old = [(b.rotation_mode, b.matrix_basis.copy()) for b in L]; c, n, d = [Vector(GR[k]) for k in ('c', 'n', 'd')]
    def put(dt):
        for b in L:
            f, i = b.name[:-5], int(b.name[-3]) - 1; b.rotation_mode = 'XYZ'; b.rotation_euler = (math.radians(GR['th'][i] + dt * (0, .5, .5)[i]), math.radians(GR['th'][3]) if i == 0 else 0, math.radians(GR['th'][4] + (dt if i == 0 else 0) * 0) if i == 0 else 0) if f == 'thumb' else (math.radians(GR['fl'][f][i]), 0, 0)
        bpy.context.view_layer.update(); q = g.rig.evaluated_get(bpy.context.evaluated_depsgraph_get()); H = q.pose.bones['hand_r'].matrix.inverted(); return lambda f, i, tail=False: (lambda v: (v.dot(d), v.dot(n), v.dot(n.cross(d))))(H @ (q.pose.bones[f'{f}_0{i}_r'].tail if tail else q.pose.bones[f'{f}_0{i}_r'].head) - c)
    P = put(0); r = .0082 * (g.pb['middle_01_r'].bone.length + g.pb['middle_02_r'].bone.length) / .075; r = min(.0095, max(.0060, r)); t = P('thumb', 3, True); d0 = t[0] + .0008; Z = []
    for f in F4:
        J = [P(f, 1), P(f, 2), P(f, 3), P(f, 3, True)]
        for (x0, y0, w0), (x1, y1, w1), k in zip(J, J[1:], (1.05, 1.0, .9)):
            for u in np.linspace(0, 1, 6):
                x = x0 + (x1 - x0) * u
                if x > d0 - IN and -LW / 2 - r * .5 < w0 + (w1 - w0) * u - OY - t[2] < LW / 2 + r * .5: Z.append(y0 + (y1 - y0) * u + r * k)
    z = max(Z) if Z else 0; best = (9, 0)
    for dt in range(-60, 61, 6): e = abs(put(dt)('thumb', 3, True)[1] - z - r * .80); best = min(best, (e, dt))
    g._dth = best[1]
    for b, (m, M_) in zip(L, old): b.rotation_mode = m; b.matrix_basis = M_
    bpy.context.view_layer.update(); g._go = (d0, z); print(g.nm, 'grip', [round(1000 * v, 1) for v in g._go], 'thumb', g._dth, 'miss', round(best[0] * 1000, 1), 'r', round(r * 1000, 1), flush=True); return g._go
def _th(g, i): return GR['th'][i] + (0, .5, .5)[i] * getattr(g, '_dth', 0)
def grip_local(g, sd):
    o = _fit(g)
    if sd == 'r': c, n, d = [Vector(GR[k]) for k in ('c', 'n', 'd')]
    else:
        if not hasattr(g, '_ml'): g._ml = _mir(g.rig, g)
        c, n, d = g._ml[1]
    return c + d * o[0] + n * o[1], n, d
def handmat(g, sd, C, d, n, inn=IN, L=LL, oy=OY):
    """hand that holds a letter: C = middle of the letter, d = from the hand to the free end, n = the side of the thumb"""
    c, nl, dl = grip_local(g, sd); d, n = Vector(d).normalized(), Vector(n); n = (n - d * n.dot(d)).normalized(); A = Matrix((dl, nl, dl.cross(nl))).transposed(); W = Matrix((d, n, d.cross(n))).transposed(); R = W @ A.inverted(); con = Vector(C) - d * (L / 2 - inn) - n.cross(d) * (oy if sd == 'r' else -oy); return R, con - R @ c
def arm_letter(g, sd, keys, inn=IN, L=LL, oy=OY):
    """keys: (t, C, d, n, elbow[, influence]): the arm brings the letter there"""
    a = g.arms.get(sd) or Arm(g.rig, sd); g.arms[sd] = a
    for t, C, d, n, e, *i in keys:
        R, p = handmat(g, sd, C, d, n, inn, L, oy); q = R.to_quaternion(); fr = 1 + (t + g.t0) * 30; q.negate() if hasattr(a, 'lq') and a.lq.dot(q) < 0 else None; a.lq = q; a.t.location = p; a.t.rotation_quaternion = q; a.p.location = Vector(e)
        for o, pth in ((a.t, 'location'), (a.t, 'rotation_quaternion'), (a.p, 'location')): o.keyframe_insert(pth, frame=fr)
        for c, b in ((a.ik, 0), (a.cr, 1)): c.influence = i[0] if i else 1.0; c.keyframe_insert('influence', frame=fr)
        if not a.cal: a.calibrate(fr, Vector(e))
    return a
OPEN = dict(thumb=(2, 0, 0), index=(-6, 6, 4), middle=(-4, 7, 4), ring=(-6, 9, 5), pinky=(-14, 9, 5)); SOFT = dict(thumb=(12, 8, 8), index=(14, 18, 12), middle=(18, 22, 14), ring=(20, 24, 16), pinky=(20, 24, 16))
def fingers_letter(g, sd, t, k=1.0, other=OPEN):
    """k = 1: closed on the paper, 0: the hand `other`"""
    _fit(g)
    if sd == 'l' and not hasattr(g, '_ml'): g._ml = _mir(g.rig, g)
    for f in ('thumb', 'index', 'middle', 'ring', 'pinky'):
        for i in range(3):
            b = g.pb[f'{f}_0{i + 1}_{sd}']; b.rotation_mode = 'XYZ'
            if sd == 'l': e = g._ml[0][f'{f}_0{i + 1}_l']
            else: e = Euler((math.radians(_th(g, i)), math.radians(GR['th'][3]) if i == 0 else 0, math.radians(GR['th'][4]) if i == 0 else 0)) if f == 'thumb' else Euler((math.radians(GR['fl'][f][i]), 0, 0))
            q = Euler((math.radians(other[f][i]), 0, 0)); b.rotation_euler = [x * k + y * (1 - k) for x, y in zip(e, q)]; b.keyframe_insert('rotation_euler', frame=1 + (t + g.t0) * 30)
def held(g, sd, L=LL, inn=IN, oy=OY):
    """where the letter is now: 4x4 with x = from the hand to the free end, z = thumb side"""
    q = g.rig.evaluated_get(bpy.context.evaluated_depsgraph_get()); H = (g.rig.matrix_world @ q.pose.bones['hand_' + sd].matrix).normalized(); c, n, d = grip_local(g, sd); y = n.cross(d); M_ = Matrix((d, y, n)).transposed().to_4x4(); M_.translation = c + d * (L / 2 - inn) + y * (oy if sd == 'r' else -oy); return H @ M_
def frame_of(C, d, n): d, n = Vector(d).normalized(), Vector(n); n = (n - d * n.dot(d)).normalized(); M_ = Matrix((d, n.cross(d), n)).transposed().to_4x4(); M_.translation = Vector(C); return M_
def lerpm(A, B, u): q = A.to_quaternion().slerp(B.to_quaternion(), u); M_ = q.to_matrix().to_4x4(); M_.translation = A.translation.lerp(B.translation, u); return M_
class Letter:
    """the airmail envelope: two printed sides, a little thickness, soft creases; bends and flutters.  local x = its length, z = the front"""
    n, m = 40, 24
    def __init__(s, front='env_front', back='env_back', seed=1, rotate=0):
        s.g = np.random.default_rng(seed); u, v = np.meshgrid(np.linspace(0, 1, s.n), np.linspace(0, 1, s.m)); s.u, s.v = u.ravel(), v.ravel(); s.x, s.y = (s.u - .5) * LL, (s.v - .5) * LW; ed = np.minimum(np.minimum(s.u, 1 - s.u) * LL, np.minimum(s.v, 1 - s.v) * LW); s.puff = .0016 * np.clip(ed / .02, 0, 1) ** .6 * (1 + .5 * pn(s.x * 26 + seed, s.y * 26)); s.cre = .0008 * fb(s.x * 30 + seed, s.y * 30, 3); k = s.n * s.m; F = grid(s.n, s.m); f = np.vstack([F, F[:, ::-1] + k]); i = np.arange(k).reshape(s.m, s.n); rim = np.concatenate([i[0, :-1], i[:-1, -1], i[-1, :0:-1], i[:0:-1, 0]]); r2 = np.roll(rim, -1); f = np.vstack([f, np.stack([rim, rim + k, r2 + k, r2], -1)]); uv = np.vstack([np.stack([s.u, s.v], -1), np.stack([1 - s.u, s.v], -1)]); mi = np.r_[np.zeros(len(F), int), np.ones(len(F), int), np.ones(len(rim), int)]
        for nm in (front, back): nm in M or s.mat(nm)
        s.o = poly('letter', s.verts(), f, None, uv=uv, mats=[front, back], mi=mi); s.o.data.shade_smooth(); s.flip = rotate
    def mat(s, nm):
        m, n = look.new(nm); uv = n('ShaderNodeTexCoord').outputs['UV']; t = n('ShaderNodeTexImage', image=_img(nm)); n.link(uv, t.inputs[0]); mp = n('ShaderNodeMapping', i={'Scale': (1.75, 1, 1)}); n.link(uv, mp.inputs[0]); w = mp.outputs[0]; b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .84, 'Specular IOR Level': .22, 'Subsurface Weight': .10, 'Subsurface Scale': .002}); c = n.mix(.9, t.outputs[0], (.97, .92, .84), blend='MULTIPLY'); n.link(c, b.inputs['Base Color']); q = n('ShaderNodeBump', i={'Strength': .35, 'Distance': .0005}); n.link(n.m('ADD', n.noise(w, 160, 4, .7), n.m('MULTIPLY', n.noise(w, 9, 4, .6), 1.6)), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal'])
        tr = n('ShaderNodeBsdfTranslucent'); n.link(c, tr.inputs[0]); x = n('ShaderNodeMixShader', i={0: .14}); n.link(b.outputs[0], x.inputs[1]); n.link(tr.outputs[0], x.inputs[2]); out(n, x.outputs[0], False)
    def verts(s, bend=0.0, wave=0.0, ph=0.0, roll=0.0):
        """bend = curl along the length (radians end to end), roll = across, wave = flutter height"""
        x, y = s.x.copy(), s.y.copy(); z = s.cre + 0
        if abs(bend) > 1e-4: r = LL / bend; a = x / r; z = z + r * (1 - np.cos(a)); x = r * np.sin(a)
        if abs(roll) > 1e-4: r = LW / roll; a = y / r; z = z + r * (1 - np.cos(a)); y = r * np.sin(a)
        if wave: z = z + wave * np.sin(s.u * 7.5 - ph) * (s.u ** 1.2) + wave * .4 * np.sin(s.v * 5 + ph * 1.3) * s.u
        return np.vstack([np.stack([x, y, z + s.puff], -1), np.stack([x, y, z - s.puff], -1)])
    def shape(s, **k): s.o.data.vertices.foreach_set('co', s.verts(**k).astype(np.float32).ravel()); s.o.data.update()
    def put(s, M_, turn=0, flip=False):
        """turn = 180: the writing is read from the other side; flip: the front is on the side of the fingers, not of the thumb"""
        s.o.matrix_world = M_ @ Matrix.Rotation(math.radians(180 if flip else 0), 4, 'X') @ Matrix.Rotation(math.radians(turn), 4, 'Z')
def yawto(d): return math.degrees(math.atan2(d[0], -d[1]))
def az(a): return V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
def street(light=1.0, view=1.0, expo=0, s=4.0, ground=None):
    """a small town, 1960s cars, low warm sun (photographed place; everything near the lens is modelled)"""
    pano('pretville_street', 0, light, view, sat=1.12); w = look.S.world.node_tree; v = [q for q in w.nodes if q.type == 'BACKGROUND'][1]; t = w.nodes.new('ShaderNodeTexEnvironment'); t.image = D.images.load(A1 + '/hdr/pretville_street.exr', check_existing=True); src = next(q for q in w.nodes if q.type == 'TEX_ENVIRONMENT' and q != t); w.links.new(src.inputs[0].links[0].from_socket, t.inputs[0]); n = NT(look.S.world); c = hsv(n, t.outputs[0], .5, 1.15, 1.0); w.links.new(c, v.inputs[0]); a = [q for q in w.nodes if q.type == 'BACKGROUND'][0]; cl = n('ShaderNodeMix', data_type='RGBA', blend_type='DARKEN'); cl.inputs[0].default_value = 1; n.link(a.inputs[0].links[0].from_socket, cl.inputs[6]); cl.inputs[7].default_value = (6, 6, 6, 1); n.link(cl.outputs[2], a.inputs[0]); ground and road(t.image, ground); return sun(-36, 24, s, (1.0, .80, .58), 1.2)
def road(im, k=1.0, h=1.62, R=16.0):
    """the photographed road laid flat on the ground: real perspective when the camera moves, and real shadows under the people"""
    m, n = look.new('road'); g = n('ShaderNodeNewGeometry'); v = n('ShaderNodeVectorMath', operation='SUBTRACT'); n.link(g.outputs['Position'], v.inputs[0]); v.inputs[1].default_value = (0, 0, h); t = n('ShaderNodeTexEnvironment'); t.image = im; n.link(v.outputs[0], t.inputs[0]); c = n.mix(1.0, hsv(n, t.outputs[0], .5, 1.15, 1.0), (k, k, k), blend='MULTIPLY'); b = n('ShaderNodeBsdfDiffuse'); n.link(c, b.inputs[0]); q = n('ShaderNodeBump', i={'Strength': .5, 'Distance': .004}); n.link(n.noise(g.outputs['Position'], 90, 3, .6), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal'])
    ln = n('ShaderNodeVectorMath', operation='LENGTH'); n.link(g.outputs['Position'], ln.inputs[0]); f = n.ramp(n.m('DIVIDE', ln.outputs['Value'], R), .62, .95); tr = n('ShaderNodeBsdfTransparent'); x = n('ShaderNodeMixShader'); n.link(f, x.inputs[0]); n.link(b.outputs[0], x.inputs[1]); n.link(tr.outputs[0], x.inputs[2]); out(n, x.outputs[0], False)
    a = np.linspace(0, 2 * np.pi, 97)[:-1]; P = np.vstack([[[0, 0, 0]]] + [np.stack([r * np.cos(a), r * np.sin(a), 0 * a], -1) for r in (2, 6, R)]); F = [(0, 1 + i, 1 + (i + 1) % 96) for i in range(96)] + [(1 + j * 96 + i, 1 + (j + 1) * 96 + i, 1 + (j + 1) * 96 + (i + 1) % 96, 1 + j * 96 + (i + 1) % 96) for j in range(2) for i in range(96)]; return poly('road', P, F, 'road')
def leaves(n, seed=3):
    g = np.random.default_rng(seed); 'leafd' in M or plain('leafd', (.42, .20, .05), .85, (.25, .13, .04), 60, .6, .0008); R = []
    for i in range(n): a = np.linspace(-1, 1, 9); w = .011 * (1 - np.abs(a) ** 2.2); v = np.vstack([np.stack([a * .026, w * k, .006 * a * a + .004 * abs(k) + g.normal() * .001 * a], -1) for k in (-1, 0, 1)]); R.append((poly('leaf', v, grid(9, 3), 'leafd'), g.normal(size=3), g.uniform(3, 9), g.uniform(.6, 1.3)))
    return R
