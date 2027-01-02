# the sky over your house: missiles, Arrow 3, Iron Dome, laser.  python3 film.py OUT WIDTH SAMPLES JOB/N "shots" [still]
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import *
import json; SHOTS = [tuple(q) for q in json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/shots.json'))]
def earth(R, ctr, lat, lon, spin=0., cloud=True, air=.022, cs=1., cov=.54):
    """real map; lat/lon is turned to +z, north towards +y"""
    n = new('earth'); k = 1 / R; uv = n('UVMap').outputs[0]; pic = lambda g, cs='sRGB', v=uv: (lambda x: (setattr(x, 'image', D.images.load(g, check_existing=True)), setattr(x.image.colorspace_settings, 'name', cs), x)[-1])(n('TexImage', {'Vector': v})); w_ = AS + 'world.jpg' if has('world.jpg') else R_ + '/dig/assets/earth_color.jpg'; col = pic(w_).outputs[0]; q = n('SeparateXYZ', {0: uv})
    if has('region.jpg'): u0, u1, v0, v1 = (18 + 180) / 360, (58 + 180) / 360, (16 + 90) / 180, (50 + 90) / 180; uu = n.m('DIVIDE', n.m('SUBTRACT', q.outputs[0], u0), u1 - u0); vv = n.m('DIVIDE', n.m('SUBTRACT', q.outputs[1], v0), v1 - v0); rg = pic(AS + 'region.jpg', v=n('CombineXYZ', {0: uu, 1: vv}).outputs[0]).outputs[0]; ed = lambda x: n.m('MULTIPLY', n.step(x, .0, .04), n.m('SUBTRACT', 1., n.step(x, .96, 1.))); col = n.mix(n.m('MULTIPLY', ed(uu), ed(vv)), col, rg)
    p = n('BsdfPrincipled', {'Base Color': col, 'Roughness': .75, 'Specular IOR Level': .3, 'Normal': n('Bump', {'Strength': .25, 'Distance': R * .0012, 'Height': n('RGBToBW', {0: col}).outputs[0]}).outputs[0]})
    if has('lights.jpg'): L_ = n('RGBToBW', {0: pic(AS + 'lights.jpg').outputs[0]}).outputs[0]; p.inputs['Emission Color'].default_value = (1., .62, .28, 1); n.put(p.inputs['Emission Strength'], n.m('MULTIPLY', n.m('POWER', n.step(L_, .10, .9), 1.5), 3.4))
    out(n, p.outputs[0])
    nu, nv = 360, 180; lo, la = np.meshgrid(np.linspace(-180, 180, nu + 1), np.linspace(-90, 90, nv + 1)); a, b = np.radians(lo), np.radians(la); v = np.stack([np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b)], -1).reshape(-1, 3); uv = np.stack([(lo + 180) / 360, (la + 90) / 180], -1).reshape(-1, 2); f = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]; E_ = empty(ctr); o = obj((v * R, f), 'earth', True, parent=E_, uv=uv)
    la0, lo0 = math.radians(lat), math.radians(lon); up = V(math.cos(la0) * math.cos(lo0), math.cos(la0) * math.sin(lo0), math.sin(la0)); ea = V(-math.sin(lo0), math.cos(lo0), 0); no = np.cross(up, ea); E_.matrix_world = Matrix.Translation(ctr) @ Matrix([list(ea), list(no), list(up)]).to_4x4()
    if cloud:
        n = new('clds'); t = n('TexCoord').outputs['Object']; tt = n('VectorMath', operation='ADD'); n.put(tt.inputs[0], t); s_ = n('VectorMath', operation='SCALE'); s_.inputs[3].default_value = R * .10 / cs; n.put(s_.inputs[0], n('TexNoise', {'Vector': t, 'Scale': 4 * k * cs}).outputs['Color']); n.put(tt.inputs[1], s_.outputs[0]); c = n.noise(tt.outputs[0], 11 * k * cs, 13, .64); a = n.m('MULTIPLY', n.step(c, cov, cov + .18), .92) if not has('clouds.jpg') else (lambda x: (setattr(x, 'image', D.images.load(AS + 'clouds.jpg', check_existing=True)), n.m('MULTIPLY', n.m('MULTIPLY', n.step(n('RGBToBW', {0: x.outputs[0]}).outputs[0], .25, .95), n.m('ADD', .45, n.m('MULTIPLY', c, 1.05))), .9 if R < 2000 else 1.3, clamp=True))[-1])(n('TexImage', {'Vector': n('Mapping', {'Vector': n('UVMap').outputs[0], 'Location': (.045, 0, 0)}).outputs[0]})); p = n('BsdfPrincipled', {'Base Color': (.9, .92, .95), 'Roughness': 1., 'Normal': n('Bump', {'Strength': .5, 'Distance': R * .006 / cs, 'Height': c}).outputs[0]}); x = n('MixShader', {0: a}); n.put(x.inputs[1], n('BsdfTransparent').outputs[0]); n.put(x.inputs[2], p.outputs[0]); out(n, x.outputs[0]); obj((v * R * (1 + .0035 / max(1, cs * .5)), f), 'clds', True, parent=E_, uv=uv)
    n = new('atm'); lw = n('LayerWeight', {'Blend': .5}).outputs['Facing']; gz = n.m('MULTIPLY', n.m('POWER', lw, 5.), n.m('SUBTRACT', 1., n.step(lw, .86, 1.))); e = n('Emission', {'Color': (.22, .50, 1.), 'Strength': n.m('MULTIPLY', gz, 1.1)}); x = n('AddShader'); n.put(x.inputs[0], n('BsdfTransparent').outputs[0]); n.put(x.inputs[1], e.outputs[0]); out(n, x.outputs[0]); obj((v * R * (1 + air), f), 'atm', True, parent=E_)
    def ll(la_, lo_, h=0.): b_, a_ = math.radians(la_), math.radians(lo_); return np.array(E_.matrix_world @ Vector((R + h) * V(math.cos(b_) * math.cos(a_), math.cos(b_) * math.sin(a_), math.sin(b_))))
    return E_, ll
SPACE = dict(hor=(.001, .0015, .004), low=(.001, .0015, .004), top=(.001, .0015, .004))
@shot
class a1(Set):
    """you run down the stairs of the building; the window flashes; out through it"""
    def build(s):
        basics(); sky(.6); mat('wallp', (.55, .52, .44), .8, sc=.8, bump=.35); mat('wallb', (.12, .24, .30), .6, sc=.8); mat('step', (.42, .40, .37), .6, c2=(.25, .23, .2), sc=2.); n = 11; rz, ry = .17, .30
        obj([box((0, i * ry, -i * rz - .5), (1.7, ry + .02, 1.0)) for i in range(n)], 'step', bev=.012); obj([box((0, i * ry - ry / 2 + .03, -i * rz - .006), (1.6, .05, .02)) for i in range(n)], 'dark'); y1 = n * ry; z1 = -n * rz; obj([box((0, y1 + .9, z1 - .09), (3.4, 2.1, .2))], 'step', bev=.01)
        for sx in (-1, 1): X = sx * (.9 if sx > 0 else 2.0); obj([box((X, 1.5, 1.2), (.1, 9., 9.))], 'wallp'); obj([box((X - sx * .06, 1.5, z1 * .5 - .6), (.03, 9., 2.8), np.array(Matrix.Rotation(-math.atan2(rz, ry), 3, 'X')))], 'wallb')
        yw = y1 + 1.95; ww, wh, wz = 1.15, 1.35, z1 + 1.75; obj([box((-1.8, yw, z1 + 2), (2.4, .2, 7)), box((1.7, yw, z1 + 2), (2.2, .2, 7)), box((0, yw, z1 + .537), (1.2, .2, 1.075)), box((0, yw, wz + wh / 2 + 1.3), (1.2, .2, 2.6))], 'wallp'); obj([box((sx * ww / 2, yw, wz), (.07, .16, wh + .1)) for sx in (-1, 1)] + [box((0, yw, wz + sz * wh / 2), (ww, .16, .07)) for sz in (-1, 1)], 'steel', bev=.01); a = np.linspace(0, 1, 2)
        obj([tube([(.72, 0, .95), (.72, y1, z1 + .95), (.72, y1 + .5, z1 + .95)], .028, 12)] + [cyl((.72, i * ry, -i * rz), (.72, i * ry, -i * rz + .95), .012, n=8) for i in range(n)], 'steel', True); obj([box((-.2, 2.4, 1.35), (.9, .22, .07))], 'hot2' if 'hot2' in M else emit('hot2', (1., .86, .62), 9).name); s.pl = point((-.2, 1.9, 1.1), .25, 60, (1., .85, .65)); s.out = area((0, yw + 1.2, wz + .6), (0, 0, -1), 1.4, 0, (1., .45, .16)); s.wz, s.yw = wz, yw; s.red = point((-1.2, y1 + .4, z1 + 2.5), .1, 30, (1., .06, .03)); w_ = [inst(o, (x, y, -34), (0, 0, .1)) for x, y in ()]; obj([box((0, 1.5, 3.1), (4.6, 9.4, .2))], 'wallp'); winmat('w0', (.46, .42, .36)); [[setattr(o, 'location', (x, y, -20)) for o in block(20, 14, h, 'w0', i)] for i, (x, y, h) in enumerate(((-14, 46, 19), (12, 60, 22), (0, 95, 27)))]
    def frame(s, t, d):
        u = t / d; fl = (.5 + .5 * math.sin(40 * t)) ** 3 * math.exp(-2 * abs(t - .45)) + 1.4 * math.exp(-9 * abs(t - .95)); s.out.data.energy = 60 + 700 * fl; s.red.data.energy = 45 * (math.sin(16 * t) > 0); s.pl.data.energy = 60 * (1 if int(t * 23) % 5 else .25); y = -1.2 + (s.yw + 1.3) * (u ** 1.35); st = abs(math.sin(t * 2 * math.pi * 2.6)); z = 1.55 - .55 * min(max(y, 0), 3.3) + .07 * st; z = z + (s.wz - z) * ss(u, .62, .95); streaks(s, t, 3, 14, (150, 330), 150, 330); cam((.12 * math.sin(t * 2 * math.pi * 1.3) * (1 - u), y, z), (0, y + 2.2, z - .75 * (1 - ss(u, .3, .75)) + 1.4 * ss(u, .7, 1)), 22 + 5 * u, 5 * math.sin(t * 2 * math.pi * 1.3) * (1 - u), .012, t)
@shot
class a2(Set):
    """out over the roofs: the whole sky is burning lines"""
    glow = .8
    def build(s): basics(); sky(1., hor=(.34, .15, .09)); s.c = City(9, hole=20); smokemat('fball', (.55, .46, .40), (1., .36, .07), 10, sc=.055); area((-220, 250, 330), (0, 420, 250), 120, 9e6, (1., .62, .36)); area((160, 300, 120), (0, 430, 250), 100, 5e6, (.5, .6, 1.)); s.p = point((0, 420, 300), 20, 0, (1., .55, .25)); sun((.2, -1, -.5), .25, (.6, .7, 1.))
    def frame(s, t, d): streaks(s, t, 1, 34); boom(s, (-70, 380, 235), t - .45, 42, 2, 8); boom(s, (95, 470, 290), t - 1.05, 52, 5, 8); s.p.data.energy = 3e6 * (math.exp(-abs(t - .6) * 5) + math.exp(-abs(t - 1.25) * 5)) + 1.5e5; l, g_, f, r = path([(0, (0, -6, 14), (4, 60, 26), 20, -16), (d, (-10, -52, 58), (0, 160, 92), 24, 5)], t); cam(l, g_, f, r, .05, t)
@shot
class b1(Set):
    """the wave, seen from the edge of space"""
    glow = .7
    def build(s): basics(); sky(1.2, **SPACE); earth(6000, (0, 0, -6130), 33.5, 32, air=.006, cs=14, cov=.50); sun((-.8, .25, -.35), .85, (.72, .84, 1.)); g = np.random.default_rng(4); s.B = [(ballistic(), V(x, y, z), g.uniform(0, 6)) for x, y, z in ((-3.4, 4, .6), (3.6, 13, -2.6), (-8.5, 20, 4.2), (8.5, 24, 3.0), (.5, 30, 6.0), (-14, 38, -3.5), (14, 42, -1), (-4, 48, -5), (5, 56, 9), (-20, 62, 8), (22, 66, 7), (-9, 80, 12), (11, 90, -8))]; area((-12, -22, 13), (0, 10, 0), 9, 42000, (1., .93, .84)); area((16, 0, -5), (0, 12, 0), 9, 22000, (.4, .62, 1.))
    def frame(s, t, d):
        for i, (e, p, r) in enumerate(s.B): q = p + V(0, -12 * t, 0); e.location = q; e.rotation_euler = (Matrix.Rotation(math.pi, 3, 'Z') @ Matrix.Rotation(r + t, 3, 'Y')).to_euler(); tl = q + V(0, 8.2, 0); s.dyn(trail([tl + V(0, 5.5 * u, 0) for u in np.linspace(0, 1, 8)], .40, 1.1, 'plume', 14))
        l, g_, f, r = path([(0, (7.5, -6, 4.5), (-1.5, 12, 0), 24, 18), (d, (.6, -33, -1.2), (-.3, -6, .6), 27, -10)], t); cam(l, g_, f, r, .06, t)
@shot
class b2(Set):
    """1,600 km in 12 minutes: the arcs over the map"""
    expo = .1; glow = .6
    def build(s): basics(); sky(1.2, **SPACE); s.E, s.ll = earth(637, (0, 0, -637), 33, 43, cov=.60); sun((-.6, .45, -.6), .75, (.74, .85, 1.)); emit('mark', (1., .16, .03), 4); emit('mark2', (.1, .5, 1.), 4); g = np.random.default_rng(2); s.A = [((33.4 + g.uniform(-2.2, 2.2), 49.5 + g.uniform(-2.5, 2.5)), (31.9 + g.uniform(-.5, .8), 34.95), g.uniform(0, .30), g.uniform(26, 46)) for _ in range(15)]
    def frame(s, t, d):
        u = t / d; b = ball(12, 8); H = []
        for a, c, dl, h in s.A:
            k = min(1., max(0., (u * 1.25 - dl) / .80)); 
            if k <= 0: continue
            pos = lambda q: s.ll(a[0] + (c[0] - a[0]) * q, a[1] + (c[1] - a[1]) * q, .6 + h * 4 * q * (1 - q)); P = [pos(k * (1 - w)) for w in np.linspace(0, 1, 26)]; s.dyn(trail(P, .95, .30, 'streak', 8)); H.append(at(b, P[0], 1.3))
        s.dyn(obj(H, 'hot', True)) if H else None
        for (la, lo), m, ph in (((33.4, 49.5), 'mark', 0), ((31.9, 34.95), 'mark2', .4)):
            for q in (0, .5): w = (1.6 * t + ph + q) % 1; c = s.ll(la, lo, .8); R9 = 2 + 9 * w; a = np.linspace(0, 2 * np.pi, 41); s.dyn(obj(tube(np.stack([c[0] + R9 * np.cos(a), c[1] + R9 * np.sin(a), 0 * a + c[2] - .1], -1), .42 * (1 - w) + .02, 6, False), m))
        a_, b_ = s.ll(33.4, 49.5), s.ll(31.9, 34.95); l, g_, f, r = path([(0, a_ + V(30, -95, 110), a_ + V(-26, 10, 0), 26, 14), (d, b_ + V(28, -105, 150), b_ + V(34, 10, 0), 27, -6)], t); cam(l, g_, f, r, .05, t)
@shot
class c1(Set):
    """riding on it: the nose burns, the clouds fly past"""
    glow = .75; expo = .1
    def build(s): basics(); sky(.8, hor=(.45, .20, .10), low=(.08, .09, .2)); s.b = ballistic(); sun((-.7, .3, -.5), 2.2, (1, .8, .62)); s.p = point((0, 9.5, 0), .5, 9000, (1., .45, .15)); smokemat('cl', (.34, .36, .46), soft=1.3, sc=.06); g = np.random.default_rng(3); s.cl = [(V(g.uniform(-90, 90), g.uniform(0, 400), g.uniform(-58, -20)), g.uniform(9, 24), i) for i in range(40)]; area((-9, -6, 9), (0, 2, 0), 5, 2600, (.55, .7, 1.))
    def frame(s, t, d):
        s.b.rotation_euler = (0, .9 * t, 0); s.dyn(puffs([(V(c[0], (c[1] - 300 * t) % 400 - 130, c[2]), (r * 1.3, r * 2.6, r * .7), i) for c, r, i in s.cl], 'cl')); g = np.random.default_rng(int(t * 30)); th = np.linspace(0, 1, 16)
        for k, (r1, L) in enumerate(((.85, 7), (1.15, 10))): P = np.stack([0 * th, 8.5 - L * th, 0 * th], -1); q = trail(P, .1, r1, 'fire', 24); v = np.array([x.co for x in q.data.vertices]); w = .07 + (r1 - .0) * np.sqrt(np.repeat(th, 24)) * (1 + .10 * np.sin(9 * np.tile(np.arange(24), 16) + 50 * t + 7 * np.repeat(th, 24))); a = np.arctan2(v[:, 2], v[:, 0]); v[:, 0], v[:, 2] = w * np.cos(a), w * np.sin(a); q.data.vertices.foreach_set('co', v.ravel())
        s.dyn(obj([tube([(x, y, z), (x * 1.05, y - 5, z * 1.05)], [.035, .002], 5, False) for x, y, z in np.stack([g.normal(0, 1.3, 46), g.uniform(-16, 9, 46), g.normal(0, 1.3, 46)], -1) if math.hypot(x, z) > .8], 'ember')); s.p.data.energy = 1500 * g.uniform(.7, 1.2); l, g_, f, r = path([(0, (-4.2, -15, 3.0), (.1, 2, .2), 26, -18), (d * .5, (-9.0, 1, 3.4), (.2, 2.2, 0), 26, -4), (d, (-5.2, 17.5, 1.8), (.2, 2.5, -.2), 27, 10)], t); cam(l, g_, f, r, .05, t)
@shot
class c2(Set):
    """a rifle bullet next to it is left behind"""
    glow = .6; expo = .15
    def build(s): c1.build(s); mat('brass', (.62, .30, .07), .35, .9, sc=4, bump=.1); s.bu = empty(); obj(lathe([(0, -1.3), (.34, -1.3), (.42, -1.0), (.42, .2)] + [(.42 * math.cos(u * 1.5) ** .8, .2 + 1.3 * u) for u in np.linspace(0, 1, 14)], 40), 'brass', True, parent=s.bu); obj(rings([-.5, -.35], .42, .03, .02), 'dark', parent=s.bu)
    def frame(s, t, d):
        u = t / d; s.b.rotation_euler = (0, .9 * t, 0); s.b.location = (1.1, -14 + 34 * u ** .8, 0); s.p.location = (1.1, s.b.location.y + 9.5, 0); s.bu.location = (-1.5, 1.5 - 9 * max(0, u - .25), .35); s.bu.rotation_euler = (0, 30 * t, 0); y = s.b.location.y; s.dyn(puffs([(V(c[0], (c[1] - 240 * t) % 400 - 130, c[2]), (r * 1.3, r * 2.6, r * .7), i) for c, r, i in s.cl], 'cl')); th = np.linspace(0, 1, 14); s.dyn(trail(np.stack([0 * th + 1.1, y + 8.6 - 12 * th, 0 * th], -1), .15, 1.35, 'fire', 24)); s.dyn(trail([(1.1, y - 8.4 - 9 * q, 0) for q in np.linspace(0, 1, 8)], .45, 1.4, 'fire', 18)); g = np.random.default_rng(int(t * 30)); s.dyn(obj([tube([(x, yy, z), (x, yy - 4, z)], [.02, .002], 5, False) for x, yy, z in np.stack([g.uniform(-6, 6, 40), g.uniform(-12, 16, 40), g.uniform(-4, 5, 40)], -1)], 'blue')); setk('blue', 2.5); l, g_, f, r = path([(0, (-6.8, -7.5, 2.6), (-.6, 2.5, .2), 30, -10), (d, (-7.4, -3.0, 1.6), (.2, 5.5, .1), 27, 7)], t); cam(l, g_, f, r, .05, t)
@shot
class d1(Set):
    """the flash and the huge cloud over the city"""
    glow = 1.
    def build(s): basics(); sky(.8, hor=(.24, .12, .10)); s.c = City(9, hole=62, seed=7); smokemat('fball', (.50, .42, .38), (1., .34, .06), 12, sc=.035); s.p = point((0, 300, 250), 12, 0, (1., .62, .32)); s.w1 = area((-150, 170, 330), (0, 300, 215), 90, 1, (1., .60, .34)); s.w2 = area((170, 190, 130), (0, 300, 215), 90, 1, (.45, .58, 1.)); n = new('shk'); lw = n('LayerWeight', {'Blend': .5}).outputs['Facing']; e = n('Emission', {'Color': (.75, .85, 1.), 'Strength': n.m('MULTIPLY', n.m('POWER', lw, 7.), 1.6)}); e.name = 'E'; x = n('AddShader'); n.put(x.inputs[0], n('BsdfTransparent').outputs[0]); n.put(x.inputs[1], e.outputs[0]); out(n, x.outputs[0])
    def frame(s, t, d):
        t0 = .42; c = V(0, 300, 215); streaks(s, t * .6, 6, 12); k = t - t0
        if k < 0: q = c + V(-60, 150, 190) * (-k / t0); s.dyn(trail([q + V(-60, 150, 190) * w * .9 for w in np.linspace(0, 1, 9)], 2.6, .3, 'streak', 10)); q = c + V(70, -120, -200) * (-k / t0); s.dyn(trail([q + V(70, -120, -200) * w * .8 for w in np.linspace(0, 1, 9)], 1.8, 2.5, 'plume', 10))
        boom(s, c, k, 78, 1, 12, sparks=90)
        if 0 < k < 1.6: s.dyn(obj(at(ball(64, 40), c, 30 + 330 * k), 'shk', True))
        s.p.data.energy = 3e6 * math.exp(-2.4 * max(0, k)) * (k > 0) + 2e5; s.w1.data.energy = 3.6e6 * (k > 0) * (.35 + .65 * math.exp(-1.2 * max(0, k))); s.w2.data.energy = 8e5 * (k > 0); S.view_settings.exposure = BASE + 2.6 * math.exp(-14 * max(0, k)) * (k > 0); sh = .05 + 1.6 * math.exp(-5 * abs(k - .75)) * (k > .3); l, g_, f, r = path([(0, (24, -46, 44), (0, 200, 128), 22, -9), (d, (-8, -14, 34), (0, 200, 150), 20, 4)], t); cam(l, g_, f, r, sh * .5, t)
@shot
class d2(Set):
    """inside: the blast reaches the window"""
    glow = .7
    def build(s):
        basics(); sky(.6, hor=(.34, .17, .10)); mat('wallp', (.50, .40, .30), .85, sc=.8); mat('woodf', (.17, .085, .035), .55, c2=(.09, .04, .018), sc=2.); mat('alu', (.60, .61, .62), .4, .6, sc=5); mat('leaf', (.05, .17, .035), .6, sc=8); mat('pot', (.44, .15, .06), .7, sc=6); mat('cloth', (.55, .50, .42), .95, sc=12, bump=.5); n = new('glass'); x = n('MixShader', {0: n.m('ADD', .05, n.m('MULTIPLY', n('LayerWeight', {'Blend': .25}).outputs['Fresnel'], .5))}); n.put(x.inputs[1], n('BsdfTransparent', {'Color': (.90, .95, .96)}).outputs[0]); n.put(x.inputs[2], n('BsdfGlossy', {'Roughness': .03}).outputs[0]); out(n, x.outputs[0]); winmat('w0', (.46, .42, .36)); winmat('w1', (.40, .37, .33))
        [[setattr(o, 'location', (x_, y, -18)) for o in block(20, 14, h, f'w{i % 2}', i)] for i, (x_, y, h) in enumerate(((-16, 42, 22), (11, 50, 25), (-2, 86, 30), (28, 80, 20), (-38, 90, 27)))]
        obj([box((-1.75, .1, 1.6), (1.5, .24, 3.4)), box((1.75, .1, 1.6), (1.5, .24, 3.4)), box((0, .1, .35), (2.2, .24, .9)), box((0, .1, 2.95), (2.2, .24, .8))], 'wallp'); obj([box((0, -.16, .82), (2.35, .44, .07))], 'woodf', bev=.012); obj([box((sx * 1.0, .05, 1.68), (.07, .2, 1.76)) for sx in (-1, 1)] + [box((0, .05, 1.68 + sz * .87), (2.06, .2, .07)) for sz in (-1, 1)], 'alu', bev=.008); s.pn = []
        for sx, y in ((-.5, .02), (.5, .09)): e = empty((sx, y, 1.68)); obj([box((a * .49, 0, 0), (.07, .05, 1.66)) for a in (-1, 1)] + [box((0, 0, b * .80), (1.0, .05, .07)) for b in (-1, 1)], 'alu', bev=.008, parent=e); obj([box((0, 0, 0), (.92, .008, 1.56))], 'glass', parent=e); s.pn.append((e, sx, y))
        s.pt = empty((-.62, -.18, .86)); obj(lathe([(0, 0), (.085, 0), (.115, .17), (.125, .17), (.125, .20), (.10, .20), (.09, .15), (0, .15)], 36, 'z'), 'pot', True, parent=s.pt); g = np.random.default_rng(2); L = []
        for i in range(26): a = g.uniform(0, 6.3); q = np.linspace(0, 1, 7); h = g.uniform(.18, .42); r = g.uniform(.08, .24); P = np.stack([r * q ** 1.5 * math.cos(a), r * q ** 1.5 * math.sin(a), .15 + h * np.sin(q * 1.9)], -1); w = .026 * np.sin(np.pi * np.clip(q + .08, 0, 1)) ** .7 + .002; sd = np.array([-math.sin(a), math.cos(a), 0]); L.append((np.concatenate([P - sd * w[:, None], P + sd * w[:, None]]), [(k, k + 1, k + 8, k + 7) for k in range(6)]))
        obj(L, 'leaf', True, parent=s.pt); s.cu = empty((.45, -.2, .86)); obj(lathe([(0, 0), (.04, 0), (.045, .10), (.041, .10), (.037, .008), (0, .008)], 36, 'z'), 'glass', True, parent=s.cu); s.fl = area((0, 7, 5), (0, 0, 1.6), 3, 0, (1., .52, .22)); area((-1.5, -2.6, 2.6), (0, 0, 1.4), 1.2, 110, (1., .78, .55)); s.pp = point((0, 60, 45), 4, 0, (1, .6, .3)); smokemat('fball', (.5, .42, .38), (1., .34, .06), 12, sc=.12)
    def frame(s, t, d):
        h = .38; k = t - h; a = math.exp(-2.4 * k) if k > 0 else 0.; j = lambda f, p: a * math.sin(f * t + p); boom(s, (4, 190, 62), t + .25, 40, 1, 8, sparks=0); s.fl.data.energy = 900 * math.exp(-1.2 * t) + 120
        for i, (e, x, y) in enumerate(s.pn): e.location = (x + .012 * j(95, i), y + .018 * j(118, 2 * i), 1.68 + .010 * j(101, i + 1)); e.rotation_euler = (.022 * j(107, i), 0, .012 * j(89, i))
        s.pt.location = (-.62 + .02 * j(60, 0), -.18 - .05 * (1 - a) * (k > 0), .86 + abs(.03 * j(45, 1))); s.pt.rotation_euler = (.10 * j(48, 0), .12 * j(52, 1), 0); s.cu.location = (.45 + .012 * j(77, 0), -.2, .86 + abs(.02 * j(64, 0))); s.cu.rotation_euler = (.14 * j(70, 1), .12 * j(66, 0), 0); X, Z = np.meshgrid(np.linspace(0, 1, 60), np.linspace(0, 1, 30)); g = np.random.default_rng(int(t * 30))
        for sg in (-1, 1): bl = (.04 + .55 * math.exp(-3.0 * abs(k - .12)) * (k > 0) + .12 * a) * (1 - Z) ** 1.3; v = np.stack([sg * (.80 + .55 * X), -.20 - .045 * np.sin(X * 38 + 2 * sg) * (.5 + .5 * (1 - Z)) - bl * (.9 + .25 * np.sin(X * 9 + 22 * t)) * .7, .55 + 2.15 * Z], -1).reshape(-1, 3); s.dyn(obj((v, [(r_ * 60 + c, r_ * 60 + c + 1, (r_ + 1) * 60 + c + 1, (r_ + 1) * 60 + c) for r_ in range(29) for c in range(59)]), 'cloth', True))
        if k > 0: s.dyn(obj([at(ball(6, 4), (g.uniform(-1.1, 1.1), -.1 - g.uniform(0, 1.8) * min(1, 2 * k), g.uniform(.8, 2.6)), .004) for _ in range(90)], 'white'))
        l, g_, f, r = path([(0, (.55, -3.3, 1.75), (0, 0, 1.55), 30, -4), (d, (-.18, -2.25, 1.55), (-.05, 0, 1.58), 27, 4)], t); cam(l, g_, f, r, .004 + .055 * a, t)
def field(s, moon=1.):
    basics(); mat('soil', (.17, .125, .075), .95, c2=(.07, .055, .03), sc=.35, bump=.8, dist=.08); mat('scrub', (.07, .085, .035), .9, sc=3); X, Y = np.meshgrid(np.sign(np.linspace(-1, 1, 200)) * np.abs(np.linspace(-1, 1, 200)) ** 2 * 320, np.sign(np.linspace(-1, 1, 200)) * np.abs(np.linspace(-1, 1, 200)) ** 2 * 320); r = np.hypot(X, Y); Z = .10 * np.sin(X * .9 + np.sin(Y)) * np.cos(Y * .7) * ss_(r, 4, 10) + 9 * ss_(r, 50, 260) * (.5 + .5 * np.sin(X * .021 + 1) * np.cos(Y * .017 + 2)) - .03; n = 200; obj((np.stack([X, Y, Z], -1).reshape(-1, 3), [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]), 'soil', True); g = np.random.default_rng(6)
    puffs([(V(x, y, .15), (q, q, q * .7), i) for i, (x, y, q) in enumerate(zip(g.uniform(-45, 45, 130), g.uniform(-45, 60, 130), g.uniform(.25, .9, 130))) if math.hypot(x, y) > 7], 'scrub'); puffs([(V(x, y, 0), q, i) for i, (x, y, q) in enumerate(zip(g.uniform(-14, 14, 260), g.uniform(-14, 14, 260), g.uniform(.03, .13, 260))) if math.hypot(x, y) > 3], 'conc')
    mat('lid', (.050, .048, .044), .6, c2=(.14, .12, .09), sc=3); emit('far', (1., .6, .3), 9); obj([at(ball(6, 4), (x, 255, 8 + y), .55) for x, y in zip(g.uniform(-240, 240, 200), g.uniform(-2, 7, 200))], 'far')
def ss_(x, a, b): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
DUSK = dict(hor=(.55, .22, .09), low=(.10, .10, .24), top=(.010, .018, .06))
@shot
class e1(Set):
    """the launcher everybody knows"""
    expo = .35; glow = .5
    def build(s): field(s); (sky_photo('hdr_qwantani_dusk_2.hdr', .17, 2.2) if has('hdr_qwantani_dusk_2.hdr') else sky(.8, **DUSK)); s.la = launcher(); s.la[0].rotation_euler = (0, 0, math.radians(18)); area((-7, -6, 7), (0, 0, 2.5), 4, 2600, (1., .80, .58)); area((9, 5, 6), (0, 0, 3), 4, 2400, (.45, .62, 1.)); area((4, -9, 2), (0, 0, 2.5), 3, 500, (1., .9, .8)); area((-5, 7, 11), (0, 1, 3), 4, 3800, (1., .84, .66))
    def frame(s, t, d): s.la[1].rotation_euler = (math.radians(20 + 52 * ss(t, 0, .75)), 0, 0); l, g_, f, r = path([(0, (-9.0, -8.0, .8), (0, .8, 2.2), 30, -12), (d * .5, (-9.2, .5, 2.6), (0, 1.0, 2.9), 30, 3), (d, (-5.4, 6.6, 7.2), (.1, 1.3, 3.0), 33, 8)], t); cam(l, g_, f, r, .012, t)
@shot
class e2(Set):
    """size: three metres against sixteen"""
    expo = .3; glow = .35
    def build(s): field(s); (sky_photo('hdr_qwantani_dusk_2.hdr', .17, 2.2) if has('hdr_qwantani_dusk_2.hdr') else sky(.8, **DUSK)); s.b = ballistic(); s.t = tamir(); mat('pad', (.20, .20, .21), .8, sc=.6); obj([cyl((2.0, 2, -.2), (2.0, 2, .18), 2.2, n=64), cyl((-2.1, 0, -.2), (-2.1, 0, .18), 1.0, n=48)], 'pad', bev=.03); area((-9, -12, 10), (0, 0, 7), 6, 7500, (1., .82, .60)); area((12, 2, 12), (0, 0, 8), 6, 7500, (.45, .62, 1.))
    def frame(s, t, d): u = ss(t, .1, .55); s.b.location = (2.0, 2, 9.0 - 14 * (1 - u)); stand(s.b, .6 * t); s.t.location = (-2.1, 0, 1.70); stand(s.t, .5 * t); l, g_, f, r = path([(0, (-3.4, -5.0, 1.2), (-1.6, 0, 1.9), 34, -6), (d, (-4.5, -21, 3.2), (.5, 1, 7.6), 30, 3)], t); cam(l, g_, f, r, .02, t)
def blast(s, p, d, t, L, name='sm', r0=.3, r1=2.2, n=34, seed=0): return column(s, V(*p) + V(*d) / np.linalg.norm(d) * L, p, 5.2 * r1, .95)
def blast0(s, p, d, t, L, name='sm', r0=.3, r1=2.2, n=34, seed=0):
    """smoke column left behind: from p back along d"""
    g = np.random.default_rng(seed); d = V(*d); I = []
    for i in range(n): u = (i + .5) / n; I.append((V(*p) + d * L * u + g.normal(size=3) * (.1 + .5 * u) * r1 * .45, (r0 + (r1 - r0) * u ** .7) * g.uniform(.8, 1.25), i + seed))
    return s.dyn(puffs(I, name))
@shot
class f1(Set):
    """Arrow 3 leaves the canister"""
    expo = .2; glow = .8
    def build(s):
        field(s); (sky_photo('hdr_qwantani_dusk_2.hdr', .17, 2.2) if has('hdr_qwantani_dusk_2.hdr') else sky(.8, **DUSK)); smokemat('sm', (.66, .60, .55), sc=.5); smokemat('smf', (.7, .6, .5), (1., .42, .10), 9, sc=.6); e = empty(); obj([box((x, 0, .9), (.2, 9, .35)) for x in (-1, 1)] + [box((0, y, .9), (2.4, .2, .3)) for y in (-4, -2, 0, 2, 4)] + [box((0, 3.4, 1.9), (2.6, 1.8, 1.7))], 'tan', bev=.03, parent=e); obj([cyl((sx * 1.05, y, .5), (sx * 1.4, y, .5), .5, n=32) for sx in (-1, 1) for y in (-.2, 1.0, 2.9)], 'rub', True, bev=.04, parent=e)
        obj([lathe([(.40, .2), (.44, .2), (.44, 7.4), (.37, 7.4), (.37, .3)], 40, 'z')], 'tan', True).location = (0, -3.4, .9); [setattr(obj([lathe([(.40, .2), (.44, .2), (.44, 7.4), (0, 7.45)], 40, 'z')], 'tan', True), 'location', (x, y, .9)) for x, y in ((-.95, -3.4), (.95, -3.4), (-.95, -2.45), (0, -2.45), (.95, -2.45))]; obj([box((0, -2.92, z), (3.0, 2.0, .14)) for z in (2.2, 4.4, 6.6)], 'tand', bev=.02); obj([cyl((sx * 1.2, 2.2, 1.4), (sx * 1.2, -2.2, 5.0), .1, n=18) for sx in (-1, 1)], 'steel', True); s.a = arrow3(); s.p = point((0, -4.5, 3), .8, 0, (1., .55, .22)); area((-9, -10, 8), (0, -3, 5), 5, 3800, (1., .80, .58)); area((10, 2, 10), (0, -3, 5), 5, 3500, (.45, .62, 1.))
    def frame(s, t, d):
        k = max(0, t - .22); z = 4.9 + 3 * k + 15 * k * k; s.a.location = (0, -3.4, z); stand(s.a, 0); tl = z - 3.5; s.p.location = (0, -5.2, max(1.5, tl - 2)); s.p.data.energy = 4200 * (k > 0); g = np.random.default_rng(9); q = min(1, 1.3 * k); I = [(V(0, -3.4, .8) + V(math.cos(a) * r_ * 9 * q, abs(math.sin(a)) * r_ * 9 * q - 1.5 * q, h * 2.0 * q), (.5 + 2.1 * q) * w, i) for i, (a, r_, h, w) in enumerate(zip(g.uniform(0, 6.3, 46), g.uniform(.1, 1, 46), g.uniform(0, 1, 46), g.uniform(.6, 1.2, 46)))]
        if k > 0: fr_ = min(65, int(k * 30)); b_ = PY + f'l{fr_:03d}'; s.dyn(card((0, -3.9, 17.2), 20, 35, b_ + '.png', b_ + 'e.jpg', 2.6)); s.dyn(trail([(0, -3.4, tl - 4.8 * w) for w in np.linspace(0, 1, 12)], .22, .55, 'fire', 18)); s.dyn(obj([tube([p, p - V(*dd) * .35], [.02, .002], 5, False) for p, dd in ((V(0, -3.4, max(1.2, tl - 1)) + dd * k * 7 * w, dd) for dd, w in zip(g.normal(size=(50, 3)) * V(1, 1, .5), g.uniform(.2, 1, 50)))], 'ember'))
        l, g_, f, r = path([(0, (-7.5, -12.5, 1.1), (0, -3.2, 5.0), 24, -9), (d * .45, (-5.5, -11.0, 1.4), (0, -3.4, 7.6), 24, 3), (d, (-3.2, -9.5, 3.2), (0, -3.4, 30), 21, 11)], t); cam(l, g_, f, r, .01 + .09 * (k > 0), t)
@shot
class f2(Set):
    """it climbs through the clouds until the sky turns black"""
    expo = .1; glow = .6
    def build(s): basics(); sky(1.2, **SPACE); s.w = S.world.node_tree; earth(6000, (0, 0, -6090), 33.2, 33, air=.005, cs=14, cov=.50); s.a = arrow3(); sun((-.75, .35, -.4), .85, (.72, .84, 1.)); area((-6, -7, 6), (0, 0, 0), 3, 1500, (1., .9, .8)); smokemat('cl', (.30, .34, .44), soft=1.2, sc=.10); area((-5, -6, 2), (0, 0, 0), 3, 500, (.6, .75, 1.)); g = np.random.default_rng(5); s.cl = [(V(g.uniform(-40, 40), g.uniform(4, 60), g.uniform(-26, 26)), g.uniform(4, 10), i) for i in range(34)]
    def frame(s, t, d):
        u = t / d; stand(s.a, 1.2 * t); fade = 1 - ss(u, .30, .55); n = s.w.nodes['Background'] if 'Background' in s.w.nodes else None
        if fade > .02: s.dyn(puffs([(c + V(0, 0, 60 - 260 * t), r, i) for c, r, i in s.cl if -70 < c[2] + 60 - 260 * t < 90], 'cl')); sets('cl', op=fade)
        for x in s.w.nodes:
            if x.type == 'BACKGROUND' and x.inputs[0].is_linked: x.inputs[1].default_value = 1 + 6 * fade
        s.dyn(trail([(0, 0, -3.5 - 7 * w) for w in np.linspace(0, 1, 12)], .24, .30 + 1.6 * u, 'fire' if u < .5 else 'plume', 20)); j = V(math.sin(7 * t), 0, 0) * .1; l, g_, f, r = path([(0, (-4.2, -6.0, -6.5), (0, 0, .8), 24, -15), (d * .5, (-5.2, -6.8, 1.0), (0, 0, .2), 28, 4), (d, (3.6, -6.2, 7.4), (-.1, .3, -.6), 27, 16)], t); cam(l, g_, f, r, .05 * fade + .012, t)
@shot
class f3(Set):
    """iron on iron, slow, over the blue line of the planet"""
    expo = .1; glow = .9
    def build(s): basics(); mat('gold', (.72, .42, .10), .42, .85, sc=5, bump=.3); emit('eye', (1., .18, .05), 3.); sky(1.3, **SPACE); earth(6000, (0, 0, -6110), 33.5, 31, air=.006, cs=14, cov=.50); s.k = killer(); s.k.scale = (1.7,) * 3; s.w = empty(); obj(lathe([(.0, -1.6), (.62, -1.6), (.62, -1.2), (.10, 1.55), (.0, 1.62)], 60), 'olive', True, parent=s.w); obj([rings([-1.3, -1.45], .62, .03, .02), fins(-1.45, .6, .4, .25, th=.05)], 'dark', parent=s.w); sun((-.8, .35, -.35), .9, (.72, .84, 1.)); area((-4, -6, 5), (0, 0, 0), 3, 900, (1., .9, .8)); area((-3, -5, 2), (0, 0, 0), 3, 320, (.6, .75, 1.)); smokemat('fball', (.55, .50, .48), (1., .50, .16), 16, sc=.8); s.p = point((0, -1, .4), .5, 0, (1., .7, .4)); g = np.random.default_rng(3); s.q = [(V(*g.normal(size=3)), g.uniform(.3, 1), g.uniform(0, 6, 3), g.uniform(.05, .26, 3)) for _ in range(70)]; s.fr = [obj([box((0, 0, 0), q[3])], 'olive' if i % 2 else 'steel', bev=.01) for i, q in enumerate(s.q)]
    def frame(s, t, d):
        t0 = .92; k = t - t0; sl = .22 if k < 0 else 1; a = min(0, k); x = -a * 9 if k < -.28 else (-a * 2.0) + (.28 * 7.0 if k < -.28 else 0); x = (-k) * (1.5 + 2.9 * ss(-k, .2, .6)) if k < 0 else 0; h = k >= 0; s.k.location = (-1.35 - x, 0, .0); s.k.rotation_euler = (0, .6 * t, -math.pi / 2); s.w.location = (1.6 + x * 1.5, 0, .05); s.w.rotation_euler = (.0, .7 * t, math.pi / 2)
        for o in list(s.k.children) + list(s.w.children): o.hide_render = h
        for o, (dr, v, a_, _) in zip(s.fr, s.q): dr = dr / np.linalg.norm(dr); o.hide_render = not h; o.location = dr * v * 7.5 * (1 - math.exp(-1.3 * max(0, k))) + V(1.2 * k, 0, 0); o.rotation_euler = tuple(a_ + 4 * t * v)
        if not h: s.dyn(trail([(-1.35 - x - 1.4 - 2.4 * w, 0, 0) for w in np.linspace(0, 1, 9)], .22, .8, 'plume', 16)); s.dyn(obj([cyl((-1.25 - x, .55 * math.sin(20 * t) * 0, .55), (-1.25 - x, 0, .55 + .5 * (math.sin(38 * t) > 0)), .05, .16, 14)], 'blue'))
        boom(s, (.1, 0, 0), k * .9, 1.45, 4, 3.5, sparks=110); s.p.data.energy = 5000 * math.exp(-3 * max(0, k)) * h; S.view_settings.exposure = BASE + s.expo + (3.2 * math.exp(-16 * k) if h else 0); l, g_, f, r = path([(0, (-8.6, -5.4, 1.9), (-.9, 0, .0), 25, -14), (t0, (-1.0, -5.0, .7), (.1, 0, .0), 30, 0), (d, (2.6, -8.2, 2.2), (0, 0, -.2), 27, 10)], t); cam(l, g_, f, r, .012 + .28 * math.exp(-4 * max(0, k)) * h, t)
@shot
class g1(Set):
    """what one shot costs: a wall of money next to the rocket"""
    expo = .25; glow = .35
    def build(s):
        field(s); (sky_photo('hdr_qwantani_dusk_2.hdr', .17, 2.2) if has('hdr_qwantani_dusk_2.hdr') else sky(.8, **DUSK)); mat('pad', (.20, .20, .21), .8, sc=.6); obj([cyl((0, 0, -.2), (0, 0, .15), 5.2, n=90)], 'pad', bev=.03); s.a = arrow3(); s.a.location = (-1.75, .6, 3.68); mat('bill', (.10, .30, .42), .8, c2=(.06, .2, .32), sc=30, bump=.3); mat('bill2', (.55, .62, .60), .85, sc=40, bump=.6); mat('band', (.72, .66, .50), .7); b = obj([box((0, 0, 0), (.30, .14, .085))], 'bill', bev=.006); e_ = obj([box((0, 0, 0), (.302, .142, .066))], 'bill2'); c = obj([box((0, 0, 0), (.045, .146, .090))], 'band'); [setattr(o, 'location', (0, 0, -50)) for o in (b, e_, c)]; s.N = []; g = np.random.default_rng(1)
        for z in range(44):
            for x in range(4):
                for y in range(4 if z < 43 else 2): p = V(.30 + .315 * x + g.uniform(-.008, .008), -.3 + .155 * y + g.uniform(-.006, .006), .20 + .0885 * z); r = (0, 0, g.uniform(-.05, .05)); s.N.append(([inst(o, tuple(p), r) for o in (b, e_, c)], p, (z + .25 * g.uniform(0, 1)) / 44))
        n = new('note'); uv = n('SeparateXYZ', {0: n('UVMap').outputs[0]}); f = n.m('MULTIPLY', n.m('LESS_THAN', n.m('ABSOLUTE', n.m('SUBTRACT', uv.outputs[0], .5)), .44), n.m('LESS_THAN', n.m('ABSOLUTE', n.m('SUBTRACT', uv.outputs[1], .5)), .38)); out(n, n('BsdfPrincipled', {'Base Color': n.mix(f, (.60, .66, .66), (.12, .36, .48)), 'Roughness': .8}).outputs[0]); s.g = [(g.uniform(-4.5, 4.5), g.uniform(-3, 3.5), g.uniform(0, 9), g.uniform(0, 6.3), g.uniform(2, 5)) for _ in range(120)]; area((-7, -9, 9), (0, 0, 3), 5, 4200, (1., .82, .60)); area((9, 0, 8), (0, 0, 3), 5, 3800, (.45, .62, 1.)); area((2, -10, 2), (0, 0, 3), 4, 700, (1, .9, .8))
    def frame(s, t, d):
        stand(s.a, .5 * t); up = (t - .25) / 1.55
        for L, p, q in s.N: u = outc((up * 1.05 - q) * 7); [(setattr(o, 'location', tuple(p + V(0, 0, 5 * (1 - u)))), setattr(o, 'hide_render', up * 1.05 < q)) for o in L]
        V_, F, U = [], [], []
        for i, (x, y, z, a, w) in enumerate(s.g): zz = (z - 2.4 * t) % 9; q = np.linspace(0, 1, 6); X, Y = np.meshgrid(q - .5, (0, 1)); c, s_ = math.cos(a + w * .4 * t), math.sin(a + w * .4 * t); bx_, by = X.ravel() * .36, (Y.ravel() - .5) * .17; bz = .05 * np.sin(6 * X.ravel() + w * 3 * t); ti = .7 * math.sin(w * 1.7 * t + a); k = len(V_); V_ += [(x + .25 * math.sin(w * t) + c * m - s_ * n_ * math.cos(ti), y + s_ * m + c * n_ * math.cos(ti), zz + o + n_ * math.sin(ti)) for m, n_, o in zip(bx_, by, bz)]; U += list(zip(X.ravel() + .5, Y.ravel())); F += [(k + j, k + j + 1, k + j + 7, k + j + 6) for j in range(5)]
        s.dyn(obj((np.array(V_), F), 'note', True, uv=np.array(U, float))); l, g_, f, r = path([(0, (1.9, -3.6, .7), (.5, 0, 1.0), 30, 9), (d * .58, (4.4, -7.4, 3.0), (-.3, 0, 3.2), 30, -3), (d, (-5.2, -8.8, 4.0), (-.4, 0, 3.5), 31, -7)], t); cam(l, g_, f, r, .01, t)
@shot
class h1(Set):
    """Iron Dome fires one after the other"""
    expo = .2; glow = .8
    def build(s): field(s); (sky_photo('hdr_qwantani_dusk_2.hdr', .17, 2.2) if has('hdr_qwantani_dusk_2.hdr') else sky(.8, **DUSK)); s.la = launcher(); s.la[0].rotation_euler = (0, 0, math.radians(-24)); smokemat('sm', (.66, .60, .55), sc=.5); s.T = [tamir() for _ in range(5)]; s.p = point((0, 0, 5), .5, 0, (1., .55, .22)); area((-7, -6, 7), (0, 0, 2.5), 4, 2300, (1., .80, .58)); area((9, 5, 6), (0, 0, 3), 4, 2400, (.45, .62, 1.)); C.view_layer.update(); s.M = s.la[1].matrix_world.copy(); s.up = np.array((s.M.to_3x3() @ Vector((0, 1, 0))).normalized()); s.ix = (13, 6, 18, 3, 10)
    def frame(s, t, d):
        E_ = 0; C.view_layer.update(); s.M = s.la[1].matrix_world.copy()
        for i, e in enumerate(s.T):
            k = t - .15 - .40 * i; c = np.array(s.M @ Vector(tuple(s.la[2][s.ix[i]]))); q = 30 * k * k + 9 * k if k > 0 else 0; cv = s.up + V(.10 * (i - 2) * .2, 0, -.012 * 0); p = c + cv * (q - 1.6); e.location = tuple(p); e.rotation_euler = trackq(cv); [setattr(o, 'hide_render', k <= 0) for o in e.children]; s.la[3][s.ix[i]].hide_render = k > 0
            if k > 0:
                s.dyn(trail([p - cv * (1.5 + 2.8 * w) for w in np.linspace(0, 1, 9)], .07, .22, 'fire', 14)); L = min(q, 26); L > 2.5 and blast(s, p - cv * 2.5, -cv, t, L - 1.5, 'sm', .12, .55 + .5 * min(1, k), 24, 7 * i); fb = min(NBL - 1, 18 + int(k * 26)); s.dyn(card(c - s.up * 2.6 + V(.3 * (i - 2), 0, .1), 4.0 + 3.0 * min(1, k), 3.6 + 2.6 * min(1, k), PY + f'b1/b{fb:03d}.png', PY + f'b1/b{max(6, fb - 12):03d}e.jpg', 5. * math.exp(-4 * k), op=.85, flip=bool(i % 2))); E_ += math.exp(-5 * k) * 2200; s.p.location = tuple(c + s.up * min(q, 5))
        s.p.data.energy = E_; l, g_, f, r = path([(0, (-7.0, -7.0, .8), (0, 1.0, 3.2), 25, -10), (d * .5, (-2.4, -8.6, 1.1), (.2, 1.6, 5.6), 22, 3), (d, (4.6, -6.6, 2.2), (.6, 2.6, 8.5), 21, 9)], t); cam(l, g_, f, r, .01 + .05 * (t > .15), t)
@shot
class h2(Set):
    """a falling piece is caught above the roofs"""
    glow = .85; expo = .1
    def build(s): basics(); sky(.9, hor=(.28, .13, .09)); s.c = City(8, hole=20, seed=9); s.t = tamir(); s.t.scale = (1.6,) * 3; mat('scorch', (.09, .08, .07), .8, c2=(.25, .1, .04), sc=1.5, bump=.8, dist=.06); s.f = empty(); a = np.linspace(-.9, .9, 14); R9 = 1.5; v = [(R9 * math.sin(q) * r_, y + .25 * math.sin(7 * q + y), R9 * math.cos(q) * r_ - 1.2) for y in np.linspace(-1.5, 1.5, 7) for q in a for r_ in (1, .94)]; n = 14; idx = lambda j, i, k: (j * n + i) * 2 + k; F = [f for j in range(6) for i in range(n - 1) for f in ((idx(j, i, 0), idx(j, i + 1, 0), idx(j + 1, i + 1, 0), idx(j + 1, i, 0)), (idx(j, i, 1), idx(j + 1, i, 1), idx(j + 1, i + 1, 1), idx(j, i + 1, 1)))] + [(idx(0, i, 0), idx(0, i, 1), idx(0, i + 1, 1), idx(0, i + 1, 0)) for i in range(n - 1)] + [(idx(6, i, 0), idx(6, i + 1, 0), idx(6, i + 1, 1), idx(6, i, 1)) for i in range(n - 1)] + [(idx(j, 0, 0), idx(j + 1, 0, 0), idx(j + 1, 0, 1), idx(j, 0, 1)) for j in range(6)] + [(idx(j, n - 1, 0), idx(j, n - 1, 1), idx(j + 1, n - 1, 1), idx(j + 1, n - 1, 0)) for j in range(6)]; obj((np.array(v), F), 'scorch', parent=s.f); obj([tube([(.3 * i - .6, -1.4, .2), (.3 * i - .6 + .2, 0, .15), (.3 * i - .5, 1.3, .22)], .05, 10) for i in range(5)], 'steel', True, parent=s.f); smokemat('fball', (.5, .42, .38), (1., .34, .06), 14, sc=.3); smokemat('sm', (.5, .46, .44), sc=.3); s.p = point((0, 0, 90), 2, 0, (1., .6, .3)); area((-12, -14, 104), (0, 0, 92), 8, 9000, (.6, .72, 1.)); area((10, -10, 84), (0, 0, 92), 6, 5000, (1., .55, .28))
    def frame(s, t, d):
        t0 = .95; k = t - t0; c = V(0, 0, 92); h = k >= 0; v = max(0, -k); p = c + V(3.5, 5, 17) * v * .75; s.f.location = tuple(p); s.f.rotation_euler = (3 * t, 2 * t, 4 * t); q = V(-.45, -.18, 1); q /= np.linalg.norm(q); m = c + V(-1.3, 0, -1.9) - q * 20 * v; s.t.location = tuple(m); s.t.rotation_euler = trackq(q)
        for o in list(s.f.children) + list(s.t.children): o.hide_render = h
        if not h: s.dyn(trail([p + V(3.5, 5, 17) * .28 * w for w in np.linspace(0, 1, 9)], .9, .3, 'streak', 12)); s.dyn(trail([m - q * (2.4 + 5 * w) for w in np.linspace(0, 1, 9)], .12, .4, 'fire', 14)); blast(s, m - q * 7, -q, t, 34, 'sm', .3, 1.1, 22)
        boom(s, c, k, 6.2, 3, 3.5, sparks=100); s.p.location = tuple(c); s.p.data.energy = 60000 * math.exp(-2.6 * max(0, k)) * h; S.view_settings.exposure = BASE + s.expo + (2. * math.exp(-15 * k) if h else 0); l, g_, f, r = path([(0, (-9, -19, 104), (1, 2, 95), 26, -12), (t0, (-6, -19, 88), (.3, 0, 92), 28, 0), (d, (-3, -42, 98), (0, 0, 88), 26, 9)], t); cam(l, g_, f, r, .03 + .5 * math.exp(-5 * max(0, k)) * h, t)
class Las(Set):
    expo = .3; glow = .8
    def lz(s): field(s); sky_photo('hdr_qwantani_dusk_2.hdr', .11, 2.2) if has('hdr_qwantani_dusk_2.hdr') else sky(1.); n = new('lens'); lw = n('LayerWeight', {'Blend': .4}).outputs['Facing']; e = n.m('ADD', .15, n.m('MULTIPLY', n.m('POWER', n.m('SUBTRACT', 1., lw), 3.), 1.)); q = e.node; q.name = 'G'; out(n, n('BsdfPrincipled', {'Base Color': (.02, .05, .09), 'Roughness': .06, 'Specular IOR Level': .9, 'Emission Color': (.20, .75, 1.), 'Emission Strength': n.m('MULTIPLY', e, .6)}).outputs[0]); emit('eye', (1., .18, .05), 3.); s.L_, s.T, s.B = laser(); area((-7, -6, 7), (0, 0, 3), 4, 2300, (1., .80, .58)); area((9, 4, 7), (0, 0, 3), 4, 2600, (.40, .60, 1.)); s.pl = point((0, 2.2, 5.4), .25, 0, (.25, .75, 1.)); area((4.5, 8.5, 8), (0, 1.2, 4.8), 2.5, 1500, (.80, .90, 1.)); glowtail('beamh', (.25, .78, 1.), (.10, .45, 1.), 3.2); emit('beam', (.35, .80, 1.), 14)
    def beam(s, a, b, k=1., w=1.): a, b = V(*a), V(*b); j = 1 + .12 * math.sin(90 * NOW[0]); s.dyn(obj(tube([a, b], .045 * w * j, 10, False), 'beam')); P = [a + (b - a) * q for q in np.linspace(0, .9, 12)]; s.dyn(trail(P, .17 * w * j, .17 * w * j, 'beamh', 16))
NOW = [0.]
@shot
class i1(Las):
    """the laser wakes up and shoots a beam into the sky"""
    def build(s): s.lz(); s.L_.rotation_euler = (0, 0, math.radians(26))
    def frame(s, t, d):
        NOW[0] = t; u = ss(t, .15, .95); s.T.rotation_euler = (0, 0, math.radians(-120 + 100 * u)); s.B.rotation_euler = (math.radians(-10 + 48 * u), 0, 0); C.view_layer.update(); M_ = s.B.matrix_world; a = np.array(M_ @ Vector((0, .56, 0))); q = np.array((M_.to_3x3() @ Vector((0, 1, 0))).normalized()); on = t > 1.72; s.pl.location = tuple(a + q * .5); s.pl.data.energy = 700 * on + 40; on and s.beam(a, a + q * 400); l, g_, f, r = path([(0, (-9, -6.5, 1.2), (0, .5, 2.8), 29, -12), (d * .45, (-4.6, -5.6, 4.4), (0, 1.0, 4.5), 32, 2), (d, (4.2, -6.2, 2.7), (.6, 2.0, 5.6), 24, 9)], t); cam(l, g_, f, r, .008 + .03 * math.exp(-4 * max(0, t - 1.72)) * on, t)
@shot
class i2(Las):
    """close: the big eye turns, looks at us, fires again and again; then a soldier's gate: delivered"""
    def build(s): s.lz(); emit('grid', (.2, .75, 1.), 2.4)
    def frame(s, t, d):
        NOW[0] = t; c2 = 1.78; a_ = math.radians(70 - 110 * ss(t, 0, 1.3)) if t < c2 else math.radians(-150 + 130 * ss(t, c2, c2 + 1.)); s.T.rotation_euler = (0, 0, a_); s.B.rotation_euler = (math.radians(6 + 10 * math.sin(2 * t)) if t < c2 else math.radians(12 + 34 * ss(t, c2 + .3, c2 + 1.2)), 0, 0); C.view_layer.update(); M_ = s.B.matrix_world; a = np.array(M_ @ Vector((0, .56, 0))); q = np.array((M_.to_3x3() @ Vector((0, 1, 0))).normalized()); k = (t - c2 - 1.1) % .52 if t > c2 + 1.1 else 9; on = k < .34; s.pl.location = tuple(a + q * .5); s.pl.data.energy = 600 * on + 60; on and s.beam(a, a + q * 400)
        if t < c2: w = (1.4 * t) % 1; p = np.linspace(0, 2 * np.pi, 50); u_, v_, _ = frame_of(q); [s.dyn(obj(tube(a + q * (.3 + 2.4 * ((w + z) % 1)) + (.42 + .5 * ((w + z) % 1)) * (np.cos(p)[:, None] * u_ + np.sin(p)[:, None] * v_), .010, 6, False), 'grid')) for z in (0, .33, .66)]
        if t < c2: l, g_, f, r = path([(0, (2.6, 4.2, 5.4), (0, 1.3, 4.8), 34, 10), (c2, (.9, 4.6, 4.5), (0, 1.3, 4.82), 38, -4)], t)
        else: l, g_, f, r = path([(c2, (7.0, -6.5, 1.2), (0, .6, 3.2), 28, 10), (c2 + 1.1, (4.4, -4.0, 3.4), (.1, 1.2, 4.7), 32, 0), (d, (-3.6, -3.6, 4.4), (.1, 1.9, 5.6), 27, -8)], t)
        cam(l, g_, f, r, .008 + .02 * on, t)
@shot
class i3(Las):
    """the wing glows, breaks, the drone falls"""
    expo = .2; glow = .8
    def build(s):
        basics(); mat('dwhite', (.56, .57, .56), .5, c2=(.35, .35, .33), sc=2); emit('beam', (.35, .80, 1.), 14); glowtail('beamh', (.25, .78, 1.), (.10, .45, 1.), 3.2); mat('lens0', (.01, .02, .03), .1, spec=.8); n = new('wingburn'); t = n('TexCoord').outputs['Object']; r = n('VectorMath', operation='DISTANCE'); n.put(r.inputs[0], t); r.inputs[1].default_value = (.78, -.42, .03); k = n('Value'); k.name = 'K'; ds = n.m('ADD', r.outputs['Value'], n.m('MULTIPLY', n.m('SUBTRACT', n.noise(t, 9., 5), .5), .22)); hot = n.m('SUBTRACT', 1., n.step(ds, n.m('MULTIPLY', k.outputs[0], .25), n.m('ADD', .02, n.m('MULTIPLY', k.outputs[0], .55)))); ch = n.m('SUBTRACT', 1., n.step(ds, n.m('MULTIPLY', k.outputs[0], .5), n.m('ADD', .05, n.m('MULTIPLY', k.outputs[0], .85)))); out(n, n('BsdfPrincipled', {'Base Color': n.mix(ch, (.56, .57, .56), (.015, .012, .01)), 'Roughness': .6, 'Emission Color': n.mix(n.m('POWER', hot, 2.), (1., .12, .01), (1., .72, .35)), 'Emission Strength': n.m('MULTIPLY', hot, 6.)}).outputs[0]); sky(1., hor=(.30, .14, .10)); s.c = City(7, hole=16, seed=12); s.D = drone(); smokemat('sm', (.16, .15, .15), sc=1.2); area((-6, -7, 86), (0, 0, 80), 4, 1500, (.6, .74, 1.)); area((7, -3, 77), (0, 0, 80), 3, 1100, (1., .58, .30)); s.pl = point((.8, -.4, 80.3), .1, 0, (1., .5, .2)); g = np.random.default_rng(3); s.sp = [(V(*g.normal(size=3)), g.uniform(0, 1), g.uniform(.5, 1)) for _ in range(70)]
    def frame(s, t, d):
        NOW[0] = t; e, wl, wr, p = s.D; t0, t1 = .30, 1.28; k = max(0, t - t1); p.rotation_euler = (0, 55 * t, 0); c = V(0, 0, 80 - 7.5 * k * k); e.location = tuple(c); e.rotation_euler = (math.radians(-4 - 34 * k), math.radians(7 * math.sin(3 * t) + 190 * k * k), math.radians(64)); wr.location = (1.3 * k, -2.0 * k, 1.6 * k); wr.rotation_euler = (5 * k, -4 * k, 2 * k); q = min(1, max(0, (t - t0) / .95)); M['wingburn'].node_tree.nodes['K'].outputs[0].default_value = .85 * q; C.view_layer.update(); h = np.array(wr.matrix_world @ Vector((.78, -.42, 0))); on = t0 < t < t1 + .15; s.pl.location = tuple(h + V(0, 0, .25)); s.pl.data.energy = 260 * q * (.7 + .3 * math.sin(70 * t))
        if on: o_ = V(38, -60, 5); s.beam(o_, h + (o_ - h) * .0, w=.55)
        if t > t0: s.dyn(obj([tube([a_, a_ - V(*v) * .07], [.010, .001], 5, False) for a_, v in ((h + (v_ * .6 + V(0, 0, .8)) * 1.6 * w * ((t * 2.2 + f_) % 1) - V(0, 0, 1.6 * ((t * 2.2 + f_) % 1) ** 2), v_) for v_, f_, w in s.sp)], 'ember')); column(s, h + V(-.8, 1.4, 3.6) * (.4 + .6 * q), h, 1.9, .95, dark=.34)
        l, g_, f, r = path([(0, (-4.2, -4.8, 82.2), (0, 0, 79.9), 30, -12), (t1, (2.2, -3.6, 81.2), (.4, 0, 80), 30, 2), (d, (2.0, -6.4, 82.2), (.2, 0, 78.0), 28, 12)], t); cam(l, g_, f, r, .01 + .05 * math.exp(-5 * k) * (k > 0), t)
@shot
class j1(Set):
    """from space straight down to your roof"""
    glow = .7
    def build(s): basics(); sky(1., hor=(.22, .11, .10)); s.c = City(13, hole=14, seed=4); winmat('wh', (.50, .46, .38), .7); s.h = block(18, 14, 18.3, 'wh', 3); smokemat('cl', (.30, .32, .42), soft=1.2, sc=.02); g = np.random.default_rng(2); s.cl = [(V(g.uniform(-260, 260), g.uniform(-260, 260), g.uniform(520, 900)), g.uniform(40, 90), i) for i in range(26)]; sun((.2, .3, -1), .35, (.6, .7, 1.))
    def frame(s, t, d): u = t / d; k = inc(u) * .35 + .65 * ss(u); streaks(s, t, 2, 14, (150, 420), 150, 300); h = 430 * (1 - k) ** 1.9 + 7.8; y = -7.6 - 90 * (1 - k) ** 1.6 * 1.0 - 13 * (1 - ss(u, .55, 1)); w = ss(u, .45, .95); cam((1.85, y, h), lerp((0, 10, 0), (1.85, 0, 7.8), w), 22 + 6 * u, 70 * (1 - ss(u, 0, .9)), .02, t)
@shot
class j2(Set):
    """the heavy door of the safe room closes"""
    expo = .25; glow = .45
    def build(s):
        basics(); sky(.5); mat('wallp', (.55, .48, .38), .85, sc=.8); mat('floor_', (.38, .33, .27), .45, c2=(.28, .24, .19), sc=1.5, bump=.1); mat('door_', (.62, .62, .58), .5, c2=(.48, .47, .43), sc=1.5, dirt=.4); emit('warm', (1., .72, .42), 5); W, H_ = .86, 2.02; obj([box((-1.74, 0, 1.4), (2.44, .34, 2.9)), box((1.74, 0, 1.4), (2.44, .34, 2.9)), box((0, 0, 2.48), (1.04, .34, .74))], 'wallp'); obj([box((0, -2, -.05), (5.6, 8, .1))], 'floor_'); obj([box((sx * 2.3, -2, 1.4), (.1, 5, 2.9)) for sx in (-1, 1)] + [box((0, -2, 2.9), (5, 5, .1)), box((0, 3.3, 1.4), (5, .1, 2.9))], 'wallp'); obj([box((sx * .49, -.10, 1.02), (.10, .22, 2.1)) for sx in (-1, 1)] + [box((0, -.10, 2.08), (1.08, .22, .10))], 'steel', bev=.01); obj([box((0, 3.1, .45), (1.8, .5, .45)), box((0, 3.25, .9), (1.8, .18, .6))], 'dkb' if 'dkb' in M else mat('dkb', (.06, .12, .20), .9, sc=8).name, bev=.06); obj([at(ball(24, 16), (0, 2.2, 2.55), .13)], 'warm', True); s.in_ = point((0, 1.8, 2.2), .15, 110, (1., .72, .42)); s.h = empty((-W / 2, -.16, 0)); obj([box((W / 2, 0, 1.02), (W + .06, .09, H_))], 'door_', bev=.02, parent=s.h); obj([box((W / 2, -.05, 1.02 + z), (W - .14, .03, .05)) for z in (-.78, -.0, .78)] + [box((.10, -.052, 1.02), (.05, .034, 1.50)), box((W - .10, -.052, 1.02), (.05, .034, 1.50))], 'door_', bev=.01, parent=s.h); obj([cyl((0, -.03, z), (0, -.03, z + .16), .035, n=18) for z in (.3, .95, 1.6)], 'steel', True, parent=s.h).location = (-.035, -.02, 0); s.w = empty((W - .17, -.07, 1.02), s.h); obj([box((.0, -.05, -.13), (.05, .035, .34)), cyl((0, .02, 0), (0, -.07, 0), .045, n=24)], 'steel', bev=.008, parent=s.w); s.fl = area((2.0, -4.5, 2.6), (0, 0, 1.1), 1.2, 160, (1., .55, .28)); s.cold = area((-2, -4, 2.3), (0, 0, 1.2), 1., 420, (.5, .68, 1.))
    def frame(s, t, d):
        t0 = .72; u = inc(t / t0) if t < t0 else 1; s.h.rotation_euler = (0, 0, -math.radians(88 * (1 - u))); k = t - t0; s.w.rotation_euler = (0, math.radians(90 * ss(k, .12, .38)), 0); s.fl.data.energy = 190 + 420 * (.5 + .5 * math.sin(33 * t)) * math.exp(-1.5 * t); g = np.random.default_rng(3)
        if 0 < k < 1: s.dyn(obj([at(ball(5, 4), (sg * .5 + g.normal() * .05, -.25 - g.uniform(0, .6) * k, g.uniform(.2, 2.1) - .5 * k * k), .004) for sg in (-1, 1) for _ in range(60)], 'white'))
        l, g_, f, r = path([(0, (.5, -5.2, 1.7), (0, .6, 1.25), 28, 12), (t0, (.25, -2.9, 1.35), (0, 0, 1.15), 28, 0), (d, (.12, -2.35, 1.25), (.05, 0, 1.1), 30, -2)], t); cam(l, g_, f, r, .004 + .07 * math.exp(-7 * max(0, k)) * (k > 0), t)
if __name__ == '__main__': main(SHOTS)
