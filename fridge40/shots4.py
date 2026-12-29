# v4 look pass + new scenes. runs after shots3.py in the same namespace: real wood grain, clean metal, a low sun through the window, ice crystals, smooth foam, liquid instead of beads
_plain = plain
def _pine(): scan('pine', 'weathered_brown_planks', .62, 'rest', tint=(2.55, 1.78, 1.08), sat=.95, val=1.0, bump=1.0, dist=.004, rough=(.55, .9), dirt=(.16, .085, .035), dk=.35, dsc=.9, haze=False)
OVR = {'pine': _pine,
       'steel': lambda: _plain('steel', (.72, .73, .74), .27, (.58, .59, .61), 70, .12, .0002, metal=1.0, haze=False),
       'liner': lambda: _plain('liner', (.62, .65, .67), .42, (.52, .55, .58), 14, .12, .0003, metal=.85, haze=False, dirt=(.36, .37, .38), dk=.25, dsc=5),
       'foam': lambda: _plain('foam', (.95, .84, .55), .72, (.88, .72, .38), 16, .55, .0012, spec=.3, haze=False, sss=.25, srad=(1, .7, .35), ssc=.012),
       'frost': lambda: _plain('frost', (.95, .98, 1.0), .30, (.80, .90, .98), 90, .6, .0012, spec=.6, haze=False, sss=.35, srad=(.7, .85, 1), ssc=.006)}
OVR['bwarm'] = None; OVR.pop('bwarm')
def plain(name, *a, **k): return OVR[name]() if name in OVR else _plain(name, *a, **k)
# ---------- light: late sun through the window, darker room, shadows with a direction
_day = KDay.day
def day(s, room=True):
    _day(s, room); w = look.S.world.node_tree.nodes
    for q in w:
        if q.type == 'BACKGROUND' and abs(q.inputs[1].default_value - .35) < 1e-3: q.inputs[1].default_value = .16
    for l, e in zip(s.kl, (17, 5)): l.data.energy = e
    s.win.data.energy = 14
    for o in D.objects:
        if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('shelfglass'): o.visible_shadow = False
    for o in D.objects:
        if o.type == 'MESH' and len(o.data.vertices) and (o.matrix_world @ o.data.vertices[0].co).y > .72: o.visible_shadow = False
    sun(118, 34, 9.0, (1.0, .78, .50), .9)
KDay.day = day; KDay.expo = -.05
# ---------- ice crystals: thousands of thin needles standing on a white crust
def needles(name, P, N, L, seed=1, mat='frost'):
    g = np.random.default_rng(seed); n = len(P); N = N + g.normal(0, .45, (n, 3)); N /= np.linalg.norm(N, axis=1)[:, None]; A = np.cross(N, g.normal(size=(n, 3))); A /= np.linalg.norm(A, axis=1)[:, None]; B = np.cross(N, A); w = (L * .11 + .0004)[:, None]; L = L[:, None]
    v = np.stack([P - N * .001, P + A * w + N * L * .35, P + B * w * .6 + N * L * .35, P - A * w + N * L * .35, P - B * w * .6 + N * L * .35, P + N * L], 1).reshape(-1, 3); q = np.array([(0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 1, 4), (5, 1, 2), (5, 2, 3), (5, 3, 4), (5, 4, 1)])
    return poly(name, v, (q[None] + 6 * np.arange(n)[:, None, None]).reshape(-1, 3), mat, smooth=False)
class Rime:
    """rime on a pipe path: a crust that thickens and needles that grow, from the start of the pipe to its end"""
    def __init__(s, q, r, n=9000, seed=31):
        plain('frost', None); s.q, s.r = np.asarray(q, float), r; g = np.random.default_rng(seed); u = g.uniform(0, len(q) - 1.001, n); i = u.astype(int); f = (u - i)[:, None]; c = s.q[i] * (1 - f) + s.q[i + 1] * f; t = s.q[i + 1] - s.q[i]; t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9
        d = g.normal(size=(n, 3)); d -= (d * t).sum(1)[:, None] * t; d /= np.linalg.norm(d, axis=1)[:, None]; s.c, s.d, s.L = c, d, g.uniform(.35, 1.0, n) ** 1.6; s.o = u / len(q) * .55 + g.uniform(0, .25, n); s.ob = []
    def set(s, u, size=.016):
        for o in s.ob: D.objects.remove(o)
        s.ob = []; k = np.clip((u - s.o) * 4, 0, 1); m = k > .03
        if not m.any(): return
        s.ob.append(needles('rime', s.c[m] + s.d[m] * s.r, s.d[m], s.L[m] * k[m] * size)); n = max(4, int(len(s.q) * min(1, u / .62))); x = np.linspace(0, 1, n); th = np.clip((u / .62 - np.arange(n) / len(s.q)) * 5, 0, 1); v, f = tube(s.q[:n], s.r * (1.02 + .02 * size / .016) + size * .22 * th, 18); v = v + (.0022 * th.max()) * fb3(v * 140, 3)[:, None] * np.array((1, 1, 1)); s.ob.append(poly('crust', v, f, 'frost'))
def _finit(s, n=0): q, ln, r = s.seg[2]; s.rm = Rime(q[:int(len(q) * .94)], r, 11000)
def _frost(s, u, big=1.0): s.rm.set(u, .015 * big + .004)
Frosty.frost_init = _finit; Frosty.frost = _frost
# ---------- liquid and gas: a clear tube, a coloured core and hundreds of small bubbles that drift
def seemat(name, col, a=.30):
    if name in M: return name
    m, n = look.new(name); lw = n('ShaderNodeLayerWeight', i={'Blend': .35}); t = n('ShaderNodeBsdfTransparent', i={'Color': tuple(.55 + .45 * x for x in col) + (1,)}); b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (*[.35 + .6 * x for x in col], 1), 'Roughness': .08, 'Specular IOR Level': .7}); x = n('ShaderNodeMixShader'); n.link(n.m('ADD', .10, n.m('MULTIPLY', lw.outputs['Facing'], .75)), x.inputs[0]); n.link(t.outputs[0], x.inputs[1]); n.link(b.outputs[0], x.inputs[2]); look.out(n, x.outputs[0], False); return name
def coremat(name, col, col2, em):
    if name in M: return
    m, n = look.new(name); v = coord(n, 'world'); c = n.mix(n.ramp(n.noise(v, 55, 4, .6), .35, .65), col, col2); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .25, 'Emission Strength': em}); n.link(c, b.inputs['Base Color']); n.link(c, b.inputs['Emission Color']); look.out(n, b.outputs[0], False)
def _flow(s, t):
    for o in s.ob: D.objects.remove(o)
    s.ob = []; S0 = sphere(8, 6); tot = s.l[-1]
    if not hasattr(s, 'fg'):
        coremat('corec', (.01, .22, .75), (.05, .55, .95), .55); coremat('coreh', (.75, .05, .01), (1.0, .26, .03), .9); s.fg = np.random.default_rng(77).uniform(0, 1, (1500, 5)); _plain('bubc', (.75, .93, 1.0), .12, spec=.7, haze=False, emi=(.35, .75, 1.0), es=.7); _plain('bubh', (1.0, .72, .40), .2, haze=False, emi=(1.0, .42, .08), es=2.2)
        for (q, ln, r), k in zip(s.seg, ('coreh', 'coreh', 'corec')): o = poly('core', *tube(q, r * .62, 14), k); o.visible_shadow = False
    P = {'bubc': [], 'bubh': []}; u = (s.fg[:, 0] * tot + (.22 + .16 * s.fg[:, 1]) * t) % tot; pts = np.stack([np.interp(u, s.l, s.path[:, k]) for k in range(3)], -1)
    for p, x, q in zip(pts, u, s.fg):
        hot = x < s.lt; r = .0075 if s.lh < x < s.lt else .0145; a = 6.283 * q[2] + 3 * t * (q[1] - .5); p = p + r * math.sqrt(q[3]) * .85 * np.array((math.cos(a) * .7, -abs(math.sin(a)), math.sin(a) * .7)); P['bubh' if hot else 'bubc'].append((S0[0] * (.0016 + .0034 * q[4] ** 2) + p, S0[1]))
    for k, q in P.items(): o = poly('flow', *merge(q), k); o.visible_shadow = False; s.ob.append(o)
    H = []
    for a, b_, c, e, f in s.rn:
        w = (t * .5 + a) % 1; z0 = .45 + .5 * c; x0 = .06 + .34 * b_; y0 = s.y - .03 - .07 * w * e; ln = .05 + .05 * e; h = np.linspace(0, 1, 8); H.append(tube(np.stack([x0 + .010 * np.sin(9 * (w + .25 * h) + 7 * c), y0 + 0 * h, z0 + .26 * w + ln * h], -1), .0014 * np.sin(np.pi * np.clip(h * .94 + .03, 0, 1)) * math.sin(math.pi * w) * (.4 + f) + 1e-5, 6)[:2])
    o = poly('heat', *merge(H), 'bwarm'); o.visible_shadow = False; s.ob.append(o); s.pump.set(7.5 * t, t, None, 0.0); look.S.cycles.transparent_max_bounces = 64
Loop.flow = _flow
def lights3(): area((-1.5, -2.1, 2.0), (0, -.5, .6), .7, 34, (1.0, .86, .68)); area((1.9, -1.5, 1.2), (.2, -.6, .6), .9, 6, (.60, .78, 1.0)); area((.5, .35, 2.0), (0, -.4, .9), .4, 14, (1.0, .74, .46))
# ---------- foam: big soft bulges with a fine skin, not popcorn
def foam_obj(name, C, R, seed, mat='foam'):
    S0 = sphere(14, 9); L = [(S0[0] * r * 1.18 + c, S0[1]) for c, r in zip(C, R)]; o = poly(name, *merge(L), mat); m = o.modifiers.new('melt', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .0075; m.use_smooth_shade = True; q = o.modifiers.new('soft', 'SMOOTH'); q.factor = .5; q.iterations = 5
    tx_ = D.textures.get('foamtx4') or D.textures.new('foamtx4', 'CLOUDS'); tx_.noise_scale = .022; tx_.noise_depth = 4; dp = o.modifiers.new('lump', 'DISPLACE'); dp.texture = tx_; dp.strength = .007; dp.mid_level = .5; dp.texture_coords = 'GLOBAL'; return o
# ---------- faster versions of long actions, cut to the narration
class _Sp:
    def __init__(s, cls, k, o=0): s.c, s.k, s.o = cls, k, o
def pace(name, k, o=0.0):
    c = REG[name]; f = c.frame
    def frame(s, t, d): f(s, t * k + o, d * k + o)
    c.frame = frame
pace('v03', 1.45, .25); pace('v04', 1.75, .15); pace('v05b', 1.55, .30); pace('v10', 1.12, 0); pace('v08', 1.35, .1); pace('v11', 1.0, 0)
# ---------- new scenes
@shot
class w01(f01):
    """hook: the friend on his mountain of schnitzels; the camera races up the slope to his bite"""
    def build(s): f01.build(s)
    def frame(s, t, d):
        s.set(t); z_ = s.dz_; kcam([(0, V(1.05, -2.45, .16 + z_ * .3), V(.10, -.75, .45 + z_), 26), (.75, V(.62, -1.75, .60 + z_ * .8), V(.0, -.48, .98 + z_), 30), (d, V(.18, -1.42, 1.02 + z_), V(.0, -.46, 1.20 + z_), 36)], t, focus=(0, -.5, 1.25 + z_), fstop=4.5, shake=.006)
@shot
class w02(KDay):
    """a day later: he sniffs one, it reeks, he throws his head back and holds it far away; flies and a foul haze"""
    def build(s):
        s.day(); schnmat(); g = s.g = kid((-.12, -.75, 0), 8); w = g.w; fw = g.d((0, -1, 0)); lf = g.d((1, 0, 0)); s.ts = at('מסריחים.'.strip('.')) - at('אבל') + .05 if 'at' in globals() else 1.4; ts = s.ts
        look.S.frame_set(1); bpy.context.view_layer.update(); m = Vector([float(x) for x in g.pt('head')]) + g.d((0, -.10, .035))
        lean = lambda k: dict(pelvis=(-1 - 3 * k, 0, 0), spine_01=(2 - 6 * k, 0, 0), spine_02=(3 - 7 * k, 0, 0), neck_01=(6 - 5 * k, 6 * k, 0), head=(10 - 7 * k, 24 * k, 0))
        T = [0, .35, .7, ts - .12, ts + .08, ts + .22, ts + .5, 2.6]; Kk = [0, .02, -.25, -.30, .3, 1.12, .95, 1.0]; g.pose([(a, lean(b), (0, 0, 0)) for a, b in zip(T, Kk)])
        rot_ = M['schn'].copy(); rot_.name = 'schnrot4'; n4 = NT(rot_); b4 = next(q for q in rot_.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); c4 = b4.inputs['Base Color'].links[0].from_socket; v4 = coord(n4, 'rest'); c4 = n4.mix(n4.m('MULTIPLY', n4.ramp(n4.noise(v4, 26, 5, .7), .44, .60), .85), c4, (.30, .34, .22)); c4 = n4.mix(n4.m('MULTIPLY', n4.ramp(n4.noise(v4, 60, 4, .7), .58, .66), .9), c4, (.62, .68, .62)); n4.link(c4, b4.inputs['Base Color']); s.sc = schnitzel('badone', 63, (0, 0, 0), None, rot_); near = m + g.d((-.13, -.17, -.235)); far = m + g.d((-.27, -.34, -.17)); fd = (UP * .85 + fw * .35).normalized(); pd = (-fw * .2 - lf * .9).normalized(); el = w((-.24, -.02, (m.z - g.mw.translation.z) - .42))
        g.arm('r', [(0, m + g.d((-.20, -.22, -.34)), fd, pd, el), (.6, near, fd, pd, el), (ts - .05, near, fd, pd, el), (ts + .28, far, fd, pd, el), (2.6, far + Vector((0, 0, -.02)), fd, pd, el)]); g.grip('r', 70, 40); g.hold('r', [s.sc], .6, 0.0, (.06, .02))
        s0 = w((.19, .02, .62)); g.arm('l', [(0, s0, DN, -lf, w((.22, .05, .85))), (ts, s0, DN, -lf, w((.22, .05, .85))), (ts + .35, m + g.d((.055, -.055, -.02)), UP, fw, w((.30, -.12, .92)))]); g.fingers('l', dict(thumb=18, index=22, middle=24, ring=28, pinky=30))
        dis = FACE(dict(eyeSquintLeft=.9, eyeSquintRight=.9, noseSneerLeft=1.0, noseSneerRight=1.0, mouthFrownLeft=.8, mouthFrownRight=.8, browDownLeft=.8, browDownRight=.8, mouthUpperUpLeft=.6, mouthUpperUpRight=.6, jawOpen=.12)); g.face([(0, FACE(hface.SMILE)), (.7, FACE(dict(browInnerUp=.4))), (ts - .1, FACE(dict(browInnerUp=.5))), (ts + .15, dis), (2.6, dis)])
        s.fl = [fly(1.5)[0] for _ in range(5)]; s.m = m; m_, n = look.new('foul'); lw = n('ShaderNodeLayerWeight', i={'Blend': .5}); e = n('ShaderNodeEmission', i={'Color': (.42, .50, .16, 1), 'Strength': .55}); t_ = n('ShaderNodeBsdfTransparent'); x = n('ShaderNodeMixShader'); n.link(n.m('MULTIPLY', n.m('POWER', n.m('SUBTRACT', 1.0, lw.outputs['Facing']), 2.0), .13), x.inputs[0]); n.link(t_.outputs[0], x.inputs[1]); n.link(e.outputs[0], x.inputs[2]); look.out(n, x.outputs[0], False)
        s.ob = []; s.rn = np.random.default_rng(8).uniform(0, 1, (60, 5)); area((-1.3, -2.1, 1.9), tuple(m), .6, 26, (1.0, .86, .68)); area((1.4, -1.6, 1.4), tuple(m), .8, 5, (.62, .8, 1.0))
    def frame(s, t, d):
        s.set(t); [D.objects.remove(o) for o in s.ob]; s.ob = []; bpy.context.view_layer.update(); p = np.array(s.sc.matrix_world.translation); L = []; S0 = sphere(14, 10)
        for a, b, c, e, f in s.rn: w = (t * .55 + a) % 1; L.append((S0[0] * (.014 + .045 * w) * min(1, 5 * w, 4 * (1 - w)) + p + V((b - .5) * .09 + .03 * math.sin(6 * w + 6 * c), (e - .5) * .05, .02 + .30 * w), S0[1]))
        o = poly('foulp', *merge(L), 'foul'); o.visible_shadow = False; s.ob.append(o); look.S.cycles.transparent_max_bounces = 64
        for i, q in enumerate(s.fl): a = t * (5 + i) + 1.7 * i; q.location = p + V((.10 + .02 * i) * math.cos(a), .06 * math.sin(a * 1.3), .06 + .07 * math.sin(a * .8 + i)); q.rotation_euler = (0, .3 * math.sin(a), a + math.pi / 2)
        z = s.m; kcam([(0, V(z.x - .32, z.y - 1.45, z.z - .02), V(z.x - .06, z.y, z.z - .12), 40), (s.ts, V(z.x - .20, z.y - 1.20, z.z + .00), V(z.x - .06, z.y, z.z - .09), 42), (d, V(z.x - .12, z.y - 1.55, z.z + .02), V(z.x - .10, z.y, z.z - .12), 40)], t, focus=tuple(z), fstop=3.5, shake=.004)
class Chill(KDay):
    """the open plank box: cutlets on a rack, a see-through pipe winding on the back wall"""
    def chill(s):
        s.day(); schnmat(); metals(); icemat(); s.b = b = PBox((0, -.45, 0)); plain('liner', None)
        for i in range(b.N):
            for o in b.P[f'front{i}']: o.hide_render = i > 1
        poly('rack', *merge([box((0, -.45 + y, .40), (b.W - .07, .008, .008)) for y in np.linspace(-.25, .25, 15)] + [box((x, -.45, .394), (.010, b.DP - .07, .010)) for x in (-.38, 0, .38)]), 'steel', smooth=False); poly('bk', *box((0, -.45 + b.DP / 2 - .036, .52), (b.W - .06, .008, .94)), 'liner', smooth=False)
        s.pl = plate_of((.0, -.50, .405), 5); y = -.45 + b.DP / 2 - .070; P = [(-.46, y, .92)]
        for i in range(5): z = .92 - .105 * i; a, e = (-.36, .36) if i % 2 == 0 else (.36, -.36); P += [(a, y, z), (e, y, z)] + ([(e, y, z - .105)] if i < 4 else [])
        P = [p for j, p in enumerate(P) if not j or np.linalg.norm(np.subtract(p, P[j - 1])) > 1e-4]; s.q, _ = rpath(P, .04, 12); poly('tubeg', *tube(s.q, .0185, 20), seemat('seecold', (.35, .75, 1.0))); s.l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.q, axis=0), axis=1))]
        coremat('corec', (.01, .22, .75), (.05, .55, .95), .55); _plain('bubc', (.75, .93, 1.0), .12, spec=.7, haze=False, emi=(.35, .75, 1.0), es=.7); poly('clips', *merge([box((x, y + .01, .92 - .105 * i), (.022, .050, .050), None, .006) for i in range(5) for x in (-.24, .24)]), 'brass', smooth=False)
        s.fg = np.random.default_rng(5).uniform(0, 1, (520, 5)); s.ob = []; s.rm = Rime(s.q, .0185, 9000); lights3(); area((0, -.75, 1.35), (0, -.35, .6), .3, 7, (.80, .90, 1.0)); look.S.cycles.transparent_max_bounces = 64
    def liquid(s, t, u):
        [D.objects.remove(o) for o in s.ob]; s.ob = []; n = max(4, int(len(s.q) * u)); o = poly('core', *tube(s.q[:n], .0135, 16), 'corec'); o.visible_shadow = False; s.ob.append(o); S0 = sphere(8, 6); L = []; tot = s.l[-1]
        for a, b, c, e, f in s.fg:
            x = (a * tot + (.25 + .2 * b) * t) % tot
            if x > s.l[n - 1]: continue
            p = np.array([np.interp(x, s.l, s.q[:, k]) for k in range(3)]); an = 6.283 * c + 3 * t * (b - .5); L.append((S0[0] * (.0016 + .0034 * f * f) + p + V(.009 * math.cos(an), -.0145, .012 * math.sin(an)), S0[1]))
        if L: o = poly('bubs', *merge(L), 'bubc'); o.visible_shadow = False; s.ob.append(o)
@shot
class w05(Chill):
    """icy blue liquid races through the winding pipe, the camera flies along with it"""
    def build(s): s.chill()
    def frame(s, t, d):
        s.set(t); u = .06 + .94 * ease((t + .15) / (d * .95)); s.liquid(t, u); p = s.q[max(3, int(len(s.q) * u)) - 1]; s.rm.set(max(0, u - .45) * .35, .008)
        kcam([(0, V(-.55, -1.25, 1.42), V(-.30, -.22, .92), 40), (d * .5, V(-.10, -1.15, 1.30), V(.02, -.22, .78), 38), (d, V(.18, -1.55, 1.22), V(.0, -.32, .62), 36)], t, focus=tuple(p), fstop=4.5, shake=.003)
@shot
class w06(Chill):
    """heat streams off the cutlets into the freezing pipe; needles of ice grow over it"""
    def build(s): s.chill(); emit('hs1', (1.0, .10, .004), 2.6); emit('hs2', (1.0, .24, .02), 2.4); s.rn = np.random.default_rng(4).uniform(0, 1, (240, 6))
    def frame(s, t, d):
        s.set(t); s.liquid(t + 2, 1.0); s.rm.set(.14 + .42 * ease((t - .3) / (d - .4)), .013); L = [[], []]
        for a, b, c, e, f, h in s.rn:
            w = (t * (.50 + .25 * b) + a) % 1; p0 = V(-.12 + .24 * c, -.60 + .18 * e, .44 + .03 * f); q = V(-.34 + .68 * c, s.q[0][1] - .02, .55 + .37 * e); k = lambda x: x * x * (3 - 2 * x); H = np.clip(w + np.linspace(-.09, .09, 14), 0, 1); P = np.stack([p0 * (1 - k(x)) + q * k(x) + V(.030 * math.sin(14 * x + 9 * h), .010 * math.sin(17 * x + 5 * f), .035 * math.sin(math.pi * x)) for x in H]); L[int(h > .5)].append(tube(P, .0013 * (.5 + f) * np.sin(np.pi * np.linspace(.03, .97, 14)) * math.sin(math.pi * w) ** .5 + 1e-5, 6)[:2])
        for q, m in zip(L, ('hs1', 'hs2')): o = poly('hs', *merge(q), m); o.visible_shadow = False; s.ob.append(o)
        kcam([(0, V(.42, -1.42, 1.12), V(.02, -.40, .58), 38), (d, V(-.30, -1.02, .92), V(-.03, -.30, .64), 44)], t, focus=(0, -.36, .62), fstop=5, shake=.003)
@shot
class w08(Loop):
    """the hot coil on the back: heat pours off it, and the glow inside fades as the gas turns back to liquid"""
    def build(s): s.loop()
    def frame(s, t, d):
        s.set(t); s.flow(t); kcam([(0, V(.62, -1.75, .55), V(.24, -.80, .52), 42), (d, V(.02, -1.60, 1.12), V(.20, -.80, .82), 44)], t, focus=(.23, s.y, .7), fstop=5, shake=.003)
_f13 = REG['v13'].frame
def _frame13(s, t, d): _f13(s, t, d)
REG['v13'].frame = _frame13
# ---------- fix round 2: embers instead of hair-like heat, clean knob and handle, brighter ice, blue boil in the kitchen
def embers(rn, t, path, r=.0034):
    """small glowing dots with a short fading tail that ride along path(u, row)"""
    S0 = sphere(8, 6); A, B = [], []
    for q in rn:
        w = (t * (.42 + .3 * q[1]) + q[0]) % 1; k = math.sin(math.pi * w) ** .6 * (.45 + .55 * q[4]); p = path(w, q); A.append((S0[0] * r * k + p, S0[1])); H = np.array([path(max(0, w - .045 * j / 5), q) for j in range(6)]); B.append(tube(H, r * .62 * k * (1 - np.arange(6) / 5.2), 6)[:2])
    O = [poly('emb', *merge(A), 'emb1'), poly('embt', *merge(B), 'emb2')]
    for o in O: o.visible_shadow = False
    return O
def embmats():
    if 'emb1' not in M: emit('emb1', (1.0, .30, .03), 5.0); emit('emb2', (1.0, .10, .005), 1.7)
_flow1 = Loop.flow
def _flow2(s, t):
    embmats(); keep = s.rn; s.rn = s.rn[:1] * 0 + 9.0; _flow1(s, t); s.rn = keep
    o = s.ob.pop(); D.objects.remove(o)
    s.ob += embers(np.random.default_rng(12).uniform(0, 1, (170, 5)), t, lambda w, q: V(.05 + .36 * q[2] + .012 * math.sin(9 * w + 7 * q[3]), s.y - .02 - .10 * w * q[1], .43 + .52 * q[3] + .30 * w))
Loop.flow = _flow2
def _w06(s, t, d):
    embmats(); s.set(t); s.liquid(t + 2, 1.0); s.rm.set(.14 + .42 * ease((t - .3) / (d - .4)), .013); y1 = s.q[0][1] - .02; k = lambda x: x * x * (3 - 2 * x)
    s.ob += embers(np.random.default_rng(4).uniform(0, 1, (260, 6)), t, lambda w, q: V(-.11 + .22 * q[2], -.58 + .16 * q[3], .435) * (1 - k(w)) + V(-.34 + .68 * q[2], y1, .52 + .40 * q[5]) * k(w) + V(.018 * math.sin(9 * w + 9 * q[5]), 0, .03 * math.sin(math.pi * w)), .0038)
    kcam([(0, V(.42, -1.42, 1.12), V(.02, -.40, .58), 38), (d, V(-.30, -1.02, .92), V(-.03, -.30, .64), 44)], t, focus=(0, -.36, .62), fstop=5, shake=.003)
REG['w06'].frame = _w06
def after(name, fn):
    c = REG[name]; b = c.build
    def build(s): b(s); fn(s)
    c.build = build
def _knob(s): _plain('bakel', (.02, .02, .022), .38, (.03, .03, .032), 40, .1, .0002, spec=.5, haze=False); s.kn.data.materials[0] = M['bakel']
def _hand(s):
    _plain('chrome', (.16, .165, .17), .36, haze=False, metal=0, var=(.15, .155, .16), bump=.02, spec=.6)
    for o in s.door[1:]: o.data.materials[0] = M['chrome']
after('v12', _knob); after('v13', _hand)
def _ice(s):
    b = next(q for q in M['ice'].node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); b.inputs['Transmission Weight'].default_value = .90; b.inputs['Base Color'].default_value = (.93, .97, 1, 1); b.inputs['Roughness'].default_value = .10; b.inputs['Subsurface Weight'].default_value = .06; area((.1, -.55, 1.55), (0, -.5, .5), .5, 16, (.86, .94, 1.0))
after('v04', _ice)
def _mist(s): emit('mist', (.80, .93, 1.0), 1.1); s.mr = np.random.default_rng(3).uniform(0, 1, (900, 4))
after('v08', _mist)
_puffs0 = puffs
def puffs(name, P, R, mat, k=8, m=6):
    if name == 'mistp': R = [r * .42 for r in R]; k, m = 10, 7
    return _puffs0(name, P, R, mat, k, m)
@shot
class w07(f07, KDay):
    """inside the pipe: the blue liquid boils away; the kitchen glows soft behind it"""
    haze = {}; expo = -.1
    def camp(s, *a, **k): s.day()
    def build(s):
        f07.build(s); _plain('cool', (.02, .30, .85), .10, (.04, .55, .98), 30, .25, spec=.7, emi=(.03, .30, .9), es=.35, haze=False)
        for n, c, e in (('gasb', (.55, .85, 1.0), 1.3), ('gasb2', (.85, .97, 1.0), 1.2), ('bub', (.80, .95, 1.0), .8)): ball(n, c, e)
        area((-.2, -.5, 1.1), (0, 0, .6), .4, 9, (1.0, .9, .78))
@shot
class w13(Chill):
    """cold at last: the camera glides in under the frosted pipe to cutlets with a touch of rime, cold mist rolling over them"""
    def build(s):
        s.chill(); s.rm.set(.62, .014); plain('frost', None); g = np.random.default_rng(3); P, N = [], []
        for o in s.pl[1:]:
            a = np.array([v.co for v in o.data.vertices]); a = a @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation); a = a[a[:, 2] > np.percentile(a[:, 2], 55)]; P.append(a[g.integers(0, len(a), 420)])
        P = np.vstack(P); needles('rimec', P, np.tile((0, 0, 1.0), (len(P), 1)), g.uniform(.002, .006, len(P)), 4)
        m_, n = look.new('coldm'); lw = n('ShaderNodeLayerWeight', i={'Blend': .5}); e = n('ShaderNodeEmission', i={'Color': (.80, .92, 1, 1), 'Strength': .8}); t_ = n('ShaderNodeBsdfTransparent'); x = n('ShaderNodeMixShader'); n.link(n.m('MULTIPLY', n.m('POWER', n.m('SUBTRACT', 1.0, lw.outputs['Facing']), 2.0), .10), x.inputs[0]); n.link(t_.outputs[0], x.inputs[1]); n.link(e.outputs[0], x.inputs[2]); look.out(n, x.outputs[0], False); s.cr = np.random.default_rng(9).uniform(0, 1, (70, 5)); s.cm = None
    def frame(s, t, d):
        s.set(t); s.liquid(t + 3, 1.0); S0 = sphere(14, 10); L = []
        if s.cm: D.objects.remove(s.cm)
        for a, b, c, e, f in s.cr: w = (t * .35 + a) % 1; L.append((S0[0] * (.03 + .05 * f) * min(1, 5 * w, 4 * (1 - w)) + V(-.38 + .76 * b + .06 * math.sin(3 * w + 6 * c), -.22 - .50 * w, .78 - .36 * w ** .5 + .02 * e), S0[1]))
        s.cm = poly('coldp', *merge(L), 'coldm'); s.cm.visible_shadow = False
        kcam([(0, V(.30, -1.55, 1.25), V(.0, -.42, .62), 36), (d, V(-.12, -.98, .74), V(.0, -.48, .45), 46)], t, focus=(0, -.52, .45), fstop=4, shake=.003)
def _w07(s, t, d):
    f07.frame(s, t, d); kcam([(0, V(-.44, -.50, .80), V(-.05, .0, .615), 40), (d * .55, V(-.10, -.40, .74), V(.02, .0, .610), 42), (d, V(.22, -.36, .69), V(.06, .0, .615), 44)], t, focus=(.0, -.07, .60), fstop=1.1, shake=.0015)
REG['w07'].frame = _w07
def _more(s): s.g = np.random.default_rng(11).uniform(0, 1, (1500, 8)); s.g[:, 3] *= .8
after('w07', _more)
def _clear(s):
    m, n = look.new('cool'); v = coord(n, 'world'); lw = n('ShaderNodeLayerWeight', i={'Blend': .4}); t = n('ShaderNodeBsdfTransparent', i={'Color': (.42, .74, 1.0, 1)}); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .04, 'Specular IOR Level': .8, 'Emission Strength': .22}); c = n.mix(n.ramp(n.noise(v, 26, 4, .6), .35, .65), (.02, .30, .85), (.10, .62, 1.0)); n.link(c, b.inputs['Base Color']); n.link(c, b.inputs['Emission Color']); q = n('ShaderNodeBump', i={'Strength': .5, 'Distance': .006}); n.link(n.noise(v, 45, 3, .5), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); x = n('ShaderNodeMixShader'); n.link(n.m('ADD', .22, n.m('MULTIPLY', lw.outputs['Facing'], .6)), x.inputs[0]); n.link(t.outputs[0], x.inputs[1]); n.link(b.outputs[0], x.inputs[2]); look.out(n, x.outputs[0], False)
after('w07', _clear)
def _w07b(s, t, d):
    _w07(s, t, d); kcam([(0, V(-.44, -.50, .80), V(-.05, .0, .615), 40), (d * .55, V(-.10, -.40, .74), V(.02, .0, .610), 42), (d, V(.22, -.36, .69), V(.06, .0, .615), 44)], t, focus=(.0, -.03, .60), fstop=2.8, shake=.0015); look.S.cycles.transparent_max_bounces = 32
REG['w07'].frame = _w07b
_gas0 = gasmat
def gasmat(name='gas', cold=((.08, .42, 1.0), 1.3), hot=((1.0, .20, .004), 2.3)): return _gas0(name, cold, hot)
# ---------- fix round 3: the sniffed cutlet stays under the nose, the builder's free arm hangs at his side
def _w02low(s):
    pass
def _free(sd):
    def f(s):
        g = s.g; k = 1 if sd == 'l' else -1; g.arm(sd, [(0, g.w((k * .29, .06, .80)), DN, -k * g.d((1, 0, 0)), g.w((k * .33, .16, 1.08)))]); g.fingers(sd, dict(thumb=22, index=28, middle=32, ring=36, pinky=40))
    return f
after('v03', _free('r')); after('v05b', _free('l'))

# ---------- the friend gets real messy hair, fixed to his head
exec(compile(open(R1 + '/common/tousle.py').read(), 'tousle.py', 'exec'))
_kid0 = kid
def kid(loc, yaw, sit=None):
    g = _kid0(loc, yaw, sit); g.need_hair = True; return g
def _hair(s):
    g = getattr(s, 'g', None)
    if g is None or not getattr(g, 'need_hair', False): return
    look.S.frame_set(1); bpy.context.view_layer.update(); print('hair objs', [o.name for o in g.rig.children_recursive if 'hair' in o.name or 'short02' in o.name]); o = tousle(g.rig); hb = g.rig.matrix_world @ g.rig.pose.bones['head'].matrix; e = link(D.objects.new('headp', None)); e.matrix_world = hb; c = e.constraints.new('COPY_TRANSFORMS'); c.target = g.rig; c.subtarget = 'head'; bpy.context.view_layer.update(); o.parent = e; o.matrix_parent_inverse = hb.inverted()
for _n in ('w01', 'w02', 'v13'): after(_n, _hair)
