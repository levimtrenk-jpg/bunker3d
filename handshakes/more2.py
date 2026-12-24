# shots 6 to 22
RELAX = dict(thumb=16, index=20, middle=26, ring=30, pinky=32); POINT = dict(thumb=(18, 24, 20), index=(6, 5, 3), middle=(62, 78, 40), ring=(68, 82, 44), pinky=(70, 84, 46))
def hang(g, sd, ts=(0, 1, 2, 3), a=.05):
    k = 1 if sd == 'l' else -1; h = g.h / 1.75; g.arm(sd, [(t, g.w((.262 * k * h ** .5, -.05 + a * math.sin(2.1 * t + k), (.825 + .01 * math.sin(3 * t)) * h)), DN + g.d((0, -.20, 0)), g.d((-k, 0, 0)), g.w((.55 * k, .35, 1.08 * h))) for t in ts]); g.fingers(sd, RELAX)
def feet(g, k=.07): [g.step(sd, [(0, *o)]) for sd, o in (('l', (-k, .02, 0)), ('r', (k, -.02, 0)))]
def nod(g, a=8, y=0, ts=(0, 1, 2, 3), lean=3): g.pose([(t, {'spine_01': (lean, 0, 0), 'spine_03': (lean * .7, 0, 2 * math.sin(2 * t)), 'head': (a + 3 * math.sin(1.9 * t), 0, y + 3 * math.sin(1.3 * t + 1))}, (.006 * math.sin(1.5 * t), 0, 0)) for t in ts])
def hold(g, C, d, n, el=(-.46, .22, .55), sd='r', ts=(0, 1, 2, 3), amp=.008):
    """the letter in one hand, in the person's own space (share of the height)"""
    h = g.h; q = lambda t: g.w((C[0] * h, C[1] * h + amp * math.sin(2 * t), C[2] * h + amp * math.sin(2.7 * t + 1))); arm_letter(g, sd, [(t, q(t), tuple(g.d(d)), tuple(g.d(n)), g.w(tuple(x * h for x in el))) for t in ts]); fingers_letter(g, sd, 0)
def pass_(a, b, H, r, f, t0=.5, T=2.5, n=(.74, -.66), up=.10):
    """a gives (from -r), b takes (from +r)"""
    U = V(0, 0, 1); n1, d1 = U * n[0] + f * n[1], r + U * up; e1, e2 = a.w((-.29 * a.h, .13 * a.h, .54 * a.h)), b.w((-.18 * b.h, .19 * b.h, .48 * b.h)); arm_letter(a, 'r', [(0, H - r * .12, d1, n1, e1), (t0, H, d1, n1, e1), (t0 + .2, H, d1, n1, e1), (T, H - r * .15 - U * .04, d1, n1, e1)]); [fingers_letter(a, 'r', t, k, SOFT) for t, k in ((0, 1), (t0 + .18, 1), (t0 + .3, .1))]; arm_letter(b, 'r', [(0, H + r * .18 - U * .04, -d1, n1, e2), (t0 - .06, H, -d1, n1, e2), (t0 + .2, H, -d1, n1, e2), (T, H + r * .16 + U * .03, -d1, n1, e2)]); [fingers_letter(b, 'r', t, k, SOFT) for t, k in ((0, .05), (t0 - .15, .15), (t0 + .02, 1))]
def smile(g, s=.7, t=(.4,)): g.face([(0, WARMF)] + [q for u in t for q in ((u, WARMF), (u + .08, BLINK(WARMF)), (u + .17, WARMF))])
def garden(light=1.0, view=1.0, el=30, az_=200, e=4.0, rot=0): pano('suburban_garden', rot, light, view, sat=1.12); return sun(az_, el, e, (1.0, .82, .60), 1.0)
def tipkeys(g, sd, keys, f='index'):
    """keys: (t, where the finger tip is, fingers dir, palm dir, elbow): the wrist is moved until the tip is really there"""
    off = V(0, 0, 0); g.fingers(sd, POINT); t0, p0, d0, n0, e0 = keys[0]; w0 = np.array(p0, float) - np.array(Vector(d0).normalized()) * .17
    for _ in range(3): g.arm(sd, [(t0, w0, d0, n0, e0)]); look.S.frame_set(int(1 + t0 * 30)); bpy.context.view_layer.update(); er = np.array(p0, float) - g.pt(f'{f}_03_{sd}', True); w0 = w0 + er
    off = w0 - np.array(p0, float); print('tip miss mm', round(1000 * float(np.linalg.norm(er)), 1), flush=True); g.arm(sd, [(t, np.array(p, float) + off, d, n, e) for t, p, d, n, e in keys])
def rbox(c, s, mat, r=.03, k=5):
    """box with round vertical edges"""
    a = np.concatenate([np.linspace(i * np.pi / 2, (i + 1) * np.pi / 2, k) for i in range(4)]); x = np.cos(a) * r + np.sign(np.cos(a + 1e-6 * 0) + 1e-9) * 0; P = []; sx, sy = s[0] / 2 - r, s[1] / 2 - r; cn = np.repeat(np.array([[1, 1], [-1, 1], [-1, -1], [1, -1]]), k, 0); p2 = cn * [sx, sy] + r * np.stack([np.cos(a), np.sin(a)], -1); m = len(p2); e = min(.006, s[2] * .2)
    for z, q in ((-s[2] / 2, 1 - e / s[0]), (-s[2] / 2 + e, 1), (s[2] / 2 - e, 1), (s[2] / 2, 1 - e / s[0])): P.append(np.c_[p2 * q, np.full(m, z)])
    P = np.vstack(P) + np.asarray(c, float); F = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(3) for i in range(m)] + [tuple(range(m))[::-1], tuple(range(3 * m, 4 * m))]; return poly('rb', P, F, mat)
class Desk(St):
    def room(s): office(s, 5.0); desk(s)
@shot
class s06(Desk):
    """macro: the envelope on the desk, a finger runs along the only thing written on it: a name"""
    def build(s):
        s.room(); [setattr(b.o, 'hide_render', True) for b in s.pile]; z = .7945; s.L = Letter(); s.L.shape(bend=-.03, roll=.02); s.L.put(Matrix.Translation((-.04, .02, z + .003)) @ Matrix.Rotation(math.radians(5), 4, 'Z')); g = s.g = Guy('hmil', (.10, .72, 0), 0); g.realskin('l'); w = g.w; g.pose([(t, {'spine_01': (22, 0, 0), 'spine_02': (10, 0, 0), 'spine_03': (8, 0, 0), 'head': (20, 0, 0)}, (0, -.05, 0)) for t in (0, 3.2)])
        T = lambda x: (V(x, -.008, z + .012), (-.52, -.78, -.42), (-.35, .0, -1), w((.50, .10, 1.0))); tipkeys(g, 'l', [(0, *T(.050)), (.8, *T(.046)), (2.4, *T(-.085)), (3.2, *T(-.095))]); area((-.6, -.5, 1.5), (0, 0, z), .35, 7, WARM)
    def frame(s, t, d): s.set(t); kcam([(0, V(-.10, -.30, 1.13), V(-.02, .035, .795), 50), (d, V(-.02, -.24, 1.07), V(-.035, .03, .795), 50)], t, focus=(-.04, .02, .796), fstop=7, shake=.001)
def facade(y=0, w=7, floors=3, x0=0, mat='brk'):
    """a brick town house with sash windows, sills, lintels and a stone base; faces -y"""
    'brk' in M or (scan('brk', 'red_brick_03', 1.5, val=.9, bump=.8), scan('ston', 'concrete_wall_006', 1.2, tint=(.95, .88, .76)), plain('sash', (.72, .70, .62), .6, (.6, .56, .46), dirt=(.25, .2, .15)), plain('doorp', (.030, .085, .055), .42, (.02, .06, .04), dirt=(.1, .08, .05)))
    if 'pane' not in M: m, n = look.new('pane'); b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (.012, .016, .020, 1), 'Roughness': .05, 'Specular IOR Level': .9}); q = n('ShaderNodeBump', i={'Strength': .08, 'Distance': .01}); n.link(n.noise(n('ShaderNodeTexCoord').outputs['Object'], 1.6, 2), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); out(n, b.outputs[0], False)
    H = 3.3; bx((x0, y + .2, floors * H / 2 + .5), (w, .4, floors * H + 1.0), mat, .01); bx((x0, y - .03, .45), (w + .06, .14, .9), 'ston', .01); bx((x0, y - .12, floors * H + 1.05), (w + .3, .5, .22), 'ston', .02); bx((x0, y - .05, H + .55), (w + .05, .12, .14), 'ston', .01); n_ = int(w // 1.75)
    for f in range(floors):
        for i in range(n_):
            x = x0 + (i - (n_ - 1) / 2) * 1.75; z = 2.1 + f * H
            if f == 0 and i == n_ // 2: continue
            bx((x, y - .012, z), (1.02, .03, 1.75), 'pane', .002); [bx((x + k * .51, y - .035, z), (.07, .08, 1.82), 'sash', .006) for k in (-1, 1)]; [bx((x, y - .035 - .01 * (k == 0), z + k * .875), (1.074, .088, .065), 'sash', .006) for k in (-1, 0, 1)]; bx((x, y - .03, z), (.03, .05, 1.74), 'sash', .004); bx((x, y - .10, z - .96), (1.24, .24, .09), 'ston', .01); bx((x, y - .03, z + 1.0), (1.26, .10, .20), 'ston', .008)
    x = x0 + (n_ // 2 - (n_ - 1) / 2) * 1.75; bx((x, y - .03, 1.55), (1.0, .06, 2.2), 'doorp', .006); [bx((x + a * .24, y - .065, zz), (.34, .03, hh), 'doorp', .008) for a in (-1, 1) for zz, hh in ((1.0, .7), (1.95, .85))]; [bx((x + k * .60, y - .08, 1.6), (.18, .22, 2.4), 'ston', .01) for k in (-1, 1)]; bx((x, y - .14, 2.88), (1.6, .40, .18), 'ston', .015); cyl((x + .38, y - .085, 1.5), .028, .05, 'brass', axis=1); [bx((x, y - .30 - .30 * k, .42 - .16 * k), (1.7, .32, .16), 'ston', .012) for k in range(3)]; return x
def label(nm, img, c, w, h, rough=.6, R_=None):
    """a small print on a surface that faces -y; R_ lays it elsewhere"""
    nm in M or printed(nm, img, rough, .05); q = np.array([[-w / 2, 0, -h / 2], [w / 2, 0, -h / 2], [w / 2, 0, h / 2], [-w / 2, 0, h / 2]]); q = q @ np.array(R_).T if R_ is not None else q; return poly('lab', q + V(*c), [(0, 1, 2, 3)], nm, uv=np.array([[0, 0], [1, 0], [1, 1], [0, 1]]))
@shot
class s07(St):
    """one man in a far city: he comes out of his house in Boston and has no idea that hundreds of letters are looking for him"""
    def build(s):
        garden(.9, 1.0, 26, 215, 4.4, 120); 'side' in M or (scan('side', 'concrete_pavement', 2.2), plain('brass', (.62, .42, .14), .34, (.40, .25, .08), metal=1)); facade(2.4, 7, 4); facade(2.6, 5.2, 4, -6.3, 'brk'); facade(2.5, 5.2, 3, 6.3, 'brk'); bx((0, 0, -.06), (24, 9, .12), 'side'); model('street_lamp_01', loc=(1.55, .9, 0)); bx((-.05, 2.385, 2.16), (.50, .02, .168), 'brass', .004); label('danb', 'danb', (-.05, 2.3735, 2.16), .485, .154, .4); model('planter_box_01', loc=(-1.75, 1.75, 0)); g = s.g = Guy('hgent', (-.05, .20, 0), -8); g.realskin(); feet(g); nod(g, 16, 12); hang(g, 'l'); w = g.w; g.arm('r', [(t, w((-.10, -.30, 1.17 + .008 * math.sin(2 * t))), g.d((.85, -.35, .30)), g.d((.1, .8, -.5)), w((-.46, .15, .92))) for t in (0, 1, 2, 3)]); g.fingers('r', dict(thumb=14, index=24, middle=30, ring=34, pinky=36)); smile(g); s.lv = leaves(26)
        area((-1.6, -2.4, 2.6), (0, .2, 1.4), .9, 60, WARM).visible_glossy = False
    def frame(s, t, d):
        s.set(t)
        for i, (o, ax, w, k_) in enumerate(s.lv): o.location = (-2.4 + ((i * .37 + .22 * t) % 1) * 4.8, -.8 + (i * .61 % 1) * 2.4, .15 + (i * .29 % 1) * 2.4 + .1 * math.sin(3 * t + i)) if i % 2 else (-2.2 + (i * .37 % 1) * 4.4, -.9 + (i * .61 % 1) * 2.8, .006); o.rotation_euler = Euler([w * t * x + i for x in ax]) if i % 2 else (0, 0, i)
        kcam([(0, V(.55, -3.0, .95), V(0, .3, 1.62), 27), (d, V(.35, -2.45, 1.15), V(0, .3, 1.52), 27)], t, focus=(0, .1, 1.4), fstop=8, shake=.004)
@shot
class s08(St):
    """a hand goes to the slot of the mail box, stops, and takes the letter back"""
    def build(s):
        street(ground=True); f, r = az(118), az(28); s.f, s.r = f, r; 'usm' in M or (plain('usm', (.018, .075, .26), .42, (.014, .055, .20), 30, .3, .001, spec=.4, dirt=(.10, .06, .03), dk=.55), plain('slit', (.004, .004, .005), .9), plain('steel', (.55, .55, .56), .28, metal=1) if 'steel' not in M else 0, printed('mail', 'mail', .5, .05)); R0 = Matrix.Rotation(math.atan2(r[1], r[0]), 4, 'Z'); B = f * 1.45 + r * .16; O = []
        O.append(rbox((0, 0, .72), (.52, .50, .86), 'usm', .03)); a = np.linspace(0, np.pi, 25); cr = np.stack([.26 * np.cos(a), .20 * np.sin(a)], -1); v = np.vstack([np.c_[cr[:, 0], np.full(25, y), cr[:, 1]] for y in (-.25, -.244, .244, .25)]); v[:25, [0, 2]] *= .985; v[-25:, [0, 2]] *= .985; O.append(poly('dome', v + V(0, 0, 1.15), [(j * 25 + i, j * 25 + i + 1, (j + 1) * 25 + i + 1, (j + 1) * 25 + i) for j in range(3) for i in range(24)] + [tuple(range(25)), tuple(range(99, 74, -1))], 'usm')); O += [bx((x, y, .15), (.05, .05, .30), 'usm') for x in (-.22, .22) for y in (-.2, .2)]
        O.append(bx((0, -.262, 1.175), (.40, .018, .16), 'usm')); O.append(bx((0, -.275, 1.215), (.36, .006, .030), 'slit')); O.append(poly('hd', *tube(np.array([[-.12, -.27, 1.13], [-.12, -.315, 1.125], [.12, -.315, 1.125], [.12, -.27, 1.13]]), .008, 10)[:2], 'steel' if 'steel' in M else 'usm')); q = np.array([[-.235, -.2525, .905], [.045, -.2525, .905], [.045, -.2525, 1.045], [-.235, -.2525, 1.045]]); O.append(poly('ml', q, [(0, 1, 2, 3)], 'mail', uv=np.array([[0, 0], [1, 0], [1, 1], [0, 1]])))
        O.append(label('danw', 'danw', (-.07, -.2515, 1.292), .20, .064)); W = Matrix.Translation(Vector(B)) @ R0; [setattr(o, 'matrix_world', W @ o.matrix_world) for o in O]; s.slot = np.array(W @ Vector((0, -.29, 1.215)))
        g = s.g = Guy('dred', tuple(f * .66 - r * .46), yawto(f) - 20); g.realskin('r'); nod(g, 14, -14, lean=5); hang(g, 'l'); d1, n1, S_ = f * .95 + r * .25 - V(0, 0, .02), V(0, 0, 1) - f * .1 - r * .15, s.slot; e = g.w((-.46, .2, .95)); C = lambda k: S_ - d1 / np.linalg.norm(d1) * (LL / 2 - .012 + k); arm_letter(g, 'r', [(0, C(.20), d1, n1, e), (.8, C(.005), d1, n1, e), (1.1, C(.0), d1, n1, e), (1.35, C(.012), d1, n1, e), (2.0, C(.17) + V(0, 0, .05), d1 + V(0, 0, .3), n1 - f * .4, e), (2.7, C(.22) + V(0, 0, .06), d1 + V(0, 0, .3), n1 - f * .4, e)]); fingers_letter(g, 'r', 0); s.L = Letter(); area(tuple(-f * .1 - r * .6 + V(0, 0, 2.0)), tuple(B + V(0, 0, 1.1)), .6, 22, WARM)
    def frame(s, t, d): s.set(t); s.L.shape(bend=-.07, roll=.03); s.L.put(held(s.g, 'r'), 180); f, r = s.f, s.r; kcam([(0, -r * .62 + f * .30 + V(0, 0, 1.60), s.slot - f * .10 - V(0, 0, .06), 38), (d, -r * .50 + f * .40 + V(0, 0, 1.55), s.slot - f * .12 - V(0, 0, .03), 38)], t, focus=tuple(s.slot), fstop=6, shake=.004)
class Pair(St):
    who = ('hcas', 'hlady'); a0 = 128; gd = 2.15; lens = 37; sp = .50
    def build(s):
        s.world(); f, r = az(s.a0), az(s.a0 - 90); s.f, s.r = f, r; h = .5 * 1.72; P = f * s.gd; H = s.H = P + V(0, 0, 1.12); a = s.a = Guy(s.who[0], tuple(P - r * s.sp), yawto(r) - 14); b = s.b = Guy(s.who[1], tuple(P + r * s.sp), yawto(-r) + 14, seed=2); [q.realskin('r') for q in (a, b) if q.nm not in ('girl', 'boy')]; [feet(q, .05) for q in (a, b)]; nod(a, 5, -4); nod(b, 11, 4); hang(a, 'l'); hang(b, 'l'); smile(a); smile(b, t=(.9,)); pass_(a, b, H, r, f, .5); s.L = Letter(); area(tuple(-f * .2 - r * .8 + V(0, 0, 2.2)), tuple(H), .7, 30, WARM); s.extra()
    def world(s): street(ground=True)
    def extra(s): pass
    def frame(s, t, d): s.set(t); s.L.shape(bend=-.07 + .04 * math.sin(4 * t), roll=.03); s.L.put(held(s.a, 'r')) if t < .62 else s.L.put(held(s.b, 'r'), 180); f, r, H = s.f, s.r, s.H; kcam([(0, V(0, 0, 1.5) - r * .30, H + V(0, 0, .16), s.lens), (d, V(0, 0, 1.46) + r * .10 + f * .1, H + V(0, 0, .15) + r * .05, s.lens)], t, focus=tuple(H), fstop=5, shake=.005)
@shot
class s09(Pair): """from hand to hand, to a friend you know"""; who = ('dred', 'hcas'); a0 = 132
@shot
class s11(Pair):
    """and that friend to another friend, over the garden"""
    who = ('hcas', 'hasw'); a0 = 60
    def world(s): garden(1.0, 1.0, 32, -60, 4.2); 'lawn' in M or scan('lawn', 'grass_path_2', 1.8, sat=1.1); bx((0, 0, -.05), (9, 9, .1), 'lawn')
@shot
class s12(Pair): """match cut: other hands, same letter"""; who = ('dafw', 'dafm'); a0 = 95; gd = 1.15; lens = 44; sp = .55
@shot
class s10(St):
    """on the map a red thread goes from pin to pin, every friend a little closer to Boston"""
    PT = [('omaha', 0, 0), (None, .155, .060), (None, .300, .020), (None, .455, .085), ('boston', 0, 0)]
    def build(s):
        office(s, 5.0); 'pinr' in M or (plain('pinr', (.62, .018, .012), .30, (.45, .012, .010), spec=.5), plain('steel', (.55, .55, .56), .28, metal=1)); 'yarn' in M or plain('yarn', (.55, .020, .016), .9, (.38, .012, .010), 900, .8, .0006); o, b = onmap('omaha') + V(-.012, 0, .004), onmap('boston'); s.P = [o, o + (b - o) * .27 + V(0, 0, -.045), o + (b - o) * .50 + V(0, 0, .035), o + (b - o) * .76 + V(0, 0, -.018), b]; s.pins = []
        for i, p in enumerate(s.P): dr = V(-.25 + .1 * i, .92, .30); dr /= np.linalg.norm(dr); R_ = Vector(-dr).to_track_quat('Z', 'Y').to_matrix().to_4x4(); L = [poly('pinh', *_ball(.0085, 18), 'pinr'), cyl((0, 0, -PIN / 2), .0009, PIN, 'steel', 12), cyl((0, 0, -.0095), .0042, .011, 'pinr', 20, r2=.0062)]; s.pins.append((L, p, dr, R_))
        s.y = poly('yarn', *tube(np.array([[0, 0, i * .01] for i in range(80)]), .0016, 8)[:2], 'yarn')
    def frame(s, t, d):
        s.set(t); q = np.clip(t / (d - .35) * 4, 0, 4); hd = [p - dr * (PIN * .72 - .014) for _, p, dr, _ in s.pins]
        for i, (L, p, dr, R_) in enumerate(s.pins): k = 1 if i == 0 or i == 4 else ease((q - i + .35) / .3); [setattr(o, 'matrix_world', Matrix.Translation(Vector(p - dr * (PIN * .72 + .10 * (1 - k)))) @ R_ if k > 0 else Matrix.Translation((0, 0, -9))) for o in L]
        u = np.linspace(0, max(q, .03), 80); i = np.minimum(u.astype(int), 3); w = (u - i)[:, None]; A = np.array(hd); Q = A[i] * (1 - w) + A[i + 1] * w; Q[:, 2] -= (.035 * w * (1 - w))[:, 0]; Q[:, 1] -= .001; s.y.data.vertices.foreach_set('co', tube(Q, .0016, 8)[0].astype(np.float32).ravel()); s.y.data.update(); c = Q[-1]; w_ = ease((t - .55 * d) / (.45 * d)); md = (hd[0] + hd[4]) / 2 + V(0, 0, .02); g_ = c * (1 - w_) + md * w_; di = .62 + 1.22 * w_; kcam([(0, g_ + V(-.10, -di, -.10), g_ + V(0, 0, .02), 38), (9, g_ + V(-.10, -di, -.10), g_ + V(0, 0, .02), 38)], t, focus=tuple(c), fstop=5, shake=.002)
@shot
class s13(St):
    """most letters got lost on the way: this one slides into the gutter"""
    def build(s):
        garden(.55, .8, 16, 160, 4.0, 60); 'asp' in M or (scan('asp', 'asphalt_02', 1.4, val=.42, tint=(1, .93, .85), rough=(.35, .8)), scan('kerb', 'concrete_wall_006', .9), scan('side', 'concrete_pavement', 2.2), plain('iron', (.050, .042, .036), .5, (.12, .055, .025), 26, .6, .002, metal=.6, dirt=(.20, .085, .03)), plain('hole', (.004, .004, .005), .9)); bx((0, -1.52, -.05), (5, 2.6, .10), 'asp'); bx((-1.6, .13, -.05), (2.54, .7, .10), 'asp'); bx((1.6, .13, -.05), (2.54, .7, .10), 'asp'); bx((0, .56, .02), (5, .16, .24), 'kerb', .02); bx((0, 1.9, .06), (5, 2.5, .15), 'side'); bx((0, .1, -.42), (5, 3, .1), 'hole'); [bx((x_, .13, -.25), (.02, .75, .4), 'kerb') for x_ in (-.37, .37)]; [bx((0, y_, -.25), (.8, .02, .4), 'kerb') for y_ in (-.24, .49)]
        [bx((-.31 + .062 * i, .13, -.012), (.030, .56, .034), 'iron', .004) for i in range(11)]; [bx((0, y, -.010), (.72, .05, .040), 'iron', .005) for y in (-.18, .13, .44)]; [bx((x, .13, -.010), (.05, .66, .040), 'iron', .005) for x in (-.345, .345)]; s.lv = leaves(46, 8); g = np.random.default_rng(4)
        for o, ax, w, k in s.lv: x, y = g.uniform(-1.3, 1.3), g.normal(.25, .18) if g.random() < .7 else g.uniform(-1.2, .4); y = min(y, .44); o.location = (x, y, .010 + .012 * g.random()); o.rotation_euler = (g.normal() * .2, g.normal() * .2, g.uniform(0, 6)); o.scale = (k * 1.25,) * 3
        label('dany', 'dany', (.13, -.33, .004), .155, .099, .9, Matrix.Rotation(.30, 3, 'Z') @ Matrix.Rotation(-math.pi / 2, 3, 'X')); s.L = Letter(seed=4); area((-1.1, -.7, 1.3), (0, .1, 0), .5, 13, WARM); area((1.2, .9, 1.2), (0, .1, 0), .6, 8, COLD)
    def frame(s, t, d): s.set(t); k = ease(t / 1.5); a = .9 * k; s.L.shape(bend=.25 * math.sin(3 * t) * (1 - k) + .10, wave=.004 * (1 - k), ph=8 * t); s.L.put(Matrix.Translation((-.36 + .345 * k, -.30 + .36 * k, .055 + .05 * math.sin(math.pi * k) - .035 * k - .10 * ease((t - 1.5) / .5))) @ Euler((-.12 - .75 * ease((t - .9) / .7), .25 * (1 - k), .35 + .45 * k)).to_matrix().to_4x4()); kcam([(0, V(.42, -.92, .72), V(-.10, .02, .0), 42), (d, V(.26, -.70, .58), V(0, .08, -.01), 42)], t, focus=(0, .02, .02), fstop=5, shake=.004)
@shot
class s14(St):
    keep = ('worksuit', 'elegantsuit', 'casualsuit')
    """six people in a row; the letter goes from hand to hand to the man in the hat"""
    W = ('dold', 'hlady', 'dafm', 'hasw', 'hcas', 'dafw', 'hgent')
    def build(s):
        street(ground=True); f, r = az(100), az(10); s.f, s.r = f, r; A, B = f * 3.3 - r * 1.06, f * 4.9 + r * 1.22; dr = (B - A) / np.linalg.norm(B - A); s.G = []
        for i, nm in enumerate(s.W): p = A + (B - A) * i / 6; g = Guy(nm, tuple(p), yawto(-f) + 10 + (12 if i < 3 else -10), seed=i + 1, **(dict(count=42000 if i < 2 else 30000, steps=12 if i < 2 else 8) if nm in cast.HAIR and nm != 'dafw' else {})); feet(g, .05); y = -24 if i > 2 else 24; nod(g, 8 if i in (1, 2, 3) else 4, y if i != 2 else 14); hang(g, 'l'); smile(g, t=(.3 + .2 * i,)); s.G.append(g); hang(g, 'r') if i not in (2, 3) else 0
        a, b = s.G[2], s.G[3]; H = s.H = (V(*a.mw.translation) + V(*b.mw.translation)) / 2 - f * .30 + V(0, 0, 1.13); side = (B - A) * V(1, 1, 0); side /= np.linalg.norm(side); arm_letter(b, 'r', [(t, H, tuple(-side * .9 + V(0, 0, .1)), tuple(V(0, 0, .7) - f * .7), b.w((-.45, .2, .85))) for t in (0, 3)]); fingers_letter(b, 'r', 0); arm_letter(a, 'l', [(t, H, tuple(side * .9 - V(0, 0, .1)), tuple(V(0, 0, .7) - f * .7), a.w((.45, .2, .9))) for t in (0, 3)]); fingers_letter(a, 'l', 0); s.L = Letter(); s.th = Threads([(i, i + 1, .1 + .3 * i, .3) for i in range(6)]); s.th.fwd = -f * .6; area(tuple(-r * 1.0 + V(0, 0, 2.6)), tuple(f * 2.8 + V(0, 0, 1.2)), .9, 120, WARM)
    def frame(s, t, d): s.set(t); s.L.shape(bend=-.06); s.L.put(held(s.G[3], 'r'), 180); s.th.go([chest(g) for g in s.G], t); f, r = s.f, s.r; kcam([(0, -r * .35 - f * .3 + V(0, 0, 1.95), f * 4.0 - r * .10 + V(0, 0, 1.02), 33), (d, r * .10 - f * .45 + V(0, 0, 1.85), f * 4.0 - r * .06 + V(0, 0, 1.02), 33)], t, focus=tuple(s.H), fstop=11, shake=.005)
