# why your voice sounds strange on a recording.  python3 film.py OUT WIDTH SAMPLES JOB/N "shots" [still]
import os, sys, math, json, importlib.util; D9 = os.path.dirname(os.path.abspath(__file__)); R9 = os.path.dirname(D9)
_s = importlib.util.spec_from_file_location('frz', R9 + '/freeze/film.py'); FZ = importlib.util.module_from_spec(_s); sys.modules['frz'] = FZ; _s.loader.exec_module(FZ)
_Q = D9; globals().update({k: v for k, v in vars(FZ).items() if not k.startswith('__')}); D9 = _Q; R9 = os.path.dirname(D9); REG.clear()
WW = json.load(open(D9 + '/words.json')); END = WW[-1][1] + .40
SHOTS = [tuple(q) for q in json.load(open(D9 + '/shots.json'))]
GOLD, BLUE = (1.0, .52, .08), (.12, .55, 1.0)
def matsv(): matsz(); xskin(); emit('scr', (.030, .050, .085), 1.0); emit('bubb', (.03, .42, .27), 1.0); emit('barw', (.90, 1.0, .95), 1.6); emit('bard', (.10, .30, .24), 1.0); emit('ggo', GOLD, 5); emit('gbl', BLUE, 5); emit('avat', (.95, .45, .12), 1.0); plain('phb', (.018, .018, .022), .32, spec=.6); plain('phf', (.20, .20, .22), .3, metal=1)
class Phone9:
    """a phone, screen to -y, origin in its middle, k = scale (1: metres). a voice message with a moving waveform"""
    def __init__(s, k=1.0):
        s.e = link(D.objects.new('phn', None)); w, h = .074, .154; b = lambda c, sz, m, bv=.001: bx(tuple(k * x for x in c), tuple(k * x for x in sz), m, k * bv); L = [b((0, 0, 0), (w, .008, h), 'phf', .004), b((0, -.0042, 0), (w * .965, .001, h * .98), 'phb', .0005), b((0, -.0050, 0), (w * .92, .0006, h * .945), 'scr', .0003), b((.002, -.0056, -.004), (w * .80, .0006, .034), 'bubb', .0003), b((0, -.0056, .062), (w * .92, .0006, .015), 'phb', .0002)]; a = np.linspace(0, 2 * np.pi, 40); L.append(poly('av', np.vstack([np.stack([k * (-.024 + .0075 * np.cos(a)), 0 * a - k * .0062, k * (-.004 + .0075 * np.sin(a))], -1)]), [tuple(range(40))], 'avat')); s.tri = poly('tri', [(k * (-.0268), -k * .0066, k * -.0085), (k * (-.0268), -k * .0066, k * .0005), (k * (-.0195), -k * .0066, k * -.004)], [(0, 1, 2)], 'barw', False); s.pz = [b((-.0258, -.0066, -.004), (.0020, .0004, .0085), 'barw', .0001), b((-.0218, -.0066, -.004), (.0020, .0004, .0085), 'barw', .0001)]; g = np.random.default_rng(3); s.h = .004 + .018 * g.uniform(.1, 1, 22) * np.abs(np.sin(np.linspace(.3, 9, 22))) ** .5; s.k = k; s.bars = [b((-.0125 + .0019 * i, -.0062, -.004), (.0011, .0004, 1.0 * .01), 'bard', .0001) for i in range(22)]; s.dot = poly('dt', *(lambda bb, f: (bb * k * V(.0026, .0008, .0026), f))(*sphere(16, 12)), 'avat'); [setattr(o, 'parent', s.e) for o in L + [s.tri] + s.pz + s.bars + [s.dot]]
    def ui(s, p, on=True, t=0, amp=1.0):
        """p 0..1 how much was played"""
        s.tri.hide_render = on; [setattr(o, 'hide_render', not on) for o in s.pz]
        for i, o in enumerate(s.bars): pl = i / 22 < p; o.data.materials[0] = M['barw' if pl else 'bard']; q = s.h[i] * (1 + (.55 * amp * math.sin(26 * t + 1.7 * i)) * on * math.exp(-abs(i / 22 - p) * 7)); o.scale = (1, 1, max(.15, q / .01)); o.location.z = s.k * -.004 * (1 - q / .01) * 0
        s.dot.location = (s.k * (-.0125 + .0019 * 22 * p), -s.k * .0070, s.k * -.004)
def rings(c, d, t, r0, r1, n, w, mat, sp=1.0, arc=70):
    """sound rings that leave c towards d"""
    L = []; d = V(*d) / np.linalg.norm(d); u = np.cross(d, (0, 0, 1.0)); u /= np.linalg.norm(u); v = np.cross(d, u); a = np.linspace(0, 2 * np.pi, 60)
    for i in range(n): q = (sp * t + i / n) % 1; R_ = r0 + (r1 - r0) * q; th = math.radians(arc) * .5; P = np.asarray(c) + R_ * (math.cos(th) * d + math.sin(th) * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * v)); L.append(tube(P, w * (1 - q) ** .6 * min(1, q * 8), 8)[:2])
    v_, f = merge(L); return poly('rng', v_, f, mat)
class Talk(Shop):
    def man(s, who='dman'): s.shop(); matsv(); g = s.eater(who); s.o = []; return g
    def clr(s): [D.objects.remove(o) for o in s.o]; s.o = []
def talkf(d, base, rate=.115, k0=0): return [(q * rate, {**base, 'jawOpen': (.42, .10, .30, .05, .5, .16)[(q + k0) % 6], 'mouthFunnel': (.0, .4, .1, .5, .0, .2)[(q * 2 + k0) % 6]}) for q in range(int(d / rate) + 2)]
def holdphone(s, g, sd, K, tilt=0.0):
    """phone in the fist in front of the face; K: (t, forward, up)"""
    k = 1 if sd == 'l' else -1; h = g.h / 1.75; Q = []
    for t, fw, up in K: w = g.w((k * .085, -.20 - fw, (1.30 + up) * h)); Q.append((t, w, w + Vector(g.d((k * -.10, .10 + tilt, 1))), g.w((k * .50, -.02, 1.02 * h))))
    g.stick(sd, Q); g.grip(sd, 46, 26); s.ph = Phone9(); s.ph.e.rotation_euler = (0, 0, 0); s.ph.e.location = (0, 0, .055); g.hold(sd, [s.ph.e], 0)
@shot
class v1(Talk):
    """he records a voice message"""
    def build(s): g = s.man(); holdphone(s, g, 'r', [(0, .02, .0), (.9, .03, .01), (3, .02, .0)]); g.face(fkeys(talkf(3, {**CALM, 'mouthSmileLeft': .5, 'mouthSmileRight': .5, 'browInnerUp': .3}))); g.pose([(q * .5, {'head': (3 * (q % 2), 0, 5 * (-1) ** q)}, (0, 0, 0)) for q in range(7)])
    def frame(s, t, d): s.set(t); s.clr(); s.ph.ui(cl(t / d), True, t); m = np.array(s.mo()); s.o.append(rings(m + V(0, -.02, 0), (.15, -1, -.35), t, .01, .20, 4, .0022, 'gbl', 1.6, 60)); take([(0, (m + V(-.75, -1.15, .06), m + V(0, 0, -.03), 38), (m + V(-.45, -.92, .05), m + V(0, 0, -.03), 40))], t, d, 5, .004)
class Desk(Set):
    """the phone, thirty times its size, standing on our table"""
    def desk(s, z=8.2): s.table(); matsv(); s.p = Phone9(100); s.o = []; s.z = z; area((-14, -26, 26), (0, 0, 7), 9, 5200, (1, .86, .70)); area((18, -4, 20), (0, 0, 7), 9, 5200, (.65, .84, 1.0))
    def clr(s): [D.objects.remove(o) for o in s.o]; s.o = []
@shot
class v2(Desk):
    """a finger presses play and the message starts to dance"""
    def build(s): s.desk(); s.h = Hand9(curl=dict(index=(12, 16, 10), middle=(66, 78, 44), ring=(70, 80, 44), pinky=(74, 82, 44), thumb=(30, 26, 30)), d=(-.25, 1, .12), n=(.1, -.12, 1), lv=2); s.h.wrinkle(0, wet=.2)
    def frame(s, t, d):
        s.clr(); a = .52; pr = math.exp(-abs(t - a) * 9); on = t > a; j = .10 * math.sin(40 * t) * on; s.p.e.location = (0, 0, s.z + j); s.p.ui(cl((t - a) / 2.6), on, t, 1.4); f = s.h.J['index'][3]; tgt = V(-2.4, -1.05 - 4.5 * (1 - outq(t / .45)) * 1 - 7 * outq((t - a - .10) / .5), s.z - .4 - 3 * outq((t - a - .1) / .5)); s.h.put(T_(*(tgt - f)))
        if on: s.o.append(rings(V(0, -.8, s.z - .5), (0, -1, .15), t, .5, 11, 4, .13, 'gbl', 1.3, 80))
        take([(0, (V(-7, -24, 12), V(-.5, 0, 7.8), 38), (V(-2, -17, 9.5), V(-.4, 0, 7.8), 40)), (a + .25, (V(6, -20, 9), V(0, 0, 8), 38), (V(2, -17, 8.5), V(0, 0, 8), 38))], t, d, 9, .02)
CRINGE = {**CALM, 'noseSneerLeft': .9, 'noseSneerRight': .9, 'eyeSquintLeft': 1, 'eyeSquintRight': 1, 'browDownLeft': .3, 'browInnerUp': .9, 'mouthStretchLeft': 1, 'mouthStretchRight': 1, 'mouthUpperUpLeft': .6, 'mouthUpperUpRight': .6, 'mouthSmileLeft': 0, 'mouthSmileRight': 0, 'jawOpen': .08}
@shot
class v3(Talk):
    """he hears it and pulls away from the phone"""
    def build(s): g = s.man(); holdphone(s, g, 'r', [(0, .03, .0), (.35, .03, .0), (.75, .16, -.05), (2.4, .18, -.06)]); g.face(fkeys([(0, CALM), (.30, {**CALM, 'browInnerUp': .5}), (.55, CRINGE), (1.1, CRINGE), (1.3, {**CRINGE, 'eyeBlinkLeft': .8, 'eyeBlinkRight': .8}), (1.6, CRINGE), (2.4, CRINGE)])); g.pose([(0, {'head': (6, 0, 0)}, (0, 0, 0)), (.35, {'head': (6, 0, 0)}, (0, 0, 0)), (.70, {'head': (-12, 0, 12), 'neck_01': (-6, 0, 0), 'spine_03': (-5, 0, 0)}, (0, .02, 0)), (1.4, {'head': (-9, 4, 14), 'neck_01': (-6, 0, 0), 'spine_03': (-5, 0, 0)}, (0, .02, 0)), (2.4, {'head': (-10, 0, 10), 'neck_01': (-6, 0, 0), 'spine_03': (-5, 0, 0)}, (0, .02, 0))])
    def frame(s, t, d): s.set(t); s.clr(); s.ph.ui(cl(.3 + t / 4), True, t, 1.3); p = np.array(s.ph.e.matrix_world.translation); m = np.array(s.mo()); s.o.append(rings(p, tuple(m - p), t, .02, .22, 4, .0024, 'gbl', 1.8, 70)); take([(0, (m + V(.55, -1.05, .10), m + V(0, 0, .0), 40), (m + V(.22, -.80, .07), m + V(0, 0, .02), 42))], t, d, 5, .004)
@shot
class v4(Talk):
    """wait, is that me?"""
    def build(s): g = s.man(); holdphone(s, g, 'r', [(0, .16, -.05), (.5, .10, -.02), (1.0, .16, -.05), (1.5, .08, .0), (3.4, .10, .0)]); Q = {**SHOCK, 'jawOpen': .12}; g.face(fkeys([(0, Q), (.35, {**Q, 'jawOpen': .4}), (.55, Q), (.75, {**Q, 'jawOpen': .45, 'mouthFunnel': .3}), (.95, Q), (1.25, {**CRINGE, 'jawOpen': .3}), (1.45, CRINGE), (1.65, {**CRINGE, 'jawOpen': .35}), (1.9, CRINGE), (3.4, Q)])); g.pose([(0, {'head': (0, 0, -8)}, (0, 0, 0)), (.5, {'head': (8, 0, 0)}, (0, 0, 0)), (1.0, {'head': (0, 0, 16)}, (0, 0, 0)), (1.5, {'head': (10, 6, -10)}, (0, 0, 0)), (2.2, {'head': (4, -6, 8)}, (0, 0, 0)), (3.4, {'head': (6, 0, 0)}, (0, 0, 0))])
    def frame(s, t, d): s.set(t); s.clr(); s.ph.ui(cl(.5 + t / 5), True, t, 1.3); m = np.array(s.mo()); e = m + V(0, 0, .05); take([(0, (e + V(-.10, -.95, .02), e, 40), (e + V(0, -.60, .02), e, 40)), (1.05, (e + V(-.70, -.70, .10), e + V(0, 0, -.02), 40), (e + V(-.42, -.70, .06), e + V(0, 0, -.02), 42))], t, d, 5, .004)
class Group(Talk):
    CAST = (('dafm', -.62, .55, 34, 'l'), ('dman', 0, .15, 0, 'r'), ('dold', .62, .55, -34, 'l'))
@shot
class v5(Group):
    """and everybody has been hearing it all along"""
    def build(s):
        s.shop(1.9); matsv(); s.o = []; s.G = []
        for i, (nm, x, y, yw, sd) in enumerate(s.CAST):
            g = Guy(nm, (x, y, 0), yw); s.G.append(g); rest_arm(g, 'l' if sd == 'r' else 'r'); holdphone(s, g, sd, [(q * .4, .05 + .02 * (q % 2), .0) for q in range(12)]); g.ph9 = s.ph; hx = 18 if nm == 'dafm' else 0
            if i == 1: g.face(fkeys([(0, CALM), (.5, Q := {**SHOCK, 'jawOpen': .15}), (1.4, Q), (1.8, CRINGE), (6, CRINGE)])); g.pose([(q * .45, {'head': (4, 0, 24 * (-1) ** (q // 2) * (q > 0))}, (0, 0, 0)) for q in range(12)])
            else: B = {**CALM, **hface.SMILE}; g.face(fkeys([(q * .16, {**B, 'jawOpen': .35 if q % 2 else .12, 'eyeSquintLeft': .6, 'eyeSquintRight': .6}) for q in range(32)])); g.pose([(q * .3, {'neck_01': (0, 0, hx), 'head': (6 + 5 * (q % 2), 0, hx * 1.2 + 3 * (-1) ** q), 'spine_03': (3 * (q % 2), 0, 0)}, (0, 0, -.006 * (q % 2))) for q in range(18)])
        s.mm = s.G[1]
    def frame(s, t, d):
        s.set(t); s.clr(); [g.ph9.ui((t * .3 + .3 * i) % 1, True, t + i, 1.2) for i, g in enumerate(s.G)]
        for i in (0, 2): p = np.array(s.G[i].ph9.e.matrix_world.translation); s.o.append(rings(p, (0, -1, .5), t + .2 * i, .02, .20, 3, .0024, 'gbl', 1.5, 80))
        take([(0, (V(-.4, -1.5, 1.60), V(0, .3, 1.52), 40), (V(.05, -2.0, 1.55), V(0, .35, 1.45), 32)), (1.7, (V(-1.0, -1.05, 1.62), V(-.55, .55, 1.60), 40), (V(-.75, -.85, 1.62), V(-.58, .55, 1.60), 42)), (2.7, (V(.95, -.95, 1.60), V(.58, .55, 1.56), 40), (V(.75, -.75, 1.60), V(.60, .55, 1.56), 42))], t, d, 5, .005)
class Skull(Glassy):
    """glass head with bones that carry the voice"""
    def sk(s):
        s.head(); m, n = look.new('bone'); v = coord(n, 'rest'); lw = n('ShaderNodeLayerWeight', i={'Blend': .4}); c = n.mix(n.noise(v, 30, 5, .65), (.74, .64, .47), (.55, .44, .28)); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .6, 'Specular IOR Level': .35, 'Emission Color': (*GOLD, 1)}); n.link(c, b.inputs['Base Color']); g = n('ShaderNodeValue'); g.name = 'g'; g.outputs[0].default_value = 0; w = n('ShaderNodeTexWave', wave_type='RINGS', rings_direction='SPHERICAL', i={'Scale': 9.0, 'Distortion': .6}); mp = n('ShaderNodeVectorMath', operation='SUBTRACT', i={0: v, 1: (0, -.06, -.12)}); n.link(mp.outputs[0], w.inputs['Vector']); ph = n('ShaderNodeValue'); ph.name = 'ph'; n.link(ph.outputs[0], w.inputs['Phase Offset']); n.link(n.m('MULTIPLY', g.outputs[0], n.m('ADD', .15, n.m('POWER', w.outputs['Fac'], 3.0))), b.inputs['Emission Strength']); bp = n('ShaderNodeBump', i={'Strength': .5, 'Distance': .0012}); n.link(n.noise(v, 120, 4), bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); tr = n('ShaderNodeBsdfTransparent'); x = n('ShaderNodeMixShader'); n.link(n.ramp(lw.outputs['Facing'], .05, .6, .30, 1.0), x.inputs[0]); n.link(tr.outputs[0], x.inputs[1]); n.link(b.outputs[0], x.inputs[2]); kit.out(n, x.outputs[0], False)
        X = s.h.X; b_, f = sphere(120, 80); r = 1 + .02 * fb3(b_ * 3, 3); v_ = b_ * r[:, None] * V(.0735, .0945, .068) + V(0, .001, .004); keep = np.array([v_[list(q)].mean(0)[2] > -.040 for q in f]); f2 = np.asarray(f)[keep] if isinstance(f, np.ndarray) else [q for q, k in zip(f, keep) if k]; o = poly('cran', X(v_), f2, 'bone', rest=v_); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .004; s.bn = [o]
        for sd in (1, -1): J = [(sd * .060, .010, -.052), (sd * .058, .004, -.085), (sd * .050, -.010, -.122), (sd * .034, -.055, -.140), (sd * .015, -.088, -.146), (0, -.094, -.146)]; s.bn += [wire('jaw', J, [.007, .010, .012, .011, .011, .011], 'bone', X, 16, 60)[0], wire('zyg', [(sd * .066, .006, -.046), (sd * .066, -.030, -.050), (sd * .050, -.066, -.052), (sd * .026, -.082, -.046)], [.006, .006, .008, .006], 'bone', X, 12, 40)[0]]
        t9 = np.linspace(0, 1, 90); s.co = []; plain('coch', (.80, .60, .36), .4, (.62, .40, .20), 60, .4, .0005, .45, sss=.4, ssc=.003, emi=GOLD, es=.6)
        for sd in (1, -1): a = t9 * 2 * math.pi * 2.6; rr = .0105 * (1 - .78 * t9); P = np.stack([sd * (.040 - .010 * t9), -.004 + rr * np.cos(a), -.050 + rr * np.sin(a)], -1); s.co.append(wire('coch', P, np.linspace(.0042, .0016, 8), 'coch', X, 16, 140)[0])
        s.mth = V(*X((0, -.112, -.105))); s.ear = V(*X((-.082, .008, -.050))); s.coc = V(*X((-.038, -.004, -.050)))
    def go(s, t, air, bone_):
        s.clr(); setmat_('bone', 'g', bone_); setmat_('bone', 'ph', -26 * t); j = .0007 * bone_ * math.sin(75 * t); [setattr(o, 'location', (j, .6 * j, 0)) for o in s.bn]
        if air > 0:
            s.o.append(rings(s.mth, (-.25, -1, .05), t, .01, .17, 5, .0016 * air, 'gbl', 1.5, 80)); P = path([s.mth + V(-.01, -.02, 0), s.mth + V(-.07, -.05, .015), s.mth + V(-.135, .0, .035), s.ear + V(-.055, -.01, .0), s.ear + V(-.005, 0, 0)]); L = []
            for i in range(9): u = (t * .9 + i / 9) % 1; b, f = sphere(12, 8); L.append((b * .0034 * air * math.sin(math.pi * u) ** .4 + P[int(u * 59)], f))
            v, f = merge(L); s.o.append(poly('ap', v, f, 'gbl'))
        if bone_ > 0: s.o.append(rings(V(*s.h.X((0, -.045, -.125))), (0, .25, 1), t, .01, .13, 5, .0013 * bone_, 'ggo', 1.7, 95))
def setmat_(m, n, v): M[m].node_tree.nodes[n].outputs[0].default_value = float(v)
@shot
class v6(Skull):
    """you hear yourself twice"""
    def build(s): s.sk()
    def frame(s, t, d): O = s.O; s.go(t, cl((t - .25) * 4), .9 * cl((t - 1.25) * 4)); take([(0, (O + V(-.30, -.62, .03), O + V(-.02, -.05, -.05), 42), (O + V(-.48, -.50, .02), O + V(-.03, -.04, -.05), 42))], t, d, 9, .0008)
@shot
class v7(Skull):
    """once through the air"""
    def build(s): s.sk()
    def frame(s, t, d): O = s.O; s.go(t, 1.2, 0); take([(0, (O + V(-.42, -.52, -.02), O + V(-.06, -.09, -.08), 44), (O + V(-.60, -.26, .02), O + V(-.05, -.04, -.05), 44))], t, d, 9, .0008)
@shot
class v8(Skull):
    """once through a secret way: the bones light up from inside"""
    def build(s): s.sk()
    def frame(s, t, d): O = s.O; s.go(t, 0, 2.2 * ease((t - .35) / .7)); take([(0, (O + V(-.16, -.44, -.14), O + V(0, -.05, -.10), 44), (O + V(-.36, -.46, .04), O + V(0, -.03, -.035), 42))], t, d, 9, .0008)
@shot
class v9(Skull):
    """the voice shakes through the bones, straight to the inner ear"""
    def build(s): s.sk()
    def frame(s, t, d): O = s.O; s.go(t, 0, 2.0); c = s.coc; take([(0, (O + V(.02, -.56, .10), O + V(0, -.02, -.03), 42), (O + V(-.30, -.48, .08), O + V(0, -.02, -.03), 44)), (1.75, (O + V(-.52, -.22, .02), c, 44), (c + V(-.24, -.10, .02), c, 48))], t, d, 9, .001)
@shot
class v10(Inside):
    """inside the inner ear: the fluid shakes and the little hairs dance"""
    expo = .2
    def build(s): s.tissue(4.6, 40, 12); s.o = []; plain('hair9', (.90, .66, .30), .35, (.72, .44, .14), 3, .3, .01, .5, sss=.5, ssc=.1, emi=GOLD, es=.25); g = np.random.default_rng(3); s.H = [(x, y, g.uniform(.8, 1.5)) for y in np.linspace(0, 22, 26) for x in np.linspace(-1.9, 1.9, 9)]; area((0, -4, 3.2), (0, 9, -1), 2.5, 1000, (1, .86, .70)); area((0, 14, 3.6), (0, 8, 0), 2, 900, (.55, .75, 1.0)); s.pl = point((0, 4, 1.5), .4, 300, GOLD)
    def frame(s, t, d):
        [D.objects.remove(o) for o in s.o]; s.o = []; L = []
        for x, y, h in s.H: c = s.wx(float(y)); b = .55 * math.sin(13 * t - 1.1 * y + .3 * x); u = np.linspace(0, 1, 6); P = np.stack([x + .10 * b * u, y + b * u ** 1.6, -2.5 + h * u * (1 - .12 * abs(b))], -1) + V(c[0], 0, c[2]); L.append(tube(P, .13 * (1 - .45 * u), 8)[:2])
        v, f = merge(L); s.o.append(poly('hr', v, f, 'hair9')); X, Y = np.meshgrid(np.linspace(-2.3, 2.3, 40), np.linspace(-3, 26, 220)); C = s.wx(Y[:, 0]); Z = -.45 + .34 * np.sin(1.1 * Y - 13 * t) + C[:, 2][:, None]; m9 = poly('mem', np.stack([X + C[:, 0][:, None], Y, Z], -1).reshape(-1, 3), grid(40, 220), 'xs'); s.o.append(m9); s.pl.data.energy = 300 + 300 * abs(math.sin(6.5 * t)); take([(0, (V(-1.2, -3.6, 1.4), V(.3, 5, -.9), 24), (V(.6, .2, .9), V(.5, 9, -.8), 24))], t, d, 8, .03)
@shot
class v11(Set):
    """low sounds, stronger: a bass speaker throws sand"""
    def build(s):
        s.table(); matsv(); plain('conep', (.030, .030, .034), .55, (.018, .018, .020), 6, .5, .02); plain('rubb', (.012, .012, .013), .45, spec=.5); lat([(4.2, 0), (6.2, 0), (6.3, .3), (6.3, 3.0), (6.0, 3.3), (5.4, 3.3), (5.3, 3.0), (4.4, .4)], 'steelm', 110); s.cn = [lat([(0, .55), (.9, .55), (1.4, .35), (1.5, .30), (4.3, 2.35), (4.35, 2.30), (1.5, .1), (0, .1)], 'conep', 110), lat([(4.3, 2.3), (4.55, 2.75), (4.9, 2.95), (5.2, 2.75), (5.35, 2.55), (4.9, 2.6), (4.3, 2.2)], 'rubb', 110)]; g = np.random.default_rng(2); b, f = sphere(8, 6); s.me = poly('gr', b * .085, f, 'ggo'); s.G = [(inst(s.me, (0, 0, -9)), 3.6 * g.uniform(0, 1) ** .5, g.uniform(0, 6.3), g.uniform(.4, 1.0), g.uniform(0, 1)) for _ in range(620)]; area((-14, -26, 26), (0, 0, 3), 9, 5200, (1, .84, .66)); area((18, 6, 20), (0, 0, 3), 9, 6000, (.6, .82, 1.0)); s.pl = point((0, 0, 4.5), .6, 0, GOLD); s.o = []
    def frame(s, t, d):
        [D.objects.remove(o) for o in s.o]; s.o = []; T9 = .44; ph = (t % T9) / T9; k = math.exp(-ph * 5) * math.cos(20 * ph); s.cn[0].location = (0, 0, .55 * k); s.cn[1].scale = (1, 1, 1 + .16 * k); s.pl.data.energy = 900 * math.exp(-ph * 5)
        for o, r, a, h, q in s.G: u = ph * 1.25; zz = 1.0 + .46 * max(0, r - 1.2) + 8.5 * h * u * (1 - u) * (u < 1); rr = r * (1 + .25 * u * h * (1 - u)); o.location = (rr * math.cos(a + .6 * u * q), rr * math.sin(a + .6 * u * q), zz)
        a = np.linspace(0, 2 * np.pi, 90); L = [tube(np.stack([(4.6 + 6 * u) * np.cos(a), (4.6 + 6 * u) * np.sin(a), 0 * a + 3.4 + 1.0 * u], -1), .13 * (1 - u) + .001, 8)[:2] for u in (ph, (ph + .5) % 1)]; v, f = merge(L); s.o.append(poly('wv', v, f, 'ggo')); take([(0, (V(-9, -20, 14), V(0, 0, 2.6), 38), (V(3, -17, 9), V(0, 0, 2.8), 38)), (d * .55, (V(8, -11, 7), V(0, 0, 2.6), 36), (V(3, -11, 5.4), V(0, 0, 3.0), 36))], t, d, 8, .03 + .12 * max(0, k))
@shot
class v12(Shop):
    """in his head he is a radio host"""
    expo = -.05
    def build(s):
        s.shop(); matsv(); g = s.eater(); rest_arm(g, 'r'); B = {**CALM, 'mouthSmileLeft': .7, 'mouthSmileRight': .5, 'browOuterUpLeft': .7, 'eyeSquintLeft': .4, 'eyeSquintRight': .4}; g.face(fkeys(talkf(5, B, .15))); g.pose([(q * .55, {'head': (3 * (q % 2), 0, 7 * (-1) ** q), 'spine_03': (2 * (q % 2), 0, 3 * (-1) ** q)}, (0, 0, 0)) for q in range(10)]); m = np.array(s.mo()); c = m + V(-.03, -.17, -.01); L = [poly('mb', *(lambda b, f: (b * V(.030, .030, .042) + c, f))(*sphere(40, 28)), 'steelm'), poly('mc', *tube(np.array([c + V(0, 0, -.03), c + V(0, 0, -.13)]), .026, 32)[:2], 'phb'), poly('mr', *tube(path([c + V(0, 0, -.12), c + V(-.10, -.04, -.22), c + V(-.34, -.02, -.10), c + V(-.60, .15, -.55)]), .009, 14)[:2], 'steelm')]; s.pf = lat([(.062, 0), (.066, .004), (.070, 0), (.066, -.004), (.062, 0)], 'phb', 60, tuple(c + V(0, .065, 0))); s.pf.rotation_euler = (math.pi / 2, 0, 0); h = V(*g.pt('head', True)); hb = g.rig.pose.bones['head']; e = m + V(0, .115, .085)
        a = np.linspace(-.12, math.pi + .12, 40); hp = [poly('hb', *tube(np.stack([e[0] + .098 * np.cos(a), 0 * a + e[1], e[2] - .015 + .135 * np.sin(a)], -1), .009, 14)[:2], 'phb')] + [poly('hc', *(lambda b, f: (b * V(.024, .042, .048) + V(e[0] + sx * .098, e[1], e[2] - .035), f))(*sphere(36, 24)), 'phb') for sx in (-1, 1)]
        for o in hp: g_ = o.matrix_world.copy(); o.parent = g.rig; o.parent_type = 'BONE'; o.parent_bone = 'head'; bpy.context.view_layer.update(); o.matrix_world = g_
        area(tuple(m + V(-.7, -.5, .5)), tuple(m), .3, 26, (1.0, .45, .12)); s.o = []
    def frame(s, t, d): s.set(t); [D.objects.remove(o) for o in s.o]; s.o = []; m = np.array(s.mo()); s.o.append(rings(m, (-.1, -1, .1), t, .03, .42, 4, .0050, 'ggo', .9, 95)); take([(0, (m + V(.60, -1.15, -.05), m + V(0, 0, .02), 40), (m + V(.30, -.88, -.02), m + V(0, 0, .03), 42)), (1.7, (m + V(-.62, -.80, .02), m + V(0, 0, .02), 42), (m + V(-.44, -.72, .02), m + V(0, 0, .03), 44))], t, d, 5, .004)
@shot
class v13(Skull):
    """on the recording the bone way goes dark; only the air way reaches the phone"""
    def build(s): s.sk(); matsv(); s.ph = Phone9(1.0); s.ph.e.location = tuple(s.O + V(-.14, -.40, -.10)); s.ph.e.rotation_euler = (0, 0, math.radians(200))
    def frame(s, t, d):
        O = s.O; k = 1 if t < .75 else (1 if int(t * 26) % 2 else .2) if t < 1.0 else 0; s.go(t, 0, 2.0 * k); s.ph.ui((t / d), True, t, 1.2); c = V(*s.ph.e.location); P = [s.mth * (1 - u) + (c + V(0, .02, 0)) * u for u in ((t * 1.3 + i / 7) % 1 for i in range(7))]; s.o.append(rings(s.mth, tuple(c - s.mth), t, .02, .27, 6, .0020, 'gbl', 1.2, 34)); b, f = sphere(12, 8); v, f = merge([(b * .0042 + p, f) for p in P]); s.o.append(poly('pp', v, f, 'gbl')); take([(0, (O + V(-.50, -.48, .06), O + V(0, -.05, -.03), 42), (O + V(-.60, -.40, .04), O + V(-.03, -.12, -.05), 40)), (1.65, (O + V(-.62, -.30, .02), O + V(-.06, -.22, -.08), 38), (O + V(-.70, -.22, .0), O + V(-.08, -.24, -.08), 38))], t, d, 9, .0008)
@shot
class v14(Desk):
    """the recording did not lie"""
    def build(s): s.desk()
    def frame(s, t, d): s.clr(); s.p.e.location = (0, 0, s.z); s.p.e.rotation_euler = (0, 0, .30 * math.sin(1.6 * t)); s.p.ui(cl(t / d), True, t, 1.2); s.o.append(rings(V(0, -.8, s.z - .5), (0, -1, .15), t, .5, 9, 3, .10, 'gbl', 1.1, 80)); take([(0, (V(9, -27, 12), V(0, 0, 8), 36), (V(3, -21, 9.5), V(0, 0, 8), 36))], t, d, 9, .02)
@shot
class v15(Group):
    """and they are still his friends"""
    def build(s):
        s.shop(1.9); matsv(); s.G = []
        for i, (nm, x, y, yw) in enumerate((('dafm', -.42, .48, 16), ('dman', 0, .30, 0), ('dold', .42, .48, -16))):
            g = Guy(nm, (x, y, 0), yw); s.G.append(g); h = g.h / 1.75; hx = 18 if nm == 'dafm' else 0; B = {**CALM, **hface.SMILE, 'eyeSquintLeft': .6, 'eyeSquintRight': .6}; g.face(fkeys([(q * .17, {**B, 'jawOpen': (.45 if (q + i) % 2 else .15)}) for q in range(40)])); g.pose([(q * .34, {'neck_01': (0, 0, hx), 'head': (4 * ((q + i) % 2), 6 * (1 - i), hx * 1.2 + 6 * (1 - i) * .5), 'spine_03': (4 * ((q + i) % 2), 0, 3 * (-1) ** q)}, (.008 * (-1) ** q, 0, -.008 * (q % 2))) for q in range(20)])
            if i == 1: rest_arm(g, 'l'); rest_arm(g, 'r')
        a, b, c = s.G
        for g, sd, sg in ((a, 'l', 1), (c, 'r', -1)): p = b.w((-.17 * sg, .02, 1.46 * b.h / 1.75)); g.arm(sd, [(q * .5, Vector(p) + Vector((0, 0, .012 * (q % 2))), Vector((sg, -.15, -.10)), Vector((0, .3, -1)), Vector(p) + Vector((-.2 * sg, .25, -.30))) for q in range(12)]); g.grip(sd, 14, 8); rest_arm(g, 'r' if sd == 'l' else 'l')
    def frame(s, t, d): s.set(t); take([(0, (V(-1.0, -1.35, 1.62), V(0, .4, 1.52), 38), (V(-.15, -1.70, 1.55), V(0, .4, 1.50), 34)), (1.9, (V(.75, -.85, 1.62), V(.06, .35, 1.56), 38), (V(.35, -.95, 1.60), V(0, .35, 1.55), 36))], t, d, 5, .006)
SY.SHOTS[:] = SHOTS
if __name__ == '__main__':
    src = open(R9 + '/sylv/film.py').read(); exec(compile(src[src.index("    O, WD, SMP, job"):].replace('\n    ', '\n')[4:], 'main', 'exec'))
