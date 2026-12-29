# "desalination" (Wed 30.12): a build story, the plant is revealed only at the end. runs inside the jar film namespace (film.py)
import numpy as np, math
G_ = np.random.default_rng
def sdir(a, e): return dirv(a, e)
def daysky(light=.6, az=206, el=46, power=4.6, view=1.0):
    sky(hdr='kloofendal_48d_partly_cloudy_puresky_2k', topk=.45, top=(.40, .62, .95), light=light, view=view, sat=1.2, sun_az=60, gam=1.0); sun(az, el, power, (1.0, .88, .70), .6)
def dmats():
    if 'dsteel' in M: return
    metals(); fridgemats()
    plain('dsteel', (.56, .58, .60), .38, (.40, .42, .45), 50, .3, .0006, metal=1.0, haze=False, dirt=(.18, .14, .10), dk=.4, dsc=8)
    plain('pumpblue', (.015, .11, .30), .48, (.02, .08, .22), 30, .35, .001, haze=False, dirt=(.10, .07, .05), dk=.45, dsc=6)
    plain('pumpgreen', (.03, .20, .13), .5, (.02, .14, .09), 30, .35, .001, haze=False, dirt=(.10, .07, .05), dk=.45, dsc=6)
    plain('whitepaint', (.80, .80, .77), .45, (.70, .70, .67), 26, .25, .0008, haze=False, dirt=(.38, .32, .25), dk=.3, dsc=4)
    plain('blackrub', (.018, .018, .020), .82, (.035, .035, .037), 90, .8, .0015, haze=False, dirt=(.10, .08, .06), dk=.3, dsc=7)
    plain('concrete', (.40, .38, .34), .92, (.30, .28, .25), 8, 1.0, .006, haze=False, dirt=(.16, .13, .10), dk=.55, dsc=1.6)
    plain('gravel', (.36, .31, .25), .85, (.18, .15, .12), 40, 1.0, .004, haze=False, dirt=(.55, .47, .36), dk=.4)
    plain('csand', (.62, .44, .22), .95, (.40, .26, .11), 220, 1.0, .006, haze=False, dirt=(.80, .66, .42), dk=.5, dsc=90)
    plain('fsand', (.80, .66, .42), .95, (.62, .48, .28), 420, 1.0, .004, haze=False, dirt=(.35, .24, .12), dk=.35, dsc=160)
    plain('weed', (.028, .14, .030), .55, (.07, .20, .02), 30, .5, .001, haze=False, sss=.2)
    plain('saltc', (.93, .94, .95), .28, (.80, .83, .86), 60, .5, .001, spec=.6, haze=False, emi=(.8, .85, .9), es=.10)
    plain('dropw', (.02, .30, .80), .10, (.03, .45, .90), 8, .05, .001, spec=.7, haze=False, emi=(.02, .25, .7), es=.35)
    plain('memb', (.82, .70, .45), .6, (.70, .58, .36), 120, .6, .0008, haze=False, dirt=(.45, .35, .20), dk=.3, dsc=30)
    plain('mesh', (.10, .42, .30), .6, (.06, .30, .22), 60, .4, .001, haze=False)
    plain('lime', (.80, .76, .66), .93, (.62, .57, .46), 24, 1.0, .006, haze=False, dirt=(.42, .34, .22), dk=.4, dsc=12)
    plain('rust', (.28, .09, .025), .85, (.12, .045, .015), 34, 1.0, .006, metal=.35, haze=False, dirt=(.55, .22, .05), dk=.6, dsc=14)
    plain('dred', (.55, .025, .02), .5, haze=False); plain('dyel', (.80, .50, .02), .5, haze=False); plain('ink', (.015, .015, .018), .6, haze=False); plain('dial', (.90, .89, .84), .5, haze=False)
    plain('aro', (.85, .25, .02), .45, haze=False, emi=(1.0, .28, .02), es=.35); plain('arb', (.03, .35, .85), .45, haze=False, emi=(.03, .42, 1.0), es=.35)
    m, n = look.new('seaw'); b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (.55, .90, .86, 1), 'Roughness': .02, 'IOR': 1.33, 'Transmission Weight': 1.0}); lp = n('ShaderNodeLightPath'); t = n('ShaderNodeBsdfTransparent', i={'Color': (.70, .92, .90, 1)}); x = n('ShaderNodeMixShader'); n.link(lp.outputs['Is Shadow Ray'], x.inputs[0]); n.link(b.outputs[0], x.inputs[1]); n.link(t.outputs[0], x.inputs[2]); out(n, x.outputs[0], False)
def cyl(a, b, r, mat, k=32, name='c'):
    a, b = np.array(a, float), np.array(b, float); P = np.linspace(a, b, 5); return poly(name, *tube(P, r, k)[:2], mat)
def disc(c, axis, r, h, mat, k=40):
    c, ax = np.array(c, float), np.array(axis, float); ax /= np.linalg.norm(ax); return cyl(c - ax * h / 2, c + ax * h / 2, r, mat, k)
def pipe(pts, r, mat, fl=True, k=28):
    """a pipe with rounded bends and bolted flanges at both ends"""
    Q = [np.array(pts[0], float)]; R = r * 2.2
    for i in range(1, len(pts) - 1):
        a, b, c = (np.array(pts[j], float) for j in (i - 1, i, i + 1)); u = a - b; v = c - b; u /= np.linalg.norm(u); v /= np.linalg.norm(v); p0, p1 = b + u * R, b + v * R
        Q += [(1 - s) ** 2 * p0 + 2 * (1 - s) * s * b + s * s * p1 for s in np.linspace(0, 1, 10)]
    Q.append(np.array(pts[-1], float)); Q2 = [Q[0]]
    for a, b in zip(Q, Q[1:]):
        n = max(1, int(np.linalg.norm(b - a) / (r * 1.5))); Q2 += [a + (b - a) * (i + 1) / n for i in range(n)]
    o = poly('pipe', *tube(np.array(Q2), r, k)[:2], mat)
    if fl:
        for p, q in ((Q2[0], Q2[1]), (Q2[-1], Q2[-2])):
            d = (q - p) / np.linalg.norm(q - p); c = p + d * r * .35; disc(c, d, r * 1.45, r * .42, mat); u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); w = np.cross(d, u)
            for a_ in np.linspace(0, 2 * np.pi, 8, endpoint=False): disc(c + (u * math.cos(a_) + w * math.sin(a_)) * r * 1.22, d, r * .11, r * .62, 'dsteel', 6)
    return o
def scatterb(c, n, sc, mat, seed, vari=.4, shape=None):
    """many small copies of one shape at the given points"""
    g = G_(seed); v, f = shape or sphere(8, 6); L = []
    for p in c[:n]: R = rot(*g.uniform(0, 360, 3)); L.append((v @ R.T * sc * g.uniform(1 - vari, 1 + vari, 3) + p, f))
    return poly('sc', *merge(L), mat, smooth=shape is None)
def cubes(c, sc, mat, seed, bev=.18):
    g = G_(seed); L = []
    for p in c: s = sc * g.uniform(.75, 1.25); v, f = box((0, 0, 0), (s, s, s), rot(*g.uniform(0, 360, 3)), s * bev); L.append((v + p, f))
    return poly('cubes', *merge(L), mat, smooth=False)
def ribbon(p0, L, w, seed, mat='weed', n=30, wave=.05, up=True):
    g = G_(seed); u = np.linspace(0, 1, n); ph = g.uniform(0, 6); P = np.array(p0) + np.stack([wave * np.sin(7 * u + ph) * u, wave * np.cos(5 * u + ph) * u, (u if up else -u * .15) * L], -1)
    if not up: P[:, 0] += u * L
    wd = w * np.sin(np.pi * np.clip(u * .9 + .08, 0, 1)) ** .6; side = np.array((math.cos(ph), math.sin(ph), 0)); v = np.vstack([P - side * wd[:, None], P + side * wd[:, None]]); f = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]; return poly('weed', v, np.array(f), mat)
def glass_(full=True, salt=True, name='gl'):
    """a drinking glass held at its middle (origin), standing along +Z"""
    v, f = lathe_cut([(0, -.062), (.028, -.062), (.031, -.058), (.037, .058), (.0362, .060), (.0345, .058), (.029, -.052), (0, -.052)], None, 48); O = [poly(name, v, f, 'shelfglass')]
    if full:
        v, f = lathe_cut([(0, -.051), (.0285, -.051), (.0335, .030), (0, .030)], None, 40); O.append(poly(name + 'w', v, f, 'seaw'))
        if salt:
            g = G_(4); emit('saltg', (.97, .98, 1.0), .55)
            def pts(n, z0, z1, rr): a = g.uniform(0, 6.28, n); q = rr * np.sqrt(g.uniform(size=n)); return np.c_[q * np.cos(a), q * np.sin(a), g.uniform(z0, z1, n)]
            O.append(cubes(list(pts(420, -.046, .027, .0255)), .0027, 'saltg', 5)); O.append(cubes(list(pts(330, -.0505, -.040, .026)), .0042, 'saltg', 6))
    return O
def yard(s, seed=3):
    """the family yard: a pool full of sea water, wall, hedge, bougainvillea, a solar water heater on the neighbours' roof"""
    daysky(); poolmats(); dmats(); s.sd = sdir(206, 46); b = M['poolw'].node_tree.nodes
    for q in b:
        if q.type == 'BSDF_PRINCIPLED': q.inputs['Base Color'].default_value = (.20, .56, .52, 1)
    g_ = G_(seed)
    poly('deck', *merge([box((0, 2.3, -.06), (12, 4.0, .10)), box((-5, -3, -.06), (4.6, 7, .10)), box((5, -3, -.06), (4.6, 7, .10))]), 'deck', False)
    poly('basin', *merge([box((0, -3.2, -1.05), (7, 7.2, .1)), box((0, .30, -.55), (7, .1, 1.0))]), 'mosaic', False)
    vv, ff = merge([box((x, .42, .012), (.56, .34, .055), None, .02) for x in np.arange(-4.5, 4.6, .575)]); poly('coping', vv + .003 * fb3(vv * 9, 3)[:, None], ff, 'coping')
    poly('poolw', [(-3.5, -7, -.13), (3.5, -7, -.13), (3.5, .28, -.13), (-3.5, .28, -.13)], np.array([[0, 1, 2, 3]]), 'poolw', False)
    for i in range(90): p = (g_.uniform(-1.1, .9), g_.uniform(-.9, .10), -.116); ribbon(p, g_.uniform(.16, .46), g_.uniform(.020, .045), i, up=False, wave=.08)
    for i in range(26): p = (g_.uniform(-.55, .55), g_.uniform(-.05, .14), -.112); ribbon(p, g_.uniform(.14, .30), g_.uniform(.016, .034), 300 + i, up=False, wave=.07)
    for i in range(3): v, f = rock(40 + i, 24, 16); poly('shell', v * (.09, .07, .03) + (-.9 + .8 * i, .42, .075), f, 'coping')
    poly('wallb', *merge([box((0, 4.35, .9), (12, .24, 2.0)), box((0, 4.35, 1.95), (12, .34, .10))]), 'white', False)
    n = 24000; c = np.c_[g_.uniform(-5, 5, n), 4.02 - np.abs(g_.normal(size=n)) * .20, g_.uniform(.0, 1.05, n)]; c[:, 2] *= 1 + .16 * fb(c[:, 0] * 1.6, 0 * c[:, 0], 3); a = g_.normal(size=(n, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; bb = np.cross(a, g_.normal(size=(n, 3))); bb /= np.linalg.norm(bb, axis=1)[:, None]; z = g_.uniform(.022, .045, n)[:, None]; poly('hedge', np.stack([c - a * z, c + bb * z * .5, c + a * z, c - bb * z * .5], 1).reshape(-1, 3), np.arange(4 * n).reshape(n, 4), 'hedge', False); poly('hcore', *box((0, 4.15, .45), (10, .22, .9)), 'hedge', False)
    n = 24000; q = np.c_[g_.uniform(-4, 1.2, n), g_.uniform(3.80, 4.22, n), g_.uniform(1.0, 2.35, n)]; q = q[fb(q[:, 0] * 1.1, q[:, 2] * .8, 3) + .10 * fb(q[:, 0] * 9, q[:, 2] * 9, 2) > .16 + .30 * ss(q[:, 2], 1.9, 2.35)]; n = len(q); a = g_.normal(size=(n, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; bb = np.cross(a, g_.normal(size=(n, 3))); bb /= np.linalg.norm(bb, axis=1)[:, None]; poly('petals', np.stack([q - a * .035, q + bb * .028, q + a * .035, q - bb * .028], 1).reshape(-1, 3), np.arange(4 * n).reshape(n, 4), 'petal', False)
    # the house behind the wall with the solar water heater every Israeli roof has
    scan('houses', 'Plaster001', 1.2, 'world', tint=(1.15, .98, .76), sat=.45, bump=.8, dist=.006, haze=False)
    poly('house', *box((.9, 6.0, 1.2), (3.6, 1.6, 2.4)), 'houses', False); poly('roofedge', *box((.9, 6.0, 2.44), (3.8, 1.8, .10), None, .02), 'whitepaint')
    for x in (.0, 1.6): poly('wfr', *box((x, 5.18, 1.65), (.72, .08, .86), None, .015), 'whitepaint'); poly('wgl', *box((x, 5.15, 1.65), (.60, .04, .74)), 'mosaic', False); poly('wbar', *box((x, 5.12, 1.65), (.03, .02, .74)), 'whitepaint')
    cyl((.0, 5.5, 3.02), (1.0, 5.5, 3.02), .24, 'whitepaint'); poly('panel', *box((1.5, 5.35, 2.78), (.95, .55, .06), rot(42, 0, 0), .015), 'ink'); poly('pframe', *box((1.5, 5.37, 2.76), (1.0, .60, .04), rot(42, 0, 0), .01), 'dsteel')
    for x in (.2, .8): cyl((x, 5.5, 2.46), (x, 5.5, 2.85), .022, 'dsteel', 10)
    area((-1.4, -1.6, 1.6), (0, .8, 1.2), 1.2, 22, (1.0, .84, .66)); area((1.8, 2.7, 2.6), (0, .8, 1.4), .9, 24, (.75, .86, 1.0))
def kid(loc, yaw):
    """a boy in a t-shirt and jeans"""
    g = Guy('boy', loc, yaw)
    for o in g.rig.children_recursive:
        if o.name.endswith('_hair'): o.hide_render = False
    return g
def thirsty(extra=None): return FACE(dict(eyeSquintLeft=.55, eyeSquintRight=.55, browInnerUp=.6, jawOpen=.20, mouthFrownLeft=.25, mouthFrownRight=.25), extra or {})
# ---- animation helpers
BRANDF = R1 + '/popcorn/rubik-la.ttf'
def coords(o): a = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def setco(o, a): o.data.vertices.foreach_set('co', a.astype(np.float32).ravel()); o.data.update()
class Grains:
    """many small cubes in one mesh that move on their own: pos(t) gives every centre, hidden ones are parked under the floor"""
    def __init__(s, pts, sc, mat, seed):
        pts = np.asarray(pts, float); s.o = cubes(list(pts), sc, mat, seed); s.n = len(pts); s.k = len(s.o.data.vertices) // s.n; s.rel = coords(s.o) - np.repeat(pts, s.k, 0)
    def put(s, pts, hide=None):
        p = np.array(pts, float)
        if hide is not None: p[hide] = (0, 0, -40)
        setco(s.o, s.rel + np.repeat(p, s.k, 0))
def brandplate(loc, w=.26, h=.055, size=.033, yaw=0):
    """the channel name engraved on a small brass plate"""
    poly('plate', *box(loc, (w, .008, h), rot(0, 0, yaw), .006), 'brass')
    c = bpy.data.curves.new('brand', 'FONT'); c.body = 'the.dan.studio'; c.size = size; c.align_x = c.align_y = 'CENTER'; c.font = bpy.data.fonts.load(BRANDF, check_existing=True)
    o = bpy.data.objects.new('brand', c); look.S.collection.objects.link(o); o.data.materials.append(M['ink']); o.location = Vector(loc) + Vector((0, -.0062, 0)); o.rotation_euler = (math.radians(90), 0, math.radians(yaw)); o.visible_shadow = False
def FK(**k): return FACE(k)
@shot
class d01(Shot):
    """thirsty: looks into an empty glass; the camera climbs and all there is is a pool of sea water"""
    haze = {}; expo = -.38
    def build(s):
        yard(s); g = s.g = kid((.02, .48, .04), -18); w = g.w; lf, fw, bk = g.d((1, 0, 0)), g.d((0, -1, 0)), g.d((0, 1, 0))
        g.recolor('casualsuit', .56, top=(.50, .17, .035), k=.92, cre=.55)
        A = dict(pelvis=(0, 4, 0), spine_01=(4, -3, 0), spine_02=(4, -2, 0), spine_03=(3, 0, 0), neck_01=(8, 0, -3), head=(12, -5, -10))
        B = dict(A, neck_01=(7, 0, -2), head=(8, -8, -14), spine_02=(2, -2, 0)); C = dict(A, spine_02=(7, -2, 0), neck_01=(12, 0, 3), head=(19, 2, 6))
        g.pose([(0, A, (.02, 0, -.008)), (.55, B, (.02, 0, -.006)), (1.15, B, (.02, 0, -.006)), (1.9, C, (.01, -.01, -.012)), (3.2, dict(C, head=(21, 4, 10)), (.01, -.012, -.014))])
        g.step('l', [(0, .035, -.055, 0)]); g.step('r', [(0, -.015, .02, 0)]); look.S.frame_set(1); bpy.context.view_layer.update()
        f0, n0 = np.array((-.65, -.75, .12)), np.array((-.65, .65, .25))
        def tilt(v, a): a = math.radians(a); return (v[0], v[1] * math.cos(a) + v[2] * math.sin(a), -v[1] * math.sin(a) + v[2] * math.cos(a))
        def L(t, p, a): return (t, w(p), g.d(tilt(f0, a)), g.d(tilt(n0, a)), w((.42, .06, .78)))
        g.arm('l', [L(0, (.10, -.27, .86), 0)]); g.grip('l', 50, 34); s.gl = glass_(False); g.hold('l', s.gl, 0)
        g.arm('l', [L(.55, (.07, -.30, .945), 26), L(1.1, (.072, -.303, .94), 30), L(1.85, (.125, -.23, .80), -6), L(3.2, (.13, -.22, .775), -8)])
        g.arm('r', [(0, w((-.235, -.03, .62)), DN + fw * .10, lf + bk * .2, w((-.34, .22, .86))), (1.2, w((-.235, -.035, .63)), DN + fw * .12, lf + bk * .2, w((-.34, .22, .86))), (3.2, w((-.215, -.07, .64)), DN + fw * .18, lf + bk * .2, w((-.34, .22, .86)))])
        g.fingers('r', dict(thumb=12, index=14, middle=22, ring=28, pinky=34))
        T = dict(jawOpen=.13, eyeSquintLeft=.3, eyeSquintRight=.3, eyeBlinkLeft=.22, eyeBlinkRight=.22)
        bl = dict(T, eyeBlinkLeft=1, eyeBlinkRight=1)
        g.face([(0, thirsty(T)), (.30, thirsty(T)), (.38, thirsty(bl)), (.48, thirsty(dict(jawOpen=.2))), (1.45, thirsty(dict(jawOpen=.16))), (1.55, thirsty(bl)), (1.67, thirsty(T)), (3.2, thirsty(dict(T, jawOpen=.2, mouthFrownLeft=.5, mouthFrownRight=.5)))])
        scan('towel2', 'Fabric085', .12, 'world', tint=(.5, .9, 1.6), sat=.5, bump=1, dist=.004, haze=False); poly('towel', *box((-.80, 1.05, .012), (.75, .46, .03), rot(0, 0, 18), .012), 'towel2')
        v, f = lathe_cut([(0, 0), (.035, 0), (.037, .008), (.037, .17), (.016, .215), (.016, .235), (0, .235)], None, 32); o = poly('bottle', v, f, 'shelfglass'); o.location = (.50, .52, .085); o.rotation_euler = (0, math.radians(90), math.radians(24))
        area((-1.6, -.4, 1.7), (0, .48, 1.1), .6, 14, (1.0, .86, .66))
        s.weeds = [(o, o.location.copy()) for o in look.S.collection.all_objects if o.name.startswith('weed')]
    def frame(s, t, d):
        s.set(t)
        for i, (o, p) in enumerate(s.weeds): o.location = p + Vector((.018 * math.sin(1.7 * t + i), .012 * math.sin(1.3 * t + 2.3 * i), 0))
        kcam([(0, V(-.30, -.66, 1.50), V(.03, .36, 1.03), 50), (1.05, V(-.34, -.74, 1.52), V(.03, .36, 1.00), 50), (2.25, V(-.48, -1.20, 1.76), V(.02, .34, .74), 43), (d, V(-.56, -1.34, 1.90), V(.0, .14, .46), 40)], t, focus=(0, .42 - .25 * ss(t, 1.6, 2.8), .95 - .7 * ss(t, 1.8, 3.0)), fstop=6.5, shake=.002)
@shot
class d02(Shot):
    """he drinks it, his face says it all, and the water pours back out of him"""
    haze = {}; expo = -.38
    def build(s):
        yard(s); g = s.g = kid((.02, .80, 0), -8); w = g.w; lf, fw, bk = g.d((1, 0, 0)), g.d((0, -1, 0)), g.d((0, 1, 0))
        g.recolor('casualsuit', .56, top=(.50, .17, .035), k=.92, cre=.55)
        A = dict(spine_02=(2, 0, 0), neck_01=(4, 0, -2), head=(7, 2, -6))
        D = dict(spine_02=(-3, 0, 0), spine_03=(-3, 0, 0), neck_01=(-6, 0, 0), head=(-9, 0, -2))
        Y = dict(spine_02=(-2, 0, 0), spine_03=(-2, 0, 0), neck_01=(5, 4, -6), head=(7, 9, -13), clavicle_l=(0, -9, 0), clavicle_r=(0, 9, 0))
        Z = dict(spine_02=(6, 0, 0), spine_03=(3, 0, 0), neck_01=(7, 2, -2), head=(10, 4, -5), clavicle_l=(0, 2, 0), clavicle_r=(0, -2, 0))
        g.pose([(0, A, (0, 0, 0)), (.62, D, (0, 0, 0)), (1.12, D, (0, 0, 0)), (1.42, Y, (0, .006, 0)), (2.1, dict(Y, head=(8, -6, 12)), (0, .006, 0)), (2.7, Z, (0, -.01, -.008)), (4.4, dict(Z, head=(14, 6, -8)), (0, -.012, -.012))])
        look.S.frame_set(1); bpy.context.view_layer.update(); hd = Vector(g.pt('head')); s.m = m = hd + g.d((0, -.125, .020))
        f0, n0 = np.array((-.75, -.15, .25)), np.array((-.2, .9, 0.0))
        def tilt(v, a): a = math.radians(a); return (v[0], v[1] * math.cos(a) + v[2] * math.sin(a), -v[1] * math.sin(a) + v[2] * math.cos(a))
        def L(t, p, a, el=(.34, -.04, .76)): return (t, p, g.d(tilt(f0, a)), g.d(tilt(n0, a)), w(el))
        low = m + g.d((.125, -.125, -.175))
        g.arm('l', [L(0, low, 0)]); g.grip('l', 52, 36); s.gl = glass_(True); g.hold('l', s.gl, 0)
        g.arm('l', [L(.14, low, 0), L(1.55, low + g.d((.01, -.015, -.05)), -4), L(4.4, low + g.d((.035, -.02, -.20)), -10)])
        def atmouth(t, a, wrist):
            # put the rim of the glass to the lips
            for it in range(3):
                g.arm('l', [L(t, wrist, a, (.34, -.14, .98))]); look.S.frame_set(int(1 + t * 30)); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
                th = next(o for o in g.rig.children_recursive if 'teeth' in o.name).evaluated_get(dg); me = th.to_mesh(); P = np.array([th.matrix_world @ v.co for v in me.vertices]); th.to_mesh_clear(); mouth = Vector(P.mean(0)) + g.d((0, -.022, -.006))
                mx = s.gl[0].evaluated_get(dg).matrix_world; rim = [mx @ Vector((.037 * math.cos(q), .037 * math.sin(q), .060)) for q in np.linspace(0, 6.283, 40)]; near = min(rim, key=lambda p: (p - mouth).length); wrist = wrist + (mouth - near)
            return wrist
        wr = atmouth(.62, 34, m + g.d((.10, -.07, -.09))); g.arm('l', [L(.62, wr, 34, (.34, -.14, .98))]); wr2 = atmouth(1.12, 50, wr); g.arm('l', [L(1.12, wr2, 50, (.34, -.14, .98))])
        g.arm('r', [(0, w((-.150, -.02, .66)), DN + fw * .05, lf, w((-.22, .28, .90))), (1.3, w((-.155, -.03, .67)), DN + fw * .08, lf, w((-.22, .28, .90))), (1.75, w((-.17, -.13, .80)), DN + fw * .7, lf, w((-.30, .18, .92))), (4.4, w((-.11, -.16, .80)), fw * .5 + lf * .6 + DN * .3, bk, w((-.30, .10, .90)))])
        g.fingers('r', dict(thumb=14, index=18, middle=26, ring=32, pinky=38))
        calm = dict(browInnerUp=.3, jawOpen=.10, eyeBlinkLeft=.15, eyeBlinkRight=.15)
        sip = dict(eyeBlinkLeft=.75, eyeBlinkRight=.75, jawOpen=.14, mouthFunnel=.25)
        yuck = dict(eyeBlinkLeft=.97, eyeBlinkRight=.93, eyeSquintLeft=.8, eyeSquintRight=.8, browDownLeft=.55, browDownRight=.55, browInnerUp=.55, noseSneerLeft=.85, noseSneerRight=.85, mouthFrownLeft=.75, mouthFrownRight=.75, jawOpen=.33, tongueOut=.75, mouthUpperUpLeft=.35, mouthUpperUpRight=.35, mouthStretchLeft=.25, mouthStretchRight=.25, cheekSquintLeft=.7, cheekSquintRight=.7)
        pant = dict(eyeSquintLeft=.45, eyeSquintRight=.45, eyeBlinkLeft=.3, eyeBlinkRight=.3, browInnerUp=.85, jawOpen=.38, tongueOut=.5, mouthFrownLeft=.45, mouthFrownRight=.45)
        g.face([(0, FK(**calm)), (.45, FK(**sip)), (1.12, FK(**sip)), (1.38, FK(**yuck)), (2.15, FK(**yuck)), (2.55, FK(**pant)), (2.95, FK(**dict(pant, jawOpen=.24))), (3.35, FK(**pant)), (3.75, FK(**dict(pant, jawOpen=.24))), (4.4, FK(**dict(pant, eyeBlinkLeft=.6, eyeBlinkRight=.6)))])
        area((-1.2, -.5, 1.6), (0, .8, 1.25), .5, 8, (1.0, .86, .68))
        # sweat: drops come out of his skin, hang and fall
        look.S.frame_set(int(1 + 2.6 * 30)); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); hb = g.rig.evaluated_get(dg).pose.bones['head']; s.H = H = g.rig.matrix_world @ hb.matrix
        body = next(o for o in g.rig.children_recursive if o.name.endswith('.body')); ev = body.evaluated_get(dg); me = ev.to_mesh(); P = np.array([ev.matrix_world @ v.co for v in me.vertices]); N = np.array([ev.matrix_world.to_3x3() @ v.normal for v in me.vertices]); ev.to_mesh_clear()
        h0 = np.array(H.translation); front = np.array(g.d((0, -1, 0))); rel = P - h0; sel = np.where((rel @ front > .055) & (rel[:, 2] > -.075) & (rel[:, 2] < .14) & ((N @ front > .25) | (np.abs(N @ np.array(g.d((1, 0, 0)))) > .5)))[0]; rg = G_(12)
        idx = []
        for i in rg.permutation(sel):
            if all(np.linalg.norm(P[i] - P[j]) > .016 for j in idx): idx.append(i)
            if len(idx) >= 26: break
        sm = bpy.data.materials.new('sweat'); sm.use_nodes = True; q = next(n for n in sm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); q.inputs['Base Color'].default_value = (.96, .98, 1.0, 1); q.inputs['Transmission Weight'].default_value = 1.0; q.inputs['Roughness'].default_value = .0; q.inputs['IOR'].default_value = 1.33; q.inputs['Emission Color'].default_value = (.35, .55, .8, 1); q.inputs['Emission Strength'].default_value = 0.0; M['sweat'] = sm
        sv, sf = sphere(16, 12); s.drops = []
        for k, i in enumerate([]):          # no sweat drops: the body loses the water through the kidneys, shown by the gauge
            o = poly('sw', sv * np.array((.0022, .0022, .0040)) * rg.uniform(.7, 1.3), sf, 'sweat'); o.visible_shadow = False; s.drops.append((o, H.inverted() @ Vector(P[i] + N[i] * .0014), 1.55 + 2.2 * (k / len(idx)) ** 1.15, Vector(N[i]) * rg.uniform(.004, .018), rg.uniform(.22, .55)))
        s.gw = coords(s.gl[1])
    def frame(s, t, d):
        s.set(t); lvl = .030 - .026 * ss(t, .6, 1.15); a = s.gw.copy(); a[a[:, 2] > 0, 2] = lvl; setco(s.gl[1], a)
        dg = bpy.context.evaluated_depsgraph_get(); H = s.g.rig.matrix_world @ s.g.rig.evaluated_get(dg).pose.bones['head'].matrix
        for o, loc, t0, vel, hang in s.drops:
            u = t - t0; o.hide_render = u < 0; o.hide_viewport = False
            if u < 0: continue
            q = max(0.0, u - hang); p = H @ loc + vel * q + Vector((0, 0, -.012 * min(u, hang) / hang - 1.6 * q * q)); o.location = p; k = min(1.0, .35 + u * 3); o.scale = (k, k, k * (1 + min(q * 3, .9)))
        m = np.array(s.m); kcam([(0, m + V(-.34, -1.30, .09), m + V(.035, 0, -.095), 58), (1.2, m + V(-.30, -1.18, .07), m + V(.03, 0, -.085), 60), (2.0, m + V(-.20, -1.05, .05), m + V(.02, 0, -.065), 66), (d, m + V(-.08, -.98, .03), m + V(.012, 0, -.070), 68)], t, focus=tuple(m + V(.02, -.06, -.02)), fstop=4.5, shake=.0012)
def seaweeds_on(top, r, c, seed=2):
    g = G_(seed)
    for i in range(34): a, q = g.uniform(0, 6.28), r * .8 * math.sqrt(g.uniform()); ribbon((c[0] + q * math.cos(a) - .05, c[1] + q * math.sin(a), top + g.uniform(-.012, .03)), g.uniform(.07, .17), g.uniform(.010, .022), seed + i, up=False, wave=.035)
@shot
class d03(Shot):
    """the water goes down through sand: the weed stays on top, the salt comes right out of the bottom"""
    haze = {}; expo = -.40
    def build(s):
        yard(s); s.c = c = (0.0, .95); R = .34; g_ = G_(7)
        def layer(z0, z1, mat, rr=R - .012): v, f = lathe_cut([(0, z0), (rr, z0), (rr, z1), (0, z1)], None, 72); poly('ly', v + V(c[0], c[1], 0), f, mat, False)
        v, f = lathe_cut([(R, .36), (R + .016, .36), (R + .016, 1.56), (R, 1.56)], (math.radians(-172), math.radians(-8)), 120); poly('wall', v + V(c[0], c[1], 0), f, 'shelfglass')
        for z in (.36, 1.56): pts = np.array([(c[0] + (R + .012) * math.cos(a), c[1] + (R + .012) * math.sin(a), z) for a in np.linspace(0, 2 * np.pi, 90)]); poly('rim', *tube(pts, .016, 10, False)[:2], 'dsteel')
        for a in (-172, -8, 60, 120): p = (c[0] + (R + .03) * math.cos(math.radians(a)), c[1] + (R + .03) * math.sin(math.radians(a))); cyl((p[0], p[1], 0), (p[0], p[1], 1.56), .017, 'dsteel', 14)
        layer(.36, .39, 'dsteel', R + .01); layer(.39, .52, 'gravel', R - .06); layer(.52, .72, 'csand', R - .025); layer(.72, .98, 'fsand', R - .025)
        def ringpts(z0, z1, n, rad=R - .02): a = g_.uniform(math.pi, 2 * math.pi, n); q = rad * np.sqrt(g_.uniform(.80, 1.0, n)); return np.c_[c[0] + q * np.cos(a), c[1] + q * np.sin(a), g_.uniform(z0, z1, n)]
        scatterb(ringpts(.40, .51, 520, R - .03), 520, .022, 'gravel', 1, .5); scatterb(ringpts(.40, .51, 160, R - .03), 160, .018, 'whitepaint', 2, .5); scatterb(ringpts(.53, .71, 2600), 2600, .0075, 'csand', 3); scatterb(ringpts(.73, .97, 3800), 3800, .0048, 'fsand', 4)
        v, f = lathe_cut([(0, .985), (R - .02, .985), (R - .02, 1.30), (0, 1.30)], None, 72); poly('wat', v + V(c[0], c[1], 0), f, 'seaw', False); seaweeds_on(1.0, R, c); seaweeds_on(1.27, R, c, 50)
        for i in range(16): ribbon((c[0] - .28 + .033 * i, c[1] - .24 + .03 * math.sin(2 * i), 1.0), .24 + .05 * math.sin(5 * i), .024, 70 + i, wave=.05)
        scatterb(ringpts(.985, 1.005, 260, R - .03), 260, .006, 'gravel', 8)
        pipe([(-1.25, .25, -.2), (-1.25, .25, 1.82), (c[0] - .10, c[1] - .03, 1.82), (c[0] - .10, c[1] - .03, 1.66)], .045, 'pumpblue'); cyl((c[0] - .10, c[1] - .03, 1.66), (c[0] - .10, c[1] - .03, 1.30), .026, 'seaw', 20); scatterb(np.c_[g_.normal(c[0] - .10, .05, 90), g_.normal(c[1] - .03, .05, 90), g_.uniform(1.29, 1.36, 90)], 90, .008, 'seaw', 9)
        pipe([(c[0], c[1] - .02, .36), (c[0], c[1] - .02, .29), (c[0], c[1] - .50, .29)], .032, 'dsteel', False)
        v, f = lathe_cut([(0, .02), (.20, .02), (.235, .19), (.222, .192), (.19, .035), (0, .035)], None, 60); poly('tub', v + V(c[0], c[1] - .52, 0), f, 'shelfglass'); v, f = lathe_cut([(0, .036), (.188, .036), (.21, .13), (0, .13)], None, 48); poly('tubw', v + V(c[0], c[1] - .52, 0), f, 'seaw', False)
        cyl((c[0], c[1] - .50, .28), (c[0], c[1] - .52, .13), .014, 'seaw', 14)
        emit('salts', (.97, .98, 1.0), .7)
        n = 560; lane = c[0] + np.repeat(np.linspace(-.17, .17, 8), 70) + g_.normal(0, .011, n); s.lx = lane; s.ly = c[1] - np.sqrt(np.maximum(R * R - (lane - c[0]) ** 2, 0)) - .004; s.ph = g_.uniform(0, 1, n); s.col = Grains(np.c_[lane, s.ly, .39 + .595 * s.ph], .0066, 'salts', 11)
        n = 280; a_ = g_.uniform(0, 6.28, n); q = .178 * np.sqrt(g_.uniform(size=n)); s.bx = np.c_[c[0] + q * np.cos(a_), c[1] - .52 + q * np.sin(a_), g_.uniform(-.004, .003, n)]; s.bt = np.sort(g_.uniform(0, 1, n)); s.bowl = Grains(s.bx, .0052, 'salts', 12)
        n = 60; s.st = g_.uniform(0, 1, n); s.sx = np.c_[c[0] + g_.normal(0, .009, n), c[1] - .515 + g_.normal(0, .010, n)]; s.stream = Grains(np.c_[s.sx, .13 + .155 * s.st], .0066, 'salts', 13)
        # the water coming in: droplets riding down the inlet and splashing
        n = 140; s.iph = g_.uniform(0, 1, n); s.ix = np.c_[g_.normal(c[0] - .10, .016, n), g_.normal(c[1] - .03, .016, n) - .02]; s.inl = Grains(np.c_[s.ix, 1.30 + .36 * s.iph], .0075, 'seaw', 14)
        n = 110; s.pa = g_.uniform(0, 6.28, n); s.pv = g_.uniform(.04, .15, n); s.pp = g_.uniform(0, 1, n); s.spl = Grains(np.zeros((n, 3)) + (c[0] - .10, c[1] - .03, 1.31), .0065, 'seaw', 15)
        brandplate((c[0], c[1] - R - .030, .362), .25, .042, .027)
        area((-.9, -.8, 1.3), (0, .8, .8), .7, 10, (1.0, .92, .82))
        s.tubw = next(o for o in look.S.collection.all_objects if o.name.startswith('tubw')); s.tc = coords(s.tubw); s.weeds = [(o, o.location.copy()) for o in look.S.collection.all_objects if o.name.startswith('weed')]
    def frame(s, t, d):
        s.set(t); c = s.c
        for i, (o, p) in enumerate(s.weeds): o.location = p + Vector((.007 * math.sin(3.1 * t + i), .005 * math.sin(2.4 * t + 2 * i), .006 * math.sin(2.0 * t + i)))
        # the salt front leaves the top of the sand at "salt", reaches the floor about a second later and keeps coming
        front = .985 - max(0.0, t - 1.55) * .62; z = .985 - ((s.ph + t * .30) % 1.0) * .595; s.col.put(np.c_[s.lx, s.ly, z], z < front)
        u = (s.st + t * 1.9) % 1.0; z = .285 - .155 * u; s.stream.put(np.c_[s.sx, z], (z < .285 - max(0.0, t - 2.55) * .8) | (t < 2.55))
        lvl = .058 + .078 * ss(t, .2, d); a = s.tc.copy(); top = a[:, 2] > .09; a[top, 2] = lvl; setco(s.tubw, a)
        k = ss(t, 2.75, d + .2); p = s.bx.copy(); p[:, 2] = lvl + .004 + p[:, 2] + .002 * np.sin(5 * t + p[:, 0] * 90); s.bowl.put(p, s.bt > k)
        u = (s.iph + t * 1.7) % 1.0; s.inl.put(np.c_[s.ix, 1.66 - .36 * u])
        u = (s.pp + t * 2.3) % 1.0; q = u * .22; s.spl.put(np.c_[c[0] - .10 + s.pv * q * 4.5 * np.cos(s.pa), c[1] - .03 + s.pv * q * 4.5 * np.sin(s.pa), 1.305 + q * .55 - q * q * 2.4])
        kcam([(0, V(-.56, -1.62, 2.02), V(-.04, .88, 1.34), 44), (1.0, V(-.62, -1.80, 1.78), V(-.02, .84, 1.12), 43), (2.1, V(-.62, -1.85, 1.50), V(.0, .76, .84), 42), (3.3, V(-.46, -1.48, 1.08), V(.0, .58, .46), 45), (d, V(-.36, -1.24, .92), V(.0, .49, .30), 47)], t, focus=(0, .60 - .15 * ss(t, 2.2, 3.4), 1.15 - .55 * ss(t, .8, 2.2) - .42 * ss(t, 2.4, 3.6)), fstop=8, shake=.0018)
class Dark(Shot):
    """a dark soft backdrop for close rides: only the subject and its own light"""
    haze = {}; expo = -.15
    def dark(s, col=(.030, .050, .070), floor=True):
        HAZE.clear(); sky(hdr='kloofendal_48d_partly_cloudy_puresky_2k', topk=.3, light=.14, view=.02, sun_az=60); dmats(); poolmats(); plain('back', col, .85, tuple(x * .5 for x in col), 2, .1, haze=False); poly('backd', *box((0, 2.6, 1.0), (14, .05, 8)), 'back')
        if floor: poly('floord', *box((0, 0, -.55), (14, 6, .05)), 'back')
@shot
class d04(Dark):
    """the dense sheet: water slips through the tiny holes, salt cubes stay above"""
    def build(s):
        s.dark((.020, .060, .095), False); g_ = G_(3); sp = .082; H_ = []
        R0, r0 = .033, .0145; a = np.linspace(0, 2 * np.pi, 25); P = np.stack([R0 * np.cos(a), R0 * np.sin(a), 0 * a], -1); tv, tf = tube(P, r0, 10, False)[:2]
        L = []
        for j in range(-9, 12):
            for i in range(-9, 10):
                x, y = sp * (i + .5 * (j % 2)), sp * .866 * j
                if abs(x) > .60: continue
                z = .62 + .030 * math.sin(3.1 * x) + .020 * math.sin(4.0 * y); H_.append((x, y, z)); L.append((tv + (x, y, z), tf))
        poly('sheet', *merge(L), 'memb')
        H_ = np.array(H_); S0 = sphere(14, 10)
        below = H_[g_.choice(len(H_), 120)]; D_ = []
        for p in below:
            q = g_.uniform() ** .8; c = p + np.array((0, 0, -.02 - .42 * q)); D_.append((S0[0] * np.array((.0115, .0115, .0115 * (1.2 + .9 * g_.uniform()))) + c, S0[1]))
        for p in H_[g_.choice(len(H_), 30)]: D_.append((S0[0] * np.array((.0125, .0125, .017)) + p, S0[1]))
        for p in H_[g_.choice(len(H_), 90)]: D_.append((S0[0] * .0095 + p + np.array((g_.normal(0, .012), g_.normal(0, .012), g_.uniform(.05, .45))), S0[1]))
        poly('drops', *merge(D_), 'dropw')
        C = [np.array((g_.uniform(-.34, .34), g_.uniform(-.30, .40), .62 + .075 + abs(g_.normal(0, .16)))) for _ in range(70)]; cubes(C, .056, 'saltc', 9, .16)
        v, f = sphere(20, 14); poly('pool_', v * (.9, .7, .10) + (0, .1, -.02), f, 'seaw')
        area((-1.0, -.9, 1.6), (0, 0, .6), .8, 18, (1.0, .92, .82)); area((.9, .5, 1.2), (0, 0, .6), .6, 12, (.5, .75, 1.0)); area((0, -.7, .15), (0, 0, .35), .5, 5, (.55, .8, 1.0))
    def frame(s, t, d): s.set(t); kcam([(0, V(-.42, -1.62, 1.18), V(.0, .0, .58), 46), (d, V(-.24, -1.42, 1.06), V(.0, .0, .56), 49)], t, focus=(0, -.15, .64), fstop=4.5, shake=.0012)
def gauge(c, r, ang, red=True):
    """a round pressure gauge facing -Y; ang = needle angle in degrees from straight up (+ = right)"""
    c = np.array(c, float); disc(c, (0, 1, 0), r * 1.12, r * .42, 'brass', 64); disc(c + (0, -r * .23, 0), (0, 1, 0), r, r * .04, 'dial', 64)
    for k in range(31):
        a = math.radians(-135 + 9 * k); big = k % 5 == 0; p = c + (r * .80 * math.sin(a), -r * .27, r * .80 * math.cos(a)); poly('tk', *box(p, (r * (.035 if big else .018), r * .02, r * (.18 if big else .10)), rot(0, -135 + 9 * k + 0, 0) if False else np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])), 'dred' if red and k > 21 else 'ink')
    a = math.radians(ang); tip = c + (r * .76 * math.sin(a), -r * .33, r * .76 * math.cos(a)); tail = c + (-r * .18 * math.sin(a), -r * .33, -r * .18 * math.cos(a)); poly('needle', *tube(np.linspace(tail, tip, 8), np.linspace(r * .05, r * .008, 8), 8)[:2], 'dred'); disc(c + (0, -r * .34, 0), (0, 1, 0), r * .09, r * .08, 'ink')
def tyre(c, R=.34, yaw=0):
    """a car wheel standing: black tyre with tread blocks, silver rim with five spokes"""
    M_ = rot(0, 0, yaw); c = np.array(c, float); P = lambda x, y, z: c + M_ @ np.array((x, y, z))
    v, f = lathe_cut([(R * .60, -.085), (R * .80, -.11), (R * .95, -.10), (R, -.07), (R, .07), (R * .95, .10), (R * .80, .11), (R * .60, .085)], None, 120); v = v[:, [0, 2, 1]]; poly('tyre', v @ M_.T + c, f, 'blackrub')
    for k in range(52):
        a = 2 * math.pi * k / 52
        for side in (-.036, .036): poly('tr', *box((0, 0, 0), (.022, .056, .016), None, .004), 'blackrub').matrix_world = Matrix.Translation(Vector(P((R + .004) * math.cos(a), side, (R + .004) * math.sin(a)))) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(-a + math.pi / 2, 4, 'Y') @ Matrix.Rotation(.25 if side > 0 else -.25, 4, 'Z')
    v, f = lathe_cut([(0, -.02), (R * .12, -.035), (R * .14, -.02), (R * .52, -.015), (R * .57, -.07), (R * .62, -.075), (R * .62, .06), (0, .06)], None, 96); poly('rimw', v[:, [0, 2, 1]] @ M_.T + c, f, 'dsteel')
    for k in range(5):
        a = 2 * math.pi * k / 5 + .3; poly('spoke', *tube(np.linspace(P(R * .10 * math.cos(a), -.06, R * .10 * math.sin(a)), P(R * .58 * math.cos(a), -.055, R * .58 * math.sin(a)), 6), np.linspace(.030, .022, 6), 10)[:2], 'chrome'); disc(P(R * .19 * math.cos(a + .63), -.05, R * .19 * math.sin(a + .63)), M_ @ (0, 1, 0), .012, .025, 'ink', 10)
def plantyard(s, az=215):
    daysky(.55, az, 40, 4.4); dmats(); scan('floorc', 'Plaster001', 2.2, 'world', tint=(.66, .62, .55), sat=.4, bump=.8, dist=.008, dirt=(.20, .16, .12), dk=.55, dsc=.8, haze=False); poly('floor', *box((0, 2, -.06), (30, 16, .1)), 'floorc', False)
    scan('wallc', 'Plaster001', 1.8, 'world', tint=(.98, .90, .76), sat=.35, bump=.8, dist=.008, dirt=(.34, .28, .22), dk=.45, dsc=.7, haze=False); poly('hall', *box((0, 8.4, 1.7), (22, .4, 3.5)), 'wallc', False)
    for x in np.arange(-9, 10, 2.2): poly('pil', *box((x, 8.15, 1.7), (.16, .14, 3.5), None, .02), 'concrete'); poly('wfr', *box((x + 1.1, 8.16, 2.3), (1.0, .08, .8), None, .02), 'dsteel'); poly('wgl', *box((x + 1.1, 8.13, 2.3), (.88, .04, .68)), 'ink', False)
    for x, r_ in ((-4.2, .9), (4.6, 1.1)): v, f = lathe_cut([(0, 0), (r_, 0), (r_, 2.3), (r_ * .7, 2.55), (0, 2.6)], None, 64); poly('tank', v + V(x, 6.6, 0), f, 'whitepaint')
    for z, m_ in ((2.95, 'pumpblue'), (3.3, 'pumpgreen'), (.35, 'dsteel')): pipe([(-10, 7.6 if z < 1 else 8.0, z), (10, 7.6 if z < 1 else 8.0, z)], .11, m_, False)
@shot
class d05(Shot):
    """a huge pump pushes, the needle is far in the red, """
    haze = {}; expo = -.40
    def build(s):
        plantyard(s); poly('plinth', *box((0, 1.0, .09), (2.0, .80, .18), None, .03), 'concrete'); poly('skid', *box((0, 1.0, .21), (1.85, .62, .06), None, .01), 'dsteel')
        for x in np.arange(-.88, .9, .22):
            for y in (.73, 1.27): disc((x, y, .25), (0, 0, 1), .018, .03, 'ink', 6)
        z = .58
        cyl((.14, 1.0, z), (.86, 1.0, z), .25, 'pumpgreen', 64)
        for x in np.linspace(.18, .72, 22): disc((x, 1.0, z), (1, 0, 0), .285, .011, 'pumpgreen', 64)
        disc((.89, 1.0, z), (1, 0, 0), .26, .10, 'dsteel', 64); poly('term', *box((.45, 1.0, z + .31), (.24, .22, .13), None, .025), 'pumpgreen')
        for x in (.24, .72): poly('foot', *box((x, 1.0, .29), (.10, .50, .12), None, .02), 'pumpgreen')
        cyl((-.02, 1.0, z), (.16, 1.0, z), .065, 'dsteel'); disc((.06, 1.0, z), (1, 0, 0), .11, .07, 'brass')
        v, f = lathe_cut([(0, -.13), (.28, -.13), (.345, -.09), (.37, 0), (.345, .09), (.28, .13), (0, .13)], None, 80); poly('volute', v[:, [2, 0, 1]] + V(-.22, 1.0, z), f, 'pumpblue'); poly('pfoot', *box((-.22, 1.0, .29), (.24, .46, .12), None, .02), 'pumpblue')
        for a in np.linspace(0, 2 * np.pi, 12, endpoint=False): disc((-.36, 1.0 + .26 * math.cos(a), z + .26 * math.sin(a)), (1, 0, 0), .022, .05, 'dsteel', 6)
        pipe([(-.34, 1.0, z), (-.72, 1.0, z), (-.72, 1.0, -.05)], .105, 'pumpblue'); pipe([(-.22, 1.0, z + .34), (-.22, 1.0, 1.42), (-1.35, 1.0, 1.42), (-1.35, 2.4, 1.42)], .105, 'pumpblue')
        cyl((-.22, .90, 1.23), (-.22, .66, 1.23), .022, 'brass', 14); gauge((-.22, .60, 1.40), .21, 112)
        area((-1.4, -1.0, 1.9), (0, .9, .8), 1.0, 26, (1.0, .9, .78)); area((1.9, -.2, 1.2), (.3, .8, .6), .7, 10, (.7, .84, 1.0))
    def frame(s, t, d): s.set(t); kcam([(0, V(-.55, -3.05, 1.38), V(.03, .80, .86), 40), (d, V(-.38, -2.70, 1.30), V(-.02, .76, .90), 41)], t, focus=(0, .55, .85), fstop=7, shake=.002)
def vessels(x0, x1, y0, z0, ncol, nrow, dx=.36, dz=.30, r=.115):
    for j in range(nrow):
        z = z0 + j * dz
        poly('beam', *box(((x0 + x1) / 2, y0, z - r - .02), (x1 - x0 + .3, .09, .05), None, .01), 'dsteel')
    v, f = tube(np.linspace((0, 0, 0), (0, 3.0, 0), 4), r, 28)[:2]; base = poly('pv', v, f, 'whitepaint'); base.hide_render = True
    cap = lambda p: (disc(p, (0, 1, 0), r * 1.10, .09, 'dsteel', 32), disc(np.array(p) + (0, -.06, 0), (0, 1, 0), r * .42, .07, 'ink', 20), disc(np.array(p) + (0, .22, 0), (0, 1, 0), r * 1.04, .05, 'pumpblue', 32))
    O = cap((0, 0, 0))
    for o in O: o.hide_render = True
    caps = [o for o in D.objects if o.hide_render and o is not base and o.name.startswith('c')][-3:]
    for i in range(ncol):
        for j in range(nrow):
            p = (x0 + i * dx, y0, z0 + j * dz); q = inst(base, p); q.hide_render = False
            for o in caps: c = inst(o, p); c.hide_render = False
    for i in range(ncol + 1):
        x = x0 + (i - .5) * dx; poly('post', *box((x, y0 + .10, (z0 + nrow * dz) / 2), (.045, .06, z0 + nrow * dz), None, .008), 'dsteel')
@shot
class d06(Shot):
    """one sheet is rolled up into a tube, and behind it thousands of tubes"""
    haze = {}; expo = -.34
    def build(s):
        daysky(.55, 250, 55, 3.6); dmats(); scan('floorc', 'Plaster001', 2.2, 'world', tint=(.55, .56, .55), sat=.2, bump=.6, dist=.006, dirt=(.20, .16, .12), dk=.45, dsc=.8, haze=False); poly('floor', *box((0, 3, -.06), (24, 18, .1)), 'floorc', False); poly('wallh', *box((0, 9.2, 2.2), (24, .3, 4.6)), 'whitepaint', False)
        for x in np.arange(-6, 7, 1.6): poly('lamp', *box((x, 7.0, 3.7), (.9, .25, .06)), 'dial')
        vessels(.45, 2.9, 2.2, .34, 7, 8); vessels(-2.9, -.45, 2.2, .34, 7, 8)
        for x in (-.45, .45): pipe([(x, 2.15, 2.9), (x, 2.15, .16), (x, 6, .16)], .075, 'pumpblue')
        # the element in front: a spiral of sheets round a perforated core, the outer leaf still unrolled on the bench
        poly('bench', *box((0, .55, .42), (1.7, .95, .07), None, .015), 'dsteel')
        for x in (-.78, .78):
            for y in (.15, .95): cyl((x, y, 0), (x, y, .40), .028, 'dsteel', 12)
        R0, zc, L_ = .215, .675, .84; th = np.linspace(0, 2 * np.pi * 5.6, 700); r = .042 + (R0 - .042) * th / th[-1]; a = th - th[-1] - math.pi / 2
        def strip(P, mat, x0=-L_ / 2, x1=L_ / 2):
            n = len(P); v = np.vstack([np.c_[np.full(n, x0), P], np.c_[np.full(n, x1), P]]); f = np.array([(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]); o = poly('st', v, f, mat); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = .0065; q.offset = 0; return o
        cy = .62
        strip(np.c_[cy + r * np.cos(a), zc + r * np.sin(a)], 'memb'); r2 = r + .0115; strip(np.c_[cy + r2[:-60] * np.cos(a[:-60]), zc + r2[:-60] * np.sin(a[:-60])], 'mesh', -L_ / 2 - .012, L_ / 2 - .03)
        y = np.linspace(cy, cy - .50, 60); z = np.where(y > cy - .12, zc - R0, zc - R0 - (zc - R0 - .462) * ss(cy - .12 - y, 0, .10)); strip(np.c_[y, z], 'memb')
        strip(np.c_[y + .0, z + .0115], 'mesh', -L_ / 2 + .10, L_ / 2 + .06)
        cyl((-L_ / 2 - .14, cy, zc), (L_ / 2 + .14, cy, zc), .034, 'whitepaint')
        for x in np.linspace(L_ / 2 + .02, L_ / 2 + .12, 4):
            for k in range(8): b = 2 * math.pi * k / 8; disc((x, cy + .035 * math.cos(b), zc + .035 * math.sin(b)), (0, math.cos(b), math.sin(b)), .006, .006, 'ink', 8)
        area((-1.2, -.8, 2.0), (0, .6, .6), 1.0, 22, (1.0, .93, .84)); area((1.4, .2, 1.3), (0, .6, .6), .6, 8, (.72, .85, 1.0)); area((0, 1.2, 3.2), (0, 2.4, 1.2), 2.0, 40, (.95, .97, 1.0))
    def frame(s, t, d): s.set(t); kcam([(0, V(-1.05, -1.85, 1.52), V(.0, .78, .86), 40), (d, V(-.82, -1.70, 1.60), V(.0, .84, .92), 39)], t, focus=(.2, .40, .66), fstop=6, shake=.002)
def arrow(a, b, r, mat):
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); h = b - d * r * 4.2; cyl(a, h, r, mat, 16); P = np.linspace(h, b, 8); poly('ah', *tube(P, np.linspace(r * 2.6, .002, 8), 20)[:2], mat)
def parrow(path, r, mat):
    path = np.array(path, float); poly('as', *tube(path[:-1], r, 14)[:2], mat); arrow(path[-2], path[-1], r, mat)
@shot
class d07(Dark):
    """the leftover salty water, still under pressure, pushes the next sea water in"""
    def build(s):
        s.dark((.035, .055, .075)); z = .62; g_ = G_(8); L_, R = .46, .25
        v, f = lathe_cut([(R, -L_), (R + .03, -L_), (R + .03, L_), (R, L_)], (math.radians(-175), math.radians(-35)), 120); poly('shell', v[:, [2, 1, 0]] + V(0, 0, z), f, 'dsteel')
        for x in (-L_ - .05, L_ + .05): v, f = lathe_cut([(0, -.05), (R + .07, -.05), (R + .07, .05), (0, .05)], (math.radians(-175), math.radians(-35)), 100); poly('cap', v[:, [2, 1, 0]] + V(x, 0, z), f, 'pumpblue')
        cyl((-L_, 0, z), (L_, 0, z), .045, 'chrome')
        # rotor channels: each tube half salty (orange) pushing, half fresh sea (blue) being pushed, a small piston of mixing between
        for k in range(12):
            a = 2 * math.pi * k / 12 + .15; y, zz = .155 * math.cos(a), z + .155 * math.sin(a); m_ = .34 * math.sin(a * 1.0 + .6)
            c1 = cyl((-L_ + .03, y, zz), (m_ * .55 - .02, y, zz), .036, 'dyel', 20); c2 = cyl((m_ * .55 + .02, y, zz), (L_ - .03, y, zz), .036, 'dropw', 20); c3 = disc((m_ * .55, y, zz), (1, 0, 0), .040, .032, 'whitepaint', 24); CH.append((a, m_ * .55, c1, c2, c3))
        for x in (-L_ + .02, L_ - .02): disc((x, .0, z), (1, 0, 0), .21, .03, 'brass', 64)
        pipe([(-L_ - .08, 0, z + .13), (-.86, 0, z + .13), (-.86, 0, 1.55)], .062, 'dyel'); pipe([(L_ + .08, 0, z + .13), (.86, 0, z + .13), (.86, 0, 1.55)], .062, 'pumpblue'); pipe([(-L_ - .08, 0, z - .13), (-.86, 0, z - .13), (-.86, 0, -.6)], .062, 'dsteel'); pipe([(L_ + .08, 0, z - .13), (.86, 0, z - .13), (.86, 0, -.6)], .062, 'dropw')
        parrow([(-.36, -.34, z + .42), (-.10, -.34, z + .42), (.26, -.34, z + .42)], .020, 'aro'); parrow([(.36, -.34, z - .42), (.10, -.34, z - .42), (-.26, -.34, z - .42)], .020, 'arb')
        cubes([np.array((g_.uniform(-L_, -.1), g_.uniform(-.25, -.19), z + g_.uniform(-.13, .13))) for _ in range(46)], .017, 'saltc', 3)
        area((-1.1, -1.1, 1.7), (0, 0, .6), .9, 22, (1.0, .9, .78)); area((1.2, -.4, .9), (0, 0, .6), .7, 8, (.55, .75, 1.0)); area((0, -.8, .2), (0, 0, .6), .5, 3, (1, .95, .9))
    def frame(s, t, d): s.set(t); kcam([(0, V(-.55, -2.70, 1.20), V(.0, .0, .64), 45), (d, V(-.34, -2.40, 1.08), V(.0, .0, .63), 47)], t, focus=(0, -.2, .66), fstop=8, shake=.0015)
def fishm(name, body, belly, stripe):
    m, n = look.new(name); v = n.attr('rest', True); sp = n('ShaderNodeSeparateXYZ'); n.link(v, sp.inputs[0]); c = n.mix(n.ramp(sp.outputs[2], -.25, .15), belly, body); q = n.m('FRACT', n.m('MULTIPLY', sp.outputs[0], 2.3)); c = n.mix(n.m('MULTIPLY', n.ramp(q, .60, .70), stripe[3]), c, stripe[:3]); vo = n('ShaderNodeTexVoronoi', i={'Scale': 16}); n.link(v, vo.inputs['Vector']); c = n.mix(n.ramp(vo.outputs['Distance'], .2, .7, 0, .45), c, tuple(x * .4 for x in body)); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .34, 'Metallic': .35}); n.link(c, b.inputs['Base Color']); bm = n('ShaderNodeBump', i={'Strength': .5, 'Distance': .004}); n.link(vo.outputs['Distance'], bm.inputs['Height']); n.link(bm.outputs[0], b.inputs['Normal']); out(n, b.outputs[0], True)
def fish(loc, sc, mat, yaw, pitch=0, seed=0):
    """body with a pointed snout and thin tail stalk, forked tail, back and belly fins, eyes; faces +x, 1 unit long"""
    u = np.linspace(0, 1, 40); xs = -.45 + .95 * u; hh = .17 * np.sin(np.pi * np.clip(u * .9 + .07, 0, 1)) ** .9 * (1 - .15 * u) + .018; hh[-1] = .006; a = np.linspace(0, 2 * np.pi, 32, endpoint=False)
    v = np.stack([np.repeat(xs[:, None], 32, 1), .42 * hh[:, None] * np.cos(a), hh[:, None] * np.sin(a)], -1).reshape(-1, 3); i = np.arange(40 * 32).reshape(40, 32); f = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)
    R = rot(0, -pitch, yaw); O = []; T = lambda q: np.asarray(q) @ R.T * sc + np.array(loc)
    def fin(P): P = np.array(P, float); n = len(P); O.append(poly('fin', T(P), [tuple(range(n))], mat, False, rest=P))
    O.append(poly('fish', T(v), f, mat, rest=v)); fin([(-.43, 0, .03), (-.66, 0, .17), (-.58, 0, 0), (-.66, 0, -.17), (-.43, 0, -.03)]); fin([(-.14, 0, .15), (-.02, 0, .27), (.14, 0, .22), (.20, 0, .14)]); fin([(-.20, 0, -.13), (-.10, 0, -.23), (.02, 0, -.15)])
    for k in (1, -1):
        fin([(.14, .06 * k, -.05), (.0, .17 * k, -.10), (.04, .12 * k, -.02)])
        for r_, m_, off in ((.030, 'dial', .0), (.016, 'ink', .022)): sv, sf = sphere(14, 10); O.append(poly('eye', T(sv * r_ + (.36, (.040 + off) * k, .030)), sf, m_))
    return O
@shot
class d08(Shot):
    """on the sea floor, far from the beach: the salty water leaves through many small openings, the fish swim by"""
    haze = dict(sun=(0, 0, 1), far=5.5, near=.8, warm=(.045, .30, .36), cool=(.004, .050, .095), max=.95); expo = -.05
    def build(s):
        dmats(); w = D.worlds.new('sea'); look.S.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.008, .085, .13, 1); bg.inputs[1].default_value = 1.0
        s.sd = Vector((.2, -.3, .93)).normalized(); sun(300, 68, 3.2, (.70, .93, 1.0), 4)
        scan('bed', 'coast_sand_rocks_02', 1.6, 'world', tint=(1.25, 1.10, .85), sat=.6, bump=1.0, dist=.03, haze=True)
        n = 220; X = np.linspace(-9, 9, n); Y = np.linspace(-4, 14, n); XX, YY = np.meshgrid(X, Y); Z = .16 * fb3(np.stack([XX.ravel() * .6, YY.ravel() * .6, 0 * XX.ravel()], -1), 4) + .012 * np.sin(XX.ravel() * 9 + 2 * fb3(np.stack([XX.ravel(), YY.ravel(), 0 * XX.ravel()], -1), 2)) - .02; poly('bed', np.c_[XX.ravel(), YY.ravel(), Z], grid(n, n), 'bed')
        plain('seapipe', (.34, .36, .30), .9, (.16, .22, .14), 9, 1.0, .012, haze=True, dirt=(.20, .10, .05), dk=.6, dsc=4); plain('seastone', (.20, .18, .15), .9, (.09, .12, .08), 12, 1.0, .01, haze=True, dirt=(.25, .06, .08), dk=.55, dsc=5)
        plain('weeds', (.05, .22, .05), .5, (.20, .22, .02), 14, .5, .002, haze=True, sss=.3); plain('cloudw', (.80, .93, .97), .5, haze=False, emi=(.55, .85, .95), es=.55)
        g_ = G_(5); A, B = np.array((-1.6, -.2, .28)), np.array((1.5, 4.2, .28)); d_ = (B - A) / np.linalg.norm(B - A); cyl(A - d_, B + d_ * 5, .21, 'seapipe', 40)
        for k in np.arange(0, 1.01, .085): disc(A + (B - A) * k, d_, .235, .05, 'seapipe', 40)
        for k in (.13, .34, .55, .76, .97):
            p = A + (B - A) * k; cyl(p, p + (0, 0, .52), .075, 'seapipe', 24); disc(p + (0, 0, .52), (0, 0, 1), .11, .06, 'rust', 32)
            v, f = sphere(7, 5); n_ = 520; u = g_.uniform(0, 1, n_) ** 1.15; ang = g_.uniform(0, 6.283, n_); rr = (.03 + .34 * u) * np.sqrt(g_.uniform(0, 1, n_)); c = np.c_[rr * np.cos(ang), rr * np.sin(ang), .55 + .95 * u + .05 * np.sin(9 * u + ang)] + p - (0, 0, .0); poly('plume', *merge([(v * (.012 * (1 - .75 * q) + .001) + cc, f) for cc, q in zip(c, u)]), 'cloudw').visible_shadow = False
        for i in range(70):
            p = np.array((g_.uniform(-4, 4), g_.uniform(-1.5, 8), 0)); p[2] = .0; v, f = rock(i, 20, 14); s_ = g_.uniform(.05, .26) * (1 if g_.uniform() > .1 else 2.2)
            u_, w_ = B[:2] - A[:2], p[:2] - A[:2]
            if abs(u_[0] * w_[1] - u_[1] * w_[0]) / np.linalg.norm(u_) < .42: continue
            poly('rk', v * s_ + p, f, 'seastone')
        for i in range(260):
            cx, cy = [(-2.1, 2.2), (-1.2, 4.6), (1.7, 1.0), (2.4, 3.6), (-2.6, 6.5), (.2, 6.8)][i % 6]; ribbon((cx + g_.normal(0, .22), cy + g_.normal(0, .22), -.02), g_.uniform(.25, 1.0), g_.uniform(.012, .030), i, 'weeds', wave=.10)
        fishm('fa', (.85, .42, .03), (.95, .80, .40), (.95, .95, .92, .0)); fishm('fb', (.10, .22, .40), (.75, .80, .85), (.02, .03, .08, 1.0)); fishm('fc', (.45, .50, .52), (.85, .86, .84), (.85, .60, .05, .7))
        for p, sc, yw in (((-.55, .10, 1.42), .46, 12), ((.62, 1.20, 1.85), .40, 196), ((-.95, 1.6, 1.95), .30, 20), ((-.75, 2.1, 2.15), .28, 14), ((-1.25, 2.3, 1.78), .26, 24), ((.95, 2.8, 1.20), .42, 170), ((.30, 4.2, 2.3), .36, 8), ((-1.7, 4.0, 1.4), .40, -10)):
            fish(p, sc, ('fa', 'fb', 'fc')[int(abs(p[0] * 7 + p[1] * 3)) % 3], yw, g_.uniform(-8, 8))
        for i in range(500): pass
        c = np.c_[g_.uniform(-2.5, 2.5, 500), g_.uniform(-.8, 5, 500), g_.uniform(.1, 2.8, 500)]; scatterb(c, 500, .0035, 'cloudw', 12)
        area((-1.0, -1.2, 3.2), (0, 1.0, .3), 1.6, 45, (.65, .92, 1.0)); area((1.8, 1.5, 2.2), (0, 1.5, .4), 1.0, 25, (.40, .80, .90))
    def frame(s, t, d): s.set(t); kcam([(0, V(.55, -2.85, 1.52), V(-.10, 1.30, .90), 34), (d, V(.34, -2.40, 1.42), V(-.10, 1.40, .90), 35)], t, focus=(-.3, .5, .9), fstop=5.6, shake=.004)
@shot
class d09(Shot):
    """clean water eats a metal pipe; poured over limestone it takes the calcium back"""
    haze = {}; expo = -.38
    def build(s):
        plantyard(s, 232); g_ = G_(6); c = np.array((.30, .90)); R = .36
        for a in (30, 90, 150, 210, 270, 330): pass
        v, f = lathe_cut([(R, .30), (R + .018, .30), (R + .018, 1.58), (R, 1.58)], (math.radians(-170), math.radians(-10)), 120); poly('wall', v + V(c[0], c[1], 0), f, 'shelfglass')
        for z in (.30, 1.58): pts = np.array([(c[0] + (R + .012) * math.cos(a), c[1] + (R + .012) * math.sin(a), z) for a in np.linspace(0, 2 * np.pi, 90)]); poly('rim', *tube(pts, .02, 10, False)[:2], 'dsteel')
        for a in (-170, -10, 90): p = (c[0] + (R + .035) * math.cos(math.radians(a)), c[1] + (R + .035) * math.sin(math.radians(a))); cyl((p[0], p[1], 0), (p[0], p[1], 1.58), .020, 'dsteel', 14)
        disc((c[0], c[1], .29), (0, 0, 1), R + .02, .04, 'dsteel', 64)
        base = []
        for i in range(8): v, f = rock(100 + i, 22, 16); o = poly(f'ls{i}', v, f, 'lime', False); o.location = (0, 0, -20); o.hide_render = True; base.append(o)
        z = .36; k = 0
        while z < 1.12:
            for q_ in range(46):
                a = g_.uniform(0, 6.283); r = (R - .07) * math.sqrt(g_.uniform(.05, 1)); o = inst(base[k % 8], (c[0] + r * math.cos(a), c[1] + r * math.sin(a), z + g_.uniform(-.02, .02)), tuple(g_.uniform(0, 6.283, 3)), g_.uniform(.045, .072)); o.hide_render = False; k += 1
            z += .068
        v, f = lathe_cut([(0, .32), (R - .006, .32), (R - .006, 1.24), (0, 1.24)], None, 72); poly('wat', v + V(c[0], c[1], 0), f, 'seaw', False)
        pipe([(1.35, 1.1, 1.90), (c[0], c[1], 1.90), (c[0], c[1], 1.72)], .055, 'pumpblue'); cyl((c[0], c[1], 1.72), (c[0], c[1], 1.24), .030, 'seaw', 20)
        d_ = np.c_[g_.normal(c[0], .07, 120), g_.normal(c[1], .07, 120), g_.uniform(1.23, 1.33, 120)]; scatterb(d_, 120, .008, 'seaw', 3)
        a = g_.uniform(math.pi, 2 * math.pi, 130); rr = (R - .02) * np.sqrt(g_.uniform(.5, 1, 130)); scatterb(np.c_[c[0] + rr * np.cos(a), c[1] + rr * np.sin(a), g_.uniform(.5, 1.22, 130)], 130, .008, 'saltc', 4)
        pipe([(c[0], c[1] - .1, .28), (c[0], c[1] - .1, .14), (1.4, c[1] - .1, .14)], .05, 'pumpblue')
        # the eaten pipe: rust, pits and a hole that drips
        z_ = .86; x0, x1 = -.92, -.16; nx, na = 130, 96; X = np.linspace(x0, x1, nx); A_ = np.linspace(0, 2 * np.pi, na, endpoint=False); XX, AA = np.meshgrid(X, A_, indexing='ij'); P0 = np.stack([XX.ravel(), .11 * np.cos(AA.ravel()), .11 * np.sin(AA.ravel())], -1); noise_ = fb3(P0 * 16, 4); rad = .11 + .012 * noise_ - .020 * np.clip(fb3(P0 * 30 + 3, 3) - .15, 0, None) * 2.2
        V_ = np.stack([XX.ravel(), .50 + rad * np.cos(AA.ravel()), z_ + rad * np.sin(AA.ravel())], -1); i = np.arange(nx * na).reshape(nx, na); F_ = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)
        hole = (((XX.ravel() + .50) / .115) ** 2 + ((np.angle(np.exp(1j * (AA.ravel() - 2.85)))) / .80) ** 2) + .7 * fb3(P0 * 40, 3) < 1; F_ = F_[~hole[F_].any(1)]
        o = poly('rpipe', V_, F_, 'rust'); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = .012
        for x in (x0, x1): disc((x, .50, z_), (1, 0, 0), .15, .05, 'rust', 48)
        cyl((-.54, .50, 0), (-.54, .50, z_ - .10), .03, 'dsteel', 14); cyl((-.78, .50, 0), (-.78, .50, z_ - .10), .03, 'dsteel', 14)
        sv, sf = sphere(14, 10); poly('drip', *merge([(sv * (.014, .014, .022) + (-.50 + .005 * g_.normal(), .395, z_ - .10 - q_), sf) for q_ in (0, .13, .33, .58)]), 'seaw'); scatterb(np.c_[g_.normal(-.5, .12, 260), g_.normal(.40, .10, 260), np.full(260, .004)], 260, .009, 'rust', 5)
        area((-1.3, -1.0, 1.9), (0, .8, .9), 1.0, 22, (1.0, .9, .78)); area((1.5, -.5, 1.2), (.3, .8, .8), .7, 8, (.7, .84, 1.0))
    def frame(s, t, d): s.set(t); kcam([(0, V(-.45, -2.90, 1.55), V(-.12, .72, .90), 44), (d, V(-.30, -2.55, 1.48), V(-.14, .70, .90), 46)], t, focus=(-.2, .52, .88), fstop=7, shake=.002)
def palm(x, y, h, seed, leaf):
    g = G_(seed); P = np.stack([x + .5 * np.linspace(0, 1, 16) ** 2 * g.uniform(-1, 1), y + 0 * np.linspace(0, 1, 16), np.linspace(0, h, 16)], -1); poly('trunk', *tube(P, np.linspace(.24, .13, 16) * (1 + .12 * (np.arange(16) % 2)), 10)[:2], 'trunk'); top = P[-1]
    for k in range(13):
        a = 2 * math.pi * k / 13 + g.uniform(0, .3); u = np.linspace(0, 1, 22); L = g.uniform(1.9, 2.6); rise = g.uniform(.3, 1.3)
        mid = top + np.stack([np.cos(a) * L * u, np.sin(a) * L * u, rise * u - (rise + .6) * u ** 2.2], -1); side = np.array((-math.sin(a), math.cos(a), 0)); w = .42 * np.sin(np.pi * np.clip(u * .92 + .05, 0, 1)) ** .7
        V_ = []; F_ = []
        for i in range(21):
            for sg in (1, -1): b = len(V_); V_ += [mid[i], mid[i] + side * w[i] * sg + np.array((math.cos(a) * .22, math.sin(a) * .22, -.10)), mid[i] + (mid[i + 1] - mid[i]) * .65]; F_.append((b, b + 1, b + 2))
        poly('frond', np.array(V_), F_, leaf, False)
@shot
class d10(Shot):
    """we rise and see it all: the whole plant on the beach, the pipes running into the sea"""
    haze = dict(sun=(0, 1, .2), far=900, near=60, warm=(.80, .70, .55), cool=(.50, .60, .72), max=.75); expo = -.30
    def build(s):
        sky(hdr='kloofendal_48d_partly_cloudy_puresky_2k', topk=.5, top=(.40, .62, .95), light=.65, view=1.0, sat=1.2, sun_az=60, gam=1.0); sun(250, 34, 4.6, (1.0, .84, .62), .6); dmats(); s.sd = sdir(250, 34); g_ = G_(9)
        m, n = look.new('seaS'); v = coord(n, 'world'); sp = n('ShaderNodeSeparateXYZ'); n.link(v, sp.inputs[0]); shore = n.ramp(n.m('ADD', sp.outputs[0], n.m('MULTIPLY', n.noise(v, .12, 3), 7)), -28, -7); c = n.mix(shore, (.004, .050, .11), (.03, .30, .32)); foam = n.m('MULTIPLY', n.ramp(n.noise(v, .9, 6, .7), .46, .62), n.ramp(n.m('ADD', sp.outputs[0], n.m('MULTIPLY', n.noise(v, .25, 3), 4)), -9.5, -7)); c = n.mix(n.m('MULTIPLY', foam, .65), c, (.85, .90, .90)); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .10, 'IOR': 1.33}); n.link(c, b.inputs['Base Color']); q = n('ShaderNodeBump', i={'Strength': .5, 'Distance': .5}); n.link(n.m('ADD', n.noise(v, .35, 5, .62), n.m('MULTIPLY', n.noise(v, 1.6, 4), .3)), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); out(n, b.outputs[0], True)
        scan('beach', 'coast_sand_rocks_02', 9, 'world', tint=(1.55, 1.30, .95), sat=.6, bump=.6, dist=.05); scan('soil', 'Ground110', 14, 'world', tint=(1.55, 1.25, .88), sat=.55, bump=.35, dist=.08); scan('conc', 'Plaster001', 6, 'world', tint=(.80, .77, .70), sat=.3, bump=.5, dist=.02, dirt=(.30, .25, .20), dk=.4, dsc=.6)
        poly('sea', [(-700, -400, 0), (-6, -400, 0), (-6, 900, 0), (-700, 900, 0)], np.array([[0, 1, 2, 3]]), 'seaS', False)
        def sheet(x0, x1, y0, y1, nx, ny, zf, mat):
            X = np.linspace(x0, x1, nx); Y = np.linspace(y0, y1, ny); XX, YY = np.meshgrid(X, Y); x, y = XX.ravel(), YY.ravel(); poly(mat, np.c_[x, y, zf(x, y)], grid(nx, ny), mat)
        sheet(-8, 2, -300, 700, 40, 500, lambda x, y: -.25 + .75 * ss(x + 1.2 * fb(y * .05, y * 0, 3), -7.5, -3) + .04 * fb(x, y, 3), 'beach')
        sheet(1.5, 700, -300, 700, 300, 300, lambda x, y: .48 + 26 * ss(x, 140, 420) * (.6 + .6 * fb(x * .012, y * .012, 4)), 'soil')
        poly('yardc', *box((14, 8, .50), (25, 36, .10)), 'conc', False)
        def hall(x, y, w, l, h, roof='whitepaint'):
            poly('hb', *box((x, y, .5 + h / 2), (w, l, h), None, .08), 'whitepaint', False); poly('plin', *box((x, y, .9), (w + .12, l + .12, .8)), 'conc', False); poly('band', *box((x, y, .5 + h - .35), (w + .1, l + .1, .28)), 'pumpblue', False)
            for yy in np.arange(y - l / 2 + .7, y + l / 2 - .3, 1.3): cyl((x - w / 2, yy, .5 + h), (x + w / 2, yy, .5 + h), .16, 'dsteel', 10); poly('win', *box((x - w / 2 - .03, yy, 1.9), (.06, .7, .9), None, .01), 'ink', False)
            for xx in np.arange(x - w / 2 + 1, x + w / 2 - .5, 1.7): poly('door', *box((xx, y - l / 2 - .03, 1.25), (.8, .06, 1.5), None, .01), 'ink', False)
        hall(8, 6, 8, 13, 3.0); hall(18, 6, 8, 13, 3.0); hall(13, 20, 14, 6, 3.6); hall(21, -5, 7, 5, 2.4)
        for x, y, r, h in ((5, -5, 2.3, 2.2), (11, -6.5, 2.3, 2.2), (4.5, 17, 1.5, 3.4), (23.5, 17, 1.8, 2.8)):
            v, f = lathe_cut([(0, 0), (r, 0), (r, h), (r * .96, h + .08), (0, h + .35)], None, 56); poly('tk', v + V(x, y, .5), f, 'whitepaint')
            for z in (h * .35, h * .72): pts = np.array([(x + (r + .03) * math.cos(a), y + (r + .03) * math.sin(a), .5 + z) for a in np.linspace(0, 2 * np.pi, 60)]); poly('hoop', *tube(pts, .05, 6, False)[:2], 'dsteel')
        for x, y, r in ((5.5, -11.5, 1.8), (10.5, -11.5, 1.8), (15.5, -11.5, 1.8)):
            v, f = lathe_cut([(r, 0), (r, .8), (r - .2, .8), (r - .2, 0)], None, 56); poly('pond', v + V(x, y, .5), f, 'conc'); v, f = lathe_cut([(0, .62), (r - .2, .62)], None, 56); poly('pondw', v + V(x, y, .5), f, 'seaS', False)
        for y, m_ in ((2.0, 'pumpblue'), (3.2, 'pumpblue'), (10.5, 'dsteel')): pipe([(-34, y, -.4), (-10, y, -.1), (-7, y, .7), (1, y, .95), (4.0, y, .95)], .34, m_, False, 20)
        for x in np.arange(-6, 3.5, 1.6):
            for y in (2.0, 3.2, 10.5): poly('sup', *box((x, y, .55), (.3, .7, .5), None, .03), 'concrete')
        for x in (-33, -27, -21): poly('buoy', *box((x, 2.6, .25), (.5, .5, .9), None, .15), 'dred')
        for i, (y0, z) in enumerate(((-3.0, 1.4), (13.5, 1.9))): pipe([(3, y0, z), (3, y0 + 1.2 - 2.4 * i, z), (12, y0 + 1.2 - 2.4 * i, z), (12, y0 + 1.8 - 3.6 * i, .6)], .2, 'pumpgreen', False, 16)
        for x in np.arange(2.0, 26.6, .9):
            for y in (-14.5, 26.5): cyl((x, y, .5), (x, y, 1.5), .035, 'dsteel', 6)
        for y in (-14.5, 26.5): cyl((2, y, 1.45), (26.5, y, 1.45), .025, 'dsteel', 6); cyl((2, y, 1.0), (26.5, y, 1.0), .025, 'dsteel', 6)
        poly('road', *box((29.5, 0, .52), (3.2, 200, .08)), 'blackrub', False)
        for y in np.arange(-60, 80, 2.4): poly('dash', *box((29.5, y, .57), (.14, 1.1, .02)), 'dial', False)
        for i, (x, y) in enumerate(((28.7, -18), (30.3, -4), (28.7, 13), (24.5, -10.5), (24.5, -12), (3.5, 24))):
            m_ = ('dred', 'pumpblue', 'whitepaint', 'dyel', 'dsteel', 'dred')[i]; poly('car', *box((x, y, .92), (1.0, 2.1, .45), None, .18), m_); poly('cab', *box((x, y + .15, 1.28), (.92, 1.1, .40), None, .2), 'ink')
            for dx in (-.48, .48):
                for dy in (-.66, .66): disc((x + dx, y + dy, .76), (1, 0, 0), .21, .14, 'blackrub', 16)
        plain('trunk', (.22, .13, .06), .9, (.12, .07, .03), 9, 1.0, .03); W_.leafmat('frondm', (.040, .16, .020), (.12, .26, .04), .35, True)
        for i in range(34):
            x, y = (g_.uniform(-2.6, .6), g_.uniform(-32, -15)) if i < 8 else (g_.uniform(-2.4, .6), g_.uniform(12, 70)) if i < 18 else (g_.uniform(32, 46), g_.uniform(-30, 60))
            palm(x, y, g_.uniform(3.0, 4.8), 100 + i, 'frondm')
        plain('bush', (.05, .15, .03), .9, (.12, .20, .05), 3, 1.0, .1)
        for i in range(1300):
            x, y = g_.uniform(32, 160), g_.uniform(-60, 180); v, f = rock(i % 9, 10, 8); s_ = g_.uniform(.3, 1.3); poly('bs', v * s_ + (x, y, .48 + 26 * float(ss(x, 140, 420)) * .6), f, 'bush')
        cols = []
        for i in range(520):
            x, y = g_.uniform(40, 200), g_.uniform(60, 330); h = g_.uniform(1.8, 6); cols.append(box((x, y, .48 + h / 2), (g_.uniform(2.2, 4.5), g_.uniform(2.2, 4.5), h), rot(0, 0, g_.uniform(0, 90))))
        plain('townr', (.55, .20, .10), .85, haze=True); plain('townw', (.82, .78, .68), .85, haze=True)
        poly('town', *merge(cols[::2]), 'townw', False); poly('town2', *merge(cols[1::2]), 'conc', False)
        for i in range(0, 520, 3): v_ = cols[i][0]; lo, hi_ = v_.min(0), v_.max(0); poly('tr', *box(((lo[0] + hi_[0]) / 2, (lo[1] + hi_[1]) / 2, hi_[2] + .15), ((hi_[0] - lo[0]) * .75, (hi_[1] - lo[1]) * .75, .3)), 'townr', False)
    def frame(s, t, d): s.set(t); kcam([(0, V(-21, -37, 20), V(8, 6, 0), 33), (d, V(-25, -45, 26), V(7, 8, 0), 31)], t, focus=(8, 4, 2), fstop=0, shake=.02)


# ---- motion for shots 4-10 (word times inside each shot: see compose.py)
CH = []
def objs(*pre): return [o for o in look.S.collection.all_objects if o.name.split('.')[0] in pre]
def blobs(o, n):
    a = coords(o); k = len(a) // n; c = a[:n * k].reshape(n, k, 3).mean(1); return (o, a - np.repeat(c, k, 0), c, k)
def bput(b, c): o, rel, _, k = b; setco(o, rel + np.repeat(c, k, 0))
def wrapz(c, dz, lo, hi): q = c.copy(); q[:, 2] = lo + (c[:, 2] + dz - lo) % (hi - lo); return q
def animated(cls, after=None):
    b0, f0 = cls.build, cls.frame
    def deco(pair):
        setup, move = pair
        def build(s): b0(s); setup(s)
        def frame(s, t, d): f0(s, t, d); move(s, t, d)
        cls.build, cls.frame = build, frame
    return deco
# d04: the water really falls through the sheet, the salt bounces on it
def s04(s):
    n = 120 + 30 + 90; s.dr = blobs(objs('drops')[0], n); s.cu = blobs(objs('cubes')[0], 70)
def m04(s, t, d):
    c = s.dr[2]; bput(s.dr, wrapz(c, -.42 * t, c[:, 2].min(), c[:, 2].max() + .01))
    q = s.cu[2].copy(); i = np.arange(len(q)); q[:, 2] += .055 * np.abs(np.sin(4.2 * t + i * 1.7)) * (.4 + .6 * ((i % 5) / 4)); q[:, 0] += .008 * np.sin(3 * t + i); bput(s.cu, q)
animated(d04)((s04, m04))
# d05: the pump shakes, the needle climbs into the red on "push", a car wheel pops in on "wheel" for scale
def turn(o, base, c, deg): T_ = Matrix.Translation(Vector(c)); o.matrix_world = T_ @ Matrix.Rotation(math.radians(deg), 4, 'Y') @ T_.inverted() @ base
def s05(s):
    s.nd = objs('needle')[0]; s.ndc = (-.22, .60 - .21 * .33, 1.40); s.ndb = s.nd.matrix_world.copy()
    s.motor = [(o, o.location.copy()) for o in objs('term', 'volute', 'foot', 'pfoot')]
    before = set(look.S.collection.all_objects)
    tyre((.56, .10, .31), .30, 0); gauge((.58, -.02, .80), .12, -95, False)
    s.wheel = [o for o in look.S.collection.all_objects if o not in before]; s.wb = [o.matrix_world.copy() for o in s.wheel]
def m05(s, t, d):
    k = ss(t, 1.9, 3.3); ang = -120 + 232 * k + (4 * math.sin(31 * t) * k); turn(s.nd, s.ndb, s.ndc, ang - 112)
    for o, p in s.motor: o.location = p + Vector((0, 0, .006 * k * math.sin(44 * t)))
    u = min(1.0, max(0.0, (t - 4.75) / .35)); sc = 0 if u <= 0 else 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2
    C_ = Matrix.Translation(Vector((.57, .05, .5)))
    for o, b in zip(s.wheel, s.wb): o.hide_render = sc <= .02; o.matrix_world = C_ @ Matrix.Scale(max(sc, .001), 4) @ C_.inverted() @ b
animated(d05)((s05, m05))
# d06: the sheet winds itself up on "rolled", then the racks of tubes fill on "thousands"
def s06(s):
    s.st = [(o, coords(o).copy()) for o in objs('st')[:2]]; q = sorted(objs('pv', 'c'), key=lambda o: 0)
    s.rack = sorted([o for o in look.S.collection.all_objects if o.name.startswith(('pv', 'c.')) and abs(o.location.x) > .4 and o.location.z > .2 and not o.hide_render], key=lambda o: abs(o.location.x) + .4 * o.location.z)
def m06(s, t, d):
    prog = .22 + .78 * ss(t, .4, 3.0)
    for o, a in s.st:
        n = len(a) // 2; m = max(2, int(n * prog)); idx = np.minimum(np.arange(n), m); setco(o, np.vstack([a[:n][idx], a[n:][idx]]))
    N = len(s.rack)
    for i, o in enumerate(s.rack): o.hide_render = t < 1.5 + 2.4 * i / max(1, N)
animated(d06)((s06, m06))
# d07: the rotor turns and the little pistons slide, faster on "pushes"
def s07(s): s.ch = [(a, m0, [(o, coords(o).copy()) for o in (c1, c2, c3)]) for a, m0, c1, c2, c3 in CH[-12:]]
def m07(s, t, d):
    z0 = .62; spin = .75 * t + .9 * max(0.0, t - 4.6)
    for a0, m0, parts in s.ch:
        a = a0 + spin; m = .2 * math.sin(a + .6); dy, dz = .155 * (math.cos(a) - math.cos(a0)), .155 * (math.sin(a) - math.sin(a0))
        for k, (o, b) in enumerate(parts):
            v = b.copy(); x = b[:, 0]; mid = (x.min() + x.max()) / 2
            if k == 0: v[x > mid, 0] += (m - .02) - x.max()
            elif k == 1: v[x < mid, 0] += (m + .02) - x.min()
            else: v[:, 0] += m - m0
            v[:, 1] += dy; v[:, 2] += dz; setco(o, v)
animated(d07)((s07, m07))
# d08: the fish swim, the salty plumes rise from the outlets
def s08(s):
    F = objs('fish'); fins = objs('fin'); s.fi = []
    for i, f in enumerate(F):
        a = coords(f); c = a.mean(0); head = a[a[:, 0].argmax()] if False else None
        grp = [f] + [q for q in fins if min(F, key=lambda g: np.linalg.norm(coords(g).mean(0) - coords(q).mean(0))) == f]
        yw = (12, 196, 20, 14, 24, 170, 8, -10)[i % 8]; s.fi.append((grp, Vector((math.cos(math.radians(yw)), math.sin(math.radians(yw)), 0)), i))
    v, f_ = sphere(7, 5); s.pl = [blobs(o, 520) for o in objs('plume')]
def m08(s, t, d):
    for grp, dr, i in s.fi:
        off = dr * (.17 * t) + Vector((0, .02 * math.sin(5 * t + i), .035 * math.sin(2.2 * t + i)))
        for o in grp: o.location = off
    for b in s.pl:
        c = b[2]; lo = c[:, 2].min(); q = wrapz(c, .28 * t, lo, lo + 1.0); q[:, 0] += .02 * np.sin(3 * t + q[:, 2] * 9); bput(b, q)
animated(d08)((s08, m08))
# d09: clean water drips out of the eaten pipe; on "add" the calcium rises out of the limestone
def s09(s):
    sc = objs('sc'); s.inl = blobs(sc[0], 120); s.ca = blobs(sc[1], 130); g_ = G_(17)
    s.dp = g_.uniform(0, 1, 26); s.dx = g_.normal(-.50, .035, 26); s.drip = Grains(np.c_[s.dx, .39 + 0 * s.dx, .76 + 0 * s.dx], .013, 'seaw', 18)
def m09(s, t, d):
    c = s.inl[2]; bput(s.inl, wrapz(c, -.5 * t, 1.23, 1.34))
    c = s.ca[2]; q = wrapz(c, .16 * t, .5, 1.22); q[t < 3.9 + (np.arange(130) % 13) * .1] = (0, 0, -40); bput(s.ca, q)
    u = (s.dp + t * 1.25) % 1.0; z = .76 - .74 * u * u; s.drip.put(np.c_[s.dx, .39 + 0 * u, z], (t < 1.6) | (s.dp > ss(t, 1.6, 3.2)))
animated(d09)((s09, m09))
# d10: water moves along the intake pipes into the plant, cars drive on the road
def s10(s):
    emit('flow', (.35, .75, 1.0), 2.2); n = 36; s.fx = np.linspace(0, 1, n, endpoint=False); s.fl = [Grains(np.zeros((n, 3)), .42, 'flow', 21 + k) for k in range(2)]
    s.cars = [(o, o.location.copy()) for o in objs('car', 'cab') ]
def m10(s, t, d):
    for k, y in enumerate((2.0, 3.2)):
        x = -34 + 38 * ((s.fx + t * .11) % 1.0); z = np.interp(x, [-34, -10, -7, 1, 4], [-.4, -.1, .7, .95, .95]) + .40; s.fl[k].put(np.c_[x, y + 0 * x, z])
    for i, (o, p) in enumerate(s.cars): o.location = p + Vector((0, (1.6 if i % 2 else -1.6) * t, 0))
animated(d10)((s10, m10))
