# v3: "you" build the machine around the cold cutlets. One plank box collects every part; it only looks like a fridge at the very end.
class PBox:
    """a rough plank box, waist high, open at the top: 90 x 62 x 100 cm"""
    W, DP, HT, TH, N = .90, .62, 1.00, .028, 6
    def __init__(s, loc=(0, -.05, 0)):
        metals(); plain('pine', (.64, .43, .22), .78, (.54, .34, .16), 22, .5, .0012, haze=False, dirt=(.22, .12, .05), dk=.45, dsc=7); s.c = Vector(loc); s.P = {}; g = np.random.default_rng(11); W, D_, H, T = s.W, s.DP, s.HT, s.TH; ph = H / s.N
        def plank(k, cen, size, nails):
            o = poly(k, *box((0, 0, 0), size, None, .006), 'pine', smooth=False); o.location = s.c + Vector(cen); L = [o]
            for nx, ny, nz in nails:
                v, f = lathe_cut([(0, 0), (.0095, 0), (.0085, .004), (0, .005)], None, 12); n = poly(k + 'n', v[:, [0, 2, 1]] * (1, -1, 1), f, 'steel', smooth=False); n.parent = o; n.location = (nx, ny, nz); L.append(n)
            s.P[k] = L
        for i in range(s.N):
            z = .02 + ph * i + ph / 2; h = ph - .008; j = g.uniform(-.006, .006)
            plank(f'front{i}', (j, -D_ / 2 + T / 2, z), (W, T, h), [(sx * (W / 2 - .035), -T / 2, 0) for sx in (-1, 1)])
            plank(f'back{i}', (-j, D_ / 2 - T / 2, z), (W, T, h), [(sx * (W / 2 - .035), T / 2, 0) for sx in (-1, 1)])
            for sx in (-1, 1): plank(f'side{i}_{sx}', (sx * (W / 2 - T / 2), j, z), (T, D_ - 2 * T - .004, h), [])
        plank('floor', (0, 0, .03), (W - 2 * T, D_ - 2 * T, .02), [])
    def show(s, k, on):
        for o in s.P[k]: o.hide_render = not on
    def place(s, k, off, tilt=0.0):
        o = s.P[k][0]
        if 'home' not in o: o['home'] = tuple(o.location)
        o.location = Vector(o['home']) + Vector(off); o.rotation_euler = (0, tilt, 0)
def hammer_obj():
    """a claw hammer: ash handle, forged head; the grip is at the origin, the head up +Z"""
    metals(); r = link(D.objects.new('hammer', None))
    for v, f, m in ((*box((0, 0, .10), (.030, .024, .30), None, .010), 'oak'), (*box((0, 0, .265), (.150, .040, .048), None, .012), 'iron'), (*box((.082, 0, .265), (.022, .034, .040), None, .004), 'steel')):
        o = poly('ham', v, f, m); o.parent = r
    return r
@shot
class v03(KDay):
    """you run in, and hammer the planks into a box: nail by nail, sawdust flying"""
    HITS = (.55, 1.15, 1.75, 2.35, 2.95)
    def build(s):
        s.day(); plain('saw', (.72, .52, .28), .9, (.55, .38, .18), 30, .2, haze=False); s.b = PBox(); b = s.b
        g = s.g = Guy('man', (.80, -.20, 0), -68); look.S.frame_set(1); bpy.context.view_layer.update()
        s.top = [f'front{i}' for i in range(2, b.N)]; s.ham = hammer_obj(); s.rn = np.random.default_rng(5).uniform(0, 1, (60, 5)); s.sw = []
        T = [i / 8 for i in range(34)]
        def lean(q):
            h = max((math.exp(-((q - x) / .10) ** 2) for x in s.HITS), default=0); return dict(pelvis=(6, 0, 0), spine_01=(9 + 7 * h, 0, 0), spine_02=(7 + 4 * h, 0, 0), neck_01=(6, 0, 0), head=(10, 0, 0))
        g.pose([(q, lean(q), (0, 0, -.02)) for q in T])
        for sd, k in (('l', 1), ('r', -1)): g.step(sd, [(0, k * .14, -.04 - .10 * k, 0)])
        area((-1.3, -2.0, 2.1), (0, -.1, .7), 1.0, 34, (1.0, .90, .76)); area((1.7, -1.0, 1.5), (.3, -.1, .9), .7, 12, (.72, .84, 1.0)); area((.3, 1.0, 1.9), (0, 0, .9), .5, 9, (1.0, .80, .58))
        keys = []
        for i in range(int(4.2 * 30)):
            q = i / 30; grip, ang = s.swing(q); keys.append((q, grip + Vector((0, .085, .028)), Vector((0, -1, 0)), Vector((0, 0, -1)), grip + Vector((.20, .16, -.02))))
        g.arm('l', keys); g.fingers('l', dict(thumb=42, index=70, middle=75, ring=78, pinky=80))
    def nail(s, i): return s.b.c + Vector((s.b.W / 2 - .09, -s.b.DP / 2 + s.b.TH / 2, .02 + s.b.HT / s.b.N * (i + 1) + .004))
    def cur(s, t):
        c = 0
        while c < len(s.HITS) - 1 and t > s.HITS[c] + .15: c += 1
        return c
    def swing(s, t):
        """grip point and wind-up angle of the hammer at time t: wind up, strike, small bounce"""
        c = s.cur(t); h = s.HITS[c]; w = t - h; tgt = s.nail(min(2 + c, s.b.N - 1))
        if c and w < -.45: tgt = s.nail(min(1 + c, s.b.N - 1)).lerp(tgt, ease((t - s.HITS[c - 1] - .15) / .15))
        ang = 70 * ease((w + .50) / .30) if w < -.12 else 70 * (1 - ((w + .12) / .12) ** 2) if w < 0 else 22 * math.sin(math.pi * min(1, w / .28))
        return tgt + Vector((.265, 0, .078 + .07 * ang / 70)), ang
    def frame(s, t, d):
        s.set(t); b = s.b
        # each hit seats one more plank: it arrives just before the blow
        for k, h in zip(s.top, s.HITS):
            u = ease((t - (h - .46)) / .32); b.show(k, t > h - .46); j = .008 * math.exp(-14 * max(0, t - h)) * math.sin(70 * max(0, t - h)); b.place(k, (0, -.30 * (1 - u), .22 * (1 - u) ** 2 + j), .22 * (1 - u))
        grip, ang = s.swing(t); s.ham.location = grip; s.ham.rotation_euler = (0, -math.radians(90 - ang), 0)
        for o in s.sw: D.objects.remove(o)
        s.sw = []; L = []; S0 = sphere(6, 4)
        for x in s.HITS:
            q = t - x
            if 0 <= q < .55:
                p0 = s.nail(min(2 + s.HITS.index(x), b.N - 1))
                for aa, bb, cc, dd, ee in s.rn:
                    p = p0 + Vector(((aa - .5) * 1.1 * q, -(.25 + .5 * bb) * q, (.2 + .7 * cc) * q - 2.4 * q * q)); L.append((S0[0] * (.004 + .006 * dd) * (1 - q / .55) * (1.6, 1, .5) + np.array(p), S0[1]))
        if L: s.sw.append(poly('saw', *merge(L), 'saw'))
        kcam([(0, V(-.85, -2.60, 1.62), V(.26, -.15, .92), 34), (d, V(-.50, -2.15, 1.45), V(.30, -.20, .90), 37)], t, focus=(.3, -.33, 1.0), fstop=6, shake=.004)

def canister():
    """a can of expanding foam, held upside down: red body, label, valve and a long straw. origin = where the hand grips, straw points along -Z"""
    metals(); plain('canred', (.55, .03, .02), .35, (.45, .02, .02), 8, .1, metal=.5, haze=False); plain('canwhite', (.85, .84, .80), .5, haze=False); plain('straw', (.80, .12, .05), .4, haze=False)
    r = link(D.objects.new('can', None))
    def add(prof, m, z=0):
        v, f = lathe_cut(prof, None, 40); o = poly('canp', v + V(0, 0, z), f, m); o.parent = r
    add([(0, -.10), (.020, -.10), (.040, -.085), (.043, -.075), (.043, .15), (.038, .165), (0, .165)], 'canred'); add([(.0436, -.03), (.0436, .09)], 'canwhite')
    add([(.040, -.088), (.046, -.084), (.046, -.078), (.040, -.074)], 'steel'); add([(0, -.135), (.012, -.135), (.012, -.10)], 'steel')
    o = poly('straw', *tube(np.array([(0, 0, -.13), (0, 0, -.20), (0, 0, -.30)]), .0055, 10), 'straw'); o.parent = r
    return r
def foam_obj(name, C, R, seed, mat='foam'):
    """one body of expanding foam: many blobs melted into a single lumpy skin"""
    g = np.random.default_rng(seed); S0 = sphere(12, 8); L = [(S0[0] * r + c, S0[1]) for c, r in zip(C, R)]
    o = poly(name, *merge(L), mat); m = o.modifiers.new('melt', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .009; m.use_smooth_shade = True
    tx = D.textures.get('foamtx') or D.textures.new('foamtx', 'CLOUDS'); tx.noise_scale = .035; tx.noise_depth = 3; dp = o.modifiers.new('lump', 'DISPLACE'); dp.texture = tx; dp.strength = .022; dp.mid_level = .5; dp.texture_coords = 'GLOBAL'
    return o
@shot
class v10(KDay):
    """you spray foam into the wall: it pours from the straw, swells, fills the gap and bulges over the top"""
    GAP = .11
    def build(s):
        s.day(); plain('liner', (.50, .53, .55), .55, (.40, .43, .46), 30, .15, .0004, metal=.6, haze=False); plain('foam', (.93, .78, .42), .85, (.80, .60, .26), 40, .8, .002, spec=.25, haze=False)
        s.b = b = PBox((0, -.45, 0)); W, D_, H, T = b.W, b.DP, b.HT, b.TH
        for i in range(b.N):                                                   # front wall cut open so the gap inside the wall is seen
            o = b.P[f'front{i}'][0]; o.scale = (.34, 1, 1); o.location.x = b.c.x - W / 2 + .17 * W
            for n in b.P[f'front{i}'][1:]: n.hide_render = True
        s.y = b.c.y - D_ / 2 + T + s.GAP / 2; s.x0, s.x1 = b.c.x - W / 2 + .06, b.c.x + W / 2 - .06
        poly('liner', *box((b.c.x, b.c.y - D_ / 2 + T + s.GAP + .006, H / 2 + .02), (W - 2 * T, .012, H - .03)), 'liner', smooth=False)
        g = s.g = Guy('man', (.26, .03, 0), -6); look.S.frame_set(1); bpy.context.view_layer.update()
        g.pose([(i / 6, dict(pelvis=(5, 0, 0), spine_01=(8, 0, 0), spine_02=(8 + 1.5 * math.sin(i * .5), 0, 0), neck_01=(8, 0, 0), head=(14, 0, 0)), (0, 0, -.03)) for i in range(30)])
        for sd, k in (('l', 1), ('r', -1)): g.step(sd, [(0, k * .14, -.04 - .10 * k, 0)])
        s.can = canister(); keys = []
        for i in range(int(4.2 * 30)):
            q = i / 30; gp = s.grip(q); keys.append((q, gp + Vector((.052, .058, .030)), Vector((-.45, -1, -.05)), Vector((-1, .45, 0)), gp + Vector((.22, .16, -.02))))
        g.arm('l', keys); g.fingers('l', dict(thumb=25, index=40, middle=48, ring=52, pinky=55))
        s.rn = np.random.default_rng(6).uniform(0, 1, (340, 6)); s.ob = []
        area((-1.3, -2.0, 2.1), (0, -.1, .7), 1.0, 30, (1.0, .90, .76)); area((1.7, -1.0, 1.5), (.3, -.1, .9), .7, 12, (.72, .84, 1.0)); area((.25, -1.1, 1.3), (.1, -.3, .6), .35, 7, (1.0, .92, .82))
    def aim(s, t): return s.x0 + .16 + (s.x1 - s.x0 - .22) * (.5 - .5 * math.cos(math.pi * ease((t - .2) / 3.0) * 1.0))
    def level(s, t): return .08 + .93 * ease((t - .35) / 3.0)
    def grip(s, t): return Vector((s.aim(t) + .015 * math.sin(7 * t), s.y, min(1.17, .66 + .48 * s.level(t)) + .28))
    def frame(s, t, d):
        s.set(t); gp = s.grip(t); s.can.location = gp
        for o in s.ob: D.objects.remove(o)
        s.ob = []; H = s.b.HT; lv = s.level(t) * H; C, R = [], []
        xa = s.x0 + .30 * (s.x1 - s.x0) - .02
        for a, b_, c, e, f, h in s.rn:
            x = xa + (s.x1 - xa) * a; near = math.exp(-((x - s.aim(t)) / .16) ** 2); top = min(lv * (1 + .16 * near), H + .02); z = .05 + c * max(0, top - .08); r = .030 + .030 * e
            C.append(np.array((x, s.y + (b_ - .5) * (s.GAP - 2 * r * .7), min(z, top - r * .4)))); R.append(r)
        if lv > H * .96:                                                      # it swells out over the rim
            k = (lv - H * .96) / (H * .05)
            for a, b_, c, e, f, h in s.rn[:40]: C.append(np.array((xa + (s.x1 - xa) * a, s.y + (b_ - .5) * s.GAP, H + .01 + .03 * c * min(1, k)))); R.append(.015 + .030 * e * min(1, k))
        s.ob.append(foam_obj('fill', C, R, 3))
        if .2 < t < 3.45:                                                     # the rope of foam from the straw to the pile
            a = np.array(gp) + (0, 0, -.30); zt = min(lv + .03, H + .03); u = np.linspace(0, 1, 22)
            P = np.stack([a[0] + .014 * np.sin(11 * u - 16 * t) * u, a[1] + .014 * np.cos(9 * u - 13 * t) * u, a[2] + (zt - a[2]) * u], -1)
            s.ob.append(foam_obj('jet', list(P), list(.0125 + .011 * u + .004 * np.sin(17 * u - 30 * t)), 4))
        kcam([(0, V(-.55, -2.55, 1.75), V(.05, -.45, .84), 34), (d, V(-.25, -2.10, 1.62), V(.07, -.50, .86), 37)], t, focus=(.05, -.7, .85), fstop=6, shake=.003)
# ---------- the whole loop, seen through the back of the box
def seemat(name, col, a=.30):
    if name in M: return name
    m, n = look.new(name); b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (*col, 1), 'Roughness': .12, 'Alpha': a, 'Metallic': .25, 'Emission Color': (*col, 1), 'Emission Strength': .06}); look.out(n, b.outputs[0]); M[name] = m; return name
class Loop(KDay):
    """left half = inside the box (cold coil), right half = the outer back wall (hot coil), compressor below"""
    def loop(s):
        s.day(); metals(); coppermat(); b = s.b = PBox((0, -.45, 0)); W, D_, H = b.W, b.DP, b.HT; c = b.c
        for i in range(b.N):
            o = b.P[f'front{i}'][0]; o.scale = (.5, 1, 1); o.location.x = c.x + W / 4
            for n in b.P[f'front{i}'][1:]: n.hide_render = True
        plain('liner', (.50, .53, .55), .55, (.40, .43, .46), 30, .15, .0004, metal=.6, haze=False)
        poly('liner', *box((c.x - W / 4, c.y - D_ / 2 + .10, H / 2), (W / 2 - .02, .012, H - .04)), 'liner', smooth=False)
        y = s.y = c.y - D_ / 2 - .035; px, pz = s.px, s.pz = .21, .012; s.pump = Pump((px, y, pz + .02), .50, False, 7, 130)
        hot = [(px + .06, y, .10), (.405, y, .10), (.405, y, .43)]
        for i in range(6): z = .43 + i * .095; a = .405 if i % 2 == 0 else .05; z2 = z + .095; hot += [(.455 - a, y, z)] + ([(.455 - a, y, z2)] if i < 5 else [])
        hot += [(.405, y, 1.04), (.05, y, 1.04)]; thin = [(.05, y, 1.04)]
        for k in range(40): u = k / 39; thin.append((.05 - .13 * u, y + .022 * math.sin(u * 8 * math.pi), 1.04 + .022 * (1 - math.cos(u * 8 * math.pi)) * .5))
        cold = [thin[-1], (-.40, y, 1.04), (-.40, y, .92)]
        for i in range(7): z = .92 - i * .105; a, e = (-.40, -.05) if i % 2 == 0 else (-.05, -.40); cold += [(a, y, z), (e, y, z)] + ([(e, y, z - .105)] if i < 6 else [])
        cold += [(-.05, y, .10), (px - .06, y, .10)]
        s.seg = []
        for P, mat, r in ((hot, seemat('seehot', (.95, .16, .03)), .017), (thin, seemat('seethin', (.85, .45, .15), .5), .008), (cold, seemat('seecold', (.05, .45, .95)), .017)):
            P = [p for j, p in enumerate(P) if not j or np.linalg.norm(np.subtract(p, P[j - 1])) > 1e-4]; q, ln = rpath(P, .035, 10); poly('pipe_' + mat, *tube(q, r, 16), mat); s.seg.append((q, ln, r))
        s.path = np.vstack([q for q, *_ in s.seg]); s.l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.path, axis=0), axis=1))]
        s.lh = s.seg[0][1]; s.lt = s.lh + s.seg[1][1]
        emit('bhot', (1.0, .22, .02), 5.0); emit('bwarm', (1.0, .62, .15), 4.0); emit('bcold', (.12, .75, 1.0), 4.5)
        for q in (s.seg[0], s.seg[2]):                                              # brass collars where the pipes join things
            for p, p2 in ((q[0][0], q[0][1]), (q[0][-1], q[0][-2])):
                d = (p2 - p) / (np.linalg.norm(p2 - p) + 1e-9); poly('collar', *tube(np.array([p, p + d * .022]), .024, 16), 'brass')
        s.rn = np.random.default_rng(12).uniform(0, 1, (90, 5)); s.ob = []
        area((-1.3, -2.0, 2.1), (0, -.5, .6), 1.0, 22, (1.0, .90, .76)); area((1.7, -1.4, 1.5), (.2, -.7, .7), .7, 9, (.72, .84, 1.0)); area((-.25, -1.2, 1.5), (-.22, -.6, .6), .4, 4, (.7, .85, 1.0))
    def flow(s, t):
        for o in s.ob: D.objects.remove(o)
        s.ob = []; S0 = sphere(10, 7); L = {'bhot': [], 'bwarm': [], 'bcold': []}; tot = s.l[-1]; n = int(tot / .046)
        for i in range(n):
            u = (i / n * tot + .30 * t) % tot; p = np.array([np.interp(u, s.l, s.path[:, k]) for k in range(3)])
            key, r = ('bhot', .0105) if u < s.lh else ('bwarm', .0055) if u < s.lt else ('bcold', .0105); L[key].append((S0[0] * r + p, S0[1]))
        for k, q in L.items():
            o = poly('flow', *merge(q), k); o.visible_shadow = False; s.ob.append(o)
        H = []
        for a, b_, c, e, f in s.rn:                                               # heat leaving the hot coil
            w = (t * .5 + a) % 1; p = V(.06 + .34 * b_ + .012 * math.sin(9 * w + 7 * c), s.y - .03 - .09 * w * e, .45 + .45 * c + .22 * w); H.append((S0[0] * np.array((.0025, .0025, .011)) * (1 - w) * (.5 + f) + p, S0[1]))
        o = poly('heat', *merge(H), 'bwarm'); o.visible_shadow = False; s.ob.append(o)
        s.pump.set(7.5 * t, t, None, 0.0); look.S.cycles.transparent_max_bounces = 64
@shot
class v05(Loop):
    """see-through: the cold liquid runs the coil inside, is pumped out as hot gas, sheds its heat outside, and goes back"""
    def build(s): s.loop()
    def frame(s, t, d):
        s.set(t); s.flow(t)
        kcam([(0, V(-.28, -2.45, .98), V(0, -.75, .58), 36), (d, V(.22, -2.25, .90), V(.01, -.76, .57), 38)], t, focus=(0, s.y, .6), fstop=9, shake=.002)
@shot
class v07(Loop):
    """the compressor close up: the cold gas goes in, the piston squeezes it, it leaves glowing hot"""
    def build(s): s.loop()
    def frame(s, t, d):
        s.set(t); s.flow(t)
        kcam([(0, V(.02, -1.65, .36), V(.20, -.80, .20), 42), (d, V(.34, -1.50, .30), V(.23, -.80, .20), 46)], t, focus=(s.px, s.y - .04, .15), fstop=5.6, shake=.002)
# ---------- the rest of the story
def lights3(): area((-1.3, -2.0, 2.1), (0, -.5, .6), 1.0, 30, (1.0, .90, .76)); area((1.7, -1.4, 1.5), (.2, -.6, .7), .7, 12, (.72, .84, 1.0)); area((.3, .3, 1.9), (0, -.4, .9), .5, 8, (1.0, .80, .58))
def puffs(name, P, R, mat, k=8, m=6):
    S0 = sphere(k, m); o = poly(name, *merge([(S0[0] * r + p, S0[1]) for p, r in zip(P, R)]), mat); o.visible_shadow = False; return o
def tap(t, hits):
    c = 0
    while c < len(hits) - 1 and t > hits[c] + .12: c += 1
    w = t - hits[c]; return c, (55 * ease((w + .45) / .28) if w < -.11 else 55 * (1 - ((w + .11) / .11) ** 2) if w < 0 else 18 * math.sin(math.pi * min(1, w / .24)))
@shot
class v04(KDay):
    """you pour ice over the cutlets: it works, and then it all melts into water"""
    def build(s):
        s.day(); icemat(); schnmat(); plain('water', (.80, .90, .95), .05, sc=10, bump=.1, spec=.5, haze=False) if 'water' not in M else None
        s.b = b = PBox((0, -.45, 0))
        for i in range(b.N):
            o = b.P[f'front{i}'][0]; o.scale = (.30, 1, 1); o.location.x = b.c.x - b.W / 2 + .15 * b.W
            for n in b.P[f'front{i}'][1:]: n.hide_render = True
        s.z = .46; plain('liner', (.50, .53, .55), .55, (.40, .43, .46), 30, .15, .0004, metal=.6, haze=False); poly('rack', *box((0, -.45, s.z - .008), (b.W - .07, b.DP - .07, .012)), 'liner')
        s.pl = plate_of((-.02, -.55, s.z + .002), 4); s.g = np.random.default_rng(2).uniform(0, 1, (110, 6)); s.ob = []; lights3()
    def frame(s, t, d):
        s.set(t); [D.objects.remove(o) for o in s.ob]; s.ob = []; melt = ease((t - 1.7) / 2.0); L = []
        for i, q in enumerate(s.g):
            x, y = -.38 + .76 * q[0], -.68 + .46 * q[1]; near = abs(x + .02) < .14 and abs(y + .55) < .13
            z = s.z + .028 + .05 * (i // 40) + .02 * q[2] + (.09 if near else 0); fall = ease((t - .1 - 1.1 * q[3]) / .45)
            if fall <= 0: continue
            m = max(.12, 1 - melt * (.6 + .5 * q[5])); v, f = cube(i % 12, .058)
            L.append((v * m @ rot(q[2] * 30, q[3] * 30, q[4] * 360).T + V(x, y, z - .025 * (1 - m) + (1.3 - z) * (1 - fall ** 2)), f))
        if L: s.ob.append(poly('cubes', *merge(L), 'ice'))
        if melt > .05:
            s.ob.append(poly('pool', *box((0, -.45, .045 + .06 * melt), (s.b.W - .07, s.b.DP - .07, .11 * melt + .002)), 'water'))
            S0 = sphere(8, 6); dr = []
            for j in range(26): ph = (t * 1.7 + j * .383) % 1; dr.append((S0[0] * np.array((.006, .006, .013)) + V(-.36 + .72 * ((j * .61) % 1), -.70 + .04 * (j % 3), s.z - .02 - .34 * ph * ph), S0[1]))
            s.ob.append(poly('drops', *merge(dr), 'water'))
        kcam([(0, V(-.35, -2.05, 1.85), V(.02, -.55, .55), 38), (d, V(-.10, -1.55, 1.25), V(.04, -.60, .42), 44)], t, focus=(0, -.60, .5), fstop=6, shake=.003)
@shot
class v05b(Loop):
    """you bend a copper pipe round and round the walls and tap the clips in with a hammer"""
    HITS = (.7, 1.45, 2.2, 2.95)
    def build(s):
        s.loop(); [setattr(o, 'hide_render', True) for o in D.objects if o.name.startswith(('pipe_', 'collar')) or o.name.startswith('pump') or o.parent and o.parent.name.startswith(('pump', 'shaft'))]
        s.clip = [V(-.385, s.y, .92 - .105 * i) for i in range(4)]; s.cl = [poly('clip', *box(tuple(p), (.034, .052, .046), None, .012), 'brass') for p in s.clip]
        g = s.g = Guy('man', (-.74, -.66, 0), 74); look.S.frame_set(1); bpy.context.view_layer.update()
        g.pose([(i / 8, dict(pelvis=(6, 0, 0), spine_01=(9, 0, 0), spine_02=(8, 0, 0), neck_01=(6, 0, 0), head=(8, 0, 0)), (0, 0, -.03)) for i in range(34)])
        for sd, k in (('l', 1), ('r', -1)): g.step(sd, [(0, k * .14, -.02 - .10 * k, 0)])
        s.ham = hammer_obj(); keys = []
        for i in range(int(4.2 * 30)):
            q = i / 30; gp, _ = s.swing(q); keys.append((q, gp + Vector((0, .085, .028)), Vector((0, -1, 0)), Vector((0, 0, -1)), gp + Vector((-.20, .14, -.04))))
        g.arm('r', keys); g.fingers('r', dict(thumb=42, index=70, middle=75, ring=78, pinky=80)); s.cp = None
    def swing(s, t):
        c, ang = tap(t, s.HITS); tgt = Vector(s.clip[c])
        if c and t < s.HITS[c] - .45: tgt = Vector(s.clip[c - 1]).lerp(tgt, ease((t - s.HITS[c - 1] - .12) / .16))
        return tgt + Vector((-.265, 0, .10 + .06 * ang / 55)), ang
    def frame(s, t, d):
        s.set(t); s.pump.root.location = (0, 0, -9)
        if s.cp: D.objects.remove(s.cp)
        q, ln, r = s.seg[2]; n = max(6, int(len(q) * ease((t + .15) / 3.0))); s.cp = poly('bend', *tube(q[:n], .017, 16), 'copper')
        for o, p, h in zip(s.cl, s.clip, s.HITS): o.hide_render = t < h - .25; o.location.z = 0; o.location.y = -.04 * (1 - ease((t - h + .05) / .06))
        gp, ang = s.swing(t); s.ham.location = gp; s.ham.rotation_euler = (0, math.radians(90 - ang), 0)
        kcam([(0, V(-.05, -2.75, 1.35), V(-.33, -.72, .66), 36), (d, V(.10, -2.30, 1.15), V(-.33, -.75, .64), 40)], t, focus=(-.3, s.y, .7), fstop=7, shake=.004)
class Frosty(Loop):
    def frost_init(s, n=1100):
        q, ln, r = s.seg[2]; g = np.random.default_rng(31); i = g.integers(0, int(len(q) * .93), n); d = g.normal(0, 1, (n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; s.fp = q[i] + d * r * 1.05; s.fr = g.uniform(.004, .011, n); s.fo = g.uniform(0, 1, n) * .6 + .4 * i / len(q); s.fz = None
        plain('frost', (.93, .97, 1.0), .75, (.75, .85, .95), 60, .9, .002, emi=(.6, .75, 1.0), es=.12, haze=False)
    def frost(s, u, big=1.0):
        if s.fz: D.objects.remove(s.fz); s.fz = None
        k = np.clip((u - s.fo) * 5, 0, 1); m = k > .02
        if m.any(): s.fz = puffs('frostp', s.fp[m], s.fr[m] * k[m] * big, 'frost', 7, 5)
@shot
class v08(Frosty):
    """the thin tube: the liquid squirts out into the wide pipe, the pressure drops and frost blooms"""
    def build(s): s.loop(); s.frost_init(1100); emit('mist', (.75, .92, 1.0), 3.0); s.mr = np.random.default_rng(3).uniform(0, 1, (260, 4)); s.ms = None
    def frame(s, t, d):
        s.set(t); s.flow(t); s.frost(ease((t - .7) / 2.4) * .50, .55)
        if s.ms: D.objects.remove(s.ms)
        a = np.array((-.08, s.y - .022, 1.04)); P, R = [], []
        for u, v_, w_, e in s.mr:
            k = (t * 2.2 + u) % 1; P.append(a + np.array((-.24 * k, (v_ - .5) * .09 * k - .012, (w_ - .5) * .13 * k - .05 * k * k))); R.append(.0022 + .004 * e * k * (1 - k) * 3)
        s.ms = puffs('mistp', P, R, 'mist', 6, 4)
        kcam([(0, V(.02, -1.55, 1.22), V(-.04, -.80, 1.02), 46), (d, V(-.30, -1.45, 1.10), V(-.22, -.80, .94), 50)], t, focus=(-.1, s.y, 1.02), fstop=4.5, shake=.002)
@shot
class v11(Frosty):
    """the pump never stops: ice piles up on everything"""
    def build(s): s.loop(); s.frost_init(3000)
    def frame(s, t, d):
        s.set(t); s.flow(t * 1.8); u = ease((t + .1) / (d * .9)); s.frost(.25 + .8 * u, .55 + .75 * u)
        kcam([(0, V(-.55, -2.00, 1.00), V(-.15, -.78, .62), 40), (d, V(-.40, -1.55, .92), V(-.20, -.80, .62), 46)], t, focus=(-.22, s.y, .65), fstop=7, shake=.003)
@shot
class v09(KDay):
    """the warm kitchen keeps pushing heat in through the planks"""
    def build(s):
        s.day(); s.b = PBox((0, -.45, 0)); ball('spark', (1.0, .28, .02), 3.0); ball('spark2', (1.0, .55, .10), 2.4); s.rn = np.random.default_rng(9).uniform(0, 1, (520, 6)); s.sp = []; lights3()
    def frame(s, t, d):
        s.set(t); [D.objects.remove(o) for o in s.sp]; s.sp = []; L = [[], []]
        for a, b, c, e, f, h in s.rn:
            w = (t * .55 + a) % 1; side = int(b * 3); z = .12 + .84 * c
            if side == 0: p0, q = np.array([-1.15, -.5 - .5 * e, z + .2]), np.array([-.46, -.70 + .5 * e, z])
            elif side == 1: p0, q = np.array([1.15, -.5 - .5 * e, z + .2]), np.array([.46, -.70 + .5 * e, z])
            else: p0, q = np.array([-.5 + e, -1.55, z + .25]), np.array([-.42 + .84 * e, -.765, z])
            k = w * w * (3 - 2 * w); p = p0 * (1 - k) + q * k; p[2] += .045 * math.sin(8 * w + 9 * h); L[int(h > .5)].append((p, (.005 + .005 * f) * min(1, (1 - w) * 6, w * 5) + 1e-5))
        for i, q in enumerate(L): s.sp.append(puffs('sparks', [p for p, _ in q], [r for _, r in q], ('spark', 'spark2')[i]))
        kcam([(0, V(-1.25, -2.60, 1.60), V(.0, -.50, .58), 36), (d, V(-.75, -2.45, 1.40), V(.0, -.50, .56), 40)], t, focus=(0, -.76, .6), fstop=8, shake=.003)
@shot
class v12(Loop):
    """you screw on a thermostat and turn it: when it is cold enough the pump stops by itself"""
    def build(s):
        s.loop(); [setattr(o, 'hide_render', True) for o in D.objects if o.name.startswith(('pipe_', 'collar', 'liner'))]; b = s.b
        for i in range(b.N): o = b.P[f'front{i}'][0]; o.scale = (1, 1, 1); o.location.x = b.c.x
        s.k = V(.21, s.y - .02, .74); plain('dialp', (.88, .89, .90), .45, haze=False); emit('lampg', (.1, 1.0, .25), 6.0); emit('lampr', (1.0, .08, .03), 6.0)
        def disc(n, r, dep, off, m): v, f = lathe_cut([(0, 0), (r, 0), (r, dep * .7), (r * .9, dep), (0, dep)], None, 48); o = poly(n, v[:, [0, 2, 1]] * (1, -1, 1), f, m, smooth=False); o.location = s.k + V(0, off, 0); return o
        disc('plate', .115, .02, .02, 'dialp'); s.kn = disc('knobb', .055, .045, 0, 'steel'); poly('mark', *box((0, -.048, .030), (.012, .006, .045)), 'lampr').parent = s.kn
        for i, a in enumerate(range(-120, 121, 30)): poly('tick', *box(tuple(s.k + V(.092 * math.sin(math.radians(a)), 0, .092 * math.cos(math.radians(a)))), (.008, .004, .016)), 'lampr' if i == 0 else 'iron')
        s.lamp = disc('lamp', .022, .02, 0, 'lampg'); s.lamp.location = s.k + V(0, 0, -.17)
        g = s.g = Guy('man', (.80, -.60, 0), -74); look.S.frame_set(1); bpy.context.view_layer.update()
        g.pose([(i / 8, dict(pelvis=(5, 0, 0), spine_01=(8, 0, 0), spine_02=(7, 0, 0), neck_01=(6, 0, 0), head=(8, 0, 0)), (0, 0, -.03)) for i in range(34)])
        for sd, k in (('l', 1), ('r', -1)): g.step(sd, [(0, k * .14, -.02 - .10 * k, 0)])
        keys = []
        for i in range(int(4.2 * 30)):
            q = i / 30; a = -1.6 + 2.6 * ease((q - .9) / .8); h = s.k + V(.075 + .02 * math.cos(a), .02, .02 * math.sin(a)); keys.append((q, Vector(h), Vector((-1, -.3, 0)), Vector((0, -.4 * math.cos(a), -1)), Vector(s.k) + Vector((.36, .16, -.08))))
        g.arm('l', keys); g.fingers('l', dict(thumb=25, index=35, middle=55, ring=65, pinky=70))
    def frame(s, t, d):
        s.set(t); stop = 2.4; s.pump.set(7.5 * (t if t < stop else stop + (1 - math.exp(-3 * (t - stop))) / 3), t, None, 0.0)
        s.kn.rotation_euler = (0, math.radians(-100 + 200 * ease((t - .9) / .8)), 0); on = t < stop; s.lamp.data.materials[0] = M['lampg' if on else 'lampr']
        kcam([(0, V(-.05, -2.35, 1.10), V(.26, -.80, .55), 40), (d, V(.10, -1.95, 1.02), V(.24, -.82, .52), 46)], t, focus=tuple(s.k), fstop=6, shake=.002)
@shot
class v13(KDay):
    """the door slams: it was a fridge all along; you hand your friend an ice cold cutlet"""
    def build(s):
        s.day(); schnmat(); s.b = b = PBox((0, -.45, 0)); plain('enamel', (.86, .87, .85), .22, (.80, .82, .80), 3, .05, spec=.5, haze=False); metals()
        s.sh = [poly('shell', *box((0, -.45, .515), (b.W + .03, b.DP + .02, 1.03), None, .07), 'enamel'), poly('top', *box((0, -.45, 1.045), (b.W + .06, b.DP + .05, .035), None, .015), 'enamel')]
        s.hg = link(D.objects.new('hinge', None)); s.hg.location = (-b.W / 2, -.45 - b.DP / 2 - .012, 0)
        s.door = [poly('door', *box((b.W / 2, -.035, .515), (b.W, .06, 1.0), None, .028), 'enamel'), poly('hd', *box((b.W - .09, -.095, .70), (.035, .035, .28), None, .012), 'steel'), poly('hd1', *box((b.W - .09, -.075, .82), (.028, .03, .028)), 'steel'), poly('hd2', *box((b.W - .09, -.075, .58), (.028, .03, .028)), 'steel')]
        for o in s.door: o.parent = s.hg
        g = s.g = kid((.78, -.88, 0), -28); look.S.frame_set(1); bpy.context.view_layer.update()
        g.pose([(i / 6, dict(spine_02=(2 + 2 * math.sin(.4 * i), 0, 0), head=(4, 8 * math.sin(.22 * i), 0)), (0, 0, .006 * math.sin(.7 * i))) for i in range(30)])
        look.S.frame_set(1); bpy.context.view_layer.update(); eat(s, g, Vector([float(x) for x in g.pt('head')]) + g.d((0, -.10, .035)), 1.18, (.9, 1.4, 1.8, 2.3, 3.0))
        g.arm('l', [(0, g.w((.19, .02, .66)), DN, -g.d((1, 0, 0)), g.w((.18, .05, .90)))])
        lights3()
    def frame(s, t, d):
        s.set(t); T = .75; u = ease((t - .15) / (T - .15)); j = .02 * math.exp(-9 * max(0, t - T)) * math.sin(40 * max(0, t - T))
        s.hg.rotation_euler = (0, 0, math.radians(-115 * (1 - u * u)) + j * .3)
        for o in s.sh: o.hide_render = t < T
        for k, L in s.b.P.items():
            for o in L: o.hide_render = t >= T
        kcam([(0, V(-.45, -2.30, 1.35), V(.0, -.60, .60), 40), (d, V(.45, -3.35, 1.55), V(.22, -.60, .76), 36)], t, focus=(0, -.78, .7), fstop=8, shake=.006 if T < t < T + .3 else .002)
