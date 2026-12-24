# the street: real asphalt with a hole in it, the shaft under it, and the approved Israeli block, trees and cars behind
import bpy, math, os, random, numpy as np
from mathutils import Vector, Matrix, Euler
import lib as L, cast
A = os.path.join(L.HERE, 'assets'); T = os.path.join(L.HERE, 'tex'); D = bpy.data
_K = None
def kit():
    """the approved street kit (film2 kit.py) running on our helpers"""
    global _K
    ns = dict(bpy=bpy, math=math, os=os, random=random, Vector=Vector, S=L.S, MD=L.HERE, __file__=os.path.join(L.HERE, 'kit.py'))
    def pm(name, col, rough=.6, bumps=None, spec=None, **k):
        m = D.materials.get(name)
        if m: return m
        m, n = L.new(name); o = n.obj(); a = n.noise(o, 3.2, 6, .62); b = n.noise(o, 45, 5, .6); c = n.mix(n.ramp(a, .32, .72), tuple(x * .72 for x in col), tuple(min(1, x * 1.08) for x in col)); c = n.mix(n.m('MULTIPLY', n.ramp(b, .55, .75), .35), c, tuple(x * .55 for x in col))
        q = dict(col=c, rough=rough, spec=.5 if spec is None else spec)
        if bumps: q['n'] = n.bump(n.noise(o, bumps[0][1], 5, .6), min(.6, bumps[0][2]), .006)
        L.bsdf(n, **q); return m
    def put(o, m): o.data.materials.append(m); return o
    ns.update(pm=pm, put=put, box=lambda n, l, s, m, b=0.0, rot=(0, 0, 0): L.box(n, l, s, m, b, rot), cyl=lambda l, r, h, m, rot=(0, 0, 0), seg=32: L.cyl(l, r, h, m, rot, seg), sph=lambda l, r, m, seg=16: L.ball(l, r, m, seg), tor=lambda l, R, r, m, rot=(0, 0, 0), seg=48, rs=10: L.torus(l, R, r, m, rot, seg, rs),
              MET=lambda n, c, r=.3, metal=1.0: L.simple(n, c, r, metal), emat=lambda n, c, e, rough=.5: L.simple(n, c, rough, es=e), lerp=L.mixv)
    src = open(os.path.join(L.HERE, 'kit.py')).read(); exec(compile(src, 'kit', 'exec'), ns); ns['LIBA'] = A; _K = ns
    def glass():
        m = D.materials.get('winG')
        if m: return m
        m, n = L.new('winG'); o = n.obj(); L.bsdf(n, col=n.mix(n.ramp(n.noise(o, 1.4, 3), .35, .65), (.006, .010, .014), (.045, .050, .052)), rough=.06, spec=.9, coat=.6); return m
    ns['WIN'] = glass; return ns
def asphalt(name='asphalt', dark=.62):
    m, n = L.new(name); o = n.obj(); sc = 1 / 2.3; v = n('ShaderNodeMapping', i={'Vector': o, 'Scale': (sc, sc, sc), 'Location': (.37, .16, 0), 'Rotation': (0, 0, 1.62)}).outputs[0]; P = lambda k: f'{T}/asphalt_02_{k}.jpg'
    c = n.img(P('diff'), v); h = n.img(P('disp'), v, True); c = n('ShaderNodeHueSaturation', i={'Color': c, 'Saturation': .35, 'Value': dark}).outputs[0]; big = n.noise(o, .55, 5, .6); mid = n.noise(o, 3.1, 6, .65); fine = n.noise(o, 260, 3)
    c = n.mix(n.ramp(big, .36, .66), c, (1.22, 1.14, 1.04), 'MULTIPLY'); c = n.mix(n.m('MULTIPLY', n.ramp(mid, .58, .74), .42), c, (.42, .40, .39), 'MULTIPLY')                    # sun-bleached against stained
    pa = n.attr('patch'); pc = n.mix(n.ramp(n.noise(o, 320, 3, .7), .38, .66), (.013, .013, .014), (.062, .060, .057)); pc = n.mix(n.m('MULTIPLY', n.ramp(mid, .45, .70), .55), pc, (.085, .078, .068)); c = n.mix(n.ramp(n.m('ADD', pa, n.m('MULTIPLY', n.m('SUBTRACT', n.noise(o, 26, 4, .7), .5), .35)), .45, .55), c, pc)                    # newer, blacker asphalt round the frame
    se = n.attr('seam'); sm = n.ramp(n.m('ADD', se, n.m('MULTIPLY', n.m('SUBTRACT', n.noise(o, 18, 4, .7), .5), .9)), .42, .60); c = n.mix(sm, c, (.0075, .0072, .0070))                                                                # poured bitumen joint
    du = n.m('MULTIPLY', n.ramp(n.noise(o, 7, 6, .7), .50, .70), .42); c = n.mix(du, c, (.20, .165, .125))                                                                              # dust
    rough = n.mix(sm, (.88,) * 3, (.42,) * 3); nm = n('ShaderNodeNormalMap', i={'Color': n.img(P('nor_gl'), v, True), 'Strength': 1.1}).outputs[0]
    b = L.bsdf(n, col=c, rough=rough, spec=.35, n=n.bump(n.m('ADD', h, n.m('MULTIPLY', fine, .5)), .55, .004, nm)); return m
def ground(kind='round', x0=-16, x1=16, y0=-9, y1=6.45, patch=(.86, .70)):
    """near field: a fine undulating mesh that dips to the frame; far field: plain sheets with the same material"""
    m = asphalt(); q = cast.OUT + .002; st = .016; W = 2.4; g = np.concatenate([np.arange(-W, -q, st)[: int((W - q) / st)], np.linspace(-q, q, 56), np.arange(q + st, W + st, st)]); g = np.unique(np.round(g, 5)); X, Y = np.meshgrid(g, g); n = len(g); rr = np.random.default_rng(5)
    def smooth(cell):
        k = int(2 * W / cell) + 4; a = rr.random((k, k)); u, v = (X + W) / cell, (Y + W) / cell; i, j = u.astype(int), v.astype(int); f, e = u - i, v - j; f, e = f * f * (3 - 2 * f), e * e * (3 - 2 * e); return (a[j, i] * (1 - f) + a[j, i + 1] * f) * (1 - e) + (a[j + 1, i] * (1 - f) + a[j + 1, i + 1] * f) * e - .5
    m_ = np.maximum(abs(X), abs(Y)); edge = np.clip((m_ - q) / .16, 0, 1); fade = np.clip((W - m_) / .5, 0, 1); Z = (.012 * smooth(.55) + .0045 * smooth(.10) + .0022 * smooth(.035)) * fade * (.25 + .75 * edge) - .0045 * (1 - edge) ** 2; inside = (abs(X) < q - 1e-4) & (abs(Y) < q - 1e-4)
    px, py = patch; sd = np.maximum(abs(X + .06) - px, abs(Y - .03) - py) + .05 * smooth(.3); Z += .006 * np.clip(-sd / .03, 0, 1) * edge
    V = np.stack([X, Y, Z], -1).reshape(-1, 3); F = L.grid_faces(n, n); keep = ~inside.reshape(-1)[F].any(1) ; cx = X.reshape(-1)[F].mean(1); cy = Y.reshape(-1)[F].mean(1); keep = ~((abs(cx) < q - 1e-4) & (abs(cy) < q - 1e-4)); F = F[keep]
    seam = np.exp(-((m_ - q - .008) / .016) ** 2) + .85 * np.exp(-(sd / .011) ** 2); L.mesh('road', V, F, m, {'patch': np.clip(.5 - sd / .02, 0, 1), 'seam': seam})
    w = W - .01
    for a, b, c, d in ((x0, x1, w, y1), (x0, x1, y0, -w), (x0, -w, -w, w), (w, x1, -w, w)): L.mesh('far', [(a, c, 0), (b, c, 0), (b, d, 0), (a, d, 0)], [(0, 1, 2, 3)], m, {'patch': [0] * 4, 'seam': [0] * 4})
    return m
def shaft(kind='round'):
    """precast concrete rings going down, damp and stained, with rungs; so the open hole is a place and not a black disc"""
    m, n = L.new('shaft'); o = n.obj(); a = n.noise(o, 9, 6, .65); z = n('ShaderNodeSeparateXYZ', i={'Vector': o}).outputs[2]; c = n.mix(n.ramp(a, .35, .68), (.085, .078, .068), (.27, .25, .22)); st = n.noise(n('ShaderNodeMapping', i={'Vector': o, 'Scale': (14, 14, .8)}).outputs[0], 1.0, 5, .6); c = n.mix(n.m('MULTIPLY', n.ramp(st, .50, .68), .75), c, (.045, .034, .022)); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(o, 5, 5), .55, .7), .5), c, (.05, .062, .030))
    L.bsdf(n, col=c, rough=n.ramp(st, .45, .65, .85, .38), n=n.bump(n.noise(o, 120, 6, .7), .6, .004)); r = cast.RCLEAR + .03; prof = []; z0 = -.36
    for k in range(5): prof += [(r, z0 - .5 * k), (r, z0 - .5 * k - .475), (r + .018, z0 - .5 * k - .48), (r + .018, z0 - .5 * k - .495)]
    if kind == 'round': L.revolve('shaft', prof, m, 128)
    else:
        for s, ax in ((-1, 0), (1, 0), (-1, 1), (1, 1)): L.box('wall', (s * (r + .05), 0, -1.6) if ax == 0 else (0, s * (r + .05), -1.6), (.1, 2 * r + .2, 2.5) if ax == 0 else (2 * r + .2, .1, 2.5), m, .004)
    w, n = L.new('water'); o = n.obj(); L.bsdf(n, col=(.010, .009, .006), rough=.05, spec=.6, n=n.bump(n.noise(o, 16, 3), .25, .01)); L.cyl((0, 0, -2.75), .6, .04, w, seg=48)
    ru = L.simple('rung', (.10, .055, .030), .75, .5, .5, 300)
    for k in range(6): z = -.52 - .33 * k; L.tube('rung', [(-.13, r, z), (-.13, r - .10, z - .01), (.13, r - .10, z - .01), (.13, r, z)], .010, ru)
def litter(seed=4, n=520, r=2.3, leaves=9):
    """grit, small stones and a few dry leaves: scale cues close to the lens"""
    rr = random.Random(seed); ico = [(0, 0, 1), (.94, 0, .3), (.29, .9, .3), (-.76, .55, .3), (-.76, -.55, .3), (.29, -.9, .3), (.76, .55, -.4), (-.29, .9, -.4), (-.94, 0, -.4), (-.29, -.9, -.4), (.76, -.55, -.4), (0, 0, -1)]
    F = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5), (0, 5, 1), (1, 6, 2), (2, 7, 3), (3, 8, 4), (4, 9, 5), (5, 10, 1), (6, 7, 2), (7, 8, 3), (8, 9, 4), (9, 10, 5), (10, 6, 1), (11, 7, 6), (11, 8, 7), (11, 9, 8), (11, 10, 9), (11, 6, 10)]; M = []
    while len(M) < n:
        x, y = rr.uniform(-r, r), rr.uniform(-r, r)
        if max(abs(x), abs(y)) < cast.OUT + .01: continue
        s = .0016 + .0055 * rr.random() ** 4; M.append(Matrix.Translation((x, y, s * .4)) @ Matrix.Rotation(rr.uniform(0, 6), 4, (rr.random(), rr.random(), rr.random())) @ Matrix.Diagonal((s, s * rr.uniform(.6, 1), s * rr.uniform(.5, .9), 1)))
    L.scatter('grit', (np.array(ico), np.array(F)), M, L.simple('grit', (.23, .20, .165), .9, grain=.4))
    m, n_ = L.new('leaf'); o = n_.obj(); L.bsdf(n_, col=n_.mix(n_.ramp(n_.noise(o, 60, 4), .35, .65), (.16, .075, .018), (.38, .22, .055)), rough=.7, n=n_.bump(n_.noise(o, 200, 3), .4, .001)); out = []
    for k in range(leaves):
        nu, nv = 12, 7; u = np.linspace(0, 1, nu); v = np.linspace(-1, 1, nv); U, W = np.meshgrid(u, v, indexing='ij'); wd = .30 * np.sin(np.pi * U ** .8) ** .8; Vx = np.stack([U - .5, W * wd, .16 * np.sin(U * 3 + k) * .8 + .22 * abs(W) * wd + .05 * np.sin(7 * U + 3 * W)], -1).reshape(-1, 3) * rr.uniform(.05, .085)
        o = L.mesh('leaf', Vx, L.grid_faces(nu, nv), m); a = rr.uniform(0, 6.28); d = rr.uniform(.62, 2.0); o.location = (d * math.cos(a), d * math.sin(a), .008); o.rotation_euler = (rr.uniform(-.2, .2), rr.uniform(-.2, .2), rr.uniform(0, 6)); out.append(o)
    return out
def leaf_card(): u = np.array([(-.5, 0, 0), (-.15, .26, .04), (.2, .24, .05), (.5, 0, -.03), (.2, -.24, .05), (-.15, -.26, .04)]); return u, np.array([(0, 1, 4, 5), (1, 2, 3, 4)])
def leafmat(name='leafC'):
    m = D.materials.get(name)
    if m: return m
    m, n = L.new(name); r = n('ShaderNodeNewGeometry').outputs['Random Per Island']; c = n.mix(r, (.030, .095, .014), (.105, .215, .030)); c = n.mix(n.ramp(r, .93, .97), c, (.26, .20, .035)); d = n('ShaderNodeBsdfDiffuse', i={'Color': c}); t = n('ShaderNodeBsdfTranslucent', i={'Color': n.mix(.5, c, (.22, .34, .03))}); g = n('ShaderNodeBsdfGlossy', i={'Roughness': .45, 'Color': (.5, .5, .5)}); a = n('ShaderNodeMixShader', i={0: .35}); n.l.new(d.outputs[0], a.inputs[1]); n.l.new(t.outputs[0], a.inputs[2]); b = n('ShaderNodeMixShader', i={0: .06}); n.l.new(a.outputs[0], b.inputs[1]); n.l.new(g.outputs[0], b.inputs[2]); n.l.new(b.outputs[0], n('ShaderNodeOutputMaterial').inputs[0]); return m
def tree(K, x, y, h, seed, per=110):
    """the approved tree, same trunk and same crown shape; every green ball becomes a dark core covered with real leaves"""
    b4 = set(D.objects); K['tree_f'](x, y, h, seed); rr = random.Random(seed); M = []
    for o in [o for o in D.objects if o not in b4 and o.data and o.data.materials and o.data.materials[0].name.startswith('leafF')]:
        c, r = o.location.copy(), o.scale.copy(); o.scale = r * .72
        for _ in range(per):
            d = Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1) + .25)).normalized(); p = c + Vector((d.x * r.x, d.y * r.y, d.z * r.z)) * rr.uniform(.80, 1.22); s_ = rr.uniform(.055, .095); q = (d + Vector((rr.gauss(0, .5), rr.gauss(0, .5), rr.gauss(0, .5)))).to_track_quat('Z', 'X').to_matrix().to_4x4(); M.append(Matrix.Translation(p) @ q @ Matrix.Rotation(rr.uniform(0, 6.3), 4, 'Z') @ Matrix.Scale(s_, 4))
    L.scatter('leaves', leaf_card(), M, leafmat())
def gobo(sun, n=420, d=3.2, seed=7, spread=1.7, gap=.35):
    """leaf shadows from a branch outside the frame: never seen by the camera, only its moving shadow"""
    rr = random.Random(seed); M = []; dr = sun.matrix_world.to_quaternion() @ Vector((0, 0, 1)); q = dr.to_track_quat('Z', 'Y').to_matrix().to_4x4(); cl = [(rr.uniform(-spread, spread), rr.uniform(-spread, spread)) for _ in range(16)]; cl = [c for c in cl if math.hypot(*c) > gap]
    for _ in range(n): c = rr.choice(cl); M.append(Matrix.Translation((c[0] + rr.gauss(0, .16), c[1] + rr.gauss(0, .16), rr.uniform(-.3, .3))) @ Euler((rr.uniform(-.9, .9), rr.uniform(-.9, .9), rr.uniform(0, 6))).to_matrix().to_4x4() @ Matrix.Scale(rr.uniform(.07, .12), 4))
    o = L.scatter('gobo', leaf_card(), M, leafmat()); o.matrix_world = Matrix.Translation(dr * d) @ q; o.visible_camera = o.visible_glossy = o.visible_diffuse = False; return o
class Puff:
    """dust thrown up by a heavy hit: soft camera-facing clouds that spread and thin out"""
    def __init__(s, n=16, seed=1, col=(.50, .44, .35)):
        rr = random.Random(seed); s.o = []; s.r = [(rr.uniform(0, 6.28), rr.uniform(.6, 1.2), rr.uniform(.6, 1.3), rr.uniform(.3, 1)) for _ in range(n)]
        for k in range(n):
            m, q = L.new(f'puff{k}'); o = q('ShaderNodeTexCoord').outputs['Object']; r = q('ShaderNodeVectorMath', operation='LENGTH', i={0: o}).outputs['Value']; w = q.noise(q('ShaderNodeMapping', i={'Vector': o, 'Location': (k * 3.1, 0, k)}).outputs[0], 1.9, 6, .65); a = q.m('MULTIPLY', q.m('MULTIPLY', q.m('MULTIPLY', q.ramp(r, 1.0, .1), q.ramp(w, .38, .72)), q.val('A', 0.0)), q.ramp(q('ShaderNodeSeparateXYZ', i={'Vector': q('ShaderNodeNewGeometry').outputs['Position']}).outputs[2], .002, .075)); t = q('ShaderNodeBsdfTransparent'); d = q('ShaderNodeBsdfDiffuse', i={'Color': (*col, 1)}); x = q('ShaderNodeMixShader', i={0: a}); q.l.new(t.outputs[0], x.inputs[1]); q.l.new(d.outputs[0], x.inputs[2]); q.l.new(x.outputs[0], q('ShaderNodeOutputMaterial').inputs[0])
            p = L.mesh('puff', [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], m); p.visible_shadow = False; s.o.append(p)
    def pose(s, dt, c=(0, 0, 0), R=.36, life=.9, k=1.0):
        cam = L.S.camera.matrix_world.to_quaternion() if L.S.camera else None
        for p, (a, v, z, w) in zip(s.o, s.r):
            u = dt / life
            if not 0 < u < 1: p.location = (0, 0, -60); p.scale = (.001,) * 3; continue            # parked far below, never switched off: toggling hide_render in a running session once dropped the road from 19 frames
            g = 1 - (1 - u) ** 3; d = R + .24 * v * g; p.location = (c[0] + d * math.cos(a), c[1] + d * math.sin(a), c[2] + .02 + .10 * z * g); p.scale = (.05 + .15 * w * g + .04,) * 3; p.rotation_euler = L.S.camera.rotation_euler; p.data.materials[0].node_tree.nodes['A'].outputs[0].default_value = .36 * k * (1 - u) ** 1.6 * min(1, u * 14)
_CAR = None
def face(body):
    """the umbrella car had a blank nose: lamps, grille, intake, plates and mirrors, laid on the real body surface by ray casting"""
    from mathutils.bvhtree import BVHTree
    me = body.data; bv = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); out = []; W = []
    def patch(name, f, mat, sx, off=.006, nu=26, nv=9, bulge=0.0):
        P = []
        for i in range(nu):
            for j in range(nv):
                y, z = f(i / (nu - 1), j / (nv - 1)); h = bv.ray_cast(Vector((sx * 5, y, z)), Vector((-sx, 0, 0))); q = h[0] if h[0] else Vector((sx * 2.0, y, z)); u, v = i / (nu - 1), j / (nv - 1); e = min(1, 6 * min(u, 1 - u, v, 1 - v) + .02); P.append(tuple(q + Vector((sx, 0, 0)) * (off * e + bulge * math.sin(math.pi * u) * math.sin(math.pi * v))))
        o = L.mesh(name, P, L.grid_faces(nu, nv), mat); L.S.collection.objects.unlink(o); out.append(o); return o
    m, n = L.new('lampglass'); o = n.obj(); s = n('ShaderNodeSeparateXYZ', i={'Vector': o}); cells = n.m('ABSOLUTE', n.m('SINE', n.m('MULTIPLY', s.outputs[1], 46.0))); L.bsdf(n, col=n.mix(n.ramp(cells, .25, .8), (.05, .055, .06), (.74, .76, .78)), rough=.08, metal=.6, coat=1.0, coatr=.02, ec=(.9, .95, 1.0), es=n.m('MULTIPLY', n.ramp(cells, .80, .98), .9)); r, n = L.new('lampred'); o = n.obj(); s = n('ShaderNodeSeparateXYZ', i={'Vector': o}); c2 = n.m('ABSOLUTE', n.m('SINE', n.m('MULTIPLY', s.outputs[2], 120.0))); L.bsdf(n, col=n.mix(n.ramp(c2, .2, .8), (.10, .002, .002), (.42, .010, .008)), rough=.10, coat=1.0, coatr=.02)
    g, n = L.new('grillem'); o = n.obj(); s = n('ShaderNodeSeparateXYZ', i={'Vector': o}); b = n.ramp(n.m('SINE', n.m('MULTIPLY', s.outputs[2], 260.0)), .0, .7); L.bsdf(n, col=n.mix(b, (.004, .004, .004), (.10, .10, .105)), rough=.35, coat=.4); ch = L.simple('trimchrome', (.70, .71, .72), .14, 1.0); bk = L.simple('trimblack', (.012, .012, .013), .55, 0, .3, 500); yl = L.simple('plateY', (.80, .56, .015), .4, 0, .1, 600, .08)
    for sy in (-1, 1):
        patch('hsg', lambda u, v: (sy * (.44 + .345 * u), .615 + .045 * u + v * (.115 - .015 * u)), bk, 1, .004); patch('head', lambda u, v: (sy * (.455 + .315 * u), .627 + .045 * u + v * (.092 - .015 * u)), m, 1, .012, bulge=.012); patch('fog', lambda u, v: (sy * (.60 + .16 * u), .335 + v * .075), bk, 1, .008)
        patch('tailb', lambda u, v: (sy * (.36 + .47 * u), .785 + .02 * u + v * .125), bk, -1, .004); patch('tail', lambda u, v: (sy * (.375 + .44 * u), .797 + .02 * u + v * .10), r, -1, .012, bulge=.012)
        for a, sz, mt, z in (((.70, sy * 1.00, 1.00), (.12, .20, .13), None, 0), ((.635, sy * 1.00, 1.00), (.012, .165, .10), ch, 0), ((.72, sy * .90, .95), (.06, .12, .035), bk, 0)):
            o = L.box('mir', a, sz, mt or D.materials.get('carpaint') or bk, .035 if mt is None else .004, seg=4); L.S.collection.objects.unlink(o); out.append(o)
    patch('gr', lambda u, v: (-.40 + .80 * u, .555 + v * .095), g, 1, .007); patch('grc', lambda u, v: (-.42 + .84 * u, .655 + v * .012), ch, 1, .012, nv=4); patch('intk', lambda u, v: (-.52 + 1.04 * u, .27 + v * .10), g, 1, .007); patch('plF', lambda u, v: (-.26 + .52 * u, .425 + v * .105), yl, 1, .022); patch('plR', lambda u, v: (-.26 + .52 * u, .58 + v * .105), yl, -1, .022); patch('dif', lambda u, v: (-.70 + 1.40 * u, .26 + v * .12), bk, -1, .006)
    for sx, z in ((1, .4775), (-1, .6325)):
        c = D.curves.new('pt', 'FONT'); c.body = '12-345-67'; c.size = .105; c.align_x = c.align_y = 'CENTER'; c.extrude = .002; o = D.objects.new('pt', c); L.S.collection.objects.link(o); h = bv.ray_cast(Vector((sx * 5, 0, z)), Vector((-sx, 0, 0)))[0]; o.location = (h.x + sx * .026, 0, z); o.rotation_euler = (math.pi / 2, 0, sx * math.pi / 2); c.materials.append(L.simple('plink', (.01, .01, .012), .5)); bpy.context.view_layer.update(); q = D.objects.new('ptm', D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))); q.matrix_world = o.matrix_world.copy(); D.objects.remove(o); out.append(q)
    return out
def belt(ob):
    """the cabin sat above the doors with a slit you could see through: a painted shoulder closes it all round"""
    from mathutils.bvhtree import BVHTree
    def bv(n): o = next(q for q in ob if q.name.startswith(n)); M_ = o.matrix_basis; return BVHTree.FromPolygons([M_ @ v.co for v in o.data.vertices], [tuple(f.vertices) for f in o.data.polygons])
    B, G = bv('carbody'), bv('greenhouse'); r = []; m = next(q for q in ob if q.name.startswith('carbody')).data.materials[0]          # body paint, so it reads as the shoulder of the door
    for sy in (-1, 1):
        P = []; X = np.linspace(-1.55, .86, 70)
        for x in X:
            hb = [B.ray_cast(Vector((x, sy * 3, z)), Vector((0, -sy, 0)))[0] for z in (.80, .83, .85)]; hb = [q for q in hb if q]; hg = [G.ray_cast(Vector((x, sy * 3, z)), Vector((0, -sy, 0)))[0] for z in (.97, .955, .94, .925)]; hg = [q for q in hg if q]
            P.append((hb[-1].y if hb else np.nan, hb[-1].z if hb else np.nan, hg[-1].y if hg else np.nan, hg[-1].z if hg else np.nan))
        P = np.array(P); ok = ~np.isnan(P).any(1)
        if ok.sum() < 8: continue
        X, P = X[ok], P[ok]; k = np.hanning(9)[1:-1]; k /= k.sum(); P = np.stack([np.convolve(np.pad(P[:, c], 3, 'edge'), k, 'valid') for c in range(4)], -1); V = []
        for u, off in ((0, .012), (0, -.0015), (.25, -.003), (.6, -.003), (.95, -.001), (1, .012)): V += [(x, (a + (c - a) * u) - sy * off, b + (d - b) * u + .012 * (u > .9)) for x, (a, b, c, d) in zip(X, P)]
        o = L.mesh('waist', V, L.grid_faces(6, len(X)), m); L.S.collection.objects.unlink(o); r.append(o)
    return r
def car(x, y, rz=0.0, col=(.02, .09, .26), z=0.0):
    """the sedan of the umbrella video, with a real two-layer paint: metal flakes under a clear coat, road dust low on the doors"""
    global _CAR
    if _CAR is None or _CAR[0] is not L.S or not _CAR[1]:
        with D.libraries.load(os.path.join(A, 'blend', 'realcar.blend'), link=False) as (a, b): b.objects = list(a.objects)
        ob = [o for o in b.objects if o is not None and o.type in ('MESH', 'CURVE') and not o.name.startswith(('plate', 'txt', 'caliper', 'intake', 'grille', 'grbar', 'drl', 'underbody')) and not (o.data.materials and o.data.materials[0].name.startswith(('headlens', 'taillens')) ) and o.name not in ('Sphere.045', 'Sphere.038')]; ob += face(next(o for o in ob if o.name.startswith('carbody'))); zs = [(o.matrix_basis @ Vector(c)).z for o in ob if o.name.startswith('tyre') for c in o.bound_box] or [0.0]; _CAR = (L.S, ob, min(zs))
        for nm, tint in (('carglass', (.42, .47, .45)), ('cartint', (.17, .20, .20))):          # real see-through glass: the seats and the street behind show, the sky reflects
            m = D.materials.get(nm)
            if not m: continue
            m.node_tree.nodes.clear(); n = L.NT(m); o = n.obj(); du = n.m('MULTIPLY', n.ramp(n.noise(o, 3.5, 6, .68), .45, .80), .10)
            t = n('ShaderNodeBsdfTransparent', i={'Color': tint}); g = n('ShaderNodeBsdfGlossy', i={'Color': (.95, .98, 1), 'Roughness': .025}); d = n('ShaderNodeBsdfDiffuse', i={'Color': (.40, .35, .28)})
            mx = n('ShaderNodeMixShader', i={0: n.m('ADD', n('ShaderNodeFresnel', i={'IOR': 1.52}).outputs[0], .035)}); n.l.new(t.outputs[0], mx.inputs[1]); n.l.new(g.outputs[0], mx.inputs[2]); y_ = n('ShaderNodeMixShader', i={0: du}); n.l.new(mx.outputs[0], y_.inputs[1]); n.l.new(d.outputs[0], y_.inputs[2]); n.l.new(y_.outputs[0], n('ShaderNodeOutputMaterial').inputs[0])
        _CAR[1].extend(belt(ob)); rb = L.simple('tyreP', (.0105, .0102, .0098), .86, 0, .7, 90, .5)
        for q in ob:
            for i, mt in enumerate(getattr(q.data, 'materials', []) or []):
                if mt and mt.name.split('.')[0] == 'tyrerub': q.data.materials[i] = rb
    p, n = L.new('paint'); o = n.obj(); fl = n('ShaderNodeTexVoronoi', i={'Vector': o, 'Scale': 900}).outputs['Color']; z_ = n('ShaderNodeSeparateXYZ', i={'Vector': n('ShaderNodeNewGeometry').outputs['Position']}).outputs[2]
    c = n.mix(n.ramp(n('ShaderNodeSeparateXYZ', i={'Vector': fl}).outputs[0], .2, .9), tuple(q * .75 for q in col), tuple(min(1, q * 1.35 + .01) for q in col)); du = n.m('MULTIPLY', n.ramp(n.m('ADD', z_, n.m('MULTIPLY', n.m('SUBTRACT', n.noise(o, 9, 5, .7), .5), .5)), .50, .14), .45); c = n.mix(du, c, (.23, .19, .145))
    L.bsdf(n, col=c, rough=n.mix(du, (.34,) * 3, (.85,) * 3), metal=n.m('MULTIPLY', n.m('SUBTRACT', 1.0, du), .55), coat=n.m('SUBTRACT', 1.0, du), coatr=.05, n=n.bump(n.noise(o, 1.6, 2), .03, .01))
    e = L.empty('car', (x, y, z - _CAR[2])); e.rotation_euler = (0, 0, rz); out = []
    for q in _CAR[1]:
        c = q.copy(); L.S.collection.objects.link(c); c.parent = e; c.matrix_parent_inverse = Matrix(); out.append(c)
        for sl in c.material_slots:
            if sl.material and sl.material.name.startswith('carpaint'): sl.link = 'OBJECT'; sl.material = p
    e['n'] = len(out); return e, out
def block(xs=0.0, y=6.45, cars=((-5.2, .0, (.42, .43, .44)), (.6, .0, (.020, .085, .24)), (6.6, .0, (.30, .022, .018)))):
    """kerb, pavement, houses, trees, lamp (approved in rounds 10-14, untouched) with the new cars parked along the kerb"""
    K = kit(); K['sidewalk'](y, 4.0, 60); L.box('paintC', (0, y - .115, .11), (60, .012, .09), K['pm']('paintR', (.55, .05, .035), .6)); K['facade'](xs - 6, y + 5.2, 22, 5, seed=3); K['facade'](xs + 14, y + 5.2, 18, 5, seed=5); tree(K, xs - 2.5, y + 1.2, 5.5, 2); tree(K, xs + 7, y + 1.2, 5.0, 3); K['pole_sign'](xs + 3.2, y + .6)
    As = K['asset']; As('street_lamp_02', (xs + 5.0, y + .35, 0), 5.2, math.pi); As('metal_trash_can', (xs + 4.1, y + .8, 0), .95); As('fire_hydrant', (xs + 2.3, y + .45, .1), .85); As('painted_wooden_bench', (xs - 2.0, y + 3.4, .1), .9, math.pi); As('shrub_03', (xs - .3, y + 3.2, .1), .9); As('shrub_01', (xs + 6.4, y + 3.2, .1), 1.0)
    W = K['pm']('laneW', (.62, .61, .57), .85, bumps=(('noise', 300, .5, None),)); [L.box('dash', (xs - 12 + i * 3.2, 2.6, .002), (1.6, .12, .004), W) for i in range(8)]
    return [car(xs + a, y - 1.15 + b, 0.0, c) for a, b, c in cars]
def dust(n, box_, seed=2, size=.0009):
    rr = random.Random(seed); m = L.simple('mote', (1, .93, .80), .5, es=.35); o = []; (x0, x1), (y0, y1), (z0, z1) = box_
    t = (np.array([(0, 0, 1), (1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, -1)], float), np.array([(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4)])); M = []
    for _ in range(n): s = size * rr.uniform(.5, 1.5); M.append(Matrix.Translation((rr.uniform(x0, x1), rr.uniform(y0, y1), rr.uniform(z0, z1))) @ Matrix.Diagonal((s, s, s, 1)))
    q = L.scatter('motes', t, M, m); q.visible_shadow = False; return q
def chain(P, link=.034, w=.0042, mat=None, twist=0.0):
    """real links along a polyline, alternating by 90 degrees"""
    m = mat or L.simple('chain', (.20, .195, .185), .42, .95, .4, 500); P = [Vector(p) for p in P]; pitch = link * .72; pts = [P[0]]; left = pitch
    for a, b in zip(P, P[1:]):
        d = (b - a); ln = d.length; u = d.normalized(); t = left
        while t <= ln: pts.append(a + u * t); t += pitch
        left = t - ln
    t = np.linspace(0, 2 * np.pi, 20, endpoint=False); h = np.linspace(0, 2 * np.pi, 7, endpoint=False); X = np.sign(np.cos(t)) * abs(np.cos(t)) ** .7 * link * .30; Z = np.sin(t) * link * .5; tx, tz = np.gradient(X), np.gradient(Z); ln = np.hypot(tx, tz); nx, nz = tz / ln, -tx / ln
    V = np.stack([(X[:, None] + w * np.cos(h) * nx[:, None]), np.repeat((w * np.sin(h))[None], 20, 0), (Z[:, None] + w * np.cos(h) * nz[:, None])], -1).reshape(-1, 3); F = L.grid_faces(21, 7, True); F = np.where(F >= 140, F - 140, F); M = []
    for i in range(len(pts) - 1): d = (pts[i + 1] - pts[i]).normalized(); q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); M.append(Matrix.Translation((pts[i] + pts[i + 1]) / 2) @ q @ Matrix.Rotation(twist + (i % 2) * math.pi / 2, 4, 'Z'))
    return L.scatter('chain', (V, F), M, m)
def hook(mat=None):
    """a forged lifting hook hanging from its eye at the origin, tip at about z=-.10"""
    m = mat or L.simple('hookm', (.42, .055, .02), .5, .2, .5, 260); P = [(0, 0, -.012), (0, 0, -.040)] + [(.030 * math.sin(t) * 1.0, 0, -.068 - .030 * math.cos(t) * -1.0 * -1) for t in np.linspace(math.pi, math.pi * 2.55, 14)]
    P = [(0, 0, -.010), (0, 0, -.045), (.006, 0, -.060)] + [(-.004 + .026 * math.cos(t), 0, -.082 + .026 * math.sin(t)) for t in np.linspace(.75, -3.6, 16)]
    r = [.006, .0065, .0075] + list(np.linspace(.0085, .0035, 16)); a = L.tube('hook', P, r, m, 12); b = L.torus((0, 0, 0), .012, .0045, m, (math.pi / 2, 0, 0), 28, 10); b.parent = a; return a
def axles(e, out, r=.327):
    """give each wheel its own axle so it can turn: returns empties; rotation_euler.y = distance / r"""
    bpy.context.view_layer.update(); ax = []
    for cx in (-1.323, 1.328):
        for sy in (-1, 1):
            k = L.empty('axle'); k.parent = e; k.location = (cx, sy * .8, .32); ax.append(k)
            for q in out:
                if q.name.split('.')[0] in ('Sphere', 'mir') and q.dimensions.x > .2: continue
                b = [q.matrix_basis @ Vector(c) for c in q.bound_box]; c = sum(b, Vector()) / 8; s = max((max(p[i] for p in b) - min(p[i] for p in b)) for i in (0, 2))
                if math.hypot(c.x - cx, c.z - .32) < .20 and c.y * sy > .6 and s < .72 and not q.name.startswith(('seam', 'fog', 'exhaust', 'intk')): q.parent = k; q.matrix_parent_inverse = Matrix.Translation(k.location).inverted()
    return ax
