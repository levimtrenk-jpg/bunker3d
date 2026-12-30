# 3D pictures for the Instagram carousels and stories.  python3 film.py OUT WIDTH SAMPLES "names"     1 unit = 1 cm
import sys, os; D2 = os.path.dirname(os.path.abspath(__file__)); R2 = os.path.dirname(D2); sys.path.insert(0, R2 + '/pizza')
import scenes as PZ; from scenes import *
def Ry(a): return Matrix.Rotation(math.radians(a), 4, 'Y')
REG = {}
def pic(h=1350):
    def f(fn): REG[fn.__name__] = (fn, h); return fn
    return f
def wall(col, col2=None):
    """seamless painted studio paper: floor runs up into the wall"""
    m, n = new('wall'); v = n('ShaderNodeNewGeometry').outputs['Position']; a = n.noise(v, .02, 3, .5); c = n.mix(n.m('MULTIPLY', a, .35), col, col2 or tuple(x * .72 for x in col)); f = n.noise(v, 2.6, 4, .65); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .92, 'Specular IOR Level': .12}); n.link(c, b.inputs['Base Color']); bp = n('ShaderNodeBump', i={'Strength': .16, 'Distance': .05}); n.link(f, bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); out(n, b.outputs[0])
    r = 45; Y0 = 85; P = [(-160, 0), (Y0 - r, 0)] + [(Y0 - r + r * math.sin(a), r - r * math.cos(a)) for a in np.linspace(0, math.pi / 2, 24)[1:]] + [(Y0, 420)]; X = np.linspace(-320, 320, 12); v = np.array([(x, y, z) for y, z in P for x in X]); mesh('wall', v, grid_faces(len(P), 12), 'wall', rest=v)
def light(k=1.0, c=(0, 0, 4), warm=(1, .90, .78), world_=(.55, .60, .70), w=.35, rim=1.0):
    wd = D.worlds.new('w'); look.S.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes['Background']; bg.inputs[0].default_value = (*world_, 1); bg.inputs[1].default_value = w; c = Vector(c)
    look.area(c + Vector((-46, -30, 58)), c, 26, 52000 * k, warm); look.area(c + Vector((60, -40, 30)), c, 50, 11000 * k, (.80, .88, 1)); look.area(c + Vector((30, 58, 60)), c, 22, 30000 * k * rim, (1, .95, .88))
def flat_pizza(x=0, y=0, z=0, rz=0, sc=1.0, seed=4, tilt=None):
    p = Pizza(seed=seed); p.place(x, y, z, rz, sc)
    if tilt is not None: p.root.matrix_world = T4((x, y, z)) @ tilt @ Rz(math.degrees(rz)) @ Matrix.Scale(sc, 4)
    return p
def tomato(x, y, r=3.6, rot=0):
    look.plastic('tom', (.66, .022, .012), (.46, .012, .006), (.86, .16, .05), .30, 26, .35, False, 1.2, .5, .1, var=.5); look.plastic('tomg', (.07, .20, .025), (.03, .10, .012), (.18, .34, .07), .62, 30, .8, False, 1, .3, .2)
    a = np.linspace(0, np.pi, 70); prof = [(r * math.sin(t) * 1.06, r * .86 * (1 - math.cos(t)) * (1 if True else 0) - (0.55 * r * .42 * math.exp(-((math.sin(t)) / .30) ** 2) if t > 1.6 else 0)) for t in a]
    b = lathe('tom', prof, 'tom', 160, closed=False, fn=lambda q, t, z: q * (1 + .035 * math.cos(math.radians(t * 5 + 20)) * min(1, z / r)))
    kids = [b]; top = r * 1.72 - .55 * r * .42
    for i in range(5):
        t = math.radians(72 * i + 13); L = r * (.62 + .1 * math.sin(i * 2)); u = np.linspace(0, 1, 16); P = np.stack([np.cos(t + .25 * u) * L * u, np.sin(t + .25 * u) * L * u, top + r * .20 * np.sin(np.pi * u * .8) + .12], 1); w_ = r * .13 * np.sin(np.pi * np.clip(u * .92 + .08, 0, 1)) ** .8; nr = np.stack([-np.sin(t + .25 * u), np.cos(t + .25 * u), 0 * u], 1); v = np.concatenate([P - nr * w_[:, None], P + (0, 0, -.05), P + nr * w_[:, None]]); o = mesh('cal', v, grid_faces(3, 16), 'tomg', rest=v); o.modifiers.new('s', 'SOLIDIFY').thickness = .12; kids.append(o)
    v, f = tubev(np.array([(0, 0, top), (.1, 0, top + r * .22), (.35, .1, top + r * .42)]), np.array([.24, .19, .24]) * r / 3.6, 14); kids.append(mesh('stm', v, f, 'tomg', rest=v)); e = empty('tomato', kids); e.matrix_world = T4((x, y, 0)) @ Rz(rot); return e
def flagimg(d, w, h):
    red = (255, 255, 255, 255); d.rectangle((0, 0, w * .25, h), fill=red); d.rectangle((w * .75, 0, w, h), fill=red)
    L = [(0, .46), (.09, .29), (.115, .275), (.20, .32), (.145, .02), (.165, -.005), (.29, .125), (.315, .06), (.44, .085), (.40, -.045), (.415, -.075), (.47, -.10), (.265, -.27), (.285, -.345), (.10, -.315), (.018, -.315), (.03, -.50)]
    P = L + [(-x, y) for x, y in L[::-1]]; s = h * .82; d.polygon([(w / 2 + x * s, h / 2 - y * s) for x, y in P], fill=red)
def coinface(d, w, h):
    f = font(300); d.text((w / 2 + 6, h / 2), 'B', font=f, fill=(255,) * 4, anchor='mm'); [d.rectangle((w / 2 + x - 13, a, w / 2 + x + 13, b), fill=(255,) * 4) for x in (-38, 22) for a, b in ((88, 150), (362, 424))]
def bulb(x, y, z=0, s=1.0, glow=60):
    m, n = new('glass'); b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (1, .93, .78, 1), 'Roughness': .06, 'Transmission Weight': 1.0, 'IOR': 1.12}); out(n, b.outputs[0]); look.glowmat('fil', (1, .52, .12, 1), glow); toolmats(); look.metal('brassb', (.55, .40, .17), .34)
    pr = [(1.5, 3.6), (1.7, 4.4), (2.5, 6.0), (3.7, 8.0), (4.2, 10.0), (3.9, 12.0), (2.8, 13.6), (1.3, 14.4), (0, 14.6)]; T_ = np.linspace(0, len(pr) - 1, 60); from scipy.interpolate import CubicSpline; q = CubicSpline(range(len(pr)), pr)(T_); q[-1, 0] = 0
    g = lathe('gl', [tuple(p) for p in q] + [(max(0, p[0] - .1), p[1] - .06) for p in q[::-1]], 'glass', 96); th = [(1.55 + (.16 if i % 2 else 0), .8 + i * .24) for i in range(13)]; c = lathe('cap', [(0, 0), (.7, 0), (.9, .5), (1.5, .75)] + th + [(1.55, 3.9), (0, 3.9)], 'brassb', 80)
    g.visible_shadow = False
    a = np.linspace(0, 1, 160); P = np.stack([1.5 * np.sin(a * np.pi * 2 - np.pi) * 1.0 * (1 - .0 * a), .28 * np.cos(a * 60), 9.2 + 1.5 * np.sin(a * np.pi)], 1); v, f = tubev(P, .085, 8); fl = mesh('fil', v, f, 'fil', rest=v); st = []
    for sg in (-1, 1): v, f = tubev(np.array([(sg * .4, 0, 3.8), (sg * .5, 0, 6.5), (sg * .02, 0, 9.3)]), .06, 8); st.append(mesh('w', v, f, 'brassb', rest=v))
    e = empty('bulb', [g, c, fl] + st); e.matrix_world = T4((x, y, z)) @ Matrix.Scale(s, 4); return e
def qmark(size=26, depth=5.0, mat='redq'):
    look.plastic('redq', (.72, .040, .016), (.50, .020, .008), (.92, .30, .16), .55, 40, .7, False, 1.5, .3, .35, var=.3); cu = D.curves.new('q', 'FONT'); cu.body = '?'; cu.font = D.fonts.load(R2 + '/popcorn/rubik-la.ttf'); cu.size = size; cu.extrude = depth / 2; cu.bevel_depth = .45; cu.bevel_resolution = 5; cu.align_x = 'CENTER'; cu.resolution_u = 32; o = D.objects.new('q', cu); look.S.collection.objects.link(o); cu.materials.append(M['redq']); return o
def globe(r, M_):
    m, n = new('earth'); v = n.attr('rest', True); a = n.noise(v, 1.7, 9, .58, .25); land = n.ramp(a, .505, .52); s = n.noise(v, 9.0, 6, .6); g = n.mix(s, (.045, .13, .022), (.30, .21, .08)); oc = n.mix(n.ramp(a, .40, .505), (.004, .022, .085), (.010, .11, .20)); c = n.mix(land, oc, g); cl = n.ramp(n.noise(v, 2.6, 10, .62, 1.3), .54, .72); c = n.mix(n.m('MULTIPLY', cl, .92), c, (.86, .88, .90)); b = n('ShaderNodeBsdfPrincipled', i={'Specular IOR Level': .25}); n.link(c, b.inputs['Base Color']); n.link(n.m('ADD', .42, n.m('MULTIPLY', n.m('MAXIMUM', land, cl), .5)), b.inputs['Roughness']); bp = n('ShaderNodeBump', i={'Strength': .5, 'Distance': .012}); n.link(n.m('ADD', n.m('MULTIPLY', s, land), cl), bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal'])
    fr = n('ShaderNodeLayerWeight', i={'Blend': .22}).outputs['Facing']; e = n('ShaderNodeEmission', i={'Color': (.16, .46, 1, 1), 'Strength': 1.5}); mx = n('ShaderNodeMixShader'); n.link(n.m('MULTIPLY', n.m('POWER', fr, 3.0), .75), mx.inputs[0]); n.link(b.outputs[0], mx.inputs[1]); n.link(e.outputs[0], mx.inputs[2]); out(n, mx.outputs[0])
    a, b_ = np.linspace(0, np.pi, 200), np.linspace(0, 2 * np.pi, 400, endpoint=False); A, B_ = np.meshgrid(a, b_, indexing='ij'); u = np.stack([np.sin(A) * np.cos(B_), np.sin(A) * np.sin(B_), np.cos(A)], -1).reshape(-1, 3); o = mesh('earth', u * r, grid_faces(200, 400, wrap=True), 'earth', rest=u); o.matrix_world = M_; return o
# ------------------------------------------------ carousel: pizza
@pic()
def p0():
    """cover: the whole pizza leans to us, one slice lifted with strings of cheese"""
    wall((.012, .16, .075)); light(1.0, (0, 0, 6)); tl = Rx(38); p = Pizza(); st = Strings(9, 2), Strings(9, 5); M_ = pull_slice(p, 1, .95, 7, 6.5, 20); cheese(p, st, 1, M_, .8); r = empty('all', [p.root] + [o for s_ in st for o in ([s_.o] if hasattr(s_, 'o') and s_.o else [])]); r.matrix_world = T4((0, 2, 9.6)) @ tl; look.camera((0, -88, 40), (0, 0, 18.5), 63, (0, -4, 10), 9)
@pic()
def p1():
    """a pizza floats over the Earth"""
    wd = D.worlds.new('w'); look.S.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (.0012, .0018, .006, 1); look.glowmat('star', (1, .95, .88, 1), 9); g = np.random.default_rng(6); V_, F_ = [], []; L = []
    for i in range(420): x, z = g.uniform(-330, 330), g.uniform(-60, 460); s = .22 + .75 * g.random() ** 6; L.append(tubev([(x, 600, z - s), (x, 600, z), (x, 600, z + s)], np.array([.03, s, .03]), 6))
    v, f = merge_(L); mesh('stars', v, f, 'star'); globe(150, T4((20, 140, -152)) @ Rx(38) @ Rz(200)); p = flat_pizza(1, 0, 14, .4, 1.0, tilt=Rx(52) @ Ry(-16)); look.area((-60, -46, 60), (0, 0, 12), 14, 100000, (1, .95, .87)); look.area((60, 10, -30), (0, 0, 10), 40, 26000, (.25, .5, 1)); look.area((10, 60, 70), (0, 0, 14), 16, 30000, (.8, .9, 1)); look.camera((0, -88, 22), (0, 0, 19.0), 58, (0, -2, 14), 11)
@pic()
def p2():
    """an old Latin sheet where the word pizza was found, and the tomato that came 500 years later"""
    wall((.60, .27, .035), (.46, .17, .02)); light(1.0, (0, 0, 4))
    def draw(d, w, h):
        from PIL import ImageFont
        fs = [p for p in ('/tmp/fonts/unifraktur.ttf', '/tmp/fonts/unifraktur.woff') if os.path.exists(p)]; f = lambda s: ImageFont.truetype(fs[0], s) if fs else font(s); I = (255,) * 4; T_ = ['Anno Domini DCCCCXCVII', 'in nativitate Domini', 'duodecim pizze', 'et una spatula de porco', 'et lumbulum unum.', 'Similiter duodecim pizze', 'et unum par de pullis', 'in Resurrectione Domini']; y = 250
        for i, s in enumerate(T_): d.text((150, y), s, font=f(98 if i == 0 else 118 if i != 2 else 150), fill=I, anchor='lm'); y += 172 if i != 2 else 205
    printmat('pr_lat', pil_img('latin', 1500, 1850, draw), (.055, .022, .010)); m, n = new('oldp'); v = n.attr('rest', True); a = n.noise(v, .16, 5, .65, .5); c = n.mix(n.ramp(a, .35, .70), (.78, .63, .38), (.56, .37, .16)); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, 1.3, 5, .7), .60, .74), .6), c, (.30, .16, .06)); shader('oldp', c, .9, n.m('ADD', n.noise(v, 1.0, 4, .6), n.m('MULTIPLY', n.noise(v, 14, 3, .6), .3)), .6, .05)
    w, h = 27, 33.3; X, Y = np.meshgrid(np.linspace(-w / 2, w / 2, 110), np.linspace(-h / 2, h / 2, 140)); cu = lambda o: o + 2.6 * np.clip((Y / h - .36) * 7, 0, 1) ** 2 + 1.2 * np.clip((X / w - Y / h - .72) * 3.0, 0, 1) ** 2 + .16 * np.sin(X * .5 + 1) * np.sin(Y * .35); ed = lambda q, L: q + .10 * np.sin((Y if L else X) * .9 + 1) * (np.abs(q) > (w if L else h) / 2 - .3) + .07 * np.sin((Y if L else X) * 3.7) * (np.abs(q) > (w if L else h) / 2 - .3)
    v = np.stack([ed(X, 1), ed(Y, 0), cu(.12)], -1).reshape(-1, 3); a = mesh('pp', v, grid_faces(140, 110), 'oldp', rest=v); a.modifiers.new('t', 'SOLIDIFY').thickness = .08; v2 = np.stack([X, Y, cu(.27)], -1).reshape(-1, 3); q = mesh('pi', v2, grid_faces(140, 110), 'pr_lat', rest=v2); at_ = q.data.attributes.new('uv', 'FLOAT_VECTOR', 'POINT'); at_.data.foreach_set('vector', np.c_[X.ravel() / w + .5, Y.ravel() / h + .5, 0 * X.ravel()].astype(np.float32).ravel())
    e = empty('pat', [a, q]); e.matrix_world = T4((-1, 3, 0)) @ Rz(8); tomato(9.5, -10.5, 4.3, 30); tomato(16, -3.5, 3.4, 100); look.camera((2, -66, 66), (3.4, 11, 2), 63, (4, -6, 3), 11)
@pic()
def p3():
    """pizza with pineapple, a small Canadian flag stands in it"""
    wall((.42, .018, .10), (.30, .010, .08)); light(1.0, (0, 0, 5)); p = flat_pizza(0, -1, 0, .3, 1.08); [setattr(o, 'hide_render', True) for e in p.e for o in e.children if o.name.startswith(('mush', 'olive'))]; look.plastic('pine', (.92, .50, .010), (.76, .30, .004), (1, .74, .10), .34, 22, .8, False, 1.4, .45, .1, var=.5); g = np.random.default_rng(9); n_ = 0; PT = []
    while n_ < 17:
        a, r = g.uniform(0, 6.283), 11.2 * math.sqrt(g.uniform(.02, 1)); x, y = r * math.cos(a), r * math.sin(a)
        if any((x - u) ** 2 + (y - w) ** 2 < 10.5 for u, w in PT) or (x * x + (y - 1) ** 2 < 5): continue
        PT.append((x, y)); n_ += 1; s = np.linspace(-.42, .42, 9); k = len(s); ro, ri, h = 3.7, 1.2, 1.15; ring_ = [(ro * math.cos(t) - 2.5, ro * math.sin(t)) for t in s] + [(ri * math.cos(t) - 2.5, ri * math.sin(t)) for t in s[::-1]]; v = np.array([(px, py, z) for z in (0, h) for px, py in ring_]); K = len(ring_); F = [tuple(range(K))[::-1], tuple(range(K, 2 * K))] + [(i, (i + 1) % K, K + (i + 1) % K, K + i) for i in range(K)]; o = mesh('pin', v, F, 'pine', rest=v * 1.7 + n_ * 3); bv = o.modifiers.new('b', 'BEVEL'); bv.width = .16; bv.segments = 3; o.matrix_world = T4((x * 1.08, y * 1.08 - 1, 1.35)) @ Rz(g.uniform(0, 360)) @ Rx(g.uniform(-14, 14)) @ Ry(g.uniform(-14, 14))
    look.plastic('stick', (.62, .40, .18), (.44, .26, .10), (.8, .6, .34), .6, 40, .8, False, 1, .3, .3); world.cyl('stick', (0, 0, .6), (0, 0, 19), .16, 'stick', .03); look.plastic('flagw', (.86, .85, .82), (.74, .73, .70), (.95, .95, .93), .8, 60, .7, False, 1, .2, .2); printmat('pr_flag', pil_img('flag', 1200, 600, flagimg), (.62, .012, .012))
    X, Z = np.meshgrid(np.linspace(0, 11, 90), np.linspace(0, 5.5, 40)); Y = .55 * np.sin(X * .85) * np.clip(X / 4, 0, 1); 
    for off, mt in ((0, 'flagw'), (-.05, 'pr_flag')):
        v = np.stack([X + .15, Y + off, Z + 13.2], -1).reshape(-1, 3); o = mesh('fl', v, grid_faces(40, 90), mt, rest=v)
        if off: at_ = o.data.attributes.new('uv', 'FLOAT_VECTOR', 'POINT'); at_.data.foreach_set('vector', np.c_[X.ravel() / 11, Z.ravel() / 5.5, 0 * X.ravel()].astype(np.float32).ravel())
    look.camera((-8, -80, 46), (1.6, 0, 14.5), 57, (0, -3, 5), 9)
@pic()
def p4():
    """two pizzas behind a heap of gold coins"""
    wall((.030, .024, .034), (.018, .014, .022)); light(1.05, (0, 0, 5), warm=(1, .82, .58), rim=1.6); flat_pizza(-8.5, 9, 9.5, .2, .82, 4, Rx(60) @ Ry(8)); flat_pizza(9.5, 5, 9.5, .9, .82, 7, Rx(56) @ Ry(-9)); g = np.random.default_rng(3); C = coins(260); printmat('pr_b', pil_img('btc', 512, 512, coinface), (.09, .030, .004)); H = {}
    for i, c in enumerate(C):
        for _ in range(60):
            r = 15 * g.random() ** .6; a = g.uniform(0, 6.283); x, y = r * 1.15 * math.cos(a), -8 + r * .52 * math.sin(a); k = (round(x / 1.9), round(y / 1.9)); h = H.get(k, 0); lim = max(0, 6.5 * (1 - (r / 16) ** 1.3))
            if h <= lim: break
        H[k] = h + .34; tl = 3 if h < .2 else 17; M_ = T4((x, y, h + (.02 if h < .2 else .20))) @ Rz(g.uniform(0, 360)) @ Rx(g.uniform(-tl, tl)) @ Ry(g.uniform(-tl, tl)); c.matrix_world = M_; q = decal('bt', 'pr_b', 1.75, 1.75); q.matrix_world = M_ @ T4((0, 0, .262))
    hero = coins(1)[0]; M_ = T4((0, -19.5, 3.9)) @ Rz(-10) @ Rx(62) @ Matrix.Scale(3.3, 4); hero.matrix_world = M_; q = decal('bt', 'pr_b', 1.75, 1.75); q.matrix_world = M_ @ T4((0, 0, .262)); look.area((0, -60, 60), (0, -16, 4), 40, 26000, (1, .86, .60)); look.camera((0, -88, 30), (0, 0, 16.2), 60, (0, -12, 4), 9)
@pic()
def p5():
    """from above: one 45 cm pizza next to two of 30 cm"""
    wall((.010, .070, .40), (.006, .040, .28)); light(1.35, (0, 8, 2), rim=.7); s = .72; flat_pizza(-12.2, 0, 0, .1, 1.5 * s * 15 / R, 4); flat_pizza(14.6, 9.4, 0, .5, s * 15 / R, 7); flat_pizza(14.6, -11.6, 0, 1.2, s * 15 / R, 9); look.camera((.9, -44, 92), (.9, 10.5, 0), 49.5, (0, 0, 1), 16)
@pic()
def p6():
    """last: an open box, a light bulb glows inside instead of a pizza"""
    wall((.012, .16, .075)); light(.50, (0, 0, 6), rim=.8); b = Box(); b.fold(90, 14, 8, T4((0, 2, 0))); bulb(0, 0, .3, 1.55, 260); look.area((0, 1, 13), (0, 1, 0), 3, 9000, (1, .58, .20), 180); look.camera((-20, -88, 44), (0, 0, 20.6), 40, (0, -2, 8), 9)
# ------------------------------------------------ stories
@pic(1920)
def s2():
    """what next: a big question mark among things we talked about"""
    wall((.86, .46, .020), (.74, .33, .010)); light(1.0, (0, 0, 10)); q = qmark(37, 6.5); q.matrix_world = T4((0, 4, 1.9)) @ Rz(-14) @ Rx(90); tomato(-12.5, -5, 3.8, 20); bulb(12.8, -3, 0, .92, 50); sp = Pizza(); [setattr(o, 'hide_render', True) for k, e in enumerate(sp.e) if k != 5 for o in e.children]; sp.root.matrix_world = T4((3, 2.5, .1)) @ Rz(26) @ Matrix.Scale(.86, 4); C = coins(5); [setattr(c, 'matrix_world', T4((-7.4 + .2 * math.sin(i * 2), -11.5, .31 * i + .01)) @ Rz(40 * i) @ Matrix.Scale(1.25, 4)) for i, c in enumerate(C)]
    globe(3.4, T4((-13.5, 8, 3.4)) @ Rx(20) @ Rz(200)); look.camera((0, -100, 34), (0, 0, 13.5), 47, (0, 0, 9), 10)
if __name__ == '__main__':
    O, WD, SMP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); os.makedirs(O, exist_ok=True)
    for nm in sys.argv[4].split():
        fn, h = REG[nm]; t0 = time.time(); look.reset(); materials(); look.settings(WD, WD * h // 1080, SMP, float(os.environ.get('THR', .03))); look.S.cycles.transparent_max_bounces = 16; fn(); bpy.context.view_layer.update(); look.render(f'{O}/{nm}.png'); print(nm, round(time.time() - t0, 1), flush=True)
