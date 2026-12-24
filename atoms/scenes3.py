# the shots that turn 13 scenes into a film with a new picture every 2-4 seconds. d = seconds from the start of the shot
from film import *; import film as F, scenes2 as Z
class Flee(Z.Warm):
    """the needle lunges at one hot atom, twice, and twice it darts away"""
    def build(s): super().build(); s.pr = s.xe([(0, 0, 0)], 'prey', glow=[1.0]); s.mv.append(s.pr); s.run = s.run[:6]
    def pose(s, d):
        super().pose(d); jit = V((math.sin(61 * d), math.cos(53 * d), .5 * abs(math.sin(47 * d)))) * .32
        a, b, c = V((1, 1, XZ)), V((9, 5, XZ)), V((-7, 13, XZ)); p = a.lerp(b, ease((d - .42) / .20)).lerp(c, ease((d - 1.22) / .24)); hop = 2.2 * math.sin(math.pi * min(1, max(0, (d - .42) / .20))) + 2.6 * math.sin(math.pi * min(1, max(0, (d - 1.22) / .24))); s.pr.location = p + jit + V((0, 0, hop))
        q = a.lerp(b, ease((d - .68) / .34)).lerp(c, ease((d - 1.55) / .4)); z = keys([(-.1, (9.0,)), (.42, (.6,)), (.75, (6.0,)), (1.18, (.7,)), (1.6, (6.5,)), (2.2, (3.5,))], d)[0]; s.tp.location = q + V((.3 * math.sin(47 * d), .3 * math.cos(41 * d), XR + 1 + z - .4))
        s.cam([(0, (9, -24, 5.5, 3, 3, 4.6, 34)), (1.0, (12, -21, 6.5, 5, 5, 4.4, 34)), (2.2, (4, -20, 7.5, -2, 9, 4.0, 34))], d, .30, s.pr.location, .10)
class Calm(Shot):
    """cold: the shaking dies away and the crystal goes still and blue"""
    haze = (.008, .026, .044); key = ((-56, 40, 34), 12, 26000, (.62, .82, 1)); rim = ((52, 44, 22), 14, 46000, (.24, .58, 1)); fill = ((0, -50, 60), 40, 4000, (.8, .95, 1)); st = .36; near, far = 38, 135
    def build(s): r = np.random.default_rng(8); s.at = np.array([(-7, 3, XZ), (1, 1, XZ), (9, 7, XZ), (-3, 13, XZ), (13, 19, XZ), (-15, 17, XZ), (5, 25, XZ)]); s.floor(s.at, .85, holes=8); s.ph, s.fr = r.uniform(0, 6.28, (len(s.P), 3)), r.uniform(38, 60, (len(s.P), 3)); s.p2, s.f2 = r.uniform(0, 6.28, (7, 3)), r.uniform(30, 48, (7, 3)); s.xo = s.xe(s.at, 'xc', glow=np.full(7, .9)); s.needle()
    def amp(s, d): return math.exp(-3.4 * max(0, d + .1)) + .012
    def pose(s, d): s.tp.location = V((1 + .5 * ss(2.2, 4.4, d), 1, XZ + XR + 1 + 8.0 - 4.2 * ss(.5, 2.1, d) - 1.6 * ss(2.4, 4.3, d))); s.cam([(0, (-19, -27, 11, 0, 5, 5.4, 32)), (2.2, (-9, -26, 7.5, 0, 4, 5.4, 35)), (4.4, (5, -24, 6.0, .5, 3, 5.6, 37))], d, .30, (1, 1, XZ), .035)
    def extra(s, d): k = s.amp(d); A.setpts(s.fl, s.P + np.sin(s.fr * d + s.ph) * .26 * k, wv=A.waves(s.P, s.at, amp=.9 * (1 - k)) * s.top); A.setpts(s.xo, s.at + np.sin(s.f2 * d + s.p2) * [.9 * k, .9 * k, .3 * k])
class Air(Shot):
    """air molecules rain on the crystal, stick, pile up and bury the loose atoms"""
    near, far = 38, 135; T1 = 3.3; back = False
    def build(s):
        r = np.random.default_rng(15); s.at = np.array([(-5, 1, XZ), (3, 3, XZ), (-1, 11, XZ), (11, 9, XZ), (-13, 13, XZ)]); s.floor(s.at, .5, holes=8); s.xo = s.xe(s.at, 'xb', glow=np.full(5, 1.0)); n = 620; S = []
        while len(S) < n:
            x, y = r.uniform(-34, 34), r.uniform(-13, 62); i = len(S); lay = 0 if i < 240 else 1 if i < 450 else 2; z = 1.75 + lay * 1.95
            if lay == 0 and np.min(np.hypot(s.at[:, 0] - x, s.at[:, 1] - y)) < 2.7: continue
            if sum(1 for q in S if q[3] == lay and (q[0] - x) ** 2 + (q[1] - y) ** 2 < 5.6): lay_ok = r.random() < .04
            else: lay_ok = True
            if lay_ok: S.append((x, y, z, lay))
        S = np.array(S); s.S = S[:, :3]; o = np.argsort(S[:, 3] * .9 + r.uniform(0, 1.3, n)); s.ti = np.empty(n); s.ti[o] = np.linspace(-.35, s.T1, n) ; a, e = r.uniform(0, 6.28, n), r.uniform(-.35, .35, n); s.ax = np.stack([np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e)], -1) * .62; s.sd = np.stack([r.normal(0, 5, n), r.normal(0, 5, n), r.uniform(24, 34, n)], -1); s.sw = r.uniform(4, 9, (n, 3)); s.r = r.uniform(0, 1, (n, 3))
        s.gm = A.cloud('n2', np.zeros((2 * n, 3)), {}, 1.12, A.atom_mat('n2m', (.12, .24, .42), (.36, .52, .70), rough=.42, metal=.15, near=s.near, far=s.far, rim=(.35, .65, 1), rimk=.30), 3); s.needle(h=40); s.n = n
    def mol(s, d):
        q = np.clip((s.ti - d) / .55, 0, 3.0)[:, None]; P = s.S + s.sd * q + np.sin(s.sw * d + s.r * 9) * np.minimum(q, 1) * 1.2; hit = np.clip(d - s.ti, 0, None)[:, None]; return P + np.array([0, 0, 1.0]) * .5 * np.exp(-9 * hit) * np.abs(np.sin(20 * hit)) * (hit > 0), q
    def turn(s, d, q): c, w = np.cos(5 * q[:, 0] + 0), np.sin(5 * q[:, 0]); x = s.ax; return np.stack([x[:, 0] * c - x[:, 1] * w, x[:, 0] * w + x[:, 1] * c, x[:, 2] + .3 * np.minimum(q[:, 0], 1)], -1)
    def pose(s, d): s.tp.location = V((1, 3, 13 + .2 * math.sin(3 * d))); s.cam([(0, (-15, -30, 13, 0, 4, 5.0, 33)), (3.9, (12, -28, 10.5, 0, 5, 4.2, 34))], d, .30, (0, 4, 3))
    def extra(s, d): P, q = s.mol(d); a = s.turn(d, q); A.setpts(s.gm, np.vstack([P - a, P + a])); A.setpts(s.xo, s.at, glow=np.full(5, 1.0 - .55 * ss(1.2, 3.2, d)))
class Pump(Air):
    """the pump pulls: the molecules let go and stream away, and the clean crystal comes back"""
    def pose(s, d): s.tp.location = V((1, 3, 13)); s.cam([(0, (13, -27, 10.5, 0, 5, 4.4, 34)), (2.5, (3, -30, 9.0, 1, 5, 4.6, 34))], d, .30, (0, 4, 3))
    def extra(s, d):
        r = s.r; t0 = .08 + 1.25 * np.clip((34 - s.S[:, 0]) / 68, 0, 1) + .22 * r[:, 0] - .16 * (s.S[:, 2] > 3); q = np.clip(d - t0, 0, None)[:, None]; P = s.S + np.stack([26 * q[:, 0] + 70 * q[:, 0] ** 2, (r[:, 1] - .5) * 12 * q[:, 0], 9 * q[:, 0] + 20 * q[:, 0] ** 2 * (.3 + r[:, 2])], -1) + np.sin(s.sw * 2 * d) * .10; a = s.turn(d, q); left = r[:, 1] > .985; P[left] = s.S[left]; P[left, 2] = 1.75
        A.setpts(s.gm, np.vstack([P - a, P + a])); A.setpts(s.xo, s.at, glow=np.full(5, .45 + .6 * ss(.4, 1.6, d)))
class Seal(Z.Chamber):
    """the thick window flange flies in, seats on the port and its bolts run home one after another"""
    def build(s):
        super().build(); AX = V((0, -1, .06)).normalized(); s.ax = AX; c = V((0, -5, 0)); s.fly = []; s.bl = []
        for o in [q for q in L.S.collection.objects if q.type == 'MESH']:
            p = o.matrix_world.translation - c; al = p.dot(AX); rd = (p - AX * al).length; n = o.name.split('.')[0]
            if n in ('fl', 'ring') and rd < .3 and o.dimensions.length > 17 and al < 1 and abs(p.x) < .1 and abs(p.z) < 1.5: s.cand = getattr(s, 'cand', []) + [o]
            elif n == 'cyl' and 5.4 < rd < 6.8 and 10.5 < al < 14 and max(o.dimensions) < 2: s.bl.append(o)
            elif n == 'cyl' and rd < .3 and 9.5 < al < 13 and max(o.dimensions) > 7: s.fly.append(o)
        cand = [o for o in s.cand if o.name.split('.')[0] == 'ring']; fl = [o for o in s.cand if o.name.split('.')[0] == 'fl']; vz = lambda o: sum(((o.matrix_world @ v.co) - c).dot(AX) for v in o.data.vertices) / len(o.data.vertices); fl.sort(key=vz); s.fly += cand + fl[1:]; s.B = {o: o.matrix_world.copy() for o in s.fly + s.bl}; s.bl.sort(key=lambda o: math.atan2(s.B[o].translation.z, s.B[o].translation.x)); s.mv += s.fly + s.bl
    def pose(s, d):
        k = 30 * (1 - ease((d + .25) / 1.25)) ** 1.0; tl = .20 * (1 - ease((d + .1) / 1.1))
        for o in s.fly: o.matrix_world = M.Translation(s.ax * k + V((3 * tl * 4, 0, 2 * tl * 4))) @ s.B[o]
        for i, o in enumerate(s.bl): q = ease((d - .75 - .055 * (i // 2)) / .42); m = M.Translation(s.ax * (9 * (1 - q))) @ s.B[o] @ M.Rotation(-14 * (1 - q), 4, 'Z'); o.matrix_world = m
        s.cam([(0, (-30, -58, 20, 0, -8, 1.0, 34)), (2.3, (-15, -47, 10, 0, -8, .3, 38))], d, .14, (0, -16, 0), .06)
class Window(Z.Chamber):
    """up to the glass: a spark of light, a needle moving inside, and nothing else to see"""
    def build(s): super().build(); s.ne = min((o for o in L.S.collection.objects if o.type == 'MESH' and abs(o.location.y + 12.6) < .01 and o.location.z > 3), key=lambda o: o.dimensions.x); s.n0 = s.ne.matrix_world.copy(); s.mv.append(s.ne)
    def pose(s, d): s.ne.matrix_world = M.Translation((.5 * math.sin(2.1 * d), 0, .9 - .75 * ease(d / 1.2))) @ s.n0; s.lt.energy = 1500 * (.7 + .3 * math.sin(9 * d) * math.sin(5.3 * d)); s.cam([(0, (6, -50, 7, 0, -10, .2, 40)), (1.8, (1.5, -34, 2.2, 0, -10, .1, 46))], d, .10, (0, -12.6, 0), .05)
def halo(name, col, st):
    """soft glow round a hot line: adds light, strongest through the middle, nothing at the edge"""
    m, n = L.new(name); fc = n('ShaderNodeLayerWeight', i={'Blend': .5}).outputs['Facing']; e = n('ShaderNodeEmission', i={'Color': col, 'Strength': n.m('MULTIPLY', n.m('POWER', n.m('SUBTRACT', 1.0, fc), 3.0), st)}); t = n('ShaderNodeBsdfTransparent'); a = n('ShaderNodeAddShader'); n.l.new(t.outputs[0], a.inputs[0]); n.l.new(e.outputs[0], a.inputs[1]); n.l.new(a.outputs[0], n('ShaderNodeOutputMaterial').inputs[0]); return m
class Light(Shot):
    """a light wave is thousands of times wider than an atom: it rolls over the crystal and never notices it"""
    near, far = 52, 170; st = .22; key = ((-46, 44, 40), 14, 22000, (1, .66, .34))
    def build(s):
        s.at = np.array([(1, 1, XZ), (-13, 9, XZ), (15, 13, XZ)]); s.floor(s.at, .5, nx=62, ny0=-34, ny1=110, holes=8); s.xo = s.xe(s.at, 'xl', glow=np.full(3, 1.0)); m, n = L.new('wave'); v = n.attr('v'); q = n.attr('w'); tri = n.m('ABSOLUTE', n.m('SUBTRACT', n.m('FRACT', n.m('MULTIPLY', v, 11.0)), .5)); line = n.m('POWER', n.m('SUBTRACT', 1.0, n.m('MULTIPLY', tri, 2.0)), 5.0); edge = n.m('MULTIPLY', n.ramp(v, .0, .22), n.ramp(v, 1.0, .78)); st_ = n.m('MULTIPLY', edge, n.m('ADD', n.m('MULTIPLY', line, .85), n.m('ADD', .07, n.m('MULTIPLY', n.m('POWER', q, 4.0), .22)))); e = n('ShaderNodeEmission', i={'Color': n.mix(q, (1.0, .26, .02), (1.0, .58, .14)), 'Strength': n.m('MULTIPLY', st_, 1.5)}); t = n('ShaderNodeBsdfTransparent'); mx = n('ShaderNodeAddShader'); n.l.new(t.outputs[0], mx.inputs[0]); n.l.new(e.outputs[0], mx.inputs[1]); n.l.new(mx.outputs[0], n('ShaderNodeOutputMaterial').inputs[0]); s.wm = m; s.ln = []; s.gl = L.area((0, 6, 20), (0, 6, 0), 26, 3000, (1, .72, .25), 14)
    LAM = 62
    def h(s, x, d): return 15.5 + 9.5 * math.cos(2 * math.pi * (x / s.LAM - .62 * d) + .4)
    def pose(s, d): s.cam([(0, (-12, -58, 17, 0, 2, 9.5, 31)), (2.0, (8, -56, 13, 0, 2, 9.5, 31))], d, .32, (1, 1, XZ))
    def extra(s, d):
        for o in s.ln: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        X = np.linspace(-58, 58, 181); Y = np.linspace(-9, 30, 67); hh = np.array([[s.h(x + y * .25, d) for x in X] for y in Y]); xx, yy = np.meshgrid(X, Y); P = np.stack([xx, yy, hh], -1).reshape(-1, 3); o = L.mesh('wv', P, L.grid_faces(67, 181, False), s.wm, {'v': np.repeat(np.linspace(0, 1, 67), 181), 'w': ((hh - 6) / 19).ravel()}); o.visible_shadow = False; s.ln = [o]; s.gl.location.x = (((.62 * d - .06) * s.LAM) + s.LAM / 2) % s.LAM - s.LAM / 2; s.gl.location.z = 22
class Current(Lift):
    """a weak current: charges run down the needle and hop across the gap into the atom"""
    def build(s):
        super().build(); r = np.random.default_rng(3); T, K = s.T, s.K; out = np.hypot(T[:, 0], T[:, 1]); s.paths = []
        for i in range(26):
            a = r.uniform(0, 6.28); P = []
            for k in range(int(K.max()), -1, -1):
                l = T[K == k]; sc = (l[:, 0] * math.cos(a) + l[:, 1] * math.sin(a)) + r.normal(0, .3, len(l)); q = l[int(np.argmax(sc))]; n_ = np.array([math.cos(a), math.sin(a), .1]) * 1.12 * min(1, k / 2); P.append(q + n_)
            s.paths.append(np.array(P))
        s.nb = 26 * 5; s.off = r.uniform(0, 1, s.nb); s.el = A.cloud('el', np.zeros((s.nb, 3)), dict(sc=r.uniform(.17, .27, s.nb)), 1.0, L.simple('elec', (.06, .55, 1.0), .4, es=1.25), 2); s.sp = L.simple('spark', (.30, .78, 1.0), .5, es=7.0); s.hl = halo('halo', (.04, .42, 1.0), .55); s.ln = []; s.lt = L.area((0, 0, 0), (0, 0, -1), 1.4, 130, (.35, .8, 1))
    def apex(s, d): return V((s.x0.x, s.x0.y, s.x0.z + XR + 1 + 1.55 - .55 * ss(0, 1.2, d) + .05 * math.sin(4 * d)))
    def pose(s, d): p = s.apex(d); s.tp.location = p; s.x.location = s.x0; s.gl.location = (s.x0.x, s.x0.y, s.x0.z - XR); s.cam([(0, (-15, -25, 13, 1, 1, 13, 33)), (1.3, (-9, -21, 7.5, 1, 1, 7.8, 36)), (2.8, (-3, -17, 5.6, 1, 1, 5.6, 40))], d, .30, p)
    def extra(s, d):
        super().extra(d); p = np.array(s.tp.location[:]); Q = []
        for j in range(s.nb):
            P = s.paths[j % 26]; u = (s.off[j] + d * .62) % 1.0; u = u ** .85; i = u * (len(P) - 1); k = int(i); Q.append(p + P[k] + (P[min(k + 1, len(P) - 1)] - P[k]) * (i - k))
        A.setpts(s.el, np.array(Q))
        for o in s.ln: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        s.ln = []; r = random.Random(int(d * 30)); a, b = p - [0, 0, .95], np.array(s.x0[:]) + [0, 0, XR * .96]
        for _ in range(4): o = V((r.gauss(0, .5), r.gauss(0, .5), 0)); o.z = -.5 * o.length ** 2; q = [V(a).lerp(V(b) + o, i / 10) + V((r.gauss(0, .10), r.gauss(0, .10), 0)) * (0 < i < 10) for i in range(11)]; s.ln += [L.tube('sp', q, .024 + .012 * r.random(), s.sp, 6), L.tube('hl', q, .15, s.hl, 12)]
        s.lt.location = V((a + b) / 2) + V((0, -.8, 0)); s.lt.data.energy = 150 * r.uniform(.6, 1.2) * ss(.2, .8, d)
class Stick(Lift):
    """seen from the surface: the needle sinks, the last gap closes, the atom clicks onto the tip"""
    H = (3.0, 1.0); G = 2.5
    def apex(s, d): z = keys([(0, (12.0,)), (1.0, (5.4,)), (2.0, (1.7,)), (s.G, (.72,)), (3.4, (.95,))], d)[0]; return V((s.x0.x + .2 * math.sin(2.4 * d) * min(1, z / 5), s.x0.y, s.x0.z + XR + 1 + z - .75))
    def pose(s, d):
        p = s.apex(d); s.tp.location = p; k = ss(s.G, s.G + .10, d); st = p - V((0, 0, XR + 1.0)); s.x.location = s.x0.lerp(st, k) + V((math.sin(60 * d), math.cos(53 * d), 0)) * .06 * math.exp(-4 * max(0, d - s.G)) * (d > s.G); s.gl.location = s.x.location - V((0, 0, XR + .1)); s.gl.data.energy = 60 + 200 * math.exp(-5 * max(0, d - s.G)) * (d > s.G)
        s.cam([(0, (-17, -24, 3.6, 3, 1, 9.0, 32)), (1.6, (-13, -20, 3.4, 3, 1, 6.0, 35)), (3.4, (-7.5, -15, 3.6, 3, 1, 4.9, 41))], d, .26, s.x.location)
class Drag2(Z.Drag):
    """the same slide, let go on the word"""
    DT = 1.45
    def path(s, d): u = ease(d / s.DT); p = s.x0.lerp(s.tgt, u); p.z = XZ + .42 * (1 - abs(math.cos(math.pi * (p.x - 1) / 2) * math.cos(math.pi * (p.y - 1) / 2))); return p
    def pose(s, d): p = s.path(d); s.x.location = p; s.tp.location = p + V((-.35 * (d < s.DT), 0, XR + .9 + 13 * ss(s.DT + .06, s.DT + .85, d))); s.gl.location = p - V((0, 0, XR + .05)); s.cam([(0, (-6, -30, 11, -8, 2, 5, 32)), (s.DT, (10, -22, 8.5, 5, 7, 4, 34)), (2.4, (12, -22, 10, 4, 8, 5, 34))], d, .34, p)
    def extra(s, d): super().extra(d * 2.3 / s.DT)
class Next(Name):
    """time lapse: again and again, atom by atom, the name grows"""
    near, far = 78, 170
    def build(s):
        super().build(); o = np.lexsort((-s.wd[:, 1], -s.wd[:, 0])); s.od = s.wd[o]; s.at = [(s.xe([(0, 0, 0)], 'k%d' % i, glow=[1.0]), V(p)) for i, p in enumerate(s.od)]; s.xw.location.z = s.x.location.z = -300; s.mv += [q[0] for q in s.at]
    N0, DT = 4, 1.25
    def pose(s, d):
        n = len(s.od); f = s.N0 + (n - s.N0) * max(0, min(1, d / s.DT)); i = min(n - 1, int(f)); u = f - i; a, b = s.at[max(0, i - 1)][1], s.at[i][1]; e = ease(min(1, u / .7)); p = a.lerp(b, e) + V((0, 0, 5 * math.sin(math.pi * e)))
        for k, (o, q) in enumerate(s.at): o.location = q if k < i else p if k == i and d < s.DT else (q if d >= s.DT else V((0, 0, -300)))
        s.tp.location = p + V((0, 0, XR + 1 + 16 * ss(s.DT, s.DT + .4, d))); s.x.location = (0, 0, -300); s.cam([(0, (22, -56, 36, 2, 0, 1, 33)), (1.4, (12, -64, 44, .5, 1, 0, 33))], d, .25, (0, 0, 2))
    def extra(s, d): s.pool.data.energy = 700; A.setpts(s.fl, s.P, wv=A.waves(s.P, s.od[:max(1, sum(o.location.z > 0 for o, _ in s.at))], amp=.30) * s.top)
class Ibm2(Z.Ibm):
    """three letters light up one after another, then all 35 atoms at once, then the light runs round for 22 hours"""
    KT = (.15, .55, .95); K35 = 1.45; K22 = 2.95
    def build(s): super().build(); x = s.rest[:, 0]; xs = np.unique(s.wd[:, 0]); g = np.flatnonzero(np.diff(xs) > 5); s.lt_ = np.searchsorted(xs[g] + 1, s.rest[:, 0]); s.ll = int(np.searchsorted(xs[g] + 1, s.last.x))
    def pose(s, d): s.x.location = s.last; s.tp.location = s.last + V((-60, 40, 60)); s.cam([(0, (-24, -92, 40, .5, 0, 1, 32)), (2.0, (-4, -92, 46, .5, 2, 1, 32)), (4.6, (22, -84, 56, 0, 3, 0, 32))], d, .25, (0, 0, 2))
    def extra(s, d):
        f = np.array([ss(k, k + .10, d) * (1 + .9 * math.exp(-4 * max(0, d - k))) for k in s.KT]); g = ss(s.K35, s.K35 + .1, d) * math.exp(-2.2 * max(0, d - s.K35)); a = np.arctan2(s.rest[:, 1], s.rest[:, 0]); q = d - s.K22; sweep = np.exp(-((np.mod(a + 5.6 * q + math.pi, 2 * math.pi) - math.pi) / .45) ** 2) * (q > 0) * .9
        A.setpts(s.xw, s.rest, glow=.22 + .80 * f[s.lt_] + .9 * g + sweep); A.setpts(s.x, [(0, 0, 0)], glow=[.22 + .8 * f[s.ll] + .9 * g]); s.pool.data.energy = 300 + 900 * f.sum() / 3 + 6000 * g; r = np.hypot(s.P[:, 0], s.P[:, 1]); q2 = d - s.K35; A.setpts(s.fl, s.P, wv=(A.waves(s.P, s.wd, amp=.28) + (.7 * np.exp(-((r - 62 * q2) / 3.4) ** 2) * math.exp(-1.2 * q2) if q2 > 0 else 0)) * s.top)
class Cube(Shot):
    """table salt from inside its own scale: the needle adds one atom to a corner while the camera falls back from an endless wall of them"""
    near, far = 90, 620; st = .34; key = ((-90, -60, 110), 30, 420000, (1, .70, .42)); rim = ((130, 60, 60), 30, 300000, (.30, .62, 1)); fill = ((0, -160, 80), 90, 90000, (.8, .95, 1))
    def build(s):
        N = 46; g = np.arange(N); a = 2.75; x, y = np.meshgrid(g, g); f = np.full(x.size, N - 1); x, y = x.ravel(), y.ravel(); P = np.unique(np.vstack([np.stack([x, y, f], -1), np.stack([x, 0 * f, y], -1), np.stack([f, x, y], -1), np.stack([x, y, f - 1], -1), np.stack([x, 0 * f + 1, y], -1), np.stack([f - 1, x, y], -1)]), axis=0); r = np.random.default_rng(3); c = (P[:, 0] > N - 9) & (P[:, 1] < 8) & (P[:, 2] > N - 2); P = P[~(c & (P[:, 0] + 8 - P[:, 1] > N + 1 + r.uniform(-1, 1, len(P))))]; odd = P.sum(1) % 2 == 1; Q = (P - [N - 1, 0, N - 1]) * a
        s.cl = A.cloud('cl', Q[odd], {}, 1.62, A.atom_mat('clm', (.10, .30, .22), (.30, .62, .50), rough=.36, metal=.25, near=s.near, far=s.far, rim=(.4, 1, .8), rimk=.22), 3); s.na = A.cloud('na', Q[~odd], {}, 1.08, A.atom_mat('nam', (.55, .40, .20), (.90, .74, .46), rough=.36, metal=.3, near=s.near, far=s.far, rim=(1, .8, .5), rimk=.2), 3); s.tg = V((-6 * a, 1 * a, 0)); s.x = s.xe([(0, 0, 0)], 'x1'); s.mv.append(s.x); s.needle(h=60)
    def pose(s, d): z = keys([(0, (6.0,)), (.55, (0.0,)), (.75, (0.0,)), (2.4, (26.0,))], d)[0]; p = s.tg + V((0, 0, z)); s.x.location = s.tg if d > .6 else p; s.tp.location = p + V((0, 0, XR + 1)); s.cam([(0, (6, -38, 20, -12, 4, 2, 34)), (.8, (12, -58, 34, -14, 8, -4, 33)), (2.4, (62, -205, 88, -46, 40, -44, 32))], d, .5, (-14, 4, 0), .05)
class Ready(Name):
    """the finished name, low and close, light rolling along it"""
    def build(s): super().build(); s.x.location = s.last; s.gl2 = L.area((0, 0, 0), (0, 0, 0), 5, 1, (1, .75, .40))
    def pose(s, d): s.x.location = s.last; s.tp.location = s.last + V((-10 - 14 * d, 6 + 6 * d, 8 + 16 * d)); s.cam([(0, (24, -52, 17, 3, 0, 3.0, 32)), (1.3, (6, -66, 27, .5, 0, 2, 32)), (2.7, (-2, -74, 44, .5, 1, 0, 33))], d, .30, (0, 0, 2))
    def extra(s, d): u = 30 - 26 * d; s.gl2.location = (u, -10, 12); L.aim(s.gl2, (u, 2, 0)); s.gl2.data.energy = 5200; g = lambda x: .85 + .8 * np.exp(-((x - u) / 6.0) ** 2); A.setpts(s.xw, s.rest, glow=g(s.rest[:, 0])); A.setpts(s.x, [(0, 0, 0)], glow=[float(g(s.last.x))]); s.pool.data.energy = 2200; A.setpts(s.fl, s.P, wv=A.waves(s.P, s.wd, amp=.36) * s.top)
class Cold1(Z.Cryo):
    """close on the coil: ice needles creep over the copper while the numbers fall"""
    OFF, SP = .55, .60
    def pose(s, d): super().pose(d * s.SP + s.OFF); s.view(d)
    def view(s, d): s.cam([(0, (-17, -17, 13, -.2, 0, 6.8, 36)), (2.7, (-13, -13.5, 8.6, -.4, 0, 4.6, 38))], d, .12, (-1.5, -2.6, 5.0), .05)
class Cold2(Cold1):
    OFF, SP = 2.05, .62
    def view(s, d): s.cam([(0, (-9, -36, 9, 1.4, 0, 4.4, 33)), (2.5, (3.5, -30, 3.6, 1.9, -4, 2.4, 36))], d, .14, (2.4, -10.6, 1.2), .05)
class Sneeze2(Z.Sneeze): HIT = 1.52
class Ibm1(Next):
    """1989: a time lapse of the real thing, atom after atom until three letters stand"""
    near, far = 115, 230; key = Z.Ibm.key; rim = Z.Ibm.rim; W = 'IBM'; N0, DT = 12, 2.82
    def build(s):
        f = A.word; A.word = lambda w: f(w, rtl=False); super().build(); A.word = f; s.pool.data.size = 40; o = np.lexsort((-s.od[:, 1], s.od[:, 0])); s.od = s.od[o]; at = [s.at[k][0] for k in range(len(o))]; s.at = [(q, V(p)) for q, p in zip(at, s.od)]; assert len(s.at) == 35
    def pose(s, d): super().pose(d); s.cam([(0, (-34, -74, 38, -13, 0, 2, 33)), (1.5, (-10, -88, 48, -4, 1, 1, 33)), (2.82, (2, -93, 57, 0, 3, 0, 32)), (3.8, (5, -93, 59, 0, 3, 0, 32))], d, .25, (0, 0, 2))
    def extra(s, d):
        q = d - s.DT; f = ss(0, .10, q) * (1 + 1.2 * math.exp(-3.5 * max(0, q))); [A.setpts(o, [(0, 0, 0)], glow=[.35 + .75 * f + .5 * math.exp(-6 * max(0, d - s.DT * (k - s.N0) / (35 - s.N0))) * (k >= s.N0)]) for k, (o, _) in enumerate(s.at)]; n = max(1, sum(o.location.z > 0 for o, _ in s.at)); r = np.hypot(s.P[:, 0], s.P[:, 1]); s.pool.data.energy = 500 + 5200 * f * math.exp(-1.6 * max(0, q)); A.setpts(s.fl, s.P, wv=(A.waves(s.P, s.od[:n], amp=.28) + (.9 * np.exp(-((r - 58 * q) / 3.6) ** 2) * math.exp(-1.3 * q) if q > 0 else 0)) * s.top)
class Hours(Z.Chamber):
    """22 hours in under two seconds: a running clock, and the light of a whole day sweeping over the steel"""
    def build(s):
        super().build(); s.ar = [(o, o.location.copy()) for o in L.S.collection.objects if o.type == 'LIGHT' and o.data.type == 'AREA'][:2]; s.mv += [o for o, _ in s.ar]; B = L.empty('clock', (3.6, -20.5, -13.2)); g = [L.box('case', (0, .9, 0), (12.4, 1.8, 5.2), L.simple('case', (.030, .032, .034), .55, 0, .5, 40), .28, seg=4), L.box('bez', (0, -.03, 0), (11.4, .12, 4.2), L.simple('bez', (.008, .010, .010), .25), .05)]; on = s.on = L.simple('ledA', (1.0, .34, .05), .4, es=2.4); of = s.of = L.simple('ledO', (.030, .022, .016), .5); s.dg = []; s.S = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}
        for x in (-4.0, -1.75, 1.75, 4.0):
            sg = {}
            for q, (dx, dz, h) in dict(a=(0, 1, 1), g=(0, 0, 1), d=(0, -1, 1), f=(-1, .5, 0), b=(1, .5, 0), e=(-1, -.5, 0), c=(1, -.5, 0)).items(): o = L.box('sg', (x + dx * .72 + dz * .14, -.12, dz * 1.36), (1.14 if h else .24, .05, .24 if h else 1.12), of, .05, (0, .10, 0)); o.material_slots[0].link = 'OBJECT'; sg[q] = o; g.append(o)
            s.dg.append(sg)
        g += [L.box('cl', (.02 * sz, -.12, sz * .62), (.30, .05, .30), on, .05) for sz in (-1, 1)]; g += [L.cyl((sx * 5.9, -.04, sz * 2.28), .18, .1, L.simple('scr', (.4, .4, .4), .3, 1.0), (math.pi / 2, 0, 0), 20, .02) for sx in (-1, 1) for sz in (-1, 1)]
        for k in g: k.parent = B
        B.rotation_euler = (-.16, 0, .10); L.area((3, -46, 6), (3.6, -20, -13), 8, 1500, (.8, .9, 1))
    def pose(s, d):
        u = ss(0, 1.42, d); mn = int(round(22 * 60 * u)); tx = '%02d%02d' % (mn // 60, mn % 60)
        for ch, sg in zip(tx, s.dg): [setattr(o.material_slots[0], 'material', s.on if q in s.S[ch] else s.of) for q, o in sg.items()]
        for o, p in s.ar: o.location = M.Rotation(-2 * math.pi * .92 * u, 4, 'Z') @ p; L.aim(o, (0, 0, 0))
        s.lt.energy = 1500; s.cam([(0, (-9, -74, 4, 1.0, -8, -8.6, 34)), (1.8, (7, -62, 0.5, 2.2, -10, -9.4, 34))], d, .12, (3.6, -20, -12), .05)
F.CLS.update(flee=Flee, cold1=Cold1, cold2=Cold2, calm=Calm, air=Air, seal=Seal, pump=Pump, window=Window, light=Light, current=Current, stick=Stick, drag2=Drag2, next=Next, ibm1=Ibm1, ibm2=Ibm2, hours=Hours, cube=Cube, ready=Ready, sneeze2=Sneeze2)
