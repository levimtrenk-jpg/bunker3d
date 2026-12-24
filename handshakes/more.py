# the other shots of "six handshakes" (runs inside film67.py)
from film import wrists, tilt; _img = kit.img
class Walk:
    """motion-captured walk; forward = -y of the root"""
    def __init__(s, g, d, f0=12, k=1.0):
        import hmotion; s.H = [o for o in D.objects if o.type in ('MESH', 'CURVES') and not o.hide_viewport]; [setattr(o, 'hide_viewport', True) for o in s.H]; [q.constraints.remove(c) for q in g.pb for c in list(q.constraints)]; n = int(120 * (d + .3)); hmotion.apply_bvh(g.rig, R1 + '/humans/mocap/16_15.bvh', frame_start=1, fps=30, src_start=f0, src_end=f0 + n, in_place=True, yaw=0); wrists(g, int(d * 30) + 8); [tilt(g, b_, (a_, 0, 0), int(d * 30) + 8) for b_, a_ in (('neck_01', -7), ('head', -13))]; [setattr(o, 'hide_viewport', False) for o in s.H]; s.g = g; s.root = link(D.objects.new('walk', None)); g.rig.parent = s.root
    def go(s, p, yaw): s.root.location = p; s.root.rotation_euler = (0, 0, math.radians(yaw))
def chest(g, fw=.16, up=.11):
    q = g.rig.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = q.matrix_world; b = q.pose.bones['spine_03']; p = m @ b.head; y = (m.to_3x3() @ Vector((0, -1, 0))).normalized(); return V(*(p + y * fw + UP * up * g.h / 1.2))
def glow(nm, col, es, al=1.0):
    m, n = look.new(nm); e = n('ShaderNodeEmission', i={'Color': (*col, 1), 'Strength': es}); tr = n('ShaderNodeBsdfTransparent'); lw = n('ShaderNodeLayerWeight', i={'Blend': .5}); x = n('ShaderNodeMixShader', i={0: al}); al < 1 and n.link(n.m('MULTIPLY', n.m('POWER', n.m('SUBTRACT', 1, lw.outputs['Facing']), 2.6), al), x.inputs[0]); n.link(tr.outputs[0], x.inputs[1]); n.link(e.outputs[0], x.inputs[2]); out(n, x.outputs[0], False)
class Threads:
    """golden threads of light that run from person to person"""
    def __init__(s, links, r=.0014): 'gold' in M or (glow('gold', (1.0, .40, .045), 5.5), glow('halo', (1.0, .50, .10), 2.2, .55), glow('spark', (1.0, .66, .25), 16)); s.L = links; s.r = r; s.fwd = V(0, 0, 0); s.T = [(poly('th', *tube(np.array([[0, 0, i * .01] for i in range(24)]), r, 8)[:2], 'gold'), poly('hl', *tube(np.array([[0, 0, i * .01] for i in range(24)]), r * 8, 16)[:2], 'halo')) for _ in links]; s.B = [poly('sp', *_ball(.007), 'spark') for _ in links]; s.N = [(poly('nd', *_ball(.008), 'gold'), poly('nh', *_ball(.034, 20), 'halo')) for _ in range(1 + max(q[1] for q in links))]
    def go(s, P, t):
        """P: place of each person; every link = (a, b, start, duration)"""
        for (a, b, t0, du), (o, h), bl in zip(s.L, s.T, s.B):
            k = ease((t - t0) / du); on = t > t0; A, B = P[a], P[b]; pos = lambda u: A * (1 - u) + B * u + s.fwd * (4 * .13 * u * (1 - u)) - V(0, 0, 1) * (.2 * u * (1 - u) - .010 * np.sin(u * 9 - 9 * t) * np.minimum(1, 8 * u * (1 - u))); u = np.linspace(0, max(k, .02), 24)[:, None]; Q = pos(u)
            for ob, r, m_ in ((o, s.r * (1 + .25 * math.sin(7 * t + a)), 8), (h, s.r * 8, 16)): v = tube(Q, r, m_)[0]; ob.data.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()); ob.data.update(); ob.location = (0, 0, 0) if on else (0, 0, -50)
            bl.location = pos(k if k < 1 else (t * .9 + a * .37) % 1) if on else (0, 0, -50)
        for i, (n1, n2) in enumerate(s.N): ts = [q[2] + (q[3] if q[1] == i else 0) for q in s.L if i in q[:2]]; e = ease((t - min(ts)) / .15) * (1 + .12 * math.sin(6 * t + i)) if ts else 0; [setattr(q, 'location', P[i]) or setattr(q, 'scale', (max(e, 1e-4),) * 3) for q in (n1, n2)]
def _ball(r, n=14): a = np.linspace(0, math.pi, n); return tube(np.stack([0 * a, 0 * a, -r * np.cos(a)], -1), list(r * np.sin(a) + 1e-5), 16)[:2]
@shot
class s02(St):
    keep = ('casualsuit01', 'dark', 'shirt', 'Pants', 'female_diffuse3')
    """all kinds of people come towards us down the street, the letter flies over them; on "all of us" a golden thread runs from heart to heart"""
    def build(s):
        s.sun = street(ground=True); s.f, s.r = az(112), az(22); W = [('dafw', -.34, 3.0, 0), ('dafm', .42, 3.25, 37), ('girl', .06, 2.55, 60), ('hgent', -.86, 3.95, 20), ('hasw', .04, 4.15, 75), ('hcas', .92, 4.30, 50), ('dred', -.38, 5.1, 90), ('dold', .50, 5.35, 10), ('hlady', -1.25, 5.6, 33), ('dman', .10, 6.4, 66)]; s.W = []; T = time.time()
        for i, (nm, x, y, f0) in enumerate(W): g = Guy(nm, (0, 0, 0), 0, seed=i + 1, **(dict(count=42000 if i < 2 else 30000, steps=12 if i < 2 else 8) if nm in cast.HAIR and nm != 'dafw' else {})); q = Walk(g, 2.9, 12 + f0); g.face([(0, WARMF if i % 2 == 0 else CALM), (1.1 + .13 * i, WARMF if i % 2 == 0 else CALM), (1.18 + .13 * i, BLINK(CALM)), (1.27 + .13 * i, WARMF)]); s.W.append((q, x, y, i)); print(nm, f'{time.time() - T:.1f}', flush=True)
        s.th = Threads([(2, 0, 1.55, .35), (2, 1, 1.62, .35), (0, 3, 1.85, .35), (1, 5, 1.92, .35), (0, 4, 1.90, .40), (4, 5, 2.12, .3), (3, 6, 2.15, .3), (4, 7, 2.20, .3), (6, 8, 2.32, .3), (6, 9, 2.36, .3), (7, 9, 2.40, .3), (1, 4, 2.0, .35)]); s.th.fwd = -s.f; s.L = Letter(); area(tuple(az(60) * 1.6 + V(0, 0, 2.6)), tuple(s.f * 3 + V(0, 0, 1.3)), .9, 150, WARM)
    def frame(s, t, d):
        s.set(t); f, r = s.f, s.r
        for q, x, y, i in s.W: q.go(tuple(f * (y - .78 * t) + r * (x + .04 * math.sin(1.1 * t + i))), yawto(-f) + 3 * math.sin(i * 2.1))
        bpy.context.view_layer.update(); s.th.go([chest(q.g) for q, *_ in s.W], t); u = t / 1.7; p = f * (1.7 + 3.2 * u) + r * (-.55 + 1.1 * u + .12 * math.sin(5 * u)) + V(0, 0, 1.98 + .25 * math.sin(3 * u) + .35 * u); s.L.shape(bend=.5 * math.sin(9 * u), wave=.006, ph=14 * t, roll=.25 * math.sin(7 * u)); s.L.put(frame_of(p, tuple(r + V(0, 0, .25)), tuple(-f + V(0, 0, -.2))) @ Matrix.Rotation(.55 * math.sin(8 * u) + 5.5 * max(0, u - .75), 4, 'X') @ Matrix.Rotation(.4 * math.sin(6 * u), 4, 'Y'))
        c0, c1 = f * .25 + V(0, 0, 1.62), f * -1.0 + V(0, 0, 1.86); kcam([(0, c0, f * 3.4 + V(0, 0, 1.62), 34), (1.3, c0 * .6 + c1 * .4, f * 3.2 + V(0, 0, 1.42), 34), (d, c1, f * 3.0 + V(0, 0, 1.16), 34)], t, focus=tuple(f * (2.75 - .78 * t) + V(0, 0, 1.3)), fstop=11, shake=.006)

# ---------- the researcher's office, 1967
MW, MH, MC = 1.62, 1.62 * 2720 / 4096, V(.30, 1.468, 1.60)          # the map on the wall: size and middle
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
    pano('combination_room', 40, .55, .8, tint=(1, .93, .82)); s.sunl = sun(207, 14, day, (1.0, .70, .42), .55)
    'wallp' in M or (scan('wallp', 'painted_plaster_wall', 1.3, tint=(.60, .58, .44), tk=.75, bump=.5), scan('wains', 'dark_wooden_planks', 1.1, tint=(.95, .72, .52), val=.8), scan('floorw', 'wood_floor_worn', 1.6), plain('blind', (.62, .56, .44), .55, (.5, .44, .33)), plain('winfr', (.55, .50, .40), .6, dirt=(.2, .15, .1)), plain('brass', (.62, .42, .14), .34, (.40, .25, .08), metal=1), plain('rodw', (.16, .075, .03), .55, (.09, .04, .016)))
    bx((0, .2, -.02), (5, 5, .04), 'floorw'); bx((0, 1.52, 1.98), (5, .08, 2.05), 'wallp'); bx((0, 1.505, .47), (5, .09, .97), 'wains'); bx((0, 1.47, .975), (5, .05, .055), 'rodw', .008); bx((0, 1.468, .06), (5, .05, .12), 'rodw', .008); bx((0, .2, 2.98), (5, 5, .06), 'wallp')
    X = -1.75; y0, y1, z0, z1 = -.75, .95, .98, 2.35; bx((X, (y1 + 1.6) / 2, 1.5), (.1, 1.6 - y1, 3), 'wallp'); bx((X, (y0 - 2.6) / 2, 1.5), (.1, 2.6 + y0, 3), 'wallp'); bx((X, (y0 + y1) / 2, z0 / 2), (.1, y1 - y0, z0), 'wallp'); bx((X, (y0 + y1) / 2, (z1 + 3) / 2), (.1, y1 - y0, 3 - z1), 'wallp'); [bx((X + .02, q, (z0 + z1) / 2), (.07, .05, z1 - z0), 'winfr') for q in (y0, (y0 + y1) / 2, y1)]; [bx((X + .02, (y0 + y1) / 2, q), (.09, y1 - y0 + .1, .06), 'winfr') for q in (z0, z1)]
    for i in range(27): z = z0 + .05 + i * .05; bx((X + .09, (y0 + y1) / 2, z), (.046, y1 - y0 - .04, .0022), 'blind', .0008, Euler((0, math.radians(35), 0)).to_matrix())
    bx((2.2, .2, 1.5), (.1, 5, 3), 'wallp'); 'usmap' in M or printed('usmap', 'usmap'); s.map = sheet(MC, MW, MH, 'usmap'); [cyl(MC + V(0, -.012, k * (MH / 2 + .008)), .013, MW + .07, 'rodw', axis=0) for k in (-1, 1)]
    area((-1.05, -.75, 1.95), (0, .6, 1.4), .7, 48, (1.0, .82, .62)); area((1.5, -1.6, 2.3), (0, .5, 1.2), 1.2, 15, (.62, .78, 1.0))
def lens():
    if 'lens' not in M: m, n = look.new('lens'); tr = n('ShaderNodeBsdfTransparent', i={'Color': (.95, .97, .96, 1)}); g = n('ShaderNodeBsdfGlossy', i={'Roughness': .02}); fr = n('ShaderNodeFresnel', i={'IOR': 1.35}); x = n('ShaderNodeMixShader'); n.link(n.m('MULTIPLY', fr.outputs[0], .22), x.inputs[0]); n.link(tr.outputs[0], x.inputs[1]); n.link(g.outputs[0], x.inputs[2]); out(n, x.outputs[0], False)
    return M['lens']
def desk(s):
    """his desk with everything on it; the top is at z = .79"""
    model('metal_office_desk', loc=(0, 0, 0), rz=0); z = .787; model('desk_lamp_arm_01', loc=(.70, .20, z + .09), rz=60, sat=.9); model('office_notepads', ['a4_stack'], (.95, -.30, z)); model('stationery_supplies', ['pen_fancy', 'pencil_old'], (.42, -.12, z + .012), 24); model('book_encyclopedia_set_01', loc=(.30, .36, z), rz=0, sc=.92)
    'plate' in M or printed('plate', 'plate', .5, .05); c = V(-.02, -.385, z + .046); bx(c, (.36, .055, .086), 'rodw', .006); v = np.array([[-.165, 0, -.036], [.165, 0, -.036], [.165, 0, .036], [-.165, 0, .036]]) + c + V(0, -.0285, 0); poly('plate', v, [(0, 1, 2, 3)], 'plate', uv=np.array([[0, 0], [1, 0], [1, 1], [0, 1]])); poly('plf', *tube(np.vstack([v, v[:1]]) + V(0, -.001, 0), .0022, 8)[:2], 'brass')
    'pad' in M or plain('pad', (.030, .085, .055), .75, (.018, .05, .034), 40, .5, .001); bx((-.05, .02, z + .002), (.80, .50, .005), 'pad', .002); z += .005; model('office_notepads', ['a4_a', 'a4_c'], (.55, .20, z), 8); model('wall_clock', loc=(-.70, 1.472, 2.08), sc=1.05); model('hanging_picture_frame_01', loc=(-1.02, 1.475, 1.50), sc=.72)
    s.pile = []; g = np.random.default_rng(5)
    for i in range(9): b = Letter(seed=i + 2); b.shape(roll=.02, bend=.02 * g.normal()); b.put(Matrix.Translation(Vector((-.21 + .006 * g.normal(), .06 + .006 * g.normal(), z + .004 + .0040 * i))) @ Matrix.Rotation(math.radians(-6 + 4 * g.normal()), 4, 'Z')); s.pile.append(b)
@shot
class s03(St):
    """Stanley Milgram behind his desk: he lifts a letter from the pile, turns it to us and looks up"""
    def build(s):
        office(s); desk(s); g = s.g = Guy('hmil', (0, .72, 0), 0); g.realskin(); w = g.w; top = V(-.21, .06, .792 + .040); n = V
        g.pose([(0, {'spine_01': (15, 0, 0), 'spine_02': (7, 0, 0), 'spine_03': (6, 0, -8), 'head': (12, 0, -8)}, (0, -.02, 0)), (.10, {'spine_01': (15, 0, 0), 'spine_02': (7, 0, 0), 'spine_03': (6, 0, -8), 'head': (12, 0, -8)}, (0, -.02, 0)), (.85, {'spine_01': (5, 0, 0), 'spine_02': (3, 0, 0), 'spine_03': (3, 0, -2), 'head': (14, 0, -3)}, (0, .0, 0)), (1.45, {'spine_01': (4, 0, 0), 'spine_02': (3, 0, 0), 'spine_03': (2, 0, 1), 'head': (13, 0, -4)}, (0, .0, 0)), (1.95, {'spine_01': (2, 0, 0), 'spine_02': (2, 0, 0), 'spine_03': (1, 0, 3), 'head': (2, 0, -10)}, (0, .01, 0)), (2.62, {'spine_01': (3, 0, 0), 'spine_02': (2, 0, 0), 'spine_03': (1, 0, 4), 'head': (2, 3, -9)}, (0, .01, 0))])
        e = w((-.46, .22, .95)); s.gr = {}
        arm_letter(g, 'r', [(0, n(-.13, .18, .975), (.80, -.58, -.05), (-.10, -.55, .85), w((-.52, .15, 1.0))), (.10, n(-.13, .18, .98), (.80, -.58, -.05), (-.10, -.55, .85), w((-.52, .15, 1.0))), (.95, n(-.035, .285, 1.235), (.86, -.48, .10), (-.42, -.88, .34), e), (1.8, n(-.028, .270, 1.255), (.86, -.46, .13), (-.42, -.88, .30), e), (2.62, n(-.034, .265, 1.248), (.87, -.46, .11), (-.40, -.89, .30), e)]); fingers_letter(g, 'r', 0)
        k_ = lambda y, z: (w((.262, y, z)), DN + g.d((0, -.20, 0)), g.d((-1, 0, 0)), w((.55, .35, 1.08))); pt = lambda dx, dz: (n(.185 + dx, .165, 1.195 + dz), (-.95, .16, .24), (.10, .95, -.20), w((.48, .10, .92))); g.arm('l', [(0, *k_(-.20, .86)), (.80, *k_(-.10, .83)), (1.42, *pt(.02, 0)), (1.62, *pt(-.012, .004)), (1.95, *pt(.0, .0)), (2.12, *pt(-.012, .006)), (2.62, *pt(.03, -.01))])
        RL, PT = dict(thumb=16, index=20, middle=26, ring=30, pinky=32), dict(thumb=(18, 24, 20), index=(6, 5, 3), middle=(62, 78, 40), ring=(68, 82, 44), pinky=(70, 84, 46)); [g.fingers('l', q, t) for t, q in ((0, RL), (.85, RL), (1.30, PT), (2.62, PT))]
        g.face([(0, FACE(hface.FOCUS)), (1.0, FACE(hface.FOCUS)), (1.35, CALM), (1.43, BLINK(CALM)), (1.53, CALM), (2.1, WARMF), (2.62, WARMF)]); s.L = Letter(); s.pile.pop().o.hide_render = True
        s.gl = model('round_spectacles')
        for o in s.gl[1]:
            o.data = o.data.copy()
            for i, m in enumerate(o.data.materials): o.data.materials[i] = lens() if 'glass' in m.name else M.get('horn') or (plain('horn', (.028, .014, .008), .38, (.05, .022, .010), 60, spec=.45), M['horn'])[1]
    def frame(s, t, d):
        s.set(t); g = s.g; s.L.shape(bend=-.08 + .05 * math.sin(3 * t), roll=.03); s.L.put(held(g, 'r')); q = g.rig.evaluated_get(bpy.context.evaluated_depsgraph_get()); hm = q.matrix_world @ q.pose.bones['head'].matrix @ g.rig.data.bones['head'].matrix_local.inverted()
        if not hasattr(s, 'gm'): s.eye0(g)
        s.gl[0].matrix_world = hm @ s.gm
        kcam([(0, V(-.62, -1.58, 1.38), V(-.05, .1, 1.15), 38), (1.3, V(-.46, -1.42, 1.32), V(-.03, .1, 1.18), 38), (d, V(-.34, -1.38, 1.28), V(-.02, .1, 1.185), 38)], t, focus=tuple(V(-.02, .52, 1.5)), fstop=9, shake=.003)
    def eye0(s, g):
        """spectacles sit on the nose: measured on the eyeballs in the rest pose"""
        o = next(q for q in g.rig.children_recursive if q.type == 'MESH' and 'high-poly' in q.name); P = np.array([tuple(v.co) for v in o.data.vertices]); c = (P.min(0) + P.max(0)) / 2; print('eyes', P.min(0), P.max(0), flush=True); s.gm = Matrix.Translation(Vector((c[0], P[:, 1].min() - .013, c[2] - .004))) @ Matrix.Scale(.92, 4)

@shot
class s04(St):
    """he walks along a little row of ordinary people and puts a letter in a hand; the others already look at theirs"""
    def build(s):
        s.sun = street(ground=True); f, r = az(80), az(-10); s.f, s.r = f, r; up = V(0, 0, 1); P = f * 1.95; H = s.H = P + V(0, 0, 1.14) + r * .02
        m = s.m = Guy('hmil', tuple(P - r * .60 - f * .02), yawto(r)); b = s.b = Guy('dold', tuple(P + r * .60 + f * .06), yawto(-r)); m.realskin('r'); b.realskin('r'); n1, d1 = up * .74 - f * .66, r + up * .10
        L_ = lambda t, a, c: (t, {'spine_01': (a, 0, 0), 'spine_03': (a, 0, 5), 'head': (c, 0, -6)}, (0, -.01 * a, 0))
        m.pose([L_(0, 2, 6), L_(.45, 6, 10), L_(.9, 5, 8), L_(1.4, 1, 2), L_(1.95, 0, 0)]); b.pose([L_(0, 2, 10), L_(.45, 6, 12), L_(.9, 3, 14), L_(1.4, 1, 20), L_(1.95, 1, 21)])
        e1, e2 = m.w((-.50, .22, .92)), b.w((-.30, .32, .82)); arm_letter(m, 'r', [(0, H - r * .13 + up * .01, d1, n1, e1), (.45, H, d1, n1, e1), (.62, H, d1, n1, e1), (1.0, H - r * .16 - up * .02, d1, n1, e1), (1.95, H - r * .22 - up * .10, d1 - up * .3, n1, e1)]); [fingers_letter(m, 'r', t, k, SOFT) for t, k in ((0, 1), (.60, 1), (.74, .15), (1.9, .1))]
        q = b.w((-.02, -.36, 1.17)); arm_letter(b, 'r', [(0, H + r * .20 - up * .06, -d1, n1, e2), (.40, H, -d1, n1, e2), (.62, H, -d1, n1, e2), (1.25, (H + V(*q)) / 2 + up * .02, -d1 * .8 - f * .3, up * .7 - f * .7, e2), (1.95, V(*q) + up * .02, -r * .7 - f * .5 + up * .1, up * .66 - f * .55 - r * .2, e2)]); [fingers_letter(b, 'r', t, k, SOFT) for t, k in ((0, .05), (.32, .15), (.50, 1), (1.95, 1))]
        for g, k in ((m, -1), (b, 1)): sd = 'l'; h = g.h / 1.75; pt = lambda y, z: (g.w((.262, y, z * h)), DN + g.d((0, -.20, 0)), g.d((-1, 0, 0)), g.w((.55, .35, 1.08))); g.arm(sd, [(0, *pt(-.10, .84)), (.9, *pt(-.02, .82)), (1.95, *pt(-.07, .825))]); g.fingers(sd, dict(thumb=16, index=20, middle=26, ring=30, pinky=32))
        s.X = []
        for i, (nm, x, y, yw) in enumerate((('hlady', .34, 3.15, 18), ('hcas', -.42, 3.55, -14), ('dafw', .92, 4.2, 25))):
            g = Guy(nm, tuple(f * y + r * x), yawto(-f) + yw, seed=i + 4); h = g.h; g.pose([(0, {'head': (24, 0, 4), 'spine_03': (4, 0, 0)}, (0, 0, 0)), (.9 + .2 * i, {'head': (22, 0, -4), 'spine_03': (3, 0, -3)}, (.012, 0, 0)), (1.5 + .15 * i, {'head': (6, 0, 6 - 10 * i), 'spine_03': (2, 0, 2)}, (.004, 0, 0)), (1.95, {'head': (5, 0, 8 - 10 * i), 'spine_03': (2, 0, 2)}, (0, 0, 0))])
            C = lambda dz, dy=0: g.w((-.02, -.31 + dy, .685 * h + dz)); dd = lambda *a: tuple(g.d(a)); el = g.w((-.46, .2, .52 * h)); arm_letter(g, 'r', [(0, C(0), dd(.86, -.46, .10), dd(-.2, .55, .80), el), (1.0, C(.012), dd(.86, -.46, .13), dd(-.2, .55, .80), el), (1.95, C(-.01, -.01), dd(.86, -.44, .08), dd(-.2, .55, .80), el)]); fingers_letter(g, 'r', 0); pt = lambda y: (g.w((.25 * h / 1.7, y, .47 * h)), DN + g.d((0, -.2, 0)), g.d((-1, 0, 0)), g.w((.55, .35, .62 * h))); g.arm('l', [(0, *pt(-.05)), (1, *pt(-.02)), (1.95, *pt(-.06))]); g.fingers('l', dict(thumb=16, index=20, middle=26, ring=30, pinky=32)); g.face([(0, CALM), (.5 + .3 * i, CALM), (.58 + .3 * i, BLINK(CALM)), (.67 + .3 * i, CALM), (1.5, WARMF)]); [g.step(sd_, [(0, *o_)]) for sd_, o_ in (('l', (-.075, .02, 0)), ('r', (.075, -.02, 0)))]; s.X.append((g, Letter(seed=20 + i)))
        m.face([(0, WARMF), (1.2, WARMF), (1.28, BLINK(WARMF)), (1.37, WARMF)]); b.face([(0, CALM), (.9, CALM), (.98, BLINK(CALM)), (1.07, CALM), (1.6, WARMF)]); s.L = Letter(); area(tuple(-f * .1 - r * .9 + up * 2.3), tuple(H + up * .3), .7, 34, WARM)
    def frame(s, t, d):
        s.set(t); s.L.shape(bend=-.08 + .05 * math.sin(5 * t), roll=.04, wave=.001, ph=9 * t); s.L.put(held(s.m, 'r')) if t < .56 else s.L.put(held(s.b, 'r'), 180)
        for i, (g, l) in enumerate(s.X): l.shape(bend=-.07 + .04 * math.sin(3 * t + i), roll=.03); l.put(held(g, 'r'))
        H, f, r = s.H, s.f, s.r; kcam([(0, V(0, 0, 1.52) - r * .38 - f * .10, H + V(0, 0, .10) - r * .02, 44), (.95, V(0, 0, 1.50) - r * .22, H + V(0, 0, .11) + r * .02, 44), (d, V(0, 0, 1.50) + r * .02 + f * .05, H + V(0, 0, .14) + r * .12, 44)], t, focus=tuple(H + r * .05), fstop=5.0, shake=.005)
PIN = .034
@shot
class s05(St):
    """his hand comes in and pushes a red pin into the very middle of the map"""
    def build(s):
        office(s, 5.0); p = s.p = onmap('omaha') + V(-.012, 0, .004); g = s.g = Guy('hmil', (p[0] + .30, p[1] - .52, -.02), 180 + 38); g.realskin('r'); t0 = s.t0 = .60; w = g.w; g.pose([(0, {'spine_01': (3, 0, 0), 'head': (4, 0, 0)}, (0, .03, 0)), (t0, {'spine_01': (7, 0, 0), 'spine_03': (4, 0, 6), 'head': (4, 0, 0)}, (0, -.02, 0)), (1.44, {'spine_01': (4, 0, 0), 'spine_03': (2, 0, 0), 'head': (4, 0, 0)}, (0, .02, 0))])
        s.dr = V(-.30, .90, .30); s.dr /= np.linalg.norm(s.dr); n = V(-.62, -.40, .67); e = V(p[0] + .34, p[1] - .42, p[2] - .42); k = lambda q: p - s.dr * (PIN * .72 + q); arm_letter(g, 'r', [(0, k(.0) + V(.085, -.13, -.055), s.dr, n, e), (t0 - .10, k(.030), s.dr, n, e), (t0, k(0), s.dr, n, e), (t0 + .12, k(0), s.dr, n, e), (t0 + .34, k(.05) + V(.03, 0, -.02), s.dr, n, e), (1.44, k(.10) + V(.16, -.06, -.12), s.dr, n, e)], inn=0, L=0, oy=0); [fingers_letter(g, 'r', t, q, SOFT) for t, q in ((0, 1), (t0 + .12, 1), (t0 + .24, .55), (1.4, .4))]
        'pinr' in M or (plain('pinr', (.62, .018, .012), .30, (.45, .012, .010), spec=.5), plain('steel', (.55, .55, .56), .28, metal=1)); s.pin = [poly('pinh', *_ball(.0085, 18), 'pinr'), cyl((0, 0, -PIN / 2), .0009, PIN, 'steel', 12), cyl((0, 0, -.0095), .0042, .011, 'pinr', 20, r2=.0062)]
    def frame(s, t, d):
        s.set(t); g = s.g; R_ = Vector(-s.dr).to_track_quat('Z', 'Y').to_matrix().to_4x4()
        if t < s.t0 + .12: M_ = held(g, 'r', L=0, inn=0, oy=0); D_ = M_.to_3x3() @ Vector((1, 0, 0)); c = M_.translation; R_ = (-D_).to_track_quat('Z', 'Y').to_matrix().to_4x4()
        else: c = Vector(s.p - s.dr * PIN * .72)
        if t >= s.t0: c = Vector(s.p - s.dr * PIN * .72)
        for o in s.pin: o.matrix_world = Matrix.Translation(c) @ R_
        p = s.p; u = ease((t - .15) / .9); kcam([(0, p + V(-.22, -.58, .06), p + V(-.02, 0, .0), 40), (s.t0 + .06, p + V(-.19, -.47, .05), p + V(-.044, 0, .004), 40), (d + .10, p + V(-.24, -1.62, -.02), p + V(-.03, 0, .07), 40)], t, focus=tuple(p - V(0, .01, 0)), fstop=7, shake=.002)
