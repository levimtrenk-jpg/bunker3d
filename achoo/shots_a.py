# the glass head: b04 (the nose rings the alarm), b07 (the sun tickles the nose), b14 (the tear)
def studio(p, k=1.0): area(tuple(V(*p) + V(-.55, -.55, .55)), tuple(p), .35, 7 * k, (1.0, .90, .78)); area(tuple(V(*p) + V(.6, .35, .35)), tuple(p), .35, 9 * k, (.55, .95, .80)); area(tuple(V(*p) + V(.1, .65, .1)), tuple(p), .4, 5 * k, (1.0, .75, .55))
@shot
class b04(Shot):
    """a grain lands in the nose, the nerve fires, the brain rings the alarm"""
    haze = {}; expo = -.1; tb = 40
    def build(s): world(); s.h = XHead('boy'); s.O = s.h.O; studio(s.O); motes(260, s.O, .3); s.al = point(tuple(s.h.X((-.10, -.03, .05))), .06, 0, (1.0, .10, .04))
    def frame(s, t, d):
        s.set(t); h = s.h; a, b = rel('b04', 'מפעיל'), rel('b04', 'אזעקה'); u = (t - .12) / max(.1, b - .12); p = h.lt * (ease(min(1, max(0, u))) * 1.05); setv('ntri', 'p0', p if t > .12 else -1); setv('ntri', 'lit', .9); setv('ntri', 'amp', 1.0 + .5 * math.sin(40 * t) ** 2 * (t > b))
        q = max(0, t - b); al = (1 - math.exp(-7 * q)) * (.45 + .55 * (.5 + .5 * math.cos(2 * math.pi * 3.2 * q)) ** 1.5) if q else 0; h.glow('brain', (0, -.005 + 0 * q, -.02), .02 + .12 * (1 - math.exp(-4 * q)), 2.2 * al); h.glow('stem', (0, .002, -.05), .03, 2 * al); h.glow('mucosa', (.008, -.10, -.088), .018, 2.2 * math.exp(-3 * max(0, t - .05)) * (t > .02))
        s.al.data.energy = 9 * al; O = V(*s.O); kcam([(0, O + V(-.26, -.34, -.10), O + V(0, -.078, -.085), 60), (a, O + V(-.36, -.38, -.03), O + V(0, -.052, -.060), 50), (d, O + V(-.44, -.38, .05), O + V(0, -.018, -.040), 40)], t, focus=tuple(O + V(-.02, -.07 + .04 * min(1, t), -.06)), fstop=9, shake=.0008)
@shot
class b07(Shot):
    """sunlight falls into the eye, runs along the wrong wire, and the nose itches"""
    haze = {}; expo = -.1; tb = 40
    def build(s):
        world(); s.h = h = XHead('boy'); s.O = s.h.O; studio(s.O, .8); motes(260, s.O, .3, col=(1.0, .85, .5)); s.S = s.O + V(-.10, -.52, .30); s.sun = sun(-101, 30, 2.6, (1.0, .72, .38), 1.0)
        m, n = look.new('ray'); uv = n('ShaderNodeTexCoord').outputs['UV']; sp = n('ShaderNodeSeparateXYZ'); n.link(uv, sp.inputs[0]); lw = n('ShaderNodeLayerWeight', i={'Blend': .5}); a = n.m('MULTIPLY', n.m('POWER', n.m('SUBTRACT', 1.0, lw.outputs['Facing']), 2.0), val(n, 'k', 0)); a = n.m('MULTIPLY', a, n.ramp(n.noise(coord(n, 'obj'), 40, 2), .3, .7, .6, 1.0)); e = n('ShaderNodeEmission', i={'Color': (1.0, .60, .20, 1), 'Strength': 1.4}); q = n('ShaderNodeBsdfTransparent'); x = n('ShaderNodeMixShader'); n.link(a, x.inputs[0]); n.link(q.outputs[0], x.inputs[1]); n.link(e.outputs[0], x.inputs[2]); look.out(n, x.outputs[0], False)
        for sd in (1, -1): e_ = h.X(V(sd * .031, -.100, -.056)); v, f = tube(np.linspace(s.S, e_, 12), np.linspace(.020, .005, 12), 24, False); o = poly('ray', v, f, 'ray'); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        P = [OP[3], (.021, .004, -.045), (.022, -.010, -.050), TG[1]]; s.J = [np.array(P) * V(q, 1, 1) for q in (1, -1)]; nerve('njmp', (.8, .6, .4), (1.0, .42, .03), 5.0); s.jl = [wire('jump', q, [.0012, .0022, .0012], 'njmp', h.X, 8, 40)[1] for q in s.J][0]; s.ob = []; emit('bolt', (1.0, .50, .10), 9)
    def frame(s, t, d):
        s.set(t); h = s.h; [D.objects.remove(o) for o in s.ob]; s.ob = []; a = rel('b07', 'חושב'); b = rel('b07', 'גירוד'); setv('ray', 'k', .55 * ease(t / .25)); jp = float(np.linalg.norm(np.diff(spline(OP, 200)[0], axis=0), axis=1).sum()) * .55
        u = min(1, max(0, (t - .15) / max(.2, a - .05))); setv('nopt', 'p0', jp * ease(u) if t > .15 else -1); setv('nopt', 'lit', 1.0); w = min(1, max(0, (t - a - .10) / .35)); setv('njmp', 'p0', s.jl * ease(w) if w > 0 else -1); setv('njmp', 'lit', 1.6); x = min(1, max(0, (t - a - .45) / max(.2, b - a - .45))); setv('ntri', 'p0', -1); setv('ntri', 'amp', 1.1)
        n = M['ntri'].node_tree.nodes; q = h.lt * (1 - ease(x)) * .8; setv('ntri', 'p0', q if x > 0 else -1); setv('ntri', 'lit', .0 if x < .98 else 1.2 * (.6 + .4 * math.sin(30 * t)))
        k = max(0, t - b); it = (1 - math.exp(-6 * k)) * (.65 + .35 * math.sin(22 * k)); h.glow('mucosa', (.0, -.095, -.085), .03, 3.0 * it); h.glow('brain', (0, .0, -.03), .045, 1.6 * w)
        if .02 < w and t < b + .5:          # sparks where the wires touch
            g = np.random.default_rng(int(t * 30)); L = []
            for q_ in s.J:
                for _ in range(5): p = h.X(q_[1] + (q_[2] - q_[1]) * g.random()); r = [p]; [r.append(r[-1] + g.normal(size=3) * .0045) for _ in range(5)]; L.append(tube(np.array(r), .00035, 5))
            o = poly('bolt', *merge(L), 'bolt'); o.visible_shadow = False; s.ob.append(o)
        O = V(*s.O); kcam([(0, O + V(-.42, -.52, .10), O + V(0, -.10, -.02), 38), (a, O + V(-.40, -.36, .06), O + V(0, -.040, -.045), 46), (b, O + V(-.32, -.36, -.04), O + V(0, -.060, -.065), 50), (d, O + V(-.22, -.38, -.09), O + V(0, -.080, -.085), 56)], t, focus=tuple(O + V(-.02, -.07, -.06)), fstop=9, shake=.0008)
@shot
class b14(Shot):
    """the pressure has nowhere to go: the throat tears from the inside, air breaks out"""
    haze = {}; expo = -.1; tb = 48
    def build(s):
        world(c=(.016, .010, .008), c2=(.10, .040, .026)); s.h = h = XHead('man', shell=(.85, .62, .50)); s.O = h.O; studio(s.O - V(0, 0, .2)); motes(200, s.O - V(0, 0, .15), .3, col=(1, .7, .5)); s.at = 58; emit('air', (.55, .85, 1.0), 1.5); glass('bub', (.70, .90, 1.0), .10, .95, .7); emit('rip', (.16, .003, .002), 1.0); emit('ripe', (1.0, .05, .012), 3.0)
        g = s.g = np.random.default_rng(6); s.p0 = g.uniform(0, 1, (420, 6)); s.ob = []; s.base = np.zeros(len(s.h.tube.data.vertices) * 3); s.h.tube.data.vertices.foreach_get('co', s.base); s.base = s.base.reshape(-1, 3); s.C = h.X(h.TH[s.at]) + V(-.0095, .001, 0)
    def frame(s, t, d):
        s.set(t); h = s.h; [D.objects.remove(o) for o in s.ob]; s.ob = []; tr = .22; u = max(0, t - tr); C = s.C; bul = (min(1, t / tr) ** 2) * math.exp(-5 * u); c = np.repeat(h.X(h.TH), 32, 0); w = np.exp(-((np.arange(120) - s.at) / 16) ** 2).repeat(32); v = c + (s.base - c) * (1 + .75 * bul * w)[:, None]; h.tube.data.vertices.foreach_set('co', v.ravel()); h.tube.data.update()
        op = 1 - math.exp(-9 * u); z = np.linspace(-1, 1, 26); g = np.random.default_rng(2); jag = .0022 * np.where(np.arange(26) % 2, 1, -1) * g.uniform(.4, 1.2, 26); W_ = .0072 * op * np.sqrt(np.clip(1 - z * z, 0, 1)); L = []
        if op > .02:
            A = C + np.stack([-.0012 + 0 * z, -W_ + jag * op, z * .030], -1); B_ = C + np.stack([-.0012 + 0 * z, W_ + jag * op, z * .030], -1); o = poly('rip', np.vstack([A, B_]), np.array([[i, i + 1, i + 27, i + 26] for i in range(25)]), 'rip', False); o.visible_shadow = False; s.ob.append(o); s.ob.append(poly('lip', *merge([tube(A, .0008, 8), tube(B_, .0008, 8)]), 'ripe'))
        S0 = sphere(12, 8); P = []
        for q in s.p0:
            a = u - q[0] * .55
            if a <= 0: continue
            r = .11 * (1 - math.exp(-5 * a)) * (.35 + .8 * q[1]); an = (q[2] - .5) * 2.3; e = (q[3] - .5) * 1.9; p = C + V(-math.cos(an) * math.cos(e), math.sin(an) * math.cos(e), math.sin(e)) * r + V(0, 0, .03 * a); P.append((S0[0] * (.0008 + .0042 * q[4] ** 2.2) * min(1, 8 * a) + p, S0[1]))
        if P: o = poly('bubs', *merge(P), 'bub'); o.visible_shadow = False; s.ob.append(o)
        h.glow('mucosa', (-.0095, .001 + h.TH[s.at][1], h.TH[s.at][2]), .03, 3 * (bul + op)); [setv('mucosa', a_, b_) for a_, b_ in zip(('gx', 'gy', 'gz'), C)]
        if not hasattr(s, 'l'): s.l = point(tuple(C + V(-.05, 0, 0)), .02, 0, (1, .25, .10))
        s.l.data.energy = 1.4 * op; k = .004 * math.exp(-6 * u) * (u > 0); kcam([(0, C + V(-.44, -.17, .06), C + V(0, -.01, .03), 46), (tr, C + V(-.36, -.14, .04), C + V(0, -.005, .012), 50), (d, C + V(-.38, -.10, .02), C + V(-.01, 0, .006), 46)], t, focus=tuple(C), fstop=9, shake=.0008 + k)

@shot
class b06(Shot):
    """two bundles of nerves cross; where they touch, the sun's signal jumps over with a flash"""
    haze = {}; expo = -.1; tb = 24
    def build(s):
        world(); g = np.random.default_rng(3); studio((0, 0, 0), .35); nerve('ngold', (.78, .60, .36), (1.0, .42, .03), 3.6, .030); nerve('nblue', (.62, .60, .58), (.04, .34, 1.0), 3.2, .030); nerve('nfar', (.50, .42, .32), (1, .5, .1), 0, .03); s.ob = []; emit('bolt', (1.0, .52, .12), 9); motes(300, (0, .1, 0), .35, .0009); s.F = {}
        def bundle(name, a, b, mat, n=19, R=.020, r=.0050, bow=(0, 0, 0), y=0.0):
            a, b = V(*a), V(*b); u = np.linspace(0, 1, 260); ax = (b - a) / np.linalg.norm(b - a); p = np.cross(ax, (0, 1, 0)); p /= np.linalg.norm(p); q = np.cross(ax, p); L = np.linalg.norm(b - a); vs, fs, al, rs, o0 = [], [], [], [], 0
            for i in range(n):
                k = math.sqrt((i + .4) / n) * R; an = 2.39996 * i; tw = 2.2 * u + .35 * np.sin(5 * u + i); P = a + (b - a) * u[:, None] + V(*bow) * (np.sin(np.pi * u))[:, None] + (p * (np.cos(an + tw) * (k + .0022 * np.sin(9 * u + 2 * i)))[:, None] + q * (np.sin(an + tw) * (k + .0022 * np.cos(8 * u + i)))[:, None])
                seg = .5 + .5 * np.cos(2 * np.pi * (u * 9 + i * .37)); rr = r * (.80 + .20 * i / n) * (1 - .38 * ss(seg, .90, .995)); v, f = tube(P, rr, 14); vs.append(v); fs.append(f + o0); o0 += len(v); al.append(np.r_[np.repeat(u * L, 14), 0, L]); rs.append(v)
            return poly(name, np.vstack(vs), np.vstack(fs), mat, rest=np.vstack(rs), tags={'along': np.concatenate(al)})
        bundle('A', (-.24, .0, .30), (.24, .02, -.26), 'ngold', bow=(0, -.030, 0)); bundle('B', (-.25, .045, -.27), (.25, .03, .29), 'nblue', bow=(0, .010, 0)); [bundle('f%d' % i, (g.uniform(-.5, -.1), g.uniform(.25, .6), g.uniform(-.6, .6)), (g.uniform(.1, .5), g.uniform(.25, .6), g.uniform(-.6, .6)), 'nfar', 7, .014, .005) for i in range(7)]
        s.C = V(0, .004, .015); s.l = point(tuple(s.C + V(0, -.05, 0)), .02, 0, (1, .55, .2)); halo('hj', tuple(s.C), .09, (1.0, .45, .10), 0, (0, -.6, 0)); s.h = [o for o in D.objects if o.name.startswith('halo')][-1]
    def frame(s, t, d):
        s.set(t); [D.objects.remove(o) for o in s.ob]; s.ob = []; j = rel('b06', 'מתבלבלים') - .05; L = .74; v = .37 / j * 1.0; pA = -.02 + v * t; setv('ngold', 'p0', pA % .9); setv('ngold', 'lit', .55); setv('ngold', 'amp', 1); q = t - j; setv('nblue', 'p0', .37 + v * q if q > 0 else -1); setv('nblue', 'lit', 0); fl = math.exp(-5 * max(0, q)) if q > -.06 else 0; tw = (.5 + .5 * math.sin(47 * t)) * (q > 0)
        nn = M['nblue'].node_tree.nodes; nn['Principled BSDF'].inputs['Emission Color'].default_value = (1.0, .42, .03, 1) if q > 0 else (.04, .34, 1.0, 1)
        if q <= 0: setv('nblue', 'p0', .06 + .25 * t)
        s.l.data.energy = 1.6 * (fl + .35 * tw); g = np.random.default_rng(int(t * 30)); LL = []; c = K([(0, V(-.05, -.56, .05), V(0, 0, .015), 40), (j, V(.0, -.42, .02), V(0, 0, .012), 42), (d, V(.09, -.33, .0), V(.01, 0, .02), 42)], t)[0]; M['hj'].node_tree.nodes['k'].outputs[0].default_value = 1.6 * fl + .7 * tw; aim(s.h, tuple(s.C + V(0, -.03, 0)), .10 + .05 * tw, c)
        if q > -.04:
            for _ in range(9): p = s.C + g.normal(size=3) * V(.016, .006, .016) + V(0, -.012, 0); r = [p]; dr = g.normal(size=3); dr /= np.linalg.norm(dr); [r.append(r[-1] + dr * .008 + g.normal(size=3) * .0052) for _ in range(7)]; LL.append(tube(np.array(r), .00055, 5))
            for i in range(70): h = np.random.default_rng(i); a = (q - .5 * h.random()) % .55; dv = h.normal(size=3); dv /= np.linalg.norm(dv); p = s.C + dv * .35 * a * (1 - .5 * a) + V(0, -.02, -.5 * a * a); LL.append(tube(np.stack([p, p + dv * .006 * (1 - a)]), .0006 * (1 - a / .6), 5))
            o = poly('bolt', *merge(LL), 'bolt'); o.visible_shadow = False; s.ob.append(o)
        kcam([(0, V(-.05, -.56, .05), V(0, 0, .015), 40), (j, V(.0, -.42, .02), V(0, 0, .012), 42), (d, V(.09, -.33, .0), V(.01, 0, .02), 42)], t, focus=(0, -.02, .015), fstop=5.6, shake=.001 + .004 * fl)
@shot
class b08(Shot):
    """a deep breath: air rushes down the windpipe and the lungs swell"""
    haze = {}; expo = -.05; tb = 56
    def build(s):
        world(); rig = hload.load_character('man', LIB); glass(); hmotion.apply_bvh(rig, MOC + '82_08.bvh', frame_start=1, src_start=30, src_end=30, in_place=True); look.S.frame_set(1); bpy.context.view_layer.update(); body = next(o for o in rig.children_recursive if o.name.endswith('.body')); s.body = bake(body, 'torso', 'shell'); s.body.visible_shadow = False; s.b0 = np.array([v.co for v in s.body.data.vertices]); s.nz = np.array([v.normal for v in s.body.data.vertices])
        for o in rig.children_recursive: o.hide_render = True
        C = s.C = np.array(rig.matrix_world @ rig.pose.bones['spine_03'].head) + V(0, -.035, .075); print('chest', C); studio(C, .8); motes(260, C, .45); flesh('lung', (.42, .10, .09), (.62, .22, .18), .42, .6, .0012, 60, .35, .45, .3, (1.0, .30, .12)); glass('lungg', (.95, .42, .36), .62, .97, .10); plain('bone', (.82, .74, .58), .55, (.66, .56, .40), 60, .5, .0008, haze=False, sss=.1); flesh('wind', (.78, .50, .44), (.86, .66, .58), .4, .4, .0006, 90)
        d, f = ico(6); s.L = []
        for sd in (1, -1):
            v = d.copy(); z = v[:, 2]; w = 1 - .42 * ss(z, -.1, 1.0); v = np.stack([v[:, 0] * .064 * w, v[:, 1] * .068 * w, z * .134], -1); v[:, 2] = np.where(z < 0, v[:, 2] * (.86 - .35 * np.exp(-((d[:, 0]) / .6) ** 2 - (d[:, 1] / .7) ** 2)), v[:, 2]); inn = ss(-d[:, 0] * sd, .1, .9); v[:, 0] += sd * .020 * inn * (1 + .5 * (sd > 0) * np.exp(-((z + .25) / .3) ** 2)); fi = np.exp(-((z + .10 + .55 * d[:, 1]) / .035) ** 2); fi = np.maximum(fi, np.exp(-((z - .22) / .03) ** 2) * (d[:, 1] < .25) * (sd < 0)); v *= (1 - .06 * fi + .012 * fb3(d * 5, 3))[:, None]; o = poly('lung', v, f, 'lung', tags={'groove': fi}); s.L.append((o, v, sd))
        q, _ = spline([(0, -.02, .30), (0, -.012, .22), (0, .0, .14), (0, .004, .085)], 90); r = .0095 * (1 + .10 * np.sign(np.sin(np.linspace(0, 1, 90) * 110)) * .8); v, f = tube(q, r, 26); poly('trach', v + C, f, 'wind', rest=v); G = np.random.default_rng(5); T_ = []; s.path = []
        def grow(p, dr, r, l, n, hist):
            e = p + dr * l + G.normal(size=3) * l * .08; m_ = (p + e) / 2 + G.normal(size=3) * l * .08; T_.append(tube(spline([p, m_, e], 8)[0], np.linspace(r, r * .78, 8), 10)); h = hist + [m_, e]
            if n == 0: s.path.append(np.array(h)); return
            a = np.cross(dr, G.normal(size=3)); a /= np.linalg.norm(a)
            for k_, sp in ((1, .55), (-1, .62)): x = dr * math.cos(sp) + a * k_ * math.sin(sp); grow(e, x / np.linalg.norm(x), r * .74, l * .80, n - 1, h)
        for sd in (1, -1): dr = V(sd * .75, .02, -.66); grow(V(0, .004, .085), dr / np.linalg.norm(dr), .0068, .050, 5, [V(0, -.02, .30), V(0, -.012, .22), V(0, 0, .14)])
        v, f = merge(T_); s.tree = poly('tree', v, f, 'wind'); s.tree.location = C; R = []; s.rib = []
        for i in range(9):
            for sd in (1, -1):
                z = .135 - .034 * i; w = .098 + .036 * math.sin(min(1, i / 5) * math.pi / 2); dp = .096 + .024 * math.sin(min(1, i / 6) * math.pi / 2); a = np.linspace(-1.45, 1.32 - .10 * max(0, i - 5), 40); P = np.stack([sd * w * np.cos(a) + sd * .004, -dp * np.sin(a) * 1.05 + .010, z - .030 * (a + 1.4) + .010 * np.sin(2 * a)], -1); v, f = tube(P, .0036, 10); R.append((v, f))
        for i in range(12): z = .20 - .032 * i; v, f = box((0, .092, z), (.034, .030, .024), None, .006); R.append((v, f)); v, f = box((0, .125, z - .01), (.007, .040, .013), rot(18, 0, 0), .003); R.append((v + V(0, .0, .035), f))
        v, f = merge(R); s.ribs = poly('ribs', v + C, f, 'bone', rest=v); s.r0 = v; P, _ = spline([(0, -.103, .125), (0, -.112, .05), (0, -.112, -.04)], 30); v, f = tube(P, .007, 12); poly('stern', v * V(1.6, 1, 1) + C * V(1, 1, 1), f, 'bone', rest=v); s.p0 = G.uniform(0, 1, (420, 4)); s.ob = []; emit('air', (.42, .80, 1.0), 3.0)
        s.lt = [area(tuple(C + V(.5 * k, -.6, .25)), tuple(C),   .3, 1.6, c) for k, c in ((-1, (1, .85, .7)), (1, (.6, .9, .8)))]
    def frame(s, t, d):
        s.set(t); a = rel('b08', 'מתמלאות') - .25; u = ease((t - .15) / (d - .25)); g = .80 + .36 * u; C = s.C
        for o, v, sd in s.L: o.location = C + V(sd * (.066 + .010 * u), .002, .030 - .012 * u); o.scale = (g * 1.0, g, .5 + .5 * g)
        s.ribs.data.vertices.foreach_set('co', (C + s.r0 * V(1 + .09 * u, 1 + .10 * u, 1) + V(0, 0, .010 * u)).ravel()); s.ribs.data.update(); z = s.b0[:, 2] - C[2]; k = np.exp(-((z - .0) / .13) ** 2) * ss(np.abs(s.b0[:, 0]), .20, .14) * u; s.body.data.vertices.foreach_set('co', (s.b0 + s.nz * (.016 * k)[:, None]).ravel()); s.body.data.update()
        for o in s.ob: D.objects.remove(o)
        s.ob = []; S0 = sphere(6, 4); P = []
        for i, q in enumerate(s.p0): p, l = s.path[i % len(s.path)], None; w = (t * (.75 + .5 * q[0]) + q[1]) % 1; l = np.linspace(0, 1, len(p)); x = V(*[np.interp(w ** 1.1, l, p[:, j]) for j in range(3)]); P.append((S0[0] * (.0013 + .0016 * q[2]) * math.sin(math.pi * w) ** .4 + x + (q[3] - .5) * .006 + C, S0[1]))
        o = poly('air', *merge(P), 'air'); o.visible_shadow = False; s.ob.append(o); kcam([(0, C + V(-.34, -.90, .16), C + V(0, 0, .045), 46), (d, C + V(-.12, -.86, .06), C + V(0, 0, .035), 46)], t, focus=tuple(C + V(0, -.08, .03)), fstop=11, shake=.001)
@shot
class b09(Shot):
    """looking down the throat: the pale vocal folds snap shut, and the pressure bulges underneath"""
    haze = {}; expo = -.15; tb = 12
    def build(s):
        world(c=(.02, .004, .003), c2=(.02, .004, .003), amb=.12); flesh('muc', (.46, .075, .06), (.66, .18, .14), .26, .6, .0010, 60, .75, .9, .3, vsc=20)
        m = M['muc']; n = NT(m); b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); c = b.inputs['Base Color'].links[0].from_socket; n.link(n.mix(n.attr('pale'), c, n.mix(n.ramp(n.noise(coord(n, 'rest'), 60, 4), .3, .7), (.90, .74, .66), (.84, .58, .50))), b.inputs['Base Color'])
        N = s.N = 440; u = np.linspace(-2.0, 2.0, N); s.x, s.y = np.meshgrid(u, u); s.o = poly('lar', np.zeros((N * N, 3)), grid(N, N), 'muc', rest=np.stack([s.x * .03, s.y * .03, 0 * s.x], -1).reshape(-1, 3), tags={'pale': np.zeros(N * N), 'groove': np.zeros(N * N)}); s.nz = fb(s.x * 5, s.y * 5, 4); s.k1 = area((.012, -.035, .075), (0, 0, -.01), .012, .042, (1.0, .93, .84)); s.k2 = area((-.03, .02, .06), (0, 0, -.02), .02, .010, (1.0, .70, .55)); s.p = point((0, 0, -.034), .004, 0, (1, .12, .03))
    def frame(s, t, d):
        s.set(t); c0 = rel('b09', 'ננעל') - .02; pr = rel('b09', 'והלחץ') - .05; cl = ease((t - c0) / .20); q = max(0, t - pr); P = 1 - math.exp(-1.3 * q); tr = math.sin(2 * math.pi * 9 * t) * .5 + .5; x, y = s.x, s.y; R = np.hypot(x, y * .92); z = -1.35 * ss(1.05 - R, 0, .95) + 1.6 * np.clip(R - .95, 0, 9) ** 1.4          # the funnel of the throat
        w = (.30 * (1 - cl) + .0) * np.clip((.52 - y) / 1.0, 0, 1) * (y > -.62) ; ax = np.abs(x); inn = ss(R, .72, .52); fold = np.exp(-((ax - w - .085) / .062) ** 2) * ss(np.abs(y + .04), .60, .48); vest = np.exp(-((ax - .30 - .05 * (1 - cl) + .10 * cl) / .065) ** 2) * ss(np.abs(y + .02), .62, .40)
        z = z + inn * (.17 * vest + .15 * fold); hole = ss(w - ax, -.012, .035) * (w > .004) * inn; z = z - 1.7 * hole; line = np.exp(-(ax / (.012 + .004 * np.sin(y * 30))) ** 2) * cl * ss(np.abs(y + .04), .60, .50); z = z - .09 * line
        ary = np.exp(-(((ax - .14 + .06 * cl) / .10) ** 2 + ((y + .66) / .11) ** 2)); z = z + .42 * ary; epi = np.exp(-((R - .80) / .055) ** 2) * ss(y, .30, .55); z = z + .34 * epi; bul = np.exp(-(ax / .30) ** 2) * ss(np.abs(y + .04), .62, .25); z = z + bul * P * (.26 + .035 * tr) + .022 * s.nz * (1 + .5 * vest); S_ = .030; v = np.stack([x * S_, y * S_, z * S_], -1).reshape(-1, 3)
        s.o.data.vertices.foreach_set('co', v.ravel()); pale = np.clip(fold * 1.15, 0, 1) * ss(ax - w, -.02, .01); s.o.data.attributes['pale'].data.foreach_set('value', pale.ravel().astype(np.float32)); s.o.data.attributes['groove'].data.foreach_set('value', np.clip(line * .8 + hole, 0, 1).ravel().astype(np.float32)); s.o.data.update()
        [setv('muc', a, b) for a, b in zip(('gx', 'gy', 'gz', 'gr', 'glow'), (0, -.001, -.034, .013, P * (.9 + .5 * tr)))]
        sh = .00035 * P; g = V(math.sin(61 * t), math.cos(53 * t), 0) * sh; kcam([(0, V(.004, -.034, .098), V(0, -.002, -.02), 34), (c0 + .1, V(.002, -.026, .078), V(0, -.002, -.024), 36), (d, V(-.002, -.020, .062), V(0, -.002, -.022), 36)], t, focus=(0, 0, -.026), fstop=11, shake=.0002); cm = look.S.camera; cm.location = V(*cm.location) + g; cm.data.clip_start = .002
