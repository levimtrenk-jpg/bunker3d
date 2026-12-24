# shots 15 to 22
def asset(name, make):
    """whatever `make` builds becomes one stamp (a collection outside the scene) that can stand anywhere, many times"""
    old = set(D.objects); r = make(); bpy.context.view_layer.update(); c = D.collections.new(name)
    for o in set(D.objects) - old: c.objects.link(o); [q.objects.unlink(o) for q in list(o.users_collection) if q != c]
    return c, r
def freeze(c):
    """a stamp needs no bones: every piece becomes a plain mesh, nothing hidden inside the head is kept"""
    dg = bpy.context.evaluated_depsgraph_get(); new = []
    for o in list(c.objects):
        if o.hide_render or any(q in o.name for q in ('teeth', 'tongue', 'eyelash')): continue
        if o.type == 'MESH':
            e = o.evaluated_get(dg); me = D.meshes.new_from_object(e, preserve_all_data_layers=False, depsgraph=dg); keep = {'position', 'sharp_face', '.edge_verts', '.corner_vert', '.corner_edge', 'material_index', 'up', 'sole', 'leg', 'rest'}
            [me.attributes.remove(a) for a in [q for q in me.attributes if q.name not in keep and q.data_type != 'FLOAT2' and not q.name.startswith('.')][::-1]]; q = D.objects.new(o.name, me); q.matrix_world = o.matrix_world.copy()
            for i, sl in enumerate(o.material_slots):
                if i < len(me.materials) and sl.material: me.materials[i] = sl.material
            new.append(q)
        elif o.type == 'CURVES': q = D.objects.new(o.name, o.data); q.matrix_world = o.matrix_world.copy(); new.append(q)
    for o in list(c.objects): D.objects.remove(o)
    [c.objects.link(o) for o in new]; [D.meshes.remove(m) for m in list(D.meshes) if m.users == 0]; [D.armatures.remove(m) for m in list(D.armatures) if m.users == 0]; [D.hair_curves.remove(m) for m in list(D.hair_curves) if m.users == 0]
    for im in D.images:
        if im.source == 'FILE' and not im.is_float and im.size[0] > 1024: im.scale(1024, 1024)
def stamp(c, loc, yaw=0, sc=1.0, into=None): e = D.objects.new('st', None); e.instance_type = 'COLLECTION'; e.instance_collection = c; e.location = loc; e.rotation_euler = (0, 0, math.radians(yaw)); e.scale = (sc,) * 3; (into or look.S.collection).objects.link(e); return e
def tubes(name, L, r, mat, k=6):
    """many separate tubes as one mesh"""
    P, F, n = [], [], 0
    for q in L: v, f = tube(q, r, k)[:2]; P.append(v); F += [tuple(int(i) + n for i in x) for x in f]; n += len(v)
    return poly(name, np.vstack(P), F, mat)
CAST = ('hlady', 'hcas', 'dafm', 'hasw', 'hgent', 'dred', 'dold', 'dafw', 'man', 'woman', 'boy', 'girl', 'hmil')
WEAR = {'hlady': [((.60, .33, .09), (.055, .075, .13)), ((.50, .10, .08), (.10, .09, .08)), ((.12, .35, .20), (.30, .22, .12))], 'hasw': [((.13, .30, .33), (.26, .060, .050)), ((.55, .50, .42), (.05, .08, .16)), ((.45, .16, .28), (.08, .08, .09))]}
def people_stamps():
    S_ = []
    for i, nm in enumerate(CAST):
        for j, wr in enumerate(WEAR.get(nm, [None])):
            def mk(): g = Guy(nm, (0, 0, 0), 0, seed=i + j + 1, **({'wear': wr} if wr else {}), **(dict(count=16000, steps=7, rad=(.00012, .00007)) if nm in cast.HAIR else {})); feet(g, .05); nod(g, -14, (i % 3 - 1) * 9); hang(g, 'l'); hang(g, 'r'); g.face([(0, WARMF)]); return g
            old = set(D.objects); mk(); look.S.frame_set(1); bpy.context.view_layer.update(); c = D.collections.new(f'P{nm}{j}'); [c.objects.link(o) for o in set(D.objects) - old]; freeze(c); S_.append(c)
    return S_
def ring_places(n, r0=1.05, dr=.86, seed=5):
    g = np.random.default_rng(seed); P = []; k = 0
    while len(P) < n:
        r = r0 + dr * k; m = int(2 * np.pi * r / .92)
        for i in range(m): a = 2 * np.pi * (i + .5 * (k % 2)) / m; P.append((r * math.cos(a) + g.normal() * .07, r * math.sin(a) + g.normal() * .07))
        k += 1
    return np.array(P[:n])
def plaza(): 'plz' in M or scan('plz', 'concrete_pavement_02', 3.0, tint=(1.0, .90, .78), dirt=(.25, .2, .15)); bx((0, 0, -.05), (900, 900, .1), 'plz')
class Crowd(St):
    def base(s): pano('suburban_garden', 0, .75, .8, sat=1.0); sun(215, 34, 4.6, (1.0, .80, .56), .8); plaza(); s.C = people_stamps(); s.P = ring_places(100)
    def fill(s, into=None):
        g = np.random.default_rng(9); last = -1; R = []
        for i, (x, y) in enumerate(s.P):
            k = int(g.integers(len(s.C)))
            while k == last: k = int(g.integers(len(s.C)))
            last = k; R.append(stamp(s.C[k], (x, y, 0), yawto((-x, -y)) + g.normal() * 16, 1 + g.normal() * .02, into))
        return R
def web():
    'webg' in M or glow('webg', (1.0, .34, .025), 1.7); return 'webg'          # deep gold that stays gold: weak enough not to burn to white
@shot
class s15(Crowd):
    """you in the middle, and around you about a hundred people you know"""
    def build(s): s.base(); s.R = s.fill(); g = s.g = Guy('dman', (0, 0, 0), 20); nod(g, -26, 0); hang(g, 'l'); hang(g, 'r'); smile(g); 'gold' in M or Threads([(0, 1, 0, 1)]); s.o = None; area((-1.5, -1.5, 3.4), (0, 0, 1.4), 1, 60, WARM)
    def frame(s, t, d):
        s.set(t); s.o and D.objects.remove(s.o); L = []; A = V(0, -.05, 1.25); r = np.hypot(*s.P.T)
        for (x, y), q in zip(s.P, r):
            k = ease((t - .1 - q * .16) / .4)
            if k > .02: B = V(x, y, 1.25); u = np.linspace(0, k, 14)[:, None]; A_ = A + V(x, y, 0) / q * .30; Q = A_ * (1 - u) + B * u; Q[:, 2] += (4 * .55 * u * (1 - u))[:, 0]; L.append(Q)
        s.o = tubes('web', L, .0030, web()) if L else None
        for i, e in enumerate(s.R): e.location.z = .012 * max(0, math.sin(5 * t + i)); e.rotation_euler[2] += .0
        kcam([(0, V(.8, -2.5, 2.9), V(0, .2, 1.0), 30), (d, V(1.6, -5.6, 8.6), V(0, .1, .2), 30)], t, focus=(0, 0, 1.3), fstop=11, shake=.004)
@shot
class s16(Crowd):
    """each of them knows another hundred: ten thousand"""
    def build(s):
        s.base(); T = D.collections.new('tile'); s.fill(T); s.G = [(i, j) for i in range(-7, 8) for j in range(-3, 14)]; g = np.random.default_rng(2)
        for i, j in s.G: stamp(T, ((i + .5 * (j % 2)) * 11.6, j * 10.4, 0), 90 * int(g.integers(4)))
        'gold' in M or Threads([(0, 1, 0, 1)]); s.o = None
    def frame(s, t, d):
        s.set(t); s.o and D.objects.remove(s.o); L = []; A = V(0, 0, 1.3)
        for i, j in s.G:
            B = V((i + .5 * (j % 2)) * 11.6, j * 10.4, 1.3); q = np.linalg.norm(B - A); k = ease((t - .05 - q * .010) / .5)
            if k > .02 and q > 1: u = np.linspace(0, k, 20)[:, None]; A_ = A + (B - A) / q * 1.3; Q = A_ * (1 - u) + B * u; Q[:, 2] += (4 * (.6 + .10 * q) * u * (1 - u))[:, 0]; L.append(Q)
        s.o = tubes('web', L, .015, web()) if L else None; kcam([(0, V(4, -20, 19), V(0, 6, 0), 32), (d, V(7, -34, 34), V(0, 16, 0), 32)], t, focus=(0, 0, 1), fstop=22, shake=.02)
def night(col=(.010, .016, .040), hor=(.16, .09, .10), st=1.0, stars=False):
    w = D.worlds.new('night'); look.S.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); n = NT(w); g = n('ShaderNodeTexCoord'); x = n('ShaderNodeSeparateXYZ'); n.link(g.outputs['Generated'], x.inputs[0]); c = n.mix(n.ramp(x.outputs[2], -.02, .32), hor, col)
    if stars: v = n('ShaderNodeTexVoronoi', i={'Scale': 120}); n.link(g.outputs['Generated'], v.inputs['Vector']); k = n.m('MULTIPLY', n.m('SUBTRACT', 1, n.ramp(v.outputs['Distance'], .04, .10)), n.ramp(n.noise(g.outputs['Generated'], 60, 2), .45, .70)); c = n.mix(k, col, (3.0, 2.9, 2.7))
    b = n('ShaderNodeBackground', i={'Strength': st}); n.link(c, b.inputs[0]); o = n('ShaderNodeOutputWorld'); n.link(b.outputs[0], o.inputs[0])
def boxes(C, S, mat):
    """thousands of plain boxes in one mesh; uv in metres for the windows"""
    C, S = np.asarray(C, float), np.asarray(S, float); n = len(C); q = np.array([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], float) * [.5, .5, 1]; P = (C[:, None] + q[None] * S[:, None]).reshape(-1, 3); f = np.array([[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]]); return poly('town', P, (f[None] + 8 * np.arange(n)[:, None, None]).reshape(-1, 4), mat, smooth=False)
@shot
class s17(St):
    """a million, a hundred million: a whole city at night, light runs from window to window"""
    def build(s):
        night(); m, n = look.new('bldg'); g = n('ShaderNodeNewGeometry'); p = n('ShaderNodeSeparateXYZ'); n.link(g.outputs['Position'], p.inputs[0]); nr = n('ShaderNodeSeparateXYZ'); n.link(g.outputs['Normal'], nr.inputs[0]); h = n.m('ADD', p.outputs[0], p.outputs[1]); fx, fz = n.m('FRACT', n.m('DIVIDE', h, 2.6)), n.m('FRACT', n.m('DIVIDE', p.outputs[2], 3.1)); win = n.m('MULTIPLY', n.m('MULTIPLY', n.m('GREATER_THAN', fx, .28), n.m('LESS_THAN', fx, .78)), n.m('MULTIPLY', n.m('GREATER_THAN', fz, .30), n.m('LESS_THAN', fz, .80))); cv = n('ShaderNodeCombineXYZ'); n.link(n.m('FLOOR', n.m('DIVIDE', h, 2.6)), cv.inputs[0]); n.link(n.m('FLOOR', n.m('DIVIDE', p.outputs[2], 3.1)), cv.inputs[1]); n.link(n.m('FLOOR', n.m('DIVIDE', n.m('SUBTRACT', p.outputs[0], p.outputs[1]), 14)), cv.inputs[2]); wn = n('ShaderNodeTexWhiteNoise', noise_dimensions='3D'); n.link(cv.outputs[0], wn.inputs[0]); lit = n.m('MULTIPLY', n.m('MULTIPLY', win, n.m('GREATER_THAN', wn.outputs[0], .62)), n.m('LESS_THAN', n.m('ABSOLUTE', nr.outputs[2]), .5))
        b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .85}); n.link(n.mix(n.ramp(n.noise(g.outputs['Position'], .02, 3), .35, .65), (.050, .042, .040), (.085, .062, .050)), b.inputs['Base Color']); n.link(n.mix(wn.outputs[0], (1.0, .40, .10), (1.0, .66, .32)), b.inputs['Emission Color']); n.link(n.m('MULTIPLY', lit, n.m('ADD', .35, n.m('MULTIPLY', n.m('FRACT', n.m('MULTIPLY', wn.outputs[0], 91.7)), 1.5))), b.inputs['Emission Strength']); out(n, b.outputs[0], False)
        r = np.random.default_rng(11); C, S = [], []
        for i in range(-34, 35):
            for j in range(-10, 78):
                for a, b_ in ((-1, -1), (1, -1), (-1, 1), (1, 1)): x, y = i * 62 + a * 13.5, j * 54 + b_ * 11.5; dd = math.hypot(x - 60, y - 1100); hh = r.uniform(9, 26) + 26 * (r.random() < .18) + 150 * math.exp(-(dd / 460) ** 2) * r.random() ** 1.3; C.append((x, y, 0)); S.append((r.uniform(17, 25), r.uniform(15, 21), hh))
        boxes(C, S, 'bldg'); s.C, s.S = np.array(C), np.array(S)
        'roof' in M or (plain('roof', (.050, .046, .044), .9, (.10, .092, .085), 6, .4, .02), plain('tank', (.16, .085, .045), .85, (.09, .05, .03), 9, .4, .01), plain('duct', (.22, .23, .24), .5, (.15, .15, .16), 5, .2, .005)); c_, s_, c2, s2, c3, s3 = [], [], [], [], [], []          # every roof is a real roof: parapet, stair house, tanks, ducts; tall ones step back
        for (x, y, _), (a, b_, h_) in zip(C, S):
            if y > 1700 or y < -420 or abs(x) > 900: continue
            for q, z in (((x, y - b_ / 2 + .2), (a, .4)), ((x, y + b_ / 2 - .2), (a, .4)), ((x - a / 2 + .2, y), (.4, b_ - .8)), ((x + a / 2 - .2, y), (.4, b_ - .8))): c_.append((*q, h_)); s_.append((*z, 1.3))
            c_.append((x, y, h_)); s_.append((a - .8, b_ - .8, .12)); u_ = lambda k: r.uniform(-k, k)
            if h_ > 34 and r.random() < .7: k_ = r.uniform(.45, .7); C2 = (x + u_(1.5), y + u_(1.5), h_); c2.append(C2); s2.append((a * k_, b_ * k_, h_ * r.uniform(.25, .55)))
            else: c_.append((x + u_(5), y + u_(4), h_)); s_.append((r.uniform(3, 5), r.uniform(3, 4), 3.2))
            for _ in range(3): c3.append((x + u_(a * .38), y + u_(b_ * .36), h_)); s3.append((r.uniform(1.2, 3.4), r.uniform(1, 2.2), r.uniform(.8, 1.9)))
            if r.random() < .33 and y < 900: P_, Q_ = x + u_(6), y + u_(5); cyl((P_, Q_, h_ + 4.0), 1.7, 3.4, 'tank', 14); cyl((P_, Q_, h_ + 6.3), 1.9, 1.3, 'tank', 14, r2=.1); [c3.append((P_ + i_, Q_ + j_, h_)) or s3.append((.25, .25, 2.4)) for i_ in (-1, 1) for j_ in (-1, 1)]
        boxes(c_, s_, 'roof'); boxes(c2, s2, 'bldg'); boxes(c3, s3, 'duct'); 'strt' in M or plain('strt', (.020, .020, .024), .7, (.03, .028, .028), .05); bx((0, 1800, -.5), (9000, 9000, 1), 'strt'); glow('lampl', (1.0, .45, .14), 9); L, Z = [], []
        for i in range(-34, 35):
            for y in np.arange(-500, 4100, 27): L.append((i * 62 + 31 + 5, y, 6.5)); Z.append((1.0, 1.0, .5))
        for j in range(-10, 78):
            for x in np.arange(-2100, 2100, 31): L.append((x, j * 54 + 27 + 5, 6.5)); Z.append((1.0, 1.0, .5))
        boxes(L, Z, 'lampl'); 'gold' in M or Threads([(0, 1, 0, 1)]); s.r = np.random.default_rng(3); ix = s.r.choice(len(C), 900); s.E = [(a, b) for a, b in zip(ix[::2], ix[1::2])]; s.o = None; q = area((-900, -200, 900), (0, 1200, 0), 500, 1.1e7, (.50, .58, 1.0))
        T = [np.r_[s.C[i][:2], s.S[i][2] + 1] for i in range(len(C))]; s.T = np.array(T); near = [i for i in range(len(C)) if -400 < C[i][0] < 420 and 40 < C[i][1] < 1500]; s.E = []; 
        for _ in range(110): i = int(s.r.choice(near)); dd = np.linalg.norm(s.T[:, :2] - s.T[i, :2], axis=1); k = np.nonzero((dd > 90) & (dd < 330))[0]; s.E.append((i, int(s.r.choice(k)), s.r.uniform(0, 2.4)))
    def frame(s, t, d):
        s.set(t); s.o and D.objects.remove(s.o); L = []
        for a, b, t0 in s.E:
            k = ease((t + .6 - t0 * .8) / .5)
            if k > .02: u = np.linspace(0, k, 16)[:, None]; A, B = s.T[a], s.T[b]; Q = A * (1 - u) + B * u; Q[:, 2] += (4 * .16 * np.linalg.norm(A - B) * u * (1 - u))[:, 0]; L.append(Q)
        s.o = tubes('web', L, .32, web()) if L else None; kcam([(0, V(-95, -60, 105), V(20, 330, 10), 26), (d, V(-60, -190, 330), V(30, 520, 0), 26)], t, focus=(0, 600, 20), fstop=64, shake=.05); look.S.camera.data.clip_end = 20000
CITY = [(31.8, 35.2), (40.7, -74), (41.3, -96), (42.4, -71), (34, -118), (51.5, -.1), (48.9, 2.3), (55.8, 37.6), (41, 29), (30, 31.2), (-1.3, 36.8), (6.5, 3.4), (-26.2, 28), (28.6, 77.2), (19.1, 72.9), (13.8, 100.5), (1.35, 103.8), (39.9, 116.4), (35.7, 139.7), (-33.9, 151.2), (-23.5, -46.6), (-34.6, -58.4), (4.7, -74), (19.4, -99.1), (49.3, -123.1), (59.3, 18), (40.4, -3.7), (41.9, 12.5), (52.5, 13.4), (35.7, 51.4), (24.7, 46.7), (33.6, -7.6), (9, 38.7), (-4.3, 15.3), (14.7, -17.4), (25.3, 55.3), (43.2, 76.9), (55, 82.9), (64.1, -21.9), (31.2, 121.5), (14.6, 121), (-6.2, 106.8), (-12, -77), (41.9, -87.6), (29.8, -95.4), (15.5, 32.5), (36.8, 10.2), (38, 23.7), (50.4, 30.5), (60.2, 25)]
def ll(la, lo, r=1.0): a, b = math.radians(la), math.radians(lo); return r * V(math.cos(a) * math.cos(b), math.cos(a) * math.sin(b), math.sin(a))
@shot
class s18(St):
    """six steps go round the whole world"""
    def build(s):
        night((.0015, .0022, .005), (.0015, .0022, .005), 1.0, True); W, H_ = 720, 361; u, v = np.meshgrid(np.linspace(0, 1, W), np.linspace(0, 1, H_)); el = D.images.load(R1 + '/dig/assets/earth_elev.png'); w, h = el.size; px = np.empty(w * h * 4, np.float32); el.pixels.foreach_get(px); E = px.reshape(h, w, 4)[..., 0]; e = E[np.clip((v * (h - 1)).astype(int), 0, h - 1), np.clip((u * (w - 1)).astype(int), 0, w - 1)]; s.E = E; la, lo = (v - .5) * np.pi, (u - .5) * 2 * np.pi; r = 1 + .022 * np.clip(e, 0, 1); P = np.stack([r * np.cos(la) * np.cos(lo), r * np.cos(la) * np.sin(lo), r * np.sin(la)], -1).reshape(-1, 3)
        m, n = look.new('earth'); uv = n('ShaderNodeTexCoord').outputs['UV']; t = n('ShaderNodeTexImage', image=D.images.load(R1 + '/dig/assets/earth_color.jpg')); n.link(uv, t.inputs[0]); ob = n('ShaderNodeTexCoord').outputs['Object']; c = hsv(n, t.outputs[0], .5, 1.12, 1.15); c = n.mix(.3, c, n.mix(n.noise(ob, 40, 6, .7), (.75, .75, .75), (1.25, 1.22, 1.18)), blend='MULTIPLY'); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .78, 'Specular IOR Level': .2}); n.link(c, b.inputs['Base Color']); q = n('ShaderNodeBump', i={'Strength': .5, 'Distance': .012}); n.link(n.m('ADD', n.noise(ob, 60, 6, .7), t.outputs[0]), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); out(n, b.outputs[0], False); s.g = poly('earth', P, grid(W, H_), 'earth', uv=np.stack([u, v], -1).reshape(-1, 2))
        m, n = look.new('cloudm'); ob = n('ShaderNodeTexCoord').outputs['Object']; k = n.m('MULTIPLY', n.ramp(n.noise(ob, 3.2, 9, .62, 1.2), .52, .74), .72); b = n('ShaderNodeBsdfDiffuse', i={'Color': (.9, .92, .95, 1)}); tr = n('ShaderNodeBsdfTransparent'); x = n('ShaderNodeMixShader'); n.link(k, x.inputs[0]); n.link(tr.outputs[0], x.inputs[1]); n.link(b.outputs[0], x.inputs[2]); out(n, x.outputs[0], False); s.c = poly('cloud', *_ball(1.026, 160), 'cloudm') if False else poly('cloud', P / np.linalg.norm(P, axis=1)[:, None] * 1.027, grid(W, H_), 'cloudm')
        m, n = look.new('air'); lw = n('ShaderNodeLayerWeight', i={'Blend': .22}); e_ = n('ShaderNodeEmission', i={'Color': (.20, .46, 1.0, 1), 'Strength': 2.6}); tr = n('ShaderNodeBsdfTransparent'); x = n('ShaderNodeMixShader'); f_ = n.m('MULTIPLY', n.m('POWER', n.ramp(lw.outputs['Facing'], .10, .80), 2.0), n.m('POWER', n.m('SUBTRACT', 1, n.ramp(lw.outputs['Facing'], .70, 1.0)), 1.6)); n.link(n.m('MULTIPLY', f_, .7), x.inputs[0]); n.link(tr.outputs[0], x.inputs[1]); n.link(e_.outputs[0], x.inputs[2]); out(n, x.outputs[0], False); poly('air', P / np.linalg.norm(P, axis=1)[:, None] * 1.075, grid(W, H_), 'air')
        sun(-28, 22, 3.6, (1.0, .92, .80), .5); 'gold' in M or Threads([(0, 1, 0, 1)]); s.r = np.random.default_rng(6); s.lk = []; s.root = link(D.objects.new('spin', None)); s.g.parent = s.c.parent = s.root
        for i in range(len(CITY)): dd = [np.linalg.norm(ll(*CITY[i]) - ll(*c)) for c in CITY]; k = np.argsort(dd); s.lk += [(i, int(j)) for j in k[1:4]] + [(i, int(s.r.choice(k[4:22])))]
        s.D0 = [math.acos(np.clip(ll(*CITY[0]) @ ll(*c), -1, 1)) for c in CITY]; s.o = None
    def frame(s, t, d):
        s.set(t); s.o and D.objects.remove(s.o); L = []
        for a, b in s.lk:
            if s.D0[a] > s.D0[b]: a, b = b, a
            k = ease((t - .15 - s.D0[a] * .85) / .7)
            if k > .02: A, B = ll(*CITY[a]), ll(*CITY[b]); an = math.acos(np.clip(A @ B, -1, 1)); u = np.linspace(0, k, 28)[:, None]; Q = (np.sin((1 - u) * an) * A + np.sin(u * an) * B) / math.sin(an); L.append(Q * (1.028 + .22 * an * u * (1 - u)))
        s.o = tubes('web', L, .0015, web()) if L else None; s.o and setattr(s.o, 'parent', s.root); s.root.rotation_euler = (0, 0, math.radians(-58 - 9 * t)); [setattr(q, 'rotation_euler', (0, 0, math.radians(1.2 * t))) for q in (s.c,)]
        kcam([(0, V(2.9, -1.5, 1.35), V(0, 0, .02), 34), (d, V(3.5, -1.8, 1.55), V(0, 0, 0), 34)], t, focus=(.6, -.3, .3), fstop=32, shake=.002)
@shot
class s19(St):
    """2016: a phone with a list of friends, a finger scrolls"""
    def build(s):
        pano('combination_room', 60, .6, .8, tint=(1, .95, .88)); 'tbl' in M or scan('tbl', 'wood_table_worn', .9, val=.95); bx((0, .1, -.02), (1.6, 1.2, .04), 'tbl', .006); s.R0 = Matrix.Rotation(math.radians(-7), 4, 'Z'); 'pbody' in M or (plain('pbody', (.020, .021, .024), .35, (.03, .03, .034), 300, .15, .0004), plain('cup', (.62, .58, .50), .35, (.5, .45, .38)), plain('coffee', (.060, .025, .010), .12)); b = rbox((0, 0, .0045), (.078, .152, .009), 'pbody', .011)
        m, n = look.new('scr'); uv = n('ShaderNodeTexCoord').outputs['UV']; s.mp = n('ShaderNodeMapping'); n.link(uv, s.mp.inputs[0]); t = n('ShaderNodeTexImage', image=_img('phone'), extension='EXTEND'); n.link(s.mp.outputs[0], t.inputs[0]); e = n('ShaderNodeEmission', i={'Strength': .85}); n.link(t.outputs[0], e.inputs[0]); g_ = n('ShaderNodeBsdfGlossy', i={'Roughness': .06}); x = n('ShaderNodeMixShader', i={0: .05}); n.link(e.outputs[0], x.inputs[1]); n.link(g_.outputs[0], x.inputs[2]); out(n, x.outputs[0], False); q = np.array([[-.0345, -.065, .0093], [.0345, -.065, .0093], [.0345, .065, .0093], [-.0345, .065, .0093]]); p = poly('scr', q, [(0, 1, 2, 3)], 'scr', uv=np.array([[0, 0], [1, 0], [1, 1], [0, 1]])); [setattr(o, 'matrix_world', s.R0 @ o.matrix_world) for o in (b, p)]
        c = V(-.115, .115, 0); a = np.linspace(0, 1, 14); prof = np.array([[.020, 0], [.028, .002], [.034, .02], [.039, .05], [.041, .078], [.0395, .079], [.037, .05], [.032, .022]]); [poly('cup', *tube(np.c_[0 * prof[:, 0] + c[0], 0 * prof[:, 0] + c[1], prof[:, 1] + 1e-6 * np.arange(8)], list(prof[:, 0]), 40, cap=False)[:2], 'cup')]; cyl(c + V(0, 0, .066), .0375, .002, 'coffee', 40); th = np.linspace(-1.5, 1.5, 16); poly('ear', *tube(np.stack([c[0] - .038 - .024 * np.cos(th), c[1] + 0 * th, c[2] + .043 + .024 * np.sin(th)], -1), .0045, 10)[:2], 'cup')
        g = s.g = Guy('dman', (.20, -.34, -.80), 180 + 16); g.realskin('r'); w = g.w; g.pose([(0, {'spine_01': (14, 0, 0), 'spine_02': (6, 0, 0)}, (0, 0, 0)), (3, {'spine_01': (14, 0, 0), 'spine_02': (6, 0, 0)}, (0, 0, 0))]); T = lambda y: (V(.012, y, .013), (-.42, .78, -.40), (-.25, -.25, -1), V(.42, -.40, .02)); tipkeys(g, 'r', [(0, *T(-.030)), (.35, *T(-.034)), (.95, *T(.030)), (1.25, *T(.02)), (1.6, *T(-.034)), (2.2, *T(.030)), (2.9, *T(.02))]); area((-.5, .5, .9), (0, 0, 0), .4, 16, WARM); area((.6, -.2, .8), (0, 0, 0), .5, 6, COLD)
    def frame(s, t, d): s.set(t); u = .30 * ease((t - .35) / .75) + .30 * ease((t - 1.6) / .75); s.mp.inputs['Location'].default_value = (0, .22 - .30 * u, 0); s.mp.inputs['Scale'].default_value = (1, .78, 1); kcam([(0, V(-.07, -.235, .33), V(-.002, .005, .0), 45), (d, V(-.03, -.20, .29), V(0, .008, 0), 45)], t, focus=(0, .0, .01), fstop=6, shake=.0008)
@shot
class s20(St):
    """today: you, three people and a half, and the other side"""
    W = ('dman', 'dred', 'dafm', 'hasw', 'boy', 'dafw')
    def build(s):
        garden(1.0, 1.0, 32, -60, 4.4); 'lawn' in M or scan('lawn', 'grass_path_2', 1.8, sat=1.1); bx((0, 0, -.05), (18, 18, .1), 'lawn'); f, r = az(60), az(-30); s.f, s.r = f, r; A, B = f * 3.0 - r * .92, f * 4.2 + r * .98; s.G = []
        for i, nm in enumerate(s.W): u = i / 5; g = Guy(nm, tuple(A + (B - A) * u), yawto(-f) + 8 - 6 * i, seed=i + 3); feet(g, .05); nod(g, 5 if nm != 'boy' else -6, (18, 10, -8, 12, -14, -16)[i]); hang(g, 'l'); hang(g, 'r'); smile(g, t=(.3 + .25 * i,)); s.G.append(g)
        s.th = Threads([(i, i + 1, .1 + .32 * i, .32) for i in range(5)]); s.th.fwd = -f * .5; area(tuple(-r * 1.2 + V(0, 0, 2.6)), tuple(f * 3 + V(0, 0, 1.2)), .9, 90, WARM)
    def frame(s, t, d): s.set(t); s.th.go([chest(g) for g in s.G], t); f, r = s.f, s.r; kcam([(0, V(0, 0, 1.55) - f * .2 - r * .3, f * 3.6 + V(0, 0, 1.08), 37), (d, V(0, 0, 1.5) - f * .1 + r * .2, f * 3.6 + r * .03 + V(0, 0, 1.08), 37)], t, focus=tuple(f * 3 + V(0, 0, 1.3)), fstop=11, shake=.005)
@shot
class s21(St):
    """the most famous star on the red carpet, cameras flash, and the golden thread reaches her too"""
    def build(s):
        night((.006, .008, .020), (.020, .014, .030)); 'carp' in M or (plain('carp', (.17, .003, .005), .95, (.10, .002, .003), 500, 1.0, .003, sheen=.05), plain('curt', (.13, .010, .020), .9, (.09, .006, .012), 300, .5, .001, sheen=.5), plain('brass', (.62, .42, .14), .34, (.40, .25, .08), metal=1), plain('rope', (.30, .010, .016), .85, (.2, .006, .01), 200, 1, .002), scan('flr', 'concrete_pavement_02', 2.5, val=.45)); bx((0, 1, -.05), (14, 14, .1), 'flr'); bx((0, .8, .004), (2.1, 9, .012), 'carp', .004)
        x = np.linspace(-4, 4, 700); y = 3.6 + .13 * np.sin(x * 11 + .7 * np.sin(x * 2.3)) + .04 * np.sin(x * 29); P = np.vstack([np.c_[x * (1 + .0 * z), y + .03 * math.sin(3 * z) * np.sin(x * 11 + 1), np.full(700, z)] for z in np.linspace(0, 7.5, 16)]); poly('curtain', P, grid(700, 16), 'curt'); [(cyl((sx * 1.36, yy, .5), .022, .95, 'brass'), cyl((sx * 1.36, yy, .02), .16, .035, 'brass'), poly('knob', *[q if j else q + V(sx * 1.36, yy, .99) for j, q in enumerate(_ball(.045))], 'brass')) for sx in (-1, 1) for yy in (-.9, .9, 2.7)]; u = np.linspace(0, 1, 24); [poly('rp', *tube(np.stack([np.full(24, sx * 1.36), y0 + 1.8 * u, .90 - 4 * .26 * u * (1 - u)], -1), .022, 12)[:2], 'rope') for sx in (-1, 1) for y0 in (-.9, .9)]
        g = s.g = Guy('hasw', (0, .95, 0), 0, wear=((.02, .15, .10), (.02, .15, .10))); feet(g, .06); nod(g, 0, -10); hang(g, 'l'); w = g.w; h = g.h; g.arm('r', [(t, w((-.30, -.18, .80 * h + .015 * math.sin(6 * t))), g.d((-.15 + .3 * math.sin(6 * t), -.1, 1)), g.d((0, -1, .1)), w((-.42, .05, .56 * h))) for t in np.arange(0, 5, .25)]); g.fingers('r', dict(thumb=6, index=4, middle=5, ring=7, pinky=8), 0, 6); smile(g, t=(1.2, 2.9)); s.Ph = []
        for i, (nm, x, y, yw) in enumerate((('hmil', -.66, -.95, 164), ('hcas', .74, -.80, -160), ('dafm', -1.02, .30, 125), ('dold', 1.06, .42, -120))):
            q = Guy(nm, (x, y, 0), yw, seed=i + 2); feet(q, .05); nod(q, 6, 0); hh = q.h; C = V(*q.w((0, -.20, .925 * hh))); [q.arm(sd, [(t, q.w((k * .095, -.20, .885 * hh)), q.d((-k * .25, -.55, .8)), q.d((-k, 0, .15)), q.w((k * .34, .05, .62 * hh))) for t in (0, 2.5, 5)]) for sd, k in (('l', 1), ('r', -1))]; [q.fingers(sd, dict(thumb=20, index=42, middle=50, ring=54, pinky=56)) for sd in 'lr']; e, _ = model('Camera_01', ['Camera_01'], tuple(C - V(0, 0, .035)), yw + 180 if False else yw); L = D.lights.new('fl', 'POINT'); L.shadow_soft_size = .03; L.color = (.85, .92, 1.0); o = link(D.objects.new('fl', L)); o.location = tuple(C + V(*q.d((0, -.07, .09)))); s.Ph.append((L, i, poly('fb', *_ball(.022), 'spark' if 'spark' in M else 'gold') if 'spark' in M else None, o))
        for x, c, p in ((-2.6, (1.0, .72, .42), 210), (2.6, (.70, .78, 1.0), 130), (0, (1.0, .82, .62), 60)): area((x, -1.8, 3.6), (0, .9, 1.2), .5, p * .55, c)
        area((0, 3.0, 3.8), (0, .95, 1.4), .6, 130, (1.0, .7, .45)); s.th = Threads([(0, 1, .4, .8)])
    def frame(s, t, d):
        s.set(t)
        for L, i, b, o in s.Ph: f_ = (t * 2.3 + i * .37) % 1; L.energy = 95 * max(0, 1 - f_ * 6)
        s.th.go([V(.55, -2.2, 1.0), chest(s.g)], t); kcam([(0, V(-.55, -2.75, 1.10), V(0, .9, 1.12), 33), (d, V(.35, -2.05, 1.25), V(0, .9, 1.16), 33)], t, focus=(0, .9, 1.3), fstop=6, shake=.006)
@shot
class s22(St):
    """he holds the letter out to you: your turn. it is the first picture of the film again"""
    def build(s):
        s.sun = street(ground=True); f, r = az(82), az(-8); s.f, s.r = f, r; H = s.H = f * .98 + V(0, 0, 1.17) - r * .06; g = s.g = Guy('dman', tuple(f * 1.42 - r * .02), yawto(-f)); g.realskin('r'); feet(g, .05); U = V(0, 0, 1); g.pose([(0, {'spine_01': (2, 0, 0), 'spine_03': (2, 0, 4), 'head': (4, 0, 0)}, (0, .04, 0)), (.7, {'spine_01': (6, 0, 0), 'spine_03': (4, 0, 10), 'head': (4, 0, -4)}, (0, -.02, 0)), (2.3, {'spine_01': (6, 0, 0), 'spine_03': (4, 0, 9), 'head': (3, 3, -4)}, (0, -.02, 0))]); hang(g, 'l'); d_ = -f * .45 + r * .89 + U * .06; n_ = U * .70 - f * .70; arm_letter(g, 'r', [(0, H + f * .22 - U * .10, d_, n_, g.w((-.50, .10, .96))), (.75, H, d_, n_, g.w((-.50, .10, .96))), (2.3, H + U * .008, d_, n_, g.w((-.50, .10, .96)))]); fingers_letter(g, 'r', 0); smile(g, t=(.2, 1.7)); s.L = Letter(); area(tuple(-f * .1 - r * .9 + U * 2.2), tuple(f * 1.3 + U * 1.4), .6, 30, WARM); s.lv = leaves(18)
    def frame(s, t, d):
        s.set(t); s.L.shape(bend=-.07 + .03 * math.sin(4 * t), roll=.03); s.L.put(held(s.g, 'r')); f, r, H = s.f, s.r, s.H
        for i, (o, ax, w, k_) in enumerate(s.lv): o.location = az(60 + 60 * ((i * .137 + .3 * t) % 1)) * (1.2 + (i * .37) % 1 * 2) + V(0, 0, .4 + (i * .71) % 1 * 1.6); o.rotation_euler = Euler([w * t * x + i for x in ax]); o.scale = (k_,) * 3
        kcam([(0, V(0, 0, 1.50), f * 1.0 + V(0, 0, 1.36), 34), (d, V(0, 0, 1.50) + f * .04, f * .95 + V(0, 0, 1.32), 36)], t, focus=tuple(H + f * .1), fstop=7, shake=.005)
@shot
class s23(St):
    """that friend who knows everybody: he waves in the middle of the street, everyone around turns to him, golden threads run from him to all of them and on"""
    keep = ('casualsuit', 'elegantsuit', 'worksuit')
    W = (('hlady', -.86, .95), ('dold', .92, 1.0), ('hasw', -.60, 1.9), ('dafw', .60, 1.95), ('hcas', -1.35, 2.2), ('hgent', 1.42, 2.4), ('dred', .06, 2.9), ('girl', -.62, .10), ('dman', .82, .12))
    def build(s):
        s.sun = street(ground=True); f, r = az(112), az(22); s.f, s.r = f, r; P = f * 2.75; g = s.g = Guy('dafm', tuple(P), yawto(-f) + 4); feet(g, .06); hang(g, 'l'); smile(g, t=(.9, 2.2)); h = g.h; w = g.w
        g.pose([(t, {'spine_01': (2, 0, 2 * math.sin(2.4 * t)), 'spine_03': (2, 0, 5 * math.sin(2.4 * t)), 'head': (-5, 3 * math.sin(3 * t), 12 * math.sin(1.9 * t - .6))}, (.012 * math.sin(2.4 * t), 0, 0)) for t in np.arange(0, 3.4, .3)])
        g.arm('r', [(t, w((-.36 + .05 * math.sin(8 * t), -.20, .93 * h)), g.d((-.10 + .34 * math.sin(8 * t), -.1, 1)), g.d((0, -1, .1)), w((-.50, .02, .66 * h))) for t in np.arange(0, 3.4, .1)]); g.fingers('r', dict(thumb=6, index=4, middle=5, ring=7, pinky=8), 0, 6); s.G = [g]
        for i, (nm, x, y) in enumerate(s.W):
            p = P + f * y + r * x; o = Guy(nm, tuple(p), yawto(P - p) + (10 if x < 0 else -10), seed=i + 2, **(dict(count=30000, steps=8) if nm in cast.HAIR and nm != 'dafw' else {})); feet(o, .05); nod(o, -4 if nm == 'girl' else 3, 0); hang(o, 'l'); hang(o, 'r'); smile(o, t=(.3 + .22 * i,)); s.G.append(o)
        n = len(s.W); s.far = [P + r * x + f * y + V(0, 0, z) for x, y, z in ((-3.2, 5, 1.9), (3.0, 5.5, 2.1), (-1.6, 9, 2.3), (1.9, 9, 2.4), (-2.6, -1.2, 1.5), (2.6, -1.3, 1.5))]; s.th = Threads([(0, i + 1, .15 + .16 * i, .32) for i in range(n)] + [(0, n + 1 + i, 1.5 + .1 * i, .45) for i in range(6)]); s.th.fwd = -f * 1.15; area(tuple(-r * 1.2 + V(0, 0, 2.6)), tuple(P + V(0, 0, 1.3)), .9, 130, WARM)
    def frame(s, t, d):
        s.set(t); bpy.context.view_layer.update(); s.th.go([chest(q) for q in s.G] + s.far, t); f, r = s.f, s.r; P = f * 2.75
        kcam([(0, f * .45 - r * .12 + V(0, 0, 1.62), P + V(0, 0, 1.40), 32), (d, -f * .85 + r * .20 + V(0, 0, 2.35), P + f * .4 + V(0, 0, 1.10), 32)], t, focus=tuple(P + V(0, 0, 1.4)), fstop=11, shake=.005)
