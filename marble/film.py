# how does the colour get inside a marble.  python3 film.py OUT WIDTH SAMPLES JOB/N "shots" [still]     still: name or name@share
import os, sys, math, json, importlib.util; D9 = os.path.dirname(os.path.abspath(__file__)); R9 = os.path.dirname(D9)
_s = importlib.util.spec_from_file_location('sylvf', R9 + '/sylv/film.py'); SY = importlib.util.module_from_spec(_s); sys.modules['sylvf'] = SY; _s.loader.exec_module(SY)
globals().update({k: v for k, v in vars(SY).items() if not k.startswith('__')}); REG.clear(); REG_ = REG
WW = json.load(open(D9 + '/words.json')); END = WW[-1][1] + .35
SHOTS = [('m1', 0, 2.47, .7), ('m2', 2.47, 5.95, .5), ('m3', 5.95, 7.85, .6), ('m4', 7.85, 9.97, .5), ('m5', 9.97, 11.44, .6), ('m6', 11.44, 12.98, .7), ('m7', 12.98, 14.38, .5), ('m8', 14.38, 16.19, .7), ('m9', 16.19, 18.41, .7), ('m10', 18.41, 20.04, .5), ('m11', 20.04, 23.11, .7), ('m12', 23.11, 27.28, .6), ('m13', 27.28, 29.16, .7),
         ('m14', 29.16, 31.42, .5), ('m15', 31.42, 34.02, .5), ('m16', 34.02, 35.32, .5), ('m17', 35.32, 37.92, .6), ('m18', 37.92, 39.62, .5), ('m19', 39.62, 42.33, .5), ('m20', 42.33, 43.52, .6), ('m21', 43.52, 47.23, .6), ('m22', 47.23, 49.86, .6), ('m23', 49.86, END, .6)]
COL = ((.0, .34, .42), (.80, .78, .70), (.26, .025, .44)); LIT = ((.0, .55, .95), (1.0, .80, .50), (.40, .03, 1.0))
def cl(x, a=0.0, b=1.0): return min(b, max(a, x))
def outq(u): return 1 - (1 - cl(u)) ** 3
def bounce(t, h, d): a = t - d; return h * (1 - (max(0, t) / d) ** 2) if t < d else h * .10 * abs(math.sin(a * 9.0)) * math.exp(-a * 6)
def take(cuts, t, d, fstop=5.6, shake=.006):
    """cuts: (start, (pos, target, lens), (pos, target, lens)[, focus]): the camera never rests; it arrives fast and keeps gliding"""
    i = max(k for k, c in enumerate(cuts) if c[0] <= t + 1e-6 or k == 0); c = cuts[i]; t1 = cuts[i + 1][0] if i + 1 < len(cuts) else d; u = cl((t - c[0]) / max(.1, t1 - c[0])); g = .5 * outq(u * 1.5) + .5 * u
    p, q, l = (np.asarray(c[1][k], float) * (1 - g) + np.asarray(c[2][k], float) * g for k in range(3)); cam(p + hand(t, shake), q, float(l), c[3] if len(c) > 3 else None, fstop)
# ---------- materials: per object: color rgb = tint, alpha = heat (0 cold glass, 1 white hot)
def molt_nodes(n, v, k=1.0):
    """black-body glass: deep orange rim, yellow heart, slow streaks. returns an emission"""
    lw = n('ShaderNodeLayerWeight', i={'Blend': .42}); f = n.m('SUBTRACT', 1.0, lw.outputs['Facing']); st = n.noise(v, 1.6, 4, .6, .8); f = n.m('ADD', f, n.m('MULTIPLY', n.m('SUBTRACT', st, .5), .7)); cr = n('ShaderNodeValToRGB'); n.link(f, cr.inputs[0]); el = cr.color_ramp.elements
    for i, (p, c) in enumerate(((.0, (.42, .014, .0005)), (.38, (.85, .070, .001)), (.72, (1.35, .24, .006)), (1.0, (1.9, .62, .035)))): e = el[i] if i < 2 else el.new(p); e.position = p; e.color = (*c, 1)
    q = n('ShaderNodeEmission', i={'Strength': k}); n.link(cr.outputs[0], q.inputs[0]); return q
def flow(n, kind='rest'):
    mp = n('ShaderNodeMapping'); mp.name = 'flow'; n.link(coord(n, kind), mp.inputs[0]); return mp.outputs[0]
def setflow(name, x): M[name].node_tree.nodes['flow'].inputs['Location'].default_value = tuple(x)
def glass_nodes(n, tint=(.93, .98, .96), rough=.0, clear=.0):
    """solid glass that lets light through to what is inside it"""
    g = n('ShaderNodeBsdfGlass', i={'IOR': 1.48, 'Roughness': rough, 'Color': (*tint, 1)}); tr = n('ShaderNodeBsdfTransparent', i={'Color': (*(x * .95 for x in tint), 1)}); lp = n('ShaderNodeLightPath'); x = n('ShaderNodeMixShader'); n.link(n.m('MAXIMUM', lp.outputs['Is Shadow Ray'], n.m('MULTIPLY', lp.outputs['Is Diffuse Ray'], 1.0)), x.inputs[0]); n.link(g.outputs[0], x.inputs[1]); n.link(tr.outputs[0], x.inputs[2]); return x
def mats9():
    mats(); m, n = look.new('glass9'); kit.out(n, glass_nodes(n).outputs[0], False)
    m, n = look.new('molten'); e = molt_nodes(n, flow(n)); gl = n('ShaderNodeBsdfGlossy', i={'Roughness': .12}); fr = n('ShaderNodeFresnel', i={'IOR': 1.35}); x = n('ShaderNodeMixShader'); n.link(n.m('MULTIPLY', fr.outputs[0], .5), x.inputs[0]); n.link(e.outputs[0], x.inputs[1]); n.link(gl.outputs[0], x.inputs[2]); kit.out(n, x.outputs[0], False)
    m, n = look.new('moltsee'); lw = n('ShaderNodeLayerWeight', i={'Blend': .35}); e = molt_nodes(n, flow(n), .85); tr = n('ShaderNodeBsdfTransparent', i={'Color': (1.0, .80, .52, 1)}); x = n('ShaderNodeMixShader'); n.link(n.ramp(lw.outputs['Facing'], .10, .62, .13, .95), x.inputs[0]); n.link(tr.outputs[0], x.inputs[1]); n.link(e.outputs[0], x.inputs[2]); gl = n('ShaderNodeBsdfGlossy', i={'Roughness': .08}); fr = n('ShaderNodeFresnel', i={'IOR': 1.4}); y = n('ShaderNodeMixShader'); n.link(n.m('MULTIPLY', fr.outputs[0], .6), y.inputs[0]); n.link(x.outputs[0], y.inputs[1]); n.link(gl.outputs[0], y.inputs[2]); kit.out(n, y.outputs[0], False)
    m, n = look.new('gob'); oi = n('ShaderNodeObjectInfo'); g = glass_nodes(n); e = molt_nodes(n, flow(n), 1.0); x = n('ShaderNodeMixShader'); n.link(oi.outputs['Alpha'], x.inputs[0]); n.link(g.outputs[0], x.inputs[1]); n.link(e.outputs[0], x.inputs[2]); kit.out(n, x.outputs[0], False)
    m, n = look.new('shard'); oi = n('ShaderNodeObjectInfo'); tr = n('ShaderNodeBsdfTransparent'); n.link(oi.outputs['Color'], tr.inputs[0]); gl = n('ShaderNodeBsdfGlossy', i={'Roughness': .05}); fr = n('ShaderNodeFresnel', i={'IOR': 1.5}); a = n('ShaderNodeMixShader'); n.link(n.m('ADD', n.m('MULTIPLY', fr.outputs[0], .9), .06), a.inputs[0]); n.link(tr.outputs[0], a.inputs[1]); n.link(gl.outputs[0], a.inputs[2]); df = n('ShaderNodeBsdfDiffuse'); n.link(oi.outputs['Color'], df.inputs[0]); b = n('ShaderNodeMixShader', i={0: .10}); n.link(a.outputs[0], b.inputs[1]); n.link(df.outputs[0], b.inputs[2]); e = molt_nodes(n, coord(n, 'rest'), .9); c = n('ShaderNodeMixShader'); n.link(oi.outputs['Alpha'], c.inputs[0]); n.link(b.outputs[0], c.inputs[1]); n.link(e.outputs[0], c.inputs[2]); kit.out(n, c.outputs[0], False)
    for i, c in enumerate(COL): plain(f'vane{i}', c, .35, tuple(x * .55 for x in c), 3.2, .25, .01, .4, emi=LIT[i], es=.10); plain(f'hotc{i}', c, .4, tuple(x * .6 for x in c), 2.5, .2, .01, .3, emi=LIT[i], es=.42)
    plain('steel', (.34, .34, .35), .34, (.29, .285, .28), 14, .35, .004, .5, metal=1); plain('dsteel', (.12, .12, .125), .48, (.07, .06, .055), 9, .5, .006, .4, metal=.9, dirt=(.16, .07, .03), dk=.6, dsc=2); plain('brass9', (.55, .34, .10), .36, (.32, .18, .05), 12, .4, .003, metal=1); plain('refr', (.50, .40, .30), .85, (.32, .22, .15), 4, .9, .02, dirt=(.10, .06, .04), dk=.6, dsc=1.4)
    scan('conc', 'Plaster001', 5.0, 'world', tint=(.34, .32, .31), sat=.3, bump=.9, dist=.03, dirt=(.05, .04, .035), dk=.7, dsc=2.5); emit('spk', (1.0, .42, .08), 14); emit('lamp', (1.0, .72, .40), 9); brick()
def brick(scale=1.0):
    m, n = look.new('brick'); v = coord(n, 'rest'); w = n('ShaderNodeVectorMath', operation='ADD'); n.link(v, w.inputs[0]); q = n('ShaderNodeVectorMath', operation='SCALE', i={'Scale': .05}); no = n('ShaderNodeTexNoise', i={'Scale': 2.2, 'Detail': 3}); n.link(v, no.inputs['Vector']); n.link(no.outputs['Color'], q.inputs[0]); n.link(q.outputs[0], w.inputs[1])
    b = n('ShaderNodeTexBrick', i={'Color1': (.30, .085, .040, 1), 'Color2': (.17, .050, .028, 1), 'Mortar': (.16, .14, .12, 1), 'Scale': 1.0, 'Mortar Size': .028, 'Mortar Smooth': .35, 'Bias': -.1, 'Brick Width': .72, 'Row Height': .25}); n.link(w.outputs[0], b.inputs['Vector']); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, .9, 6, .7), .42, .72), .65), b.outputs['Color'], (.045, .032, .028)); c = n.mix(n.m('MULTIPLY', n.noise(v, 9, 5, .7), .5), c, (.10, .05, .035))
    p = n('ShaderNodeBsdfPrincipled', i={'Roughness': .9, 'Specular IOR Level': .2}); n.link(c, p.inputs['Base Color']); h = n.m('ADD', n.m('MULTIPLY', b.outputs['Fac'], -1.0), n.m('MULTIPLY', n.noise(v, 14, 5, .7), .35)); bp = n('ShaderNodeBump', i={'Strength': 1.0, 'Distance': .05}); n.link(h, bp.inputs['Height']); n.link(bp.outputs[0], p.inputs['Normal']); kit.out(n, p.outputs[0], False)
def wall(x0, x1, z0, z1, y, mat='brick', flip=False): X, Z = np.meshgrid(np.linspace(x0, x1, 40), np.linspace(z0, z1, 30)); return poly('wal', np.stack([X, 0 * X + y, Z], -1).reshape(-1, 3), grid(40, 30), mat, rest=np.stack([X, Z, 0 * X], -1).reshape(-1, 3))
def pipe(P, r, mat='dsteel', fl=True):
    """a pipe with flanges and bolts at its ends and bends"""
    P = np.asarray(P, float); q = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]): u, w = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b); k = min(2.2 * r, .45 * np.linalg.norm(a - b), .45 * np.linalg.norm(c - b)); s = np.linspace(0, 1, 9)[:, None]; q += list((1 - s) ** 2 * (b + u * k) + 2 * s * (1 - s) * b + s * s * (b + w * k))
    q.append(P[-1]); L = [tube(np.array(q), r, 28)[:2]]
    if fl:
        for a, b in ((P[0], P[1]), (P[-1], P[-2])): d = (b - a) / np.linalg.norm(b - a); L.append(tube(np.array([a + d * .02, a + d * (.02 + r * .32)]), r * 1.45, 28)[:2])
    v, f = merge(L); o = poly('pip', v, f, mat); return o
class Room(Shot):
    """the glass works: brick, pipes, girders, embers in the air"""
    haze = None; expo = .15
    def room(s, z0=-3.0, y=5.5, seed=1, warm=1.0, w=11):
        mats9(); dark((.020, .014, .012), 1.0); wall(-w, w, z0, z0 + 13, y); [bx((k * w, 0, z0 + 6.5), (.4, 24, 13), 'brick', .02) for k in (-1, 1)]; X, Y = np.meshgrid(np.linspace(-w, w, 60), np.linspace(-9, y, 60)); poly('flr', np.stack([X, Y, 0 * X + z0], -1).reshape(-1, 3), grid(60, 60), 'conc'); g = np.random.default_rng(seed)
        for x in (-5.2, 5.4): bx((x, y - .5, z0 + 6), (.5, .10, 13), 'dsteel', .02); [bx((x, y - .5 + a, z0 + 6), (.12, .5, 13), 'dsteel', .02) for a in (0,)]; [bx((x + b, y - .58, z), (.07, .07, .07), 'steel', .02) for z in np.arange(z0 + .4, z0 + 12, .8) for b in (-.17, .17)]
        pipe([(-10, y - .6, z0 + 7.6), (-3.2, y - .6, z0 + 7.6), (-3.2, y - .6, z0 + 13)], .26); pipe([(10, y - .7, z0 + 5.6), (3.4, y - .7, z0 + 5.6), (3.4, y - .7, z0 - .2)], .20, 'brass9'); pipe([(-10, y - .5, z0 + 3.2), (-6.6, y - .5, z0 + 3.2), (-6.6, y - .5, z0 - .2)], .16, 'steel')
        for x, z in ((-7.6, z0 + 9.4), (.4, z0 + 10.4), (7.8, z0 + 9.0)): lat([(.02, .5), (.10, .42), (.55, .02), (.58, 0), (.52, .02), (.08, .36)], 'dsteel', 40, (x, y - 1.1, z)); v, f = sphere(20, 14); poly('blb', v * .16 + V(x, y - 1.1, z + .10), f, 'lamp'); point((x, y - 1.2, z - .15), .16, 90 * warm, (1.0, .62, .30))
        s.eb = [(g.uniform(-3.5, 3.5), g.uniform(-3.0, 3.5), g.uniform(-3, 6), g.uniform(.5, 1.6), g.uniform(0, 6.3), g.uniform(.008, .022)) for _ in range(46)]; s.eo = None
    def embers(s, t):
        if s.eo: D.objects.remove(s.eo)
        L = []
        for x, y, z, sp, a, r in s.eb: zz = (z + 3 + sp * t) % 9 - 3; p = V(x + .3 * math.sin(1.7 * t + a), y + .2 * math.cos(1.3 * t + a), zz); L.append(tube(np.array([p, p + V(.03 * math.cos(a), 0, .05 * sp)]), [r, r * .4], 5)[:2])
        v, f = merge(L); s.eo = poly('emb', v, f, 'spk', False); s.eo.visible_shadow = False
class Set(Shot):
    """our table and the green backdrop"""
    haze = None; expo = .10
    def table(s):
        mats9(); dark((.012, .030, .022), 1.0); scan('tbl', 'wood_table_worn', 7.5, 'world', tint=(.62, .48, .38), sat=1.0, bump=.8, dist=.04); g = 1.9
        for i in range(-5, 6): bx((0, i * g, -.15), (40, g - .035, .3), 'tbl', .04)
        plain('green', (.006, .115, .060), .85, (.004, .070, .038), .5, .1, .01); a = np.linspace(0, 1, 40); yy = np.where(a < .4, 9 + a * 20, 17 + 5 * np.sin((a - .4) / .6 * np.pi / 2)); zz = np.where(a < .4, -1.2, -1.2 + 26 * np.clip((a - .4) / .6, 0, 1) ** 1.5); X, K_ = np.meshgrid(np.linspace(-42, 42, 30), np.arange(40)); poly('bkd', np.stack([X, yy[K_], zz[K_]], -1).reshape(-1, 3), grid(30, 40), 'green')
        area((-5.5, -6.5, 8.5), (0, 0, .8), 3.4, 900, (1.0, .84, .66)); area((6.5, -1.0, 6.0), (0, 0, 1), 2.6, 480, (.72, .90, 1.0)); area((1.5, 7.5, 6.5), (0, 0, 1), 3.2, 620, (1.0, .90, .72)); area((0, 5, 13), (0, 17, 6), 7, 1500, (.8, 1.0, .85))
def vanes(r=1.0, hot=False, n=(34, 60), twist=1.9, name='vn'):
    """three leaves of colour that meet on the axis and turn round it"""
    L = []
    for i in range(3):
        U, Z = np.meshgrid(np.linspace(0, 1, n[0]), np.linspace(-1, 1, n[1])); w = .56 * np.clip(1 - np.abs(Z) ** 2.4, 0, 1) ** .62; rr = U * w; a = 2 * np.pi * i / 3 + twist * Z * .55 + 1.25 * U ** 1.5 + .10 * np.sin(5 * Z + i); o = poly(name, r * np.stack([rr * np.cos(a), rr * np.sin(a), Z * .76 + .05 * U * np.sin(3 * Z + 2 * i)], -1).reshape(-1, 3), grid(*n), f'hotc{i}' if hot else f'vane{i}'); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .040 * r; m.offset = 0; L.append(o)
    return L
class Marb:
    """a glass ball with its colour"""
    def __init__(s, r=1.0, bub=26, seed=1, look_='glass9'):
        v, f = sphere(96, 64); s.g = poly('ball', v * r, f, look_); s.v = vanes(r); s.L = [s.g] + s.v; g = np.random.default_rng(seed); B = []
        for _ in range(bub): p = g.normal(size=3); p *= g.uniform(.45, .90) / np.linalg.norm(p); a, b = sphere(10, 8); B.append((a * g.uniform(.006, .018) + p, b))
        if B: a, b = merge(B); m, n = (None, None); s.b = poly('bub', a * r, b, 'bubm' if 'bubm' in M else bubm()); s.L.append(s.b)
    def put(s, p, R=None, k=1.0): m = Matrix.Translation(Vector(p)) @ (R or Matrix()) @ Matrix.Scale(k, 4); [setattr(o, 'matrix_world', m) for o in s.L]
def bubm(): m, n = look.new('bubm'); g = n('ShaderNodeBsdfGlossy', i={'Roughness': .03, 'Color': (.9, .95, 1, 1)}); kit.out(n, g.outputs[0], False); return 'bubm'
RX = lambda a: Matrix.Rotation(a, 4, 'X'); RY = lambda a: Matrix.Rotation(a, 4, 'Y'); RZ = lambda a: Matrix.Rotation(a, 4, 'Z')
def smalls(P, seed=5):
    """other marbles on the table, painted look, cheap"""
    g = np.random.default_rng(seed); L = []; PAL = ((.75, .08, .03), (.02, .20, .60), (.85, .45, .02), (.02, .42, .16), (.62, .62, .58), (.03, .03, .05), (.55, .03, .22))
    for i, (x, y, r) in enumerate(P):
        nm = f'pm{i % 7}'
        if nm not in M: m, n = look.new(nm); v = coord(n, 'rest'); a = n.noise(v, 1.5, 3, .5, 2.5); c = n.mix(n.ramp(a, .44, .54), PAL[i % 7], PAL[(i + 3) % 7]); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .06, 'Specular IOR Level': .6, 'Coat Weight': .5}); n.link(c, b.inputs['Base Color']); kit.out(n, b.outputs[0], False)
        v, f = sphere(48, 32); o = poly('pm', v * r, f, nm); o.location = (x, y, r); L.append(o)
    return L
SM9 = ((2.3, 1.6, .62), (-2.6, 1.9, .70), (1.7, 3.3, .55), (-1.0, 3.4, .62), (3.4, 3.0, .66), (-3.9, 3.6, .6), (3.1, -.3, .5), (-3.0, -.6, .55))
@shot
class m1(Set):
    """the marble rolls in, knocks two others away and spins to a stop in front of us"""
    def build(s): s.table(); s.m = Marb(); s.o = smalls(SM9)
    def frame(s, t, d):
        x = -7.5 * (1 - outq((t + .25) / 1.25)); s.m.put((x, 0, 1), RY(x * 1.0 + .0) @ RX(.35) @ RZ(.9 * t))
        for i, (o, (a, b, r)) in enumerate(zip(s.o, SM9)): k = outq((t - (.10 + .11 * (i % 4))) / 1.6) if i in (1, 3, 5, 7) else outq((t - .55) / 1.7) * .55; dx = (1.5 if a < 0 else .9) * k; o.location = (a + dx * (1 if a > 0 else -1), b + .7 * k, r); o.rotation_euler = (0, dx / r, .3 * k)
        take([(0, (V(3.2, -8.8, 2.1), V(-.6, 0, 1.0), 40), (V(-2.0, -5.6, 1.7), V(0, 0, 1.0), 46))], t, d, 5.6)
@shot
class m2(Set):
    """it lifts and turns in the light: no hole, no crack"""
    def build(s): s.table(); s.m = Marb(); s.o = smalls(SM9)
    def frame(s, t, d):
        z = 1 + .75 * ease(t / .7) + .05 * math.sin(3 * t); a = 2.6 * t + .9 * math.sin(1.9 * t); s.m.put((0, 0, z), RX(.35 + 1.5 * ease((t - .5) / 1.0) - .9 * ease((t - 2.0) / .9)) @ RY(.9 * ease((t - 1.3) / .8)) @ RZ(2.2 + a))
        for i, (o, (a_, b, r)) in enumerate(zip(s.o, SM9)): o.location = (a_ * 1.35, b + .5, r); o.rotation_euler = (.4 * t * (-1) ** i, 0, .3 * t); o.location.x += .06 * math.sin(2 * t + i)
        take([(0, (V(-2.4, -5.2, 1.9), V(0, 0, 1.55), 44), (V(1.9, -4.3, 2.7), V(0, 0, 1.75), 50)), (2.02, (V(1.6, -2.5, 2.9), V(.10, -.4, 1.85), 40), (V(-1.5, -2.35, 1.35), V(0, -.3, 1.75), 44))], t, d, 5.6)
@shot
class m3(Set):
    """right through the glass, in between the leaves of colour"""
    expo = .25
    def build(s): s.table(); s.m = Marb(bub=60); area((2.2, -2.0, 3.4), (0, 0, 1.7), 1.0, 160, (1, .95, .88)); s.o = smalls(SM9)
    def frame(s, t, d): s.m.put((0, 0, 1.75), RX(1.15) @ RZ(1.5 + 1.3 * t)); u = .35 * (t / d) + .65 * ease(t / d); take([(0, (V(.9, -3.2, 2.5), V(0, 0, 1.75), 42), (V(-.25, -1.02, 1.95), V(.05, 0, 1.72), 30))], u * d, d, 7, .004)
# ---------- broken bottles
def bottle(tint, seed, n=40):
    """a wine bottle already cut into pieces: [(object, centre)]"""
    pr = np.array([(.02, .06), (.34, .0), (.37, .04), (.37, .9), (.36, 1.02), (.27, 1.20), (.145, 1.36), (.125, 1.46), (.12, 1.80), (.15, 1.81), (.15, 1.90), (.12, 1.91)]); t = np.linspace(0, len(pr) - 1, 64); R_, Z = np.interp(t, range(len(pr)), pr[:, 0]), np.interp(t, range(len(pr)), pr[:, 1]); k = 60; a = np.linspace(0, 2 * np.pi, k, endpoint=False); v = np.stack([R_[:, None] * np.cos(a), R_[:, None] * np.sin(a), np.repeat(Z[:, None], k, 1)], -1).reshape(-1, 3); f = np.array([(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(63) for j in range(k)])
    g = np.random.default_rng(seed); c = v[f].mean(1); S_ = c[g.choice(len(c), n, False)] + g.normal(size=(n, 3)) * .04; w = c + .05 * np.stack([pn(c[:, 0] * 9 + seed, c[:, 2] * 9), pn(c[:, 1] * 9, c[:, 2] * 9 + 5), pn(c[:, 2] * 8, c[:, 0] * 8)], -1); lab = np.argmin(((w[:, None] - S_[None]) ** 2).sum(-1), 1); L = []
    for i in range(n):
        q = f[lab == i]
        if len(q) == 0: continue
        u, inv = np.unique(q, return_inverse=True); cc = v[u].mean(0); o = poly('sh', v[u] - cc, inv.reshape(-1, 4), 'shard', rest=v[u]); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .028; e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = .7; o.color = (*tint, 0); L.append((o, cc))
    return L
GR = ((.05, .42, .12), (.50, .20, .025), (.55, .78, .74))
@shot
class m4(Room):
    """three bottles drop on the steel bed one after the other and burst towards us"""
    def build(s):
        s.room(z0=-1.6, y=4.6); bx((0, .6, -.14), (7.4, 3.4, .28), 'dsteel', .04); [bx((0, y, .10), (7.4, .16, .5), 'steel', .03) for y in (-1.15, 2.3)]; s.B = [bottle(GR[i], i + 3) for i in range(3)]; g = np.random.default_rng(4); s.K = [[(g.normal(size=3) * V(1.1, 1.0, .7) + V(0, -.5, 2.0), g.normal(size=3) * 5, g.uniform(.03, .10)) for _ in b] for b in s.B]; s.X = [(-1.15, .5, .10), (1.05, .7, .62), (0, .1, 1.18)]; s.dust = [shardlet(g, GR[i % 3], .05, .14) for i in range(90)]; s.dk = [(g.normal(size=3) * V(1.6, 1.3, .8) + V(0, -.6, 2.6), g.normal(size=3) * 7, i % 3) for i in range(90)]
        area((-3.4, -3.8, 4.4), (0, .4, .6), 1.8, 420, (1.0, .74, .48)); area((3.6, 2.8, 4.0), (0, .4, .6), 1.5, 420, (.62, .84, 1.0)); area((0, -3.5, 1.2), (0, .5, .6), 1.6, 70, (1, .9, .8))
    def frame(s, t, d):
        s.embers(t)
        for b, K_, (x, y, th) in zip(s.B, s.K, s.X):
            u = t - th; q = Matrix.Translation((x, y, max(0, 5.0 * -min(0, u) * 1.6 - 4.9 * 0) + .02)) @ RY(.35 + 1.3 * min(0, u)) @ RX(.25 + .9 * min(0, u)); hit = Matrix.Translation((x, y, .02)) @ RY(.35) @ RX(.25)
            for (o, c), (vel, w, fl) in zip(b, K_):
                if u < 0: o.matrix_world = q @ Matrix.Translation(Vector(c)); continue
                p = hit @ Vector(c); rad = Vector((p.x - x, p.y - y, 0)); vv = Vector(vel) + rad * 5.0; z = p.z * (1 - min(1, u * 1.5) * .0) + vv.z * u - 4.9 * u * u; tl = (vv.z + math.sqrt(max(0, vv.z ** 2 + 19.6 * max(0, p.z - fl)))) / 9.8; uu = min(u, tl); o.matrix_world = Matrix.Translation((p.x + vv.x * uu, p.y + vv.y * uu, max(fl, z) if u < tl else fl + .12 * abs(math.sin((u - tl) * 14)) * math.exp(-(u - tl) * 9))) @ Euler([a * uu for a in w]).to_matrix().to_4x4() @ RY(.35) @ RX(.25)
        for o, (vel, w, i) in zip(s.dust, s.dk): x, y, th = s.X[i]; u = t - th; o.hide_render = u < 0; tl = vel[2] / 4.9; uu = min(max(0, u), tl); o.matrix_world = Matrix.Translation((x + vel[0] * uu, y + vel[1] * uu, .05 + max(0, vel[2] * uu - 4.9 * uu * uu))) @ Euler([a * uu for a in w]).to_matrix().to_4x4()
        take([(0, (V(-2.2, -4.3, 1.1), V(-.5, .4, .9), 34), (V(-.6, -3.3, .8), V(.2, .4, .6), 34)), (1.12, (V(1.9, -3.0, 2.5), V(0, .3, .5), 36), (V(-.7, -2.5, .75), V(.1, .3, .35), 38))], t, d, 5.6, .012)
def shardlet(g, tint, a=.08, b=.24):
    r = g.uniform(a, b); n = int(g.integers(3, 6)); an = np.sort(g.uniform(0, 6.28, n)); p = np.stack([np.cos(an) * r * g.uniform(.6, 1.3, n), np.sin(an) * r * g.uniform(.5, 1.2, n), g.normal(size=n) * r * .08], -1); th = V(0, 0, .022); v = np.vstack([p, p + th]); f = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; o = poly('sl', v, f, 'shard', False); o.color = (*tint, 0); return o
@shot
class m5(Room):
    """the glass pours down a chute into the mouth of the furnace"""
    expo = .1
    def build(s):
        s.room(z0=-3, y=4.2); g = np.random.default_rng(9)          # furnace front with a round-topped mouth
        a = np.linspace(0, np.pi, 40); IN = np.vstack([[(1.25, -1.0)], np.stack([1.25 * np.cos(a), .55 + 1.05 * np.sin(a)], -1), [(-1.25, -1.0)]]); 
        for i in range(len(IN) - 1): p, q = IN[i], IN[i + 1]; m_ = (p + q) / 2; dd = q - p; L_ = np.linalg.norm(dd); an = math.degrees(math.atan2(dd[1], dd[0])); nn = V(dd[1], -dd[0]) / L_; n_ = max(1, int(L_ / .26)); [poly('arch', *box((0, 0, 0), (L_ / n_ * 1.02 + .02, 1.0, .42), None, .03), 'refr', False).__setattr__('matrix_world', Matrix.Translation((*((p + dd * (j + .5) / n_) + nn * .20).tolist()[:1], 2.4, ((p + dd * (j + .5) / n_) + nn * .20)[1])) @ RY(-math.radians(an))) for j in range(n_)]
        bx((-3.0, 2.8, .4), (3.0, 1.6, 6.8), 'brick', .02); bx((3.0, 2.8, .4), (3.0, 1.6, 6.8), 'brick', .02); bx((0, 2.8, 3.1), (3.4, 1.6, 2.6), 'brick', .02); bx((0, 2.2, -2.0), (4.4, 2.2, 1.9), 'refr', .05); [bx((x, 1.95, .4), (.16, .12, 6.8), 'dsteel', .02) for x in (-1.75, 1.75)]; bx((0, 1.95, 2.05), (4.6, .12, .18), 'dsteel', .02)
        X, Y = np.meshgrid(np.linspace(-2, 2, 90), np.linspace(1.6, 6.2, 90)); s.lk = poly('lake', np.stack([X, Y, -.78 + .05 * fb(X * 2, Y * 2, 3)], -1).reshape(-1, 3), grid(90, 90), 'molten'); wall(-2.4, 2.4, -1.2, 2.6, 6.2, 'refr'); s.f = point((0, 3.6, .7), .5, 900, (1.0, .42, .12)); s.f2 = area((0, 1.9, .5), (0, -4, 0), 1.6, 420, (1.0, .45, .14))
        for q in ((-.62, 0), (.62, 0)): poly('ch', *box((q[0], -.55, 1.55), (.06, 3.4, .42), rot(-24), .01), 'steel')
        poly('ch', *box((0, -.55, 1.40), (1.26, 3.4, .06), rot(-24), .01), 'steel'); s.S = [(shardlet(g, GR[i % 3], .07, .20), g.uniform(-.5, .5), g.uniform(-.7, 1.35), g.uniform(-4, 4, 3), g.uniform(-.35, 1.0)) for i in range(420)]; area((-3.4, -4.4, 3.8), (0, 0, 1), 1.6, 260, (1.0, .80, .60)); area((3.8, -2.6, 3.2), (0, 0, .8), 1.4, 170, (.55, .76, 1.0))
    def frame(s, t, d):
        s.embers(t); setflow('molten', (0, .8 * t, 0)); fl = 1 + .15 * math.sin(17 * t) + .1 * math.sin(29 * t); s.f.data.energy = 900 * fl; s.f2.data.energy = 420 * fl
        for o, x, t0, w, h in s.S:
            u = (t - t0 + .55); o.hide_render = u < 0; y = -2.1 + 1.3 * u + 1.2 * u * u; L_ = 1.02
            if y < L_: z = 1.47 + (-.55 - y) * math.tan(math.radians(24)) + .04 + h; o.color[3] = 0
            else: v0 = 2.6; uu = (y - L_) / v0; z = .77 + h - 1.25 * uu - 4.9 * uu * uu; o.color[3] = cl(uu * 2.0) * .85
            if z < -.74: o.hide_render = True
            o.matrix_world = Matrix.Translation((x * (1 + .25 * max(0, y - 1)), y, z)) @ Euler([a * u for a in w]).to_matrix().to_4x4()
        take([(0, (V(-2.6, -4.6, 4.3), V(0, .4, 1.0), 32), (V(.25, -2.9, 3.5), V(.02, 1.7, .1), 34))], t, d, 5.6, .010)
@shot
class m6(Room):
    """the needle of the furnace gauge races past a thousand two hundred"""
    def build(s):
        s.room(z0=-3, y=1.2); R = 1.0; plain('face', (.78, .72, .58), .6, (.62, .54, .40), 2, .15, .003, dirt=(.30, .20, .10), dk=.4, dsc=1.6); plain('ink', (.02, .018, .016), .6); plain('needl', (.70, .03, .015), .45); r = RX(math.pi / 2)
        o = lat([(R, 0), (R, .029)], 'face', 96); e_ = o.modifiers.new('e', 'EDGE_SPLIT'); e_.split_angle = .5; o.matrix_world = Matrix.Translation((0, .45, .2)) @ r; o = lat([(R * .98, -.12), (R * 1.16, -.12), (R * 1.20, .06), (R * 1.12, .15), (R * 1.0, .12), (R * .98, .02)], 'brass9', 128); o.matrix_world = Matrix.Translation((0, .45, .2)) @ r; L, H_ = [], []; A0, A1 = 225, -45; s.an = lambda v: math.radians(A0 + (A1 - A0) * v / 1600)
        for v in range(0, 1601, 40): a = s.an(v); big_ = v % 200 == 0; l = .15 if big_ else .08; c = V(math.cos(a), 0, math.sin(a)); (H_ if v >= 1200 else L).append(tube(np.array([c * (.90 - l), c * .90]) + V(0, .42, .2), .016 if big_ else .008, 6)[:2])
        for q, m in ((L, 'ink'), (H_, 'needl')): v, f = merge(q); poly('tk', v, f, m)
        for v in (0, 400, 800, 1200, 1600): a = s.an(v); decal(words([(str(v), 260)], 700, 400), (.60 * math.cos(a), .416, .2 + .60 * math.sin(a)), .42 if v != 1200 else .56, .24 if v != 1200 else .32, (.02, .02, .02) if v < 1200 else (.62, .02, .01), depth=.001)
        decal(words([('C°' if False else '°C', 300)], 500, 400), (0, .416, -.32), .30, .24, depth=.001); v, f = tube(np.array([(-.22, 0, 0), (0, 0, 0), (.70, 0, 0), (.84, 0, 0)]), [.035, .040, .022, .003], 10)[:2]; s.n = poly('nd', v, f, 'needl'); o = lat([(0, .10), (.08, .08), (.09, 0)], 'brass9', 32); o.matrix_world = Matrix.Translation((0, .42, .2)) @ r
        pipe([(0, .75, -1.05), (0, .75, -3.4)], .16, 'brass9'); pipe([(-4, .8, 1.9), (-1.7, .8, 1.9), (-1.7, .8, -3.4)], .22); pipe([(2.0, .8, 4), (2.0, .8, -3.4)], .28); s.f = area((-1.8, -2.6, -2.2), (0, .4, .2), 1.6, 150, (1.0, .36, .08)); area((1.8, -2.2, 2.6), (0, .4, .2), .9, 110, (1.0, .86, .70)); area((-2.4, -1.2, 2.0), (0, .4, .2), .8, 60, (.6, .8, 1.0))
    def frame(s, t, d):
        s.embers(t); v = 380 + 880 * outq((t - .02) / .62) + 26 * math.sin(38 * t) * math.exp(-max(0, t - .4) * 1.2) * cl(t * 4); s.n.matrix_world = Matrix.Translation((0, .36, .2)) @ RY(-s.an(v)); s.f.data.energy = 150 + 330 * cl((v - 380) / 880) * (1 + .15 * math.sin(23 * t)); j = .006 * math.sin(71 * t) * cl((v - 900) / 300)
        take([(0, (V(-1.5, -2.6, -.5), V(-.1, .4, .15), 36), (V(.60, -1.95, .50), V(.27, .4, .25), 35))], t, d, 5.6, .006 + abs(j))
class Lake(Room):
    """inside the furnace"""
    expo = -.25
    def lake(s):
        mats9(); dark((.10, .022, .004), 1.0); s.X, s.Y = np.meshgrid(np.linspace(-7, 7, 170), np.linspace(-6, 9, 180)); s.lk = None; m, n = look.new('lava'); v = flow(n, 'world'); a = n.noise(v, .55, 7, .60, 1.8); b = n.noise(v, 2.4, 5, .6, .9); f = n.m('ADD', n.m('MULTIPLY', a, .8), n.m('MULTIPLY', b, .25)); cr = n('ShaderNodeValToRGB'); n.link(f, cr.inputs[0]); el = cr.color_ramp.elements
        for i, (p, c) in enumerate(((.36, (.10, .005, .0004)), (.46, (.50, .035, .001)), (.55, (1.15, .18, .004)), (.68, (2.1, .72, .05)))): e = el[i] if i < 2 else el.new(p); e.position = p; e.color = (*c, 1)
        q = n('ShaderNodeEmission'); n.link(cr.outputs[0], q.inputs[0]); gl = n('ShaderNodeBsdfGlossy', i={'Roughness': .10}); fr = n('ShaderNodeFresnel', i={'IOR': 1.4}); x = n('ShaderNodeMixShader'); n.link(n.m('MULTIPLY', fr.outputs[0], .7), x.inputs[0]); n.link(q.outputs[0], x.inputs[1]); n.link(gl.outputs[0], x.inputs[2]); kit.out(n, x.outputs[0], False)
        a = np.linspace(-.05, np.pi + .05, 60); y = np.linspace(-6, 9, 40); A_, Y = np.meshgrid(a, y); poly('vault', np.stack([5.2 * np.cos(A_), Y, -.3 + 4.4 * np.sin(A_)], -1).reshape(-1, 3), grid(60, 40), 'brick', rest=np.stack([A_ * 4.6, Y, 0 * Y], -1).reshape(-1, 3)); wall(-6, 6, -1, 5, 8.6); s.fl = [point((x, y_, .9), .5, 170, (1.0, .40, .10)) for x, y_ in ((-2.6, 2.2), (2.6, 3.8), (0, 6.4))]; s.F = [Fire((x, 7.6, -.1), 2.6, 'fireA', 120, i, i * .7, .1, 1, 1.1, embers=12) for i, x in enumerate((-2.4, 0, 2.4))]
    def wave(s, t, pos=(0, 0)):
        if s.lk: D.objects.remove(s.lk)
        Z = .10 * fb(s.X * .7 + .25 * t, s.Y * .7 - .35 * t, 4) + .03 * np.sin(3 * s.X + 4 * t) * np.exp(-((s.X) ** 2 + (s.Y - 1) ** 2) / 3); s.lk = poly('lk', np.stack([s.X, s.Y, Z], -1).reshape(-1, 3), grid(170, 180), 'lava'); setflow('lava', (.10 * t, -.35 * t, .12 * t)); [setattr(l.data, 'energy', 170 * (1 + .2 * math.sin(13 * t + i * 2))) for i, l in enumerate(s.fl)]
@shot
class m7(Lake):
    """pieces of bottle splash into the melt, glow, sag and are gone"""
    def build(s):
        s.lake(); g = np.random.default_rng(6); s.S = [(shardlet(g, GR[i % 3], .10, .30), V(g.normal() * 1.0, 1.0 + g.normal() * .9, 0), g.uniform(-.8, .75), g.uniform(-5, 5, 3)) for i in range(130)]; s.b = bottle(GR[0], 5, 14); area((0, -3.5, 3.0), (0, 1, 0), 1.4, 160, (1.0, .82, .60))
    def frame(s, t, d):
        s.wave(t); c = V(-1.1, -2.3, 1.0)
        for f in s.F: f.frame(t, c)
        for o, p, t0, w in s.S: u = t - t0; z = 2.6 - 6.0 * u if u < .42 else .06 - .30 * cl((u - .42) / .75); o.hide_render = u < 0 or u > 1.25; h = cl((u - .30) / .50); o.color[3] = h; k = 1 - .35 * h; o.matrix_world = Matrix.Translation((*p[:2], z)) @ Euler([a * min(u, .42) for a in w]).to_matrix().to_4x4() @ Matrix.Diagonal((1 + .5 * h, 1 + .5 * h, k, 1))
        for o, c_ in s.b: u = t - .28; z = 2.0 - 5.0 * u if u < .40 else -.25 * 1 - .55 * cl((u - .40) / .8); h = cl((u - .35) / .6); o.hide_render = u < 0; o.color[3] = h; o.matrix_world = Matrix.Translation((.1, .5, z + .25)) @ RX(1.15) @ RY(.4) @ Matrix.Diagonal((1 + .25 * h, 1 + .25 * h, 1 - .3 * h, 1)) @ Matrix.Translation(Vector(c_) - Vector((0, 0, .9)))
        take([(0, (V(-1.7, -3.0, 1.9), V(0, .9, .1), 32), (V(1.0, -1.9, 1.05), V(.05, .7, .0), 34))], t, d, 5.6, .010)
@shot
class m8(Lake):
    """an iron lifts a rope of melt; it folds back on itself like honey"""
    def build(s): s.lake(); s.o = []; s.rod = poly('rod', *tube(np.array([(0, 0, 0), (0, 0, .5), (0, 0, 5.0)]), [.10, .075, .075], 24)[:2], 'dsteel'); area((-2.2, -3.0, 3.2), (0, .8, 1), 1.0, 130, (1.0, .85, .65))
    def frame(s, t, d):
        s.wave(t); c = V(0, -3, 1); [f.frame(t, c) for f in s.F]; [D.objects.remove(o) for o in s.o]; s.o = []; h = 2.2 * outq((t + .20) / .75); x = .18 * math.sin(1.7 * t); s.rod.matrix_world = Matrix.Translation((x, .8, h - .06)) @ RY(.42) @ RX(-.18); a = np.linspace(0, 1, 90); zc = .10 + .16 * cl(t - .3); nt = 2.6 * max(0, t - .25)
        L = [(x + .06 * math.sin(4 * u + 3 * t) * u, .8, h - (h - zc) * u) for u in a]; r = list(.075 + .16 * np.exp(-a * 7) + .05 * a ** 5)
        for u in np.linspace(0, 1, int(26 * nt) + 2)[1:]: an = 2 * math.pi * (nt * u) + 2; rr = .24 * min(1, u * 6); L.append((x + .06 * math.sin(4 + 3 * t) + rr * math.cos(an), .8 + rr * math.sin(an), zc - .02 - .07 * nt * u * .8)); r.append(.085)
        s.o.append(poly('hon', *tube(np.array(L), np.array(r), 22)[:2], 'molten')); q = lat([(0, .16 + .05 * nt), (.30, .13 + .04 * nt), (.52, .06), (.9, -.05)], 'molten', 60, (x, .8, -.02)); s.o.append(q); v, f = sphere(28, 20); o = poly('kn', v * V(.24, .24, .30) + V(x, .8, h - .05), f, 'molten'); s.o.append(o); setflow('molten', (0, 0, 1.6 * t))
        take([(0, (V(1.7, -2.6, .9), V(0, .8, .9), 36), (V(-1.2, -1.9, 1.35), V(0, .8, .75), 42))], t, d, 5.6, .008)
# ---------- the stream under the furnace
class Orifice(Room):
    def mouth(s, y=0, z=2.2, R=.62):
        """clay ring under the tank where the glass leaves"""
        s.room(z0=-6, y=4.4, seed=3); bx((0, 1.2, z + 1.35), (9, 5.2, 1.5), 'refr', .05); [bx((x, -1.45, z + 1.35), (.22, .14, 1.7), 'dsteel', .02) for x in (-3.6, -1.8, 1.8, 3.6)]; bx((0, -1.45, z + .62), (9, .16, .2), 'dsteel', .02); lat([(R, .62), (R, .0), (R * 1.18, -.05), (R * 1.75, .06), (R * 1.95, .62)], 'refr', 80, (0, 0, z)); [bx((x, -1.55, z + zz), (.09, .08, .09), 'steel', .02) for x in np.arange(-4, 4.1, .5) for zz in (.62,)]
        s.hot = point((0, -.2, z - 1.0), .35, 260, (1.0, .42, .11)); area((-3.2, -4.0, 2.4), (0, 0, .5), 1.4, 210, (1.0, .74, .50)); area((3.4, 2.4, 1.6), (0, 0, .0), 1.4, 300, (.45, .68, 1.0)); s.z = z; s.R = R; s.o = []
        pipe([(-6, 2.6, -2), (-2.6, 2.6, -2), (-2.6, 2.6, 4)], .2, 'steel'); pipe([(6, 2.9, -.8), (3.0, 2.9, -.8), (3.0, 2.9, -7)], .26)
    def clear(s): [D.objects.remove(o) for o in s.o]; s.o = []
    def stream(s, zb, t, mat='molten', r0=.56, r1=.30, tip=True, n=110, k=56):
        """glass hanging from the ring down to height zb"""
        a = np.linspace(0, 1, n); L_ = s.z + .5 - zb; z = s.z + .5 - L_ * a; r = r1 + (r0 - r1) * np.exp(-(s.z + .3 - np.minimum(z, s.z + .3)) / 1.0) + .018 * np.sin(3.2 * z + 6 * t) * (z < s.z - .3)
        if tip: q = np.clip((z - zb) / (r1 * 1.25), 0, 1); r = r * np.sqrt(np.clip(1 - (1 - q) ** 2, 0, 1)) * (1 + .38 * np.exp(-((z - zb - r1 * 1.3) / (r1 * 1.1)) ** 2)); r[-1] = .004
        P = np.stack([.03 * np.sin(1.4 * z + 2.2 * t) * a, .02 * np.cos(1.1 * z + 1.7 * t) * a, z], -1); o = poly('strm', *tube(P, r, k)[:2], mat); s.o.append(o); return P, r
@shot
class m9(Orifice):
    """a glowing drop swells, lets go and pulls a long stream behind it"""
    def build(s): s.mouth()
    def frame(s, t, d):
        s.embers(t); s.clear(); zb = 1.75 - .55 * ease(t / .55) - 5.2 * max(0, t - .45) ** 1.7; zb = max(-9, zb); s.stream(zb, t, r1=.30 + .16 * math.exp(-max(0, t - .4) * 2.2)); setflow('molten', (0, 0, 1.5 * t)); s.hot.location.z = max(-1.5, min(1.2, zb + .4)); s.hot.data.energy = 260 * (1 + .1 * math.sin(19 * t)); u = max(0, t - .55)
        take([(0, (V(-1.9, -4.6, .4), V(0, 0, 1.5), 34), (V(.3, -4.0, 1.0), V(0, 0, .9), 36)), (.72, (V(1.7, -3.4, .9), V(0, 0, .3), 32), (V(-1.5, -3.7, -1.6), V(0, 0, -1.1), 32))], t, d, 5.6, .010)
@shot
class m10(Orifice):
    """close round the stream: pure glowing glass, nothing in it yet"""
    def build(s): s.mouth(); g = np.random.default_rng(2); s.bb = [(g.uniform(0, 6.3), g.uniform(0, .2), g.uniform(0, 4), g.uniform(.008, .022)) for _ in range(44)]
    def frame(s, t, d):
        s.embers(t); s.clear(); s.stream(-7, t, 'moltsee', tip=False, r1=.34); L = []; setflow('moltsee', (0, 0, 2.4 * t))
        for a, r, z, k in s.bb: zz = 2.2 - (z + 2.1 * t) % 4.4; v, f = sphere(10, 8); L.append((v * V(k, k, k * 2.2) + V(r * math.cos(a), r * math.sin(a), zz), f))
        v, f = merge(L); s.o.append(poly('bb', v, f, 'lamp')); setflow('molten', (0, 0, 2.4 * t)); a = -.9 + 1.5 * t / d; take([(0, (V(2.2 * math.sin(a), -2.2 * math.cos(a), .5), V(0, 0, .35), 38), (V(2.2 * math.sin(a), -2.2 * math.cos(a), -.3), V(0, 0, -.35), 40))], t, d, 5.6, .006)
class Inject(Orifice):
    """thin tubes reach the stream just above the ring"""
    AN = (200, 268, 336)
    def tubes(s):
        s.mouth(z=1.0, R=.74); s.T = []; s.C = []
        for i, a in enumerate(s.AN):
            c = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0); L = [poly('tb', *tube(np.array([c * .30 + V(0, 0, .0), c * 1.0 + V(0, 0, .22), c * 3.6 + V(0, 0, 1.0)]), [.085, .12, .12], 28)[:2], 'steel'), poly('tb', *tube(np.array([c * 1.0 + V(0, 0, .22), c * 1.22 + V(0, 0, .286)]), .21, 28)[:2], 'brass9'), poly('tb', *tube(np.array([c * 2.1 + V(0, 0, .55), c * 2.3 + V(0, 0, .61)]), .20, 28)[:2], 'brass9'), poly('tb', *tube(np.array([c * 1.32 + V(0, 0, .316), c * 2.0 + V(0, 0, .52)]), .135, 28)[:2], f'hotc{i}')]; s.T.append((L, c + V(0, 0, .30)))
@shot
class m11(Inject):
    """the trick: three thin tubes shoot in from the sides and lock on"""
    def build(s): s.tubes()
    def frame(s, t, d):
        s.embers(t); s.clear(); s.stream(-7, t, 'molten', tip=False, r0=.66, r1=.40); setflow('molten', (0, 0, 2.2 * t))
        for i, (L, c) in enumerate(s.T): u = (t - .55 - .42 * i) / .30; k = 3.4 * (1 - outq(u)) + (.10 * math.sin(30 * (u - 1) * .3) * math.exp(-(u - 1) * 1.6) if u > 1 else 0); [setattr(o, 'location', tuple(c * k + V(0, 0, -.62))) for o in L]
        g = np.random.default_rng(int(t * 30)); Q = []
        for i in range(3):
            u = t - (.55 + .42 * i + .28)
            if 0 < u < .45: h = np.random.default_rng(i); c = s.T[i][1]; [Q.append(tube(np.array([p, p + q * .03]), [.012, .004], 5)[:2]) for q in h.normal(size=(26, 3)) * 1.6 + c * 1.2 for p in [c * .42 + V(0, 0, -.55) + q * u + V(0, 0, -4.9 * u * u)]]
        if Q: v, f = merge(Q); o = poly('sk', v, f, 'spk', False); s.o.append(o)
        take([(0, (V(-3.4, -4.6, -.8), V(0, 0, .2), 30), (V(-1.2, -4.0, 1.1), V(0, 0, .35), 32)), (1.72, (V(1.9, -2.7, 1.0), V(0, 0, .25), 36), (V(.2, -2.5, .30), V(0, 0, .02), 40))], t, d, 5.6, .012)
@shot
class m12(Inject):
    """inside the stream: three ribbons of colour sink into its heart and are carried down"""
    def build(s): s.tubes(); [setattr(o, 'location', (0, 0, -.62)) for L, c in s.T for o in L]
    def rib(s, zb, t, k=1.0):
        for i, a in enumerate(s.AN):
            z = np.linspace(.72, zb, 120); u = np.clip((.55 - z) / 1.1, 0, 1); u = u * u * (3 - 2 * u); an = math.radians(a) + .85 * (.5 - z) * (z < .5) + .10 * np.sin(3 * z + 5 * t + i); r = .30 * (1 - u) + .115 * u; w = .055 + .05 * u; tp = np.sqrt(np.clip((z - zb) / .25, 0.0005, 1)); s.o.append(poly('rb', *tube(np.stack([r * np.cos(an), r * np.sin(an), z], -1), w * tp, 20)[:2], f'hotc{i}'))
    def frame(s, t, d):
        s.embers(t); s.clear(); s.stream(-7, t, 'moltsee', tip=False, r0=.66, r1=.44); setflow('moltsee', (0, 0, 2.2 * t)); s.rib(max(-6.9, .45 - 1.55 * max(0, t - .15)), t); u = max(0, t - 2.4)
        take([(0, (V(-2.3, -2.9, .9), V(0, 0, .25), 36), (V(.6, -2.6, .1), V(0, 0, -.15), 38)), (1.45, (V(1.6, -1.7, .75), V(0, 0, -.15), 34), (V(.7, -1.9, -.9), V(0, 0, -1.0), 38)), (2.52, (V(-.9, -1.55, -.7), V(0, 0, -1.25), 34), (V(-.15, -.95, -2.6), V(0, 0, -2.75), 32))], t, d, 7, .006)
@shot
class m13(Set):
    """a doughnut cut in half: the nozzle goes in and the jam swells in its heart"""
    def build(s):
        s.table(); plain('crust9', (.46, .20, .055), .75, (.62, .33, .11), 3, .5, .012, .3, sss=.1); plain('band', (.74, .52, .26), .8, (.60, .38, .16), 6, .5, .012); plain('crumb', (.80, .62, .36), .9, (.62, .43, .20), 9, 1.0, .03, .15, sss=.15); plain('jam', (.42, .010, .012), .16, (.22, .004, .006), 5, .35, .01, .6, coat=.6); plain('sugar', (.82, .80, .76), .9, sc=30, bump=.8); a = np.linspace(-np.pi / 2, np.pi / 2, 60); prof = lambda q: (1.62 * np.cos(q) ** .62 * (1 - .05 * np.exp(-(q / .16) ** 2)), 1.02 * np.sin(q) + 1.02)
        k = 90; th = np.linspace(0, np.pi, k); r, z = prof(a); r[0] = r[-1] = .001; v = np.stack([r[:, None] * np.cos(th), r[:, None] * np.sin(th), np.repeat(z[:, None], k, 1)], -1).reshape(-1, 3); v += .02 * np.stack([pn(v[:, 0] * 3, v[:, 2] * 3)] * 3, -1); f = grid(k, 60); c = np.abs(v[f].mean(1)[:, 2] - 1.02); poly('bun', v, f, None, mats=['crust9', 'band'], mi=(c < .15).astype(int))
        q = np.vstack([np.stack([r, z], -1), np.stack([-r, z], -1)[::-1]]); n_ = 40; W_ = np.linspace(0, 1, n_)[:, None, None] * (q - V(0, 1.02))[None] + V(0, 1.02); X, Z = W_[..., 0], W_[..., 1]; Y = -.012 + .05 * fb(X * 5, Z * 5, 4) * (np.linspace(0, 1, n_)[:, None] < .96); poly('rim', *tube(np.c_[q[:, 0], 0 * q[:, 0] - .012, q[:, 1]] * V(.985, 1, .985) + V(0, 0, .015), .045, 10)[:2], 'crust9'); m = len(q); i = np.arange(n_ * m).reshape(n_, m); F_ = np.stack([i[:-1], i[1:], np.roll(i, -1, 1)[1:], np.roll(i, -1, 1)[:-1]], -1).reshape(-1, 4); poly('cut', np.stack([X, Y, Z], -1).reshape(-1, 3), F_, 'crumb')
        g = np.random.default_rng(3); L = []
        for _ in range(900): t_ = g.uniform(0, np.pi); aa = g.uniform(.35, 1.5); R_, zz = prof(aa); p, f_ = sphere(6, 5); L.append((p * g.uniform(.008, .026) + V(R_ * math.cos(t_), R_ * math.sin(t_), zz), f_))
        v, f = merge(L); poly('sgr', v, f, 'sugar'); s.sf = [(g.uniform(-1.6, 1.6), g.uniform(-.2, 1.4), g.uniform(0, 5), g.uniform(.008, .020)) for _ in range(190)]; s.o = []; s.nz = lat([(.03, 0), (.075, .02), (.085, 1.2), (.34, 1.9), (.36, 3.0), (0, 3.0)], 'steel', 48); L = []
        for _ in range(500): p, f_ = sphere(6, 5); L.append((p * g.uniform(.008, .022) + V(g.normal() * 1.9, g.normal() * 1.2 + .3, .012), f_))
        v, f = merge(L); poly('sgt', v, f, 'sugar')
    def frame(s, t, d):
        [D.objects.remove(o) for o in s.o]; s.o = []; dn = 2.6 * (1 - outq((t + .05) / .34)); up_ = 3.4 * ease((t - 1.25) / .5); s.nz.location = (0, .03, 1.06 + dn + up_); k = outq((t - .30) / .95) * (1 + .03 * math.sin(20 * t) * (t < 1.2)); v, f = sphere(72, 48); r = 1 + .16 * fb3(v * 1.7 + 3, 3)
        if k > .02: s.o.append(poly('jm', v * r[:, None] * V(.74, .24, .46) * k + V(0, -.02, 1.02), f, 'jam')); s.o.append(poly('jd', *tube(np.array([(.30 * k, -.20 * k, .86), (.33, -.26 * k, .72 - .25 * k), (.33, -.24 * k, .60 - .45 * cl(t - .8))]), [.10 * k, .06 * k, .085 * k], 16)[:2], 'jam'))
        L = []
        for x, y, z, r_ in s.sf: p, f_ = sphere(6, 5); L.append((p * r_ + V(x + .1 * math.sin(3 * t + z), y - .5, (z - 1.5 * t) % 5), f_))
        v, f = merge(L); s.o.append(poly('sfl', v, f, 'sugar')); take([(0, (V(-2.6, -5.4, 3.0), V(0, 0, 1.25), 38), (V(1.5, -4.0, 1.7), V(0, 0, 1.05), 44))], t, d, 5.6, .006)
# ---------- shears and drops
P_CUT = .52
class Snip(Orifice):
    R1 = .34
    def shears(s):
        s.mouth(z=3.0); s.B = []
        for sg in (-1, 1):
            q = np.array([(.0, -.34), (.30, 0), (.0, .34), (1.5, .42), (1.5, -.42)]); th = .07; v = np.vstack([np.c_[q, np.full(5, -th)], np.c_[q, np.full(5, th)]]); f = [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)] + [(i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i) for i in range(5)]; o = poly('bl', v * V(sg, 1, 1) + V(0, 0, sg * .072), [x if sg > 0 else x[::-1] for x in f], 'steel', False); m = o.modifiers.new('b', 'BEVEL'); m.width = .012; m.segments = 2; a = bx((sg * 2.3, 0, sg * .072), (1.7, .5, .26), 'dsteel', .03); c = poly('rm', *tube(np.array([(sg * 3.1, 0, 0), (sg * 6, 0, 0)]), .13, 24)[:2], 'steel'); e = [bx((sg * (1.75 + .5 * j), y, sg * .072 + .14), (.10, .10, .06), 'brass9', .02) for j in (0, 1) for y in (-.14, .14)]; s.B.append((sg, [o, a, c] + e))
        s.F_ = lat([(.22, -.95), (.24, -.45), (.95, .30), (1.02, .30), (.98, .24), (.30, -.48), (.28, -.95)], 'dsteel', 64, (0, 0, -3.6)); s.gb = []
    def phase(s, t): n = math.floor(t / P_CUT); return n, t - n * P_CUT
    def snip(s, t, z=0.0):
        n, u = s.phase(t); op = 1 - math.exp(-((u - P_CUT) / .055) ** 2) - math.exp(-(u / .060) ** 2); op = max(0, op); [[setattr(o, 'location', (sg * (.72 * op - .27), 0, z)) for o in L] for sg, L in s.B]; return n, u, op
    def ribs(s, z0, z1, t):
        for i in range(3): z = np.linspace(z0, z1, 60); an = 2 * math.pi * i / 3 + .85 * (-z) + 2.0; s.o.append(poly('rb', *tube(np.stack([.115 * np.cos(an), .115 * np.sin(an), z], -1), .095 * np.sqrt(np.clip(np.minimum(z0 - z, z - z1) / .12 + .02, .001, 1)), 16)[:2], f'hotc{i}'))
    def piece(s, u, zc=0.0, L_=.95):
        """a cut length of glass, falling, its ends pulling round"""
        z = zc - .02 - L_ / 2 - .8 * u - 4.9 * u * u; k = cl(u / .45); r = s.R1 * (1 + .12 * k); h = L_ * (1 - .18 * k); a = np.linspace(-1, 1, 40); rr = r * np.clip(1 - np.abs(a) ** (9 - 5 * k), .0004, 1) ** .5; v = lathe_(a * h / 2, rr); o = poly('pc', v[0], v[1], 'moltsee'); o.matrix_world = Matrix.Translation((.04 * math.sin(9 * u), 0, z)) @ RX(.25 * u); s.o.append(o); n0 = len(s.o); s.ribs(h / 2 - .06, -h / 2 + .06, 0); [setattr(q, 'matrix_world', o.matrix_world) for q in s.o[n0:]]; return z
def lathe_(z, r, k=48): a = np.linspace(0, 2 * np.pi, k, endpoint=False); v = np.stack([r[:, None] * np.cos(a), r[:, None] * np.sin(a), np.repeat(z[:, None], k, 1)], -1).reshape(-1, 3); i = np.arange(len(z) * k).reshape(len(z), k); return v, np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)
@shot
class m14(Snip):
    """still one long string: it runs down through the whole works, swinging"""
    def build(s): s.shears(); [setattr(o, 'hide_render', True) for sg, L in s.B for o in L]; s.F_.hide_render = True
    def frame(s, t, d):
        s.embers(t); s.clear(); zb = 1.0 - 6.6 * outq((t + .1) / 1.6) - .25 * math.sin(3 * t); s.stream(zb, t, 'moltsee', r1=s.R1); setflow('moltsee', (0, 0, 2.2 * t)); s.ribs(2.2, zb + .25, t); s.hot.location.z = max(-1, zb + 1)
        take([(0, (V(-4.6, -7.0, -2.4), V(0, 0, .4), 26), (V(-1.0, -6.2, .4), V(0, 0, -.8), 26)), (1.15, (V(1.7, -2.6, -.6), V(0, 0, -2.0), 34), (V(-.9, -2.8, -2.6), V(0, 0, -3.3), 38))], t, d, 5.6, .010)
@shot
class m15(Snip):
    """the blades meet: snip, snip, snip, and every time a piece falls"""
    def build(s): s.shears()
    def frame(s, t, d):
        s.embers(t); s.clear(); n, u, op = s.snip(t); s.stream(-.02 - 1.02 * (u / P_CUT), t, 'moltsee', r1=s.R1, tip=u > .10); s.ribs(2.2, .06 - 1.02 * (u / P_CUT) + .10, t); setflow('moltsee', (0, 0, 2.0 * t)); [s.piece(u + k * P_CUT) for k in range(2)]
        if u < .22: h = np.random.default_rng(n + 5); v, f = merge([tube(np.array([p, p + q * .025]), [.012, .003], 5)[:2] for q in h.normal(size=(34, 3)) * 2.0 for p in [q * u + V(0, 0, -4.9 * u * u)]]); s.o.append(poly('sk', v, f, 'spk', False))
        take([(0, (V(-2.6, -3.7, 1.3), V(0, 0, -.05), 34), (V(.2, -3.4, .5), V(0, 0, -.15), 38)), (P_CUT * 2.25, (V(1.5, -2.0, .55), V(0, 0, -.05), 36), (V(-.5, -2.2, -.5), V(0, 0, -.25), 38)), (P_CUT * 4.05, (V(.8, -3.6, -3.0), V(0, 0, -1.0), 30), (V(-.6, -3.6, -2.4), V(0, 0, -1.4), 30))], t, d, 5.6, .010)
@shot
class m16(Snip):
    """with one drop on its way down: slow, turning, the colour locked inside"""
    def build(s): s.mouth(z=9.0); s.hot.location = (0, -1.6, 0); s.hot.data.energy = 60
    def frame(s, t, d):
        s.embers(t * 2); s.clear(); setflow('moltsee', (0, 0, .5 * t)); L = []
        for k in range(4): zc = 1.0 - 2.6 * k + 1.0 - 1.5 * t; o0 = len(s.o); s.piece(.45, 0, .95); M_ = Matrix.Translation((.0, 0, zc)) @ RX(.5 * t + k) @ RY(.35 * math.sin(2 * t + k)) @ RZ(1.6 * t + k); [setattr(q, 'matrix_world', M_) for q in s.o[o0:]]
        z = -.6 - 1.5 * t; take([(0, (V(-1.4, -1.9, z + .7), V(0, 0, z + 0), 38), (V(1.0, -1.7, z - .2), V(0, 0, z + .05), 42))], t, d, 4.5, .006)
# ---------- the rollers
RR, PIT, GD = .92, 1.15, .20
def roller(L_=22, hand_=1):
    x = np.linspace(-L_ / 2, L_ / 2, int(L_ * 46)); k = 90; a = np.linspace(0, 2 * np.pi, k, endpoint=False); X, A_ = np.meshgrid(x, a, indexing='ij'); u = (X / PIT - hand_ * A_ / (2 * np.pi)) % 1; e = np.abs(u - .5) * 2; g_ = np.clip((e - .80) / .16, 0, 1); g_ = g_ * g_ * (3 - 2 * g_); r = RR - GD * (1 - g_) * np.sqrt(np.clip(1 - (e * .55) ** 2, 0, 1)); v = np.stack([X, r * np.cos(A_), r * np.sin(A_)], -1).reshape(-1, 3); i = np.arange(len(x) * k).reshape(len(x), k); f = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4); return poly('rol', v, f, 'steel')
class Roll(Room):
    SP = 1.55          # turns a second
    def rolls(s, z0=-3.2):
        s.room(z0=z0, y=5.0, seed=8, w=24); s.a = roller(hand_=1); s.b = roller(hand_=1); s.G = {}; s.Y = RR + .02; [bx((x, 0, -1.5), (.35, 3.4, 1.2), 'dsteel', .04) for x in (-7.5, 0, 7.5)]; bx((0, 0, -2.2), (20, 3.0, .3), 'dsteel', .05); area((-3.5, -4.5, 4.2), (0, 0, 0), 1.8, 420, (1.0, .80, .58)); area((4.0, 3.6, 3.6), (0, 0, 0), 1.6, 520, (.50, .74, 1.0)); area((0, -1.5, 5.0), (0, 0, 0), 2.6, 160, (1, .92, .84)); s.li = [point((0, -.1, 1.6), .2, 0, (1.0, .42, .10)) for _ in range(5)]
    def spin(s, t):
        a = 2 * math.pi * s.SP * t; s.a.matrix_world = Matrix.Translation((0, -s.Y, 0)) @ RX(a); s.b.matrix_world = Matrix.Translation((0, s.Y, 0)) @ RX(a); return PIT * s.SP * t          # how far the thread has carried the glass
    def gob(s, key, x, heat, rnd_, a, z=None, r=.40):
        """rnd_ 0: a stub, 1: a ball"""
        if key not in s.G:
            v, f = sphere(64, 44); g = poly('gb', v, f, 'gob'); g['v'] = 1; s.G[key] = (g, vanes(1.0), v)
        g, V9, v0 = s.G[key]; p = 2 + 5 * (1 - rnd_); q = np.abs(v0) ** p; k = q.sum(1) ** (-1 / p); k = np.where(np.isfinite(k), k, 1); v = v0 * (1 + (k - 1) * (1 - rnd_) * .8)[:, None]; g.data.vertices.foreach_set('co', v.astype(np.float32).ravel()); g.data.update(); g.color = (1, 1, 1, heat); sc = (r * (1 + .16 * (1 - rnd_)), r * (1 - .12 * (1 - rnd_)), r * (1 - .12 * (1 - rnd_))); zz = math.sqrt((RR - GD + r * .97) ** 2 - s.Y ** 2) if (RR - GD + r) > s.Y else .25
        m = Matrix.Translation((x, 0, zz if z is None else z)) @ RX(-a) @ Matrix.Diagonal((*sc, 1)); g.matrix_world = m
        for o in V9: o.matrix_world = m @ RY(math.pi / 2) @ Matrix.Scale(.93, 4); o.hide_render = heat > .92
        return zz
@shot
class m17(Roll):
    """drops land in the groove between two turning screws"""
    def build(s): s.rolls(); lat([(.42, -.9), (.44, 0), (1.0, 1.1), (1.06, 1.1), (.52, -.02), (.50, -.9)], 'dsteel', 64, (-2.3, 0, 3.6))
    def frame(s, t, d):
        s.embers(t); c = s.spin(t); setflow('gob', (0, .6 * t, 0)); P = PIT / PIT / s.SP
        for k in range(-3, 5):
            tl = .22 + k * P; x0 = -2.3; u = t - tl; z1 = .47; j = k
            if u < 0: z = z1 + 6.5 * -u * .55 + 0 * 1; s.gob(j, x0, 1.0, 0.0, 0, z if z < 3.2 else 60)
            else: x = x0 + PIT * s.SP * u; s.gob(j, x, max(.0, 1.0 - .06 * u), min(.6, .25 * u), 2 * math.pi * s.SP * u, None if u > .30 else z1 + .22 * abs(math.sin(u * 14)) * math.exp(-u * 9))
        for i, l in enumerate(s.li): l.location = (-2.3 + 1.1 * i, -.3, 1.3); l.data.energy = 34
        take([(0, (V(-5.0, -4.0, 2.7), V(-2.0, 0, .5), 34), (V(-3.4, -3.6, 1.7), V(-1.7, 0, .45), 36)), (1.30, (V(1.6, -3.3, 2.3), V(-.8, 0, .2), 32), (V(-.2, -2.9, 1.5), V(-.5, 0, .3), 36))], t, d, 5.6, .010)
@shot
class m18(Roll):
    """down the length of the screws: they never stop"""
    def build(s): s.rolls()
    def frame(s, t, d):
        s.embers(t); c = s.spin(t + 5); setflow('gob', (0, .6 * t, 0))
        for k in range(-7, 8): x = k * PIT + c % PIT; pr = cl((x + 6) / 12); s.gob(k, x, cl(1 - 1.15 * pr), .3 + .7 * pr, 2 * math.pi * s.SP * (t + 5))
        for i, l in enumerate(s.li): l.location = (-6 + 1.6 * i, -.2, 1.2); l.data.energy = 40
        take([(0, (V(-6.6, -1.6, 2.4), V(0, .1, .1), 30), (V(-4.6, -.9, 1.55), V(1.5, 0, .2), 28))], t, d, 5.6, .010)
@shot
class m19(Roll):
    """riding along with one drop: it rounds, the fire leaves it, the colour appears"""
    def build(s): s.rolls()
    def frame(s, t, d):
        s.embers(t); c = s.spin(t); u = t / d; x0 = -2.2
        for k in range(-3, 4): x = x0 + c + k * PIT; pr = cl(u + k * .10); s.gob(k, x, cl(1.02 - 1.28 * pr ** .8), cl(.15 + 1.25 * pr), 2 * math.pi * s.SP * t)
        x = x0 + c
        for i, l in enumerate(s.li): l.location = (x + 1.1 * (i - 2), -.3, 1.3); l.data.energy = 34 * cl(1.1 - 1.3 * (u + (i - 2) * .1))
        take([(0, (V(-1.8, -2.5, 1.9), V(0, 0, .42), 38), (V(-.3, -2.1, 1.25), V(0, 0, .45), 42)), (1.28, (V(1.35, -1.45, 1.65), V(0, 0, .45), 38), (V(-.35, -1.75, 1.15), V(0, 0, .46), 46))], t, d, 5.0, .006); o = look.S.camera; o.location.x += x; bpy.context.view_layer.update()
@shot
class m20(Roll):
    """off the end of the screws and down a steel rail: a finished marble"""
    def build(s):
        s.rolls(); s.m = [Marb(.40, 8, i) for i in range(4)]; area((12.0, -4.2, 3.6), (13, 0, 0), 1.6, 420, (1.0, .82, .62)); area((16.0, 3.0, 3.4), (13.5, 0, 0), 1.6, 420, (.55, .78, 1.0)); area((14, -1, 4), (14, 0, 0), 2, 160, (1, .92, .84)); [bx((x, 0, -2.0 - .1 * i), (.3, .8, 3.0 - .3 * (x > 14)), 'dsteel', .03) for i, x in enumerate((12.6, 17.6)) if False]
        for y in (-.22, .22): poly('rail', *tube(np.array([(11.0, y, .10), (12.0, y, -.02), (20, y, -2.2)]), .07, 16)[:2], 'steel')
    def frame(s, t, d):
        s.embers(t); s.spin(t)
        for i, m in enumerate(s.m):
            u = t + .30 - .42 * i; x = 10.4 + 1.8 * u + 1.9 * max(0, u) ** 2; z = .47 if x < 11.0 else .47 - .08 * cl(x - 11) - .275 * max(0, x - 12) + .10 * abs(math.sin(9 * (x - 11))) * math.exp(-(x - 11) * 1.4); m.put((x, 0, z), RY(x / .40) @ RZ(.6))
        x = 10.4 + 1.8 * (t + .3) + 1.9 * (t + .3) ** 2; take([(0, (V(13.4, -3.0, 1.0), V(11.2, 0, .3), 36), (V(16.6, -2.7, .4), V(14.3, 0, -.4), 38))], t, d, 5.6, .010)
@shot
class m21(Room):
    """a day's work: a storm of marbles pours into the yard and the hill keeps growing"""
    expo = .2
    def build(s):
        s.room(z0=0, y=9.0, seed=4, warm=1.6); g = np.random.default_rng(1); n = 2300; r = .115; s.N = []; V9, F9 = sphere(22, 15); T_ = []; PAL = 7; smalls([(90 + i, 0, .1) for i in range(PAL)]); me = [poly('mb', V9 * r, F9, f'pm{i}') for i in range(PAL)]; [setattr(o, 'hide_render', True) for o in me]
        rad = (np.arange(n) / n) ** (1 / 3.0) * 3.3          # shells of a growing cone
        for i in range(n): a = g.uniform(0, 6.283); w = g.uniform(0, 1) ** .5; R_ = rad[i] * w; z = max(r, (rad[i] - R_) * .62 + r); s.N.append((inst(me[i % PAL], (0, 0, -9)), V(R_ * math.cos(a), R_ * math.sin(a), z), i / n * 4.1 - .45, V(g.normal() * .16, g.normal() * .16, 0), g.uniform(-9, 9, 3)))
        pipe([(-6.5, 1.0, 8.4), (-1.0, .4, 7.0), (0, 0, 5.8)], .62, 'steel'); area((-4.5, -5.5, 5.0), (0, 0, 1), 2.4, 900, (1.0, .80, .58)); area((5.0, 3.0, 5.0), (0, 0, 1), 2.0, 800, (.52, .76, 1.0)); area((0, -6, 2), (0, 0, 1), 2.4, 220, (1, .9, .8)); s.kids = [(g.uniform(-4, 4), g.uniform(-3.4, 1.5), g.uniform(0, 3.6), g.uniform(.8, 2.4), int(g.integers(PAL))) for _ in range(70)]; s.r_ = [inst(me[k[4]], (0, 0, -9)) for k in s.kids]
    def frame(s, t, d):
        s.embers(t)
        for o, p, t0, j, w in s.N:
            u = t - t0; T9 = math.sqrt(max(.01, (5.6 - p[2]) / 4.9)) * .82; h = u / T9; o.hide_render = u < 0
            if u < 0: continue
            if h < 1: q = p * h + j * (1 - h) * V(1, 1, 0) * 1.4; o.location = (q[0], q[1], 5.6 - (5.6 - p[2]) * h * h); o.rotation_euler = w * u
            else: b = .30 * abs(math.sin((h - 1) * 7)) * math.exp(-(h - 1) * 3.4); k_ = 1 + .10 * (1 - math.exp(-(h - 1) * 2)); o.location = (p[0] * k_, p[1] * k_, p[2] + b); o.rotation_euler = w * T9 + V(p[1], p[0], 0) * .5 * (1 - math.exp(-(h - 1) * 2))
        for o, (x, y, t0, v, _) in zip(s.r_, s.kids): u = max(0, t - t0 * .8); l = math.hypot(x, y) + .1; D9_ = v * outq(u / 1.6) * 2; o.hide_render = u <= 0; o.location = (x / l * (1.6 + D9_), y / l * (1.6 + D9_), .115); o.rotation_euler = (0, D9_ * 6, 0)
        take([(0, (V(-4.2, -6.4, 1.0), V(0, 0, 1.6), 30), (V(-1.6, -5.4, 1.5), V(0, 0, 1.5), 32)), (1.55, (V(3.2, -3.4, .55), V(0, 0, 1.0), 28), (V(.6, -5.2, 2.6), V(0, 0, 1.3), 28)), (2.75, (V(.8, -3.1, 3.4), V(0, 0, 1.6), 32), (V(-1.6, -7.4, 5.2), V(0, 0, 1.4), 28))], t, d, 5.6, .010)
class Core(Set):
    """the colour alone, and the glass that comes round it"""
    def build(s): s.table(); s.m = Marb(); s.o = smalls(SM9); s.dr = []; g = np.random.default_rng(5); s.q = [(g.normal(size=3), g.uniform(.06, .17), g.uniform(0, 1), g.uniform(2.4, 4.6)) for _ in range(90)]; v, f = sphere(24, 16); s.dr = [poly('dp', v * r, f, 'glass9') for _, r, _, _ in s.q]; s.v0 = np.array([q.co for q in s.m.g.data.vertices])
    def shell(s, k, t, c, R_):
        """k 0: colour only, 1: whole marble. the glass is a skin that runs up over the ball from below"""
        v = s.v0.copy(); edge = -1.02 + 2.04 * k
        if k < .999:          # the ball fills from below: what is above the level lies flat on it, like a liquid surface
            up_ = v[:, 2] > edge; z = v[up_, 2]; q = np.clip((1 - z) / max(1e-3, 1 - edge), 0, 1); R0 = math.sqrt(max(0, 1 - edge * edge)); l = np.linalg.norm(v[up_, :2], axis=1) + 1e-9; x, y = v[up_, 0] / l * R0 * q, v[up_, 1] / l * R0 * q; v[up_] = np.stack([x, y, edge + .035 * np.sin(7 * x + 9 * t) * np.cos(6 * y - 7 * t) * (1 - q ** 4)], -1)
        f = s.m.g; f.hide_render = k < .03; f.data.vertices.foreach_set('co', v.astype(np.float32).ravel()); f.data.update(); s.m.b.hide_render = k < .8; s.m.put(c, R_)
    def others(s, t): [setattr(o, 'location', (a * 1.35 + .05 * math.sin(2 * t + i), b + .5, r)) for i, (o, (a, b, r)) in enumerate(zip(s.o, SM9))]; [setattr(o, 'rotation_euler', (.4 * t, 0, .3 * t * (-1) ** i)) for i, o in enumerate(s.o)]
@shot
class m22(Core):
    """the glass breaks up into drops and leaves: the colour stands there on its own"""
    def frame(s, t, d):
        s.others(t); c = V(0, 0, 1.75 + .05 * math.sin(3 * t)); k = 0 if t > .42 else 1; R_ = RX(.35) @ RZ(1.4 * t); s.shell(k, t, c, R_)
        for o, (n, r, t0, v) in zip(s.dr, s.q): n = n / np.linalg.norm(n); u = max(0, t - .42); o.hide_render = u <= 0 or u > 2.0; q = c + n * (.92 + v * outq(u / 1.7) * .9) + V(0, 0, .5 * u); a = 1.1 * u; o.location = (q[0] * math.cos(a) - q[1] * math.sin(a), q[0] * math.sin(a) + q[1] * math.cos(a), max(r, q[2])); o.scale = (max(.02, (1 + .3 * math.sin(9 * t + t0 * 6)) * (1 - ease(u / 2.0) * .6)),) * 3
        take([(0, (V(2.4, -4.2, 2.3), V(0, 0, 1.7), 42), (V(.6, -4.6, 1.9), V(0, 0, 1.72), 42)), (1.30, (V(-1.7, -2.6, 2.6), V(0, 0, 1.8), 40), (V(.4, -3.3, 1.7), V(0, 0, 1.75), 42))], t, d, 5.6, .006)
@shot
class m23(Core):
    """drops of glass fly back in and close round the colour; it lands on the table"""
    def frame(s, t, d):
        s.others(t); k = ease((t - .55) / .95); fall = t - 1.62; z = 1.75 if fall < 0 else 1.0 + bounce(fall, .75, .20) ; c = V(0, 0, z); s.shell(k if k < .995 else 1, t, c, RX(.35) @ RZ(3.4 + 2.2 * t))
        for o, (n, r, t0, v) in zip(s.dr, s.q): n = n / np.linalg.norm(n); n = V(n[0], n[1], -abs(n[2]) * .5 + .6 * t0); h = cl((t - .05 - .75 * t0) / .62); o.hide_render = h >= 1; q = c + n * (.80 + (1 - h * h) * v * .75); a = 1.8 * (1 - h); o.location = (q[0] * math.cos(a) - q[1] * math.sin(a), q[0] * math.sin(a) + q[1] * math.cos(a), max(r, q[2])); o.scale = (1 + .4 * h, 1 - .15 * h, 1 - .15 * h)
        take([(0, (V(-2.2, -4.0, 1.4), V(0, 0, 1.7), 40), (V(1.2, -3.9, 2.4), V(0, 0, 1.7), 42)), (1.55, (V(1.9, -4.4, 1.5), V(0, 0, 1.25), 42), (V(3.2, -8.8, 2.1), V(-.2, 0, 1.0), 42))], t, d, 5.6, .006)
SY.SHOTS[:] = SHOTS
if __name__ == '__main__':
    src = open(R9 + '/sylv/film.py').read(); exec(compile(src[src.index("    O, WD, SMP, job"):].replace('\n    ', '\n')[4:], 'main', 'exec'))
