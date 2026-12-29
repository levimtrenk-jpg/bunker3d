# "you invented the fridge": 15 shots, all in one real-size kitchen. runs inside the jar film namespace (see film.py)
import numpy as np
def schnmat():
    """fried breadcrumb coating, matched to two photos (fridge/רפרנס שניצל): deep orange gold, not beige; the whole surface is coarse crumbs,
    each crumb lit on top and shadowed under; dark fried brown on the high crumbs, the ridges and the edge; a few dark burnt spots; a little oil"""
    if 'schn' in M: return
    for name, base, hi, dark, cav, edge in (('schn', (.76, .29, .075), (.98, .49, .16), (.22, .065, .012), (.13, .038, .008), (.15, .042, .008)),
                                            ('schnbad', (.40, .34, .14), (.56, .50, .26), (.18, .16, .06), (.24, .21, .09), (.15, .13, .05))):
        m, n = look.new(name); v = coord(n, 'rest'); cr = n.attr('cr'); rim = n.attr('rim'); pt = n.attr('patch'); sp = n.attr('spk')
        g1 = n('ShaderNodeTexVoronoi', feature='F1', i={'Scale': 720, 'Randomness': 1.0}); n.link(v, g1.inputs['Vector'])        # 1.4 mm grains
        g2 = n('ShaderNodeTexVoronoi', feature='F1', i={'Scale': 1700, 'Randomness': 1.0}); n.link(v, g2.inputs['Vector'])       # 0.6 mm grains
        e1 = n.ramp(g1.outputs['Distance'], .08, .62); e2 = n.ramp(g2.outputs['Distance'], .08, .62)                           # 0 on a grain's top, 1 in the gap
        bright = n('ShaderNodeSeparateColor'); n.link(g1.outputs['Color'], bright.inputs[0]); br = bright.outputs[0]
        c = n.mix(n.ramp(n.m('ADD', pt, n.m('MULTIPLY', n.noise(v, 40, 4, .6), .40)), .40, 1.10), hi, base)                    # lighter and darker frying patches
        c = n.mix(n.ramp(n.m('ADD', pt, n.m('MULTIPLY', n.noise(v, 28, 4, .65), .5)), .95, 1.35, 0, .55), c, tuple(.5 * x for x in base))  # browner fried patches
        c = n.mix(n.m('MULTIPLY', n.m('SUBTRACT', 1.0, e1), n.m('ADD', .45, n.m('MULTIPLY', br, .5))), c, hi)                 # every grain's top is bright gold
        c = n.mix(n.ramp(cr, .60, 1.0, 0, .55), c, dark)                                                                      # the highest crumbs and ridges fry darker
        c = n.mix(n.ramp(n.m('ADD', n.m('MULTIPLY', e1, .7), n.m('MULTIPLY', e2, .3)), .62, .95, 0, .85), c, cav)           # only the deep gaps between grains go dark
        c = n.mix(n.ramp(sp, .05, .45, 0, .95), c, dark); c = n.mix(n.ramp(rim, .30, 1.0, 0, .85), c, edge)
        b = n('ShaderNodeBsdfPrincipled', i={'Specular IOR Level': .12, 'Subsurface Weight': .08, 'Subsurface Radius': (1, .45, .2), 'Subsurface Scale': .002}); n.link(c, b.inputs['Base Color'])
        n.link(n.ramp(n.m('ADD', n.noise(v, 22, 3, .5), n.m('MULTIPLY', e1, .35)), .45, 1.05, .55, .88), b.inputs['Roughness'])
        q = n('ShaderNodeBump', i={'Strength': .85, 'Distance': .0009}); n.link(n.m('ADD', n.m('MULTIPLY', n.m('SUBTRACT', 1.0, e1), 1.0), n.m('MULTIPLY', n.m('SUBTRACT', 1.0, e2), .45)), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); out(n, b.outputs[0], False)
_SV = {}
def _worley(P, cell, rng, hmin, hmax, rmin, rmax):
    """bumps of random size around one random point per cell: crumbs"""
    q = P / cell; c0 = np.floor(q).astype(np.int64); best = np.zeros(len(P))
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = c0 + (dx, dy, dz); h = (c[:, 0] * 73856093) ^ (c[:, 1] * 19349663) ^ (c[:, 2] * 83492791) ^ rng; h = (h * 2654435761) & 0xffffffff
                u = lambda k: ((h * (k * 2246822519 + 1)) >> 7 & 0xffff) / 65535.0
                o = np.stack([u(1), u(2), u(3)], -1); d = np.linalg.norm(q - (c + o), axis=1) * cell; r = rmin + (rmax - rmin) * u(4); ht = hmin + (hmax - hmin) * u(5)
                best = np.maximum(best, ht * np.clip(1 - (d / r) ** 2, 0, 1) ** .75)
    return best
def schnv(seed, lo=False):
    """one cutlet as it comes out of the pan: a flat uneven teardrop about 18 x 11 cm, 7-10 mm thick, thinner at the edge,
    a little wavy, the coating made of thousands of crumbs (2-3 mm) with fine crumbs between them, puffed blisters where it lifted off the meat, a ragged edge"""
    if (seed, lo) in _SV: return _SV[(seed, lo)]
    nr, na = (56, 320) if lo else (112, 640); u = np.linspace(.004, 1, nr); t = np.linspace(0, 2 * np.pi, na, endpoint=False); U, T_ = np.meshgrid(u, t, indexing='ij'); zt = np.sqrt(np.clip(1 - U ** 2, 0, 1))
    top = np.stack([U * np.cos(T_), U * np.sin(T_), zt], -1).reshape(-1, 3); bot = np.stack([U[:-1] * np.cos(T_[:-1]), U[:-1] * np.sin(T_[:-1]), -zt[:-1]], -1).reshape(-1, 3); S0 = np.vstack([top, bot])
    it = np.arange(nr * na).reshape(nr, na); ib = np.vstack([nr * na + np.arange((nr - 1) * na).reshape(nr - 1, na), it[-1:]])
    q = lambda I, flip: (lambda f: f[:, ::-1] if flip else f)(np.stack([I[:-1], np.roll(I, -1, 1)[:-1], np.roll(I, -1, 1)[1:], I[1:]], -1).reshape(-1, 4))
    F0 = np.vstack([q(it, True), q(ib, False)]); g = np.random.default_rng(seed); a = np.arctan2(S0[:, 1], S0[:, 0])
    k = 1 + .10 * np.sin(2 * a + g.uniform(0, 6)) + .07 * np.sin(3 * a + g.uniform(0, 6)) + .04 * np.sin(5 * a + g.uniform(0, 6)) + .05 * fb3(S0 * 2.2 + seed * 3, 2) + .04 * fb3(S0 * 9 + seed, 2) + .025 * fb3(S0 * 26 + seed, 2)
    tear = 1 + .16 * np.cos(a)                                      # one end wider, like a breast cut
    A, B, C = .090 * g.uniform(.92, 1.08), .056 * g.uniform(.92, 1.08), .0088
    v = S0 * (A, B, C); v[:, :2] *= (k * tear)[:, None]
    rr = np.hypot(S0[:, 0], S0[:, 1]); v[:, 2] *= (1 + .30 * fb3(S0 * 3 + seed, 2)) * (.80 + .20 * np.clip((1.0 - rr) * 3.0, 0, 1) ** .5)
    nrm = S0 / np.array([A, B, C]); nrm /= np.linalg.norm(nrm, axis=1)[:, None]
    P = v * 1000.0
    blis = np.clip(fb3(S0 * 4.5 + seed * 7, 3) * 1.6 + .1, 0, None) * 2.6 + 6.0 * (1 - np.abs(fb3(S0 * 6 + seed * 11, 3))) ** 3 + 2.2 * (1 - np.abs(fb3(S0 * 13 + seed * 13, 2))) ** 4 + 6.0 * np.clip(fb3(S0 * 2.6 + seed * 17, 3) + .25, 0, None) * (S0[:, 2] > 0) + 2.5 * np.clip(fb3(S0 * 2.6 + seed * 19, 3) + .2, 0, None) * (S0[:, 2] < 0)          # puffs, lumps, and the coating wrinkled into ridges (mm)
    c1 = np.maximum(_worley(P, 2.8, seed * 31 + 7, .5, 1.6, 1.8, 2.8), _worley(P + 1.4, 2.8, seed * 31 + 9, .4, 1.4, 1.6, 2.6)); c2 = _worley(P, 1.3, seed * 31 + 11, .2, .55, .7, 1.1); c3 = _worley(P, 6.0, seed * 31 + 13, .4, 1.4, 3.0, 4.5)
    crumbs = np.maximum(c1, c2) + .45 * c3
    rim0 = np.clip(1 - np.abs(S0[:, 2]) / .45, 0, 1); d = (blis * (1 - .7 * rim0) + crumbs * (1 - .85 * rim0) + .5 * c2 * rim0) / 1000.0; v = v + nrm * d[:, None]
    v[:, 2] += .004 * np.sin(v[:, 0] * 20 + seed) + .003 * np.cos(v[:, 1] * 24 + 2 * seed) + .009 * (v[:, 0] / .09) ** 2 * g.uniform(.4, 1.3) + .006 * np.clip(v[:, 1] / .05 - .3, 0, None) ** 2 * g.uniform(-1, 1)      # it is not flat: it sags and curls
    rim = np.clip(1 - np.abs(S0[:, 2]) / .55, 0, 1) ** 1.2
    spk = np.clip(_worley(P, 5.0, seed * 31 + 17, -1.4, 1.2, 1.0, 2.0), 0, 1)                # single crumbs fried darker
    patch = np.clip(.5 + .7 * fb3(S0 * 3.2 + seed * 5, 4) + .25 * rim, 0, 1)
    _SV[(seed, lo)] = (v, F0, dict(cr=np.clip((crumbs - .4) / 1.6, 0, 1), rim=rim, patch=patch, spk=spk)); return _SV[(seed, lo)]
def schnitzel(name, seed, loc, R=None, mat='schn', lo=False):
    v, f, tg = schnv(seed, lo); o = poly(name, v, f, mat, tags=tg); m = Matrix.Translation(Vector(loc)) @ Matrix((R if R is not None else np.eye(3)).tolist()).to_4x4(); o.matrix_world = m; return o
def biter(name, seed=77):
    v, f, tg = schnv(seed); v = np.c_[v[:, 2], v[:, 1], v[:, 0] + .075]; return poly(name, v, f, 'schn', tags=tg)
def dome(name, c, r, h, mat, pw=1.6):
    a = np.linspace(0, 6.2832, 65)[:-1]; q = np.linspace(0, 1, 25); V_ = [(c[0] + r * u * math.cos(t), c[1] + r * u * math.sin(t), c[2] + h * (1 - u ** pw)) for u in q for t in a]; n = len(a)
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(q) - 1) for j in range(n)]; return poly(name, np.array(V_), F, mat)
def heap(c, n=150, r=.55, h=.42, seed=3, front=.05):
    """a mound of schnitzels that really lie on each other: the places come from a Blender rigid body drop (heapsim.py -> heap_sim.npz),
    each cutlet fell onto the core and the ones under it and came to rest; nothing floats"""
    schnmat(); O = []; base = [schnitzel(f'sv{i}', 40 + i, (0, 0, -50)) for i in range(6)]; bl = [schnitzel(f'sl{i}', 40 + i, (0, 0, -50), lo=True) for i in range(6)]
    plain('schncore', (.20, .075, .014), rough=.7, var=(.32, .12, .02), sc=60, bump=.8, dist=.003) if 'schncore' not in M else None; O.append(dome('core', (c[0], c[1], c[2] - .01), r * .9, h * .90, 'schncore', 1.25))
    q = np.load(R1 + '/fridge40/heap_sim.npz'); T, B = q['T'], q['B']
    if 'core' in q.files: cr_, ch_, cp_ = q['core']; O[-1].hide_render = True; O.append(dome('core2', (c[0], c[1], c[2] - .01), float(cr_), float(ch_), 'schncore', float(cp_)))
    if 'H' in q.files:                                                   # inner filler just under the top cutlets (crumb surface), replaces the bare dome
        O[-1].hide_render = True; X = q['HX']; n_ = len(X); Hv = np.array([(c[0] + x, c[1] + y, c[2] + q['H'][a, b]) for a, x in enumerate(X) for b, y in enumerate(X)])
        Hf = [(a * n_ + b, a * n_ + b + 1, (a + 1) * n_ + b + 1, (a + 1) * n_ + b) for a in range(n_ - 1) for b in range(n_ - 1)]; O.append(poly('fill', Hv, Hf, 'schn'))
    D = q['D'] if 'D' in q.files else None; EX = [(np.array([min(v.co[a] for v in b.data.vertices) for a in range(3)]), np.array([max(v.co[a] for v in b.data.vertices) for a in range(3)])) for b in base]
    for i, (m, k) in enumerate(zip(T, B)):
        W4 = Matrix.Translation(Vector(c)) @ Matrix(m.tolist())
        if D is None: o = inst(base[int(k)], (0, 0, 0), (0, 0, 0)); o.matrix_world = W4; O.append(o); continue
        lo, hi = EX[int(k)]; ce = (hi + lo) / 2; sz = (hi - lo) * 1.18; lx = ce[0] + (np.arange(4) / 3 - .5) * sz[0]; ly = ce[1] + (np.arange(4) / 3 - .5) * sz[1]
        v, f, tg = schnv(40 + int(k), True); u = np.clip((v[:, 0] - lx[0]) / (lx[1] - lx[0]), 0, 2.999); w = np.clip((v[:, 1] - ly[0]) / (ly[1] - ly[0]), 0, 2.999); u0, w0 = u.astype(int), w.astype(int); fu, fw = u - u0, w - w0
        L_ = -D[i]; dz = L_[u0, w0] * (1 - fu) * (1 - fw) + L_[u0 + 1, w0] * fu * (1 - fw) + L_[u0, w0 + 1] * (1 - fu) * fw + L_[u0 + 1, w0 + 1] * fu * fw   # the same bend the pile was built with
        v2 = v.copy(); v2[:, 2] += dz; o = poly(f'hp{i}', v2, f, 'schn', tags=tg); o.matrix_world = W4; O.append(o)
    return O
def kid(loc, yaw, sit=None):
    """the friend: a boy in a t-shirt and jeans"""
    g = Guy('boy', loc, yaw); 
    for o in g.rig.children_recursive:
        if o.name.endswith('_hair'): o.hide_render = False
    return g
class KDay(Kitchen):
    """our kitchen by day, without the fridge until the end"""
    haze = {}
    def day(s, room=True):
        s.tent = (3.6, 3.2, 0); HAZE.clear(); sky(hdr='kloofendal_48d_partly_cloudy_puresky_2k', topk=.4, light=.35, view=1.0, sun_az=60); s.sd = Vector((-.35, -.62, .70)).normalized(); woodmats(False); clothmat(haze=False); s.kitchen()
        if room: s.room()
        s.aw = _AW()
@shot
class f01(KDay):
    """hook: the friend sits on a mountain of schnitzels and bites into one"""
    def build(s):
        s.day(); C = (0, -.45, 0); H = .645; s.hp = heap(C, 1000, .95, H); top = float(np.load(R1 + '/fridge40/heap_sim.npz')['top']); s.dz_ = top - .79; g = s.g = kid((C[0], C[1] + .03, 0), 0); w = g.w; fw = g.d((0, -1, 0)); lf = g.d((1, 0, 0))
        dz = top + .06 - (g.mw @ g.pb['pelvis'].head).z; T = [i / 6 for i in range(16)]
        g.pose([(q, dict(pelvis=(-6, 0, 0), spine_01=(-3 + 3 * math.sin(2.6 * q), 0, 0), spine_02=(2, 0, 0), neck_01=(4, 0, 0), head=(6 + 4 * math.sin(3.1 * q), 3 * math.sin(1.7 * q), 0)), (0, 0, dz)) for q in T])
        for sd, k in (('l', 1), ('r', -1)): g.step(sd, [(0, k * .07, -.50, top - .17)])
        look.S.frame_set(1); bpy.context.view_layer.update(); m = Vector([float(x) for x in g.pt('head')]) + g.d((0, -.10, .035)); s.m = m
        s.sc = biter('bite'); hm = lambda k: m + g.d((-.135 - .02 * k, -.02, -.125 - .02 * k)); fd = (UP * .9 + fw * .2).normalized(); pd = (fw * .9 - lf * .2).normalized(); el = w((-.21, -.05, top + .26)); g.arm('r', [(0, hm(1), fd, pd, el), (.55, hm(0), fd, pd, el), (.95, hm(.5), fd, pd, el), (1.45, hm(0), fd, pd, el), (2.2, hm(1), fd, pd, el)]); g.grip('r', 70, 40)
        g.arm('l', [(0, w((.22, -.20, top + .03)), DN + fw * .3, -lf * .3 + DN * .7, w((.25, .02, top + .25)))]); g.fingers('l', dict(thumb=20, index=30, middle=32, ring=34, pinky=36))
        g.hold('r', [s.sc], .55, 0.0, (.06, .02)); C_ = FACE(hface.SMILE); g.face([(0, FACE(dict(jawOpen=.35))), (.50, FACE(dict(jawOpen=.55, mouthFunnel=.2))), (.70, FACE(dict(jawOpen=.0))), (.95, FACE(dict(jawOpen=.25))), (1.2, C_), (1.5, FACE(dict(jawOpen=.2), hface.SMILE)), (1.8, C_)])
        area((-1.2, -2.4, 1.6), (0, -.5, .7), 1.0, 30, (1.0, .88, .74)); area((1.6, -1.2, 1.3), (0, -.5, .7), .8, 10, (.75, .85, 1.0))
    def frame(s, t, d):
        if os.environ.get('HPCAM'): s.set(t); kcam([(0, V(.95, -2.05, .30), V(.25, -.80, .30), 55), (d, V(.95, -2.05, .30), V(.25, -.80, .30), 55)], t, focus=(.45, -1.2, .3), fstop=8, shake=0); return
        s.set(t); z_ = s.dz_; kcam([(0, V(.45, -2.20, .42 + z_ * .6), V(.0, -.45, 1.02 + z_), 30), (d, V(.30, -1.95, .50 + z_ * .6), V(.0, -.45, 1.08 + z_), 32)], t, focus=(0, -.5, 1.3 + z_), fstop=6, shake=.004)
def icemat():
    if 'ice' in M: return
    m, n = look.new('ice'); b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (.90, .95, 1.0, 1), 'Transmission Weight': .92, 'Roughness': .16, 'Subsurface Weight': .05, 'IOR': 1.31, 'Specular IOR Level': .5}); v = coord(n, 'rest'); q = n('ShaderNodeBump', i={'Strength': .25, 'Distance': .002}); n.link(n.noise(v, 60, 4, .6), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); out(n, b.outputs[0], False)
    plain('water', (.80, .90, .95), .05, sc=10, bump=.1, spec=.5, haze=False); plain('plate', (.92, .90, .86), .35, (.84, .82, .78), 30, .15, .0005, spec=.5, haze=False)
_IC = {}
def cube(seed, a=.040):
    """an ice cube with soft melted corners"""
    if seed not in _IC: S0, F0 = sphere(20, 14); p = np.sign(S0) * np.abs(S0) ** .35; p = p / np.max(np.abs(p), 1)[:, None] * (np.abs(S0).max(1)[:, None] ** .2); g = np.random.default_rng(seed); _IC[seed] = (p * a / 2 * (1 + .04 * fb3(S0 * 2 + seed, 2))[:, None] * g.uniform(.9, 1.1, 3), F0)
    return _IC[seed]
class Icebox:
    """an old oak icebox, the same size as the fridge it becomes: 72 x 66 x 178 cm, zinc lined, brass latch, door on the right"""
    W, DP, HT, TH = .72, .66, 1.78, .062
    def __init__(s, loc=(0, .15, 0)):
        metals(); plain('zinc', (.50, .51, .52), .58, (.40, .41, .42), 18, .12, .0006, metal=.7, haze=False, dirt=(.30, .28, .25), dk=.35, dsc=5); s.root = link(D.objects.new('icebox', None)); s.root.location = loc; W, DP, H_, T_ = s.W, s.DP, s.HT, s.TH; s.part = {}
        def add(k, *P):
            r = s.part.setdefault(k, link(D.objects.new(k, None))); r.parent = s.root
            for (v, f), m in P: o = poly(k, v, f, m, smooth=False); o.parent = r
            return r
        z0 = .10; zc = (z0 + H_) / 2; h = H_ - z0
        for k, sx in (('left', -1), ('right', 1)): add(k, (box((sx * (W / 2 - T_ / 2), 0, zc), (T_, DP, h), None, .006), 'oak'), (box((sx * (W / 2 - T_ - .002), 0, zc), (.004, DP - .02, h - .02)), 'zinc'))
        add('back', (box((0, DP / 2 - T_ / 2, zc), (W - 2 * T_, T_, h), None, .004), 'oak'), (box((0, DP / 2 - T_ - .002, zc), (W - 2 * T_, .004, h - .02)), 'zinc'))
        add('top', (box((0, 0, H_ - .025), (W + .04, DP + .03, .05), None, .01), 'oak')); add('bottom', (box((0, 0, z0 + T_ / 2), (W - 2 * T_, DP, T_)), 'oak'), (box((0, 0, z0 + T_ + .002), (W - 2 * T_ - .02, DP - .02, .004)), 'zinc'), *[(box((x * (W / 2 - .05), y * (DP / 2 - .05), z0 / 2), (.06, .06, z0), None, .01), 'oak') for x in (-1, 1) for y in (-1, 1)])
        s.iz = z0 + T_; s.sz = [.62, 1.18]
        for i, z in enumerate(s.sz): add(f'shelf{i}', *[(box((x, .0, z), (.012, DP - T_ - .04, .008)), 'zinc') for x in np.linspace(-(W / 2 - T_ - .01), W / 2 - T_ - .01, 15)], (box((0, -DP / 2 + .03, z), (W - 2 * T_, .02, .02)), 'zinc'))
        s.hg = link(D.objects.new('ihinge', None)); s.hg.parent = s.root; s.hg.location = (W / 2, -DP / 2, 0); cx = -W / 2; dz = (z0 + H_ - .05) / 2; dh = H_ - .05 - z0
        Dd = [(box((cx, -.025, dz), (W, .05, dh), None, .008), 'oak')] + [(box((cx + sx * (W / 2 - .05), -.052, dz), (.07, .006, dh - .02), None, .003), 'oak') for sx in (-1, 1)] + [(box((cx, -.052, z), (W - .10, .006, .07), None, .003), 'oak') for z in (z0 + .06, dz, H_ - .11)] + [(box((cx - W / 2 + .05, -.075, 1.05), (.030, .05, .16), None, .006), 'brass'), (box((cx - W / 2 + .05, -.10, 1.05), (.022, .02, .10), None, .006), 'brass')] + [(box((cx + W / 2 - .01, -.03, z), (.03, .06, .12), None, .006), 'brass') for z in (.35, 1.45)] + [(box((cx, .004, dz), (W - .10, .008, dh - .10)), 'zinc')]
        s.door = []
        for (v, f), m in Dd: o = poly('idoor', v, f, m, smooth=False); o.parent = s.hg; s.door.append(o)
    def open(s, deg): s.hg.rotation_euler = (0, 0, math.radians(deg))
    def wpos(s, p): return Vector(p) + s.root.location
def plate_of(loc, n=4, seed=5, mat='schn', stack=True):
    """a white plate with a few cutlets on it"""
    icemat(); v, f = lathe_cut([(0, 0), (.085, 0), (.095, .004), (.125, .016), (.128, .019), (.121, .018), (.092, .008), (0, .006)], None, 60); P = [poly('plate', v + V(*loc), f, 'plate')]; g = np.random.default_rng(seed)
    for i in range(n): a = 35 + 70 * i + g.uniform(-10, 10); r_ = .03 * (i > 0); P.append(schnitzel(f'pl{i}', 60 + i, (loc[0] + r_ * math.cos(math.radians(a)), loc[1] + r_ * math.sin(math.radians(a)), loc[2] + .018 + .009 * i), rot(g.uniform(-5, 5), g.uniform(-5, 5), a) * .74, mat))
    return P
@shot
class f02(KDay):
    """the cutlets on the counter by the sunny window go grey and green and start to stink; a fly lands"""
    def build(s):
        s.day(); schnmat(); T = .886; s.c = (-1.05, .26, T); s.pl = plate_of(s.c, 3); s.bad = [o for o in s.pl[1:]]
        for o in s.bad: o.data.materials.append(M['schnbad'])
        s.st = []; emit('stink', (.45, .85, .25), 2.2); s.fl, _ = fly(2.4); area((-1.2, 1.4, 1.9), (-1.05, .26, .9), .6, 24, (1.0, .88, .70)); area((-1.55, .05, 1.10), (-1.05, .26, .92), .25, 9, (1.0, .82, .60))
        s.mix = []
        for o in s.bad:
            m = o.data.materials; o.data.attributes.new('rot', 'FLOAT', 'POINT')
        mm = M['schn'].copy(); mm.name = 'schnrot'; n = NT(mm); b = next(q for q in mm.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); c = b.inputs['Base Color'].links[0].from_socket; s.rv = n('ShaderNodeValue'); s.rv.outputs[0].default_value = 0; n.link(n.mix(n.m('MULTIPLY', s.rv.outputs[0], n.ramp(n.noise(coord(n, 'rest'), 30, 4, .7), .3, .6)), c, (.34, .32, .17)), b.inputs['Base Color'])
        for o in s.bad: o.data.materials[0] = mm
    def frame(s, t, d):
        s.set(t); wt = rel('f02', 'מסריחים'); u = .22 * ease((t - .6) / (wt - .2)); s.rv.outputs[0].default_value = u
        c = kcam([(0, V(-.84, -.12, 1.20), V(-1.05, .26, .92), 40), (d, V(-.88, -.04, 1.15), V(-1.05, .26, .925), 44)], t, focus=(-1.05, .26, .92), fstop=4.5, shake=.002)
        [D.objects.remove(o) for o in s.st]; s.st = []; k = ease((t - wt + .3) / .5)
        if k > .02:
            for i, dx in enumerate((-.04, .0, .04)):
                q = np.linspace(0, 1, 30); ph = 5 * t + 2 * i; P = np.stack([s.c[0] + dx + .012 * np.sin(14 * q - ph), s.c[1] + .006 * np.cos(11 * q - ph), s.c[2] + .05 + .16 * k * q], -1); s.st.append(poly('stk', *tube(P, .0022 * np.sin(np.pi * q) ** .7 + 1e-4, 8), 'stink')); s.st[-1].visible_shadow = False
        k = ease((t - .3) / 1.0); p = V(-1.0 + .5 * (1 - k), .20 - .2 * (1 - k), .93 + .25 * (1 - k) + .01 * math.sin(40 * t) * (1 - k)); s.fl.location = p; s.fl.rotation_euler = (0, 0, 2.2 + .4 * math.sin(3 * t))
@shot
class f03(KDay):
    """the friend opens a wooden icebox full of ice and lays the plate on the shelf"""
    def build(s):
        s.day(); icemat(); schnmat(); s.ib = Icebox(); s.ib.open(105); z = s.ib.sz[1] + .006; g = np.random.default_rng(2); c0 = s.ib.root.location
        for i in range(90): v, f = cube(i % 12); p = (c0[0] + g.uniform(-.26, .26), c0[1] + g.uniform(-.24, .20), z + .016 + .03 * (i // 30) + g.uniform(0, .01)); o = poly('cube', v @ rot(*g.uniform(0, 360, 3)).T + V(*p), f, 'ice')
        s.pl = plate_of((0, 0, 0), 3); s.pr = link(D.objects.new('plroot', None))
        for o in s.pl: o.parent = s.pr
        s.z0 = s.ib.sz[0] + .006; area((-1.0, -1.6, 1.9), (0, .15, 1.0), 1.0, 30, (1.0, .9, .78)); area((0, -.35, 1.70), (0, .15, .8), .4, 6, (.85, .92, 1.0))
    def frame(s, t, d):
        s.set(t); u = ease((t - .2) / 1.4); c0 = s.ib.root.location; s.pr.location = (c0[0] + .05 * (1 - u), c0[1] - .05 - .55 * (1 - u), s.z0 + .25 * (1 - u) * (1 - u) + .002); s.pr.rotation_euler = (0, 0, .4 * (1 - u))
        kcam([(0, V(-.55, -1.55, 1.30), V(.0, .12, .95), 34), (d, V(-.42, -1.30, 1.18), V(.0, .12, .85), 36)], t, focus=(0, -.05, .75), fstop=7, shake=.003)
@shot
class f04(KDay):
    """time-lapse: the ice on the shelf shrinks and melts into a spreading puddle, water drips off the shelf edge"""
    def build(s):
        s.day(); icemat(); s.ib = Icebox(); s.ib.open(105); s.z = s.ib.sz[1] + .006; s.g = np.random.default_rng(2).uniform(0, 1, (70, 6)); s.cu = []; s.pd = None; area((-1.0, -1.6, 1.9), (0, .15, 1.0), 1.0, 30, (1.0, .9, .78))
        plain('water', (.80, .90, .95), .05, sc=10, bump=.1, spec=.5, haze=False) if 'water' not in M else None
    def frame(s, t, d):
        s.set(t); [D.objects.remove(o) for o in s.cu]; s.cu = []; c0 = s.ib.root.location; mt = ease(t / (d * .95)); L = []
        for i, q in enumerate(s.g):
            m = max(0, 1 - mt * (.75 + .6 * q[5]))
            if m < .08: continue
            v, f = cube(i % 12); p = V(c0[0] - .26 + .52 * q[0], c0[1] - .24 + .44 * q[1], s.z + .019 * m); L.append((v * m @ rot(q[2] * 20, q[3] * 20, q[4] * 360).T + p, f))   # every cube sits on the shelf and shrinks
        if L: s.cu.append(poly('cubes', *merge(L), 'ice'))
        w = mt; s.cu.append(poly('pud', *box((c0[0], c0[1] - .02, s.z + .0012), (.58 * w ** .4 + .01, .50 * w ** .4 + .01, .0024)), 'water'))
        S0 = sphere(8, 6); dr = []
        for j in range(14):                                                    # drops fall off the front edge of the shelf
            ph = (t * 1.6 + j * .37) % 1; x = c0[0] - .25 + .5 * ((j * .61) % 1); z = s.z - .01 - .55 * ph * ph
            if mt > .15: dr.append((S0[0] * .005 * (1, 1, 1.5) + V(x, c0[1] - .30, z), S0[1]))
        if dr: s.cu.append(poly('drops', *merge(dr), 'water'))
        kcam([(0, V(-.40, -1.05, 1.62), V(.0, .12, 1.18), 38), (d, V(-.30, -.92, 1.55), V(.0, .12, 1.16), 40)], t, focus=(0, .0, 1.20), fstop=6, shake=.002)
# ---------- the coil in the icebox
JMAP = {'s14': ('f08', {'מועכים': ('דוחסת', 0), 'חזק': ('לצינור', 0)}), 's15': ('f09', {'נוזל': ('נוזל', 1)}), 's16': ('f11', {'קירות': ('לקירות', 0), 'מדפים': ('בידוד', 0), 'ודלת': ('בידוד', 0)}), 's18': ('f13', {'זו': ('חיישן', 0)})}
_frel = rel
def rel(name, word, n=0):
    if name in JMAP: nm, m = JMAP[name]; w, k = m.get(word, (word, n)); return _frel(nm, w, k)
    return _frel(name, word, n)
class _AW:
    def frame(s, *a, **k): pass
def port(src, cname, new, base, rep=()):
    """take a shot class from the jar film, swap its desert for our kitchen, register it under a new name"""
    t = open(JD + '/' + src).read(); a = t.index(f'class {cname}('); b = t.find('\n@shot', a); b = len(t) if b < 0 else b; c = t[a:b].replace(f'class {cname}(', f'class {new}({base}, ', 1)
    for x, y in rep: assert x in c, x; c = c.replace(x, y)
    exec(c, globals()); shot(globals()[new])
class KCut(KDay):
    YB = .15 + Icebox.DP / 2 - Icebox.TH - .022
    def box_(s, door=105, ice=True):
        s.day(); metals(); coppermat(); icemat(); schnmat(); s.ib = Icebox(); s.ib.open(door); s.P, _ = coilpath(.42, .50, 6, s.YB, 1.22); s.co = None
        s.pl = plate_of((0, .10, s.ib.sz[0] + .006), 3); area((-1.0, -1.6, 1.9), (0, .15, 1.0), 1.0, 26, (1.0, .9, .78)); area((-.15, -.30, 1.66), (0, .3, 1.3), .25, 5, (.85, .92, 1.0))
    def coil(s, u, fr=0.0):
        if s.co: D.objects.remove(s.co)
        n = max(4, int(len(s.P) * u)); s.co = poly('coil', *tube(s.P[:n], .0105, 16), 'copper', rest=None); s.co.data.attributes.new('fr', 'FLOAT', 'POINT'); settag(s.co, 'fr', np.full(len(s.co.data.vertices), fr)); return s.P[n - 1]
def liquidmat():
    if 'cool' not in M: plain('cool', (.08, .62, .58), .08, (.05, .45, .44), 12, .1, spec=.6, emi=(.10, .80, .72), es=.35, haze=False); gasmat('gasw')
@shot
class f05(KCut):
    """a copper pipe runs itself round and round the back wall, then a bottle pours a strange blue liquid into it"""
    def build(s):
        s.box_(); liquidmat(); v, f = lathe_cut([(0, 0), (.032, 0), (.034, .006), (.034, .13), (.018, .17), (.011, .20), (.012, .215), (0, .215)], None, 40); s.bt = poly('bottle', v, f, 'shelfglass' if 'shelfglass' in M else 'ice'); s.lq = poly('blq', *(lambda v, f: (v * (.92, .92, 1), f))(*lathe_cut([(0, .004), (.030, .004), (.030, .10), (0, .10)], None, 32)), 'cool'); s.lq.parent = s.bt; s.st = None; s.tp = rel('f05', 'נוזל')
    def frame(s, t, d):
        s.set(t); e = s.coil(.08 + .92 * ease((t + .1) / (s.tp - .1))); e0 = s.P[-1]; k = ease((t - s.tp + .1) / .4); m = Matrix.Translation(Vector(e0) + Vector((.05, -.04, .20 + .06 * (1 - k)))) @ Matrix.Rotation(math.radians(-118 * k), 4, 'Y'); s.bt.matrix_world = m; s.bt.hide_render = t < s.tp - .5; s.lq.scale = (1, 1, max(.05, 1 - .8 * ease((t - s.tp - .2) / 1.6)))
        if s.st: D.objects.remove(s.st); s.st = None
        if t > s.tp + .15: a = m @ Vector((0, 0, .215)); q = np.array([tuple(a), tuple(a + (Vector(e0) + Vector((0, 0, .01)) - a) * .5 + Vector((0, 0, -.01))), tuple(Vector(e0) + Vector((0, 0, .01)))]); s.st = poly('pour', *tube(q, .0045, 10), 'cool')
        kcam([(0, V(-.55, -1.10, 1.62), V(-.08, .30, 1.44), 36), (d, V(-.45, -.92, 1.56), V(-.10, .30, 1.42), 38)], t, focus=(-.1, .34, 1.40), fstop=6, shake=.002)
@shot
class f06(KCut):
    """heat leaves the cutlets as orange sparks, flows up into the pipe, and frost spreads over the copper"""
    def build(s):
        s.box_(); s.coil(1.0); s.rn = np.random.default_rng(4).uniform(0, 1, (260, 6)); s.sp = []; s.tw = rel('f06', 'שואב'); ball('spark', (1.0, .30, .02), 2.6); ball('spark2', (1.0, .50, .10), 2.2)
    def frame(s, t, d):
        s.set(t); fr = .55 * ease((t - s.tw - .2) / 1.6); settag(s.co, 'fr', np.full(len(s.co.data.vertices), fr)); [D.objects.remove(o) for o in s.sp]; s.sp = []; S0 = sphere(8, 6); L = [[], []]; c0 = s.ib.root.location
        for a, b, c, e, f, h in s.rn:
            w = (t - s.tw + .3 - 2.2 * a) / (.9 + .4 * b)
            if not 0 < w < 1: continue
            p0 = V(c0[0] - .22 + .44 * c, c0[1] - .18 + .36 * e, s.ib.sz[0] + .03 + .15 * f); q = V(c0[0] - .2 + .4 * c, s.YB - .02, 1.25 + .45 * e); k = w * w * (3 - 2 * w); p = p0 * (1 - k) + q * k; p[0] += .05 * math.sin(6 * w + 9 * h); L[int(h > .5)].append((S0[0] * (.004 + .004 * f) * math.sin(math.pi * w) ** .5 + p, S0[1]))
        for i, q in enumerate(L):
            if q: s.sp.append(poly('sparks', *merge(q), ('spark', 'spark2')[i])); s.sp[-1].visible_shadow = False
        kcam([(0, V(-.70, -1.45, 1.30), V(.0, .25, 1.00), 34), (d, V(-.58, -1.28, 1.36), V(.0, .25, 1.10), 36)], t, focus=(0, .10, 1.0), fstop=7, shake=.002)
@shot
class f07(KCut):
    """the frost fades, and the liquid, now gas, streams out of the open end of the pipe: you'd have to refill it again"""
    def build(s):
        s.box_(); s.coil(1.0, .55); s.tg = rel('f07', 'לגז'); liquidmat(); ball('gasb', (.30, .95, .85), 1.6); ball('gasb2', (.55, 1.0, .95), 1.3); s.rn = np.random.default_rng(8).uniform(0, 1, (240, 6)); s.gs = []; e = s.P[-1]
        v, f = lathe_cut([(0, 0), (.032, 0), (.034, .006), (.034, .13), (.018, .17), (.011, .20), (.012, .215), (0, .215)], None, 40); s.bt = poly('bottle', v + V(e[0] + .16, e[1] - .12, s.ib.sz[1] + .006), f, 'shelfglass' if 'shelfglass' in M else 'ice')
    def frame(s, t, d):
        s.set(t); settag(s.co, 'fr', np.full(len(s.co.data.vertices), .55 * (1 - ease((t - s.tg) / 1.0)))); [D.objects.remove(o) for o in s.gs]; s.gs = []; e = np.array(s.P[-1]); dr = np.array(s.P[-1]) - np.array(s.P[-3]); dr = dr / (np.linalg.norm(dr) + 1e-9); S0 = sphere(8, 6); L = [[], []]; on = ease((t - s.tg + .3) / .4)
        for a, b, c, f, h, q in s.rn[: int(240 * on)]:
            w = (t * .55 + a) % 1; p = e + dr * .02 + (dr * .10 + V(0, -.25, .10)) * w + V((b - .5) * .30, (c - .5) * .22, (f - .3) * .30) * w ** 1.3; L[int(h > .6)].append((S0[0] * (.0030 + .0035 * q) * (1 - .6 * w) + p, S0[1]))
        for i, q in enumerate(L):
            if q: s.gs.append(poly('gas', *merge(q), ('gasb', 'gasb2')[i])); s.gs[-1].visible_shadow = False
        kcam([(0, V(-.62, -.85, 1.48), V(-.16, .30, 1.30), 38), (d, V(-.52, -.72, 1.44), V(-.14, .30, 1.30), 40)], t, focus=(-.22, .30, 1.28), fstop=5.6, shake=.002)
@shot
class f08(KCut):
    """a pump drops into the bottom of the box; its piston squeezes the gas until it glows hot, and pushes it up the pipe"""
    def build(s):
        s.box_(); s.coil(1.0); s.pz = s.ib.iz + .004; s.p = Pump((0, .12, s.pz), .55, False, 7, 160); s.T1, s.T2 = rel('f08', 'דוחסת'), rel('f08', 'לצינור'); e = s.P[0]; P, _ = rpath([(.0, .12 + .06, s.pz + .30), (.0, s.YB, s.pz + .34), (.0, s.YB, e[2] - .10), (e[0], s.YB, e[2] - .10), tuple(e)], .05); s.up = poly('uppipe', *tube(P, .0105, 16), 'copper'); s.up.data.attributes.new('fr', 'FLOAT', 'POINT'); area((-.6, -.9, .7), (0, .12, .3), .4, 9, (1.0, .82, .62)); area((.05, -.35, .55), (0, .12, .3), .15, 1.4, (1, .95, .9))
    def frame(s, t, d):
        s.set(t); u = ease((t + .1) / .5); s.p.root.location = (0, .12, s.pz + .45 * (1 - u) + .004 * math.exp(-9 * max(0, t - .4)) * math.sin(50 * max(0, t - .4))); s.up.hide_render = t < .35
        k = [(0, 2.1), (.6, 3.1), (s.T1 - .05, 3.35), (s.T1 + .42, 5.72), (s.T2 - .02, 5.80), (s.T2 + .20, 6.24), (d + .1, 6.26)]; ph = float(K([(a, V(b, 0, 0)) for a, b in k], t)[0][0]); s.p.set(ph, t, None, 0.0)
        kcam([(0, V(-.38, -.78, .62), V(.0, .12, .36), 36), (s.T1, V(-.26, -.62, .50), V(.0, .12, .33), 38), (d, V(-.14, -.50, .42), V(.0, .12, .32), 40)], t, focus=(0, .02, .33), fstop=6, shake=.002)
class Studio(Shot):
    """a dark soft backdrop for macro rides: nothing but the subject and its own light"""
    haze = {}; expo = -.2
    def camp(s, *a, **k):
        HAZE.clear(); sky(hdr='kloofendal_48d_partly_cloudy_puresky_2k', topk=.3, light=.10, view=.02, sun_az=60); woodmats(False); s.aw = _AW(); plain('stud', (.035, .040, .045), .8, (.02, .025, .03), 3, .1, haze=False); poly('backd', *box((1.8, 1.4, 1.0), (9, .05, 5)), 'stud'); poly('floord', *box((1.8, 0, -.03), (9, 4, .05)), 'stud')
        area((1.5, -2.2, 2.0), (1.5, 0, .6), 2.0, 22, (1.0, .9, .8)); area((1.5, 1.0, 1.8), (1.5, 0, .6), 1.5, 9, (.6, .75, 1.0))
port('scenes_c.py', 's15', 'f09', 'Studio', [("; log((X, .02, -.05), (X, .02, s.Z - R - w + .004), .024, int(X * 9), 'pole', 16, .01)", "")])
port('scenes_c.py', 's16', 'f11', 'KDay', [("s.tent = (2.9, 2.4, 0); s.camp(jar=False, av=[(0, .1, .7)])", "s.day()"), ("(d, V(-.62, -2.55, 1.28), V(.05, .15, .94), 37)", "(d - .9, V(-.62, -2.55, 1.28), V(.05, .15, .94), 37), (d, V(-.30, -.55, 1.10), V(.36, -.18, 1.05), 40)")])
class Thermo:
    def thermo(s):
        """a thermostat knob on the fridge foot, its pointer clicks to the cold mark and the pump stops"""
        s.ts = rel('f13', 'שמכבה'); v, f = lathe_cut([(0, 0), (.032, 0), (.034, .004), (.034, .018), (.028, .024), (0, .024)], None, 40); y = .15 - s.f.DP / 2 - .006; s.kn = poly('knob', v[:, [0, 2, 1]] * (1, -1, 1), f, 'chrome' if 'chrome' in M else 'steel'); s.kn.location = (-.20, y, .19); emit('kmark', (1.0, .25, .05), 4); s.km = poly('kptr', *box((0, -.025, .018), (.004, .002, .014)), 'kmark'); s.km.parent = s.kn
        plain('dialp', (.85, .86, .88), .5, haze=False); poly('dialplate', *(lambda v, f: (v[:, [0, 2, 1]] * (1, -1, 1) + V(-.20, y + .004, .19), f))(*lathe_cut([(0, 0), (.050, 0), (.050, .003), (0, .003)], None, 40)), 'dialp'); [poly('tick', *box((-.20 + .043 * math.sin(math.radians(a)), y - .0005, .19 + .043 * math.cos(math.radians(a))), (.003, .002, .008)), 'kmark' if a > 50 else 'rubber') for a in range(-120, 121, 30)]
    def on(s, t): return 1 - ease((t - s.ts - .10) / .25)
    def ph(s, t): return 2 * math.pi * 2.3 * (t if t < s.ts + .1 else s.ts + .1 + (1 - math.exp(-3 * (t - s.ts - .1))) / 3)
    def dial(s, t): k = ease((t - s.ts + .05) / .12); s.kn.rotation_euler = (0, math.radians(-60 + 140 * k), 0)
port('scenes_c.py', 's18', 'f13', 'Thermo, KDay', [("s.g = area((-.9, -1.5, 1.2), (0, -.1, .9), .5, 1.6, (.50, .66, 1.0))", "s.g = area((-.9, -1.5, 1.2), (0, -.1, .9), .5, 1.6, (.50, .66, 1.0)); s.thermo(); s.aw = _AW()"), ("[D.objects.remove(o) for o in s.rg]; s.rg = []", "[D.objects.remove(o) for o in s.rg]; s.rg = []; s.dial(t)"), ("s.p.set(-t * 2 * math.pi * 2.3, t)", "s.p.set(-s.ph(t), t)"), ("k = math.sin(math.pi * w) ** .8;", "k = math.sin(math.pi * w) ** .8 * s.on(t);"), ("j = .0009 * math.sin(2 * math.pi * 14 * t);", "j = .0009 * math.sin(2 * math.pi * 14 * t) * s.on(t);"), ("kcam([(0, V(-.85, -2.45, 1.22), V(.0, .1, .92), 36), (T1 - .15, V(-.66, -2.10, .92), V(.0, .1, .70), 36), (T1 + .60, V(-.14, -.78, .300), V(.02, .0, .188), 40), (d, V(-.05, -.66, .275), V(.02, .0, .186), 41)], t, focus=(.02, -.1, .19) if t > T1 + .1 else (0, -.2, .9), fstop=7, shake=.003)", "kcam([(0, V(-.34, -.92, .36), V(-.09, .0, .19), 38), (d, V(-.24, -.76, .31), V(-.10, .0, .19), 40)], t, focus=(-.12, -.12, .19), fstop=7, shake=.002)")])
@shot
class f10(KCut):
    """the door is shut, but the sun and the warm kitchen keep pushing heat through the wooden walls: orange sparks creep in"""
    def build(s):
        s.box_(0); s.coil(1.0, .5); s.rn = np.random.default_rng(9).uniform(0, 1, (420, 6)); s.sp = []; ball('spark', (1.0, .30, .02), 2.6); ball('spark2', (1.0, .50, .10), 2.2)
    def frame(s, t, d):
        s.set(t); [D.objects.remove(o) for o in s.sp]; s.sp = []; S0 = sphere(8, 6); L = [[], []]; c0 = np.array(s.ib.root.location)
        for a, b, c, e, f, h in s.rn:
            w = (t * .45 + a) % 1; side = int(b * 3); z = .25 + 1.45 * c
            if side == 0: p0, q = np.array([-1.10 - .3 * e, -.2 - .3 * f, z]), np.array([-.38, c0[1] - .25 + .5 * e, z])
            elif side == 1: p0, q = np.array([1.0 + .3 * e, -.25 - .3 * f, z]), np.array([.38, c0[1] - .25 + .5 * e, z])
            else: p0, q = np.array([-.3 + .6 * e, -1.2 - .3 * f, z]), np.array([-.3 + .6 * e, c0[1] - .36, z])
            k = w * w * (3 - 2 * w); p = p0 * (1 - k) + q * k; p[2] += .04 * math.sin(7 * w + 9 * h); fd = min(1, (1 - w) * 6) * min(1, w * 5); L[int(h > .5)].append((S0[0] * (.004 + .004 * f) * fd + p, S0[1]))
        for i, q in enumerate(L):
            if q: s.sp.append(poly('sparks', *merge(q), ('spark', 'spark2')[i])); s.sp[-1].visible_shadow = False
        kcam([(0, V(-1.10, -2.35, 1.35), V(.0, .10, .95), 34), (d, V(-.90, -2.10, 1.30), V(.0, .10, .95), 36)], t, focus=(0, -.2, .95), fstop=8, shake=.003)
@shot
class f12(KDay):
    """the electricity meter on the wall: its disc spins faster and faster and the numbers roll"""
    def build(s):
        s.day(); metals(); icemat(); x, y, z = -.40, .515, 1.50; s.mc = (x, y, z); plain('meterb', (.55, .57, .58), .55, (.45, .47, .48), 30, .3, haze=False); plain('alu', (.75, .76, .78), .32, (.6, .6, .62), 80, .2, metal=1.0, haze=False); emit('red', (1.0, .1, .05), 2.0); plain('drum', (.03, .03, .03), .6, haze=False); plain('digit', (.92, .92, .9), .5, haze=False)
        poly('meterbox', *box((x, y - .02, z), (.22, .05, .34), None, .012), 'meterb'); v, f = lathe_cut([(0, 0), (.095, 0), (.095, .07), (.08, .085), (0, .09)], None, 48); fridgemats(); poly('dome', v[:, [0, 2, 1]] * (1, -1, 1) + V(x, y - .045, z + .02), f, 'shelfglass'); poly('face', *box((x, y - .046, z + .02), (.17, .004, .17)), 'digit')
        s.dk = poly('disc', *(lambda v, f: (v, f))(*lathe_cut([(0, 0), (.075, 0), (.075, .003), (0, .003)], None, 48)), 'alu'); s.dk.location = (x, y - .085, z - .02); poly('dmark', *box((.06, 0, .0035), (.02, .006, .001)), 'red').parent = s.dk
        s.dr = []
        for i in range(5):
            v, f = lathe_cut([(0, -.006), (.011, -.006), (.011, .006), (0, .006)], None, 20); o = poly(f'drum{i}', v[:, [2, 1, 0]], f, 'drum'); o.location = (x - .045 + .022 * i, y - .085, z + .065); s.dr.append(o)
            for k in range(10): a = k * 2 * math.pi / 10; q = poly('dg', *box((0, -.0112 * math.cos(a), .0112 * math.sin(a)), (.008, .001, .002)), 'digit'); q.rotation_euler = (a, 0, 0); q.parent = o
        area((x - .6, y - 1.2, z + .5), (x, y, z), .5, 14, (1.0, .9, .8))
    def frame(s, t, d):
        s.set(t); sp = 1 + 12 * ease(t / (d * .6)); a = 2 * math.pi * (1.5 * t + 6 * max(0, t - .3) ** 2 * ease(t / d)); s.dk.rotation_euler = (0, 0, a)
        for i, o in enumerate(s.dr): o.rotation_euler = (a / (10 ** (4 - i)) * 6 if i < 4 else a * 1.2, 0, 0)
        x, y, z = s.mc; kcam([(0, V(x - .10, y - .62, z + .16), V(x, y, z + .02), 40), (d, V(x - .05, y - .46, z + .10), V(x, y, z + .03), 44)], t, focus=(x, y - .09, z + .02), fstop=5, shake=.002)
def eat(s, g, m, top, keys=(0, .55, .95, 1.45, 2.2)):
    """the right hand brings a cutlet to the mouth, bites, chews"""
    w = g.w; fw = g.d((0, -1, 0)); lf = g.d((1, 0, 0)); s.sc = biter('bite'); hm = lambda k: m + g.d((-.135 - .02 * k, -.02, -.125 - .02 * k)); fd = (UP * .9 + fw * .2).normalized(); pd = (fw * .9 - lf * .2).normalized(); el = w((-.21, -.05, top)); g.arm('r', [(keys[i], hm(k), fd, pd, el) for i, k in enumerate((1, 0, .5, 0, 1))]); g.grip('r', 70, 40)
    g.hold('r', [s.sc], keys[1], 0.0, (.06, .02)); C_ = FACE(hface.SMILE); g.face([(0, FACE(dict(jawOpen=.35))), (.50, FACE(dict(jawOpen=.55, mouthFunnel=.2))), (.70, FACE(dict(jawOpen=.0))), (.95, FACE(dict(jawOpen=.25))), (1.2, C_), (1.5, FACE(dict(jawOpen=.2), hface.SMILE)), (1.8, C_)])
class KFr(KDay):
    def fr(s, door=0):
        s.day(); s.f = Fridge((0, .15, 0)); s.f.light(1 if door > 5 else 0); s.f.open(door); schnmat(); icemat(); s.pl = plate_of((-.05, .12, s.f.sz[0] + .010), 4)
        g = s.g = kid((-.62, -.48, 0), -18); look.S.frame_set(1); bpy.context.view_layer.update(); T = [i / 6 for i in range(30)]; g.pose([(q, dict(spine_02=(2 + 2 * math.sin(2.3 * q), 0, 0), head=(4 + 3 * math.sin(3.1 * q), 6 * math.sin(1.3 * q), 0)), (0, 0, .006 * math.sin(4 * q))) for q in T])
        look.S.frame_set(1); bpy.context.view_layer.update(); m = Vector([float(x) for x in g.pt('head')]) + g.d((0, -.10, .035)); eat(s, g, m, 1.18)
        g.arm('l', [(0, g.w((.19, .02, .66)), DN, -g.d((1, 0, 0)), g.w((.18, .05, .90)))])            # relaxed arm hanging at the side
        area((-1.2, -2.2, 1.8), (-.3, -.3, 1.0), 1.0, 24, (1.0, .9, .78))
@shot
class f14(KFr):
    """the friend eats a cold cutlet, grinning, by the open fridge"""
    def build(s): s.fr(95)
    def frame(s, t, d): s.set(t); kcam([(0, V(-.95, -1.95, 1.42), V(-.30, -.10, 1.22), 34), (d, V(-.80, -1.62, 1.40), V(-.36, -.20, 1.30), 37)], t, focus=(-.6, -.5, 1.35), fstop=5.6, shake=.003)
@shot
class f15(KFr):
    """we pull back: the kitchen, the fridge, the happy friend. you invented the fridge"""
    def build(s): s.fr(0)
    def frame(s, t, d): s.set(t); kcam([(0, V(-.75, -1.55, 1.38), V(-.25, -.10, 1.15), 34), (d, V(-.40, -3.05, 1.45), V(-.15, .0, 1.05), 30)], t, focus=(-.4, -.4, 1.1), fstop=9, shake=.003)
# ---------- v2 (29.12): the camera goes inside what the narration talks about ----------
@shot
class f07(Studio):
    """inside the pipe, cut open: the cold blue liquid starts to bubble as the heat comes in, bubbles swell and burst into gas,
    the level falls until the pipe is empty and only gas streams along it"""
    def build(s):
        s.camp(); metals(); coppermat(); liquidmat(); ball('gasb', (.30, .95, .85), 1.6); ball('gasb2', (.55, 1.0, .95), 1.3); ball('bub', (.55, 1.0, .95), .9); ball('spark', (1.0, .30, .02), 2.6)
        s.Z = .62; s.R = .086; s.tb, s.tg, s.te = rel('f07', 'לבעבע'), rel('f07', 'לגז'), rel('f07', 'נגמר')
        v, f = lathe_cut([(s.R, -.60), (s.R + .013, -.60), (s.R + .013, .60), (s.R, .60)], (math.radians(-125), math.radians(-30)), 160); poly('pipecut', v[:, [2, 1, 0]] + V(0, 0, s.Z), f, 'copper', smooth=True)
        for e_ in (math.radians(-150), math.radians(-12)): pass
        s.g = np.random.default_rng(11).uniform(0, 1, (520, 8)); s.dy = []; s.lq = None; area((-.6, -.9, 1.3), (0, 0, .6), .8, 14, (1.0, .9, .8)); area((.8, -.6, .9), (0, 0, .6), .5, 5, (.7, .85, 1.0))
    def lev(s, t): return 1 - ease((t - s.tb - .2) / (s.te + .4 - s.tb))                       # how full the pipe still is
    def frame(s, t, d):
        s.set(t); [D.objects.remove(o) for o in s.dy]; s.dy = []; R = s.R - .001; k = max(.03, .92 * s.lev(t))
        if s.lq: D.objects.remove(s.lq)
        zt = -R + 2 * R * k; aa = math.asin(max(-.999, min(.999, zt / R))); A = np.linspace(math.pi - aa, 2 * math.pi + aa, 48); C = np.c_[R * np.cos(A), R * np.sin(A)]   # the liquid: the round bottom of the pipe up to its flat level
        X = np.linspace(-.58, .58, 2); v = np.array([(x, c[0], c[1]) for x in X for c in C]); n_ = len(C); f = [(i, i + 1, n_ + i + 1, n_ + i) for i in range(n_ - 1)] + [(n_ - 1, 0, n_, 2 * n_ - 1), tuple(range(n_))[::-1], tuple(range(n_, 2 * n_))]
        s.lq = poly('liq', v + V(0, 0, s.Z), f, 'cool', smooth=False)
        S0 = sphere(10, 7); L = [[], [], [], []]; on = ease((t - s.tb + .15) / .5)
        for q in s.g[: int(len(s.g) * on)]:
            x = -.52 + 1.04 * q[0]; ph = (t * (.9 + .8 * q[1]) + q[2]) % 1; zb = -R + .01 + (zt + R - .02) * ph                                     # a bubble rises from the bottom and swells
            if ph < .9 and zt > -R + .02: L[2].append((S0[0] * (.003 + .012 * ph * q[3]) + V(x + .02 * math.sin(9 * ph + 7 * q[4]), (q[5] - .5) * R * 1.2, zb + s.Z), S0[1])); continue
            w = (ph - .9) / .1 if zt > -R + .02 else ph; gz = zt + (R - zt) * .6 * w; gx = x + .35 * w + .25 * ((t - s.tg) if t > s.tg else 0) % 1.7                              # burst: gas goes up and streams along the pipe
            if gx > .58: continue
            L[int(q[6] > .6)].append((S0[0] * (.005 + .006 * q[7]) * (1 - .4 * w) + V(gx, (q[5] - .5) * R * 1.3, gz + s.Z), S0[1]))
        for i, (q, mt) in enumerate(zip(L, ('gasb', 'gasb2', 'bub', 'spark'))):
            if q: s.dy.append(poly('g', *merge(q), mt)); s.dy[-1].visible_shadow = False
        kcam([(0, V(-.62, -.80, .98), V(.0, .0, .60), 38), (d, V(-.40, -.62, .86), V(.05, .0, .60), 42)], t, focus=(.0, -.05, .60), fstop=6, shake=.0015)
@shot
class f11(Studio):
    """a cut through the box's wall: wood outside, zinc inside, the cold pipe in the gap. a spray nozzle comes in and yellow foam pours in,
    swells and fills the gap from the bottom up; heat coming at the wood now stops in the foam"""
    def build(s):
        s.camp(); metals(); coppermat(); fridgemats(); scan('oak', 'wood_table_001', .9, 'rest', tint=(3.1, 2.35, 1.6), sat=.75, bump=.5, dist=.002, haze=False) if 'oak' not in M else None; plain('zinc', (.50, .51, .52), .58, (.40, .41, .42), 18, .12, .0006, metal=.7, haze=False, dirt=(.30, .28, .25), dk=.35, dsc=5) if 'zinc' not in M else None; ball('spark', (1.0, .30, .02), 2.6); ball('spark2', (1.0, .50, .10), 2.2)
        s.ts, s.tb = rel('f11', 'משפריץ'), rel('f11', 'בידוד'); s.x0, s.x1, s.z0, s.z1 = -.45, .45, .20, 1.05
        poly('woodw', *box((0, .08, (s.z0 + s.z1) / 2), (s.x1 - s.x0, .025, s.z1 - s.z0)), 'oak'); poly('zincw', *box((.225, -.04, (s.z0 + s.z1) / 2), (.45, .004, s.z1 - s.z0)), 'zinc')
        poly('botw', *box((0, .02, s.z0 - .012), (s.x1 - s.x0, .145, .024)), 'oak'); P = [(-.40, .02, .30 + .12 * i) for i in range(7)]; Q = []
        for i in range(6): a, b = P[i], P[i + 1]; Q += [(a[0] if i % 2 == 0 else .40, .02, a[2]), (.40 if i % 2 == 0 else -.40, .02, a[2])]
        s.co = poly('coil', *tube(np.array(Q), .0105, 14), 'copper'); s.can = poly('can', *(lambda v, f: (v * (1, 1, 1), f))(*lathe_cut([(0, 0), (.032, 0), (.034, .01), (.034, .20), (.020, .24), (.006, .26), (.006, .40), (0, .40)], None, 40)), 'steel' if 'steel' in M else 'chrome')
        s.g = np.random.default_rng(5).uniform(0, 1, (300, 6)); s.dy = []; s.fm = None; area((-1.2, -1.2, 1.6), (-.1, 0, .6), 1.0, 22, (1.0, .9, .8)); area((.9, -1.0, 1.0), (0, 0, .6), .6, 6, (.7, .85, 1.0))
    def fill(s, t): return ease((t - s.ts - .15) / (s.tb - s.ts + .2))
    def frame(s, t, d):
        s.set(t); [D.objects.remove(o) for o in s.dy]; s.dy = []; k = s.fill(t); zt = s.z0 + (s.z1 - s.z0) * k
        nz = ease((t - s.ts + .45) / .4) * (1 - ease((t - s.tb - .2) / .4)); s.can.matrix_world = Matrix.Translation(Vector((-.22, .02, s.z1 + .02 + .30 * (1 - nz)))) @ Matrix.Rotation(math.pi, 4, 'X'); s.can.hide_render = nz < .02
        if s.fm: D.objects.remove(s.fm); s.fm = None
        if k > .005:
            nx, nzz = 46, 30; X = np.linspace(s.x0 + .004, s.x1 - .004, nx); Z = np.linspace(s.z0, zt, nzz); L = []
            for yy, sg in ((.066, 1), (-.036, -1)):                                                  # foam: the gap from wood to zinc, its top a lumpy rising crown
                XX, ZZ = np.meshgrid(X, Z, indexing='ij'); top = ZZ >= zt - 1e-6; bump = .018 * fb3(np.stack([XX * 7, ZZ * 0 + t * .8, ZZ * 0 + sg], -1).reshape(-1, 3), 3).reshape(XX.shape)
                ZZ = np.where(top, ZZ + .012 + bump, ZZ); L.append((np.stack([XX, XX * 0 + yy, ZZ], -1).reshape(-1, 3), grid(nzz, nx)[:, ::sg]))
            XX = np.linspace(s.x0 + .004, s.x1 - .004, nx); YY = np.linspace(-.036, .066, 8); A, Bq = np.meshgrid(XX, YY, indexing='ij'); ztop = zt + .012 + .018 * fb3(np.stack([A * 7, A * 0 + t * .8, Bq * 12], -1).reshape(-1, 3), 3).reshape(A.shape) + .02 * np.sin(np.pi * (Bq + .036) / .102)
            L.append((np.stack([A, Bq, ztop], -1).reshape(-1, 3), grid(8, nx)[:, ::-1])); s.fm = poly('foam', *merge(L), 'foam')
        if nz > .2 and k < .99: s.dy.append(poly('stream', *tube(np.array([(-.22, .02, s.z1 + .02 + .30 * (1 - nz) - .40), (-.22, .02, (zt + s.z1) / 2), (-.22 + .01 * math.sin(9 * t), .02, zt + .02)]), .009, 10), 'foam'))
        S0 = sphere(8, 6); L = [[], []]; hb = ease((t - s.tb + .5) / .4)
        for a, b, c, e, f, h in s.g[: int(300 * hb)]:
            w = (t * .7 + a) % 1; z = s.z0 + .05 + (s.z1 - s.z0 - .1) * c; y = .55 - .45 * w; fd = min(1, (1 - w) * 5) * min(1, w * 5)            # heat comes at the wood and dies in the foam
            if y < .07: continue
            L[int(h > .5)].append((S0[0] * (.004 + .004 * f) * fd + V(-.4 + .8 * b, y, z), S0[1]))
        for i, q in enumerate(L):
            if q: s.dy.append(poly('sparks', *merge(q), ('spark', 'spark2')[i])); s.dy[-1].visible_shadow = False
        kcam([(0, V(-.95, -.95, 1.05), V(-.12, .02, .74), 34), (d, V(-.80, -.80, .95), V(-.12, .02, .70), 36)], t, focus=(-.15, .0, .6), fstop=7, shake=.0015)
