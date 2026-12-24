# the other shots of "six handshakes" (runs inside film67.py)
from film import wrists, tilt
class Walk:
    """motion-captured walk; forward = -y of the root"""
    def __init__(s, g, d, f0=12, k=1.0):
        import hmotion; s.H = [o for o in D.objects if o.type in ('MESH', 'CURVES') and not o.hide_viewport]; [setattr(o, 'hide_viewport', True) for o in s.H]; [q.constraints.remove(c) for q in g.pb for c in list(q.constraints)]; n = int(120 * (d + .3)); hmotion.apply_bvh(g.rig, R1 + '/humans/mocap/16_15.bvh', frame_start=1, fps=30, src_start=f0, src_end=f0 + n, in_place=True, yaw=0); wrists(g, int(d * 30) + 8); [tilt(g, b_, (a_, 0, 0), int(d * 30) + 8) for b_, a_ in (('neck_01', -7), ('head', -13))]; [setattr(o, 'hide_viewport', False) for o in s.H]; s.g = g; s.root = link(D.objects.new('walk', None)); g.rig.parent = s.root
    def go(s, p, yaw): s.root.location = p; s.root.rotation_euler = (0, 0, math.radians(yaw))
def chest(g, fw=.16, up=.11):
    q = g.rig.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = q.matrix_world; b = q.pose.bones['spine_03']; p = m @ b.head; y = (m.to_3x3() @ Vector((0, -1, 0))).normalized(); return V(*(p + y * fw + UP * up * g.h / 1.2))
def glow(nm, col, es, al=1.0):
    m, n = look.new(nm); e = n('ShaderNodeEmission', i={'Color': (*col, 1), 'Strength': es}); tr = n('ShaderNodeBsdfTransparent'); x = n('ShaderNodeMixShader', i={0: al}); n.link(tr.outputs[0], x.inputs[1]); n.link(e.outputs[0], x.inputs[2]); out(n, x.outputs[0], False)
class Threads:
    """golden threads of light that run from person to person"""
    def __init__(s, links, r=.0017): 'gold' in M or (glow('gold', (1.0, .62, .16), 14), glow('halo', (1.0, .55, .12), 1.2, .10), glow('spark', (1.0, .82, .45), 30)); s.L = links; s.r = r; s.fwd = V(0, 0, 0); s.T = [(poly('th', *tube(np.array([[0, 0, i * .01] for i in range(24)]), r, 8)[:2], 'gold'), poly('hl', *tube(np.array([[0, 0, i * .01] for i in range(24)]), r * 5, 10)[:2], 'halo')) for _ in links]; s.B = [poly('sp', *_ball(.009), 'spark') for _ in links]
    def go(s, P, t):
        """P: place of each person; every link = (a, b, start, duration)"""
        for (a, b, t0, du), (o, h), bl in zip(s.L, s.T, s.B):
            k = ease((t - t0) / du); on = t > t0; u = np.linspace(0, max(k, .02), 24)[:, None]; A, B = P[a], P[b]; Q = A * (1 - u) + B * u; Q = Q + s.fwd * (4 * .13 * u * (1 - u)); Q[:, 2] -= (4 * .05 * (u * (1 - u)))[:, 0] - .010 * np.sin(u[:, 0] * 9 - 9 * t)
            for ob, r in ((o, s.r * (1 + .35 * math.sin(7 * t + a))), (h, s.r * 5)): v = tube(Q, r, len(ob.data.vertices) // 24 if len(ob.data.vertices) % 24 == 0 else (8 if ob is o else 10))[0]; ob.data.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()) if len(v) == len(ob.data.vertices) else None; ob.data.update(); ob.location = (0, 0, 0) if on else (0, 0, -50)
            bl.location = Q[-1] if on and k < 1 else ((A * (1 - (q := (t * .9 + a * .37) % 1)) + B * q - V(0, 0, .2 * q * (1 - q))) if on else (0, 0, -50))
def _ball(r, n=14): a = np.linspace(0, math.pi, n); return tube(np.stack([0 * a, 0 * a, -r * np.cos(a)], -1), list(r * np.sin(a) + 1e-5), 16)[:2]
@shot
class s02(St):
    """all kinds of people come towards us down the street, the letter flies over them; on "all of us" a golden thread runs from heart to heart"""
    def build(s):
        s.sun = street(ground=True); s.f, s.r = az(112), az(22); W = [('hlady', -.34, 3.0, 0), ('dafm', .42, 3.25, 37), ('girl', .06, 2.55, 60), ('hgent', -.86, 3.95, 20), ('hasw', .04, 4.15, 75), ('hcas', .92, 4.30, 50), ('dred', -.38, 5.1, 90), ('dold', .50, 5.35, 10), ('dafw', -1.25, 5.6, 33), ('dman', .10, 6.4, 66)]; s.W = []; T = time.time()
        for i, (nm, x, y, f0) in enumerate(W): g = Guy(nm, (0, 0, 0), 0, seed=i + 1); q = Walk(g, 2.9, 12 + f0); g.face([(0, WARMF if i % 2 == 0 else CALM), (1.1 + .13 * i, WARMF if i % 2 == 0 else CALM), (1.18 + .13 * i, BLINK(CALM)), (1.27 + .13 * i, WARMF)]); s.W.append((q, x, y, i)); print(nm, f'{time.time() - T:.1f}', flush=True)
        s.th = Threads([(2, 0, 1.55, .35), (2, 1, 1.62, .35), (0, 3, 1.85, .35), (1, 5, 1.92, .35), (0, 4, 1.90, .40), (4, 5, 2.12, .3), (3, 6, 2.15, .3), (4, 7, 2.20, .3), (6, 8, 2.32, .3), (6, 9, 2.36, .3), (7, 9, 2.40, .3), (1, 4, 2.0, .35)]); s.th.fwd = -s.f; s.L = Letter(); area(tuple(az(60) * 1.6 + V(0, 0, 2.6)), tuple(s.f * 3 + V(0, 0, 1.3)), .9, 150, WARM)
    def frame(s, t, d):
        s.set(t); f, r = s.f, s.r
        for q, x, y, i in s.W: q.go(tuple(f * (y - .78 * t) + r * (x + .04 * math.sin(1.1 * t + i))), yawto(-f) + 3 * math.sin(i * 2.1))
        bpy.context.view_layer.update(); s.th.go([chest(q.g) for q, *_ in s.W], t); u = t / 1.7; p = f * (1.7 + 3.2 * u) + r * (-.55 + 1.1 * u + .12 * math.sin(5 * u)) + V(0, 0, 1.98 + .25 * math.sin(3 * u) + .35 * u); s.L.shape(bend=.5 * math.sin(9 * u), wave=.006, ph=14 * t, roll=.25 * math.sin(7 * u)); s.L.put(frame_of(p, tuple(r + V(0, 0, .25)), tuple(-f + V(0, 0, -.2))) @ Matrix.Rotation(.55 * math.sin(8 * u) + 5.5 * max(0, u - .75), 4, 'X') @ Matrix.Rotation(.4 * math.sin(6 * u), 4, 'Y'))
        c0, c1 = f * .25 + V(0, 0, 1.62), f * -1.0 + V(0, 0, 1.86); kcam([(0, c0, f * 3.4 + V(0, 0, 1.62), 34), (1.3, c0 * .6 + c1 * .4, f * 3.2 + V(0, 0, 1.42), 34), (d, c1, f * 3.0 + V(0, 0, 1.16), 34)], t, focus=tuple(f * (2.75 - .78 * t) + V(0, 0, 1.3)), fstop=11, shake=.006)

# ---------- the researcher's office, 1967
MW, MH, MC = 1.62, 1.62 * 2720 / 4096, V(.16, 1.468, 1.60)          # the map on the wall: size and middle
def onmap(name): J = json.load(open(D1 + '/map.json')); x, y = J[name]; w, h = J['wh']; return MC + V((x / w - .5) * MW, -.004, (.5 - y / h) * MH)
def printed(nm, img, rough=.8, bump=.25):
    m, n = look.new(nm); uv = n('ShaderNodeTexCoord').outputs['UV']; t = n('ShaderNodeTexImage', image=_img(img)); n.link(uv, t.inputs[0]); mp = n('ShaderNodeMapping', i={'Scale': (1.5, 1, 1)}); n.link(uv, mp.inputs[0]); w = mp.outputs[0]; c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(w, 2.2, 6, .7, .5), .48, .75), .35), t.outputs[0], n.mix(1.0, t.outputs[0], (.80, .66, .46), blend='MULTIPLY')); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': rough, 'Specular IOR Level': .2}); n.link(c, b.inputs['Base Color']); q = n('ShaderNodeBump', i={'Strength': bump, 'Distance': .002}); n.link(n.m('ADD', n.noise(w, 220, 3, .6), n.m('MULTIPLY', n.noise(w, 5, 4, .6), 5)), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); out(n, b.outputs[0], False); return nm
def sheet(c, w, h, mat, folds=(4, 3), amp=.0022, nx=130, ny=90, seed=2):
    """a big sheet of paper on a wall that faces -y: it was folded once, the creases still show"""
    u, v = [q.ravel() for q in np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny))]; z = .0022 * fb(u * 3 + seed, v * 3, 3)
    for k, q in ((folds[0], u), (folds[1], v)): f = q * k; i = np.floor(f); fr = f - i; z += amp * (1 - np.abs(2 * fr - 1)) * np.where(i % 2 == 0, 1, -.3)
    P = np.stack([c[0] + (u - .5) * w, c[1] - .003 - np.abs(z), c[2] + (v - .5) * h], -1); return poly('sheet', P, grid(nx, ny), mat, uv=np.stack([u, v], -1))
def slab(c, R, w, h, mat, side, th=.0004):
    """one flat printed thing (letter in a pile)"""
    b = Letter(); b.shape(); return b
def office(s, day=5.0):
    """a university office: wood panels, venetian blinds, warm afternoon sun in stripes"""
    pano('combination_room', 40, .55, .8, tint=(1, .93, .82)); s.sunl = sun(207, 27, day, (1.0, .70, .42), .55)
    'wallp' in M or (scan('wallp', 'painted_plaster_wall', 1.3, tint=(.60, .58, .44), tk=.75, bump=.5), scan('wains', 'dark_wooden_planks', 1.1, tint=(.95, .72, .52), val=.8), scan('floorw', 'wood_floor_worn', 1.6), plain('blind', (.62, .56, .44), .55, (.5, .44, .33)), plain('winfr', (.55, .50, .40), .6, dirt=(.2, .15, .1)), plain('brass', (.62, .42, .14), .34, (.40, .25, .08), metal=1), plain('rodw', (.16, .075, .03), .55, (.09, .04, .016)))
    bx((0, .2, -.02), (5, 5, .04), 'floorw'); bx((0, 1.52, 1.98), (5, .08, 2.05), 'wallp'); bx((0, 1.505, .47), (5, .09, .97), 'wains'); bx((0, 1.47, .975), (5, .05, .055), 'rodw', .008); bx((0, 1.468, .06), (5, .05, .12), 'rodw', .008); bx((0, .2, 2.98), (5, 5, .06), 'wallp')
    X = -1.75; y0, y1, z0, z1 = -.75, .95, .98, 2.35; bx((X, (y1 + 1.6) / 2, 1.5), (.1, 1.6 - y1, 3), 'wallp'); bx((X, (y0 - 2.6) / 2, 1.5), (.1, 2.6 + y0, 3), 'wallp'); bx((X, (y0 + y1) / 2, z0 / 2), (.1, y1 - y0, z0), 'wallp'); bx((X, (y0 + y1) / 2, (z1 + 3) / 2), (.1, y1 - y0, 3 - z1), 'wallp'); [bx((X + .02, q, (z0 + z1) / 2), (.07, .05, z1 - z0), 'winfr') for q in (y0, (y0 + y1) / 2, y1)]; [bx((X + .02, (y0 + y1) / 2, q), (.09, y1 - y0 + .1, .06), 'winfr') for q in (z0, z1)]
    for i in range(27): z = z0 + .05 + i * .05; bx((X + .09, (y0 + y1) / 2, z), (.046, y1 - y0 - .04, .0022), 'blind', .0008, Euler((0, math.radians(-34), 0)).to_matrix())
    bx((2.2, .2, 1.5), (.1, 5, 3), 'wallp'); 'usmap' in M or printed('usmap', 'usmap'); s.map = sheet(MC, MW, MH, 'usmap'); [cyl(MC + V(0, -.012, k * (MH / 2 + .008)), .013, MW + .07, 'rodw', axis=0) for k in (-1, 1)]
    area((-1.35, .1, 1.9), (0, .6, 1.2), .9, 38, (1.0, .80, .58)); area((1.5, -1.6, 2.3), (0, .5, 1.2), 1.2, 15, (.62, .78, 1.0))
def desk(s):
    """his desk with everything on it; the top is at z = .79"""
    model('metal_office_desk', loc=(0, 0, 0), rz=0); z = .787; model('desk_lamp_arm_01', loc=(-.66, .16, z + .09), rz=-60, sat=.9); model('office_notepads', ['a4_stack'], (.95, -.30, z)); model('stationery_supplies', ['pen_fancy', 'pencil_old'], (.42, -.12, z + .012), 24); model('book_encyclopedia_set_01', loc=(.38, .30, z), rz=0, sc=.92)
    'plate' in M or printed('plate', 'plate', .5, .05); c = V(-.02, -.385, z + .046); bx(c, (.36, .055, .086), 'rodw', .006); v = np.array([[-.165, 0, -.036], [.165, 0, -.036], [.165, 0, .036], [-.165, 0, .036]]) + c + V(0, -.0285, 0); poly('plate', v, [(0, 1, 2, 3)], 'plate', uv=np.array([[0, 0], [1, 0], [1, 1], [0, 1]])); poly('plf', *tube(np.vstack([v, v[:1]]) + V(0, -.001, 0), .0022, 8)[:2], 'brass')
    s.pile = []; g = np.random.default_rng(5)
    for i in range(9): b = Letter(seed=i + 2); b.shape(roll=.02, bend=.02 * g.normal()); b.put(Matrix.Translation(Vector((-.34 + .006 * g.normal(), -.17 + .006 * g.normal(), z + .004 + .0040 * i))) @ Matrix.Rotation(math.radians(-6 + 4 * g.normal()), 4, 'Z')); s.pile.append(b)
@shot
class s03(St):
    """Stanley Milgram behind his desk: he picks a letter from the pile, turns it to the light and looks up at us"""
    def build(s):
        office(s); desk(s); g = s.g = Guy('hmil', (-.02, .74, 0), 0); g.realskin('r'); w = g.w; top = V(-.34, -.17, .787 + .040); s.t1 = .50; n = lambda *a: V(*a)
        g.pose([(0, {'spine_01': (17, 0, 0), 'spine_02': (7, 0, 0), 'spine_03': (6, 0, -10), 'head': (14, 0, -8)}, (0, -.03, 0)), (.40, {'spine_01': (18, 0, 0), 'spine_02': (8, 0, 0), 'spine_03': (6, 0, -12), 'head': (14, 0, -8)}, (0, -.03, 0)), (1.15, {'spine_01': (6, 0, 0), 'spine_02': (3, 0, 0), 'spine_03': (2, 0, -2), 'head': (12, 0, -6)}, (0, .0, 0)), (1.75, {'spine_01': (4, 0, 0), 'spine_02': (3, 0, 0), 'spine_03': (2, 0, 2), 'head': (9, 0, -5)}, (0, .0, 0)), (2.15, {'spine_01': (3, 0, 0), 'spine_02': (2, 0, 0), 'spine_03': (1, 0, 4), 'head': (-1, 0, 4)}, (0, .01, 0)), (2.62, {'spine_01': (3, 0, 0), 'spine_02': (2, 0, 0), 'spine_03': (1, 0, 5), 'head': (-1, 3, 5)}, (0, .01, 0))])
        e = w((-.62, .10, .95)); arm_letter(g, 'r', [(0, top + n(-.03, .0, .05), (1, -.12, -.05), (0, -.10, 1), e), (.32, top, (1, -.10, 0), (0, 0, 1), e), (.50, top, (1, -.10, 0), (0, 0, 1), e), (1.10, n(-.10, .28, 1.20), (1, -.10, .10), (0, -.80, .60), e), (1.75, n(-.06, .27, 1.245), (1, -.05, .14), (0, -.88, .48), e), (2.62, n(-.05, .25, 1.25), (1, -.05, .12), (0, -.90, .42), e)]); [fingers_letter(g, 'r', t, k, SOFT) for t, k in ((0, .15), (.24, .3), (.42, 1), (2.6, 1))]
        g.arm('l', [(0, w((.30, -.50, .845)), g.d((-.25, -1, -.05)), DN, w((.62, .1, 1.0))), (2.62, w((.30, -.49, .845)), g.d((-.25, -1, -.05)), DN, w((.62, .1, 1.0)))]); g.fingers('l', dict(thumb=6, index=6, middle=7, ring=8, pinky=9), 0, 6)
        g.face([(0, FACE(hface.FOCUS)), (1.2, FACE(hface.FOCUS)), (1.5, CALM), (1.58, BLINK(CALM)), (1.68, CALM), (2.2, WARMF), (2.62, WARMF)]); s.L = Letter()
        s.gl = model('round_spectacles', sc=.92)
    def frame(s, t, d):
        s.set(t); L0 = s.pile[-1]; g = s.g
        if t < s.t1: s.L.o.location = (0, 0, -5); L0.o.hide_render = False
        else: L0.o.hide_render = True; s.L.shape(bend=-.08 + .05 * math.sin(3 * t), roll=.03); s.L.put(held(g, 'r'))
        q = g.rig.evaluated_get(bpy.context.evaluated_depsgraph_get()); e = [q.matrix_world @ q.pose.bones[b].head for b in ('eye_l', 'eye_r')] if 'eye_l' in q.pose.bones else None; hm = q.matrix_world @ q.pose.bones['head'].matrix @ g.rig.data.bones['head'].matrix_local.inverted()
        if s.gl and not hasattr(s, 'gm'): s.eye0(g)
        s.gl[0].matrix_world = hm @ s.gm
        kcam([(0, V(.34, -1.78, 1.30), V(-.05, .1, 1.17), 38), (1.3, V(.16, -1.60, 1.26), V(-.03, .1, 1.19), 38), (d, V(.04, -1.42, 1.23), V(-.02, .1, 1.22), 38)], t, focus=tuple(V(-.02, .55, 1.5)), fstop=9, shake=.003)
    def eye0(s, g):
        """spectacles sit on the nose: measured on the eyeballs in the rest pose"""
        o = next(q for q in g.rig.children_recursive if q.type == 'MESH' and 'high-poly' in q.name); P = np.array([tuple(v.co) for v in o.data.vertices]); c = (P.min(0) + P.max(0)) / 2; print('eyes', P.min(0), P.max(0), flush=True); s.gm = Matrix.Translation(Vector((c[0], P[:, 1].min() - .013, c[2] - .004))) @ Matrix.Scale(.92, 4)
