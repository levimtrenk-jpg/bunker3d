# why do fingers wrinkle in water.  python3 film.py OUT WIDTH SAMPLES JOB/N "shots" [still]
import os, sys, math, json, importlib.util; D9 = os.path.dirname(os.path.abspath(__file__)); R9 = os.path.dirname(D9)
_s = importlib.util.spec_from_file_location('marb', R9 + '/marble/film.py'); MB = importlib.util.module_from_spec(_s); sys.modules['marb'] = MB; _s.loader.exec_module(MB)
_D = D9; globals().update({k: v for k, v in vars(MB).items() if not k.startswith('__')}); D9 = _D; R9 = os.path.dirname(D9); REG.clear()
sys.path.insert(0, D9); import hand as HN
Hand9, Foot9 = HN.setup(globals())
WW = json.load(open(D9 + '/words.json')); END = WW[-1][1] + .35
SHOTS = [('f1', 0, 1.72, .5), ('f2', 1.72, 3.30, .6), ('f3', 3.30, 6.72, .8), ('f4', 6.72, 8.58, .3), ('f5', 8.58, 11.65, .6), ('f6', 11.65, 13.80, .7), ('f7', 13.80, 15.98, .5), ('f8', 15.98, 17.05, .5), ('f9', 17.05, 19.0, .7), ('f10', 19.0, 21.55, .7), ('f11', 21.55, 25.08, .8), ('f12', 25.08, 26.66, .7), ('f13', 26.66, 27.52, .6),
         ('f14', 27.52, 30.55, .7), ('f15', 30.55, 32.67, .5), ('f16', 32.67, 35.08, .5), ('f17', 35.08, 37.34, .6), ('f18', 37.34, 39.27, .6), ('f22', 39.27, 41.45, .6), ('f19', 41.45, 42.98, .5), ('f20', 42.98, 45.41, .6), ('f21', 45.41, END, .6)]
T_ = lambda *p: Matrix.Translation(p)
def smooth(o, k=2): m = o.modifiers.new('ss', 'SUBSURF'); m.levels = m.render_levels = k; return o
def matsf():
    m, n = look.new('water'); v = coord(n, 'world'); g = n('ShaderNodeBsdfGlass', i={'IOR': 1.33, 'Roughness': 0, 'Color': (.93, .985, .97, 1)}); bp = n('ShaderNodeBump', i={'Strength': .25, 'Distance': .06}); mp = n('ShaderNodeMapping'); mp.name = 'flow'; n.link(v, mp.inputs[0]); n.link(n.noise(mp.outputs[0], .7, 3, .5, .6), bp.inputs['Height']); n.link(bp.outputs[0], g.inputs['Normal']); tr = n('ShaderNodeBsdfTransparent', i={'Color': (.90, .97, .95, 1)}); lp = n('ShaderNodeLightPath'); x = n('ShaderNodeMixShader'); n.link(n.m('MAXIMUM', lp.outputs['Is Shadow Ray'], lp.outputs['Is Diffuse Ray']), x.inputs[0]); n.link(g.outputs[0], x.inputs[1]); n.link(tr.outputs[0], x.inputs[2]); kit.out(n, x.outputs[0], False)
    m, n = look.new('drop'); g = glass_nodes(n, (.96, .99, .98)); e = n('ShaderNodeBsdfDiffuse', i={'Color': (.62, .80, .90, 1)}); q9 = n('ShaderNodeMixShader', i={0: .16}); n.link(g.outputs[0], q9.inputs[1]); n.link(e.outputs[0], q9.inputs[2]); kit.out(n, q9.outputs[0], False); m, n = look.new('pane'); kit.out(n, glass_nodes(n, (.97, .995, .985)).outputs[0], False)
    plain('wdrop', (.55, .78, .92), .12, (.42, .68, .86), 3, .1, .01, .6, coat=.6, emi=(.35, .65, .9), es=.18); plain('enam', (.74, .72, .67), .30, (.66, .64, .58), .6, .15, .004, .5, coat=.3); plain('foam', (.86, .86, .84), .75, sc=9, bump=.5, dist=.05, sss=.4, ssc=.3); plain('duck', (.88, .50, .02), .42, (.78, .40, .01), .8, .2, .01, .4, sss=.3, ssc=.2); plain('beak', (.80, .16, .015), .45, sss=.2, ssc=.2); plain('black', (.012, .012, .014), .3, spec=.6); plain('nerve', (.90, .62, .16), .5, (.72, .42, .07), 3, .5, .02, .4, sss=.4, ssc=.1); plain('chrome', (.62, .62, .63), .16, (.52, .52, .53), 5, .1, .002, .5, metal=1); tiles('tile', (.40, .47, .41), (.60, .58, .52)); tiles('ftile', (.52, .49, .43), (.40, .37, .32), 7.5)
def tiles(name, c, grout, size=9.0):
    m, n = look.new(name); v = coord(n, 'rest'); b = n('ShaderNodeTexBrick', offset=0.0, i={'Color1': (*c, 1), 'Color2': (*(x * .82 for x in c), 1), 'Mortar': (*(x * .55 for x in grout), 1), 'Scale': 1.0, 'Mortar Size': .16, 'Mortar Smooth': .3, 'Brick Width': size, 'Row Height': size}); n.link(v, b.inputs['Vector']); cc = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, .12, 5, .7), .45, .75), .35), b.outputs['Color'], tuple(x * .6 for x in c)); p = n('ShaderNodeBsdfPrincipled', i={'Specular IOR Level': .5, 'Coat Weight': .25}); n.link(cc, p.inputs['Base Color']); n.link(n.m('ADD', .16, n.m('MULTIPLY', b.outputs['Fac'], .6)), p.inputs['Roughness']); bp = n('ShaderNodeBump', i={'Strength': .8, 'Distance': .18}); n.link(n.m('ADD', n.m('MULTIPLY', b.outputs['Fac'], -1.0), n.m('MULTIPLY', n.noise(v, .25, 2), .25)), bp.inputs['Height']); n.link(bp.outputs[0], p.inputs['Normal']); kit.out(n, p.outputs[0], False)
class Drops9:
    """a throw of drops: (start, speed, radius, delay)"""
    def __init__(s, P, mat='drop', g=-190.0): s.P = P; s.g = g; s.mat = mat; s.o = None
    def at(s, t, floor=None):
        if s.o: D.objects.remove(s.o); s.o = None
        L = []
        for p, v, r, t0 in s.P:
            u = t - t0
            if u < 0: continue
            q = p + v * u + V(0, 0, .5 * s.g * u * u)
            if floor is not None and q[2] < floor: continue
            w = v + V(0, 0, s.g * u); l = np.linalg.norm(w); a = w / (l + 1e-6); st = min(1.0, l / 130); b, f = sphere(12, 8); b = b * r; b = b + np.outer(b @ a, a) * st; L.append((b + q, f))
        if L: v, f = merge(L); s.o = poly('drp', v, f, s.mat)
class Bath(Shot):
    """a real tub: enamel, tiles, foam, warm lamp and cool window light. water level z = 0"""
    haze = None; expo = .0
    def bath(s, foam=True, duck=(22, 26), x=70, seed=1):
        mats9(); matsf(); dark((.035, .036, .034), 1.0); wall(-150, 150, -40, 170, 62, 'tile'); a = np.linspace(0, 1, 60); X, K = np.meshgrid(np.linspace(-150, 150, 40), np.arange(60)); yy = np.where(a < .25, 58 - 0 * a, np.where(a < .5, 58 - 4 * (a - .25) * 6, 0)); prof = np.array([(60, 16), (56, 17.5), (50, 17.5), (46.5, 16), (45, 10), (43, -8), (38, -24), (25, -33), (0, -35), (-45, -35), (-70, -30)], float); pt = np.linspace(0, 10, 60); Y, Z = np.interp(pt, range(11), prof[:, 0]), np.interp(pt, range(11), prof[:, 1]); smooth(poly('tub', np.stack([X, Y[K], Z[K]], -1).reshape(-1, 3), grid(40, 60)[:, ::-1], 'enam'), 1)
        s.X, s.Y = np.meshgrid(np.linspace(-90, 90, 200), np.linspace(-75, 45.2, 150)); s.wo = None; g = np.random.default_rng(seed); s.f9 = []
        if foam:
            for cx, cy, R_ in ((-26, 30, 15), (30, 14, 9), (-34, 4, 9), (12, 38, 16)):
                L = []
                for _ in range(170): p = g.normal(size=2) * R_ * .42; h = max(0, 1 - np.hypot(*p) / R_); r = g.uniform(.35, 1.5) * (.4 + h); b, f = sphere(12, 8); L.append((b * r + V(cx + p[0], cy + p[1], g.uniform(0, 3.4) * h ** 1.2), f))
                v, f = merge(L); s.f9.append(poly('foam', v, f, 'foam'))
        s.dk = None
        if duck:
            b, f = sphere(40, 28); L = [poly('dk', b * V(5.2, 6.6, 4.4) + V(0, 0, 2.2) + np.c_[0 * b[:, 0], 0 * b[:, 0], 2.6 * np.clip(b[:, 1], 0, 1) ** 2], f, 'duck'), poly('dk', b * 3.5 + V(0, -3.4, 8.0), f, 'duck'), poly('dk', b * V(1.7, 1.9, .65) + V(0, -7.0, 7.5), f, 'beak')] + [poly('dk', b * .55 + V(x_, -6.2, 9.1), f, 'black') for x_ in (-1.5, 1.5)] + [poly('dk', b * V(1.2, 3.6, 2.4) + V(x_, 1.2, 3.4), f, 'duck') for x_ in (-4.6, 4.6)]; s.dk = (L, duck)
        area((-55, -40, 70), (0, 5, 4), 30, 60000, (1.0, .84, .66)); area((65, 5, 60), (0, 5, 0), 32, 52000, (.72, .88, 1.0)); area((10, 50, 60), (0, 0, 6), 24, 26000, (1, .95, .88))
    def surf(s, t, C=(), amp=.35):
        """C: rings (x, y, t0, strength)"""
        if s.wo: D.objects.remove(s.wo)
        Z = amp * fb(s.X * .06 + .5 * t, s.Y * .07 - .3 * t, 3)
        for x, y, t0, k in C:
            u = t - t0
            if u > 0: r = np.hypot(s.X - x, s.Y - y); Z += k * np.exp(-u * 1.5) * np.sin(r * .75 - 15 * u) * np.exp(-((r - 22 * u) / (5 + 8 * u)) ** 2)
        s.wo = poly('wt', np.stack([s.X, s.Y, Z], -1).reshape(-1, 3), grid(200, 150), 'water')
        if s.dk: L, (dx, dy) = s.dk; m = T_(dx - 2.4 * t, dy, .5 * math.sin(3.4 * t) - .6) @ RZ(.6 + .3 * math.sin(1.7 * t)) @ RX(.10 * math.sin(3.4 * t + 1)) @ RY(.10 * math.sin(2.8 * t)); [setattr(o, 'matrix_world', m) for o in L]
        for i, o in enumerate(s.f9): o.location = (.8 * math.sin(.9 * t + i), .5 * math.cos(.7 * t + i), .25 * math.sin(2.2 * t + i))
def splash(c, n, up, out, seed=1, r=(.12, .55), t0=0.0, spread=2.0):
    g = np.random.default_rng(seed); L = []
    for _ in range(n): a = g.uniform(0, 6.283); k = g.uniform(.25, 1); L.append((V(*c) + V(math.cos(a), math.sin(a), 0) * g.uniform(0, spread), V(math.cos(a) * out * k, math.sin(a) * out * k, up * g.uniform(.35, 1)), g.uniform(*r) * g.uniform(.4, 1), t0 + g.uniform(0, .10)))
    return L
@shot
class f1(Bath):
    """slow motion: a hand bursts out of the bath"""
    def build(s): s.bath(duck=(24, 24)); s.h = Hand9(d=(0, 0, 1), n=(0, 1, 0), spread=8); s.h.wrinkle(1, wet=.75); s.d1 = Drops9(splash((0, 0, 0), 230, 62, 26, 3, (.14, .62), .10, 5), g=-75); s.d2 = Drops9([(p + V(0, 0, 8), v * V(.5, .5, .5), r * .7, t0 + .25) for p, v, r, t0 in splash((0, 0, 4), 120, 40, 14, 5, (.1, .4), 0, 3)], g=-75)
    def frame(s, t, d):
        k = outq((t - .02) / .75); z = -20 + 27 * k; s.h.put(T_(0, 0, z) @ RZ(-.5 + .5 * k) @ RX(.10 * math.sin(5 * t) * (1 - k))); s.surf(t, [(0, 0, .02, 3.2), (0, 0, .25, 2.0)]); s.d1.at(t, -.5); s.d2.at(t, -.5)
        take([(0, (V(-17, -50, 8), V(0, 0, 8), 32), (V(7, -36, 11), V(0, 0, 12.5), 35))], t, d, 9, .06)
@shot
class f2(Bath):
    """right up to the fingertips"""
    def build(s): s.bath(duck=None); s.h = Hand9(d=(0, 0, 1), n=(0, 1, 0), spread=8); s.h.wrinkle(1, wet=.8); s.T = [s.h.tip(f) for f in ('index', 'middle', 'ring')]
    def frame(s, t, d):
        s.surf(t); s.h.put(T_(0, 0, 7) @ RZ(.10 * math.sin(2 * t)) @ RX(.05 * math.sin(2.6 * t))); P = []; g = np.random.default_rng(4)
        for i in range(16): p = s.T[i % 3] + V(g.uniform(-.7, .7), -.10, 1.2 - g.uniform(0, 3.4)); u = max(0, t - g.uniform(-.8, .9)); b, f = sphere(14, 10); r = g.uniform(.05, .15); P.append((b * V(r, r * .7, r * 1.35) + p + V(.05 * math.sin(6 * u + i), 0, 7 - 1.6 * u * u - .5 * u), f))
        if getattr(s, 'q', None): D.objects.remove(s.q)
        v, f = merge(P); s.q = poly('dr', v, f, 'drop'); m = s.T[1] + V(0, 0, 7); take([(0, (V(m[0] + 5, -24, m[2] - 4), V(m[0], 0, m[2] - 1), 42), (V(m[0] - 1.2, -8.2, m[2] + .6), V(m[0] - .2, m[1], m[2] - .35), 48))], t, d, 11, .02)
class Tip(Set):
    """one finger comes down into a glass of water on our table"""
    def glass(s, R_=4.6, h=9.5, lev=6.6):
        s.table(); matsf(); lat([(0, .5), (R_ * .84, .5), (R_ * .98, h), (R_ * 1.02, h + .06), (R_ * 1.06, h), (R_ * .92, .1), (0, 0)], 'pane', 96); s.lev = lev; s.R = R_ * .965; k = 90; r = np.linspace(0, 1, 24); a = np.linspace(0, 2 * np.pi, k, endpoint=False); s.rw, s.aw = np.meshgrid(r, a, indexing='ij'); s.wo = None; s.k = k
    def surf(s, t, lev, amp=.05, kick=0.0):
        if s.wo: D.objects.remove(s.wo)
        R0 = s.R * (.87 + .13 * lev / 9.5) - .02; z = lev + amp * np.sin(9 * s.rw - 13 * t) * (1 - .5 * s.rw) + kick * .4 * np.cos(s.aw) * s.rw * math.sin(12 * t); top = np.stack([R0 * s.rw * np.cos(s.aw), R0 * s.rw * np.sin(s.aw), z], -1).reshape(-1, 3); k = s.k; q = np.linspace(1, 0, 14)[1:]; side = np.stack([np.stack([(s.R * (.87 + .13 * lev * w / 9.5) - .02) * np.cos(s.aw[0]), (s.R * (.87 + .13 * lev * w / 9.5) - .02) * np.sin(s.aw[0]), 0 * s.aw[0] + .52 + (z[-1] - .52) * w], -1) for w in q]).reshape(-1, 3); v = np.vstack([top, side]); n = 24 + 13; i = np.arange(n * k).reshape(n, k); f = np.stack([i[:-1], i[1:], np.roll(i, -1, 1)[1:], np.roll(i, -1, 1)[:-1]], -1).reshape(-1, 4); f = [tuple(x) for x in f] + [tuple(i[-1])]; s.wo = poly('gw', v, f, 'water')
    def swell(s, k):
        """the pad and the whole last joint blow up like a balloon"""
        h = s.h; a = np.exp(-((h.td - 1.0) / 1.5) ** 2) * (h.own == 0); return h.no * (a * k)[:, None]
@shot
class f3(Tip):
    """what people believe: the skin drinks the water and swells"""
    def build(s): s.glass(); s.h = Hand9(curl=dict(middle=(75, 85, 45), ring=(78, 88, 45), pinky=(80, 88, 45), thumb=(35, 25, 30)), d=(0, 0, -1), n=(0, 1, 0)); s.ti = s.h.tip('index'); g = np.random.default_rng(3); s.dr = [(g.normal(size=3) * V(1, 1, .8), g.uniform(.10, .26), g.uniform(.5, 2.5), g.uniform(0, 6.3)) for _ in range(80)]; s.q = None
    def frame(s, t, d):
        k = ease((t - .75) / 2.3); puls = .10 * math.sin(16 * t) * cl((t - .7) * 3) * (1 - .5 * k); lev = 6.9 - 2.2 * k + .2 * outq((t - .2) / .3); z = lev - .75 - .4 * k + 9 * (1 - outq((t + .05) / .5)); s.h.wrinkle(0, wet=.7, extra=s.swell(.85 * k + puls * k)); s.h.put(T_(-s.ti[0], -s.ti[1], z - s.ti[2])); s.surf(t, lev, .05 + .14 * math.exp(-max(0, t - .3) * 3), 0)
        if s.q: D.objects.remove(s.q); s.q = None
        L = []
        for n, r, t0, ph in s.dr:
            u = (t - t0) / .55
            if 0 < u < 1: n = n / np.linalg.norm(n); q = V(0, 0, z + .6) + n * (1.0 + .5 * k + 2.4 * (1 - u * u)); b, f = sphere(12, 8); L.append((b * r * (1 - .6 * u) + q, f))
        if L: v, f = merge(L); s.q = poly('in', v, f, 'lampb' if 'lampb' in M else plain('lampb', (.45, .72, .95), .1, emi=(.3, .6, .95), es=.5) or 'lampb')
        take([(0, (V(-9, -21, 11), V(0, 0, 7.6), 40), (V(4, -17, 9.5), V(0, 0, 6.9), 44)), (1.75, (V(3.5, -13.5, 10.6), V(0, 0, 6.6), 44), (V(-2.5, -14.0, 8.6), V(0, 0, 6.2), 46))], t, d, 9, .02)
@shot
class f4(Tip):
    """but no: it bursts the water back out and is thin again"""
    def build(s): f3.build(s); g = np.random.default_rng(8); s.dd = Drops9([(V(0, 0, 9) + n * 1.2, n * g.uniform(18, 55) + V(0, 0, 18), g.uniform(.08, .34), .22 + g.uniform(0, .28)) for n in [x / np.linalg.norm(x) for x in g.normal(size=(300, 3))]], g=-90)
    def frame(s, t, d):
        k = 1 - ease((t - .20) / .30); w = .16 * math.sin(34 * t) * math.exp(-max(0, t - .45) * 6) * cl((t - .4) * 9) + .12 * math.sin(60 * t) * (t < .22); s.h.wrinkle(0, wet=.7, extra=s.swell(1.0 * k + w)); s.h.put(T_(-s.ti[0], -s.ti[1], 8.4 - s.ti[2] + .8 * math.exp(-max(0, t - .3) * 4) * math.sin(20 * t) * (t > .3)) @ RY(.06 * math.sin(11 * t) * math.exp(-t * 1.5))); s.surf(t, 4.2, .10, .6 * math.exp(-t)); s.dd.at(t, .1)
        take([(0, (V(-4, -15, 7), V(0, 0, 9), 40), (V(3.5, -19, 11), V(0, 0, 8.4), 38))], t, d, 9, .05 + .12 * math.exp(-abs(t - .3) * 6))
# ---------- inside
def xskin():
    if 'xs' in M: return
    m, n = look.new('xs'); lw = n('ShaderNodeLayerWeight', i={'Blend': .30}); tr = n('ShaderNodeBsdfTransparent', i={'Color': (.97, .80, .72, 1)}); b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (.80, .42, .32, 1), 'Roughness': .35, 'Specular IOR Level': .5}); e = n('ShaderNodeEmission', i={'Color': (1.0, .38, .22, 1), 'Strength': .35}); a = n('ShaderNodeAddShader'); n.link(b.outputs[0], a.inputs[0]); n.link(e.outputs[0], a.inputs[1]); x = n('ShaderNodeMixShader'); n.link(n.ramp(lw.outputs['Facing'], .05, .75, .10, .85), x.inputs[0]); n.link(tr.outputs[0], x.inputs[1]); n.link(a.outputs[0], x.inputs[2]); kit.out(n, x.outputs[0], False)
    m, n = look.new('ves'); v = coord(n, 'rest'); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .32, 'Specular IOR Level': .45, 'Subsurface Weight': .4, 'Subsurface Radius': (1, .2, .1), 'Subsurface Scale': .1}); c = n.mix(n.noise(v, 2.2, 4, .6), (.52, .012, .012), (.26, .004, .008)); n.link(c, b.inputs['Base Color']); bp = n('ShaderNodeBump', i={'Strength': .5, 'Distance': .03}); n.link(n.noise(v, 9, 4, .6), bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); kit.out(n, b.outputs[0], False); emit('puls', (1.0, .60, .10), 4); emit('spark9', (.55, .80, 1.0), 14); plain('meat', (.50, .10, .075), .6, (.34, .045, .04), 1.1, .7, .06, .4, sss=.4, ssc=.3); plain('fat', (.78, .50, .22), .55, (.66, .36, .13), 1.4, .9, .08, .4, sss=.5, ssc=.3); plain('bone9', (.72, .62, .46), .6, sc=3, bump=.5, dist=.03, sss=.3, ssc=.2)
def path(J, k=60):
    """a smooth line through the joints"""
    from scipy.interpolate import CubicSpline; J = np.array(J, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(J, axis=0), axis=1))]; return CubicSpline(l, J)(np.linspace(0, l[-1], k))
def bolt(a, b, seed, r=.05, amp=.5):
    g = np.random.default_rng(seed); n = 12; u = np.linspace(0, 1, n)[:, None]; P = a + (b - a) * u + g.normal(size=(n, 3)) * amp * np.sin(np.pi * u); return tube(P, r * (1 - .6 * u[:, 0]), 6)[:2]
@shot
class f5(Set):
    """the same hand made of glass skin: the nerve is cut off, and that finger stays smooth"""
    expo = .15
    def build(s):
        s.table(); matsf(); xskin(); s.h = Hand9(d=(0, 0, 1), n=(0, 1, 0), spread=7); s.h.o.data.materials[0] = M['xs']; J = s.h.J; W9 = J['wrist'][0]; s.N = {f: path([W9 + V(0, 0, -6) + V(.12 * i, 0, 0), W9 * .7 + J[f][0] * .3, J[f][0], J[f][1], J[f][2], J[f][3] * .96 + J[f][2] * .04]) for i, f in enumerate(HN_F)}; s.o = []
        for f, P in s.N.items(): poly('nv', *tube(P, np.interp(np.linspace(0, 1, 60), [0, .5, 1], [.20, .15, .07]), 14)[:2], 'nerve')
        for f, P in s.N.items():
            for sg in (-1, 1): Q = P + V(sg * .33, .10, 0) + .06 * np.sin(np.linspace(0, 9, 60))[:, None] * V(1, 0, 0); poly('v', *tube(Q, np.interp(np.linspace(0, 1, 60), [0, 1], [.13, .05]), 10)[:2], 'ves')
        area((-10, -18, 22), (0, 0, 8), 7, 2600, (1, .86, .72)); area((12, 10, 18), (0, 0, 10), 7, 3600, (.6, .8, 1.0))
    def frame(s, t, d):
        [D.objects.remove(o) for o in s.o]; s.o = []; s.h.put(T_(0, 0, 8)); L = []; cutt = .78
        for i, (f, P) in enumerate(s.N.items()):
            for k in range(3):
                u = (t * 1.25 + k / 3 + .13 * i) % 1
                if f == 'index' and t > cutt: u = min(u, .42) if u < .42 else None
                if u is None: continue
                q = P[int(u * 59)]; b, fa = sphere(14, 10); L.append((b * V(.24, .24, .55) + q, fa))
        v, fa = merge(L); s.o.append(poly('pu', v, fa, 'puls'))
        P = s.N['index']; c = P[26]
        if t > cutt:
            u = t - cutt; v, fa = merge([bolt(c, c + n * (1.0 + .7 * math.exp(-u * 2)), int(t * 24) * 7 + j, .045) for j, n in enumerate(x / np.linalg.norm(x) for x in np.random.default_rng(int(t * 24)).normal(size=(5 if u < .5 else 2, 3)))]); s.o.append(poly('bl', v, fa, 'spark9')); v, fa = tube(np.array([P[24], P[25], P[26], P[27], P[28]]), [.17, .20, .22, .20, .17], 14)[:2]; s.o.append(poly('dk9', v, fa, 'black'))
        for o in s.o: o.location = (0, 0, 8)
        for o in D.objects:
            if o.name.startswith(('nv', 'v')) and o.type == 'MESH' and o.name[:2] in ('nv', 'v', 'v.'): o.location = (0, 0, 8)
        ti = P[-1] + V(0, 0, 8); take([(0, (V(-9, -30, 13), V(0, 0, 12), 38), (V(1, -25, 14), V(0, 0, 13), 40)), (.72, (V(c[0] + 3, -13, c[2] + 9), V(c[0], c[1], c[2] + 8), 42), (V(c[0] - 2, -12, c[2] + 8), V(c[0], c[1], c[2] + 8.4), 44)), (1.80, (V(ti[0] - 5, -15, ti[2] - 2), V(ti[0], ti[1], ti[2] - 2), 42), (V(ti[0] + 2, -10.5, ti[2] + 1), V(ti[0], ti[1], ti[2] - .8), 46))], t, d, 11, .02)
HN_F = ('index', 'middle', 'ring', 'pinky', 'thumb')
@shot
class f6(Bath):
    """half an hour in the bath: every finger wrinkles, the one with the cut nerve does not"""
    def build(s): s.bath(duck=(26, 22)); s.h = Hand9(d=(0, .35, 1), n=(0, 1, -.35), spread=8); s.T = s.h.tip('index')
    def frame(s, t, d):
        a = {f: ease((t - .15 - .13 * i) / .7) for i, f in enumerate(('pinky', 'ring', 'middle', 'thumb'))}; s.h.wrinkle(1, {**a, 'index': 0}, wet=.75); s.h.put(T_(0, 0, 3.4 + .4 * math.sin(2.4 * t)) @ RZ(.12 * math.sin(1.7 * t))); s.surf(t, [(0, 0, -.3, .8), (0, 0, .7, .5)]); p = s.T + V(0, 0, 3.4)
        take([(0, (V(-12, -34, 16), V(0, 0, 9), 36), (V(4, -26, 15), V(0, 0, 10.5), 40)), (1.15, (V(p[0] + 5, -14, p[2] + 1), V(p[0] + .9, p[1], p[2] - .6), 42), (V(p[0] - 1, -12, p[2] + 1), V(p[0] + .7, p[1], p[2] - .5), 44))], t, d, 11, .03)
class Inside(Shot):
    haze = None; expo = .15
    def tissue(s, R_=3.2, L_=60, seed=1):
        """a tunnel of soft tissue, y runs along it"""
        mats9(); matsf(); xskin(); dark((.030, .006, .005), 1.0); A_, Y = np.meshgrid(np.linspace(0, 2 * np.pi, 140), np.linspace(-8, L_, 260)); r = R_ * (1 + .30 * fb(3 * np.cos(A_) + 5, Y * .30 + 3 * np.sin(A_), 4) + .10 * np.sin(Y * 1.1)); s.wx = lambda y: np.array([1.6 * np.sin(.11 * y), y, 1.2 * np.sin(.15 * y + 1)]) if np.isscalar(y) else np.stack([1.6 * np.sin(.11 * y), y, 1.2 * np.sin(.15 * y + 1)], -1); C = s.wx(Y); poly('tis', (C + np.stack([r * np.cos(A_), 0 * r, r * np.sin(A_)], -1)).reshape(-1, 3), grid(140, 260), 'meat'); g = np.random.default_rng(seed); L = []
        for _ in range(150): y = g.uniform(-4, L_); a = g.uniform(0, 6.3); rr = R_ * g.uniform(.86, 1.05); b, f = sphere(16, 11); L.append((b * g.uniform(.25, .75) * V(1, 1.15, 1) + s.wx(y) + V(rr * math.cos(a), 0, rr * math.sin(a)), f))
        v, f = merge(L); poly('fatc', v, f, 'fat')
@shot
class f7(Inside):
    """somebody gives the order: we ride with a signal along the nerve"""
    def build(s):
        s.tissue(); y = np.linspace(-6, 58, 260); g = np.random.default_rng(3)
        for i in range(7): a = 2 * math.pi * i / 7; P = s.wx(y) + np.stack([.30 * np.cos(a + .25 * y), 0 * y, .30 * np.sin(a + .25 * y)], -1); r = .17 * (1 - .22 * np.exp(-((y % 3.2 - 1.6) / .16) ** 2)); poly('nv', *tube(P, r, 14)[:2], 'nerve')
        for sg in (-1, 1): P = s.wx(y) + np.stack([sg * 1.7 + .3 * np.sin(.4 * y), 0 * y, -.9 + .3 * np.cos(.5 * y)], -1); poly('vv', *tube(P, .34, 18)[:2], 'ves')
        s.pl = [point((0, 0, 0), .2, 260, (1.0, .66, .22)) for _ in range(3)]; s.q = None; s.fl = [area((0, 0, 0), (0, 1, 0), 1.6, 70, (1, .85, .75)) for _ in range(1)]
    def frame(s, t, d):
        if s.q: D.objects.remove(s.q)
        L = []; Y0 = 4 + 19 * t + 1.2 * t * t
        for i, l in enumerate(s.pl): y = Y0 + 7 * i; c = s.wx(float(y)); b, f = sphere(20, 14); L.append((b * V(.62, 1.5, .62) + c, f)); l.location = tuple(c + V(0, 0, .95)); L += [bolt(c, c + V(math.cos(a), .4, math.sin(a)) * 1.5, int(t * 24) * 5 + j + i, .035, .3) for j, a in enumerate(np.random.default_rng(int(t * 24) + i).uniform(0, 6.3, 3))]
        v, f = merge(L); s.q = poly('sg', v, f, 'puls'); y = Y0 - 6.0 + 1.4 * math.sin(1.4 * t); c, e = s.wx(float(y)), s.wx(float(Y0 + 2)); s.fl[0].location = tuple(c + V(0, -.5, 1.2)); a = 1.2 + 1.5 * t; cam(c + V(1.35 * math.cos(a), 0, 1.35 * math.sin(a)) + hand(t, .02), e, 24, None, 8)
def brain(z=0, k=1.0):
    """two folded halves"""
    from scipy.ndimage import gaussian_filter1d; b, f = sphere(300, 210); L = []
    for sg in (-1, 1):
        p = b * V(.72, 1.35, 1.0); q = b * V(1.0, 1.7, 1.25) * 3.6 + V(7 * sg, 0, 0); w = np.stack([pn3(q * .8 + 4), pn3(q * .8 + 9), pn3(q * .8 + 17)], -1); n = pn3(q * 1.05 + 1.5 * w); g = np.exp(-(n / .085) ** 2); r = 1 + .035 * np.abs(n) / .3 - .15 * g; v = p * r[:, None]; v[:, 0] = np.where(v[:, 0] * sg < -.18, -.18 * sg + .06 * v[:, 0], v[:, 0]) + .225 * sg; v[:, 2] = np.where(v[:, 2] < -.55, -.55 + .35 * (v[:, 2] + .55), v[:, 2]); L.append(poly('br', v * 4.2 * k + V(0, 0, z), f, None, mats=['brainm'], tags={'grv': g}))
    b, f = sphere(90, 60); r = 1 + .035 * np.sin(38 * b[:, 2]); L.append(poly('cb', b * V(1.05, .62, .48) * r[:, None] * 4.2 * k + V(0, 3.9 * k, z - 3.4 * k), f, None, mats=['brainm'], tags={'grv': np.clip(-np.sin(38 * b[:, 2]), 0, 1)})); P = np.array([(0, 1.6, -2), (0, 2.0, -4), (0, 2.5, -7), (0, 2.6, -13)]) * k + V(0, 0, z); tv, tf = tube(path(P), np.linspace(1.3, .7, 60) * k, 30)[:2]; L.append(poly('st', tv, tf, None, mats=['brainm'], tags={'grv': np.zeros(len(tv))})); return L
def brainmat():
    m, n = look.new('brainm'); v = coord(n, 'rest'); g = n.attr('grv'); c = n.mix(n.noise(v, .7, 4, .6), (.72, .36, .31), (.56, .23, .20)); c = n.mix(g, c, (.24, .035, .035)); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .38, 'Specular IOR Level': .45, 'Subsurface Weight': .6, 'Subsurface Radius': (1, .3, .2), 'Subsurface Scale': .18}); n.link(c, b.inputs['Base Color']); bp = n('ShaderNodeBump', i={'Strength': .5, 'Distance': .05}); n.link(n.m('ADD', n.noise(v, 5, 4, .6), n.m('MULTIPLY', n.ramp(n.m('ABSOLUTE', n.m('SUBTRACT', n.noise(v, 1.1, 5, .6, 1.2), .5)), .035, 0), .8)), bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); kit.out(n, b.outputs[0], False)
@shot
class f8(Inside):
    """the brain"""
    expo = .1
    def build(s): mats9(); matsf(); xskin(); brainmat(); dark((.010, .012, .020), 1.0); s.B = brain(); area((-11, -14, 12), (0, 0, 0), 7, 2600, (1, .84, .70)); area((13, 5, 9), (0, 0, 0), 7, 4200, (.42, .62, 1.0)); s.pl = point((0, -7, 2), .6, 0, (1, .7, .25)); s.q = None
    def frame(s, t, d):
        if s.q: D.objects.remove(s.q)
        g = np.random.default_rng(int(t * 20)); L = []
        for j in range(9): a = g.normal(size=3) * V(1, 1, .7); a /= np.linalg.norm(a); a[2] = abs(a[2]); c = g.normal(size=3) * .35 + a; c /= np.linalg.norm(c); L.append(bolt(a * V(5.4, 6.0, 4.5), c * V(5.5, 6.1, 4.6), int(t * 20) * 11 + j, .05, .35))
        P = np.array([(0, 2.0 + .6 * u, -3 - 9 * u) for u in np.linspace(0, 1, 10)]); u = cl((t - .30) / .4); b, f = sphere(18, 12); L += [(b * V(1.6, 1.4, 1.1) + P[int(((u + k * .3) % 1) * 9)], f) for k in range(3) if t > .25]; v, f = merge(L); s.q = poly('sy', v, f, 'puls'); s.pl.data.energy = 900 * (.5 + .5 * math.sin(40 * t)) * cl(t * 4); [setattr(o, 'scale', (1 + .018 * math.sin(18 * t),) * 3) for o in s.B]
        take([(0, (V(-13, -15, 9), V(0, 0, 0), 34), (V(6, -17, 4), V(0, 0, -.6), 36))], t, d, 9, .05)
@shot
class f9(Inside):
    """inside the finger: the vessels clench"""
    def build(s): s.tissue(4.4, 34, 5); s.o = []; g = np.random.default_rng(2); s.V = []; y = np.linspace(-6, 32, 200); s.y = y; [s.V.append((s.wx(y) + np.stack([1.8 * math.cos(a) + .5 * np.sin(.35 * y + i), 0 * y, 1.8 * math.sin(a) + .4 * np.cos(.42 * y + 2 * i)], -1), r)) for i, (a, r) in enumerate(((.5, .85), (2.4, .74), (4.4, .92)))]; s.cs = [(g.integers(3), g.uniform(0, 1), g.uniform(0, 6.3), g.uniform(0, .5)) for _ in range(130)]; s.A = area((0, -4, 3.0), (0, 10, 0), 2.5, 900, (1, .86, .76)); area((0, 13, 3.4), (0, 9, 0), 2, 900, (.8, .75, 1.0)); s.p1 = point((0, 5, .2), .3, 260, (1, .6, .4))
    def frame(s, t, d):
        [D.objects.remove(o) for o in s.o]; s.o = []; y = s.y
        for i, (P, r) in enumerate(s.V):
            k = ease((t - .30 - .12 * i) / .55); w = np.exp(-((y - (6.5 + 1.3 * i)) / 4.5) ** 2); rr = r * (1 + .07 * np.sin(1.6 * y - 15 * t) * (1 - k)) * (1 - .72 * k * w) * (1 - .10 * k * w * (np.sin(6.5 * y) > 0)); s.o.append(poly('ve', *tube(P, rr, 40)[:2], 'ves')); L = []
            if k > .02:
                for q in np.arange(1.5, 14, 1.15): j = int(np.interp(q, y, range(200))); a = np.linspace(0, 2 * np.pi, 40); e = rr[j] + .05; L.append(tube(P[j] + np.stack([e * np.cos(a), 0 * a + .05 * np.sin(3 * a), e * np.sin(a)], -1), .13 * min(1, k * 2), 10)[:2])
                v, f = merge(L); s.o.append(poly('mus', v, f, 'fat'))
        take([(0, (V(-.6, -4.6, .6), V(.6, 5, .1), 24), (V(.9, -1.8, .2), V(.9, 7, .1), 26))], t, d, 8, .03 + .03 * math.sin(20 * t) * (t > .3) * math.exp(-t))
@shot
class f10(Inside):
    """a cut through the skin: the tissue under it shrinks, the skin is pulled in and folds"""
    expo = .15
    def build(s):
        mats9(); matsf(); xskin(); dark((.020, .018, .020), 1.0); plain('epi', (.70, .40, .29), .5, (.60, .30, .21), 1.6, .8, .03, .42, sss=.6, ssc=.25); plain('derm', (.62, .20, .16), .55, (.48, .11, .09), 2.0, .8, .05, .4, sss=.5, ssc=.25); s.o = []; s.x = np.linspace(-11, 11, 260); s.yy = np.linspace(0, 9, 70); area((-9, -11, 13), (0, 2, 0), 5, 1900, (1, .85, .70)); area((11, 6, 9), (0, 3, 1), 5, 2100, (.62, .82, 1.0)); area((0, -13, -1), (0, 0, -2), 4, 420, (1, .8, .7))
        g = np.random.default_rng(4); s.fat = [(g.uniform(-11, 11), g.uniform(-7.5, -4.2), g.uniform(.45, .95)) for _ in range(90)]; s.drops = [(g.uniform(-9, 9), g.uniform(.5, 8), g.uniform(.12, .4)) for _ in range(26)]
    def frame(s, t, d):
        [D.objects.remove(o) for o in s.o]; s.o = []; k = ease((t - .15) / 1.5) * (1 + .04 * math.sin(14 * t) * math.exp(-t)); X, Y = np.meshgrid(s.x, s.yy); w = X + .5 * np.sin(.6 * Y + 1) + .35 * pn(X * .5, Y * .5); prof = lambda w_, a: a * (np.abs(np.sin(w_ * 1.05)) ** .55 * 2.0 - 1.25); base = -.9 * k; T = lambda w_, x_, y_: base + prof(w_, k) + .10 * pn(x_ * 1.3, y_ * 1.3); Zt = T(w, X, Y); s.o.append(poly('ep', np.stack([X, Y, Zt], -1).reshape(-1, 3), grid(260, 70), 'epi'))
        x = s.x; w0 = w[0]; z0 = Zt[0]; z1 = z0 - .55 - .10 * np.sin(5 * x); z2 = -4.0 + .55 * (z0 - z0.mean()) + .25 * np.sin(1.4 * x); z3 = np.full_like(x, -8.5)
        for a, b, m, n in ((z0, z1, 'epi', 6), (z1, z2, 'derm', 16), (z2, z3, 'fat', 16)): u = np.linspace(0, 1, n)[:, None]; Z = a * (1 - u) + b * u; XX = np.broadcast_to(x, Z.shape); s.o.append(poly('se', np.stack([XX, -.02 + .10 * fb(XX * 1.5, Z * 1.5, 3), Z], -1).reshape(-1, 3), grid(260, n)[:, ::-1], m))
        L = []; [L.append((lambda b, f: (b * r + V(q, -.05, z + .3 * k), f))(*sphere(18, 12))) for q, z, r in s.fat]; v, f = merge(L); s.o.append(poly('fa', v, f, 'fat')); L = []
        for i in range(5):
            c = -8.4 + 4.2 * i; r = .80 * (1 - .66 * ease((t - .05) / .9)) + .04 * math.sin(14 * t); P = np.array([(c + .4 * math.sin(.9 * q), -.25 - .1 * math.cos(q), q) for q in np.linspace(-8.3, -2.3 - 1.0 * k, 26)]); L.append(tube(P, r * np.linspace(1, .6, 26), 20)[:2]); e = P[-1]; L += [tube(np.array([e, e + V(sg * .8, 0, .5), e + V(sg * 1.5, 0, .9 + .4 * k)]), [r * .55, r * .40, r * .2], 14)[:2] for sg in (-1, 1)]
        v, f = merge(L); s.o.append(poly('vs', v, f, 'ves')); L = []
        for q, y, r in s.drops: j, i = int(np.interp(q, s.x, range(260))), int(np.interp(y, s.yy, range(70))); b, f = sphere(16, 11); L.append((b * V(r, r, r * .7) + V(q, y, Zt[i, j] + r * .4), f))
        v, f = merge(L); s.o.append(poly('dp', v, f, 'drop')); take([(0, (V(-7, -16, 5), V(-1, 0, -2.2), 34), (V(2.5, -13.5, 3.4), V(.5, 0, -2.0), 34)), (1.35, (V(6, -9, 6.0), V(.5, 2, -1.2), 34), (V(-1.5, -9.5, 3.6), V(0, 1, -1.4), 36))], t, d, 9, .02)
# ---------- outside
class Floor(Shot):
    haze = None; expo = .05
    def floor(s, wet=True): mats9(); matsf(); dark((.030, .030, .028), 1.0); X, Y = np.meshgrid(np.linspace(-120, 120, 60), np.linspace(-90, 70, 60)); poly('fl', np.stack([X, Y, 0 * X], -1).reshape(-1, 3), grid(60, 60), 'ftile'); wall(-150, 150, 0, 160, 58, 'tile'); area((-45, -45, 65), (0, 0, 5), 26, 42000, (1.0, .84, .66)); area((50, 10, 45), (0, 0, 5), 26, 46000, (.70, .87, 1.0)); area((0, 45, 55), (0, 0, 8), 24, 22000, (1, .95, .88))
    def puddle(s, c, R_, t, C=()):
        if getattr(s, 'pd', None): D.objects.remove(s.pd)
        r, a = np.meshgrid(np.linspace(0, 1, 90), np.linspace(0, 2 * np.pi, 160), indexing='ij'); e = R_ * (1 + .22 * np.sin(2 * a + 1) + .12 * np.sin(5 * a) + .06 * np.sin(9 * a + 2)); x, y = r * e * np.cos(a) * 1.4, r * e * np.sin(a); z = .22 * np.clip((1 - r) * 9, 0, 1) ** .5
        for cx, cy, t0, k in C:
            u = t - t0
            if u > 0: q = np.hypot(x - cx, y - cy); z = z + k * np.exp(-u * 2) * np.sin(q * .9 - 18 * u) * np.exp(-((q - 34 * u) / 6) ** 2) * np.clip((1 - r) * 9, 0, 1)
        s.pd = poly('pud', np.stack([x + c[0], y + c[1], np.maximum(z, .01)], -1).reshape(-1, 3), grid(160, 90)[:, ::-1], 'water')
@shot
class f11(Bath):
    """only the palms and the soles"""
    def build(s): s.bath(duck=None); s.h = Hand9(d=(-.12, 0, 1), n=(0, 1, 0), spread=8); s.h2 = Hand9(d=(.12, 0, 1), n=(0, 1, 0), spread=8, side='l'); s.f = Foot9('l'); s.f2 = Foot9('r')
    def frame(s, t, d):
        a = ease((t - 1.45) / .6); b = ease((t - 2.45) / .6); s.h.wrinkle(max(.001, a), wet=.75); s.h2.wrinkle(max(.001, a), wet=.75); s.f.wrinkle(max(.001, b), wet=.7); s.f2.wrinkle(max(.001, b), wet=.7); u = outq((t - .05) / .5); v = outq((t - 2.25) / .4); s.h.put(T_(-7.5 - 9 * v, 0, -14 + 20 * u - 2 * v) @ RY(-.05 * math.sin(6 * t))); s.h2.put(T_(7.5 + 9 * v, 0, -14 + 20 * outq((t - .15) / .5) - 2 * v) @ RY(.05 * math.sin(6 * t + 1)))
        for o, sg in ((s.f, 1), (s.f2, -1)): q = outq((t - 2.25 - .08 * (sg > 0)) / .42); o.put(T_(-5.2 * sg, 6, -32 + 37 * q + .4 * math.sin(7 * t)) @ RZ(.10 * sg + .06 * math.sin(9 * t) * sg) @ RX(-math.pi / 2 + .12))
        s.surf(t, [(-7, 0, .05, 1.6), (7, 0, .15, 1.6), (0, 4, 2.25, 3.0)]); take([(0, (V(-9, -52, 13), V(0, 0, 8), 34), (V(3, -44, 14), V(0, 0, 10), 36)), (1.35, (V(-9, -20, 15.5), V(-8, 0, 14), 40), (V(-5, -22, 14), V(-6, 0, 13.5), 40)), (2.20, (V(6, -58, 12), V(0, 0, 11), 32), (V(-2, -46, 14), V(0, 0, 13), 34))], t, d, 11, .05)
@shot
class f12(Bath):
    """the parts that grip"""
    def build(s): s.bath(duck=None); s.h = Hand9(curl=dict(index=(66, 72, 42), middle=(68, 74, 42), ring=(70, 76, 42), pinky=(72, 78, 42), thumb=(26, 20, 25)), d=(0, 0, 1), n=(0, 1, 0), spread=2); s.h.wrinkle(1, wet=.75); J = s.h.J; P = np.array([J[f][k] for f in ('index', 'middle', 'ring', 'pinky') for k in (0, 1, 2, 3)]); s.c = P.mean(0); ax = J['index'][0] - J['pinky'][0]; ax = ax / np.linalg.norm(ax); q = s.h.v - s.c; q = q - np.outer(q @ ax, ax); s.r = max(.7, np.percentile(np.linalg.norm(q, axis=1), .4)); s.ax = ax; s.bar = poly('bar', *tube(np.array([s.c - ax * 60, s.c + ax * 60]), s.r, 48)[:2], 'chrome'); g = np.random.default_rng(3); s.dd = Drops9(splash((0, 0, 14), 110, 20, 30, 4, (.1, .4), .34, 3)); s.b0 = s.bar
    def frame(s, t, d): u = outq((t - .02) / .34); s.h.put(T_(0, -11 * (1 - u), 14 + 2 * (1 - u) + (.25 * math.sin(26 * t) * math.exp(-max(0, t - .34) * 7) if t > .34 else 0))); s.bar.location = (0, 0, 14 + (.2 * math.sin(26 * t) * math.exp(-(t - .34) * 7) if t > .34 else 0)); s.dd.at(t, -1); s.surf(t); take([(0, (V(-22, -32, 20), V(0, -2, 13), 34), (V(-4, -25, 17), V(0, 0, 14.5), 38))], t, d, 9, .05 + .15 * math.exp(-abs(t - .36) * 9))
@shot
class f13(Floor):
    """and the parts that step"""
    def build(s): s.floor(); s.f = Foot9('l'); s.f.wrinkle(1, wet=.7); s.dd = Drops9(splash((0, -12, .5), 260, 80, 85, 6, (.12, .6), .24, 7), g=-400)
    def frame(s, t, d): u = cl(t / .24); z = 17 * (1 - u * u); s.f.put(T_(0, 0, z + (.2 * math.sin(40 * t) * math.exp(-(t - .24) * 12) if t > .24 else 0)) @ RX(.50 * (1 - u))); s.dd.at(t, .05); s.puddle((0, -10), 19, t, [(0, -10, .24, 1.6)]); take([(0, (V(-24, -48, 3.2), V(0, -10, 6), 28), (V(-10, -47, 5.0), V(0, -11, 4), 30))], t, d, 9, .06 + .7 * math.exp(-abs(t - .27) * 12))
CLAW = dict(index=(38, 40, 22), middle=(42, 42, 22), ring=(52, 56, 30), pinky=(60, 62, 34), thumb=(22, 24, 26))
class Bowl(Set):
    def bowl(s, xs, water=True, n=34, seed=2, R_=7.6):
        s.table(); matsf(); [bx((0, i * 1.9, -.15), (40, 1.865, .3), 'tbl', .04) for i in range(-16, -5)]; s.sm = []; smalls([(400 + i, 0, .8) for i in range(7)]); me = [o for o in D.objects if o.name.startswith('pm')]; g = np.random.default_rng(seed); s.xs = xs
        for x in xs:
            lat([(0, .55), (4.4, .6), (6.6, 2.4), (R_, 5.6), (R_ + .10, 5.9), (R_ + .32, 5.85), (R_ + .25, 5.5), (7.0, 2.0), (4.6, .1), (0, 0)], 'pane', 110, (x, 0, 0)); P = []
            for i in range(n):
                for _ in range(400):
                    a, r = g.uniform(0, 6.3), 4.9 * g.uniform(0, 1) ** .5; p = V(r * math.cos(a), r * math.sin(a), 0); z = 1.35 + .055 * r * r; [z := max(z, q[2] + math.sqrt(max(0, 1.55 ** 2 - (q[0] - p[0]) ** 2 - (q[1] - p[1]) ** 2))) for q in P if (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 < 1.55 ** 2]
                    if z < 3.4: p[2] = z; P.append(p); o = inst(me[i % 7], (x + p[0], p[1], p[2]), tuple(g.uniform(0, 6, 3))); break
            s.top = max(q[2] for q in P); area((-22, -34, 34), (0, -3, 4), 14, 15000, (1.0, .84, .68)); area((28, -8, 28), (0, -3, 4), 14, 15000, (.68, .86, 1.0)); area((0, 24, 30), (0, 0, 5), 14, 9000, (1, .92, .8))
        s.wo = None; s.water = water
    def claw(s, side='r', wr=1, dx=1, **k):
        h = Hand9(curl=CLAW, d=(-.62 * dx, 0, -.78), n=(.78 * dx, .35, -.62), side=side, spread=3, **k); T9 = np.array([h.tip(f) for f in ('index', 'middle', 'thumb')]); h.c = T9.mean(0); h.r = min(.95, float(np.sort(np.linalg.norm(h.v - h.c, axis=1))[60])) + .03; h.wrinkle(wr, wet=.75 if s.water else .25); b, f = sphere(48, 32); m = ('pm0', 'pm1', 'pm3', 'pm2'); h.m = [poly('hm', b * h.r, f, q) for q in m]; return h
    def surf(s, t, C=()):
        if not s.water: return
        if s.wo: [D.objects.remove(o) for o in s.wo]
        s.wo = []
        for x in s.xs:
            r, a = np.meshgrid(np.linspace(0, 1, 60), np.linspace(0, 2 * np.pi, 90, endpoint=False), indexing='ij'); X, Y = 7.35 * r * np.cos(a), 7.35 * r * np.sin(a); Z = 4.7 + .05 * np.sin(1.4 * X + 6 * t) * np.cos(1.2 * Y - 5 * t)
            for cx, t0, k in C:
                u = t - t0
                if u > 0 and abs(cx - x) < .1: q = np.hypot(X, Y); Z += k * np.exp(-u * 3) * np.sin(q * 2.0 - 22 * u) * np.exp(-((q - 9 * u) / 2.5) ** 2)
            top = np.stack([X + x, Y, Z], -1).reshape(-1, 3); pr = np.linspace(4.65, .62, 16); rr = np.interp(pr, [.6, 2.4, 5.6], [4.35, 6.52, 7.5]); side = np.stack([np.stack([x + q * np.cos(a[0]), q * np.sin(a[0]), 0 * a[0] + z], -1) for q, z in zip(rr, pr)]).reshape(-1, 3); i = np.arange(76 * 90).reshape(76, 90); f = [tuple(v) for v in np.stack([i[:-1], i[1:], np.roll(i, -1, 1)[1:], np.roll(i, -1, 1)[:-1]], -1).reshape(-1, 4)] + [tuple(i[-1])]; s.wo.append(poly('bw', np.vstack([top, side]), f, 'water'))
    def move(s, h, x, z, j=0, hold=True, tilt=0.0, mx=None):
        """fingertips' middle at (x, 0, z); the held marble goes with it"""
        m = T_(x, 0, z) @ RY(tilt) @ T_(*(-h.c)); h.put(m)
        for i, o in enumerate(h.m): o.hide_render = not (hold and i == j % len(h.m)); o.matrix_world = T_(x, 0, z) @ RY(tilt) @ RX(.6 + j)
def drip(P, t, seed, n=26):
    g = np.random.default_rng(seed); return [(P + V(g.normal() * .8, g.normal() * .8, -g.uniform(.4, 1.6)), V(g.normal() * 4, g.normal() * 4, -g.uniform(0, 8)), g.uniform(.06, .20), t + g.uniform(0, .5)) for _ in range(n)]
@shot
class f14(Bowl):
    """the test: pick marbles out of water"""
    def build(s): s.bowl([0]); s.h = s.claw(); s.dd = Drops9(splash((0, 0, 4.8), 90, 40, 18, 3, (.07, .30), .42, 1.5) + splash((0, 0, 4.8), 60, 34, 12, 4, (.07, .26), 1.52, 1.5) + drip(V(0, 0, 9), 1.75, 5, 60))
    def frame(s, t, d):
        z = np.interp(t, [0, .25, .75, 1.20, 1.40, 2.0, 2.4, 3.1], [15, 10.5, 3.6, 2.9, 3.0, 11.0, 12.4, 12.8]); s.move(s.h, .3 * math.sin(2 * t), float(z), 0, t > 1.05, .10 * math.sin(3 * t)); s.surf(t, [(0, .40, .7), (0, 1.52, .8)]); s.dd.at(t, 4.7)
        take([(0, (V(13, -27, 17), V(0, 0, 7), 34), (V(6, -25, 12), V(0, 0, 6), 36)), (1.12, (V(8, -18, 7.0), V(0, 0, 4.4), 36), (V(7, -20, 10.5), V(0, 0, 10), 36)), (2.12, (V(-6, -14, 12), V(0, 0, 12.2), 42), (V(-1, -12.5, 11.4), V(0, 0, 12.0), 46))], t, d, 9, .02)
def tray(x): return lat([(0, .12), (4.6, .12), (5.4, .9), (5.6, .9), (4.9, .0), (0, 0)], 'enam', 80, (x, -13.5, 0))
class Race(Bowl):
    def pair(s, water, fast):
        s.bowl([-9.5, 9.5], water, 30); s.a = s.claw('r', 1, 1); s.b = s.claw('l', 0, -1); s.P = (fast, .92 if fast < .8 else fast); s.pile = {}; [tray(x) for x in (-9.5, 9.5)]; g = np.random.default_rng(1); s.sl = [[(x + g.normal() * 1.9, -13.5 + g.normal() * 1.6, .95 + .55 * (i // 4)) for i in range(9)] for x in (-9.5, 9.5)]; b, f = sphere(40, 26); s.pm = [[poly('pl', b * .78, f, f'pm{(i * 3 + k) % 7}') for i in range(9)] for k in range(2)]; s.dd = Drops9(sum([splash((x, 0, 4.8), 34, 34, 16, i + 7 * k, (.07, .26), .16 + i * P, 1.4) for k, (x, P) in enumerate(((-9.5, s.P[0]), (9.5, s.P[1]))) for i in range(4)], []) if water else [])
    def go(s, t):
        for k, (h, x, P) in enumerate(((s.a, -9.5, s.P[0]), (s.b, 9.5, s.P[1]))):
            n = int(t // P); u = t / P - n; y = np.interp(u, [0, .22, .34, .60, .74, 1], [0, 0, 0, -13.5, -13.5, 0]); z = np.interp(u, [0, .22, .34, .60, .74, 1], [9.5, 3.0, 3.0, 8.0, 4.0, 9.5]); s.move(h, x, float(z), n + k, .28 < u < .74); m = T_(0, float(y), 0); h.o.matrix_world = m @ h.o.matrix_world; [setattr(o, 'matrix_world', m @ o.matrix_world) for o in h.m]
            for i, o in enumerate(s.pm[k]): u_ = t - (i + .74) * P + .0; o.hide_render = u_ < 0; p = s.sl[k][i]; o.location = (p[0], p[1], p[2] + bounce(max(0, u_), 2.5, .10)) if u_ >= 0 else (0, 0, -9)
        s.surf(t, [(x, .16 * 1 + i * P, .5) for x, P in ((-9.5, s.P[0]), (9.5, s.P[1])) for i in range(4)]); s.dd.at(t, 4.7)
@shot
class f15(Race):
    """wrinkled against smooth"""
    def build(s): s.pair(True, .52)
    def frame(s, t, d): s.go(t); take([(0, (V(-5, -46, 30), V(0, -4, 5), 32), (V(3, -38, 25), V(-1, -4, 5), 33)), (1.10, (V(-1, -36, 17), V(-8, -6, 4), 36), (V(-3, -32, 19), V(-8.5, -6, 4), 38))], t, d, 11, .03)
@shot
class f16(Race):
    """dry marbles: a draw"""
    def build(s): s.pair(False, .80)
    def frame(s, t, d): s.go(t); take([(0, (V(6, -44, 27), V(0, -4, 5), 32), (V(-3, -36, 22), V(0, -4, 5), 33)), (1.38, (V(0, -50, 12), V(0, -7, 5), 30), (V(0, -45, 15), V(0, -6, 5), 31))], t, d, 11, .03)
class Press(Set):
    """a wet pane seen from behind: the fingertip lands on it"""
    expo = .1
    def pane(s):
        s.table(); matsf(); bx((0, 0, 9), (30, .5, 34), 'pane', .06); s.h = Hand9(curl=dict(index=(4, 6, 4), middle=(58, 72, 42), ring=(64, 76, 42), pinky=(68, 78, 42), thumb=(30, 25, 25)), d=(0, -.72, .69), n=(0, .69, .72)); h = s.h; m = h.own == 0; s.ti = h.v[m][np.argmin(h.v[m][:, 1])]; s.y0 = .26; area((-6, -14, 16), (0, 0, 10), 5, 1500, (1, .9, .8)); area((17, 5, 22), (0, 1, 10), 5, 3600, (.7, .86, 1.0)); [(setattr(o, 'visible_glossy', False), setattr(o, 'visible_camera', False), setattr(o, 'visible_transmission', False)) for o in D.objects if o.type == 'LIGHT']; s.o = []; g = np.random.default_rng(5); s.dr = [(g.uniform(-5.5, 5.5), g.uniform(4.5, 15), g.uniform(.07, .28), g.uniform(.2, 2.4)) for _ in range(150)]
    def press(s, y, amp=1):
        """y: how far the tip has gone past the glass; the pad goes flat on it"""
        h = s.h; h.wrinkle(amp, wet=.6); M_ = T_(-s.ti[0], s.y0 - s.ti[1] - y, 10 - s.ti[2]); v = h.cur + V(-s.ti[0], s.y0 - s.ti[1] - y, 10 - s.ti[2]); d_ = s.y0 + .012 - v[:, 1]; fl = d_ > 0; gr = np.clip(h.f * amp, 0, 1); v[fl, 1] = s.y0 + .012 + .16 * gr[fl] * np.clip(d_[fl] * 6, 0, 1); near = (d_ > -.6) & ~fl; v[near, 1] += 0; h.o.data.vertices.foreach_set('co', v.astype(np.float32).ravel()); h.o.data.update(); h.put(Matrix()); return v, fl
    def drops(s, t, hole=0.0):
        L = []
        for x, z, r, v in s.dr:
            zz = z - v * t * 1.1; 
            if zz < 3: zz += 12
            if hole and math.hypot(x, zz - 10) < hole: continue
            b, f = sphere(16, 11); L.append((b * V(r, r * .5, r * (1.15 + .1 * v)) + V(x + .06 * math.sin(5 * zz), .27, zz), f))
        v, f = merge(L); s.o.append(poly('pd', v, f, 'drop'))
@shot
class f17(Press):
    """only when it is wet: water sheets down the pane, the finger comes in and holds"""
    def build(s): s.pane(); plain('film9', (.7, .8, .8), .05)
    def frame(s, t, d):
        [D.objects.remove(o) for o in s.o]; s.o = []; X, Z = np.meshgrid(np.linspace(-9, 9, 150), np.linspace(1, 19, 170)); k = np.clip((1.6 * t * 9 - (19 - Z) + 2 * pn(X * .6, X * 0 + 3)) / 1.5, 0, 1); Y = .262 + k * (.10 + .10 * pn(X * 1.1 + .5 * np.sin(Z * .4), Z * .35 + 2.6 * t)); s.o.append(poly('sh', np.stack([X, Y, Z], -1).reshape(-1, 3), grid(150, 170), 'water')); s.drops(t); s.press(-7 * (1 - outq((t - .55) / .45)) + .16, 1); take([(0, (V(-6, -16, 13), V(0, 1, 10), 38), (V(-2, -11, 11), V(0, .3, 10), 42)), (1.15, (V(4.0, -7.4, 11.3), V(0, .3, 9.9), 44), (V(.6, -6.6, 10.2), V(0, .3, 9.9), 46))], t, d, 9, .015)
@shot
class f18(Bowl):
    """in water everything slips: smooth fingers lift a marble and it shoots out"""
    def build(s): s.bowl([0]); s.h = s.claw(wr=0); s.dd = Drops9(splash((0, 0, 4.8), 90, 40, 18, 3, (.07, .30), 1.74, 1.6) + drip(V(0, 0, 9), .25, 5, 50)); b, f = sphere(48, 32); s.fm = poly('fm', b * s.h.r * 1.3, f, 'pm3'); [setattr(o.data, 'validate', o.data.validate) if False else o.data.transform(Matrix.Scale(1.3, 4)) for o in s.h.m]
    def frame(s, t, d):
        a = 1.16; z = np.interp(t, [0, .55, 1.16, 1.40, 2.0, 2.4], [5.4, 9.8, 11.2, 12.4, 12.0, 12.0]); s.move(s.h, .12 * math.sin(40 * t) * (t < a), float(z), 2, t < a, .10 * math.sin(3 * t)); u = max(0, t - a); zz = 11.2 + 5.5 * u - 40 * u * u; s.fm.hide_render = not (t >= a and zz > 3.4); s.fm.location = (-1.6 * u, -3.0 * u, zz); s.fm.rotation_euler = (9 * u, 4 * u, 0); s.surf(t, [(0, .05, .6), (0, 1.72, .8)]); s.dd.at(t, 4.7); take([(0, (V(-7, -14, 10), V(0, 0, 8.4), 36), (V(-4.8, -11, 11.8), V(0, 0, 11.0), 42)), (a + .12, (V(-7, -18, 12.5), V(-.3, -.5, 9.4), 34), (V(-6, -17, 11.5), V(-.3, -.5, 8.0), 34))], t, d, 9, .02)
@shot
class f22(Bowl):
    """the wrinkled fingers close on a wet marble and hold it"""
    def build(s): s.bowl([0]); s.h = s.claw(); s.dd = Drops9(drip(V(0, 0, 9), .2, 9, 70)); [o.data.transform(Matrix.Scale(1.3, 4)) for o in s.h.m]
    def frame(s, t, d):
        z = np.interp(t, [0, .5, 1.0, 3], [5.4, 11.2, 12.2, 12.4]) + .10 * math.sin(30 * t) * (1.0 < t < 1.5); s.move(s.h, .25 * math.sin(6 * t), float(z), 2, True, .22 * math.sin(4.5 * t)); s.surf(t, [(0, .05, .7)]); s.dd.at(t, 4.7); take([(0, (V(-8, -15, 10), V(0, 0, 8.8), 36), (V(-6, -12.5, 14), V(0, 0, 11.5), 40)), (.95, (V(-4.5, -9.5, 12.6), V(0, 0, 12.2), 46), (V(-1.5, -7.8, 12.4), V(0, 0, 12.2), 50))], t, d, 9, .012)
def tire(R_=6.0, w=4.4, n=640, k=150, lug=1.0):
    """winter tyre with real tread blocks and sipes; axis x"""
    a, u = np.meshgrid(np.linspace(0, 2 * np.pi, n, endpoint=False), np.linspace(-1, 1, k), indexing='ij'); b = np.abs(u); base = R_ * (1 - .035 * np.clip(b, 0, .8) ** 2) - np.clip((b - .80) / .20, 0, 1) ** 2 * R_ * .34; x = u * w / 2 * (1 + .06 * np.clip((b - .8) * 5, 0, 1)); vee = a * 26 / (2 * np.pi) + 1.15 * b; gr = lambda q, e: np.clip((np.abs(((q) % 1) - .5) - (.5 - e)) / .035, 0, 1); g = np.maximum(gr(vee, .16), np.maximum(gr(u * 2.2 + .5, .085), 0)); si = .30 * gr(vee * 4 + .25 * np.sin(18 * u), .10); r = base - lug * .52 * R_ / 6 * np.maximum(g, si) * (b < .93); v = np.stack([x, r * np.cos(a), r * np.sin(a)], -1).reshape(-1, 3); i = np.arange(n * k).reshape(n, k); f = np.stack([i[:, :-1], np.roll(i, -1, 0)[:, :-1], np.roll(i, -1, 0)[:, 1:], i[:, 1:]], -1).reshape(-1, 4)[:, ::-1]
    o = poly('ty', v, f, 'rub9'); h = lat([(R_ * .60, -w * .47), (R_ * .56, -w * .40), (R_ * .50, -w * .2), (R_ * .46, w * .2), (R_ * .56, w * .40), (R_ * .60, w * .47)], 'chrome', 90); sp = [poly('spk9', *tube(np.array([(w * .28, 0, 0), (w * .34, R_ * .54 * math.cos(q), R_ * .54 * math.sin(q))]), [R_ * .13, R_ * .07], 16)[:2], 'chrome') for q in np.arange(5) * 2 * np.pi / 5]; hb = lat([(0, -w * .3), (R_ * .16, -w * .3), (R_ * .16, w * .36), (R_ * .10, w * .40), (0, w * .40)], 'chrome', 40); return o, h, sp, hb
def tireput(T9, m): o, h, sp, hb = T9; o.matrix_world = m; r = RY(math.pi / 2); h.matrix_world = m @ r; hb.matrix_world = m @ r; [setattr(q, 'matrix_world', m) for q in sp]
@shot
class f19(Shot):
    """grooves in a tyre throw the water out of the way"""
    haze = None; expo = .1
    def build(s):
        mats9(); matsf(); plain('rub9', (.030, .030, .032), .62, (.018, .018, .020), 3, .5, .02, .4, dirt=(.10, .085, .07), dk=.35, dsc=1.2); plain('road', (.055, .055, .058), .55, (.028, .028, .031), 2.6, 1.2, .16, .5, kind='world'); dark((.05, .06, .08), 1.0); X, Y = np.meshgrid(np.linspace(-70, 70, 200), np.linspace(-60, 90, 220)); poly('rd', np.stack([X, Y, .10 * fb(X * 1.3, Y * 1.3, 4)], -1).reshape(-1, 3), grid(200, 220), 'road'); s.T = tire(11, 8.5); s.g = np.random.default_rng(4); area((-30, -30, 34), (0, 0, 6), 16, 16000, (1.0, .80, .58)); area((34, 22, 26), (0, 0, 6), 16, 22000, (.52, .72, 1.0)); area((0, -40, 9), (0, 0, 5), 12, 3000, (1, .9, .8)); s.wo = None; s.dl = [(s.g.uniform(-1, 1), s.g.uniform(0, 1), s.g.uniform(-1, 1), s.g.uniform(.14, .75), s.g.uniform(.4, 1)) for _ in range(900)]; s.q = None; s.X, s.Y = np.meshgrid(np.linspace(-45, 45, 170), np.linspace(-40, 60, 190))
        for sg in (-1, 1):
            for i in range(6): b, f = sphere(20, 14); poly('bk', b * 1.4 + V(sg * (24 + 6 * i), 85, 12 + 2 * (i % 2)), f, 'lamp' if i % 2 else 'spk')
    def frame(s, t, d):
        w = 5.2; tireput(s.T, T_(0, 0, 10.7 + .10 * math.sin(31 * t)) @ RX(w * t)); 
        if s.wo: D.objects.remove(s.wo)
        b = np.abs(s.X); tr = np.exp(-((b - 6.2) / 1.5) ** 2) * 1.5 * np.exp(-((s.Y - 4) / 16) ** 2); und = np.clip(1 - b / 5.2, 0, 1) ** .3 * (s.Y > -5); Z = .60 + 1.6 * tr + .10 * fb(s.X * .5, s.Y * .5 - 9 * t, 3) - .55 * und + .8 * np.exp(-((s.Y + 9) / 2.2) ** 2 - (s.X / 5) ** 2); s.wo = poly('ww', np.stack([s.X, s.Y, Z], -1).reshape(-1, 3), grid(170, 190), 'water'); L = []
        if s.q: D.objects.remove(s.q)
        for a, ph, e, r, k in s.dl: u = (1.9 * t + ph) % 1; sg = 1 if e > 0 else -1; p = V(sg * (4.2 + 26 * k * u) + 1.2 * a, -7 + 30 * u + 3 * a, .8 + (23 * k * u - 24 * u * u) * (.4 + .6 * abs(e))); b9, f = sphere(8, 6); L.append((b9 * V(r, r * 2.0, r) * (1 - .4 * u) + p, f)) if p[2] > .2 else 0
        v, f = merge(L); s.q = poly('sp', v, f, 'drop'); take([(0, (V(-24, -34, 5), V(1, 0, 8), 28), (V(-7, -33, 4.2), V(1, 0, 7), 28))], t, d, 11, .10)
@shot
class f20(Bath):
    """nothing is broken: the hand plays in the water, shows itself, front and back"""
    def build(s): s.bath(duck=(20, 14)); s.h = Hand9(d=(0, 0, 1), n=(0, 1, 0), spread=9); s.h.wrinkle(1, wet=.75); s.dd = Drops9(splash((0, 0, 0), 150, 90, 45, 3, (.1, .45), .62, 4) + splash((0, 0, 0), 120, 80, 45, 9, (.1, .45), 1.42, 4), g=-330)
    def frame(s, t, d): z = np.interp(t, [0, .35, .62, .9, 1.2, 1.42, 1.8, 2.5], [7, 8.5, 1.5, 7.5, 8.5, 1.5, 7.5, 8]); s.h.put(T_(0, 0, float(z)) @ RZ(.9 * math.sin(3.2 * t)) @ RX(-.25 * math.sin(4 * t))); s.surf(t, [(0, 0, .62, 2.2), (0, 0, 1.42, 2.2)]); s.dd.at(t, -.5); take([(0, (V(-14, -44, 11), V(2, 0, 9), 34), (V(3, -36, 13), V(2, 0, 10), 35)), (1.55, (V(5, -20, 16), V(0, 0, 13), 38), (V(-3, -17, 15), V(0, 0, 14), 42))], t, d, 11, .05)
@shot
class f21(Shot):
    """winter tyres: the fingers drive off through the snow"""
    haze = None; expo = -.1
    def build(s):
        mats9(); matsf(); plain('rub9', (.030, .030, .032), .62, (.018, .018, .020), 3, .5, .02, .4); plain('snow', (.80, .83, .88), .8, (.70, .75, .84), .5, .8, .10, .3, sss=.5, srad=(.5, .7, 1.0), ssc=.5); dark((.10, .13, .20), 1.0); s.h = Hand9(curl=dict(index=(20, 10, 6), middle=(-8, 12, 8), ring=(72, 84, 45), pinky=(76, 86, 45), thumb=(36, 34, 30)), d=(0, .15, -1), n=(0, 1, .15), spread=4); s.h.wrinkle(1, wet=.4); s.tp = [s.h.J[f][3] for f in ('index', 'middle')]; s.W = [tire(1.55, 1.35, 420, 90, 1.5) for _ in s.tp]; s.wo = None; s.q = None; s.X, s.Y = np.meshgrid(np.linspace(-26, 30, 300), np.linspace(-16, 46, 150)); g = np.random.default_rng(2); s.sf = [(g.uniform(-22, 26), g.uniform(-24, 34), g.uniform(0, 26), g.uniform(.05, .16), g.uniform(5, 9)) for _ in range(420)]; s.sp = [(g.uniform(0, 1), g.normal(), g.uniform(.2, 1), g.uniform(.04, .16), g.integers(2)) for _ in range(260)]
        area((-24, -22, 26), (0, 0, 5), 12, 9000, (1.0, .78, .56)); area((26, 12, 22), (0, 0, 5), 14, 13000, (.45, .64, 1.0)); L = []
        for i in range(26): x, y, h = g.uniform(-60, 60), g.uniform(34, 70), g.uniform(14, 30); [L.append((lambda c: (c[0], c[1]))(tube(np.array([(x, y, h * k), (x, y, h * (k + .34))]), [h * .26 * (1.05 - k), .05], 12)[:2])) for k in (.1, .32, .54, .74)]
        v, f = merge(L); poly('trees', v, f, plain('pine9', (.10, .16, .13), .9, (.55, .60, .66), .5, 1.0, .3) or 'pine9')
    def frame(s, t, d):
        x = -9 + 8.5 * t + 1.5 * t * t; lz = min(p[2] for p in s.tp); H0 = 1.45 - lz; b = .22 * abs(math.sin(9 * t)); s.h.put(T_(x, 0, H0 + b) @ RY(.10)); WP = [V(x, 0, H0 + b) + np.array(RY(.10).to_3x3() @ Vector(p)) for p in s.tp]; [w.__setitem__(2, 1.42) for w in WP]
        for T9, p in zip(s.W, WP): tireput(T9, T_(*p) @ RZ(math.pi / 2) @ RX((x + 9) / 1.55))
        if s.wo: D.objects.remove(s.wo)
        Z = .55 * fb(s.X * .12, s.Y * .12, 4) + .12 * fb(s.X * .9, s.Y * .9, 3)
        for p in WP: w = np.abs(s.Y - p[1]); tr = (s.X < p[0]) * np.clip((.95 - w) / .18, 0, 1); Z = Z * (1 - tr) + tr * (-.18 + .16 * (np.sin(6.5 * s.X + 3.2 * w) > 0)) + (s.X < p[0] + 1) * .22 * np.exp(-((w - 1.15) / .25) ** 2)
        s.wo = poly('sn', np.stack([s.X, s.Y, Z], -1).reshape(-1, 3), grid(300, 150), 'snow'); L = []
        if s.q: D.objects.remove(s.q)
        for q, y, z, r, v in s.sf: b9, f = sphere(6, 5); L.append((b9 * r + V(q - 1.5 * t + .5 * math.sin(2 * t + z), y, (z - v * t) % 26), f))
        for ph, n, k, r, i in s.sp: u = (2.6 * t + ph) % 1; p = WP[i] + V(-1.2 - 7 * k * u, .8 * n * u + .4 * n, .1 + 8 * k * u - 10 * u * u); b9, f = sphere(6, 5); L.append((b9 * r + p, f))
        v, f = merge(L); s.q = poly('fl', v, f, 'snow'); take([(0, (V(-10, -27, 4), V(-6, 0, 5.5), 30), (V(-1, -22, 5), V(0, 0, 5.0), 32)), (1.12, (V(9, -12, 2.6), V(1.5, 0, 2.6), 34), (V(15, -20, 6), V(10.5, 0, 5.2), 30))], t, d, 11, .06)
SY.SHOTS[:] = SHOTS
if __name__ == '__main__':
    src = open(R9 + '/sylv/film.py').read(); exec(compile(src[src.index("    O, WD, SMP, job"):].replace('\n    ', '\n')[4:], 'main', 'exec'))
