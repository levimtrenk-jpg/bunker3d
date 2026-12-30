# space carousel + history story.  python3 space.py OUT WIDTH SAMPLES "names"
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import film as CF; from film import *
def ballv(na=260, nb=520): a, b_ = np.linspace(0, np.pi, na), np.linspace(0, 2 * np.pi, nb, endpoint=False); A, B_ = np.meshgrid(a, b_, indexing='ij'); return np.stack([np.sin(A) * np.cos(B_), np.sin(A) * np.sin(B_), np.cos(A)], -1).reshape(-1, 3), grid_faces(na, nb, wrap=True)
def rimglow(n, sh, col, k, blend=.25):
    fr = n('ShaderNodeLayerWeight', i={'Blend': blend}).outputs['Facing']; e = n('ShaderNodeEmission', i={'Color': (*col, 1), 'Strength': k}); mx = n('ShaderNodeMixShader'); n.link(n.m('MULTIPLY', n.m('POWER', fr, 3.2), .7), mx.inputs[0]); n.link(sh, mx.inputs[1]); n.link(e.outputs[0], mx.inputs[2]); out(n, mx.outputs[0])
def bands(n, v, stops, wob=.10, sc=1.0, seed=0):
    """gas planet: colours by latitude, edges torn by turbulence"""
    q = n('ShaderNodeSeparateXYZ'); n.link(v, q.inputs[0]); w1 = n.noise(n.sc(v, (1.2, 1.2, 5)), 2.2 * sc, 8, .62, .9); w2 = n.noise(n.sc(v, (1, 1, 3.4)), 7.0 * sc, 7, .6, 1.4); z = n.m('ADD', q.outputs[2], n.m('ADD', n.m('MULTIPLY', n.m('SUBTRACT', w1, .5), wob * 2), n.m('MULTIPLY', n.m('SUBTRACT', w2, .5), wob * .8))); r = n('ShaderNodeValToRGB'); n.link(n.m('ADD', n.m('MULTIPLY', z, .5), .5), r.inputs[0]); el = r.color_ramp.elements
    while len(el) < len(stops): el.new(.5)
    for e, (p, c) in zip(el, stops): e.position = p; e.color = (*c, 1)
    return n.mix(n.m('MULTIPLY', n.ramp(w2, .3, .7), .16), r.outputs[0], (1, .96, .88)), w2
def gas(name, stops, wob=.1, sc=1.0, glow=(1, .8, .5), gk=.35):
    m, n = new(name); v = n.attr('rest', True); c, h = bands(n, v, stops, wob, sc); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .72, 'Specular IOR Level': .15}); n.link(c, b.inputs['Base Color']); rimglow(n, b.outputs[0], glow, gk)
_d = lambda L, g=1.55: [(p, tuple(x ** g for x in c)) for p, c in L]
SAT = _d([(0, (.30, .19, .10)), (.12, (.56, .38, .18)), (.24, (.80, .58, .28)), (.34, (.60, .36, .15)), (.42, (.90, .68, .36)), (.52, (.96, .80, .48)), (.60, (.74, .47, .20)), (.70, (.90, .67, .33)), (.84, (.62, .40, .18)), (1, (.34, .23, .13))])
JUP = _d([(0, (.30, .19, .13)), (.14, (.54, .36, .24)), (.25, (.86, .68, .50)), (.34, (.58, .21, .07)), (.42, (.90, .74, .58)), (.52, (.96, .86, .72)), (.60, (.66, .25, .08)), (.68, (.88, .68, .48)), (.80, (.54, .32, .18)), (1, (.30, .20, .13))])
def rock(name, cols, sc=2.0, bump=.5, glow=None, gk=.3, crater=0, rough=.9, ds=.02):
    m, n = new(name); v = n.attr('rest', True); a = n.noise(v, sc, 9, .62, .5); d = n.noise(v, sc * 7, 7, .65); c = n.mix(n.ramp(a, .36, .64), cols[0], cols[1]); c = n.mix(n.m('MULTIPLY', n.ramp(d, .4, .75), .45), c, cols[2]); h = n.m('ADD', a, n.m('MULTIPLY', d, .4))
    for i in range(crater):
        w = n('ShaderNodeTexVoronoi', i={'Scale': sc * (1.6, 3.5, 8)[i], 'Randomness': 1.0}); n.link(v, w.inputs['Vector']); dd = w.outputs['Distance']; pit = n.ramp(dd, .0, .34); rm = n.m('MULTIPLY', n.ramp(dd, .24, .33), n.m('SUBTRACT', 1.0, n.ramp(dd, .33, .46))); h = n.m('ADD', h, n.m('MULTIPLY', n.m('ADD', n.m('MULTIPLY', pit, .9), rm), (1.0, .5, .25)[i])); c = n.mix(n.m('MULTIPLY', rm, .3), c, cols[2]); c = n.mix(n.m('MULTIPLY', n.m('SUBTRACT', 1, pit), .3), c, tuple(x * .5 for x in cols[0]))
    b = n('ShaderNodeBsdfPrincipled', i={'Roughness': rough, 'Specular IOR Level': .12}); n.link(c, b.inputs['Base Color']); bp = n('ShaderNodeBump', i={'Strength': bump, 'Distance': ds}); n.link(h, bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal'])
    if glow: rimglow(n, b.outputs[0], glow, gk)
    else: out(n, b.outputs[0])
BV = ballv()
def planet(mat, r, M_, sq=1.0): o = mesh('pl_' + mat, BV[0] * r * V(1, 1, sq), BV[1], mat, rest=BV[0]); o.matrix_world = M_; return o
def rings(r0, r1, M_, name='rings'):
    m, n = new(name); v = n.attr('rest', True); L = n('ShaderNodeVectorMath', operation='LENGTH', i={0: v}).outputs['Value']; q = n('ShaderNodeCombineXYZ', i={0: L}); f = lambda s_, o_: n.noise(q.outputs[0], s_, o_, .7); a = f(16, 6); g = f(60, 4); c = n.mix(n.ramp(a, .35, .65), (.22, .13, .055), (.80, .56, .27)); den = n.m('ADD', n.m('MULTIPLY', n.ramp(a, .30, .55), .75), n.m('MULTIPLY', g, .35)); gap = n.m('SUBTRACT', 1.0, n.m('MULTIPLY', n.ramp(L, .775, .785), n.m('SUBTRACT', 1.0, n.ramp(L, .815, .825)))); den = n.m('MULTIPLY', den, gap); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .8, 'Specular IOR Level': .1}); n.link(c, b.inputs['Base Color']); n.link(den, b.inputs['Alpha']); out(n, b.outputs[0]); t = np.linspace(0, 2 * np.pi, 500, endpoint=False); R_ = np.linspace(r0, r1, 40); A, Q = np.meshgrid(t, R_, indexing='ij'); p = np.stack([Q * np.cos(A), Q * np.sin(A), 0 * A], -1).reshape(-1, 3); F = [(i * 40 + j, ((i + 1) % 500) * 40 + j, ((i + 1) % 500) * 40 + j + 1, i * 40 + j + 1) for i in range(500) for j in range(39)]; o = mesh('rg', p, F, name, rest=p / r1); o.matrix_world = M_; return o
def back(col, k=1.0):
    wd = D.worlds.new('w'); look.S.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (*col, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = k
def stars(n=420, seed=6, col=(1, .95, .88, 1), k=9, y=600, z=(-60, 460)):
    look.glowmat('star', col, k); g = np.random.default_rng(seed); L = []
    for i in range(n): x, zz = g.uniform(-330, 330), g.uniform(*z); s = .22 + .75 * g.random() ** 6; L.append(tubev([(x, y, zz - s), (x, y, zz), (x, y, zz + s)], np.array([.03, s, .03]), 6))
    v, f = merge_(L); mesh('stars', v, f, 'star')
@pic()
def c0():
    """cover: Saturn over violet paper"""
    wall((.20, .050, .72), (.12, .028, .52)); light(.46, (0, 0, 15), w=.25); gas('sat', SAT, .05, .9); M_ = T4((0, 0, 17)) @ Ry(-17) @ Rx(17); planet('sat', 10.6, M_, .92); rings(13.4, 24.5, M_); look.camera((0, -96, 25), (0, 0, 24.5), 57, (0, -8, 16), 11)
@pic()
def c1():
    """Venus, wrapped in cloud"""
    wall((.78, .055, .020), (.60, .030, .012)); light(.42, (0, 0, 14), rim=1.3, w=.25); m, n = new('ven'); v = n.attr('rest', True); st = _d([(0, (.50, .24, .06)), (.22, (.84, .50, .16)), (.40, (.97, .72, .32)), (.52, (1, .86, .54)), (.64, (.86, .52, .18)), (.80, (.96, .70, .30)), (1, (.60, .31, .09))], 1.5)
    c, h = bands(n, n.sc(v, (1, 1, 1)), st, .34, .62); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .78, 'Specular IOR Level': .14}); n.link(c, b.inputs['Base Color']); bp = n('ShaderNodeBump', i={'Strength': .25, 'Distance': .02}); n.link(h, bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); rimglow(n, b.outputs[0], (1, .72, .35), .7); planet('ven', 14.5, T4((0, 0, 15.4)) @ Ry(24) @ Rx(12)); look.camera((0, -96, 24), (0, 0, 22.5), 57, (0, -12, 15), 11)
@pic()
def c2():
    """Mars at sunset: dusty ochre sky, blue round the small sun"""
    m, n = new('sky'); p = n('ShaderNodeNewGeometry').outputs['Position']; su = Vector((14, 900, 142)); dv = n('ShaderNodeVectorMath', operation='DISTANCE', i={1: tuple(su)}); n.link(p, dv.inputs[0]); L = dv.outputs['Value']; q = n('ShaderNodeSeparateXYZ'); n.link(p, q.inputs[0]); base = n.mix(n.ramp(q.outputs[2], 40, 560) if False else n.m('MINIMUM', 1.0, n.m('MAXIMUM', 0.0, n.m('DIVIDE', q.outputs[2], 560.0))), (.40, .17, .075), (.085, .032, .020)); gl = n.m('EXPONENT', n.m('MULTIPLY', L, -1 / 130)); g2 = n.m('EXPONENT', n.m('MULTIPLY', L, -1 / 42)); c = n.mix(n.m('MINIMUM', 1.0, n.m('MULTIPLY', gl, 1.25)), base, (.085, .30, .66)); c = n.mix(n.m('MINIMUM', 1.0, n.m('MULTIPLY', g2, 1.1)), c, (.48, .80, 1.15)); e = n('ShaderNodeEmission', i={'Strength': 1.0}); n.link(c, e.inputs[0]); out(n, e.outputs[0]); mesh('sky', np.array([(-900, 905, -200), (900, 905, -200), (900, 905, 900), (-900, 905, 900)]), [(0, 1, 2, 3)], 'sky'); look.glowmat('sun', (.86, .95, 1, 1), 14); v, f = ballv(40, 80); o = mesh('sun', v * 10.5, f, 'sun'); o.location = su
    back((.20, .13, .11), .55); N = 520; ys = -125 + 945 * np.linspace(0, 1, N) ** 2.3; X = np.linspace(-1, 1, N); Q = np.array([(x * (70 + (y + 125) * .75), y) for y in ys for x in X]); x, y = Q[:, 0], Q[:, 1]; h = 7.0 * fbm(x * .022 + 3, y * .016, 5) + 1.5 * fbm(x * .16, y * .10, 5) + .55 * np.sin(y * .9 + 3 * vn(x * .08, y * .05)) * vn(x * .05, y * .05) + 34 * sst(y, 300, 700) * np.clip(fbm(x * .006 + 9, y * .004 + 2, 5), 0, 9) ** 1.5; z = (h - 7) * (.30 + .70 * sst(y, 0, 220)) - 7; P3 = np.c_[x, y, z]; rock('mars', ((.30, .085, .028), (.46, .16, .055), (.17, .046, .020)), .06, .8, ds=.9); mesh('land', P3, grid_faces(N, N), 'mars', rest=P3 * 1.0); g = np.random.default_rng(4); L_ = []
    for i in range(520):
        yy = -58 + 420 * g.random() ** 1.7; xx = g.uniform(-1, 1) * (26 + (yy + 60) * .6); k = np.argmin((x - xx) ** 2 + (y - yy) ** 2); r = .35 + 4.2 * g.random() ** 7 + .8 * g.random() ** 2; vv, ff = ballv(12, 20); vv = vv * (1 + .30 * np.sin(vv @ g.normal(size=3) * 3 + 2)[:, None] + .16 * np.sin(vv @ g.normal(size=3) * 7)[:, None]) * r * g.uniform(.6, 1.15, 3); L_.append((vv + (xx, yy, z[k] + r * .12), ff))
    vv, ff = merge_(L_); mesh('rocks', vv, ff, 'mars', rest=vv); look.area((30, 420, 120), (0, 0, 0), 60, 900000, (.62, .80, 1)); look.area((-60, -90, 80), (0, 40, 0), 60, 90000, (1, .60, .40)); look.camera((0, -100, 13), (0, 0, 24.5), 47, (0, 10, 0), 0)
@pic()
def c3():
    """a boot print in grey moon dust"""
    back((.02, .02, .025), .4); N = 1000; X, Y = np.meshgrid(np.linspace(-46, 46, N), np.linspace(-40, 64, N)); a = math.radians(14); U = (X - 1) * math.cos(a) + (Y - 1) * math.sin(a); W = -(X - 1) * math.sin(a) + (Y - 1) * math.cos(a)
    Lh = 16.0; t = np.clip(W / Lh, -1, 1); half = 6.3 * np.sqrt(np.clip(1 - np.abs(t) ** 5, 0, 1)) * (1 + .10 * t - .13 * np.exp(-((t + .15) / .32) ** 2)); inside = half - np.abs(U); E = np.minimum(inside, (Lh - np.abs(W)) * 1.2); dep = sst(E, -.35, .45); rib = sst(np.sin(W * 2 * np.pi / 2.55), -.18, .18); edge = sst(E, 1.0, 1.35); foot = -2.5 * dep + 1.15 * rib * edge * dep; lip = .95 * np.exp(-((E + 1.15) / .85) ** 2) * (E < 1) * (.6 + .8 * vn(U * .5, W * .4)); base = 1.4 * fbm(X * .05, Y * .05, 4) + .34 * fbm(X * .55, Y * .55, 4) * (1 - .7 * dep) + .08 * fbm(X * 3.1, Y * 3.1, 3)
    g = np.random.default_rng(2); Z = base + foot + lip
    for i in range(46):
        cx, cy, r = g.uniform(-44, 44), g.uniform(-38, 62), .6 + 2.6 * g.random() ** 3
        if abs((cx - 1) * math.cos(a) + (cy - 1) * math.sin(a)) < 9 and abs(-(cx - 1) * math.sin(a) + (cy - 1) * math.cos(a)) < 19: continue
        d = np.hypot(X - cx, Y - cy) / r; Z += r * (-.30 * np.exp(-(d / .75) ** 4) + .13 * np.exp(-((d - 1.05) / .28) ** 2))
    v = np.stack([X, Y, Z], -1).reshape(-1, 3); rock('dust', ((.27, .265, .255), (.36, .352, .335), (.17, .167, .162)), .35, .55, ds=.10, rough=.97); mesh('dust', v, grid_faces(N, N), 'dust', rest=v); L_ = []
    for i in range(900):
        xx, yy = g.uniform(-45, 45), g.uniform(-39, 63); i0, j0 = int((yy + 40) / 104 * (N - 1)), int((xx + 46) / 92 * (N - 1)); r = .10 + .75 * g.random() ** 9 + .10 * g.random()
        if E[i0, j0] > -.5 and r > .22: continue
        vv, ff = ballv(8, 12); L_.append((vv * (1 + .22 * np.sin(vv @ g.normal(size=3) * 4)[:, None]) * r + (xx, yy, Z[i0, j0] + r * .3), ff))
    vv, ff = merge_(L_); mesh('peb', vv, ff, 'dust', rest=vv); look.area((-74, 34, 34), (0, 0, 0), 5, 150000, (1, .96, .90)); look.area((60, -40, 60), (0, 0, 0), 60, 9000, (.55, .68, 1)); look.camera((0, -56, 66), (0, 13.5, 0), 55, (0, 0, 0), 0)
@pic()
def c4():
    """Earth, the seven other planets side by side, the Moon: true relative sizes and distance"""
    back((.0016, .0022, .0085), 1.0); stars(300, 3, k=7); k = 1 / 7600.0; D_ = dict(mer=4879, ven2=12104, mar=6779, jup=139820, sat2=116460, ura=50724, nep=49244); rock('mer', ((.26, .22, .19), (.40, .35, .30), (.16, .13, .11)), 2.2, .5, crater=2); gas('ven2', [(0, (.6, .36, .14)), (.5, (.98, .84, .55)), (1, (.7, .42, .18))], .3, .7); rock('mar', ((.36, .11, .035), (.58, .22, .085), (.20, .06, .03)), 1.6, .4); gas('jup', JUP, .055, 1.0); gas('sat2', SAT, .05, .9); gas('ura', [(0, (.30, .62, .70)), (.5, (.52, .84, .88)), (1, (.38, .70, .78))], .03, .8, (.5, .9, 1)); gas('nep', [(0, (.02, .08, .42)), (.45, (.05, .20, .74)), (.6, (.10, .34, .88)), (1, (.03, .11, .50))], .08, .9, (.3, .5, 1)); rock('moon', ((.30, .30, .29), (.52, .51, .49), (.18, .18, .18)), 1.9, .6, crater=2)
    dr = Vector((-.30, 0, .954)); s = 0.0; O_ = Vector((1.0, 0, -5.2)); FAR = 405500; globe(12742 * k / 2, T4(O_) @ Rx(20) @ Rz(200)); s = 12742 * k / 2 + .75
    for nm in ('mer', 'ven2', 'mar', 'jup', 'sat2', 'ura', 'nep'): r = D_[nm] * k / 2; s += r; planet(nm, r, T4(O_ + dr * s) @ Ry(-16) @ Rx(14) @ Rz(50), .96 if r > 3 else 1); s += r
    mr = O_ + dr * (FAR * k); planet('moon', 3474 * k / 2, T4(mr)); print('gap left', FAR * k - s - 3474 * k / 2, 'earth', tuple(O_), 'moon', tuple(mr)); look.area((-70, -80, 60), (0, 0, 20), 16, 70000, (1, .96, .9)); look.area((70, 20, 10), (0, 0, 20), 40, 26000, (.3, .5, 1)); look.camera((0, -120, 24), (0, 0, 24.5), 62, (0, -6, 20), 0)
@pic()
def c5():
    """the Sun, enormous, and all the planets as crumbs in front of it"""
    back((.010, .002, .001), 1.0); m, n = new('sunm'); v = n.attr('rest', True); a = n.noise(v, 4.2, 12, .72, 1.6); w = n('ShaderNodeTexVoronoi', i={'Scale': 95.0}); n.link(v, w.inputs['Vector']); h = n.m('ADD', n.m('MULTIPLY', a, .96), n.m('MULTIPLY', n.m('SUBTRACT', .42, w.outputs['Distance']), .13)); r = n('ShaderNodeValToRGB'); n.link(h, r.inputs[0]); el = r.color_ramp.elements; st = [(.26, (.16, .008, .0004)), (.42, (.62, .055, .002)), (.54, (1, .20, .010)), (.66, (1, .46, .050)), (.80, (1, .86, .36))]
    while len(el) < len(st): el.new(.5)
    for e_, (p_, c_) in zip(el, st): e_.position = p_; e_.color = (*c_, 1)
    fr = n('ShaderNodeLayerWeight', i={'Blend': .30}).outputs['Facing']; c = n.mix(n.m('POWER', fr, 1.6), r.outputs[0], (.85, .10, .004)); e = n('ShaderNodeEmission', i={'Strength': 1.25}); n.link(c, e.inputs[0]); out(n, e.outputs[0]); R_ = 60; planet('sunm', R_, T4((0, 70, -26)) @ Rx(30))
    m2, n2 = new('halo'); p = n2('ShaderNodeNewGeometry').outputs['Position']; dv = n2('ShaderNodeVectorMath', operation='DISTANCE', i={1: (0, 132, -26 + 1.5)}); n2.link(p, dv.inputs[0]); q = n2.m('EXPONENT', n2.m('MULTIPLY', n2.m('MAXIMUM', 0.0, n2.m('SUBTRACT', dv.outputs['Value'], 70.0)), -1 / 15)); e2 = n2('ShaderNodeEmission', i={'Color': (1, .16, .012, 1)}); n2.link(n2.m('MULTIPLY', q, .95), e2.inputs[1]); out(n2, e2.outputs[0]); mesh('halo', np.array([(-300, 132, -200), (300, 132, -200), (300, 132, 300), (-300, 132, 300)]), [(0, 1, 2, 3)], 'halo')
    gas('jup', JUP, .055, 1.0); gas('sat2', SAT, .05, .9); rock('mar', ((.36, .11, .035), (.58, .22, .085), (.20, .06, .03)), 1.6, .4); gas('ura', [(0, (.30, .62, .70)), (.5, (.52, .84, .88)), (1, (.38, .70, .78))], .03, .8, (.5, .9, 1)); gas('nep', [(0, (.02, .08, .42)), (.45, (.05, .20, .74)), (1, (.03, .11, .50))], .08, .9, (.3, .5, 1)); gas('ven2', [(0, (.6, .36, .14)), (.5, (.98, .84, .55)), (1, (.7, .42, .18))], .3, .7); rock('mer', ((.26, .22, .19), (.40, .35, .30), (.16, .13, .11)), 2.2, .5, crater=2)
    x = -12.6; z0 = 1.5; k = 60 * .62 / 696340 * 2.05 / 2 * .72
    for nm, dk in (('mer', 4879), ('ven2', 12104), ('earth', 12742), ('mar', 6779), ('jup', 139820), ('sat2', 116460), ('ura', 50724), ('nep', 49244)):
        r_ = max(.11, dk * k / 2 * 1.0); x += r_ + .55; M_ = T4((x, -20, z0)) @ Ry(-14) @ Rx(12)
        if nm == 'earth': globe(r_, M_)
        else: planet(nm, r_, M_, .95)
        if nm == 'sat2': rings(r_ * 1.25, r_ * 2.2, M_, 'rg2'); x += r_ * .9
        x += r_ + .4
    print('x end', x); look.area((-40, -90, 60), (0, -20, 3), 30, 30000, (1, .9, .8)); look.camera((0, -96, 20), (0, 0, 19), 55, (0, -20, 3), 0)
@pic()
def c6():
    """last: a light bulb stands on the Moon, the Earth rises behind"""
    back((.0012, .0016, .005), 1.0); stars(260, 9); rock('dust', ((.24, .236, .23), (.36, .352, .335), (.15, .148, .144)), .10, .7, ds=.22, rough=.97, crater=0); N = 700; ys = -70 + 330 * np.linspace(0, 1, N) ** 1.6; Q = np.array([(x * (55 + (y + 70) * .6), y) for y in ys for x in np.linspace(-1, 1, N)]); x, y = Q[:, 0], Q[:, 1]; z = 2.6 * fbm(x * .035, y * .035, 5) + .30 * fbm(x * .5, y * .5, 4) - 5.2 - .0011 * np.clip(y - 20, 0, 999) ** 2; g = np.random.default_rng(12)
    for i in range(80):
        cy = -60 + 260 * g.random() ** 1.5; cx = g.uniform(-1, 1) * (45 + (cy + 70) * .5); r = 1.0 + 11 * g.random() ** 3
        if math.hypot(cx, cy) < r + 7: continue
        d = np.hypot(x - cx, y - cy) / r; z += r * (-.24 * np.exp(-(d / .8) ** 4) + .10 * np.exp(-((d - 1.05) / .25) ** 2))
    z = z * sst(np.hypot(x, y), 3, 9) + (-2.6) * (1 - sst(np.hypot(x, y), 3, 9)); v = np.c_[x, y, z]; mesh('ml', v, grid_faces(N, N), 'dust', rest=v); bulb(0, 0, -2.8, 1.75, 240); look.area((0, 0, 14), (0, 0, 0), 4, 26000, (1, .60, .22), 180); globe(27, T4((-46, 230, 62)) @ Rx(30) @ Rz(150)); look.area((-150, 60, 120), (-46, 230, 62), 20, 1.5e6, (1, .97, .92)); look.area((-80, -10, 40), (0, 0, 0), 8, 60000, (.75, .84, 1)); look.camera((0, -88, 14), (0, 0, 15.5), 47, (0, 0, 10), 11)
@pic(1920)
def h1():
    """history story: the pyramids at night under a huge moon"""
    m, n = new('nsky'); p = n('ShaderNodeNewGeometry').outputs['Position']; q = n('ShaderNodeSeparateXYZ'); n.link(p, q.inputs[0]); mo = (168, 900, 430); dv = n('ShaderNodeVectorMath', operation='DISTANCE', i={1: mo}); n.link(p, dv.inputs[0]); c = n.mix(n.m('MINIMUM', 1.0, n.m('MAXIMUM', 0.0, n.m('DIVIDE', q.outputs[2], 760.0))), (.085, .115, .34), (.006, .010, .055)); c = n.mix(n.m('MULTIPLY', n.m('EXPONENT', n.m('MULTIPLY', dv.outputs['Value'], -1 / 150)), .55), c, (.42, .50, .86)); e = n('ShaderNodeEmission', i={'Strength': 1.0}); n.link(c, e.inputs[0]); out(n, e.outputs[0]); mesh('sky', np.array([(-1400, 960, -200), (1400, 960, -200), (1400, 960, 1500), (-1400, 960, 1500)]), [(0, 1, 2, 3)], 'nsky'); stars(420, 5, (.9, .94, 1, 1), 5, 940, (120, 1250)); rock('moonb', ((.42, .42, .41), (.74, .73, .70), (.26, .26, .26)), 1.5, .5, crater=2, ds=.02); planet('moonb', 78, T4((mo[0], 880, mo[2])) @ Rz(40)); look.area((-420, 300, 760), mo, 60, 2.6e7, (1, .98, .92))
    back((.10, .14, .34), .55); N = 420; ys = -90 + 1000 * np.linspace(0, 1, N) ** 2.2; Q = np.array([(x * (60 + (y + 90) * .8), y) for y in ys for x in np.linspace(-1, 1, N)]); x, y = Q[:, 0], Q[:, 1]; du = lambda x, y: 10 * fbm(x * .012 + 5, y * .009, 4) - 14; z = du(x, y) + .28 * np.sin(y * 1.1 + 4 * vn(x * .07, y * .04)) * (.3 + vn(x * .04, y * .04)); rock('sand', ((.50, .30, .12), (.62, .40, .18), (.34, .19, .075)), .12, .5, ds=.35); v = np.c_[x, y, z]; mesh('sand', v, grid_faces(N, N), 'sand', rest=v)
    m, n = new('stone'); v_ = n.attr('rest', True); a = n.noise(v_, .09, 6, .65); d = n.noise(v_, .8, 5, .7); c = n.mix(n.ramp(a, .35, .65), (.42, .27, .13), (.66, .46, .25)); c = n.mix(n.m('MULTIPLY', n.ramp(d, .45, .7), .5), c, (.24, .14, .065)); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .94, 'Specular IOR Level': .1}); n.link(c, b.inputs['Base Color']); bp = n('ShaderNodeBump', i={'Strength': .8, 'Distance': .5}); n.link(n.m('ADD', a, d), bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); out(n, b.outputs[0]); g = np.random.default_rng(8)
    def pyr(cx, cy, half, H, rot, steps, zb):
        V_, F = [], []; sh = H / steps
        for i in range(steps):          # real courses of stone: every step broken into blocks of slightly different depth
            h_ = half * (1 - i / steps); z0, z1 = zb + i * sh, zb + (i + 1) * sh; nb = max(2, int(h_ * 2 / (sh * 1.7)))
            for sd in range(4):
                e_ = np.linspace(-h_, h_, nb + 1)
                for j in range(nb):
                    o_ = g.normal() * sh * .10; mis = g.random() < .03; a0, a1 = e_[j] + sh * .03, e_[j + 1] - sh * .03; dpt = half / steps * 2.2; yo, yi = -h_ + o_ + (sh * .8 if mis else 0), -h_ + dpt; top = z1 - abs(g.normal()) * sh * .10; q = [(a0, yo, z0), (a1, yo, z0), (a1, yi, z0), (a0, yi, z0), (a0, yo, top), (a1, yo, top), (a1, yi, top), (a0, yi, top)]; r_ = sd * math.pi / 2; k = len(V_); V_ += [(X_ * math.cos(r_) - Y_ * math.sin(r_), X_ * math.sin(r_) + Y_ * math.cos(r_), Z_) for X_, Y_, Z_ in q]; F += [(k, k + 1, k + 5, k + 4), (k + 4, k + 5, k + 6, k + 7), (k + 1, k + 2, k + 6, k + 5), (k + 3, k, k + 4, k + 7)]
        v = np.array(V_); o = mesh('pyr', v, F, 'stone', rest=v + cx, smooth=False); o.matrix_world = T4((cx, cy, 0)) @ Rz(rot); return o
    pyr(-18, 235, 105, 134, 33, 74, -12); pyr(165, 420, 98, 122, 33, 60, -12); pyr(-205, 520, 62, 76, 33, 44, -10); look.area((420, 330, 520), (0, 230, 20), 90, 3.4e6, (.72, .82, 1)); look.area((-150, -120, 60), (-10, 200, 20), 60, 2.6e5, (1, .50, .18)); look.camera((0, -88, 6), (0, 0, 33.0), 31, (0, 200, 0), 0)
if __name__ == '__main__':
    O, WD, SMP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); os.makedirs(O, exist_ok=True)
    for nm in sys.argv[4].split():
        fn, h = CF.REG[nm]; t0 = time.time(); look.reset(); materials(); look.settings(WD, WD * h // 1080, SMP, float(os.environ.get('THR', .03))); look.S.cycles.transparent_max_bounces = 16; fn(); bpy.context.view_layer.update(); look.render(f'{O}/{nm}.png'); print(nm, round(time.time() - t0, 1), flush=True)
