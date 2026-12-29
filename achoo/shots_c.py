# b05 one in five; b11 the drops race a car; b12, b13 the man who held it in
def _mh():
    """car and asphalt of the manhole film, in our scene"""
    import importlib.util
    q = {}
    for nm in ('lib', 'street'):
        sp = importlib.util.spec_from_file_location(nm, f'{R1}/manhole/{nm}.py'); m = importlib.util.module_from_spec(sp); sys.modules[nm] = m; sp.loader.exec_module(m); q[nm] = m; q['lib'].S = look.S
    return q['lib'], q['street']
@shot
class b05(Boy):
    """five people in the sun; only one of them sneezes"""
    def build(s):
        street(); s.t1 = rel('b05', 'מכל'); s.boy((0, 0, 0), 0, cu=False); sides_down(s.g, .8); s.light(az=-60); dropmat(); mistmat(); s.sneeze(s.t1, 1.0, .6); s.sp = Spray(2600, reach=(.08, .55), spread=.27, seed=21); s.O_ = []; look.S.frame_set(1); bpy.context.view_layer.update(); s.N = V(*s.head()[0])
        for i, (nm, x, y, yaw) in enumerate((('dred', -.36, .55, 8), ('dman', .38, .60, -8), ('dafm', -.62, 1.35, 9), ('dold', .04, 1.45, 0))):
            g = Guy(nm, (x, y, 0), yaw); sides_down(g); sd = 1 if x < 0 else -1; look_ = dict(neck_01=(6, 0, 20 * sd), head=(9, 0, 24 * sd)); ca = dict(spine_03=(-2, 0, 0), head=(-6, 0, 3 * sd)); g.pose([(0, ca, (0, 0, 0)), (s.t1 + .10, ca, (0, 0, 0)), (s.t1 + .42 + .05 * i, look_, (.02 * sd * -1, 0, 0)), (3.2, look_, (.02 * -sd, 0, 0))]); sq = FACE(dict(eyeSquintLeft=.55, eyeSquintRight=.55, mouthSmileLeft=.35, mouthSmileRight=.35)); g.face([(0, sq), (s.t1 + .05, sq), (s.t1 + .20, FACE(hface.SURPRISE)), (s.t1 + .6, FACE(hface.SURPRISE, dict(jawOpen=.2))), (3.2, FACE(dict(browInnerUp=.5, browOuterUpLeft=.5, browOuterUpRight=.5)))]); s.O_.append(g)
        area((-.8, -2.2, 2.3), (0, .3, 1.35), .9, 10, (1, .93, .84))
    def frame(s, t, d):
        s.set(t); bpy.context.view_layer.update(); N, Mo, F = s.head(); n0 = s.N; p = kcam([(0, n0 + V(-.60, -2.9, .16), n0 + V(.02, .5, .02), 42), (s.t1 - .05, n0 + V(-.15, -2.45, .12), n0 + V(.02, .4, .02), 42), (d, n0 + V(.22, -2.05, .06), n0 + V(.02, .3, .03), 42)], t, focus=tuple(N), fstop=2.8, shake=.003); s.sp.frame((t - s.t1) * .7, Mo, F * .9 + V(-.05, -.2, -.1), p)
@shot
class b11(Shot):
    """a cloud of drops overtakes a car on a city street"""
    haze = {}; expo = -.15; tb = 40; VX = 16.7
    def build(s):
        L, ST = _mh(); sky(hdr='kloofendal_48d_partly_cloudy_puresky_2k', sun_az=-70, light=.30, view=.85, sat=1.25, top=(.35, .60, .98), topk=.4, gam=1.0); sun(-60, 38, 7.0, (1.0, .86, .62), .6); m = ST.asphalt(); g = np.random.default_rng(4); poly('road', [(-20, -14, 0), (110, -14, 0), (110, 4.2, 0), (-20, 4.2, 0)], np.array([[0, 1, 2, 3]]), m, False, tags=dict(patch=[0] * 4, seam=[0] * 4)); plain('lane', (.80, .80, .76), .8, (.55, .55, .52), 9, .6, .004, haze=False, kind='world'); plain('kerb', (.62, .60, .56), .85, (.42, .40, .38), 5, .8, .01, haze=False, kind='world'); scan('pave', 'Plaster001', 1.0, 'world', tint=(.80, .76, .70), sat=.3, haze=False); scan('house', 'Plaster001', 1.8, 'world', tint=(1.1, .95, .74), sat=.5, haze=False); scan('house2', 'Plaster001', 1.6, 'world', tint=(1.05, .72, .50), sat=.7, haze=False); emit('win', (.05, .08, .11), 1.0); plain('bark', (.16, .10, .06), .9, haze=False); scan('grass', 'aerial_grass_rock', 2.0, 'world', tint=(1.1, 1.5, .7), sat=1.2, bump=1, dist=.03, haze=False)
        poly('dash', *merge([box((-18 + 4.4 * i, -1.9, .004), (2.2, .13, .006)) for i in range(29)]), 'lane', False); poly('kerb', *merge([box((-19.5 + i, 4.3, .07), (.985, .22, .16), None, .02) for i in range(128)]), 'kerb', False); v, f = box((45, 6.0, .06), (130, 3.2, .12)); poly('pv', v, f, 'pave', False); v, f = box((45, 14, .02), (130, 13, .1)); poly('gr', v, f, 'grass', False)
        k = 60000; hp = np.stack([g.uniform(-20, 110, k), g.uniform(7.8, 8.6, k), .1 + 1.25 * g.random(k) ** .6], -1); Lf = [hp]
        for i in range(19): x = -16 + 6.7 * i + g.uniform(-1, 1); y = 6.6 if i % 2 else 11; S_ = g.uniform(1.0, 1.35); poly('tr', *tube(np.array([(x, y, 0), (x + .1, y, 1.6 * S_), (x, y, 2.9 * S_)]), .13 * S_, 10), 'bark'); q = g.normal(size=(5200, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; Lf.append(V(x, y, 3.7 * S_) + q * (g.uniform(.5, 1, 5200) ** .5)[:, None] * V(1.7, 1.7, 1.3) * S_ * (1 + .25 * fb3(q * 2 + x, 2))[:, None])
        m, n = look.new('lf'); P = n('ShaderNodeNewGeometry').outputs['Position']; c = n.mix(n.ramp(n.noise(P, 2, 3), .35, .65), (.04, .17, .015), (.20, .36, .03)); d = n('ShaderNodeBsdfDiffuse'); t = n('ShaderNodeBsdfTranslucent'); n.link(c, d.inputs[0]); n.link(c, t.inputs[0]); x = n('ShaderNodeMixShader', i={0: .45}); n.link(d.outputs[0], x.inputs[1]); n.link(t.outputs[0], x.inputs[2]); look.out(n, x.outputs[0], False); ctr = np.vstack(Lf); a = g.normal(size=ctr.shape); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, g.normal(size=ctr.shape)); b /= np.linalg.norm(b, axis=1)[:, None]; w = .12; poly('lfs', np.stack([ctr - a * w, ctr + b * w * .55, ctr + a * w, ctr - b * w * .55], 1).reshape(-1, 3), np.arange(4 * len(ctr)).reshape(-1, 4), 'lf', False)
        for i in range(12): x = -12 + 10.5 * i; h = 6 + 2.5 * (i % 3); v, f = box((x, 18, h / 2), (8.6, 6, h), None, .03); poly('hs', v, f, 'house' if i % 2 else 'house2', False); poly('wn', *merge([box((x - 2.8 + 1.9 * a_, 14.98, 1.7 + 2.5 * b_), (1.0, .08, 1.3)) for a_ in range(4) for b_ in range(int(h // 2.6))]), 'win', False)
        s.e, s.car = ST.car(0, 1.35, 0.0, (.55, .035, .02));
        bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'; s.mv = link(D.objects.new('mv', None)); dd = 5.0; [(setattr(s.mv.location, 'x', s.VX * q), s.mv.keyframe_insert('location', frame=1 + q * 30)) for q in (0, dd)]; s.e.parent = s.mv; look.S.frame_set(1); bpy.context.view_layer.update(); W_ = {}
        for o in s.car:
            if o.name.lower().startswith(('tyre', 'rimbarrel', 'spoke', 'wspoke', 'disc', 'hub')): c_ = sum((o.matrix_world @ Vector(b_) for b_ in o.bound_box), Vector()) / 8; W_.setdefault((c_.x > s.e.matrix_world.translation.x, c_.y > s.e.matrix_world.translation.y), []).append((o, c_))
        for k_, q in W_.items():
            c0 = next((c_ for o, c_ in q if o.name.startswith('tyre')), q[0][1]); w_ = link(D.objects.new('wh', None)); w_.location = c0; w_.parent = s.mv; bpy.context.view_layer.update()
            for o, _ in q: m_ = o.matrix_world.copy(); o.parent = w_; o.matrix_parent_inverse = Matrix(); o.matrix_world = m_
            [(setattr(w_.rotation_euler, 'y', s.VX * q_ / .33), w_.keyframe_insert('rotation_euler', frame=1 + q_ * 30)) for q_ in (0, dd)]
        dropmat(k=.9, lo=.30); mistmat(k=1.2); s.g = np.random.default_rng(7).uniform(0, 1, (15000, 8)); s.gn = np.random.default_rng(8).normal(size=(15000, 3)); s.S0, s.F0 = ico(1); s.ob = []; s.mg = np.random.default_rng(9).uniform(0, 1, (46, 5)); s.kl = area((0, -5, 3.5), (0, 0, 1), 1.6, 70, (1, .95, .88))
    def frame(s, t, d):
        s.set(t)
        for o in s.ob: D.objects.remove(o)
        s.ob = []; X = 0.0; hx = X - 1.7 + 3.6 * ease(t / (d * .85)) + .2 * math.sin(2 * t); H = V(hx, -1.15, .98); q = s.g; tail = (q[:, 0] ** 1.7) * 3.3; tw = .5 + 1.4 * q[:, 1]; R = (.21 * (1 - np.exp(-(tail + .02) / .30)) + .03 * tail) * np.abs(s.gn[:, 1]); a = 6.283 * q[:, 3] + tw * 2.2 * t - tail * 1.1; p = H + np.stack([-tail + .04 * s.gn[:, 0], R * np.cos(a) * .75, R * np.sin(a) + .10 * np.sin(2.2 * tail - 9 * t) * tail / 2], -1); r = .0024 + .0070 * q[:, 4] ** 5; st = 1.1 + .7 * (1 - q[:, 0])
        k = len(p); v = p[:, None] + r[:, None, None] * (s.S0[None] * np.stack([st, np.ones(k), np.ones(k)], -1)[:, None]); f = (s.F0[None] + (np.arange(k) * len(s.S0))[:, None, None]).reshape(-1, 3); o = poly('drops', v.reshape(-1, 3), f, 'drop'); o.visible_diffuse = False; o.parent = s.mv; s.ob.append(o)
        keys = [(0, V(X + 1.7, -7.2, 1.15), V(X - .2, .3, 1.15), 32), (d * .5, V(X + 1.0, -6.4, 1.0), V(X + .1, .3, 1.12), 31), (d, V(X + 2.9, -6.0, .85), V(X + .35, .3, 1.12), 31)]; c = kcam(keys, t, focus=(X, .2, 1.0), fstop=2.0, shake=.010); look.S.camera.parent = s.mv; s.kl.parent = s.mv; look.S.render.use_motion_blur = True; look.S.render.motion_blur_shutter = .35; Vv, Ff, UV, OP_ = [], [], [], []; fw = V(X, -1, 1.1) - c; fw /= np.linalg.norm(fw); ri = np.cross(fw, (0, 0, 1)); ri /= np.linalg.norm(ri); up = np.cross(ri, fw)
        for i, m in enumerate(s.mg): tl = 3.4 * ((m[0] + .5 * t) % 1); p_ = H + V(-tl, 0, 0) + V(0, m[1] - .5, m[2] - .5) * (.12 + .25 * tl); R_ = .16 + .22 * tl * (.6 + .6 * m[3]); Vv += [p_ - ri * R_ - up * R_, p_ + ri * R_ - up * R_, p_ + ri * R_ + up * R_, p_ - ri * R_ + up * R_]; UV += [(0, 0), (1, 0), (1, 1), (0, 1)]; OP_ += [.34 * min(1, tl / .3) * (1 - tl / 3.4)] * 4; Ff.append([4 * i + j for j in range(4)])
        o = poly('mist', Vv, np.array(Ff), 'mist', uv=UV, tags={'op': OP_}); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; o.parent = s.mv; s.ob.append(o)
class Held(Shot):
    haze = {}; expo = -.20; tb = 40; WHO = 'dman'
    def man(s):
        street(); sky(hdr='kloofendal_48d_partly_cloudy_puresky_2k', sun_az=70, light=.28, view=.85, sat=1.2, top=(.35, .60, .98), topk=.4, gam=1.0); sun(-150, 40, 5.0, (1.0, .86, .66), 1.2); sun(50, 40, 5.5, (1.0, .84, .58), .6); g = s.g = Guy(s.WHO, (0, 0, 0), 0); scan('tee', 'Fabric085', .10, 'obj', tint=(.35, .75, 1.35), sat=.2, bump=1.0, dist=.0012, haze=False, sheen=.2); tee(g); teethfix(g); g.pose([(0, {}, (0, 0, 0))]); s.k = skin_cu(g, .3)
        for o in hface.meshes(g.rig):
            for kb in o.data.shape_keys.key_blocks: kb.slider_max = 6.0
        look.S.frame_set(1); bpy.context.view_layer.update(); H = np.array(g.rig.matrix_world @ g.rig.pose.bones['head'].matrix); body = next(o for o in g.rig.children_recursive if o.name.endswith('.body')); a = verts(body); c = np.where((a[:, 2] > H[2, 3] - .03) & (a[:, 2] < H[2, 3] + .08) & (abs(a[:, 0] - H[0, 3]) < .06), a[:, 1], 9); s.N = a[int(np.argmin(c))]; area(tuple(s.N + V(-.5, -.9, .5)), tuple(s.N), .4, 5, (1, .94, .86)); return g
    def pinch(s, t0, t1, tend, rest):
        """right hand comes up and pinches the nose shut: the wrist is moved until thumb and finger tips really meet the nostrils"""
        g = s.g; w = g.w; fw = g.d((0, -1, 0)); lf = g.d((1, 0, 0)); N = Vector(s.N); PV = int(os.environ.get('PV', 3)); f = [(UP * .90 - fw * .30 + lf * .25), (UP * .80 - fw * .20 + lf * .55), (UP * .55 - fw * .05 + lf * .80), (UP * .95 - fw * .15 + lf * .10)][PV].normalized(); pl = [(lf * .60 - fw * .70), (lf * .3 - fw * .9 - UP * .1), (-fw * .95 - UP * .2), (-fw * .8 + lf * .5)][PV].normalized(); el = w((-.42, -.20, 1.06)); wr = N + Vector((-.055, -.085, -.125)); g.fingers('r', dict(thumb=(18, 16, 14), index=(34, 44, 26), middle=(66, 72, 50), ring=(74, 80, 58), pinky=(80, 82, 60))); tgt = N + Vector((0, .004, -.004))
        a = g.arm('r', [(t1, wr, f, pl, el)])
        for _ in range(5): T_ = g.tips('r', t1); mid = (Vector(T_[0]) + Vector(T_[1])) / 2; wr = wr + (tgt - mid); a = g.arm('r', [(t1, wr, f, pl, el)])
        T_ = g.tips('r', t1); print('pinch gap', (Vector(T_[0]) - Vector(T_[1])).length, 'miss', ((Vector(T_[0]) + Vector(T_[1])) / 2 - tgt).length, [tuple(round(x, 3) for x in (Vector(q) - N)) for q in T_]); g.arm('r', [(tend, wr, f, pl, el)] + ([(0, rest, (UP + fw * .5).normalized(), lf, w((-.36, .0, 1.0))), (t0, rest, (UP + fw * .5).normalized(), lf, w((-.36, .0, 1.0)))] if rest is not None else [(0, wr, f, pl, el)])); l0 = w((-.0 + .27, .05, .80)); g.arm('l', [(0, l0, DN, -lf, w((.32, .16, 1.08)))]); g.fingers('l', dict(thumb=20, index=26, middle=30, ring=34, pinky=38)); s.wr = wr
@shot
class b12(Held):
    """a sneeze is coming, and he grabs his nose"""
    def build(s):
        g = s.man(); a = rel('b12', 'לעצור'); s.pinch(a - .22, a + .10, 3.0, g.w((-.25, -.26, 1.12))); P0 = FACE(PRE); P1 = FACE({**PRE, 'eyeBlinkLeft': .85, 'eyeBlinkRight': .8, 'noseSneerLeft': .9, 'noseSneerRight': 1.0, 'jawOpen': .42}); C = FACE(dict(eyeBlinkLeft=1.0, eyeBlinkRight=1.0, eyeSquintLeft=1, eyeSquintRight=1, browDownLeft=.8, browDownRight=.8, mouthPressLeft=1, mouthPressRight=1, cheekPuff=1.6, mouthClose=0, jawOpen=0)); s.a = a; g.face([(0, P0), (a - .3, P1), (a, P1), (a + .14, C), (3.0, {**C, 'cheekPuff': 2.6})])
    def frame(s, t, d): s.set(t); n0 = s.N; u = ease((t - s.a - .05) / .3); s.k(.7 * u, .75 * u); kcam([(0, n0 + V(-.38, -1.02, -.02), n0 + V(0, .02, -.045), 46), (s.a, n0 + V(-.32, -.92, -.02), n0 + V(0, .02, -.045), 46), (d, n0 + V(-.24, -.74, -.03), n0 + V(0, .02, -.035), 48)], t, focus=tuple(n0 + V(0, .01, .02)), fstop=3.5, shake=.002 + .003 * u)
@shot
class b13(Held):
    """nose and mouth shut: his face swells and trembles"""
    def build(s):
        g = s.man(); s.pinch(0, .02, 3.0, None); C = lambda k: FACE(dict(eyeBlinkLeft=1.0 - .75 * k, eyeBlinkRight=1.0 - .75 * k, eyeWideLeft=.8 * k, eyeWideRight=.8 * k, eyeSquintLeft=1 - k, eyeSquintRight=1 - k, browDownLeft=.8 * (1 - k), browDownRight=.8 * (1 - k), browInnerUp=.9 * k, mouthPressLeft=1, mouthPressRight=1, cheekPuff=2.6 + 1.6 * k)); s.C = C; g.face([(0, C(0)), (.7, C(.1)), (1.15, C(1.0)), (2.6, C(1.1))])
    def frame(s, t, d): s.set(t); n0 = s.N; tr = .0007 + .0016 * ease(t / d); s.k(.6, .75 + .35 * ease(t / d)); kcam([(0, n0 + V(.20, -.60, -.02), n0 + V(0, .03, -.012), 48), (d, n0 + V(.17, -.46, .0), n0 + V(0, .03, -.004), 48)], t, focus=tuple(n0 + V(0, .01, .01)), fstop=4.5, shake=.0008); o = look.S.camera; o.location = V(*o.location) + V(math.sin(83 * t), 0, math.sin(97 * t)) * tr
