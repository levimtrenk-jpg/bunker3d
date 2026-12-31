# ice cream headache.  python3 film.py OUT WIDTH SAMPLES JOB/N "shots" [still]
import os, sys, math, json, importlib.util; D9 = os.path.dirname(os.path.abspath(__file__)); R9 = os.path.dirname(D9)
_s = importlib.util.spec_from_file_location('fing', R9 + '/fingers/film.py'); FG = importlib.util.module_from_spec(_s); sys.modules['fing'] = FG; _s.loader.exec_module(FG)
_Z = D9; globals().update({k: v for k, v in vars(FG).items() if not k.startswith('__')}); D9 = _Z; R9 = os.path.dirname(D9)
sys.path.insert(0, R9 + '/achoo'); import anatomy as AN, hface
XHead, nerve, setv, halo, aim, motes, wire, FACE, BLAST = (getattr(AN, k) for k in ('XHead', 'nerve', 'setv', 'halo', 'aim', 'motes', 'wire', 'FACE', 'BLAST')); REG.clear()
WW = json.load(open(D9 + '/words.json')); END = WW[-1][1] + .40
SHOTS = [('z1', 0, 1.97, .7), ('z2', 1.97, 3.51, .7), ('z3', 3.51, 5.48, .4), ('z4', 5.48, 7.87, .6), ('z5', 7.87, 10.05, .7), ('z6', 10.05, 11.50, .6), ('z7', 11.50, 13.26, .7), ('z8', 13.26, 14.40, .7), ('z9', 14.40, 16.10, .7), ('z10', 16.10, 17.97, .7), ('z11', 17.97, 20.31, .6), ('z12', 20.31, 24.17, .6), ('z13', 24.17, 27.49, .6),
         ('z14', 27.49, 31.32, .6), ('z15', 31.32, 34.66, .5), ('z16', 34.66, 37.49, .6), ('z17', 37.49, 39.78, .6), ('z18', 39.78, END, .5)]
SCOOP = ((.80, .22, .24), (.74, .62, .42), (.20, .075, .035))
def matsz():
    mats9(); matsf()
    for i, c in enumerate(SCOOP): plain(f'ice{i}', c, .62, tuple(x * .82 for x in c), 40, 1.0, .003, .35, sss=.35, ssc=.01, kind='rest')
    m, n = look.new('waf'); v = coord(n, 'rest'); se = n('ShaderNodeSeparateXYZ'); n.link(v, se.inputs[0]); an = n.m('MULTIPLY', n.m('ARCTAN2', se.outputs[1], se.outputs[0]), 2.55); z = n.m('MULTIPLY', se.outputs[2], 95.0); g = [n.ramp(n.m('ABSOLUTE', n.m('SINE', n.m(op, an, z))), .30, .0) for op in ('ADD', 'SUBTRACT')]; h = n.m('MAXIMUM', *g); c = n.mix(n.noise(v, 60, 4, .6), (.62, .34, .12), (.46, .22, .065)); c = n.mix(n.m('MULTIPLY', h, .5), c, (.78, .48, .20)); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .75, 'Specular IOR Level': .25}); n.link(c, b.inputs['Base Color']); bp = n('ShaderNodeBump', i={'Strength': 1.0, 'Distance': .0015}); n.link(h, bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); kit.out(n, b.outputs[0], False)
    m, n = look.new('frost'); g = n('ShaderNodeBsdfGlass', i={'IOR': 1.31, 'Roughness': .12, 'Color': (.80, .92, 1.0, 1)}); e = n('ShaderNodeEmission', i={'Color': (.45, .75, 1.0, 1), 'Strength': .55}); x = n('ShaderNodeMixShader', i={0: .30}); n.link(g.outputs[0], x.inputs[1]); n.link(e.outputs[0], x.inputs[2]); kit.out(n, x.outputs[0], False)
    plain('iceb', (.84, .40, .43), .72, (.76, .29, .33), 4, .9, .05, .35, sss=.35, ssc=.12); plain('steelm', (.50, .50, .52), .28, (.40, .40, .42), 300, .3, .0004, .5, metal=1); plain('woodh', (.50, .27, .10), .6, (.36, .17, .055), 60, .5, .001); emit('hotr', (1.0, .10, .03), 5); emit('cold9', (.35, .70, 1.0), 4)
def cone(sc=1.0, scoops=2, bite=0.0, seed=1, at_=0):
    """waffle cone, grip at the origin, +z up. bite 0..1 eats the top scoop from the side"""
    o = lat([(.004, -.085), (.010, -.070), (.030, .052), (.0305, .056), (.028, .056), (.008, -.066)], 'waf', 64); L = [o]; z = .066
    for i in range(scoops):
        b, f = sphere(90, 60); r = .036 * (1 - .06 * i); n_ = fb3(b * 3.2 + seed + 7 * i, 4); q = b * (1 + .10 * n_)[:, None]; sk = np.exp(-((b[:, 2] + .55) / .22) ** 2) * (.10 + .10 * pn3(b * 5 + 3)); q *= (1 + sk)[:, None]
        if i == scoops - 1 and bite > 0:
            c = V(0, -1.25 + .55 * bite, .55 - .15 * bite); d = np.linalg.norm(q - c, axis=1); R_ = .25 + .85 * bite; m = d < R_; q[m] = c + (q[m] - c) / d[m][:, None] * (R_ * (1 + .05 * pn3(b[m] * 9)))[:, None]
        L.append(poly('sc', q * r + V(0, 0, z + .034 * 0 + .010), f, f'ice{(i + at_) % 3}', rest=b * .036)); z += .046
    for p in L: p.scale = (sc,) * 3
    return L
CALM9 = {**CALM}; OPEN = {**CALM, 'jawOpen': .75, 'mouthFunnel': .25, 'eyeSquintLeft': .2, 'eyeSquintRight': .2}; YUM = {**CALM, **hface.SMILE, 'jawOpen': .05}
PAIN = {**CALM, 'eyeBlinkLeft': 1, 'eyeBlinkRight': 1, 'eyeSquintLeft': 1, 'eyeSquintRight': 1, 'browDownLeft': 1, 'browDownRight': 1, 'noseSneerLeft': 1, 'noseSneerRight': 1, 'cheekSquintLeft': 1, 'cheekSquintRight': 1, 'mouthStretchLeft': .8, 'mouthStretchRight': .8, 'jawOpen': .18, 'mouthSmileLeft': 0, 'mouthSmileRight': 0}
SHOCK = {**CALM, 'eyeWideLeft': 1, 'eyeWideRight': 1, 'browInnerUp': 1, 'browOuterUpLeft': 1, 'browOuterUpRight': 1, 'jawOpen': .3, 'mouthStretchLeft': .5, 'mouthStretchRight': .5, 'mouthSmileLeft': 0, 'mouthSmileRight': 0}
def fkeys(K): ks = {k for _, d in K for k in d}; return [(t, {**{k: 0 for k in ks}, **d}) for t, d in K]
class Shop(Shot):
    """ice cream parlour at dusk: tiles, bulbs, tubs"""
    haze = None; expo = .05
    def shop(s, y=1.5):
        matsz(); tiles('stile', (.13, .28, .20), (.40, .42, .36), 1.0); dark((.045, .038, .032), 1.0); X, Z = np.meshgrid(np.linspace(-4, 4, 40), np.linspace(0, 3.4, 30)); poly('wl', np.stack([X, 0 * X + y, Z], -1).reshape(-1, 3), grid(40, 30), 'stile', rest=np.stack([X / .11, Z / .11, 0 * X], -1).reshape(-1, 3)); bx((0, y - .25, .55), (6, .5, 1.05), 'woodh', .01); bx((0, y - .27, 1.09), (6.1, .58, .045), 'enam', .008); g = np.random.default_rng(3)
        for i, x in enumerate(np.linspace(-1.9, 1.9, 9)): lat([(0, -.05), (.085, -.05), (.10, .08), (.106, .08), (.106, .072)], 'steelm', 40, (x, y - .28, 1.17)); b, f = sphere(50, 34); r = 1 + .12 * fb3(b * 3 + i, 4); poly('tub', b * r[:, None] * V(.092, .092, .055) + V(x, y - .28, 1.255), f, f'ice{i % 3}', rest=b * .09)
        P = np.array([(x, y - .35, 2.22 - .16 * math.sin(math.pi * ((x + 3) % 1.5) / 1.5)) for x in np.linspace(-3, 3, 90)]); poly('wr', *tube(P, .005, 8)[:2], 'black')
        for x in np.arange(-2.8, 2.9, .30): z = 2.18 - .16 * math.sin(math.pi * ((x + 3) % 1.5) / 1.5); b, f = sphere(16, 12); poly('bl', b * V(.022, .022, .030) + V(x, y - .35, z), f, 'lamp')
        area((-1.3, -1.5, 2.5), (0, 0, 1.5), .8, 62, (1.0, .82, .62)); area((1.5, .7, 2.3), (0, 0, 1.6), .7, 60, (.55, .80, 1.0)); area((0, -2.0, 1.3), (0, 0, 1.5), .8, 9, (1, .9, .8))
    def eater(s, who='dman', x=0, y=0, yaw=0, sd='r'): s.g = g = Guy(who, (x, y, 0), yaw); s.sd = sd; s.k9 = 1 if sd == 'l' else -1; look.S.frame_set(1); bpy.context.view_layer.update(); s.h9 = g.h / 1.75; s.mo = lambda dz=0, dy=0: g.w((0, -.115 + dy, 1.588 * s.h9 + dz)); rest_arm(g, 'l' if sd == 'r' else 'r'); return g
    def eat(s, K, cone_=None):
        """K: (time, distance of the cone from the mouth 0..1)"""
        g, k = s.g, s.k9; Q = []
        for t, u in K: tip_ = g.w((k * .03 * u, -.168 - .13 * u, 1.568 * s.h9 - .05 * u)); ax = V(k * -.10, .28 - .10 * u, .95); ax = ax / np.linalg.norm(ax); c = np.array(tip_) - ax * .165; w = Vector(c) + g.d((k * .075, .035, -.02)); Q.append((t, w, w + Vector(ax), g.w((k * .52, -.02, 1.10 * s.h9))))
        g.stick(s.sd, Q); g.grip(s.sd, 58, 34); s.L = cone_ or cone(); g.hold(s.sd, s.L, 0); return s.L
@shot
class z1(Shop):
    """a man, a cone, one big bite"""
    def build(s):
        s.shop(); g = s.eater(); s.eat([(0, 1.0), (.45, .8), (.95, .05), (1.25, 0), (1.97, .1)]); g.face(fkeys([(0, YUM), (.45, YUM), (.85, OPEN), (1.15, OPEN), (1.35, {**YUM, 'jawOpen': .12}), (1.97, YUM)])); g.pose([(0, {'head': (0, 0, 6)}, (0, 0, 0)), (.9, {'head': (6, 0, 0), 'neck_01': (4, 0, 0)}, (0, 0, 0)), (1.3, {'head': (9, 0, 0), 'neck_01': (5, 0, 0)}, (0, 0, 0)), (1.97, {'head': (2, 0, -4)}, (0, 0, 0))])
    def frame(s, t, d): s.set(t); m = np.array(s.mo()); take([(0, (m + V(-.62, -1.35, .02), m + V(0, 0, .02), 40), (m + V(-.20, -.86, .03), m + V(0, 0, .03), 42)), (.86, (m + V(.42, -.50, .0), m + V(0, 0, .0), 42), (m + V(.24, -.46, .03), m + V(0, 0, .03), 44))], t, d, 5, .004)
class Glassy(Shot):
    haze = {}; expo = -.05
    def head(s, tint=(.85, .62, .50), **k):
        matsz(); xskin(); AN.world(c=(.010, .012, .016), c2=(.045, .060, .085)); s.h = XHead('man', shell=tint, throat=False, **k); s.O = V(*s.h.O); O = s.O; area(tuple(O + V(-.55, -.55, .55)), tuple(O), .35, 9, (1.0, .88, .76)); area(tuple(O + V(.6, .35, .35)), tuple(O), .35, 11, (.55, .80, 1.0)); area(tuple(O + V(.1, .65, .1)), tuple(O), .4, 6, (1.0, .75, .55)); s.o = []
    def clr(s): [D.objects.remove(o) for o in s.o]; s.o = []
    def crystals(s, seed=1, n=230):
        """ice needles standing on the brain"""
        v = np.array([p.co for p in s.h.br.data.vertices]); c = v.mean(0); g = np.random.default_rng(seed); s.cr = []
        for i in g.choice(len(v), n, False): d = v[i] - c; d = d / np.linalg.norm(d) + g.normal(size=3) * .35; d /= np.linalg.norm(d); s.cr.append((v[i], d, g.uniform(.006, .022), g.uniform(0, 1), v[i][2]))
    def ice(s, k, off=None):
        L = []
        for p, d, l, ph, z in s.cr:
            u = cl(k * 1.6 - ph * .6)
            if u <= .02: continue
            q = p if off is None else p + d * off[0] * (.4 + ph) + V(0, 0, -off[1] * (.5 + ph)); L.append(tube(np.array([q - d * .002, q + d * l * u * .7, q + d * l * u]), [.0030 * u + .0006, .0022 * u + .0004, .0001], 6)[:2])
        if L: v, f = merge(L); s.o.append(poly('icec', v, f, 'frost', False))
@shot
class z2(Glassy):
    """and the brain freezes over"""
    def build(s): s.head(); s.crystals()
    def frame(s, t, d):
        s.clr(); O = s.O; k = ease((t - .10) / 1.0); s.ice(k * 1.05); s.h.glow('brain', (0, -.02, .02), .16, 0); j = .0016 * math.sin(60 * t) * cl((t - .3) * 3); L = [bolt(O + V(math.cos(a) * .06, math.sin(a) * .075, .03 + .02 * b), O + V(math.cos(a + .5) * .075, math.sin(a + .5) * .09, .06 * b), int(t * 20) * 3 + i, .0006, .006) for i, (a, b) in enumerate(np.random.default_rng(int(t * 20)).uniform(0, 6.28, (5, 2)) * V(1, .3))]; v, f = merge(L); s.o.append(poly('zz', v, f, 'cold9'))
        take([(0, (O + V(-.40, -.50, .10), O + V(j, -.01, -.005), 48), (O + V(.10, -.46, .12), O + V(j, -.02, .0), 54))], t, d, 9, .0008)
@shot
class z3(Shop):
    """one huge bite, and boom"""
    def build(s):
        s.shop(); g = s.eater(); s.eat([(0, .75), (.35, .05), (.62, -.05), (.95, .30), (1.2, .55), (1.97, .60)]); q = cone(1, 2, .75); g.hold(s.sd, q, 0); s.st = [s.L, q]; B9 = 1.12; g.face(fkeys([(0, OPEN), (.45, {**OPEN, 'jawOpen': 1.0}), (.68, {**CALM, 'jawOpen': .06, 'cheekPuff': .8}), (B9 - .05, {**CALM, 'cheekPuff': .6}), (B9 + .04, SHOCK), (B9 + .36, SHOCK), (B9 + .52, PAIN), (1.97, PAIN)])); g.pose([(0, {'head': (4, 0, 0)}, (0, 0, 0)), (.5, {'head': (12, 0, 0), 'neck_01': (6, 0, 0)}, (0, 0, 0)), (.9, {'head': (2, 0, 3)}, (0, 0, 0)), (B9, {'head': (2, 0, 0)}, (0, 0, 0)), (B9 + .08, {'head': (-11, 0, 0), 'neck_01': (-5, 0, 0)}, (0, .01, 0)), (1.6, {'head': (6, 4, -5), 'spine_03': (4, 0, 0)}, (0, 0, 0)), (1.97, {'head': (10, 5, 4), 'spine_03': (6, 0, 0)}, (0, 0, 0))])
    def frame(s, t, d):
        s.set(t); [setattr(o, 'hide_render', i != int(t > .56)) for i, q in enumerate(s.st) for o in q]; m = np.array(s.mo()); e = m + V(0, 0, .055); b = max(0, t - 1.12); k = math.exp(-b * 7) * (t > 1.12); sh = V(.010 * math.sin(90 * t), 0, .010 * math.sin(77 * t)) * k
        take([(0, (m + V(.36, -.60, -.02), m, 38), (m + V(.16, -.42, .0), m, 40)), (.95, (e + V(-.05, -.62, .02), e, 40), (e + V(.05, -.33, .03), e + V(0, 0, .015), 36))], t, d, 5, .004); look.S.camera.location += Vector(sh)
def hammer():
    k = link(D.objects.new('hm', None)); L = [poly('hd', *tube(np.array([(-.045, 0, 0), (-.030, 0, 0), (-.026, 0, 0), (.020, 0, 0), (.026, 0, 0), (.040, 0, 0)]), [.016, .016, .011, .011, .013, .013], 28)[:2], 'steelm'), poly('hh', *tube(np.array([(0, 0, .014), (0, 0, -.10), (0, 0, -.26)]), [.0075, .0085, .0105], 20)[:2], 'woodh')]; [setattr(o, 'parent', k) for o in L]; return k
@shot
class z4(Glassy):
    """as if somebody drove a nail into the forehead"""
    HIT = (.42, 1.02, 1.56)
    def build(s): s.head(); s.nl = lat([(0, 0), (.0004, 0), (.0022, .010), (.0024, .070), (.0062, .0705), (.0064, .0735), (0, .0737)], 'steelm', 28); s.hm = hammer(); s.p = s.O + V(.0, -.108, .020)
    def frame(s, t, d):
        s.clr(); n = sum(t >= h for h in s.HIT); u = [cl((t - h) / .05) for h in s.HIT]; dep = sum(u) * .015; A9 = RX(math.pi / 2 + .10); s.nl.matrix_world = T_(*(s.p + V(0, -.004 + dep * 1.0, 0))) @ A9; top = s.p + V(0, -.004 + dep - .0737, .0075); nx = next((h for h in s.HIT if h > t - .10), None); w = 1.0 if nx is None else cl(abs(t - nx) / (.16 if t < nx else .40)); w = w ** .8; s.hm.matrix_world = T_(*(top + V(0, -.045 - .0 * w, 0))) @ T_(0, 0, -.24) @ RX(.62 * w) @ T_(0, 0, .24) @ RZ(math.pi / 2)
        last = max([h for h in s.HIT if h <= t], default=None); q = t - last if last is not None else 9; k = math.exp(-q * 6); tip = s.p + V(0, dep, 0)
        if q < .5: g = np.random.default_rng(int(last * 100)); v, f = merge([tube(np.array([a, a + x * .006]), [.0010, .0002], 5)[:2] for x in g.normal(size=(40, 3)) for a in [top + V(0, .07 * 0, 0) + x * .35 * q + V(0, 0, -1.6 * q * q)]]); s.o.append(poly('sk', v, f, 'spk', False)); v, f = merge([bolt(tip, tip + V(math.cos(a) * .07, .05 + .03 * math.sin(3 * a), math.sin(a) * .05), int(t * 24) * 9 + i, .0007, .006) for i, a in enumerate(np.linspace(0, 6.28, 7)[:-1])]); s.o.append(poly('bz', v, f, 'hotr'))
        s.h.glow('brain', (0, -.075, .02), .035 + .03 * k, 1.8 * min(1, n) * (.35 + .65 * k)); O = s.O + V(.004 * math.sin(80 * t) * k, .004 * k, 0); take([(0, (O + V(-.62, -.40, .10), O + V(0, -.17, .0), 38), (O + V(-.50, -.50, .06), O + V(0, -.16, .005), 40)), (1.30, (O + V(.52, -.36, .08), O + V(0, -.14, .015), 40), (O + V(.40, -.42, .11), O + V(0, -.12, .015), 42))], t, d, 9, .001)
@shot
class z5(Glassy):
    """but the brain never froze: the ice bursts off, warm and pink underneath"""
    def build(s): s.head(); s.crystals(1, 260)
    def frame(s, t, d):
        s.clr(); O = s.O; b = .62; q = max(0, t - b); s.ice(1.05, (.62 * q, 1.4 * q * q)) if q < 1.2 else None; s.h.glow('brain', (0, -.01, .0), .05 + .10 * outq(q / .5), .35 * outq(q / .4) * (1 + .25 * math.sin(7 * t))); j = .0012 * math.sin(70 * t) * (t < b) * cl(t * 3); k = math.exp(-q * 7) * (t > b); take([(0, (O + V(.12, -.46, .13), O + V(j, -.02, .0), 48), (O + V(.24, -.40, .10), O + V(j, -.02, .0), 50)), (1.25, (O + V(-.34, -.36, .06), O + V(0, -.01, .0), 50), (O + V(-.12, -.42, .10), O + V(0, -.02, .0), 54))], t, d, 9, .0008 + .004 * k)
@shot
class z6(Glassy):
    """a thermometer in the brain: thirty seven, not moving"""
    def build(s):
        s.head(); s.A = s.O + V(-.035, -.085, .035); dx = V(-.42, -.70, .58); s.dx = dx / np.linalg.norm(dx); q = Vector(s.dx).to_track_quat('Z', 'Y').to_matrix().to_4x4(); s.q = q; s.T = [lat([(0, -.004), (.0055, 0), (.0075, .008), (.0075, .20), (.004, .206), (0, .207)], 'glassm9' if False else 'pane', 40), lat([(0, 0), (.0040, .002), (.0040, .010), (.0016, .014), (.0016, .112), (0, .112)], 'hotr', 24)]
        s.bd = bx((0, 0, 0), (.030, .0022, .150), 'enam', .002); s.tk = []; [s.tk.append(bx((0, 0, 0), (.007 if i % 5 else .012, .0012, .0011), 'black', .0002)) for i in range(16)]
    def frame(s, t, d):
        s.clr(); u = outq((t - .05) / .35); M0 = T_(*(s.A + s.dx * (.12 * (1 - u) - .012))) @ s.q; [setattr(o, 'matrix_world', M0) for o in s.T]; O = s.O; s.bd.matrix_world = M0 @ T_(.0, .012, .105); [setattr(o, 'matrix_world', M0 @ T_(.010, .0104, .045 + .008 * i)) for i, o in enumerate(s.tk)]; s.h.glow('brain', (-.03, -.07, .03), .07, .30 * (1 + .3 * math.sin(6 * t))); c = s.A + s.dx * .09; take([(0, (O + V(-.10, -.62, .20), O + V(-.03, -.10, .05), 46), (O + V(-.20, -.48, .20), c + V(.02, .02, -.02), 50))], t, d, 9, .0008)
# ---------- inside the mouth, centimetres. front teeth at y = 0, throat at y = 7
class Mouth(Shot):
    haze = None; expo = .45
    def mouth(s):
        matsz(); xskin(); dark((.030, .008, .008), 1.0)
        def wet(name, c0, c1, sc, dist): m, n = look.new(name); v = coord(n, 'rest'); a = n.noise(v, sc * .35, 5, .62, .4); c = n.mix(n.ramp(a, .32, .68), c0, c1); vo = n.ramp(n.m('ABSOLUTE', n.m('SUBTRACT', n.noise(v, sc * .5, 5, .6, 1.3), .5)), .022, 0); c = n.mix(n.m('MULTIPLY', vo, .45), c, (.42, .03, .035)); va = n('ShaderNodeValue'); va.name = 'cold'; c = n.mix(n.m('MULTIPLY', va.outputs[0], n.attr('fr')), c, (.62, .80, .95)); b = n('ShaderNodeBsdfPrincipled', i={'Specular IOR Level': .55, 'Coat Weight': .6, 'Coat Roughness': .10, 'Subsurface Weight': .5, 'Subsurface Radius': (1, .3, .2), 'Subsurface Scale': .2}); n.link(c, b.inputs['Base Color']); n.link(n.ramp(n.noise(v, sc, 3), .3, .7, .22, .42), b.inputs['Roughness']); bp = n('ShaderNodeBump', i={'Strength': .6, 'Distance': dist}); n.link(n.noise(v, sc * 2.2, 5, .65), bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); kit.out(n, b.outputs[0], False)
        wet('pal', (.78, .34, .30), (.64, .22, .20), 5, .03); wet('tong', (.66, .22, .20), (.50, .13, .13), 9, .06); wet('gum', (.72, .26, .24), (.60, .18, .18), 5, .03); m, n = look.new('tooth'); v = coord(n, 'rest'); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .22, 'Specular IOR Level': .55, 'Subsurface Weight': .5, 'Subsurface Radius': (1, .8, .5), 'Subsurface Scale': .12}); n.link(n.mix(n.noise(v, 2.0, 4), (.80, .72, .56), (.70, .59, .41)), b.inputs['Base Color']); kit.out(n, b.outputs[0], False)
        U, Y = np.meshgrid(np.linspace(-1, 1, 220), np.linspace(0, 8.5, 260)); s.U, s.Y = U, Y; w = 2.75 * np.sqrt(np.clip(1 - ((3.6 - np.minimum(Y, 3.6)) / 3.75) ** 2, .0, 1)) + .10; s.w = w; X = U * w; hz = 1.75 * (1 - np.abs(U) ** 2.6) * np.clip(Y / 1.7, 0, 1) ** .6 * (1 - .32 * np.clip((Y - 5) / 3, 0, 1)); rug = .14 * np.maximum(0, np.sin((Y + .45 * np.abs(U) + .15 * pn(X * 1.2, Y)) * 6.0)) ** 1.5 * np.exp(-((Y - 1.7) / 1.0) ** 2) * np.clip(np.abs(U) * 9, 0, 1) * (1 - np.abs(U) ** 4); mid = .10 * np.exp(-(X / .10) ** 2) * (Y < 5.5); s.Z = 1.0 + hz - rug - mid + .03 * fb(X * 1.6, Y * 1.6, 3); s.X9 = X; s.pal = poly('pala', np.stack([X, Y, s.Z], -1).reshape(-1, 3), grid(220, 260)[:, ::-1], 'pal', tags={'fr': np.zeros(U.size)})
        for up, z0, sg in ((1, 1.0, -1), (0, -1.55, 1)):
            a = np.linspace(-1, 1, 15)[:-1] + 1 / 14
            for q in a:
                th = q * 1.42; y = 3.6 - 3.9 * math.cos(th) * (1 if up else .95) if abs(q) < .55 else 3.6 - 3.9 * math.cos(.55 * 1.42) + (abs(q) - .55) * 7.4; x = math.copysign((2.95 if up else 2.75) * math.sin(min(abs(th), .55 * 1.42 + .0)) / math.sin(.55 * 1.42) * (.93 if abs(q) < .55 else 1 + .10 * (abs(q) - .55)), q); big_ = abs(q) > .5; b, f = sphere(36, 26); p = np.sign(b) * np.abs(b) ** (.62 if big_ else .72); sz = V(.52, .52, .62) if big_ else V(.44, .26, .72); p = p * sz; p[:, 2] += (.10 * np.sin(p[:, 0] * 9) * np.cos(p[:, 1] * 9)) * big_ * (p[:, 2] * sg > 0); poly('tt', p @ np.array(RZ(th * .9 if not big_ else 0).to_3x3()).T + V(x, y, z0 + sg * .32), f, 'tooth')
            th = np.linspace(-1.42, 1.42, 80); P = np.array([(math.copysign((2.98 if up else 2.78) * min(1, math.sin(abs(t_)) / math.sin(.78)), t_), max(3.6 - 3.9 * math.cos(t_), -.3) if abs(t_) < .78 else 3.6 - 3.9 * math.cos(.78) + (abs(t_) - .78) * 5.2, z0 - sg * .22) for t_ in th]); poly('gm', *tube(P, .52, 26)[:2], 'gum', tags={'fr': np.zeros(len(tube(P, .52, 26)[0]))})
        b, f = sphere(60, 40); poly('chk', b * V(4.3, 7.4, 4.0) + V(0, 4.4, -.1), f[:, ::-1] if isinstance(f, np.ndarray) else [x[::-1] for x in f], 'gum', tags={'fr': np.zeros(len(b))}).visible_shadow = False; b, f = sphere(26, 18); poly('uv', b * V(.38, .34, .8) + V(0, 7.4, .9), f, 'pal', tags={'fr': np.zeros(len(b))}); s.tb = sphere(140, 100); s.tg = None
        cuts = D.objects['chk']; me = cuts.data; import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[v_ for v_ in bm.verts if v_.co.y < .2 and -1.5 < v_.co.z < 1.0], context='VERTS'); bm.to_mesh(me); bm.free(); area((-1.8, -4.5, 2.2), (0, 3, .5), 1.6, 380, (1, .90, .80)); area((2.2, -3.4, -1.0), (0, 3, 1.5), 1.4, 300, (.78, .88, 1.0)); s.pl = point((-.4, -.9, .1), .5, 330, (1, .86, .76)); s.pf = point((-1.75, -1.3, -.5), .4, 260, (1, .92, .86))
    def tongue(s, up_=0.0, t=0.0):
        """up_ 0: lying in the mouth, 1: pressed to the palate"""
        if s.tg: D.objects.remove(s.tg)
        b, f = s.tb; v = b * V(2.15, 3.4, .85); gro = .16 * np.exp(-(v[:, 0] / .22) ** 2) * (b[:, 2] > 0); v[:, 2] -= gro; v += V(0, 4.4, -1.35); lift = np.exp(-((v[:, 1] - 2.7) / 1.9) ** 2); v[:, 2] += up_ * lift * 2.55 + .06 * np.sin(1.3 * v[:, 1] - 4 * t); v[:, 0] *= 1 + .05 * up_; g = np.random.default_rng(1); s.tg = poly('tng', v, f, 'tong', rest=b * 3, tags={'fr': np.zeros(len(b))})
    def frost(s, r, k=1.0, melt=0.0):
        d = np.sqrt((s.X9 / 1.15) ** 2 + ((s.Y - 2.5) / 1.35) ** 2); n = .30 * fb(s.X9 * 2.6, s.Y * 2.6, 4); f = np.clip((r - d - n) / .22, 0, 1) * np.clip((d + n - melt) / .25 if melt else 1, 0, 1); s.pal.data.attributes['fr'].data.foreach_set('value', f.astype(np.float32).ravel()); s.pal.data.update(); M['pal'].node_tree.nodes['cold'].outputs[0].default_value = k; s.fr9 = f
    def spikes(s, seed=3, n=260):
        g = np.random.default_rng(seed); L = []; i, j = g.integers(0, 260, n * 3), g.integers(0, 220, n * 3); ok = s.fr9[i, j] > .5
        for a, b in list(zip(i[ok], j[ok]))[:n]: p = V(s.X9[a, b], s.Y[a, b], s.Z[a, b]); d = V(g.normal() * .35, g.normal() * .35, -1); d /= np.linalg.norm(d); l = g.uniform(.05, .26) * s.fr9[a, b]; L.append(tube(np.array([p + V(0, 0, .02), p + d * l * .6, p + d * l]), [.034, .022, .001], 6)[:2])
        return L
@shot
class z7(Mouth):
    """into the mouth, up to its roof"""
    def build(s): s.mouth(); s.frost(0)
    def frame(s, t, d): s.tongue(.0 + .06 * math.sin(3 * t), t); u = ease(t / 1.25); a = V(.3, -7.5, -.3); b = V(-.25, .55, -.10); p = a * (1 - u) + b * u; q = V(0, 3.0, .2) * (1 - u) + V(0, 3.2, 2.2) * u; cam(p + hand(t, .015) + V(.35 * cl(t - 1.1), .3 * cl(t - 1.1), 0), q, 30 - 6 * u, None, 9)
@shot
class z8(Mouth):
    """the cold touches it and frost shoots across"""
    def build(s): s.mouth(); b, f = sphere(120, 80); r = 1 + .13 * fb3(b * 3.0 + 2, 5); s.ic = poly('icb', b * r[:, None] * V(1.25, 1.5, 1.0), f, 'iceb', rest=b * 1.3); s.o = []
    def frame(s, t, d):
        [D.objects.remove(o) for o in s.o]; s.o = []; k = outq(t / .32); s.tongue(.25 * k, t); s.ic.location = (0, -2.6 + 4.9 * k, .10 + .98 * k - .25 * max(0, t - .5)); s.ic.rotation_euler = (.6 * k, 0, .2); s.frost(2.4 * outq((t - .26) / .55), 1); L = s.spikes() if t > .30 else []
        if L: v, f = merge(L); s.o.append(poly('spi', v, f, 'frost', False))
        take([(0, (V(-1.9, -.3, -.55), V(.1, 2.6, 1.6), 24), (V(-1.2, .3, -.35), V(.1, 2.9, 1.9), 24))], t, d, 9, .02)
class Ves(Inside):
    expo = .15
    def ves(s, seed=5):
        s.tissue(4.4, 34, seed); matsz(); s.o = []; y = np.linspace(-6, 32, 220); s.y = y; s.V = [(s.wx(y) + np.stack([1.75 * math.cos(a) + .5 * np.sin(.35 * y + i), 0 * y, 1.75 * math.sin(a) + .4 * np.cos(.42 * y + 2 * i)], -1), r) for i, (a, r) in enumerate(((.7, .80), (2.6, .72), (4.6, .90)))]; s.A = area((0, -4, 3.0), (0, 10, 0), 2.5, 800, (1, .88, .80)); area((0, 13, 3.4), (0, 9, 0), 2, 900, (.62, .78, 1.0)); s.p1 = point((0, 5, .2), .3, 200, (1, .6, .4)); g = np.random.default_rng(3); s.rb = [(int(g.integers(3)), g.uniform(-6, 30), g.uniform(0, 6.3), g.uniform(.1, .8), g.uniform(0, 6.3)) for _ in range(330)]
    def tubes_(s, rr, mat='ves'): s.o += [poly('ve', *tube(P, r, 40)[:2], mat) for (P, _), r in zip(s.V, rr)]
@shot
class z9(Ves):
    """the little vessels clench in the cold"""
    def build(s): s.ves()
    def frame(s, t, d):
        [D.objects.remove(o) for o in s.o]; s.o = []; y = s.y; R_ = []
        for i, (P, r) in enumerate(s.V): k = ease((t - .35 - .14 * i) / .5); w = np.exp(-((y - (6.5 + 1.3 * i)) / 5.5) ** 2); R_.append(r * (1 + .07 * np.sin(1.6 * y - 15 * t) * (1 - k)) * (1 - .78 * k * w))
        s.tubes_(R_); g = np.random.default_rng(2); L = []; k = outq((t - .15) / 1.1)
        for _ in range(230):
            i, j = int(g.integers(3)), int(g.uniform(30, 130)); a = g.uniform(0, 6.3); P = s.V[i][0][j]; n = V(math.cos(a), g.normal() * .2, math.sin(a)); u = cl(k * 1.7 - g.uniform(0, .7)); l = g.uniform(.12, .45) * u; e = P + n * R_[i][j] * .96
            if u > .03: L.append(tube(np.array([e, e + n * l * .6, e + n * l]), [.055 * u, .035 * u, .002], 6)[:2])
        if L: v, f = merge(L); s.o.append(poly('icv', v, f, 'frost', False))
        s.p1.data.color = (1 - .6 * k, .6 + .15 * k, .4 + .6 * k); take([(0, (V(-.6, -4.6, .6), V(.6, 5, .1), 24), (V(.9, -1.6, .2), V(.9, 7, .1), 26))], t, d, 8, .03)
@shot
class z10(Ves):
    """then all at once they open and the blood rushes"""
    def build(s): s.ves()
    def frame(s, t, d):
        [D.objects.remove(o) for o in s.o]; s.o = []; y = s.y; R_ = []; b = .55
        for i, (P, r) in enumerate(s.V): q = t - b - .05 * i; k = 0 if q < 0 else 1 - math.exp(-q * 9) * math.cos(15 * q); w = np.exp(-((y - (6.5 + 1.3 * i)) / 5.5) ** 2); R_.append(r * (1 - .78 * w * (1 - k) + .55 * k * w) * (1 + .09 * np.sin(1.4 * y - 24 * t) * k))
        s.tubes_(R_, 'xs' if t > b else 'ves'); L = []
        if t > b:
            for i, y0, a, q, ph in s.rb:
                yy = (y0 + 6 + 26 * (t - b)) % 36 - 6; j = int(np.interp(yy, y, range(220))); P = s.V[i][0][j]; R9_ = R_[i][j] * q * .85; c = P + V(math.cos(a) * R9_, 0, math.sin(a) * R9_); b9, f = sphere(14, 9); rr = np.hypot(b9[:, 0], b9[:, 1]); dsc = b9 * V(.17, .17, .17) * np.c_[np.ones(len(b9)), np.ones(len(b9)), .22 + .30 * rr ** 2]; L.append((dsc @ np.array(Euler((ph + 7 * t, a, ph)).to_matrix()).T + c, f))
            v, f = merge(L); s.o.append(poly('rbc', v, f, 'ves'))
        k = math.exp(-max(0, t - b) * 5) * (t > b); s.p1.data.energy = 200 + 160 * k; take([(0, (V(.9, -1.6, .2), V(.9, 7, .1), 26), (V(.3, -2.6, .3), V(.7, 6, .1), 24)), (b, (V(.2, -3.4, .4), V(.7, 6, .1), 22), (V(-.9, .6, .9), V(.2, 8, -.1), 22))], t, d, 9, .03 + .16 * k)
class Nerv(Glassy):
    """glass head with one big nerve: a branch to the forehead, branches to the mouth, one trunk to the brain"""
    def nv(s):
        s.head(); nerve('nfor', (.80, .70, .42), (1.0, .10, .03)); nerve('nmou', (.80, .70, .42), (.10, .55, 1.0)); X = s.h.X; s.lf = s.lm = 0
        for sd in (1, -1):
            m = V(sd, 1, 1); _, s.lf = wire('nf', np.array([(.016, -.106, .040), (.020, -.103, .012), (.022, -.088, -.012), (.022, -.055, -.036), (.024, -.024, -.052), (.012, .004, -.052)]) * m, [.0010, .0018, .0026, .0032, .0038, .0040], 'nfor', X, 14, 90); _, s.lm = wire('nm', np.array([(.006, -.088, -.096), (.012, -.066, -.090), (.018, -.044, -.080), (.024, -.024, -.055), (.012, .004, -.052)]) * m, [.0010, .0018, .0028, .0038, .0040], 'nmou', X, 14, 90)
            for k in range(3): wire('nb', np.array([(.020, -.103, .012), (.028 + .010 * k, -.098 + .006 * k, .030 + .010 * k), (.030 + .016 * k, -.090 + .012 * k, .052 + .006 * k)]) * m, [.0014, .0010, .0004], 'nfor', X, 8, 30); wire('nc', np.array([(.012, -.066, -.090), (.016 + .004 * k, -.074 + .012 * k, -.094), (.020 + .003 * k, -.080 + .014 * k, -.097)]) * m, [.0012, .0008, .0003], 'nmou', X, 8, 30)
        setv('ntri', 'p0', -1); setv('ntri', 'amp', 0)
    def halos(s, kf, km):
        c = look.S.camera
        if not hasattr(s, 'h1'): s.h1 = halo('hf', tuple(s.h.X((0, -.112, .025))), .05, (1.0, .10, .03), 1, (0, -1, 0)); s.h2 = halo('hm', tuple(s.h.X((0, -.095, -.092))), .05, (.15, .55, 1.0), 1, (0, -1, 0))
        aim(s.h1, tuple(s.h.X((0, -.112, .025))), .062, tuple(c.location)); aim(s.h2, tuple(s.h.X((0, -.100, -.092))), .050, tuple(c.location)); setv('hf', 'k', kf); setv('hm', 'k', km)
@shot
class z11(Nerv):
    """the cold is in the mouth, the pain is up in the forehead"""
    def build(s): s.nv()
    def frame(s, t, d):
        s.clr(); O = s.O; p = (.5 + .5 * math.sin(11 * t)) ** 2; take([(0, (O + V(-.40, -.46, .02), O + V(0, -.05, .01), 46), (O + V(-.30, -.48, .04), O + V(0, -.06, .015), 50)), (1.38, (O + V(-.42, -.38, -.10), O + V(0, -.06, -.065), 48), (O + V(-.26, -.42, -.08), O + V(0, -.06, -.06), 52))], t, d, 9, .0008); a = t < 1.38; s.halos(2.4 * (.35 + .65 * p) * (1 if a else .25), .4 + 1.6 * (not a)); s.h.glow('brain', (0, -.08, .02), .03, .9 * p * a); setv('nfor', 'p0', (t * .30) % .20 if a else -1); setv('nfor', 'lit', .3); setv('nfor', 'amp', 1.2); setv('nmou', 'p0', -1 if a else ((t - 1.38) * .22) % .16); setv('nmou', 'lit', .4); setv('nmou', 'amp', 1.2)
@shot
class z12(Nerv):
    """one big nerve serves both, and both wires end in one trunk"""
    def build(s): s.nv()
    def frame(s, t, d):
        s.clr(); O = s.O; a, b = 1.80, 2.62; setv('nmou', 'p0', s.lm * 1.1 * ease((t - a) / .7) if t > a else -1); setv('nmou', 'lit', 1); setv('nmou', 'amp', 1.4); setv('nfor', 'p0', s.lf * 1.1 * ease((t - b) / .7) if t > b else -1); setv('nfor', 'lit', 1); setv('nfor', 'amp', 1.4); q = .20 * ease((t - .30) / .9); setv('ntri', 'p0', q if t < a else -1); setv('ntri', 'lit', .9 if t < a else 0); setv('ntri', 'amp', 1.2 * (t < a + .2)); T9 = O + V(.0, -.022, -.05)
        take([(0, (O + V(-.52, -.10, .02), O + V(0, -.04, -.03), 46), (O + V(-.42, -.22, -.02), O + V(0, -.045, -.04), 52)), (1.55, (O + V(-.30, -.40, -.12), O + V(0, -.06, -.075), 50), (O + V(-.38, -.32, -.06), O + V(0, -.055, -.05), 48)), (2.62, (O + V(-.36, -.36, .10), O + V(0, -.07, .0), 48), (O + V(-.44, -.14, .02), T9, 54))], t, d, 9, .0008); s.halos(1.6 * cl((t - b) * 4), 1.5 * cl((t - a) * 4))
@shot
class z13(Nerv):
    """the alarm reaches the brain, and it points at the wrong place"""
    def build(s): s.nv(); s.al = point(tuple(s.h.X((-.10, -.03, .06))), .06, 0, (1.0, .10, .04))
    def frame(s, t, d):
        s.clr(); O = s.O; a = .55; m = 1.90; p = (.5 + .5 * math.cos(2 * math.pi * 3.0 * (t - a))) ** 1.5 * (t > a); setv('nmou', 'p0', s.lm * 1.2 * cl(t / a)); setv('nmou', 'lit', 1); setv('nmou', 'amp', 1.5); s.h.glow('brain', (0, -.005, -.02), .03 + .10 * outq((t - a) / .5), 1.7 * p); s.al.data.energy = 7 * p; w = (t - m) * 5.5; f_ = t > m and int(w) % 2 == 0 if t < m + .75 else t > m; setv('nfor', 'p0', s.lf * (1 - .0) if f_ else -1); setv('nfor', 'lit', 1); setv('nfor', 'amp', 1.6)
        g = np.random.default_rng(int(t * 20)); L = [bolt(O + V(*(x := g.normal(size=3)) / np.linalg.norm(x) * V(.055, .075, .045)), O + V(*(y_ := x + g.normal(size=3) * .5) / np.linalg.norm(y_) * V(.056, .076, .046)), int(t * 20) * 7 + i, .0006, .005) for i in range(7)] if t > a else []
        if L: v, f = merge(L); s.o.append(poly('zz', v, f, 'puls'))
        take([(0, (O + V(-.42, -.24, -.08), O + V(0, -.05, -.05), 48), (O + V(-.38, -.30, .10), O + V(0, -.01, .0), 50)), (1.85, (O + V(-.24, -.46, .02), O + V(0, -.05, -.02), 44), (O + V(-.08, -.47, .05), O + V(0, -.07, .0), 48))], t, d, 9, .0008 + .001 * p); s.halos(2.6 * bool(f_) * (.6 + .4 * math.sin(16 * t)), 1.4 * (not f_))
@shot
class z14(Shop):
    """two researchers with cones, arguing"""
    def build(s):
        s.shop(1.7); plain('coat', (.74, .74, .71), .85, (.66, .66, .63), 300, .4, .0006); s.G = []
        for i, (nm, x, yw, sd) in enumerate((('dafm', -.40, 48, 'r'), ('dold', .40, -48, 'l'))):
            g = s.eater(nm, x, .15, yw, sd); K = [(k_ * .36, .95 + .25 * ((k_ + i) % 2)) for k_ in range(12)]; s.eat(K, cone(1, 2, .3 * i, 3 + i, i)); o = 'l' if sd == 'r' else 'r'; k = 1 if o == 'l' else -1; h = g.h / 1.75; g.arm(o, [(q * .36, g.w((k * (.30 + .10 * ((q + i) % 2)), -.34 - .08 * ((q + i) % 2), (1.16 + .20 * ((q + i) % 2)) * h)), g.d((k * .1, -.8, .6)), g.d((-k * .5, .1, .8)), g.w((k * .55, .1, .95 * h))) for q in range(12)]); g.grip(o, 12, 6)
            A9 = {**CALM, 'browDownLeft': .8, 'browDownRight': .8, 'jawOpen': .45, 'mouthSmileLeft': 0, 'mouthSmileRight': 0}; B9 = {**A9, 'jawOpen': .06, 'mouthPressLeft': .5, 'mouthPressRight': .5}; K = []
            for q in range(34): tk = (q * .115 % 2.0 < 1.0) == (i == 0); K.append((q * .115, {**(A9 if q % 2 == 0 and tk else B9), 'jawOpen': (.55 if q % 4 == 0 else .34) if q % 2 == 0 and tk else .05}))
            g.face(fkeys(K)); g.pose([(q * .36, {'spine_03': (3 + 4 * ((q + i) % 2), 0, 0), 'neck_01': (4 * (i == 0), 0, 18 * (i == 0)), 'head': (4 * (-1) ** (q + i) + 10 * (i == 0), 0, 5 * (-1) ** q + 22 * (i == 0))}, (0, 0, 0)) for q in range(12)]); s.G.append(g)
    def frame(s, t, d): s.set(t); m = V(0, .10, 1.52); take([(0, (V(-.55, -1.95, 1.46), m + V(0, 0, -.02), 36), (V(.25, -1.65, 1.50), m, 38)), (1.90, (V(.55, -.95, 1.62), V(-.28, .10, 1.60), 40), (V(.35, -.90, 1.60), V(-.30, .10, 1.60), 42)), (2.90, (V(-.55, -.95, 1.60), V(.28, .10, 1.58), 40), (V(-.35, -.90, 1.58), V(.30, .10, 1.58), 42))], t, d, 5, .006)
@shot
class z15(Shop):
    """hand on the forehead, then the idea"""
    def build(s):
        s.shop(); g = s.eater(); s.eat([(0, 1.3), (1.0, 1.35), (2.4, 1.25), (3.34, 1.3)], cone(1, 2, .75)); h = s.h9; g.arm('l', [(0, g.w((.150, -.315, 1.60 * h)), g.d((-.95, .02, .22)), g.d((0, 1, .1)), g.w((.50, -.18, 1.32 * h))), (1.3, g.w((.150, -.32, 1.595 * h)), g.d((-.95, .02, .22)), g.d((0, 1, .1)), g.w((.50, -.18, 1.32 * h))), (1.75, g.w((.24, -.28, 1.50 * h)), g.d((0, -.2, 1)), g.d((-1, 0, 0)), g.w((.46, .0, 1.05 * h))), (3.34, g.w((.24, -.29, 1.52 * h)), g.d((0, -.2, 1)), g.d((-1, 0, 0)), g.w((.46, .0, 1.05 * h)))]); g.fingers('l', dict(index=18, middle=20, ring=24, pinky=28, thumb=16)); g.fingers('l', dict(index=18, middle=20, ring=24, pinky=28, thumb=16), 1.3); g.fingers('l', dict(index=2, middle=78, ring=82, pinky=84, thumb=40), 1.72)
        ID = {**CALM, 'browInnerUp': .8, 'browOuterUpLeft': .9, 'browOuterUpRight': .9, 'eyeWideLeft': .5, 'eyeWideRight': .5, 'mouthSmileLeft': .7, 'mouthSmileRight': .7}; g.face(fkeys([(0, PAIN), (1.25, PAIN), (1.55, ID), (2.3, ID), (2.6, {**ID, 'jawOpen': .5}), (3.34, {**ID, 'jawOpen': .62})])); g.pose([(0, {'head': (14, 6, 6), 'spine_03': (8, 0, 0)}, (0, 0, 0)), (.6, {'head': (15, 7, -4), 'spine_03': (9, 0, 0)}, (0, 0, 0)), (1.25, {'head': (13, 5, 5), 'spine_03': (8, 0, 0)}, (0, 0, 0)), (1.6, {'head': (-4, 0, 0)}, (0, 0, 0)), (2.4, {'head': (-3, 0, 3)}, (0, 0, 0)), (3.34, {'head': (-10, 0, 0)}, (0, 0, 0))])
    def frame(s, t, d): s.set(t); m = np.array(s.mo()); e = m + V(0, 0, .06); take([(0, (e + V(-.45, -1.05, .04), e, 40), (e + V(-.18, -.80, .02), e, 42)), (1.45, (e + V(.45, -1.0, -.02), e + V(.05, 0, 0), 38), (e + V(.25, -.90, .0), e + V(.04, 0, 0), 40)), (2.35, (m + V(.12, -.60, -.03), m, 40), (m + V(.02, -.24, -.02), m + V(0, 0, .0), 40))], t, d, 5, .004)
@shot
class z16(Mouth):
    """the tongue presses up and the frost melts"""
    def build(s): s.mouth(); s.o = []; g = np.random.default_rng(6); s.dr = [(g.uniform(-1.6, 1.6), g.uniform(1.1, 4.4), g.uniform(.05, .13), g.uniform(1.0, 2.6)) for _ in range(60)]
    def frame(s, t, d):
        [D.objects.remove(o) for o in s.o]; s.o = []; k = ease((t - .10) / .8); s.tongue(k * (1 - .10 * math.sin(5 * t) * (t > .9)), t); me = outq((t - 1.0) / 1.5); s.frost(2.4, 1 - .55 * me, 2.7 * me); s.pl.data.energy = 230 + 240 * me; s.pl.data.color = (1, .62 - .1 * me, .40); L = [q for i, q in enumerate(s.spikes()) if i / 260 > me * 1.1]
        for x, y, r, t0 in s.dr:
            u = t - t0
            if u > 0: i, j = int(np.interp(y, s.Y[:, 0], range(260))), int(np.interp(x / s.w[int(np.interp(y, s.Y[:, 0], range(260))), 0], np.linspace(-1, 1, 220), range(220))); z = s.Z[i, j] - .06 - (max(0, u - .35) ** 2) * 9; b, f = sphere(12, 8); L.append((b * V(r, r, r * 1.3) + V(x, y, z), f)) if z > -.2 else 0
        if L: v, f = merge(L); s.o.append(poly('spi', v, f, 'frost', False))
        take([(0, (V(-1.9, .35, -.25), V(.3, 3.0, .6), 21), (V(-1.4, .55, -.05), V(.2, 2.9, 1.2), 21)), (1.20, (V(2.0, .55, .35), V(-.2, 2.9, 1.9), 22), (V(1.3, .35, .25), V(-.1, 2.8, 2.0), 22))], t, d, 9, .012)
@shot
class z17(Shop):
    """next time, slowly"""
    def build(s):
        s.shop(); g = s.eater(); s.eat([(0, .8), (.7, .42), (1.3, .30), (1.7, .34), (2.29, .55)]); SL = {**CALM, 'eyeSquintLeft': .4, 'eyeSquintRight': .4, 'mouthSmileLeft': .5, 'mouthSmileRight': .5}; g.face(fkeys([(0, SL), (.7, SL), (1.15, {**SL, 'jawOpen': .16, 'tongueOut': .8, 'mouthFunnel': .2}), (1.65, {**SL, 'jawOpen': .14, 'tongueOut': .7}), (1.9, YUM), (2.29, {**YUM, 'eyeBlinkLeft': 1, 'eyeBlinkRight': 1})])); g.pose([(0, {'head': (0, 0, 8)}, (0, 0, 0)), (1.2, {'head': (8, 3, 2)}, (0, 0, 0)), (1.65, {'head': (2, -2, 0)}, (0, 0, 0)), (2.29, {'head': (-3, 0, -6)}, (0, 0, 0))])
    def frame(s, t, d): s.set(t); m = np.array(s.mo()); take([(0, (m + V(.55, -1.10, .05), m + V(0, 0, .02), 42), (m + V(.30, -.76, .03), m + V(0, 0, .02), 44))], t, d, 5, .003)
@shot
class z18(Shop):
    """just kidding: gone in a second, and it is back"""
    def build(s):
        s.shop(); g = s.eater(); K = [(0, .5)] + [(.42 + .13 * i, (-.05 if i % 2 else .22)) for i in range(9)] + [(1.70, .9), (2.6, 1.1)]; L = s.eat(K); s.st = [L]
        for b in (.45,): q = cone(1, 2, b); g.hold(s.sd, q, 0); s.st.append(q)
        q = cone(1, 1); g.hold(s.sd, q, 0); s.st.append(q); q = [lat([(.004, -.085), (.010, -.070), (.026, .030), (.0265, .034), (.024, .034), (.008, -.066)], 'waf', 64)]; g.hold(s.sd, q, 0); s.st.append(q)
        F_ = [(0, {**YUM, 'eyeBlinkLeft': 1}), (.20, {**YUM, 'eyeBlinkLeft': 1}), (.34, YUM)] + [(.42 + .13 * i, {**OPEN, 'jawOpen': .95 if i % 2 else .15, 'eyeWideLeft': .5, 'eyeWideRight': .5}) for i in range(9)] + [(1.62, {**CALM, 'cheekPuff': 1}), (1.85, {**CALM, 'cheekPuff': .8}), (1.93, SHOCK), (2.18, SHOCK), (2.34, PAIN), (2.7, PAIN)]; g.face(fkeys(F_)); g.pose([(0, {'head': (0, 0, 5)}, (0, 0, 0))] + [(.42 + .13 * i, {'head': (12 if i % 2 else 3, 0, 4 * (-1) ** (i // 2))}, (0, 0, 0)) for i in range(9)] + [(1.75, {'head': (0, 0, 0)}, (0, 0, 0)), (1.90, {'head': (0, 0, 0)}, (0, 0, 0)), (1.98, {'head': (-10, 0, 0)}, (0, 0, 0)), (2.35, {'head': (12, 6, -5), 'spine_03': (6, 0, 0)}, (0, 0, 0)), (2.7, {'head': (13, 6, 4), 'spine_03': (7, 0, 0)}, (0, 0, 0))])
    def frame(s, t, d):
        s.set(t); n = 0 if t < .50 else min(3, 1 + int((t - .50) / .34)); [setattr(o, 'hide_render', i != n) for i, q in enumerate(s.st) for o in q]; m = np.array(s.mo()); e = m + V(0, 0, .055); take([(0, (m + V(-.40, -.90, .03), m + V(0, 0, .02), 42), (m + V(-.14, -.58, .02), m + V(0, 0, .01), 42)), (1.72, (e + V(.05, -.75, .02), e, 40), (e + V(0, -.36, .02), e + V(0, 0, .01), 38))], t, d, 5, .005 + .012 * math.exp(-abs(t - 1.95) * 9))
SY.SHOTS[:] = SHOTS
if __name__ == '__main__':
    src = open(R9 + '/sylv/film.py').read(); exec(compile(src[src.index("    O, WD, SMP, job"):].replace('\n    ', '\n')[4:], 'main', 'exec'))
