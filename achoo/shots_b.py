# the boy in the sun: b01 (the sneeze), b02 (the glaring sun), b10 (slow motion from the side), b15 (ACHOO made of drops); b03 inside the nose
exec(compile(open(R1 + '/common/tousle.py').read(), 'tousle.py', 'exec'))
def skin_cu(g, k=1.0):
    """living skin for close-ups: pores, freckles, flushed nose, folds that appear with the value node 'wr'"""
    rig = g.rig; body = next(o for o in rig.children_recursive if o.type == 'MESH' and o.name.endswith('.body')); hb = np.array(rig.matrix_world @ rig.pose.bones['head'].head); a = verts(body); i = int(np.argmin(np.where((a[:, 2] > hb[2] - .02) & (a[:, 2] < hb[2] + .08) & (abs(a[:, 0] - hb[0]) < .06), (a - hb) @ np.array(g.d((0, 1, 0))), 9))); N0 = a[i]
    at_ = body.data.attributes.new('fp', 'FLOAT_VECTOR', 'POINT'); iv = np.array(g.mw.inverted()); P = np.zeros(len(body.data.vertices) * 3); body.data.vertices.foreach_get('co', P); P = P.reshape(-1, 3); Mw = np.array(rig.matrix_world.inverted() @ body.matrix_world); P = P @ Mw[:3, :3].T + Mw[:3, 3]; nn = iv[:3, :3] @ N0 + iv[:3, 3]
    r_ = P[(np.abs(P[:, 0]) < .01) & (P[:, 2] > nn[2] - .04) & (P[:, 2] < nn[2] + .04)]; tip = r_[np.argmin(r_[:, 1])]; at_.data.foreach_set('vector', (P - tip).ravel().astype(np.float32)); s_ = {}
    for ms in body.material_slots:
        m = ms.material
        if not m or not m.node_tree or m.get('cu'): continue
        m['cu'] = 1
        for b in [q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED']:
            n = NT(m); v = n.attr('fp', True); inp = b.inputs['Base Color']
            if not inp.links: continue
            wr = val(n, 'wr', 0); re = val(n, 'red', 0); c = inp.links[0].from_socket; ds = n('ShaderNodeVectorMath', operation='LENGTH'); n.link(v, ds.inputs[0]); ln = ds.outputs['Value']; sp = n('ShaderNodeSeparateXYZ'); n.link(v, sp.inputs[0]); X, Z = sp.outputs[0], sp.outputs[2]; absx = n.m('ABSOLUTE', X)
            c = n.mix(1.0, c, (.90, .78, .68), blend='MULTIPLY'); c = n.mix(n.m('MULTIPLY', n.ramp(ln, .040, .006), .50), c, (.55, .12, .08)); fr = n('ShaderNodeTexVoronoi', feature='F1', i={'Scale': 260.0}); n.link(v, fr.inputs['Vector']); c = n.mix(n.m('MULTIPLY', n.m('MULTIPLY', n.ramp(fr.outputs['Distance'], .22, .10), n.ramp(ln, .075, .03)), n.m('MULTIPLY', n.ramp(n.noise(v, 45, 3), .50, .60), .5 * k)), c, (.30, .11, .05)); c = n.mix(n.m('MULTIPLY', re, n.ramp(ln, .16, .05)), c, n.mix(1.0, c, (1.0, .30, .24), blend='MULTIPLY'))
            old = b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].links else None; vo = n('ShaderNodeTexVoronoi', feature='F1', i={'Scale': 1150.0}); n.link(v, vo.inputs['Vector']); h = n.m('ADD', n.m('MULTIPLY', n.ramp(vo.outputs['Distance'], .0, .45), .7), n.m('MULTIPLY', n.noise(v, 420, 4, .6), .6)); q = n('ShaderNodeBump', i={'Strength': .35, 'Distance': .0005}); n.link(h, q.inputs['Height'])
            wob = n.m('MULTIPLY', n.m('SUBTRACT', n.noise(v, 60, 3), .5), .010); gs = lambda a_, c_, w: n.m('EXPONENT', n.m('MULTIPLY', n.m('POWER', n.m('DIVIDE', n.m('SUBTRACT', a_, c_), w), 2), -1)); cr = lambda ph, f: n.m('POWER', n.m('ABSOLUTE', n.m('COSINE', n.m('MULTIPLY', n.m('ADD', ph, wob), f))), 5)
            w1 = n.m('MULTIPLY', cr(n.m('SUBTRACT', Z, n.m('MULTIPLY', absx, .55)), 520), n.m('MULTIPLY', gs(X, 0, .013), gs(Z, .034, .012))); w3 = n.m('MULTIPLY', cr(n.m('ADD', Z, n.m('MULTIPLY', absx, .5)), 560), n.m('MULTIPLY', gs(absx, .056, .010), gs(Z, .034, .015))); W = n.m('MULTIPLY', n.m('ADD', w1, w3), wr)          # nose bridge and crow's feet; no line down the forehead
            qw = n('ShaderNodeBump', i={'Strength': .9, 'Distance': .0035}); qw.invert = True; n.link(W, qw.inputs['Height']); n.link(old, qw.inputs['Normal']) if old else 0; n.link(qw.outputs[0], q.inputs['Normal']); n.link(q.outputs[0], b.inputs['Normal']); n.link(n.mix(n.m('MULTIPLY', W, .45, clamp=True), c, (.30, .095, .06)), inp)
            [m.node_tree.links.remove(l) for l in list(b.inputs['Roughness'].links)]; n.link(n.ramp(n.noise(v, 70, 4, .65), .3, .7, .38, .60), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .42; s_[m.name] = m
    def setk(wr=0, red=0):
        for m in s_.values(): m.node_tree.nodes['wr'].outputs[0].default_value = wr; m.node_tree.nodes['red'].outputs[0].default_value = red
    return setk
def hair_on(g, n=45000):
    look.S.frame_set(1); bpy.context.view_layer.update()
    for o in g.rig.children_recursive:
        if o.name.endswith('_hair'): o.hide_render = False
    o = tousle(g.rig, n); hb = g.rig.matrix_world @ g.rig.pose.bones['head'].matrix; e = link(D.objects.new('headp', None)); e.matrix_world = hb; c = e.constraints.new('COPY_TRANSFORMS'); c.target = g.rig; c.subtarget = 'head'; bpy.context.view_layer.update(); o.parent = e; o.matrix_parent_inverse = hb.inverted()
def tee(g, tint=(2.6, 1.25, .16)):
    if 'tee' not in M: scan('tee', 'Fabric085', .10, 'obj', tint=tint, sat=.2, bump=1.0, dist=.0012, haze=False, sheen=.2)
    for o in g.rig.children_recursive:
        if 'casualsuit' in o.name:
            Mw = g.rig.matrix_world.inverted() @ o.matrix_world; z = np.array([(Mw @ v.co).z for v in o.data.vertices]); lim = g.rig.data.bones['pelvis'].head_local.z - .035; wsl = [max((e.weight, o.vertex_groups[e.group].name) for e in v.groups)[1] if v.groups else '' for v in o.data.vertices]; arm = np.array([w.startswith(('upperarm', 'lowerarm', 'clavicle', 'hand')) for w in wsl]); at_ = o.data.attributes.new('leg', 'FLOAT', 'POINT'); at_.data.foreach_set('value', np.where(arm, -1, (lim - z) * 10).astype(np.float32)); m = M['tee']
            if not m.get('leg'): m['leg'] = 1; n = NT(m); b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); c = b.inputs['Base Color'].links[0].from_socket; v = n('ShaderNodeTexCoord').outputs['Object']; k = n.ramp(n.attr('leg'), -.004, .004); jc = n.mix(n.ramp(n.noise(v, 30, 4), .3, .7), (.022, .045, .11), (.045, .085, .19)); c = n.mix(n.m('MULTIPLY', n.ramp(n.attr('leg'), -.05, -.005), .35), c, (.10, .04, .01)); n.link(n.mix(k, c, jc), b.inputs['Base Color'])
            o.data.materials.clear(); o.data.materials.append(m)
def sides_down(g, k=1.0):
    for sd, m in (('l', 1), ('r', -1)): lf = g.d((1, 0, 0)); g.arm(sd, [(0, g.w((m * .235 * k, .0, .50 * g.h + .02)), DN, -m * lf, g.w((m * .30 * k, .20, .66 * g.h)))]); g.fingers(sd, dict(thumb=20, index=24, middle=28, ring=32, pinky=36))
def teethfix(g):
    for o in g.rig.children_recursive:
        if 'teeth' in o.name.lower():
            for ms in o.material_slots:
                for b in [q for q in ms.material.node_tree.nodes if q.type == 'BSDF_PRINCIPLED']:
                    n = NT(ms.material); k = b.inputs['Base Color']; n.link(n.mix(1.0, k.links[0].from_socket, (1.75, 1.62, 1.42), blend='MULTIPLY'), k) if k.links else 0; b.inputs['Roughness'].default_value = .2
def street(far=True):
    """sunny street far out of focus: lawn, path, trees, pale houses"""
    g = np.random.default_rng(3); scan('grass', 'aerial_grass_rock', 2.0, 'world', tint=(1.1, 1.5, .7), sat=1.2, bump=1, dist=.03, haze=False); scan('path', 'Plaster001', 1.4, 'world', tint=(.80, .72, .60), sat=.4, haze=False); scan('house', 'Plaster001', 1.8, 'world', tint=(1.1, .90, .64), sat=.6, haze=False); plain('roof', (.42, .11, .05), .8, (.28, .06, .03), 6, 1, .02, haze=False); plain('bark', (.16, .10, .06), .9, haze=False)
    poly('lawn', [(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], np.array([[0, 1, 2, 3]]), 'grass', False); poly('pth', [(-1.6, -60, .01), (1.6, -60, .01), (1.6, 60, .01), (-1.6, 60, .01)], np.array([[0, 1, 2, 3]]), 'path', False)
    def bx(c, s_, mat): v, f = box(c, s_, None, .02); poly('bx', v, f, mat, False)
    emit('win', (.05, .08, .10), 1.0)
    for x, y, w, l in ((-9.5, 24, 7, 5), (8, 30, 8, 6), (17, 19, 6, 9), (-12, 6, 6, 9), (-12, -8, 6, 9)): bx((x, y, 2.2), (w, l, 4.4), 'house'); bx((x, y, 4.75), (w + 1, l + 1, .8), 'roof'); [bx((x + (-w / 2 if x > 0 else w / 2), y + e, 1.9), (.06, 1.1, 1.4), 'win') for e in (-2, 1.6)]
    k = 26000; hp = np.stack([g.uniform(8.2, 9.4, k), g.uniform(-26, 26, k), 1.35 * g.random(k) ** .6], -1); hp[:, 2] *= 1 + .16 * fb(hp[:, 1] * .8, hp[:, 1] * 0, 3); s_hedge = hp
    m, n = look.new('lf'); P = n('ShaderNodeNewGeometry').outputs['Position']; c = n.mix(n.ramp(n.noise(P, 2, 3), .35, .65), (.04, .17, .015), (.20, .36, .03)); d = n('ShaderNodeBsdfDiffuse'); t = n('ShaderNodeBsdfTranslucent'); n.link(c, d.inputs[0]); n.link(c, t.inputs[0]); x = n('ShaderNodeMixShader', i={0: .45}); n.link(d.outputs[0], x.inputs[1]); n.link(t.outputs[0], x.inputs[2]); look.out(n, x.outputs[0], False)
    a = g.normal(size=(len(s_hedge), 3)); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, g.normal(size=a.shape)); b /= np.linalg.norm(b, axis=1)[:, None]; w = .11; poly('hedge', np.stack([s_hedge - a * w, s_hedge + b * w * .6, s_hedge + a * w, s_hedge - b * w * .6], 1).reshape(-1, 3), np.arange(4 * len(a)).reshape(-1, 4), 'lf', False); bx((8.9, 0, .5), (.7, 52, 1.0), 'bark')
    for tx_, ty, s in ((3.4, 9, 1.0), (-4.6, 12, 1.2), (6.0, 16, 1.4), (-2.9, 21, 1.2), (10, 1.6, 1.25), (12, -6.8, 1.0), (9.5, 7.5, 1.4), (13, 4.5, 1.2), (12.5, -1.2, .9), (-6.5, -4, 1.2), (-6, 3.5, 1.1)):
        poly('tr', *tube(np.array([(tx_, ty, 0), (tx_ + .1, ty, 1.4 * s), (tx_, ty, 2.6 * s)]), .14 * s, 10), 'bark'); k = 7000; q = g.normal(size=(k, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; ctr = np.array((tx_, ty, 3.4 * s)) + q * (g.uniform(.5, 1, k) ** .5)[:, None] * np.array((1.6, 1.6, 1.25)) * s * (1 + .25 * fb3(q * 2 + tx_, 2))[:, None]
        a = g.normal(size=(k, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, g.normal(size=(k, 3))); b /= np.linalg.norm(b, axis=1)[:, None]; w = .085 * s; v = np.stack([ctr - a * w, ctr + b * w * .5, ctr + a * w, ctr - b * w * .5], 1).reshape(-1, 3); poly('lfs', v, np.arange(4 * k).reshape(-1, 4), 'lf', False)
def dropmat(name='drop', k=.30, em=(.90, .96, 1.0), lo=.16):
    """cheap water: see-through middle, bright rim, a sharp sun glint. no refraction, so thousands of drops stay fast"""
    m, n = look.new(name); lw = n('ShaderNodeLayerWeight', i={'Blend': .45}); g = n('ShaderNodeBsdfPrincipled', i={'Base Color': (.80, .90, 1, 1), 'Roughness': .05, 'Specular IOR Level': 1.0, 'Emission Color': (*em, 1), 'Emission Strength': k}); t = n('ShaderNodeBsdfTransparent', i={'Color': (.96, .98, 1, 1)}); x = n('ShaderNodeMixShader'); n.link(n.ramp(lw.outputs['Facing'], .05, .95, lo, .95), x.inputs[0]); n.link(t.outputs[0], x.inputs[1]); n.link(g.outputs[0], x.inputs[2]); look.out(n, x.outputs[0], False)
def mistmat(name='mist', col=(1, .97, .90), k=1.0):
    m, n = look.new(name); uv = n('ShaderNodeTexCoord').outputs['UV']; d = n('ShaderNodeVectorMath', operation='DISTANCE', i={1: (.5, .5, 0)}); n.link(uv, d.inputs[0]); a = n.m('MULTIPLY', n.m('POWER', n.ramp(d.outputs['Value'], .5, .02), 1.5), n.ramp(n.noise(n('ShaderNodeNewGeometry').outputs['Position'], 34, 4, .6), .30, .75)); e = n('ShaderNodeEmission', i={'Color': (*col, 1), 'Strength': k}); t = n('ShaderNodeBsdfTransparent'); x = n('ShaderNodeMixShader'); n.link(n.m('MULTIPLY', a, n.attr('op')), x.inputs[0]); n.link(t.outputs[0], x.inputs[1]); n.link(e.outputs[0], x.inputs[2]); look.out(n, x.outputs[0], False)
class Spray:
    """a sneeze in the air: drops born during the first .3 s, thrown forward, slowed by the air, sinking; plus soft mist cards and a few strings"""
    def __init__(s, n=4200, seed=3, reach=(.10, .62), spread=.24, big=.03, tau=.20, r=(.00030, .0012), rb=(.0012, .0030), nm=26, cloud=.10, op=.16, sub=1, dur=.26):
        g = np.random.default_rng(seed); s.n = n; s.b = g.uniform(0, 1, n) ** 1.6 * dur; an = np.abs(g.normal(size=n)) * spread; ph = g.uniform(0, 6.283, n); s.loc = np.stack([np.cos(an), np.sin(an) * np.cos(ph), np.sin(an) * np.sin(ph)], -1); s.D = reach[0] + (reach[1] - reach[0]) * g.uniform(0, 1, n) ** .75; bg = g.random(n) < big; s.r = np.where(bg, g.uniform(*rb, n), r[0] + (r[1] - r[0]) * g.random(n) ** 3); s.tau = tau * g.uniform(.7, 1.3, n) * np.where(bg, 1.5, 1); s.fall = np.where(bg, 1.0, .12); s.j = g.normal(size=(n, 3)); s.nm = nm; s.cl = cloud; s.op = op; s.mg = g.uniform(0, 1, (nm, 6)); s.S0, s.F0 = ico(sub); s.ob = []; s.gr = g; s.tgt = None
    def frame(s, t, M_, AX, cam_, gather=0.0):
        """t = seconds since the blast (already slowed if slow motion)"""
        for o in s.ob: D.objects.remove(o)
        s.ob = []
        if t <= 0: return
        AX = V(*AX); AX /= np.linalg.norm(AX); AU = np.cross(AX, (0, 0, 1)); AU /= np.linalg.norm(AU); AV = np.cross(AU, AX); on = t > s.b; a = np.clip(t - s.b, 0, None); d = s.loc @ np.stack([AX, AU, AV]); q = 1 - np.exp(-a / s.tau); p = V(*M_) + d * (s.D * q)[:, None] + s.j * (.003 + .010 * q[:, None]); p[:, 2] -= .5 * 1.6 * s.fall * a * a; sp = s.D / s.tau * np.exp(-a / s.tau); st = 1 + np.clip(sp * .55, 0, 2.2)
        if s.tgt is not None and gather > 0: e = np.clip(gather * 1.35 - s.gt * .35, 0, 1); e = (e * e * (3 - 2 * e))[:, None]; p = p * (1 - e) + s.tgt * e + s.j * .0011 * e; st = st * (1 - e[:, 0]) + e[:, 0]
        u = np.cross(d, (0, 0, 1.0)); u /= np.linalg.norm(u, axis=1)[:, None] + 1e-9; w = np.cross(d, u); r = s.r * np.clip(a / .02, 0, 1); S0, F0 = s.S0, s.F0; k = np.flatnonzero(on); v = p[k][:, None] + r[k][:, None, None] * (S0[None, :, :1] * d[k][:, None] * st[k][:, None, None] + S0[None, :, 1:2] * u[k][:, None] + S0[None, :, 2:] * w[k][:, None]); f = (F0[None] + (np.arange(len(k)) * len(S0))[:, None, None]).reshape(-1, 3)
        o = poly('drops', v.reshape(-1, 3), f, 'drop'); o.visible_shadow = o.visible_diffuse = False; s.ob.append(o); C = V(*cam_); Vv, Ff, UV, OP_ = [], [], [], []; fw = V(*M_) - C; fw /= np.linalg.norm(fw); ri = np.cross(fw, (0, 0, 1)); ri /= np.linalg.norm(ri); up = np.cross(ri, fw)
        for i, m in enumerate(s.mg):
            b = m[0] * .2
            if t <= b: continue
            q_ = 1 - math.exp(-(t - b) / .22); L = (.06 + .55 * m[1]) * q_; p = V(*M_) + AX * L + (AU * (m[2] - .5) + AV * (m[3] - .5)) * .55 * L; R = s.cl * (.35 + .9 * L / .5) * (.7 + .6 * m[4]); Vv += [p - ri * R - up * R, p + ri * R - up * R, p + ri * R + up * R, p - ri * R + up * R]; UV += [(0, 0), (1, 0), (1, 1), (0, 1)]; OP_ += [s.op * min(1, (t - b) / .05) * math.exp(-(t - b) / 1.1) * (1 - .8 * gather)] * 4; Ff.append([4 * len(Ff) + j for j in range(4)])
        if Ff: o = poly('mist', Vv, np.array(Ff), 'mist', uv=UV, tags={'op': OP_}); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; s.ob.append(o)
class Boy(Shot):
    haze = {}; expo = -.22; tb = 40
    def boy(s, loc=(0, 0, 0), yaw=0, cu=True):
        g = s.g = Guy('boy', loc, yaw); tee(g); teethfix(g); g.pose([(0, {}, (0, 0, 0))]); s.k = skin_cu(g) if cu else (lambda *a, **k: 0); hair_on(g, 60000 if cu else 40000)
        for o in hface.meshes(g.rig):
            for kb in o.data.shape_keys.key_blocks: kb.slider_max = 2.0
        look.S.frame_set(1); bpy.context.view_layer.update(); H = np.array(g.rig.matrix_world @ g.rig.pose.bones['head'].matrix); s.iH = np.linalg.inv(H); body = next(o for o in g.rig.children_recursive if o.name.endswith('.body')); a = verts(body); hb = H[:3, 3]; c = np.where((a[:, 2] > hb[2] - .02) & (a[:, 2] < hb[2] + .08), (a - hb) @ np.array(g.d((0, 1, 0))), 9); N_ = a[int(np.argmin(c))]; s.lN = (s.iH @ np.r_[N_, 1])[:3]; s.lM = (s.iH @ np.r_[N_ + np.array(g.d((0, .012, -.040))), 1])[:3]; s.lF = s.iH[:3, :3] @ np.array(g.d((0, -1, 0))); return g
    def head(s): H = np.array(s.g.rig.matrix_world @ s.g.rig.pose.bones['head'].matrix); R = lambda p: H[:3, :3] @ p + H[:3, 3]; return R(s.lN), R(s.lM), H[:3, :3] @ s.lF / np.linalg.norm(H[:3, :3] @ s.lF)
    def light(s, az=52, view=.92): sky(hdr='kloofendal_48d_partly_cloudy_puresky_2k', sun_az=70, light=.30, view=view, sat=1.25, top=(.35, .60, .98), topk=.4, gam=1.0); sun(az, 42, 8.0, (1.0, .84, .58), .6); sun(-152, 40, 4.2, (1.0, .86, .66), 1.2)
    def sneeze(s, tb, back=1.0, after=1.0):
        """head tips back with the tickle, a held breath, then snaps forward"""
        g = s.g; B = lambda k: dict(spine_02=(-3 * k, 0, 0), spine_03=(-4 * k, 0, 0), neck_01=(-6 * k, 0, 0), head=(-11 * k, 2 * k, 0)); F = lambda k: dict(spine_01=(5 * k, 0, 0), spine_02=(7 * k, 0, 0), spine_03=(6 * k, 0, 0), neck_01=(8 * k, 0, 0), head=(9 * k, -3 * k, 0)); P0 = FACE(PRE); P1 = FACE({**PRE, 'eyeBlinkLeft': .85, 'eyeBlinkRight': .80, 'noseSneerLeft': .95, 'noseSneerRight': 1.05, 'jawOpen': .46}); B1 = FACE(BLAST); Z = FACE(dict(eyeBlinkLeft=1, eyeBlinkRight=1, eyeSquintLeft=.5, eyeSquintRight=.5, noseSneerLeft=.35, noseSneerRight=.35, jawOpen=.16, browInnerUp=.2))
        ks = [(0, B(.35), (0, 0, 0)), (max(.05, tb - .45), B(.75 * back), (0, .004, 0)), (tb - .10, B(1.15 * back), (0, .008, .002)), (tb - .03, B(1.10 * back), (0, .008, .002)), (tb + .09, F(after), (0, -.012, -.006)), (tb + .30, F(.92 * after), (0, -.012, -.005)), (tb + .9, F(.45 * after), (0, -.004, 0)), (tb + 1.6, F(.1), (0, 0, 0))]; g.pose(ks); g.face([(0, P0), (max(.04, tb - .5), P0), (tb - .12, P1), (tb - .03, P1), (tb + .06, B1), (tb + .42, B1), (tb + .85, Z), (tb + 1.6, FACE(dict(eyeSquintLeft=.4, eyeSquintRight=.4)))])
@shot
class b01(Boy):
    """straight into the sneeze: the tickle, the held breath, then thousands of drops at the camera"""
    def build(s): street(); s.boy(); s.light(); dropmat(); mistmat(); s.sneeze(TB, after=.30); s.sp = Spray(5200, reach=(.08, .70), spread=.27); s.fl = area((0, 0, 0), (0, -1, 1), .25, 1.1, (1, .95, .88))
    def frame(s, t, d):
        s.set(t); bpy.context.view_layer.update(); N, Mo, F = s.head(); u = ease((t - TB + .03) / .10); s.k(u * (1 - .8 * ease((t - TB - .5) / .5)), .35 * u); N0 = getattr(s, 'N0', None); N0 = N if N0 is None else N0 + (N - N0) * .5; s.N0 = None; N0 = V(-.012, -.17, 1.225) * .45 + N * .55 + V(-.010, 0, 0)
        sh = .010 * math.exp(-7 * max(0, t - TB)) * (t > TB); j = V(math.sin(71 * t), math.cos(83 * t), math.sin(97 * t)) * sh; p = kcam([(0, N0 + V(-.24, -.52, -.055), N0 + V(.0, .05, .022), 58), (TB, N0 + V(-.24, -.45, -.085), N0 + V(.0, .055, .022), 58), (TB + .25, N0 + V(-.25, -.47, -.11), N0 + V(-.010, .03, -.006), 52), (d, N0 + V(-.27, -.54, -.10), N0 + V(-.01, .03, -.004), 52)], t, focus=tuple(N + V(-.01, -.01, .01)), fstop=5.6, shake=.0008); o = look.S.camera; o.location = V(*o.location) + j; s.fl.location = V(*p) + V(-.3, 0, .35)
        C = np.array(o.location); ax = (C - Mo) / np.linalg.norm(C - Mo); ax = .60 * F + .52 * ax + V(.06, 0, 0); s.sp.frame((t - TB) * .62, Mo, ax, C)

def sundisc(c, dr, dist=60, r=6.5, k=2.2):
    """the glaring sun: a hot core, a wide glow, thin rays. dr = direction from the camera"""
    dr = V(*dr) / np.linalg.norm(dr); p = V(*c) + dr * dist; halo('sunA', p, r * .5, (1.0, .90, .66), 9 * k, c); halo('sunB', p * .999 + V(*c) * .001, r * 3.2, (1.0, .62, .24), .30 * k, c)
    m, n = look.new('sunray'); uv = n('ShaderNodeTexCoord').outputs['UV']; sp = n('ShaderNodeSeparateXYZ'); n.link(uv, sp.inputs[0]); X, Y = n.m('SUBTRACT', sp.outputs[0], .5), n.m('SUBTRACT', sp.outputs[1], .5); an = n.m('ARCTAN2', Y, X); cb = n('ShaderNodeCombineXYZ'); n.link(n.m('ADD', n.m('MULTIPLY', n.m('COSINE', an), 3), val(n, 'sp', 0)), cb.inputs[0]); n.link(n.m('MULTIPLY', n.m('SINE', an), 3), cb.inputs[1]); d = n.m('SQRT', n.m('ADD', n.m('MULTIPLY', X, X), n.m('MULTIPLY', Y, Y))); a = n.m('MULTIPLY', n.m('POWER', n.ramp(d, .5, .02), 3), n.ramp(n.noise(cb.outputs[0], 2.3, 3, .6), .50, .74)); e = n('ShaderNodeEmission', i={'Color': (1, .78, .44, 1)}); n.link(n.m('MULTIPLY', a, .8 * k), e.inputs['Strength']); t = n('ShaderNodeBsdfTransparent'); x = n('ShaderNodeAddShader'); n.link(t.outputs[0], x.inputs[0]); n.link(e.outputs[0], x.inputs[1]); look.out(n, x.outputs[0], False)
    o = poly('halo', [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], np.array([[0, 1, 2, 3]]), 'sunray', uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; aim(o, p * .998 + V(*c) * .002, r * 5, c); return [q for q in D.objects if q.name.startswith('halo')]
class SunBoy(Boy):
    """side view, the sun stands in the picture in front of him"""
    SD = (1.0, -.30, .50)
    def light(s): sky(hdr='kloofendal_48d_partly_cloudy_puresky_2k', sun_az=-20, light=.26, view=.80, sat=1.25, top=(.35, .60, .98), topk=.4, gam=1.0); sun(-38, 38, 6.0, (1.0, .80, .50), .6); sun(200, 34, 1.9, (.80, .90, 1.0), 6)
@shot
class b02(SunBoy):
    """still squinting, he lifts his hand against a glaring sun"""
    def build(s):
        street(); g = s.boy(cu=False); s.light(); dropmat(); mistmat(); up_ = dict(spine_03=(-5, 0, 0), neck_01=(-7, 0, 0), head=(-14, 0, 0)); g.pose([(0, dict(spine_03=(7, 0, 0), neck_01=(8, 0, 0), head=(12, 0, 0)), (0, -.01, 0)), (.55, up_, (0, 0, 0)), (1.9, {k: (v[0] * 1.15, 0, 0) for k, v in up_.items()}, (0, 0, 0))])
        look.S.frame_set(30); bpy.context.view_layer.update(); N = V(*s.head()[0]); w = g.w; fw = g.d((0, -1, 0)); lf = g.d((1, 0, 0)); e = Vector(N) + Vector((.0, -.012, .060)); s0 = w((.21, .02, .64)); fd = (-lf * .95 - fw * .05 + UP * .20).normalized(); wr = e + Vector((.118, .020, -.012)); g.arm('l', [(0, s0, DN, -lf, w((.24, .10, .86))), (.10, s0, DN, -lf, w((.24, .10, .86))), (.40, w((.25, -.24, 1.00)), (UP + fw * .4).normalized(), -lf, w((.36, .05, .86))), (.72, wr, fd, DN, w((.42, -.10, 1.00))), (1.9, wr + Vector((0, .002, .002)), fd, DN, w((.42, -.10, 1.00)))]); g.fingers('l', dict(thumb=10, index=8, middle=10, ring=12, pinky=16))
        l0 = w((-.21, .03, .64)); g.arm('r', [(0, l0, DN, lf, w((-.24, .12, .86)))]); g.fingers('r', dict(thumb=18, index=24, middle=28, ring=32, pinky=36)); q = FACE(dict(eyeSquintLeft=1, eyeSquintRight=1, eyeBlinkLeft=.42, eyeBlinkRight=.42, browDownLeft=.7, browDownRight=.7, noseSneerLeft=.5, noseSneerRight=.5, mouthStretchLeft=.4, mouthStretchRight=.4, mouthUpperUpLeft=.3, mouthUpperUpRight=.3, jawOpen=.10, cheekSquintLeft=.7, cheekSquintRight=.7)); g.face([(0, FACE(dict(eyeBlinkLeft=1, eyeBlinkRight=1, jawOpen=.3))), (.35, FACE(dict(eyeBlinkLeft=1, eyeBlinkRight=1, jawOpen=.12))), (.6, q), (1.9, q)]); s.N = N
        s.sp = Spray(1800, reach=(.15, .75), spread=.30, seed=9, op=.13); s.c0 = N + V(-1.30, -.02, -.22); s.hs = sundisc(s.c0, s.SD); area(tuple(N + V(-1.0, -.5, .1)), tuple(N), .6, 4, (.85, .92, 1.0))
    def frame(s, t, d): s.set(t); N = s.N; p = kcam([(0, N + V(-1.18, .12, -.10), N + V(0, -.10, -.02), 40), (d, N + V(-1.42, .10, -.34), N + V(0, -.16, .10), 34)], t, focus=tuple(N), fstop=1.6, shake=.004); setv('sunray', 'sp', .25 * t); s.sp.frame(.55 + t * .5, N + V(0, -.02, -.04), (0, -1, -.25), p)
@shot
class b10(SunBoy):
    """the blast from the side in slow motion, every drop lit by the sun behind it"""
    def light(s): sky(hdr='kloofendal_48d_partly_cloudy_puresky_2k', sun_az=-20, light=.20, view=.36, sat=1.2, top=(.25, .45, .80), topk=.5, gam=1.1); sun(-28, 40, 7.5, (1.0, .82, .54), .6); sun(200, 34, 1.4, (.80, .90, 1.0), 6)
    def build(s):
        street(); g = s.boy(); sides_down(g, .85); s.light(); dropmat(k=.55); mistmat(k=1.1); g.pose([(0, dict(neck_01=(4, 0, 0), head=(2, 0, 0)), (0, 0, 0)), (.5, dict(spine_03=(3, 0, 0), neck_01=(8, 0, 0), head=(5, 0, 0)), (0, -.008, 0)), (2.6, dict(spine_03=(5, 0, 0), neck_01=(10, 0, 0), head=(8, 0, 0)), (0, -.012, 0))]); B = FACE(BLAST); g.face([(0, FACE({**BLAST, 'jawOpen': .5})), (.25, B), (2.6, B)]); s.sp = Spray(11000, reach=(.10, .74), spread=.25, seed=5, big=.022, nm=34, cloud=.09, op=.15, dur=.30, r=(.00026, .00115)); look.S.frame_set(1); bpy.context.view_layer.update(); s.N = V(*s.head()[0]); area(tuple(s.N + V(-1.0, -.3, .3)), tuple(s.N), .5, 5, (1.0, .92, .84)); s.l2 = area(tuple(s.N + V(.7, -.75, .55)), tuple(s.N + V(0, -.3, -.05)), .4, 16, (1.0, .84, .58))
    def frame(s, t, d):
        s.set(t); bpy.context.view_layer.update(); N, Mo, F = s.head(); s.k(1, .4); n0 = s.N; p = kcam([(0, n0 + V(-.80, .02, -.03), n0 + V(0, -.06, -.01), 42), (d, n0 + V(-1.16, -.32, .02), n0 + V(0, -.165, -.03), 37)], t, focus=tuple(Mo + V(0, -.05, 0)), fstop=2.8, shake=.001); s.sp.frame(.035 + .50 * (t / d) ** .85, Mo, F * .9 + V(0, -.25, -.04), p)
@shot
class b15(SunBoy):
    """under the sun again: he fills up, sneezes, and the drops spell the name"""
    def build(s):
        street(); g = s.boy(cu=False); sides_down(g, .85); s.light(); dropmat(k=.62, em=(1.0, .95, .84), lo=.30); mistmat(); s.bt = rel('b15', "אצ'ו") - .06; s.sneeze(s.bt, 1.0, .5); g.face([(s.bt + .95, FACE(hface.SURPRISE, dict(jawOpen=.25))), (s.bt + 1.25, FACE(hface.SMILE, dict(browInnerUp=.6, browOuterUpLeft=.6, browOuterUpRight=.6))), (s.bt + 2.4, FACE(hface.SMILE, dict(browInnerUp=.6, browOuterUpLeft=.6, browOuterUpRight=.6)))]); s.N = V(*s.head()[0]); N = s.N; from PIL import Image, ImageDraw, ImageFont; im = Image.new('L', (1500, 420), 0); f = ImageFont.truetype(R1 + '/popcorn/rubik-la.ttf', 330); dr = ImageDraw.Draw(im); w_ = dr.textlength('ACHOO', font=f); dr.text((750 - w_ / 2, 10), 'ACHOO', font=f, fill=255); a = np.asarray(im); yy, xx = np.nonzero(a > 128); G = np.random.default_rng(2); n = 9000; i = G.integers(0, len(yy), n); sc = .66 / w_
        s.sp = Spray(n, reach=(.12, .70), spread=.26, seed=11, big=0, nm=26, dur=.20, r=(.0011, .0024), tau=.16); u = (xx[i] + G.random(n) - 750) * sc; v = -(yy[i] + G.random(n) - 200) * sc; s.LC = N + V(.02, -.19, .26); s.sp.tgt = s.LC + np.stack([G.normal(0, .006, n), -u, v], -1); s.sp.gt = np.clip((u / .35 + 1) / 2 * .8 + .2 * G.random(n), 0, 1)
        s.c1 = N + V(-1.60, -.205, .0); s.hs = sundisc(s.c1, (1.0, -.33, .62), k=1.5); area(tuple(N + V(-1.0, -.5, .1)), tuple(N), .6, 4, (.85, .92, 1.0)); s.l2 = area(tuple(N + V(-.6, -.7, .7)), tuple(s.LC), .5, 0, (1.0, .9, .7))
    def frame(s, t, d):
        s.set(t); bpy.context.view_layer.update(); N, Mo, F = s.head(); n0 = s.N; p = kcam([(0, n0 + V(-1.30, -.06, -.12), n0 + V(0, -.12, .08), 36), (s.bt - .1, n0 + V(-.98, .0, -.05), n0 + V(0, -.035, .05), 38), (s.bt + .45, s.c1, n0 + V(0, -.175, .125), 38), (d, s.c1 + V(.05, 0, 0), n0 + V(0, -.180, .13), 38)], t, focus=tuple(N + V(0, -.1, 0)), fstop=2.2, shake=.0015); setv('sunray', 'sp', .25 * t); q = t - s.bt; s.sp.frame(q * .8, Mo, F * .8 + V(0, -.2, .28), p, min(1, max(0, (q - .10) / .55))); s.l2.data.energy = 6 * ease(q / .5) if q > 0 else 0
@shot
class b03(Shot):
    """inside the nose, looking out: dust, pepper and pollen fly in and stick to the hairs and the wet wall"""
    haze = {}; expo = -.1; tb = 24
    def build(s):
        sky(hdr='kloofendal_48d_partly_cloudy_puresky_2k', sun_az=-60, light=.5, view=1.0, sat=1.15, top=(.35, .60, .98), topk=.4, gam=1.0); flesh('nwall', (.50, .10, .075), (.72, .26, .19), .24, .8, .010, 9, .55, .9, .3, (1.0, .10, .03), vsc=3.0); g = np.random.default_rng(12); A = np.linspace(0, 2 * np.pi, 220, endpoint=False); Yy = np.linspace(-1.0, 3.2, 200); a, y = np.meshgrid(A, Yy)
        rad = lambda a, y: (1.05 + .20 * np.sin(y * 1.3) - .22 * np.exp(-((y + 1.0) / .28) ** 2)) * (1 + .17 * np.cos(2 * a) + .06 * np.sin(3 * a + y)); s.rad = rad; r = rad(a, y); P = np.stack([np.cos(a) * r * .86, y, np.sin(a) * r * 1.10], -1).reshape(-1, 3); r2 = (1 - .055 * fb3(P * 2.6, 4) - .025 * np.abs(fb3(P * 5, 2)))[:, None]; P[:, [0, 2]] *= r2; i = np.arange(220 * 200).reshape(200, 220); f = np.stack([i[:-1], i[1:], np.roll(i, -1, 1)[1:], np.roll(i, -1, 1)[:-1]], -1).reshape(-1, 4); s.w = poly('nose', P, f, 'nwall'); s.P0 = P
        m, n = look.new('nhair'); v = n.attr('rest', True); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .30, 'Specular IOR Level': .7, 'Coat Weight': .6, 'Coat Roughness': .15}); n.link(n.mix(n.ramp(n.attr('along'), 0, 1), (.030, .014, .008), (.10, .050, .025)), b.inputs['Base Color']); look.out(n, b.outputs[0], False); H, al, s.hp = [], [], []
        for q in range(66):
            an = g.uniform(0, 6.283); yy = -.95 + 1.3 * g.random() ** 1.5; r = rad(an, yy) * .97; p = V(math.cos(an) * r * .86, yy, math.sin(an) * r * 1.10); inn = -p * V(1, 0, 1); inn /= np.linalg.norm(inn); L = g.uniform(.28, .58); u = np.linspace(0, 1, 16)[:, None]; sd = g.normal(size=3) * .22; c = p + inn * L * (u - .28 * u * u) + V(0, -.75, 0) * L * u ** 1.7 + sd * L * u * u; v_, f_ = tube(c, .0125 * (1 - .85 * u[:, 0]) * g.uniform(.7, 1.2), 7); H.append((v_, f_)); al.append(np.r_[np.repeat(u[:, 0], 7), 0, 1]); s.hp.append(c)
        v_, f_ = merge(H); s.hr = poly('nh', v_, f_, 'nhair', tags={'along': np.concatenate(al)}); s.h0 = v_; s.ha = np.concatenate(al); M_ = []          # mucus drops on the wall
        for q in range(110): an = g.uniform(0, 6.283); yy = g.uniform(-.9, 1.6); r = rad(an, yy) * .955; M_.append((sphere(16, 10)[0] * V(1, 1.3, 1) * g.uniform(.014, .05) + V(math.cos(an) * r * .86, yy, math.sin(an) * r * 1.10), sphere(16, 10)[1]))
        m, n = look.new('muc2'); lw = n('ShaderNodeLayerWeight', i={'Blend': .4}); p_ = n('ShaderNodeBsdfPrincipled', i={'Base Color': (.86, .74, .50, 1), 'Roughness': .06, 'Specular IOR Level': .9}); t_ = n('ShaderNodeBsdfTransparent', i={'Color': (.98, .92, .78, 1)}); x = n('ShaderNodeMixShader'); n.link(n.ramp(lw.outputs['Facing'], .0, .9, .22, .95), x.inputs[0]); n.link(t_.outputs[0], x.inputs[1]); n.link(p_.outputs[0], x.inputs[2]); look.out(n, x.outputs[0], False); poly('mucd', *merge(M_), 'muc2')
        plain('dust', (.36, .33, .30), .95, (.20, .18, .16), 30, 1, .006, haze=False, sheen=.4); plain('pep', (.045, .028, .018), .75, (.20, .13, .07), 14, 1.0, .010, haze=False); plain('pol', (.95, .60, .05), .5, (.85, .42, .02), 12, .6, .006, haze=False, sss=.3, srad=(1, .6, .2), ssc=.03)
        D3, F3 = ico(4)
        def dust(k): h = np.random.default_rng(k); L = [(ico(2)[0] * (1 + .5 * fb3(ico(2)[0] * 3 + k, 3))[:, None] * .055 * V(1, .8, .7), ico(2)[1])]; T4 = [tube(spline([h.normal(size=3) * .04, h.normal(size=3) * .055, h.normal(size=3) * .07, h.normal(size=3) * .08], 24)[0], .0028, 5) for _ in range(6)]; v0, f0 = L[0]; o1 = poly('du', v0, f0, 'dust'); v1, f1 = merge(T4); o2 = poly('duf', v1, f1, 'dust'); o2.parent = o1; return o1
        def pepper(k): d_ = D3 * (1 + .28 * fb3(D3 * 1.7 + k, 2))[:, None]; h = np.random.default_rng(k); 
        def pepper(k):
            h = np.random.default_rng(k); d_ = D3 * (1 + .25 * fb3(D3 * 1.6 + k, 2) - .10 * np.abs(fb3(D3 * 4 + k, 3)))[:, None]
            for _ in range(5): nn = h.normal(size=3); nn /= np.linalg.norm(nn); q = d_ @ nn; lim = h.uniform(.45, .8); d_ = d_ - np.clip(q - lim, 0, None)[:, None] * nn * .92
            return poly('pp', d_ * .085, F3, 'pep')
        def pollen(k): i = np.arange(64); z = 1 - 2 * (i + .5) / 64; an = 2.39996 * i; S_ = np.stack([np.sqrt(1 - z * z) * np.cos(an), np.sqrt(1 - z * z) * np.sin(an), z], -1); q = (D3 @ S_.T).max(1); d_ = D3 * (1 + .34 * ss(q, .955, .999) ** 1.6 - .05 * ss(q, .93, .90))[:, None]; return poly('pol', d_ * .095, F3, 'pol')
        s.G = []; t0 = [rel('b03', w) for w in ('באבק', 'פלפל', 'אבקת')]; gap = {0: .15, 40: .085, 80: .085}; t0[0] -= .95
        for mk, t1, cnt, off in ((dust, t0[0], 11, 0), (pepper, t0[1], 9, 40), (pollen, t0[2], 11, 80)):
            for i in range(cnt):
                o = mk(i % 4 + off) if i < 4 else None
                if o is None: src = s.G[-4][0]; o = src.copy(); link(o); [(lambda c_: (link(c_), setattr(c_, 'parent', o)))(c.copy()) for c in src.children]
                hit = i % 5 != 0 or i == 0; an = [5.2, 4.0, 4.7, 3.4, 5.9, .5, 4.35, 2.8, 5.5, 1.3, 2.1][(i + off // 13) % 11] + off * .006; ye = g.uniform(.15, 1.0); r = s.rad(an, ye) * .90; e = V(math.cos(an) * r * .86, ye, math.sin(an) * r * 1.10); st = V(g.uniform(-.35, .35), -3.4, g.uniform(-.4, .4)); s.G.append((o, t1 - .28 + gap[off] * i, st, e, g.normal(size=3), g.uniform(1.0, 1.5) * (1.35 if i < 2 else 1)))
        s.l = area((.0, -1.6, .2), (0, 1, 0), 1.2, 34, (1.0, .95, .86)); s.l2 = area((.2, 2.6, .3), (0, 0, 0), .5, 7, (1.0, .62, .46)); s.l3 = area((-.35, .9, .55), (.5, -.2, -.5), .3, 3.2, (1.0, .82, .66))
    def frame(s, t, d):
        s.set(t); hits = [q[1] + .55 for q in s.G if q[1] + .55 < t]; sh = sum(math.exp(-9 * (t - h)) for h in hits[-6:]) if hits else 0; tk = min(1, sh * .5)
        for o, t0, a, e, sp_, sc in s.G:
            u = (t - t0) / .55; o.hide_render = u < 0; [setattr(c, 'hide_render', u < 0) for c in o.children]
            if u < 0: continue
            v = min(1, u); w = 1 - (1 - v) ** 1.6; m_ = a + (e - a) * w + V(.10 * math.sin(5 * v + sp_[0]), 0, .12 * math.sin(4 * v + sp_[1])) * (1 - v) ** .5; o.location = m_; sq = math.exp(-14 * max(0, u - 1)) * (u > 1); o.scale = (sc * (1 + .12 * sq),) * 3; k = (v * 2.2 + .25 * sq); o.rotation_euler = tuple(sp_ * 1.6 * k)
        wob = .055 * s.ha[:, None] * (np.sin(9 * t + s.h0[:, 1:2] * 6 + s.h0[:, :1] * 4) * V(1, .4, .8)) * (.35 + 1.6 * tk); s.hr.data.vertices.foreach_set('co', (s.h0 + wob).ravel()); s.hr.data.update(); s.w.data.vertices.foreach_set('co', (s.P0 * V(1 - .025 * tk, 1, 1 - .025 * tk)).ravel()); s.w.data.update(); al = rel('b03', 'פרחים'); q = ease((t - al) / .5); [setv('nwall', a, b) for a, b in zip(('gx', 'gy', 'gz', 'gr', 'glow'), (.5, .3, -.6, 1.1, .7 * q * (.7 + .3 * math.sin(18 * t))))]
        kcam([(0, V(.10, 2.75, .10), V(-.02, -1, -.22), 25), (rel('b03', 'פלפל'), V(-.12, 2.35, .14), V(.05, -1, -.34), 26), (d, V(.04, 2.05, .16), V(.0, -1, -.46), 27)], t, focus=(0, .3, -.4), fstop=0, shake=.010 + .02 * tk)
