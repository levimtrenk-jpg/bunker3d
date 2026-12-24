# the shots that complete the whole film: lining up a square lid, inside a round pipe, a coin on a counter, a jeans pocket, the closing match cut
from film import *; import film as F, vend
class Align(Sit):
    """the square lid comes down turned: its corners land on the frame and stop it. only turned exactly straight does it drop in"""
    kind = 'square'; sun_ = (30, 215, 14.0); T0, HIT, UP, DROP = 15.50, 15.92, 16.05, 16.80
    def build(s): super().build(); o = s.lid; s.mv.remove(o); bpy.data.objects.remove(o); s.lid = cast.lid('square'); s.mv.insert(0, s.lid)
    def pose(s, t):
        top = TH + .001; z = keys([(s.T0, (.17,)), (s.HIT, (top,))], t)[0] if t < s.HIT else top
        if t > s.UP: z = keys([(s.UP, (top,)), (16.25, (top + .035,)), (16.62, (top + .020,)), (s.DROP, (0,))], t)[0] if t < s.DROP else 0
        yaw = rad(27) + rad(3) * math.sin(5 * (t - s.T0)) * math.exp(-3 * (t - s.T0)) if t < s.UP else rad(27) * (1 - ease((t - s.UP) / .55)); q = t - s.HIT; rk = rad(2.2) * math.sin(30 * q) * math.exp(-9 * q) if 0 < q < .5 else 0
        m = X4(0, 0, max(0, z)) @ RZ(yaw) @ RX(rk) @ RY(rk * .6); d = t - s.DROP
        if d > 0: a = rad(1.1) * math.exp(-10 * d); m = X4(0, 0, abs(math.sin(a * math.cos(26 * d))) * R * .5) @ RX(a * math.cos(26 * d)) @ m
        s.put(s.lid, m); s.m = m; tp = m @ V((0, 0, .50)); sw = ss(17.0, 17.6, t); s.top = V((tp.x * .8 + .030 * sw * math.sin(2.1 * (t - 17)), tp.y * .8 + .02 * sw * math.sin(1.7 * (t - 17)), m.translation.z + .50)); s.put(s.rg, X4(*s.top) @ RZ(yaw) @ RX(math.pi / 2)); s.hp = []
        for h, sg in zip(s.h, (1, -1)): p = m @ (V((.78 * R, 0, 0)) * sg); e_ = (s.top - p).normalized(); e = p + V((0, 0, .064)) + V((e_.x, e_.y, 0)) * .02; s.put(h, X4(*e) @ RZ(yaw + (0 if sg > 0 else math.pi)) @ RY(-.18)); s.hp.append(e)
        s.cam([(15.5, (-.52, -1.02, .98, 0, 0, .06, 33)), (16.5, (-.34, -.98, 1.12, 0, 0, .02, 33)), (17.541, (-.12, -1.00, 1.14, 0, 0, 0, 34)), (19.941, (.26, -.96, 1.20, 0, 0, 0, 35))], t, 5.0, (0, -.05, .03))
    def extra(s, t): [s.temp(street.chain([e + V((0, 0, .006)), s.top - V((0, 0, .03))], .026, .0034)) for e in s.hp]; s.temp(street.chain([s.top + V((0, 0, .035)), s.top + V((0, 0, 2.4))])); s.puff.pose(t - s.HIT, k=.45); s.puff2.pose(t - s.DROP, k=.8)
def pt(loc, e, col, r=.07): l = bpy.data.lights.new('pt', 'POINT'); l.energy = e; l.color = col; l.shadow_soft_size = r; o = bpy.data.objects.new('pt', l); L.S.collection.objects.link(o); o.location = loc; o.visible_camera = o.visible_glossy = False; return o
def boat(k=.17):
    """a folded paper boat out of a squared exercise-book page"""
    m, n = L.new('paper'); o = n.obj(); sp = n('ShaderNodeSeparateXYZ', i={0: o}); g = lambda c: n.ramp(n.m('ABSOLUTE', n.m('SUBTRACT', n.m('FRACT', n.m('MULTIPLY', c, 115.0)), .5)), .44, .485); a = n.m('MAXIMUM', g(sp.outputs[0]), g(sp.outputs[2])); f = n.noise(o, 60, 5, .65); wet = n.ramp(sp.outputs[2], .034, .006); c = n.mix(n.m('MULTIPLY', a, .42), n.mix(f, (.66, .64, .58), (.84, .82, .76)), (.22, .38, .62)); c = n.mix(n.m('MULTIPLY', wet, .55), c, (.25, .22, .16)); L.bsdf(n, col=c, rough=.85, spec=.2, n=n.bump(f, .35, .0012))
    Vx = np.array([(-.5, 0, .33), (.5, 0, .33), (-.24, 0, 0), (.24, 0, 0), (0, -.17, .19), (0, .17, .19), (-.24, -.03, .10), (.24, -.03, .10), (0, 0, .56), (-.24, .03, .10), (.24, .03, .10)]) * k; Fc = [(0, 2, 4), (2, 3, 4), (3, 1, 4), (2, 0, 5), (3, 2, 5), (1, 3, 5), (6, 7, 8), (10, 9, 8)]; ob = L.mesh('boat', Vx, Fc, m, smooth=False); q = ob.modifiers.new('s', 'SOLIDIFY'); q.thickness = .0007; return ob
class Pipe(Shot):
    """inside a round concrete pipe: water, leaves and a twig glide along the curved wall, there is no corner to stop them"""
    RP, WZ = .50, -.24
    def __init__(s, W, SMP):
        L.reset(); L.setup(W, SMP, .05, .25); L.camera(); L.hdri(street.A + '/hdri/aarfontein_dusk_1k.hdr', .05, 40); s.tmp = []; s.gob = None; s.mv = [L.S.camera]; s.dust = street.dust(120, ((-.3, .3), (.5, 3), (-.2, .35)), size=.0011); s.mv.append(s.dust)
        ns, na = 900, 200; S_ = np.linspace(-1.2, 8.2, ns); a = np.linspace(0, 2 * np.pi, na, endpoint=False); jt = np.exp(-(((S_ + .55) % 1.0 - .5) / .010) ** 2); X, Y = [], []; Vx = []
        for q, j in zip(S_, jt): c, n = s.line(q); r = s.RP + .016 * j; Vx.append(np.stack([c.x + n.x * r * np.cos(a), c.y + n.y * r * np.cos(a), r * np.sin(a)], -1))
        m, n = L.new('concrete'); o = n.obj(); z = n('ShaderNodeSeparateXYZ', i={0: o}).outputs[2]; b1, b2, f = n.noise(o, 2.6, 7, .65), n.noise(o, 11, 6, .7), n.noise(o, 120, 5, .7); c = n.mix(n.ramp(b2, .3, .72), (.17, .150, .120), (.36, .325, .27)); st = n.ramp(n.noise(n('ShaderNodeMapping', i={'Vector': o, 'Scale': (9, 9, 1.0)}).outputs[0], 1.0, 6, .62), .52, .72); c = n.mix(n.m('MULTIPLY', st, .6), c, (.085, .060, .038)); lv = n.m('ADD', z, n.m('MULTIPLY', n.m('SUBTRACT', b1, .5), .16)); wet = n.ramp(lv, s.WZ + .10, s.WZ + .03); c = n.mix(n.m('MULTIPLY', wet, .85), c, n.mix(n.ramp(b2, .4, .6), (.030, .036, .014), (.060, .050, .026))); pits = n.ramp(n.noise(o, 46, 3, .5), .66, .72); c = n.mix(n.m('MULTIPLY', pits, .7), c, (.05, .042, .034)); L.bsdf(n, col=c, rough=n.mix(wet, (.88,) * 3, (.46,) * 3), n=n.bump(n.m('ADD', n.m('MULTIPLY', f, .5), n.m('ADD', n.m('MULTIPLY', b2, .9), n.m('MULTIPLY', pits, -.8))), .55, .006))
        L.mesh('pipe', np.vstack(Vx), L.grid_faces(ns, na, True)[:, ::-1], m); s.sv = np.linspace(-1.0, 8.0, 560); s.lv = np.linspace(-1, 1, 70)
        w, n = L.new('water'); o = n.obj(); L.bsdf(n, col=(.060, .072, .040), rough=.06, spec=.6, n=n.bump(n.noise(n('ShaderNodeMapping', i={'Vector': o, 'Location': n('ShaderNodeCombineXYZ', i={1: n.val('T')}).outputs[0], 'Scale': (1.0, .45, 1.0)}).outputs[0], 26, 4, .55), .20, .010)); s.wn = w.node_tree.nodes; s.wt = L.mesh('water', np.zeros((560 * 70, 3)) + np.random.default_rng(1).normal(0, 1, (560 * 70, 3)), L.grid_faces(560, 70), w)
        lf = street.litter(); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('grit')]; s.fl = [(o, .72 + .42 * k + .1 * math.sin(5 * k), .55 * math.sin(2.2 * k + .5), k) for k, o in enumerate(lf[:7])]; tw = L.tube('twig', [(-.10, 0, 0), (-.03, .008, .004), (.04, -.004, .002), (.11, .006, .0)], [.0055, .005, .0045, .003], L.simple('bark', (.12, .07, .035), .85, 0, .6, 300), 10); s.fl.append((tw, .95, -.55, 9)); [setattr(q[0], 'scale', (1.7,) * 3) for q in s.fl]; s.boat = boat(.25); s.mv += [q[0] for q in s.fl] + [s.boat]
        e = L.simple('day', (1, .80, .52), .5, es=5.5); c, nn = s.line(8.0); d = L.cyl((c.x, 8.0, 0), .52, .01, e, (math.pi / 2, 0, 0), 96); L.area((c.x, 7.8, .1), (.2, 3, -.2), .8, 42, (1, .76, .46)); s.key = pt((-.22, .55, .34), 5.5, (1, .76, .48)); pt((.12, 3.2, .36), 7, (1, .74, .44)); L.area((.1, -.7, .25), (.05, 1.6, -.1), .5, 5, (.50, .68, 1)); pt((.36, 5.4, .36), 7, (1, .74, .44)); s.fk = pt((0, 0, 0), 6.0, (1, .80, .56), .10); s.mv.append(s.fk); bpy.context.view_layer.update()
    def line(s, q): return V((.013 * q * q, q, 0)), V((1, -.026 * q, 0)).normalized()
    def h(s, q, v, d): return s.WZ + .0065 * np.sin(9 * q - 11 * d + 2.2 * v) + .0045 * np.sin(17 * q - 15 * d - 4 * v) + .003 * np.sin(31 * q - 24 * d + 7 * v)
    def common(s, t): d = t - 29.6; s.dust.location = (.02 * math.sin(d), .10 * d, .02 * math.sin(.7 * d))
    def pose(s, t):
        d = t - 29.6
        for o, q0, v, k in s.fl: q = q0 + .52 * d; v_ = v * (1 - .3 * ss(0, 3, d)) + .05 * math.sin(1.7 * d + k); c, n = s.line(q); wd = math.sqrt(s.RP ** 2 - s.WZ ** 2) * .86; p = c + n * v_ * wd; o.location = (p.x, p.y, float(s.h(q, v_, d)) + .006); o.rotation_euler = (.10 * math.sin(4 * d + k), .10 * math.sin(3.3 * d + 2 * k), k * 1.7 + .55 * d * (1 if k % 2 else -1))
        q = .66 + .46 * d; c, n = s.line(q); p = c + n * (.05 + .05 * math.sin(1.4 * d)); s.boat.location = (p.x, p.y, float(s.h(q, .1, d)) - .018); s.boat.rotation_euler = (.07 * math.sin(5 * d), .06 * math.sin(4.1 * d + 1), rad(62) + .35 * math.sin(1.1 * d)); s.bt = p; s.fk.location = (p.x - .26, p.y - .30, .16)
        q = .46 * d; s.cam([(0, (-.12, -.04 + q, .08, .03, 1.2 + q, -.13, 25)), (1.9, (.0, .10 + q, .0, .06, 1.2 + q, -.12, 27))], d, 3.2, s.bt, .002)
    def extra(s, t):
        d = t - 29.6; Q, v = np.meshgrid(s.sv, s.lv, indexing='ij'); z = s.h(Q, v, d); wd = np.sqrt(np.maximum(0, (s.RP + .002) ** 2 - z ** 2)); nx, ny = 1 / np.hypot(1, .026 * Q), -.026 * Q / np.hypot(1, .026 * Q); P = np.stack([.013 * Q * Q + nx * v * wd, Q + ny * v * wd, z], -1).astype(np.float32); s.wt.data.vertices.foreach_set('co', P.ravel()); s.wt.data.update(); s.wn['T'].outputs[0].default_value = -.30 * d
class Pipe2(Pipe):
    """down at the water: the boat drifts against the wall, the curve just turns it and sends it on"""
    def pose(s, t):
        super().pose(t); d = t - 31.48; q = 1.30 + .42 * d; hit = .62; c, n = s.line(q); v = .02 + .235 * ss(0, hit, d) - .075 * ss(hit + .05, 1.7, d); p = c + n * v; yaw = rad(25) + rad(50) * ss(.1, hit, d) + rad(-95) * ss(hit, hit + .75, d)
        s.boat.location = (p.x, p.y, float(s.h(q, .3, d + 1.88)) - .018); s.boat.rotation_euler = (.07 * math.sin(5 * d) + .22 * math.exp(-5 * max(0, d - hit)) * (d > hit) * math.sin(16 * (d - hit)), .06 * math.sin(4.1 * d + 1), yaw); s.fk.location = (p.x - .30, p.y - .22, .12)
        for o, q0, vv, k in s.fl: o.location.y += .15
        s.cam([(0, (-.24, .78, -.06, .17, 1.46, -.14, 27)), (1.72, (-.18, 1.34, -.10, .20, 2.12, -.13, 27))], d, 3.2, p, .002)
def wood():
    m, n = L.new('wood'); o = n.obj(); sp = n('ShaderNodeSeparateXYZ', i={0: o}); pl = n.m('FLOOR', n.m('DIVIDE', sp.outputs[1], .072)); fr = n.m('ABSOLUTE', n.m('SUBTRACT', n.m('FRACT', n.m('DIVIDE', sp.outputs[1], .072)), .5)); gap = n.ramp(fr, .487, .497); of = n('ShaderNodeCombineXYZ', i={0: n.m('MULTIPLY', pl, 3.7), 2: n.m('MULTIPLY', pl, 1.9)}).outputs[0]; q = n('ShaderNodeVectorMath', operation='ADD', i={0: o, 1: of}).outputs[0]; g = n.noise(n('ShaderNodeMapping', i={'Vector': q, 'Scale': (9, 190, 70)}).outputs[0], 1.0, 7, .62, 1.6); f = n.noise(n('ShaderNodeMapping', i={'Vector': q, 'Scale': (40, 1300, 300)}).outputs[0], 1.0, 4, .6); c = n.mix(n.ramp(g, .30, .70), (.050, .019, .007), (.22, .098, .036)); c = n.mix(n.m('MULTIPLY', n.ramp(f, .52, .75), .55), c, (.045, .018, .007)); c = n.mix(gap, c, (.008, .005, .003)); wr = n.noise(o, 14, 6, .7); L.bsdf(n, col=c, rough=n.ramp(wr, .3, .7, .42, .66), spec=.35, n=n.bump(n.m('ADD', n.m('MULTIPLY', f, .5), n.m('MULTIPLY', gap, -2.0)), .45, .0006)); return m
class Roll(Shot):
    """a coin rolls in over a wooden counter, topples and rings down, like the lid at the start"""
    T0 = 33.20
    def __init__(s, W, SMP):
        L.reset(); L.setup(W, SMP, .04, -.15); L.camera(); L.hdri(street.A + '/hdri/aarfontein_dusk_1k.hdr', .28, 235); s.tmp = []; s.gob = None; L.box('top', (0, .10, -.012), (1.6, .72, .024), wood(), .003); s.c = vend.shekel(); s.mv = [L.S.camera, s.c]; s.dust = street.dust(60, ((-.12, .12), (-.12, .15), (.005, .09)), size=.00016)
        s.more = [vend.shekel() for _ in range(4)]; [s.put(o, X4(x, y, z) @ RZ(a) @ RX(-math.pi / 2)) for o, (x, y, z, a) in zip(s.more, ((.043, .036, .0011, .7), (.049, .034, .0031, 2.1), (.062, .052, .0011, 4.0), (-.040, .046, .0011, 5.1)))]; L.area((-.30, .22, .30), (0, 0, 0), .16, 5.2, (1, .74, .45)); L.area((.32, -.10, .22), (0, 0, 0), .22, 1.3, (.55, .74, 1)); L.area((0, -.35, .30), (0, 0, 0), .3, 1.0, (1, .92, .82))
    def common(s, t): pass
    def pose(s, t):
        r = .0092; h = .00100; d = t - s.T0; T1, T2 = 1.02, 1.36; u = d / T1; x = -.085 * (1 - min(1, u)) ** 1.35; wob = rad(4) * math.sin(15 * d) * (1 - .3 * min(1, u)); y = .010 * math.sin(2.2 * min(1, u)) - .009
        if d < T2: f = max(0, (d - T1 + .05) / (T2 - T1 + .05)); a = (wob if d < T1 else 0) + math.pi / 2 * f ** 2.2; m = X4(x, y, 0) @ RZ(.25 * (1 - min(1, u))) @ RX(-a) @ X4(0, 0, r) @ RY(x / r)
        else:
            q = d - T2; a = rad(9) * math.exp(-4.6 * q) * (q < 1.2); ph = 34 * q * (1 + .8 * q); c = V((0, 0, r)); w = X4(0, 0, r * math.sin(a)) @ RZ(ph) @ RX(a) @ RZ(-ph); m = X4(0, y, 0) @ X4(0, r, h) @ w @ RX(-math.pi / 2)
        s.put(s.c, m); fx = .8 * x; s.cam([(0, (-.052, -.120, .030, -.048, 0, .008, 48)), (1.0, (-.020, -.098, .040, -.004, -.006, .004, 50)), (2.5, (.018, -.066, .066, .003, .0, 0, 52))], d, 9, (x, y + .008 * ss(1.0, 1.4, d), .006), .0005)
def denim(name='denim', dark=1.0):
    m, n = L.new(name); o = n.obj(); sp = n('ShaderNodeSeparateXYZ', i={0: o}); x, z = sp.outputs[0], sp.outputs[2]; w = n.noise(o, 900, 3, .6); u = n.m('ADD', n.m('MULTIPLY', n.m('ADD', x, n.m('MULTIPLY', z, 1.25)), 5200.0), n.m('MULTIPLY', w, 1.6)); tw = n.m('ADD', n.m('MULTIPLY', n.m('SINE', u), .5), .5); th = n.m('ADD', n.m('MULTIPLY', n.m('SINE', n.m('ADD', n.m('MULTIPLY', z, 9500.0), n.m('MULTIPLY', w, 2.0))), .5), .5); big = n.noise(o, 22, 6, .65); fade = n.ramp(big, .35, .70); c = n.mix(n.m('MULTIPLY', n.m('ADD', n.m('MULTIPLY', tw, .75), n.m('MULTIPLY', th, .25)), n.m('ADD', .35, n.m('MULTIPLY', fade, .45))), tuple(q * dark for q in (.008, .018, .060)), tuple(q * dark for q in (.105, .175, .345))); sl = n.ramp(n.noise(n('ShaderNodeMapping', i={'Vector': o, 'Scale': (700, 1, 75)}).outputs[0], 1.0, 4, .6), .60, .74); c = n.mix(n.m('MULTIPLY', sl, .10), c, (.15, .22, .38)); ed = n.attr('edge'); c = n.mix(n.m('MULTIPLY', ed, .55), c, (.34, .44, .60)); L.bsdf(n, col=c, rough=.92, spec=.15, n=n.bump(n.m('ADD', n.m('MULTIPLY', tw, .7), n.m('MULTIPLY', th, .4)), .75, .00022)); return m
ICO = (np.array([(0, 0, 1), (.94, 0, .3), (.29, .9, .3), (-.76, .55, .3), (-.76, -.55, .3), (.29, -.9, .3), (.76, .55, -.4), (-.29, .9, -.4), (-.94, 0, -.4), (-.29, -.9, -.4), (.76, -.55, -.4), (0, 0, -1)]), np.array([(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5), (0, 5, 1), (1, 6, 2), (2, 7, 3), (3, 8, 4), (4, 9, 5), (5, 10, 1), (6, 7, 2), (7, 8, 3), (8, 9, 4), (9, 10, 5), (10, 6, 1), (11, 7, 6), (11, 8, 7), (11, 9, 8), (11, 10, 9), (11, 6, 10)]))
class Pocket(Shot):
    """the little coin pocket of a pair of jeans: coins drop straight in, nothing catches"""
    shut = .22
    T0 = 35.62; HW, HH = .040, .088
    def wav(s, x, z): return .0022 * np.sin(38 * x + 9 * z) + .0016 * np.sin(61 * z - 24 * x + 1) + .0010 * np.sin(120 * x + 70 * z)
    def top(s, x): return .004 * (x / s.HW) ** 2 - .002
    def fy(s, x, z, op): e = np.clip(1 - (x / s.HW) ** 2, 0, 1); k = np.clip(1 + (z - s.top(x)) / .055, 0, 1); return s.wav(x, z) - .0022 - e * (.0052 + (.0060 + op) * k ** 1.6)
    def __init__(s, W, SMP):
        L.reset(); L.setup(W, SMP, .04, .15); L.camera(); L.hdri(street.A + '/hdri/aarfontein_dusk_1k.hdr', .35, 60); s.tmp = []; s.gob = None; d = denim(); dd = denim('denimD', .8)
        g = lambda nm, x0, x1, z0, z1, nx, nz, f, mt, ea=None: (lambda X, Z: L.mesh(nm, np.stack([X, f(X, Z), Z], -1).reshape(-1, 3), L.grid_faces(nz, nx), mt, {'edge': (np.zeros_like(X) if ea is None else ea(X, Z)).ravel()}))(*np.meshgrid(np.linspace(x0, x1, nx), np.linspace(z0, z1, nz)))
        g('sheet', -.16, .16, -.24, .20, 260, 340, s.wav, d); fb = lambda X, Z: s.wav(X, np.full_like(Z, .062)) - .0045 - .0012 * np.sqrt(np.clip(1 - ((Z - .076) / .0205) ** 2, 0, 1)); g('band', -.16, .16, .0555, .0965, 260, 40, fb, dd, lambda X, Z: np.clip((abs(Z - .076) - .0185) / .002, 0, 1))
        fl = lambda X, Z: s.wav(X, Z) - .0068 - .0022 * np.sqrt(np.clip(1 - ((X + .058) / .0065) ** 2, 0, 1)); g('loop', -.0645, -.0515, .046, .106, 20, 60, fl, d, lambda X, Z: np.clip((abs(X + .058) - .0052) / .0012, 0, 1))
        nx, nz = 120, 140; s.X, u = np.meshgrid(np.linspace(-s.HW, s.HW, nx), np.linspace(0, 1, nz)); s.Z = -s.HH - .008 * (1 - abs(s.X) / s.HW) + (s.top(s.X) + s.HH + .008 * (1 - abs(s.X) / s.HW)) * u; Ed = np.maximum(np.clip((abs(s.X) - s.HW + .0012) / .0012, 0, 1), np.clip((u - .985) / .015, 0, 1)); P0 = np.stack([s.X, s.fy(s.X, s.Z, 0), s.Z], -1).reshape(-1, 3); s.pk = L.mesh('patch', P0, L.grid_faces(nz, nx), d, {'edge': Ed.ravel()}); so = s.pk.modifiers.new('s', 'SOLIDIFY'); so.thickness = .0012; so.offset = 1
        th = L.simple('thread', (.52, .21, .035), .6, 0, .5, 2500); s.st = []; ln = []
        for off in (.0022, .0062): ln += [[(sx * (s.HW - off), z) for z in np.arange(-s.HH + .004, .0, .0026)] for sx in (-1, 1)]; ln += [[(x, -s.HH - .008 * (1 - abs(x) / s.HW) + off) for x in np.arange(-s.HW + .004, s.HW - .003, .0026)]]; ln += [[(x, float(s.top(x)) - off - .001) for x in np.arange(-s.HW + .003, s.HW - .002, .0026)]]
        s.seam = ln; s.th = th; fx = [];
        for zz in (.0585, .0935): fx += [(x, float(fb(np.array([x]), np.array([zz]))[0]) - .0003, zz, 0) for x in np.arange(-.158, .158, .0028)]
        for xx in (-.0622, -.0538): fx += [(xx, float(fl(np.array([xx]), np.array([zz]))[0]) - .0003, zz, 1) for zz in np.arange(.048, .105, .0026)]
        L.scatter('stF', ICO, [X4(x, y, z) @ (RY(math.pi / 2) if v else M.Identity(4)) @ M.Diagonal((.00115, .00042, .00042, 1)) for x, y, z, v in fx], th)
        cu = L.simple('rivet', (.62, .27, .10), .34, 1.0, .5, 1500); s.rv = []
        for sx in (-1, 1): o = L.revolve('rv', [(.0001, .0016), (.0012, .0016), (.0016, .0010), (.0026, .0009), (.0034, .0013), (.0042, .0008), (.0044, 0)], cu, 48); x = sx * (s.HW - .0045); z = float(s.top(x)) - .0048; o.location = (x, float(s.fy(np.array([x]), np.array([z]), 0)[0]) - .0012, z); o.rotation_euler = (math.pi / 2, 0, 0)
        s.co = [vend.shekel() for _ in range(4)]; s.mv = [L.S.camera] + s.co; s.dust = street.dust(40, ((-.07, .07), (-.10, -.02), (-.08, .10)), size=.00014); L.area((-.26, -.24, .26), (0, 0, 0), .10, 4.4, (1, .76, .48)); L.area((.30, -.20, .02), (0, 0, 0), .2, 1.3, (.52, .72, 1)); L.area((0, -.4, .1), (0, 0, -.02), .3, 1.0, (1, .93, .84)); s.pose(s.T0); s.extra(s.T0)
    def common(s, t): pass
    TM_ = (.17, .45, .73, 1.03)
    def pose(s, t):
        d = t - s.T0
        for k, (o, t0) in enumerate(zip(s.co, s.TM_)):
            q = d - t0; z = .004 - .42 * q - 3.2 * q * q if q < 0 else .004 - .42 * q - 1.2 * q * q
            z = (.004 + .46 * -q) if q < 0 else max(-.046 + .006 * k, .004 - .46 * q); x = (-.010, .012, -.004, .007)[k] + .008 * q * (-1) ** k; y = -.0044 - .0016 * ss(-.03, .0, z) - .020 * ss(.010, .075, z); s.put(o, X4(x, y, z) @ RY((3 + k) * q * (1 if k % 2 else -1) + k) @ RX(.5 * ss(.0, .09, z) * math.sin(9 * q + k)))
        s.cam([(0, (.062, -.200, .086, 0, -.004, .012, 47)), (.8, (.030, -.176, .090, 0, -.004, -.002, 47)), (1.5, (-.014, -.160, .084, 0, -.004, -.010, 47))], d, 7, (0, -.010, 0), .0006)
    def extra(s, t):
        d = t - s.T0; op = sum(.0030 * math.exp(-6 * (d - a)) * math.sin(min(math.pi, (d - a) * 9) if d - a < .35 else math.pi) for a in s.TM_ if d > a); P = np.stack([s.X, s.fy(s.X, s.Z, op), s.Z], -1).astype(np.float32); s.pk.data.vertices.foreach_set('co', P.ravel()); s.pk.data.update(); Ms = []
        for l in s.seam:
            for i, (x, z) in enumerate(l): a, b = l[max(0, i - 1)], l[min(len(l) - 1, i + 1)]; Ms.append(X4(x, float(s.fy(np.float64(x), np.float64(z), op)) - .0014, z) @ RY(-math.atan2(b[1] - a[1], b[0] - a[0])) @ M.Diagonal((.00105, .00042, .00042, 1)))
        s.temp(L.scatter('stP', ICO, Ms, s.th))
W_, F_ = 2.4, 50; DIST = lambda D: D / (2 * .78 * 10.125 / F_)
class EndCoin(Roll):
    """closing match cut 1: the coin from above, turning"""
    T0 = 42.80
    def pose(s, t): d = t - 42.80; a = -W_ * d; s.put(s.c, X4(0, -.009, .001) @ RZ(a) @ RX(-math.pi / 2)); c = V((0, -.009, 0)); L.look(c + V((0, -.004, DIST(.0184) * (1.10 - .10 * ease(d / .5)))), c, F_, c, 9)
class Race(Shot):
    """only a circle rolls smoothly: the square lid thumps over its corners and gives up, the round one just rolls past it"""
    sun_ = (26, 236, 15.0); shut = .24; T0 = 40.86; SL = (.62, 1.34); X0 = -.62; YS = -.60
    def build(s):
        s.cov = cast.lid(); s.put(s.cov, RZ(rad(20))); s.rd = cast.lid(); s.sq = cast.lid('square'); s.mv += [s.rd, s.sq]; s.pf = [street.Puff(14, 5 + k) for k in (0, 1)]
    def pose(s, t):
        d = t - s.T0; a, b = s.SL; R_ = R * .995; HT = TH / 2
        if d < b: k, u = (0, d / a) if d < a else (1, (d - a - .10) / (b - a - .10)); u = min(1, max(0, u)); ph = math.pi / 2 * (.62 * math.sin(math.pi / 2 * min(1, u / .62)) ** 1.0 if u < .62 else .62 + .38 * ((u - .62) / .38) ** 1.9); xk = s.X0 + 2 * R_ * k
        else: q = d - b; k, xk = 1, s.X0 + 2 * R_; ph = math.pi / 2 - rad(5.5) * abs(math.sin(11 * q)) * math.exp(-4.5 * q)
        base = X4(xk + R_, s.YS, 0) @ RY(ph) @ X4(-R_, 0, R_) @ RY(k * math.pi / 2) @ RX(math.pi / 2) @ X4(0, 0, HT); s.put(s.sq, base)
        x = -2.15 + 1.95 * d; s.put(s.rd, X4(x, -1.02 + .02 * math.sin(3 * d), R) @ RZ(.03 * math.sin(4 * d)) @ RY(x / R) @ RX(math.pi / 2) @ X4(0, 0, HT))
        s.cam([(0, (-.36, -2.75, .40, -.28, -.6, .34, 31)), (1.0, (.04, -2.60, .42, .06, -.6, .31, 32)), (1.95, (.46, -2.55, .46, .44, -.6, .29, 32))], d, 4.5, (.2, -.8, .3), .004)
    def extra(s, t): [p.pose(t - s.T0 - a, c=(s.X0 + 2 * R * (k + 1), s.YS, 0), R=.10, k=.75) for k, (p, a) in enumerate(zip(s.pf, s.SL))]
class EndLid(Shot):
    """closing match cut 3: the cover from above; it stops turning and the picture is the first word of the film again"""
    bl = False; sun_ = (30, 215, 14.0); gob = dict(n=360, gap=.6)
    def build(s): s.lid = cast.lid(); s.mv.append(s.lid); s.puff = street.Puff(14, 3)
    def pose(s, t): d = t - 44.12; a = W_ * .42 * math.exp(-d / .42); s.put(s.lid, X4(0, 0, .030 * (1 - ss(.0, .40, d))) @ RZ(a)); k = DIST(2 * R) * (1.0 + .16 * ease((d - .1) / .9)); L.look(V((0, -.10, k)) + hand(t, .002), V((0, 0, 0)), F_, V((0, 0, 0)), 9)
    def extra(s, t): s.puff.pose(t - 44.50, k=.5)
import shots2
class EndWheel(shots2.Wheel):
    """closing match cut 2: the car wheel face on, turning at the same speed"""
    def pose(s, t):
        d = t - 43.46; r = .327; x = -1.0 + W_ * r * d; s.car.location.x = x; w = x + 1.328
        for a in s.ax: a.rotation_euler.y = x / r
        c = V((w, .74, .33)); L.look(c + V((0, -DIST(.654), .06)), c, F_, c, 8)
F.CLS.update(align=Align, pipe=Pipe, pipe2=Pipe2, race=Race, roll=Roll, pocket=Pocket, endcoin=EndCoin, endwheel=EndWheel, endlid=EndLid)
