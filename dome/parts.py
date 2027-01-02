# models for the missile film. rockets lie along +y (nose at +y), origin in the middle
from kit3 import *; import kit3
def basics():
    mat('tan', (.35, .285, .20), .7, c2=(.21, .165, .115), sc=.9, bump=.3); mat('tand', (.20, .15, .085), .75, sc=1.2); mat('steel', (.34, .35, .36), .42, .9, sc=3, bump=.15); mat('dark', (.022, .022, .026), .55, sc=3); mat('rub', (.012, .012, .013), .8, sc=6); mat('white', (.72, .72, .70), .5, c2=(.5, .48, .44), sc=1.2, dirt=.55); mat('olive', (.10, .115, .075), .6, c2=(.05, .055, .04), sc=.5, dirt=.7); mat('red', (.50, .025, .015), .5); mat('conc', (.34, .33, .31), .85, c2=(.2, .19, .18), sc=.5, bump=.5, dist=.03)
    emit('hot', (1., .55, .20), 9); emit('ember', (1., .24, .035), 6); emit('blue', (.35, .65, 1.), 12); glowtail('fire', (1., .62, .24), (1., .13, .012), 6.5); glowtail('streak', (1., .55, .20), (1., .13, .015), 6); glowtail('plume', (.45, .65, 1.), (.35, .16, .7), 4)
def fins(y, r, L, H, n=4, sweep=.5, th=.02, a0=45, m=None):
    P = []
    for i in range(n):
        a = math.radians(a0 + 360 / n * i); u = V(math.cos(a), 0, math.sin(a)); w = V(-math.sin(a), 0, math.cos(a)); q = [V(0, y + L / 2, 0) + u * r * .9, V(0, y - L / 2, 0) + u * r * .9, V(0, y - L / 2, 0) + u * (r + H), V(0, y - L / 2 + L * (1 - sweep), 0) + u * (r + H)]; v = [p + w * s * th * (1 if k < 2 else .4) for s in (-.5, .5) for k, p in enumerate(q)]; P.append((np.array(v), [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]))
    return merge(P)
def rings(ys, r, w=.03, h=.012, n=40): return merge([lathe([(r, y - w), (r + h, y - w), (r + h, y + w), (r, y + w)], n) for y in ys])
def rivets(ys, r, n=28, s=.012):
    b = ball(8, 5); return merge([at(b, (r * math.cos(a), y, r * math.sin(a)), s) for y in ys for a in np.linspace(0, 2 * np.pi, n, endpoint=False)])
def ballistic(parent=None):
    """heavy missile, 16 m: generic shape, no markings"""
    e = empty(parent=parent); R_0 = .62; og = [(R_0 * math.sin(math.pi / 2 * (1 - u) ** .8) * .98 + .01, 4.9 + 3.1 * u) for u in np.linspace(0, 1, 20)]; obj(lathe([(0, -7.9), (R_0 * .8, -7.9), (R_0, -7.5), (R_0, 4.5)], 56), 'olive', True, parent=e); obj(lathe([(R_0, 4.5), (R_0, 4.9)] + og[1:], 56), 'dark', True, parent=e); obj([rings([-7.2, -5.1, -2.2, .7, 3.3, 4.5], R_0), fins(-7.1, R_0, 1.7, .85, th=.07)], 'olive', parent=e); obj(rivets([-5.25, -2.35, .55, 3.15, 4.38, 4.62], R_0 + .003, 40, .016), 'steel', True, parent=e); obj([box((0, -1.5, R_0 + .03), (.16, 9.5, .10)), box((R_0 + .03, -1.5, 0), (.08, 9.5, .12))], 'olive', bev=.02, parent=e); obj(lathe([(.16, -7.85), (.30, -8.15), (.42, -8.7)], 40), 'dark', True, parent=e); return e
def tamir(parent=None):
    e = empty(parent=parent); r = .08; obj(lathe([(0, -1.5), (r, -1.5), (r, .95)], 36), 'white', True, parent=e); obj(lathe([(r, .95)] + [(r * math.cos(u * 1.5) ** .8, .95 + .55 * u) for u in np.linspace(0, 1, 14)], 36), 'dark', True, parent=e); obj([fins(-1.34, r, .28, .13, th=.014), fins(.45, r, .17, .15, sweep=.6, th=.012)], 'steel', parent=e); obj(rings([-1.05, -.3, .3, .62, .93], r, .012, .004), 'dark', parent=e); obj(merge([lathe([(r + .001, .66), (r + .001, .74)], 36)]), 'red', True, parent=e); return e
def arrow3(parent=None, stage2=True):
    e = empty(parent=parent); obj(lathe([(0, -3.5), (.27, -3.5), (.27, .2), (.20, .55)], 48), 'white', True, parent=e); obj(lathe([(.20, .55), (.20, 2.0)], 48), 'white', True, parent=e); obj(lathe([(.20, 2.0)] + [(.20 * math.cos(u * 1.5) ** .75, 2.0 + 1.5 * u) for u in np.linspace(0, 1, 16)], 48), 'dark', True, parent=e); obj(merge([lathe([(.2715, y), (.2715, y + w)], 48) for y, w in ((-3.3, .22), (-1.6, .12), (-.25, .28))] + [lathe([(.2015, 1.1), (.2015, 1.22)], 48)]), 'dark', True, parent=e); obj([fins(-3.25, .27, .42, .24, th=.03)], 'steel', parent=e); obj(rings([-2.5, -.9, .1, .58, 1.95], .25, .015, .025), 'steel', parent=e); obj(rivets([-2.44, -.84, .05], .272, 30, .008), 'steel', True, parent=e); return e
def killer(parent=None):
    """the part that hits in space: seeker eye, steering engine, tanks"""
    e = empty(parent=parent); obj([lathe([(0, -.55), (.19, -.55), (.21, -.4), (.21, .18), (.15, .30)], 44)], 'white', True, parent=e); obj([lathe([(.15, .30), (.15, .38), (.11, .40), (.105, .55), (.0, .55)], 36), lathe([(.06, -.55), (.09, -.68), (.15, -.82)], 30), rings([-.38, -.05, .18], .21, .012, .008)], 'dark', True, parent=e); obj(at(ball(30, 20), (0, .55, 0), .085), 'eye', True, parent=e)
    obj([at(ball(24, 16), (.24 * math.cos(a), -.22, .24 * math.sin(a)), .085) for a in np.arange(4) * math.pi / 2], 'gold', True, parent=e); obj([cyl((.2 * math.cos(a), .06, .2 * math.sin(a)), (.33 * math.cos(a), .06, .33 * math.sin(a)), .025, .05, 16) for a in np.arange(4) * math.pi / 2 + .785], 'steel', True, parent=e); obj([box((.215 * math.cos(a), -.22, .215 * math.sin(a)), (.03, .22, .03)) for a in np.arange(8) * math.pi / 4 + .39], 'gold', parent=e); return e
def launcher(parent=None, tilt=72):
    """20 tubes on a trailer, after the photo of the real one. fires towards +y up"""
    e = empty(parent=parent); W, H_, L = 2.35, 1.95, 3.1
    obj([box((x, 0, .62), (.16, 6.4, .26)) for x in (-.75, .75)] + [box((0, y, .62), (1.7, .14, .2)) for y in (-3, -1.9, -.7, .5, 1.7, 3)] + [box((0, -2.55, .95), (2.1, 1.3, .4))], 'tan', bev=.025, parent=e)
    obj([box((sx * 1.45, y, .55), (1.1, .2, .16)) for sx in (-1, 1) for y in (-1.6, 2.6)], 'tand', bev=.02, parent=e); obj([cyl((sx * 1.95, y, .05), (sx * 1.95, y, .95), .07, n=18) for sx in (-1, 1) for y in (-1.6, 2.6)], 'steel', True, parent=e); obj([cyl((sx * 1.95, y, 0), (sx * 1.95, y, .07), .26, n=24) for sx in (-1, 1) for y in (-1.6, 2.6)], 'tand', parent=e)
    obj([box((-.45, -2.6, 1.75), (1.0, 1.05, 1.5)), box((.62, -2.55, 1.5), (.85, 1.0, .95)), box((-.45, -2.6, 2.58), (1.1, 1.15, .1))], 'tan', bev=.03, parent=e); obj([box((-.45, -3.14, 1.5 + .11 * i), (.72, .03, .05)) for i in range(7)] + [box((.62, -3.07, 1.3 + .1 * i), (.6, .03, .05)) for i in range(5)], 'dark', parent=e)
    obj([cyl((-.9, -2.2, 2.6), (-.9, -2.2, 6.1), .035, .022, 12), cyl((-1.15, -2.2, 5.9), (-.65, -2.2, 5.9), .012, n=8)] + [cyl((-.9 + dx, -2.2, 5.6), (-.9 + dx, -2.2, 6.3), .012, n=8) for dx in (-.25, .25)], 'steel', True, parent=e); obj([cyl((x, -2.3, 2.63), (x, -2.3, 2.78), .05, n=16) for x in (-.15, .0)], 'ember', True, parent=e)
    h = empty((0, .9, .95), e); h.rotation_euler = (math.radians(tilt), 0, 0); z0 = .25; zc = z0 + H_ / 2; L0 = -.5
    obj([box((sx * (W / 2 - .03), L0 + L / 2, zc), (.06, L, H_)) for sx in (-1, 1)] + [box((0, L0 + L / 2, z), (W, L, .06)) for z in (z0, z0 + H_)] + [box((0, L0 + .05, zc), (W, .08, H_))], 'tan', bev=.012, parent=h)
    obj([box((sx * (W / 2 + .04), L0 + .25 + .42 * i, zc), (.09, .09, H_ + .08)) for sx in (-1, 1) for i in range(7)] + [box((0, L0 + .25 + .42 * i, z), (W + .16, .09, .09)) for z in (z0 - .05, z0 + H_ + .05) for i in range(7)] + [box((sx * (W / 2 + .05), L0 + L / 2, z), (.1, L, .1)) for sx in (-1, 1) for z in (z0 + .05, zc, z0 + H_ - .05)], 'tan', bev=.015, parent=h)
    cw, ch = W / 5, H_ / 4; TC = []; T0 = L0 + L; obj([box((-W / 2 + cw * i, T0 - .1, zc), (.05, .24, H_)) for i in range(6)] + [box((0, T0 - .1, z0 + ch * j), (W, .24, .05)) for j in range(5)], 'tan', bev=.008, parent=h); obj([box((0, T0 - .9, zc), (W - .1, .05, H_ - .1))], 'dark', parent=h)
    lids = []
    for i in range(5):
        for j in range(4): c = V(-W / 2 + cw * (i + .5), T0 - .02, z0 + ch * (j + .5)); TC.append(c); q = obj([box((0, 0, 0), (cw - .07, .035, ch - .07)), box((0, .02, 0), (.05, .02, ch - .1)), box((0, .02, 0), (cw - .1, .02, .05))], 'lid', bev=.006, parent=h); q.location = c; lids.append(q)
    obj([cyl((sx * .7, .2, .05), (sx * .7, 1.35, .28), .07, .05, 18) for sx in (-1, 1)], 'steel', True, parent=h); obj([cyl((sx * .95, 2.1, .7), (sx * .95, 1.35, 1.75), .075, n=18) for sx in (-1, 1)], 'steel', True, parent=e); obj([cyl((.9, -2, 1.0), (.9, -1, .9), .03, n=10)] + [tube(np.stack([.3 * k + .12 * np.sin(np.linspace(0, 6, 30)), np.linspace(-2, .6, 30), .95 + .22 * np.sin(np.linspace(0, math.pi, 30))], -1), .025, 8) for k in (-1, 0, 1)], 'rub', True, parent=e)
    obj([cyl((sx * .95, y, .36), (sx * 1.22, y, .36), .36, n=28) for sx in (-1, 1) for y in (.35, 1.15)], 'rub', True, bev=.03, parent=e); obj([cyl((sx * 1.0, y, .36), (sx * 1.235, y, .36), .17, n=20) for sx in (-1, 1) for y in (.35, 1.15)], 'tand', parent=e); e['h'] = 1; return e, h, TC, lids
def laser(parent=None):
    """container on wheels, a turning head with one big eye"""
    e = empty(parent=parent); L, W, H_ = 6.1, 2.44, 2.5; z = 1.05
    obj([box((0, 0, z + H_ / 2), (W, L, H_))], 'tan', bev=.04, parent=e); obj([box((sx * (W / 2 + .025), -L / 2 + .3 + .28 * i, z + H_ / 2), (.06, .12, H_ - .35)) for sx in (-1, 1) for i in range(20)], 'tan', bev=.02, parent=e); obj([box((sx * W / 2, sy * L / 2, z + H_ / 2), (.16, .16, H_ + .05)) for sx in (-1, 1) for sy in (-1, 1)] + [box((0, sy * L / 2, z + q), (W, .14, .16)) for sy in (-1, 1) for q in (.05, H_ - .05)] + [box((sx * W / 2, 0, z + q), (.14, L, .16)) for sx in (-1, 1) for q in (.05, H_ - .05)], 'tand', bev=.02, parent=e)
    obj([box((0, 0, .85), (1.9, L + 1.2, .25))], 'dark', bev=.03, parent=e); obj([cyl((sx * .85, y, .48), (sx * 1.2, y, .48), .48, n=32) for sx in (-1, 1) for y in (-2.1, -1.0, 2.2)], 'rub', True, bev=.04, parent=e); obj([cyl((sx * 1.0, y, .48), (sx * 1.215, y, .48), .24, n=24) for sx in (-1, 1) for y in (-2.1, -1.0, 2.2)], 'steel', parent=e); obj([box((.45, -L / 2 - .05, z + 1.1 + .13 * i), (1.0, .05, .07)) for i in range(8)], 'dark', parent=e); obj([box((-.62, -L / 2 - .05, z + 1.2), (.85, .05, 2.0))], 'tand', bev=.02, parent=e)
    T = empty((0, 1.2, z + H_), e); obj([lathe([(0, 0), (1.0, 0), (1.0, .18), (.82, .26), (.82, .42), (0, .42)], 56, 'z')], 'tand', True, parent=T); obj([box((sx * .72, 0, .98), (.26, .75, 1.25)) for sx in (-1, 1)], 'tan', bev=.06, parent=T); obj([cyl((sx * .84, 0, 1.25), (sx * .92, 0, 1.25), .26, n=32) for sx in (-1, 1)], 'steel', True, parent=T)
    B = empty((0, 0, 1.25), T); obj(at(ball(56, 36), s=.60), 'tan', True, parent=B); obj([lathe([(.52, .30), (.47, .62), (.41, .66), (.39, .60), (.36, .52)], 56)], 'dark', True, parent=B); obj(lathe([(.38, .50), (.25, .535), (0, .55)], 56), 'lens', True, parent=B); obj([cyl((.30, .30, .44), (.30, .58, .50), .085, n=24), cyl((-.30, .30, .44), (-.30, .56, .50), .06, n=24)], 'dark', True, parent=B); obj([at(ball(20, 12), (.30, .56, .50), (.07, .03, .07))], 'eye', True, parent=B); return e, T, B
def drone(parent=None):
    """small fixed-wing drone, generic"""
    e = empty(parent=parent); obj([lathe([(0, -1.45), (.13, -1.4), (.19, -.6), (.20, .5), (.16, 1.0), (.07, 1.28), (0, 1.33)], 36)], 'dwhite', True, parent=e)
    def wing(sx): Q = [(0, .55), (1.25, -.55), (1.25, -1.0), (0, -1.05)]; v = [(sx * (.1 + x), y, z_) for z_ in (.035, -.035) for x, y in Q]; return np.array(v), [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    wl = empty((0, 0, 0), e); wr = empty((0, 0, 0), e); obj(wing(-1), 'dwhite', bev=.02, parent=wl); obj([box((-1.36, -.85, .1), (.03, .42, .5))], 'dwhite', bev=.01, parent=wl); obj(wing(1), 'wingburn', bev=.02, parent=wr); obj([box((1.36, -.85, .1), (.03, .42, .5))], 'dwhite', bev=.01, parent=wr); obj([cyl((0, -1.42, 0), (0, -1.6, 0), .08, .05, 20)], 'dark', True, parent=e); p = empty((0, -1.58, 0), e); obj([box((0, 0, 0), (1.0, .02, .07))], 'dark', bev=.005, parent=p); obj([at(ball(20, 14), (0, .9, -.16), .09)], 'lens0', True, parent=e); return e, wl, wr, p
# ---- places
def winmat(name, wall, lit=.34):
    """plaster wall with real window cells: frame, glass, some rooms lit. uv in metres"""
    n = new(name); uv = n('SeparateXYZ', {0: n('UVMap').outputs[0]}); u, v = n.m('DIVIDE', uv.outputs[0], 3.1), n.m('DIVIDE', uv.outputs[1], 3.05); fu, fv = n.m('FRACT', u), n.m('FRACT', v); cell = n('CombineXYZ', {0: n.m('FLOOR', u), 1: n.m('FLOOR', v), 2: n.m('MULTIPLY', n('ObjectInfo').outputs['Random'], 57.)}).outputs[0]; wn = n('TexWhiteNoise', {'Vector': cell}); rnd = wn.outputs['Value']; rc = n('SeparateXYZ', {0: wn.outputs['Color']})
    def inside(x, a, b): return n.m('MULTIPLY', n.m('GREATER_THAN', x, a), n.m('LESS_THAN', x, b))
    w = n.m('MULTIPLY', inside(fu, .22, .78), inside(fv, .30, .80)); fr = n.m('MULTIPLY', inside(fu, .245, .755), inside(fv, .325, .775)); mid = n.m('SUBTRACT', 1., inside(fu, .492, .508)); glass = n.m('MULTIPLY', fr, mid); on = n.m('GREATER_THAN', rnd, 1 - lit); warm = n.mix(rc.outputs[1], (1., .58, .24), (.80, .86, 1.)); t = n('TexCoord').outputs['Object']; a = n.noise(t, .25, 6, .7); b = n.noise(t, 3., 4); col = n.mix(n.step(a, .35, .7), wall, tuple(q * .6 for q in wall)); drip = n.noise(n('Mapping', {'Vector': t, 'Scale': (2., 2., .08)}).outputs[0], 1.6, 4); col = n.mix(n.m('MULTIPLY', n.step(drip, .55, .75), .5), col, tuple(q * .35 for q in wall)); col = n.mix(w, col, (.30, .30, .30)); col = n.mix(glass, col, (.012, .016, .024)); cur = n.m('ADD', .35, n.m('MULTIPLY', .65, n.step(fv, .33, .72)))
    p = n('BsdfPrincipled', {'Base Color': col, 'Roughness': n.m('SUBTRACT', .85, n.m('MULTIPLY', glass, .75)), 'Emission Color': warm, 'Emission Strength': n.m('MULTIPLY', n.m('MULTIPLY', glass, on), n.m('MULTIPLY', cur, n.m('ADD', .5, n.m('MULTIPLY', rc.outputs[2], 2.6)))), 'Normal': n('Bump', {'Strength': .35, 'Distance': .05, 'Height': n.m('SUBTRACT', b, n.m('MULTIPLY', w, 1.5))}).outputs[0]})
    cd = n('CameraData').outputs['View Distance']; hz = n.m('MULTIPLY', n.step(cd, 120., 900.), .78); e = n('Emission', {'Color': (.050, .060, .115), 'Strength': 1.}); x = n('MixShader', {0: hz}); n.put(x.inputs[1], p.outputs[0]); n.put(x.inputs[2], e.outputs[0]); out(n, x.outputs[0]); return M[name]
def block(w, d, h, m, seed):
    """one apartment house: walls with uv in metres, balconies, roof with water heaters"""
    g = np.random.default_rng(seed); e = []; c = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]; v, f, uv = [], [], []; s = 0
    for i in range(4):
        a, b = V(*c[i]), V(*c[(i + 1) % 4]); l = np.linalg.norm(b - a); k = len(v); v += [(*a, 0), (*b, 0), (*b, h), (*a, h)]; uv += [(s, 0), (s + l, 0), (s + l, h), (s, h)]; f.append((k, k + 1, k + 2, k + 3)); s += math.ceil(l / 3.1) * 3.1
    o = obj((np.array(v, float), f), m, uv=np.array(uv, float)); R = [box((0, 0, h + .02), (w, d, .05))] + [box((0, sy * (d / 2 - .1), h + .5), (w, .2, 1.0)) for sy in (-1, 1)] + [box((sx * (w / 2 - .1), 0, h + .5), (.2, d, 1.0)) for sx in (-1, 1)] + [box((w * .2, d * .1, h + 1.4), (3.4, 3.2, 2.8))]; B = []; fl = int(h / 3.05)
    for sy in (-1, 1):
        for x in g.choice(np.arange(-w / 2 + 2.2, w / 2 - 2, 3.1), max(1, int(w / 8)), False):
            for j in range(1, fl): B += [box((x, sy * (d / 2 + .75), 3.05 * j + .1), (3.0, 1.5, .18)), box((x, sy * (d / 2 + 1.45), 3.05 * j + .62), (3.0, .09, .9))]
    q = []
    for i in range(int(w * d / 45)): x, y = g.uniform(-w / 2 + 1.5, w / 2 - 1.5), g.uniform(-d / 2 + 1.5, d / 2 - 1.5); q += [cyl((x - .6, y, h + 1.25), (x + .6, y, h + 1.25), .29, n=14)]; B += [box((x, y - 1., h + .55), (1.3, 1.5, .07), np.array(Matrix.Rotation(.6, 3, 'X')))]
    L = [o, obj(R + B, 'conc'), obj(q, 'white', True)] if q else [o, obj(R + B, 'conc')]; return L
class City:
    def __init__(s, n=11, sp=34., hole=0., seed=4):
        for i, w in enumerate(((.46, .42, .36), (.40, .37, .33), (.50, .46, .38), (.34, .35, .37))): winmat(f'w{i}', w)
        emit('lamp', (1., .50, .16), 12); emit('head_', (1., .92, .8), 10); emit('tail_', (1., .05, .02), 7); g = np.random.default_rng(seed); T = []
        for i, (w, d, h) in enumerate(((18, 14, 15.3), (24, 13, 21.4), (15, 15, 27.5), (21, 16, 12.2), (16, 16, 42.7), (26, 12, 18.3), (14, 14, 61), (20, 18, 24.4))): T.append(block(w, d, h, f'w{i % 4}', i))
        for L in T: [setattr(o, 'location', (0, 0, -500)) for o in L]
        s.P = []
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                x, y = i * sp + g.uniform(-3, 3), j * sp + g.uniform(-3, 3)
                if math.hypot(x, y) < hole: continue
                k = int(g.choice(8, p=[.18, .17, .13, .17, .06, .15, .02, .12])); a = float(g.choice([0, math.pi / 2, math.pi])) + g.uniform(-.06, .06); [inst(o, (x, y, 0), (0, 0, a)) for o in T[k]]; s.P.append((x, y, (15.3, 21.4, 27.5, 12.2, 42.7, 18.3, 61, 24.4)[k]))
        mat('road', (.035, .035, .038), .8, sc=.05, bump=.3); W = (n + .5) * sp * 8; obj([box((0, 0, -.1), (W, W, .2))], 'road'); q = []; c1, c2 = [], []; gg = ball(8, 6); emit('glowr', (1., .40, .11), .10); obj([box(((i + .5) * sp, 0, .05), (7, 2 * n * sp, .02)) for i in range(-n, n)] + [box((0, (i + .5) * sp, .04), (2 * n * sp, 7, .02)) for i in range(-n, n)], 'glowr')
        for i in range(-n, n):
            for y in np.arange(-n * sp, n * sp, 24.): q += [at(gg, ((i + .5) * sp + 4, y, 7), .32), at(gg, (y, (i + .5) * sp + 4, 7), .32)]
            for y in g.uniform(-n * sp, n * sp, 7): c1 += [at(gg, ((i + .5) * sp - 1.5 + dx, y, .7), .14) for dx in (-.7, .7)]; c2 += [at(gg, ((i + .5) * sp + 1.5 + dx, y + 9, .7), .12) for dx in (-.7, .7)]
        obj(q, 'lamp'); obj(c1, 'head_'); obj(c2, 'tail_'); [point((x, y, 9), .5, 1400, (1., .55, .22)) for x, y in ((sp * .5, -sp * .5), (-sp * 1.5, sp * .5), (sp * 1.5, sp * 1.5), (-sp * .5, sp * 2.5), (sp * .5, sp * 4.5))]
def trackq(d): return Vector(d).to_track_quat('Y', 'Z').to_euler()
def streaks(S_, t, seed=1, n=26, z=(260, 520), sp=150., far=700., d=(.25, -1, -.30), w=1.):
    """the sky full of falling fire"""
    g = np.random.default_rng(seed); d = V(*d) / np.linalg.norm(d); H = []; b = ball(12, 8)
    for i in range(n):
        p0 = V(g.uniform(-420, 420), g.uniform(far * .55, far * 1.5), g.uniform(*z)); dd = d + V(g.uniform(-.10, .10), 0, g.uniform(-.06, .06)); q = p0 + dd * sp * (t + g.uniform(-.8, .6)); L = g.uniform(70, 170); P = [q - dd * L * u for u in np.linspace(0, 1, 9)]; S_.dyn(trail(P, 1.25 * w, .1, 'streak', 8)); H.append(at(b, q, 1.5 * w))
    S_.dyn(obj(H, 'hot', True))
NBL = len([f for f in os.listdir(PY + 'b1') if f.endswith('.png')]) if os.path.isdir(PY + 'b1') else 0
def boom(S_, c, t, R, seed=0, glow=5., name='fball', sparks=50):
    """simulated fireball that turns into a cloud; two takes, mirrored"""
    if t <= 0: return
    c = V(*c); g = np.random.default_rng(seed); f = min(NBL - 1, int(56 * (1 - math.exp(-.72 * t))) + 1); b = PY + f'b1/b{f:03d}'; S_.dyn(card(c, R * 4.6, R * 4.6, b + '.png', b + 'e.jpg', (.42 * glow + 6 * math.exp(-16 * t)), op=min(1., 1.25 * math.exp(-.12 * t)), flip=bool(seed % 2), axis=(math.sin(seed * 1.7) * .22, 0, 1) if seed else None)); L = []
    if t < 1.6 and sparks:
        for i in range(sparks): d = g.normal(size=3); d /= np.linalg.norm(d); q = R * g.uniform(1.2, 3.6) * (1 - math.exp(-2.2 * t)); p = c + d * q - V(0, 0, R * .5 * t * t); L.append(tube([p, p - d * R * .24 * math.exp(-t)], [R * .011, .0005], 4, False))
        S_.dyn(obj(L, 'ember'))
def column(S_, a, b, w, op=1., fire=0., dark=1.):
    """smoke trail between two points, from the simulated launch"""
    a, b = V(*a), V(*b); L = np.linalg.norm(b - a)
    if L > .3: S_.dyn(card((a + b) / 2, w, L, PY + 'col.png', None, tint=(dark, dark, dark), op=op, axis=(b - a) / L, crop=(max(0., 1 - L / w * .305), 1)))
