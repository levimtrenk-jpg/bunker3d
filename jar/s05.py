# scene 5: inside the clay wall. grains of baked clay, water creeping between them, drops outside that dry up and carry the heat away
def grainmat(name='grain'):
    """baked clay grains; 'hot' makes them glow with stored heat, and when it leaves they go cool"""
    m, n = look.new(name); o = n('ShaderNodeObjectInfo'); v = coord(n, 'obj'); r = o.outputs['Random']; a = n.noise(v, 2.6, 5, .65, .5); c = n.mix(n.ramp(r, 0, 1), (.50, .175, .070), (.74, .36, .17)); c = n.mix(n.ramp(a, .35, .68), c, n.mix(1.0, c, (.50, .42, .40), blend='MULTIPLY')); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, 9, 4, .7), .58, .70), .7), c, (.86, .68, .46)); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, 13, 3, .7), .62, .72), .8), c, (.13, .055, .035))
    ho = n('ShaderNodeValue'); ho.name = 'hot'; ho.outputs[0].default_value = 1.0; co = n('ShaderNodeValue'); co.name = 'cold'; co.outputs[0].default_value = -9; sp = n('ShaderNodeSeparateXYZ'); n.link(n('ShaderNodeNewGeometry').outputs['Position'], sp.inputs[0]); k = n.ramp(n.m('ADD', sp.outputs[0], n.m('MULTIPLY', n.m('SUBTRACT', n.noise(coord(n, 'world'), 3.0, 3), .5), .5)), 0, 1); mr = k.node; n.link(co.outputs[0], mr.inputs['From Min']); n.link(n.m('ADD', co.outputs[0], .45), mr.inputs['From Max'])          # cold front eats in from the outside
    c = n.mix(n.m('MULTIPLY', k, .85), c, n.mix(1.0, c, (.30, .66, 1.25), blend='MULTIPLY')); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .90, 'Specular IOR Level': .25, 'Emission Color': (1.0, .20, .03, 1)}); n.link(c, b.inputs['Base Color']); n.link(n.m('MULTIPLY', n.m('MULTIPLY', ho.outputs[0], n.m('SUBTRACT', 1.0, k)), n.ramp(a, .30, .70, .50, .06)), b.inputs['Emission Strength'])
    q = n('ShaderNodeBump', i={'Strength': 1.0, 'Distance': .05}); n.link(n.m('ADD', n.noise(v, 7, 6, .7), n.m('MULTIPLY', n.noise(v, 34, 3, .6), .3)), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); out(n, b.outputs[0], False); return m
def bluewater(name='blue', col=(.030, .27, .60), tr=.72, em=.07):
    m, n = look.new(name); b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (*col, 1), 'Roughness': .06, 'IOR': 1.33, 'Transmission Weight': tr, 'Specular IOR Level': .7, 'Emission Color': (.05, .45, 1.0, 1), 'Emission Strength': em}); v = coord(n, 'world'); q = n('ShaderNodeBump', i={'Strength': .25, 'Distance': .02}); n.link(n.noise(v, 14, 3), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); lp = n('ShaderNodeLightPath'); t = n('ShaderNodeBsdfTransparent', i={'Color': (.45, .72, .95, 1)}); x = n('ShaderNodeMixShader'); n.link(lp.outputs['Is Shadow Ray'], x.inputs[0]); n.link(b.outputs[0], x.inputs[1]); n.link(t.outputs[0], x.inputs[2]); out(n, x.outputs[0], False); return m
@shot
class s05(Heat):
    """a cut through the jar's wall: blue water on the left finds its way between the grains, comes out into the sun on the right, dries, and leaves with the heat"""
    Z = 1.75; X0, X1, HH = -.62, .42, 1.75; sa, se = 208, 44
    def build(s):
        from scipy.spatial import cKDTree; from skimage.graph import route_through_array; from scipy.ndimage import gaussian_filter1d as gf
        s.camp(jar=False, tent=False, dens=.3); s.GM = grainmat(); bluewater(); claymat('wall', scale=7.0, haze=False); claymat('back', scale=5.0, haze=False, base=((.16, .060, .030), (.22, .085, .04), (.10, .038, .02))); g = np.random.default_rng(6); S_ = [poly(f'gr{i}', *rock(100 + i, 44, 28), 'grain') for i in range(12)]
        for o in S_: o.location = (0, 0, -400); o.hide_render = True
        # packing: big grains first, smaller ones into the gaps
        P, R_ = [], []
        for rr, n in ((.150, 90), (.115, 420), (.085, 1300), (.060, 3600), (.040, 7000)):
            c = np.c_[g.uniform(s.X0 + .03, s.X1 - .03, n), g.uniform(-.05, .17, n), g.uniform(-s.HH, s.HH, n)]
            for p in c:
                q = rr * g.uniform(.85, 1.1)
                if p[0] + q * .8 > s.X1 or p[0] - q * .8 < s.X0: continue
                if P: d = np.linalg.norm(np.array(P) - p, axis=1) - np.array(R_)
                if not P or d.min() > q * .80: P.append(p); R_.append(q)
        s.P, s.R = np.array(P), np.array(R_)
        for p, r in zip(s.P, s.R): o = inst(S_[g.integers(12)], (p[0], p[1], p[2] + s.Z), tuple(g.uniform(0, 6.28, 3)), r * 1.12); o.hide_render = False
        # the wall behind the cut and its outer skin, curving away
        ny, nz = 160, 420; y, z = np.meshgrid(np.linspace(0, 1, ny), np.linspace(-s.HH - .3, s.HH + .3, nz)); yy = .02 + 2.6 * y ** 1.3; x = s.X1 - .16 * yy ** 2 + .022 * fb(yy * 2.4, z * 2.4, 5) + .014 * np.sin(z * 13 + 1.5 * pn(yy * 2, z)) ; v = np.stack([x, yy, z + s.Z], -1).reshape(-1, 3); w = ss(fb(yy * 1.6 + 3, z * 1.6, 4), -.15, .35); s.wall = poly('wall', v, grid(ny, nz), 'wall', tags=dict(wet=w * .9, salt=ss(w, .1, .3) * ss(w, .7, .4), cav=0 * w), rest=v)
        bx, bf = box(((s.X0 + s.X1) / 2 - .01, .30, s.Z), (s.X1 - s.X0 - .05, .30, 2 * s.HH + 1.6)); poly('back', bx, bf, 'back', False, tags=dict(wet=np.ones(len(bx)), salt=np.zeros(len(bx)), cav=np.zeros(len(bx))))
        # water inside the jar: a body with a soft rippled face
        a, b = np.meshgrid(np.linspace(-3.2, s.X0 + .02, 60), np.linspace(-s.HH - .3, s.HH + .3, 90)); wy = -.02 + .02 * fb(a * 2, b * 2, 3); fv = np.stack([a, wy, b + s.Z], -1).reshape(-1, 3); bk = fv.copy(); bk[:, 1] = 1.2; n0 = len(fv); G_ = grid(60, 90); poly('inwater', fv, G_, 'blue'); m, n = look.new('deepblue'); v_ = coord(n, 'world'); sz = n('ShaderNodeSeparateXYZ'); n.link(v_, sz.inputs[0]); e_ = n('ShaderNodeEmission'); mp = n('ShaderNodeMapping', i={'Scale': (1, 1, .35), 'Rotation': (0, .35, 0)}); n.link(v_, mp.inputs[0]); n.link(n.mix(n.ramp(n.noise(mp.outputs[0], 1.9, 4, .6, .6), .42, .68, 0, .55), n.mix(n.ramp(sz.outputs[2], s.Z - 1.4, s.Z + 1.4), (.004, .045, .13), (.015, .19, .36)), (.12, .50, .68)), e_.inputs[0]); out(n, e_.outputs[0], False); poly('inback', bk, G_, 'deepblue')
        # paths through the gaps between the front grains
        N, K_ = 260, 380; xs, zs = np.linspace(s.X0, s.X1, N), np.linspace(-1.15, 1.15, K_); X_, Zz = np.meshgrid(xs, zs, indexing='ij'); cost = np.ones((N, K_)); fr = s.P[:, 1] < .10
        for p, r in zip(s.P[fr], s.R[fr]): d = np.hypot(X_ - p[0], Zz - p[2]); cost += 30 * ss(d, r * 1.05, r * .55)
        cost += 9 * ss(X_, s.X1 - .07, s.X1 - .03) + 9 * ss(X_, s.X0 + .08, s.X0 + .04)
        s.path = []
        for i, z0 in enumerate(np.linspace(-1.02, 1.02, 15)): a_ = int(np.interp(z0, zs, np.arange(K_))); b_ = int(np.interp(z0 + g.uniform(-.10, .06), zs, np.arange(K_))); q, _ = route_through_array(cost, (0, a_), (N - 1, b_), fully_connected=True, geometric=True); q = np.array(q); cost += 14 * ss(cKDTree(q).query(np.stack(np.meshgrid(np.arange(N), np.arange(K_), indexing='ij'), -1).reshape(-1, 2))[0].reshape(N, K_), 11, 5) * ss(X_, s.X0 + .05, s.X0 + .2); p = np.stack([xs[q[:, 0]], np.full(len(q), 0.), zs[q[:, 1]]], -1); p[:, 0], p[:, 2] = gf(p[:, 0], 3, mode='nearest'), gf(p[:, 2], 3, mode='nearest'); t = cKDTree(s.P[fr][:, [0, 2]]); d, k_ = t.query(p[:, [0, 2]]); cov = ss(d, s.R[fr][k_] * 1.0, s.R[fr][k_] * .55); p[:, 1] = gf(-.012 - .085 * cov, 5, mode='nearest'); s.path.append((p, g.uniform(.0, .22), g.uniform(.017, .029), i))
        s.g = g; s.pa = None; s.dr = None; s.vp = None; s.out_ = [(V(s.X1 + .012, -.01 + .03 * math.sin(i * 2.4), p[-1, 2]), t0, r) for p, t0, r, i in s.path]; ex = [(V(0, y_, z_), g.uniform(.4, 1.0), g.uniform(.022, .080)) for y_, z_ in zip(g.uniform(.10, 1.5, 70), g.uniform(-1.3, 1.3, 70))]; s.ex = [(V(s.X1 - .16 * p[1] ** 2 + .012, p[1], p[2]), t0, r) for p, t0, r in ex]
        s.vm = [ball(f'vap{i}', c, k * .9, .30) for i, (c, k) in enumerate((((.55, .82, 1.0), 1.1), ((1.0, .62, .28), 2.6), ((1.0, .30, .06), 4.5)))]; s.q = g.uniform(0, 1, (620, 6)); area((-1.2, -2.4, s.Z + 1.2), (0, 0, s.Z), 1.2, 62, (1.0, .80, .60)); area((-1.4, -.9, s.Z - .4), (-.5, 0, s.Z), .8, 14, (.45, .75, 1.0)); s.l2 = area((1.7, -1.5, s.Z + 1.0), (.45, .1, s.Z), .5, 34, (1.0, .78, .52))
    def frame(s, t, d):
        s.set(t); t1 = rel('s05', 'החרס') + .10; td, th = rel('s05', 'מתייבשים'), rel('s05', 'לוקחים') - .05; L = []
        for o in (s.pa, s.dr, *(s.vp or [])):
            if o: D.objects.remove(o)
        for p, t0, r, i in s.path:
            u = np.clip((t + .10 - t0) / (t1 - .0), 0, 1); u = u * .75 + .25 * ease(u); n = max(4, int(u * len(p))); q = p[:n]; k = np.linspace(0, 1, n); w = r * (.80 + .30 * np.sin(np.arange(n) * .11 + i * 2 - 5 * t)) * (1 + .25 * np.sin(np.arange(n) * .27 + i)); w[-6:] *= np.array([1.1, 1.2, 1.2, 1.05, .8, .35]) if n > 6 else 1; w = w * (1 - .35 * ease((t - th) / .8)); L.append(tube(q + V(0, 0, s.Z), w, 12))
        s.pa = poly('creep', *merge(L), 'blue'); g_ = lambda t0: ease((t - t1 + .25 - t0) / .55) * (1 - .92 * ease((t - td - .25 - t0 * 1.5) / .95)); P = [(p + V(0, 0, s.Z), r0 * 2.3 * g_(t0)) for p, t0, r0 in s.out_] + [(p + V(0, 0, s.Z), r0 * g_(t0 * .4)) for p, t0, r0 in s.ex]; P = [(p, r) for p, r in P if r > .004]; s.dr = None
        if P: N_ = np.array([(1.0, .12 * 0 + .32 * p[1], 0.0) for p, _ in P]); N_ /= np.linalg.norm(N_, axis=1)[:, None]; s.dr = poly('beads', *domes([p for p, _ in P], N_, [r for _, r in P], tall=.75, sag=.30, k=28, m=14), 'blue')
        # vapour: beads of water lift off, each one takes a spark of heat out of the wall
        A = [[], [], []]; S0 = sphere(10, 7)
        for a, b, c, e, f, h in s.q:
            t0 = td + .10 + 1.5 * a; u = (t - t0) / (.9 + .5 * b)
            if not 0 < u < 1: continue
            i = int(c * len(s.ex + s.out_)) % len(s.ex + s.out_); p0 = (s.ex + s.out_)[i][0]; hot = t0 > th - .25; p = p0 + V(.03 + .62 * u ** .8 * (.5 + e), -.10 * u * f + .10 * math.sin(6 * u + 9 * h) * u, .06 * (f - .5) + .85 * u ** 1.35 * (.5 + .7 * h)) + V(.05 * math.sin(9 * u + 20 * a), 0, 0) * u; r = (.0065 + .0125 * h ** 2) * math.sin(math.pi * min(1, u * 1.02 + .02)) ** .6; A[(2 if h > .55 else 1) if hot and (a * 97 % 1) < .72 else 0].append((S0[0] * r + p + V(0, 0, s.Z), S0[1]))
            if hot and h > .35 and u < .45: w = u / .45; q = p0 + V(-(.55 * f + .10) * (1 - w) ** 1.3, -.12 - .05 * math.sin(3 * w), .10 * (e - .5) * (1 - w)); A[2].append((S0[0] * .013 * (1 - .4 * w) + q + V(0, 0, s.Z), S0[1]))          # the spark on its way through the wall
        s.vp = [poly(f'vp{i}', *merge(q), s.vm[i]) for i, q in enumerate(A) if q]
        for o in s.vp: o.visible_shadow = False
        n = s.GM.node_tree.nodes; n['hot'].outputs[0].default_value = .9 + .25 * math.sin(5 * t); n['cold'].outputs[0].default_value = s.X1 + .30 - (1.75 * ease((t - th + .1) / .85) if t > th - .1 else 0)
        z = s.Z; kcam([(0, V(-.55, -2.55, z + .12), V(-.28, 0, z + .02), 36), (1.30, V(.95, -2.70, z + .10), V(.12, .05, z + .02), 36), (d, V(1.75, -2.55, z - .02), V(.33, .15, z + .08), 35)], t, focus=(0, -.05, z), fstop=1.6, shake=.004)
