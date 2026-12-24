# the rest of the film: warm, cryo, chamber, map, drag, ibm, salt, sneeze
from film import *; import film as F
class Warm(Shot):
    """room temperature: everything shakes, the loose atoms run away before the needle gets there"""
    haze = (.050, .022, .008); near, far = 34, 120; key = ((-50, 40, 36), 12, 60000, (1, .55, .22)); rim = ((48, 40, 22), 14, 30000, (1, .36, .14)); st = .28
    def build(s):
        r = np.random.default_rng(4); s.floor([], 0, holes=10); s.r = r; s.ph = r.uniform(0, 6.28, (len(s.P), 3)); s.fr = r.uniform(38, 60, (len(s.P), 3)); s.run = []
        for i in range(9): a = r.uniform(0, 6.28); o = s.xe([(0, 0, 0)], 'r%d' % i, glow=[.9]); s.run.append((o, V((r.uniform(-12, 14), r.uniform(-4, 26), XZ)), V((math.cos(a), math.sin(a), 0)) * r.uniform(9, 20), r.uniform(0, 6))); s.mv.append(o)
        s.needle(); s.tp.data.materials
    def pose(s, d):
        for o, p, v, f in s.run: q = d + .2; o.location = p + v * q * (1 + .3 * math.sin(5 * q + f)) + V((1.1 * math.sin(19 * q + f), 1.1 * math.cos(23 * q + f), abs(1.0 * math.sin(15 * q + f))))
        s.tp.location = V((1 + .35 * math.sin(47 * d), 1 + .35 * math.cos(41 * d), 7.5 + .3 * math.sin(53 * d) - 2 * ss(0, 1.5, d))); s.cam([(0, (15, -27, 11, 1, 3, 6, 32)), (4, (6, -25, 8, 1, 3, 5, 34))], d, .30, (1, 0, 3), .12)
    def extra(s, d): A.setpts(s.fl, s.P + np.sin(s.fr * d + s.ph) * [.24, .24, .20])
def frosty(name, col, rough=.32, z0=0.0, z1=8.0, metal=1.0):
    """metal that disappears under frost toward the cold end"""
    m, n = L.new(name); g = n('ShaderNodeNewGeometry'); p = g.outputs['Position']; z = n('ShaderNodeSeparateXYZ', i={0: p}).outputs[2]; f1 = n.noise(p, 1.3, 8, .68); f2 = n.noise(p, 11, 5, .7); vo = n('ShaderNodeTexVoronoi', i={'Vector': p, 'Scale': 7.0}).outputs[0]; k = n.ramp(n.m('ADD', n.m('SUBTRACT', 1.0, n.ramp(n.m('ADD', z, n.val('warm', 0.0)), z0, z1)), n.m('MULTIPLY', n.m('SUBTRACT', f1, .5), 1.7)), .42, .72); br = n.noise(n('ShaderNodeMapping', i={'Vector': p, 'Scale': (2, 2, 60)}).outputs[0], 1.0, 4, .7)
    pt = n.ramp(n.noise(p, .55, 6, .62), .36, .60); k = n.m('MULTIPLY', k, n.m('ADD', .30, n.m('MULTIPLY', pt, .70)))                                  # bare metal shows between the frost ferns
    cr = n('ShaderNodeTexVoronoi', i={'Vector': p, 'Scale': 26.0}); rc = n('ShaderNodeSeparateXYZ', i={0: cr.outputs['Color']}); gl = n.ramp(rc.outputs[1], .90, .97)                   # single crystal faces that catch the light
    fern = n('ShaderNodeTexVoronoi', i={'Vector': n('ShaderNodeVectorMath', operation='ADD', i={0: p, 1: n('ShaderNodeVectorMath', operation='SCALE', i={0: n('ShaderNodeTexNoise', i={'Vector': p, 'Scale': 1.4, 'Detail': 6.0}).outputs['Color'], 'Scale': 1.6}).outputs[0]}).outputs[0], 'Scale': 2.4}, feature='DISTANCE_TO_EDGE').outputs[0]; vein = n.ramp(fern, .16, .0)
    fc = n.mix(n.ramp(n.m('ADD', n.m('MULTIPLY', f2, .7), n.m('MULTIPLY', vein, .45)), .28, .85), (.10, .20, .28), (.80, .91, .98)); fc = n.mix(gl, fc, (1, 1, 1))
    L.bsdf(n, col=n.mix(k, n.mix(n.ramp(br, .3, .7), tuple(q * .7 for q in col), col), fc), metal=n.m('MULTIPLY', n.m('SUBTRACT', 1.0, k), metal), rough=n.m('SUBTRACT', n.m('ADD', n.m('MULTIPLY', k, .22), n.ramp(br, .3, .7, rough - .08, rough + .08)), n.m('MULTIPLY', gl, .22)), n=n.bump(n.m('ADD', n.m('MULTIPLY', k, n.m('ADD', n.m('ADD', f2, vo), n.m('ADD', n.m('MULTIPLY', vein, .8), n.m('MULTIPLY', rc.outputs[0], .9)))), n.m('MULTIPLY', br, .05)), .8, .09), spec=.6, sss=n.m('MULTIPLY', k, .25)); return m
class Cryo(Shot):
    """a copper cold head wrapped in tube, frost climbing over it, helium fog rolling off, the gauge at 269 below zero. 1 unit = 1 cm"""
    dust = Real.dust; render = Real.render; T = '-269'
    def build(s):
        [bpy.data.objects.remove(l) for l in s.lamps]; A.world(.20, 40, (.006, .030, .024)); r = random.Random(3); s.cu = cu = frosty('cuF', (.72, .28, .12), .28, -1, 11); st = frosty('stF', (.55, .55, .55), .3, -3, 7)
        L.revolve('head', [(.001, -1), (3.4, -1), (3.6, -.8), (3.6, 1.6), (3.4, 1.8), (2.5, 1.9), (2.5, 8.8), (3.3, 8.9), (3.5, 9.1), (3.5, 10.2), (3.3, 10.4), (1.7, 10.5), (1.7, 30)], cu, 160)
        H = [(2.95 * math.cos(a), 2.95 * math.sin(a), 2.35 + .88 * a / (2 * math.pi)) for a in np.linspace(0, 6.92 * 2 * math.pi, 500)]; H = [(5.2, -7.5, 1.7), (4.4, -5, 1.8), (3.7, -2.4, 2.1)] + H + [(3.35, -.25, 8.25), (4.35, .55, 8.35), (5.0, .6, 9.6), (5.15, .55, 12), (5.75, .45, 16), (5.0, .5, 22), (5.3, .5, 36)]; H = np.array(H, float); Kk = np.interp(np.linspace(0, 1, 900), np.r_[0, np.cumsum(np.linalg.norm(np.diff(H, axis=0), axis=1))] / np.linalg.norm(np.diff(H, axis=0), axis=1).sum(), np.arange(len(H))); H = np.stack([np.interp(Kk, np.arange(len(H)), H[:, c]) for c in range(3)], -1); w_ = np.hanning(41); w_ /= w_.sum(); Hp = np.pad(H, ((20, 20), (0, 0)), 'edge'); H = np.stack([np.convolve(Hp[:, c], w_, 'valid') for c in range(3)], -1); L.tube('coil', H, .40, st, 18)
        for z, rr in ((1.85, 3.05), (10.45, 2.9)):
            for a in range(8): c = V((rr * math.cos(a * math.pi / 4 + .2), rr * math.sin(a * math.pi / 4 + .2), z + .18)); L.cyl(c, .36, .42, st, (0, 0, a), 6, .05); L.cyl(c + V((0, 0, .3)), .19, .5, st, seg=20)
        L.revolve('plate', [(.001, -1), (9, -1), (9.3, -1.3), (9.3, -2.2), (9, -2.5), (.001, -2.5)], st, 200); L.box('tb', (0, 20, -3.2), (200, 200, 1.2), L.simple('mat', (.010, .055, .036), .8, 0, .5, 12))
        from mathutils import noise as mn
        V0, F0 = [], []                                                                                     # one ice feather: a stem blade with side blades getting shorter toward the tip
        def blade(p, q, w, up):
            p, q = V(p), V(q); d = (q - p); sd = d.cross(V(up)).normalized() * w; i = len(V0); V0.extend([tuple(p - sd * .5), tuple(p + d * .55 - sd), tuple(q), tuple(p + d * .55 + sd)]); F0.append((i, i + 1, i + 2, i + 3))
        blade((0, 0, 0), (0, 0, 1), .055, (0, 1, 0)); blade((0, 0, 0), (0, 0, 1), .055, (1, 0, 0))
        for i, z in enumerate((.18, .32, .46, .60, .73)): h = .42 * (1 - z * .85); [blade((0, 0, z), (sx * h * .8, 0, z + h * .75), .045, (0, 1, 0)) for sx in (-1, 1)]
        V0, F0 = np.array(V0, float), np.array(F0); MM = []; n_ = 0
        while len(MM) < 9500 and n_ < 90000:
            n_ += 1; a = r.uniform(0, 6.283); k = r.random(); edge = 1.0
            if k < .28: h = r.uniform(-1, 1.75); p = V((3.60 * math.cos(a), 3.60 * math.sin(a), h)); nn = V((math.cos(a), math.sin(a), .25)); edge = 1.5 if h > 1.45 else 1
            elif k < .56: q = 3.6 + 5.5 * math.sqrt(r.random()); p = V((q * math.cos(a), q * math.sin(a), -1.0)); nn = V((.25 * math.cos(a), .25 * math.sin(a), 1)); edge = 1 + .9 * max(0, (q - 8.2) / .9)
            elif k < .68: p = V((9.25 * math.cos(a), 9.25 * math.sin(a), r.uniform(-2.3, -1.15))); nn = V((math.cos(a), math.sin(a), .15)); edge = 1.5
            else: t = r.uniform(0, 5.2) * 6.283; f = r.uniform(-1.2, 1.5); p = V(((2.95 + .39 * math.cos(f)) * math.cos(t), (2.95 + .39 * math.cos(f)) * math.sin(t), 2.35 + .88 * t / 6.283 + .39 * math.sin(f))); nn = V((math.cos(t) * math.cos(f), math.sin(t) * math.cos(f), math.sin(f))); edge = 1.1 - .12 * t / 6.283
            c = .5 + .5 * mn.fractal(p * .55, .6, 2.0, 5)
            if r.random() > (c - .34) * 2.4 * (2.2 if k >= .68 else 1): continue
            z = r.uniform(.10, .42) * (.45 + 1.3 * max(0, c - .3)) * edge * (2.0 if r.random() < .06 else 1); nn = (nn.normalized() + V((r.gauss(0, .38), r.gauss(0, .38), r.gauss(0, .38)))).normalized(); MM.append(M.Translation(p) @ nn.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ M.Rotation(r.uniform(0, 6.28), 4, 'Z') @ M.Diagonal((z, z, z, 1)))
        s.ice, n = L.new('ice'); L.bsdf(n, col=(.80, .92, 1.0), rough=.10, trans=.35, ior=1.31, spec=.7, alpha=n.val('al', 1.0)); s.cold = [s.cu, st]; s.fr = L.scatter('frost', (V0, F0), MM, s.ice)
        B = L.empty('gauge', (2.2, -10.6, 1.0)); g = []; bk = L.simple('case', (.030, .032, .034), .55, 0, .5, 40); g.append(L.box('case', (0, .9, 0), (8.6, 1.8, 4.6), bk, .28, seg=4)); g.append(L.box('bez', (0, -.03, 0), (7.6, .12, 3.6), L.simple('bez', (.008, .010, .010), .25), .05)); on = L.simple('ledB', (.20, .75, 1.0), .4, es=2.2); of = L.simple('ledO', (.018, .026, .032), .5); x = -2.75; S = {'2': 'abged', '6': 'afgedc', '9': 'abcdfg', '-': 'g', '7': 'abc', '1': 'bc', '0': 'abcdef', '8': 'abcdefg', '5': 'afgcd', '3': 'abgcd', '4': 'fgbc'}
        s.dg = []; s.S = S; s.on, s.of = on, of
        for c_ in range(4):
            sg = {}
            for q, (dx, dz, h) in dict(a=(0, 1, 1), g=(0, 0, 1), d=(0, -1, 1), f=(-1, .5, 0), b=(1, .5, 0), e=(-1, -.5, 0), c=(1, -.5, 0)).items(): o = L.box('sg', (x + dx * .58 + dz * .12, -.12, dz * 1.12), (.92 if h else .19, .05, .19 if h else .92), of, .04, (0, .10, 0)); o.material_slots[0].link = 'OBJECT'; sg[q] = o; g.append(o)
            s.dg.append(sg); x += 1.72
        cu_ = bpy.data.curves.new('c', 'FONT'); cu_.body = '°C'; cu_.size = .8; o = bpy.data.objects.new('c', cu_); L.S.collection.objects.link(o); o.location = (3.02, -.12, .72); o.rotation_euler = (math.pi / 2, 0, 0); cu_.materials.append(on); g.append(o)
        for sx in (-1, 1): g += [L.cyl((sx * 3.98, -.04, sz * 1.98), .16, .1, L.simple('scr', (.4, .4, .4), .3, 1.0), (math.pi / 2, 0, 0), 20, .02) for sz in (-1, 1)]
        for k in g: k.parent = B
        B.rotation_euler = (-.10, 0, -.16); s.B = B; s.F = [];
        def fogm():
            m, n = L.new('fog'); o = n('ShaderNodeTexCoord'); u = o.outputs['Object']; q = n('ShaderNodeVectorMath', operation='LENGTH', i={0: u}).outputs['Value']; w = n.noise(n('ShaderNodeVectorMath', operation='ADD', i={0: u, 1: n('ShaderNodeCombineXYZ', i={0: n('ShaderNodeObjectInfo').outputs['Random'], 1: n.val('flow'), 2: 0.0}).outputs[0]}).outputs[0], 1.6, 7, .62, .5); a = n.m('MULTIPLY', n.m('MULTIPLY', n.ramp(q, 1.0, .15), n.ramp(w, .42, .74)), .62); t = n('ShaderNodeBsdfTransparent'); e = n('ShaderNodeBsdfTranslucent', i={'Color': (.80, .92, 1)}); e2 = n('ShaderNodeBsdfDiffuse', i={'Color': (.80, .92, 1)}); ad = n('ShaderNodeMixShader', i={0: .5}); n.l.new(e.outputs[0], ad.inputs[1]); n.l.new(e2.outputs[0], ad.inputs[2]); mx = n('ShaderNodeMixShader', i={0: a}); n.l.new(t.outputs[0], mx.inputs[1]); n.l.new(ad.outputs[0], mx.inputs[2]); n.l.new(mx.outputs[0], n('ShaderNodeOutputMaterial').inputs[0]); s.fm = m; return m
        fm = fogm(); s.fog = []
        for i in range(26): a = r.uniform(0, 6.283); q = r.uniform(3.8, 11); o = L.mesh('fg', [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], fm); z = r.uniform(2.0, 4.6); o.scale = (z, z * .55, 1); s.fog.append((o, a, q, r.uniform(-1.4, .4), r.uniform(0, 6)))
        L.area((-16, 10, 18), (0, 0, 4), 4, 5200, (1, .62, .30)); L.area((18, 12, 9), (0, 0, 3), 6, 3600, (.35, .70, 1)); L.area((-4, -26, 16), (0, 0, 3), 9, 900, (.85, .95, 1)); L.area((-22, 9, 3.2), (0, 0, .2), 2.2, 3000, (.72, .90, 1)); L.area((-13, -12, 9), (-2, -1, 0), 1.2, 620, (.92, .97, 1))
    def pose(s, d):
        s.cam([(0, (-10, -36, 13, 1.3, 0, 5.8, 33)), (4, (-3.5, -33, 8.5, 1.4, 0, 5.0, 34))], d, .14, (3.0, -10.6, 1.2), .05); c = L.S.camera
        for o, a, q, z, f in s.fog: aa = a + .10 * d; o.location = ((q + .5 * d) * math.cos(aa), (q + .5 * d) * math.sin(aa) - 2, z + .25 * math.sin(d + f)); o.rotation_euler = c.rotation_euler
        s.fm.node_tree.nodes['flow'].outputs[0].default_value = .22 * d; u = ss(.3, 3.0, d); v = round(22 - 291 * (1 - (1 - u) ** 1.6)); tx = str(v).rjust(4)
        for ch, sg in zip(tx, s.dg): [setattr(o.material_slots[0], 'material', s.on if ch != ' ' and q in s.S[ch] else s.of) for q, o in sg.items()]
        for m in s.cold: m.node_tree.nodes['warm'].outputs[0].default_value = 15 * (1 - ss(.3, 2.9, d))
        s.ice.node_tree.nodes['al'].outputs[0].default_value = ss(1.4, 3.0, d); s.fr.location.z = -500 if d < 1.4 else 0
def soft(p, k=3):
    """corner cutting: a pressed steel shoulder has no facets"""
    p = np.array(p, float)
    for _ in range(k): p = np.vstack([p[:1], np.stack([p[:-1] * .75 + p[1:] * .25, p[:-1] * .25 + p[1:] * .75], 1).reshape(-1, 2), p[-1:]])
    return p.tolist()
class Chamber(Shot):
    """the steel vacuum chamber: flanges, bolts, a glowing window, a pump. 1 unit = 1 cm"""
    dust = Real.dust; render = Real.render
    def build(s):
        [bpy.data.objects.remove(l) for l in s.lamps]; A.world(.42, 200, (.006, .028, .022)); m, n = L.new('ss'); o = n('ShaderNodeNewGeometry').outputs['Position']; b1 = n.noise(n('ShaderNodeMapping', i={'Vector': o, 'Scale': (1.2, 1.2, 26)}).outputs[0], 1.0, 6, .7); b2 = n.noise(o, .22, 6, .62); b3 = n.noise(o, 3.2, 6, .7); L.bsdf(n, col=n.mix(n.m('MULTIPLY', n.ramp(b3, .52, .72), .35), n.mix(n.ramp(b2, .35, .65), (.40, .40, .40), (.62, .61, .59)), (.20, .17, .14)), metal=1.0, rough=n.m('ADD', n.ramp(b1, .3, .7, .16, .30), n.m('MULTIPLY', n.ramp(b2, .45, .7), .14)), n=n.bump(n.m('ADD', b1, n.m('MULTIPLY', b3, .4)), .10, .03)); bt = L.simple('bolt', (.30, .29, .28), .32, 1.0, .3, 30); weld = L.simple('weld', (.24, .20, .17), .42, 1.0, .9, 5); r = random.Random(2)
        def port(c, ax, R, ln, glass=False, blank=True, nb=None):
            ax = V(ax).normalized(); Q = M.Translation(V(c)) @ ax.to_track_quat('Z', 'Y').to_matrix().to_4x4(); ob = []; nb = nb or max(6, int(R * 2.6) // 2 * 2); Rf = R * 1.42; ob.append(L.revolve('neck', [(R, -6), (R, ln), (R + .02, ln)], m, 120)); a = np.linspace(0, 2 * np.pi, 200); 
            for k in range(2 if blank or glass else 1): z = ln + k * 1.75; ob.append(L.revolve('fl', [(R * .98, z), (Rf - .12, z), (Rf, z + .12), (Rf, z + .62), (Rf - .16, z + .70), (Rf - .16, z + .84), (Rf, z + .92), (Rf, z + 1.52), (Rf - .12, z + 1.64), (R * .98 if (glass or k == 0) else .001, z + 1.64)], m, 160))
            zt = ln + (3.4 if (blank or glass) else 1.64)
            for i in range(nb): q = 2 * math.pi * i / nb + .1; h = L.cyl(((R * 1.21) * math.cos(q), (R * 1.21) * math.sin(q), zt + .30), .42, .62, bt, (0, 0, r.uniform(0, 1)), 12, .05); ob.append(h); ob.append(L.cyl(((R * 1.21) * math.cos(q), (R * 1.21) * math.sin(q), zt + .52), .22, .3, L.simple('hx', (.01, .01, .01), .7), (0, 0, r.uniform(0, 1)), 6)); ob.append(L.cyl(((R * 1.21) * math.cos(q), (R * 1.21) * math.sin(q), ln - .35), .40, .6, bt, (0, 0, r.uniform(0, 1)), 6, .04))
            if glass:
                ob.append(L.revolve('ring', [(R * .98, zt - .3), (R * .90, zt - .35), (R * .86, zt - .9), (R * .86, zt - 3)], bt, 120)); gm, gn = L.new('gl%f' % R); gb = L.bsdf(gn, col=(.9, 1, .97), rough=.02, trans=1.0, ior=1.45); ob.append(L.cyl((0, 0, zt - .75), R * .87, .5, gm, seg=96))
            for k in ob: k.matrix_world = Q @ k.matrix_basis
            return ob
        L.revolve('body', soft([(.001, -9.5), (8.2, -9.5), (9.6, -8.9), (10.3, -7.5), (10.4, -6), (10.4, 7), (10.1, 9), (8.8, 11), (6.5, 12.2), (5.6, 12.4)]), m, 220); L.torus((0, 0, -6.2), 10.42, .22, weld, seg=160, rs=10); L.torus((0, 0, 7.1), 10.42, .22, weld, seg=160, rs=10)
        port((0, 0, 9), (0, 0, 1), 5.5, 5.5); port((0, -5, 0), (.0, -1, .06), 5.0, 8.2, True); port((5, -2, 1.2), (1, -.42, .1), 3.0, 10); port((-5, -2, 2.0), (-1, -.5, .22), 2.6, 10.5); port((-4, -4, -4.4), (-.62, -1, -.12), 1.5, 9.2); port((4, -5, 6.0), (.62, -1, .62), 1.8, 8.4, True); port((5, -4, -4.6), (.8, -1, -.2), 1.6, 9)
        L.revolve('turbo', [(5.2, -26), (5.8, -26), (6, -25.5), (6, -13), (7.6, -12.8), (7.7, -12.6), (7.7, -11.2), (7.5, -11), (6, -10.8), (6, -9)], L.simple('turboB', (.02, .07, .12), .4, .3, .3, 6), 160); [L.torus((0, 0, z), 6.0, .22, L.simple('fin', (.05, .05, .055), .5, .7), seg=120, rs=8) for z in np.arange(-24.5, -14, 1.0)]
        for k, (p, q) in enumerate((((-9, -13, 5), (-15, -4, -12)), ((14, -9, 3.5), (19, 2, -14)))): P = [V(p).lerp(V(q), u) + V((0, -3 * math.sin(math.pi * u), -4 * math.sin(math.pi * u))) for u in np.linspace(0, 1, 60)]; L.tube('cab', P, .45 if k else .30, L.simple('cab%d' % k, ((.012, .012, .013), (.40, .12, .02))[k], .6, 0, .4, 8), 14)
        s.in_ = L.simple('glowI', (1, .34, .06), .5, es=60.0); L.cyl((0, -5.5, .2), 1.0, 7, m, seg=48, r2=.05).matrix_world = M.Translation((0, -12.6, 3.4)) @ M.Rotation(math.pi, 4, 'X'); L.cyl((0, -12.4, -2.4), 2.9, .8, L.simple('cuS', (.7, .28, .12), .3, 1.0, .2, 8), seg=64, bev=.1); L.ball((0, -12.6, -.98), .13, s.in_); l = bpy.data.lights.new('p', 'POINT'); l.energy = 1500; l.color = (1, .42, .14); l.shadow_soft_size = .4; o = bpy.data.objects.new('p', l); L.S.collection.objects.link(o); o.location = (2.9, -13.4, 2.2); o.visible_camera = o.visible_transmission = False; s.lt = l
        L.box('tb', (0, 20, -30), (300, 300, 2), L.simple('mat', (.010, .055, .036), .8, 0, .5, 12)); L.area((-34, 6, 34), (0, 0, 0), 8, 42000, (1, .62, .32)); L.area((38, 8, 16), (0, 0, 0), 10, 15000, (.34, .68, 1)); L.area((0, -50, 30), (0, 0, 0), 26, 3000, (.9, .97, 1))
    def pose(s, d): s.cam([(0, (-24, -70, 24, 0, -4, 0.5, 33)), (4, (7, -58, 9, 0, -4, .4, 34))], d, .16, (0, -16, 0), .06)
class Map(Shot):
    """the needle scans line by line; the little current jumps over every atom and the lines pile up into a map"""
    near, far = 48, 150; key = ((-46, 44, 34), 10, 40000, (1, .62, .30)); st = .28
    def build(s):
        s.at = np.array([(-7, -1, XZ), (-3, -1, XZ), (-3, 3, XZ), (5, 1, XZ), (9, 11, XZ), (-9, 11, XZ), (1, 15, XZ), (13, 21, XZ), (-13, 23, XZ)]); s.floor(s.at, .22, nx=44, holes=8, seed=8); s.xe(s.at, 'xm', glow=np.full(len(s.at), .55)); s.needle(h=44); s.ln = []; g, n = L.new('trace'); z = n('ShaderNodeSeparateXYZ', i={0: n('ShaderNodeNewGeometry').outputs['Position']}).outputs[2]; k = n.ramp(z, 4.6, 7.6); L.bsdf(n, col=(.01, .02, .02), rough=.5, ec=n.mix(n.ramp(k, .0, .55), (.02, .55, .60), n.mix(n.ramp(k, .5, 1.0), (.25, 1.0, .55), (1.0, .42, .05))), es=n.m('ADD', 1.3, n.m('MULTIPLY', k, 3.0))); s.tm = g; s.sp = L.simple('spark', (.45, .85, 1.0), .5, es=30.0); s.lt = L.area((0, 0, 0), (0, 0, -1), 1.0, 40, (.4, .85, 1))
    def h(s, x, y): z = 4.5 + .16 * math.cos(math.pi * x) * math.cos(math.pi * y); return z + sum(2.7 * math.exp(-((x - a) ** 2 + (y - b) ** 2) / 3.6) for a, b, _ in s.at)
    X = 13; Y0 = -5; DY = .8; TL = .75
    def tpos(s, d): q = max(0, d + 9.0) / s.TL; k = int(q); u = q - k; u = u + .06 * -math.sin(2 * math.pi * u); x = -s.X + 2 * s.X * (u if k % 2 == 0 else 1 - u); return x, s.Y0 + s.DY * k, k
    def pose(s, d): x, y, k = s.tpos(d); s.tp.location = (x, y, s.h(x, y) + 1.0); s.cam([(0, (17, -36, 26, 0, 7, 3, 32)), (4, (-4, -38, 22, 0, 8, 3.5, 34))], d, .28, (x * .3, y, 5), .05); s.pt = (x, y)
    def extra(s, d):
        for o in s.ln: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        s.ln = []; x, y, k = s.tpos(d)
        for j in range(k + 1):
            a, b = -s.X, s.X
            if j == k: a, b = (a, x) if k % 2 == 0 else (x, b)
            if b - a < .3: continue
            yy = s.Y0 + s.DY * j; s.ln.append(L.tube('ln', [(q, yy, s.h(q, yy) + .1) for q in np.arange(a, b, .22)], .085, s.tm, 6))
        z = s.h(x, y); r = random.Random(int(d * 30)); P = [V((x + r.gauss(0, .10) * (0 < i < 7), y + r.gauss(0, .10) * (0 < i < 7), z + .05 - (z - 1.0) * i / 7 * .55)) for i in range(8)]; s.ln.append(L.tube('sp', P, .05, s.sp, 6)); s.lt.location = (x, y, z)
class Drag(Lift):
    """the atom sticks to the tip and slides over the bumps into its place in the row"""
    near, far = 38, 130
    def build(s):
        s.row = [(1 + 4 * k, 9, XZ) for k in range(-3, 2)]; s.x0 = V((-11, -9, XZ)); s.tgt = V((9, 9, XZ)); s.floor(s.row, .5, holes=6, seed=12); s.xo = s.xe(s.row, 'xo'); s.x = s.xe([(0, 0, 0)], 'x1'); s.mv.append(s.x); s.needle(); s.gl = L.area((0, 0, 0), (0, 0, -1), 1.2, 90, (1, .40, .10))
    def path(s, d): u = ease(d / 2.3); p = s.x0.lerp(s.tgt, u); p.z = XZ + .42 * (1 - abs(math.cos(math.pi * (p.x - 1) / 2) * math.cos(math.pi * (p.y - 1) / 2))); return p
    def pose(s, d): p = s.path(d); s.x.location = p; s.tp.location = p + V((-.35 * (d < 2.3), 0, XR + .9 + 12 * ss(2.4, 3.3, d))); s.gl.location = p - V((0, 0, XR + .05)); s.cam([(0, (-6, -30, 11, -8, 2, 5, 32)), (2.3, (10, -22, 8.5, 5, 7, 4, 34)), (3.3, (12, -22, 10, 4, 8, 5, 34))], d, .34, p)
    def extra(s, d):
        w = A.waves(s.P, np.vstack([s.row, [s.path(d)[:]]]), amp=.5); u = np.linspace(0, ease(d / 2.3), 60)[:, None]; Q = np.array(s.x0[:2]) * (1 - u) + np.array(s.tgt[:2]) * u; dd = np.min(np.hypot(s.P[:, 0:1] - Q[:, 0], s.P[:, 1:2] - Q[:, 1]), 1); A.setpts(s.fl, s.P, wv=np.maximum(w, .85 * np.exp(-(dd / 1.3) ** 2)) * s.top)
class Ibm(Name):
    """1989: the 35 xenon atoms of the real picture, on nickel"""
    W = 'IBM'; near, far = 115, 230; key = ((-56, 50, 40), 10, 120000, (1, .62, .30)); rim = ((60, 40, 24), 12, 70000, (.25, .62, 1))
    def build(s): f = A.word; A.word = lambda w: f(w, rtl=False); super().build(); A.word = f; s.pool.data.size = 40; assert len(s.wd) == 35
    def pose(s, d): super().pose(d); s.cam([(0, (-26, -66, 36, -14, 0, 4, 32)), (1.15, (-9, -88, 52, -1.5, 3, 1, 32)), (2.3, (4, -92, 60, 0, 3, 0, 32))], d, .25, (0, 0, 2))
class Salt(Shot):
    """one grain of table salt, as big as a room. 1 unit = 0.05 mm"""
    dust = Real.dust; render = Real.render
    def build(s):
        [bpy.data.objects.remove(l) for l in s.lamps]; A.world(.5, 150, (.007, .030, .024)); r = random.Random(12); m, n = L.new('salt'); o = n.obj(); f = n.noise(o, .9, 8, .7); v = n('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE', i={'Vector': n('ShaderNodeVectorMath', operation='ADD', i={0: o, 1: n('ShaderNodeTexNoise', i={'Vector': o, 'Scale': 1.2}).outputs[1]}).outputs[0], 'Scale': .5}).outputs[0]; milk = n.ramp(f, .45, .70); L.bsdf(n, col=(.96, .97, .97), rough=n.ramp(f, .3, .7, .06, .34), trans=n.m('SUBTRACT', .94, n.m('MULTIPLY', milk, .45)), ior=1.54, n=n.bump(n.m('ADD', n.m('MULTIPLY', f, .8), n.ramp(v, .03, .0)), .35, .08)); s.g = []
        def grain(c, a, rot, k=7):
            o = L.box('g', c, (a, a * r.uniform(.85, 1.05), a * r.uniform(.85, 1.05)), m, a * .05, rot, 3)
            for _ in range(k):
                d_ = V((r.choice((-1, 1)), r.choice((-1, 1)), r.choice((-1, 1)))); e = d_ * a * .5; e[r.randrange(3)] *= r.uniform(-.8, .8); q = L.box('ct', (0, 0, 0), (a * r.uniform(.10, .34),) * 3, m); q.matrix_world = M.Translation(V(c)) @ o.rotation_euler.to_matrix().to_4x4() @ M.Translation(e) @ M.Rotation(r.uniform(-.25, .25), 4, 'Z') @ M.Rotation(r.uniform(-.25, .25), 4, 'X'); q.hide_render = True; b = o.modifiers.new('c', 'BOOLEAN'); b.object = q; b.operation = 'DIFFERENCE'; b.solver = 'EXACT'
            for _ in range(int(9 * (a > 6))): z = r.uniform(.12, .5); L.ball(tuple(V(c) + o.rotation_euler.to_matrix() @ V([r.uniform(-.38, .38) * a for _ in range(3)])), (z, z * r.uniform(.5, 1), z * .5), L.simple('brine', (.5, .6, .6), .2, 0, 0, 5, .2, .8), 12)
            return o
        grain((0, 0, 5.0), 10, (.0, .0, 1.02), 11); [grain((x, y, a * .5), a, (0, 0, r.uniform(0, 1.5)), 4) for x, y, a in ((-13, 9, 6.5), (12, 13, 7.5), (10, -5, 3.4), (-9, -4, 2.2), (-3, 19, 8), (22, 24, 9), (-24, 22, 8))]
        MM = []; T = (np.array([(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], float) * .5, np.array([(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]))
        for _ in range(500): z = r.uniform(.1, .5) * (2 if r.random() < .08 else 1); MM.append(M.Translation((r.uniform(-30, 30), r.uniform(-18, 50), z * .5)) @ M.Rotation(r.uniform(0, 3), 4, 'Z') @ M.Diagonal((z, z, z, 1)))
        sc = L.scatter('crumb', T, MM, m); [setattr(p, 'use_smooth', False) for p in sc.data.polygons]; w, n = L.new('cloth'); o = n.obj(); sx = n('ShaderNodeSeparateXYZ', i={0: o}); wv = lambda a, b: n.m('ABSOLUTE', n.m('SINE', n.m('ADD', n.m('MULTIPLY', a, 1.1), n.m('MULTIPLY', n.noise(o, .3, 3), 2.0)))); h = n.m('MAXIMUM', n.m('MULTIPLY', wv(sx.outputs[0], 0), n.m('GREATER_THAN', n.m('SINE', n.m('MULTIPLY', sx.outputs[1], 1.1)), 0)), n.m('MULTIPLY', wv(sx.outputs[1], 0), n.m('LESS_THAN', n.m('SINE', n.m('MULTIPLY', sx.outputs[1], 1.1)), 0))); fb = n.noise(n('ShaderNodeMapping', i={'Vector': o, 'Scale': (9, 1.5, 1)}).outputs[0], 1.0, 6, .75)
        q, wn = L.new('wood'); o = wn.obj(); gr = wn.noise(wn('ShaderNodeMapping', i={'Vector': o, 'Scale': (.06, 1.4, 1)}).outputs[0], 1.0, 8, .7, .5); fi = wn.noise(wn('ShaderNodeMapping', i={'Vector': o, 'Scale': (.5, 9, 1)}).outputs[0], 1.0, 6, .7); L.bsdf(wn, col=wn.mix(wn.ramp(gr, .3, .7), (.035, .013, .005), wn.mix(wn.ramp(fi, .3, .7), (.13, .055, .020), (.22, .10, .040))), rough=.62, n=wn.bump(wn.m('ADD', gr, wn.m('MULTIPLY', fi, .5)), .6, .35)); L.box('tb', (0, 60, -1), (400, 400, 2), q)
        L.area((-22, 26, 20), (0, 0, 4), 6, 14000, (1, .62, .28)); L.area((24, 22, 12), (0, 0, 4), 7, 9000, (.35, .70, 1)); L.area((-4, -34, 24), (0, 0, 3), 12, 2200, (.95, .98, 1))
    def pose(s, d): s.cam([(0, (-12, -36, 15, 0, 0, 5.5, 34)), (4, (9, -27, 8, 0, 0, 5.0, 36))], d, .30, (0, -4, 5), .06)
class Sneeze(Name):
    """one sneeze from the right and the name is gone"""
    near, far = 78, 170
    def build(s): super().build(); r = np.random.default_rng(6); s.tp.hide_render = True; s.xw.hide_render = True; s.x.hide_render = True; s.at = [(s.xe([(0, 0, 0)], 'n%d' % i, glow=[1.05]), V(p), V((-r.uniform(26, 70), r.uniform(-34, 26), r.uniform(5, 38))), .02 * (20 - p[0]) * .35) for i, p in enumerate(s.wd)]; s.mv += [q[0] for q in s.at]; s.dr = r.uniform(0, 1, (900, 3)); s.wet = A.cloud('drops', s.dr * 0 + [0, 0, -99], dict(sc=r.uniform(.05, .42, 900) ** 1.3), 1.0, L.simple('drop', (.6, .8, .85), .05, 0, 0, 5, .1, .9, .5), 2)
    HIT = .75
    def pose(s, d):
        for o, p, v, dl in s.at: q = max(0, d - s.HIT - dl); o.location = p + v * (q * 1.4) / (1 + .55 * q) - V((0, 0, 6 * q * q)); o.location.z = max(o.location.z, XZ)
        k = math.exp(-3.2 * max(0, d - s.HIT)) * (d > s.HIT); s.cam([(0, (3, -74, 50, .5, 1, 0, 33)), (.7, (2, -72, 48, .5, 1, 0, 33)), (2.5, (-3, -66, 36, -6, 2, 5, 32))], d, .25, (0, 0, 2), .05 + 1.3 * k)
    def extra(s, d): s.pool.data.energy = 5000 * (1 - ss(s.HIT, s.HIT + .3, d)); q = max(0, d - s.HIT + .12); u = s.dr; P = np.stack([52 - (70 + 90 * u[:, 0]) * q / (1 + .8 * q), (u[:, 1] - .5) * (12 + 70 * q) + 2, 7 + (u[:, 2] - .35) * (10 + 40 * q) - 5 * q * q], -1); A.setpts(s.wet, P if q > 0 else P * 0 - 99); w = A.waves(s.P, s.wd, amp=.4 * (1 - ss(s.HIT, s.HIT + .4, d))); A.setpts(s.fl, s.P + (np.sin(s.P * 9 + 60 * d) * .22 * math.exp(-3 * q) if q > 0 else 0), wv=w * s.top)
F.CLS.update(warm=Warm, cryo=Cryo, chamber=Chamber, map=Map, drag=Drag, ibm=Ibm, salt=Salt, sneeze=Sneeze)
