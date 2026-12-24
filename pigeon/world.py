# the Judean hills at dusk: one height function for every shot, terraces, limestone, shrubs, olive trees, woodpile, ancient city
from kit import *
SUN_AZ, SKY_AZ = 158, 112                                            # where the sun went down (degrees from +X): ahead and a little to the left when looking north (+Y)
A_ = lambda d: math.radians(d)
DUSK = dict(sun=(math.cos(A_(SKY_AZ)), math.sin(A_(SKY_AZ)), .05), far=2300, near=60, warm=(.36, .150, .085), cool=(.055, .062, .125), max=.93)
#  summits: x, y, height, steepness. The first is "our" hill, the next ones carry the chain of fires toward Haifa
HILLS = [(0, 0, 0, .30), (-52, 235, -14, .34), (70, 445, -2, .33), (-46, 700, 10, .34), (92, 1010, 6, .33), (-30, 1420, 34, .30), (130, 1960, 52, .28)]
SIDE = [(-330, 120, -22, .30), (300, 170, -18, .28), (-260, 520, 4, .27), (360, 640, 16, .26), (-420, 950, 26, .25), (480, 1250, 40, .22), (-560, 1650, 44, .2), (560, 1900, 40, .2), (40, -260, -10, .3), (-240, -300, 0, .28), (300, -330, -4, .28), (0, -700, 20, .2)]
def H0(x, y):
    """big forms: rounded hills joined by a smooth maximum over a rolling valley floor"""
    x, y = np.asarray(x, float), np.asarray(y, float); wx, wy = x + 26 * pn(x / 160, y / 160) + 7 * pn(x / 43, y / 43 + 5), y + 26 * pn(x / 160 + 40, y / 160) + 7 * pn(x / 43 + 9, y / 43); acc = np.full(np.broadcast(x, y).shape, 0.0); k = .085
    for hx, hy, h, s in HILLS + SIDE:
        r0 = np.hypot(x - hx, y - hy); m = ss(r0, 12, 70); r = np.hypot(x * (1 - m) + wx * m - hx, y * (1 - m) + wy * m - hy); acc = acc + np.exp(k * (h - s * (np.sqrt(r * r + 26 ** 2) - 26) + 60))
    z = np.log(acc + np.exp(k * (-78 + 10 * fb(x / 300, y / 300, 3) + 60))) / k - 60
    return z
Z0 = float(H0(0., 0.))
ROAD = -3; CLOUDS = [False]; COAST = [False]; LEDGE = [None]
def bay(x, y):
    """1 = open water: the sea to the north and west, and a round bay that cuts in below the town"""
    x, y = np.asarray(x, float), np.asarray(y, float); w = 26 * pn(x / 90 + 3, y / 90) + 9 * pn(x / 27, y / 27 + 8); r = np.hypot((x + 190) / 1.0, (y - 1812) / 1.18) + w; m = ss(r, 285, 190); west = ss(-x - 55 + w, 0, 90) * ss(y + .5 * w, 1590, 1700); return np.maximum(np.maximum(m, west), ss(y + w - .10 * np.abs(x - 130), 2060, 2170))
def H(x, y, fine=True):
    x, y = np.asarray(x, float), np.asarray(y, float); z = H0(x, y) - Z0; top = np.ones_like(z) * 1.
    for hx, hy, h, s in HILLS[:7]: top = np.minimum(top, ss(np.hypot(x - hx, y - hy), 5, 30))
    z = z + top * (5.0 * fb(x / 90, y / 90, 4) + 1.0 * fb(x / 17, y / 17 + 3, 3)) + .10 * fb(x / 3.1, y / 3.1, 3) * (.35 + .65 * ss(np.hypot(x, y), 2, 8))
    # farming terraces cut into the slopes
    st = 2.6; t = z / st + .35 * fb(x / 60, y / 60, 2); q = np.floor(t); fr = t - q; ter = (q + ss(fr, .62, .92) - t) * st; mask = top * ss(fb(x / 130 + 7, y / 130, 3), -.12, .12); z = z + ter * mask * .85
    if fine:                                            # limestone outcrops and stones half sunk in the soil
        o = fb(x / 1.9 + 50, y / 1.9, 4, .55); b = ss(o, .24, .42) * (.10 + .20 * top); z = z + b * (1 + .5 * fb(x / .5, y / .5, 3)) + .018 * fb(x / .32, y / .32, 3)
    z = z - 70 * ss(y, 2080, 2600)                       # the coast: beyond Haifa the land sinks under the sea
    if COAST[0]: m = bay(x, y); z = z * (1 - m) + (SEA - 14) * m + 5 * ss(m, .0, .25) * ss(m, .6, .25)
    if LEDGE[0]: x0, y0, z0, r0 = LEDGE[0]; k = ss(np.hypot(x - x0, y - y0) + 1.6 * fb(x / 5, y / 5, 3), r0 * 1.9, r0); z = z * (1 - k) + (z0 + .16 * fb(x / 2.4, y / 2.4, 4)) * k          # a lookout terrace above the water
    return z
def h1(x, y): return float(H(np.array([x]), np.array([y]))[0])
def terrain(c=(0, 0), rings=((9, .05), (44, .22), (210, 1.1), (900, 5), (5200, 34)), mat='land'):
    inner = 0; L = []
    for half, st in rings:
        n = int(2 * half / st) + 1; a = np.linspace(-half, half, n); X, Y = np.meshgrid(a + c[0], a + c[1]); z = H(X, Y, st < .7); f = grid(n, n); cx = np.abs(X - c[0]) < inner - 3 * st; cy = np.abs(Y - c[1]) < inner - 3 * st; hole = (cx & cy).ravel()
        if inner: ed = ((np.abs(X - c[0]) < inner) & (np.abs(Y - c[1]) < inner)); z = z - ed * st * .10; f = f[~hole[f].all(1)]
        L.append((np.stack([X.ravel(), Y.ravel(), z.ravel()], -1), f)); inner = half
    v, f = merge(L); zx = H0(v[:, 0], v[:, 1]); use = np.zeros(len(v), bool); use[f] = True; ix = np.cumsum(use) - 1; v = v[use]; f = ix[f]
    gx = (H(v[:, 0] + .7, v[:, 1], False) - H(v[:, 0] - .7, v[:, 1], False)) / 1.4; gy = (H(v[:, 0], v[:, 1] + .7, False) - H(v[:, 0], v[:, 1] - .7, False)) / 1.4; rk = ss(fb(v[:, 0] / 1.9 + 50, v[:, 1] / 1.9, 4, .55), .20, .36)
    return poly('land', v - 0, f, mat, tags=dict(slope=np.hypot(gx, gy), rk=rk))
def landmat(name='land', warm=1.0):
    """soil and dry grass, bare limestone on the outcrops and terrace walls, dark specks of scrub far away"""
    m, n = look.new(name); v = coord(n, 'world'); r = n.m('MAXIMUM', n.attr('rk'), n.ramp(n.attr('slope'), .55, .95)); jag = n.noise(v, 1.3, 6, .68, .4); r = n.ramp(n.m('ADD', r, n.m('MULTIPLY', n.m('SUBTRACT', jag, .5), 1.1)), .38, .62)
    a = n.mix(n.ramp(n.noise(v, .021, 5, .6), .4, .6), tx(n, v, 'aerial_grass_rock_diff', 11), tx(n, v, 'forrest_ground_01_diff', 3.2, rot=1)); a = n.mix(1.0, a, (1.05, .86, .60), blend='MULTIPLY'); s = n.mix(.55, tx(n, v, 'aerial_rocks_02_diff', 7.0, rot=.6), hsv(n, tx(n, v, 'coast_sand_rocks_02_diff', 2.6), .5, .6, 1.3)); s = n.mix(1.0, s, (1.45, 1.25, 1.0), blend='MULTIPLY'); c = n.mix(r, a, s)
    c = n.mix(1.0, c, n.mix(n.ramp(n.noise(v, .035, 5, .62), .32, .68), (.62, .60, .52), (1.25, 1.15, 1.0)), blend='MULTIPLY')
    vo = n('ShaderNodeTexVoronoi', feature='F1', i={'Scale': .16, 'Randomness': 1.0}); n.link(v, vo.inputs['Vector']); bush = n.m('MULTIPLY', n.ramp(vo.outputs['Distance'], .40, .26), n.ramp(n.noise(v, .012, 4, .6), .46, .58)); cd = n('ShaderNodeCameraData'); bush = n.m('MULTIPLY', bush, n.ramp(cd.outputs['View Distance'], 160, 330)); c = n.mix(n.m('MULTIPLY', bush, .9), c, (.030, .040, .016))
    far_ = n.mix(n.ramp(n.noise(v, .045, 6, .68), .34, .66), (.115, .078, .038), (.30, .215, .115)); far_ = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, .20, 5, .7), .52, .66), .7), far_, (.055, .055, .024)); far_ = n.mix(1.0, far_, n.mix(n.ramp(n.noise(v, .62, 5, .72), .36, .64), (.50, .50, .46), (1.42, 1.36, 1.24)), blend='MULTIPLY'); c = n.mix(n.m('MULTIPLY', n.ramp(cd.outputs['View Distance'], 190, 420), .72), c, far_)
    dst = n.ramp(cd.outputs['View Distance'], 28, 90); o1 = n('ShaderNodeVectorMath', operation='ADD', i={0: v, 1: (71, 33, 5)}).outputs[0]; grain = n.noise(v, 1.25, 6, .80, .25); g2 = n.noise(o1, 2.1, 5, .78, .2); tuft = n.m('MULTIPLY', n.ramp(grain, .53, .64), n.m('MULTIPLY', dst, n.ramp(n.noise(v, .05, 4, .7), .36, .60, .25, 1))); c = n.mix(n.m('MULTIPLY', tuft, .74), c, (.060, .058, .024)); st = n.m('MULTIPLY', n.ramp(g2, .585, .66), n.m('MULTIPLY', dst, n.ramp(n.noise(v, .075, 4, .7), .44, .62, .10, 1))); c = n.mix(n.m('MULTIPLY', st, .70), c, (.40, .33, .23))          # broken tufts and pale stones: the slopes keep fine detail at full resolution
    if CLOUDS[0]: c = n.mix(1.0, c, n.mix(n.ramp(n.noise(v, .0105, 4, .55, .4), .44, .56), (.42, .46, .56), (1.12, 1.08, 1.0)), blend='MULTIPLY')          # shadows of the clouds lying on the hills
    b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .95, 'Specular IOR Level': .15}); n.link(c, b.inputs['Base Color']); h = n.m('ADD', n.m('MULTIPLY', n.mix(r, tx(n, v, 'forrest_ground_01_disp', 3.2, True, rot=1), tx(n, v, 'aerial_rocks_02_disp', 7.0, True, rot=.6), 'FLOAT'), .9), n.m('MULTIPLY', n.noise(v, 9, 6, .68), .35)); q = n('ShaderNodeBump', i={'Strength': .9, 'Distance': .07}); n.link(h, q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); out(n, b.outputs[0]); return m
# ---------- small things on the ground ----------
CITY = (20, 108, 40); HAIFA = (112, 1935); SEA = -96
def sea(live=False):
    """evening sea; live = close enough to see: swell and ripples, a path of light, turquoise shallows, little haze"""
    m, n = look.new('sea'); v = coord(n, 'world'); b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (.012, .035, .055, 1), 'Roughness': .16, 'Specular IOR Level': .5}); q = n('ShaderNodeBump', i={'Strength': .5, 'Distance': 1.2}); mp = n('ShaderNodeMapping', i={'Scale': (1, 2.4, 1), 'Rotation': (0, 0, .35)}); n.link(v, mp.inputs[0]); n.link(n.m('ADD', n.noise(v, .06, 6, .6), n.m('MULTIPLY', n.noise(mp.outputs[0], .30, 5, .66), .55)) if live else n.noise(v, .06, 6, .6), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal'])
    if live: b.inputs['Roughness'].default_value = .14; b.inputs['Specular IOR Level'].default_value = .22; q.inputs['Strength'].default_value = 1.0; q.inputs['Distance'].default_value = 1.7; n.link(n.mix(n.ramp(n.noise(v, .011, 4, .6), .35, .65), (.012, .060, .085), (.030, .130, .145)), b.inputs['Base Color']); gl = n.noise(mp.outputs[0], .42, 5, .7, .3); gl2 = n.noise(v, .020, 3, .5); b.inputs['Emission Strength'].default_value = 1.0; rel = n('ShaderNodeVectorMath', operation='SUBTRACT', i={1: (-116, 1508, SEA)}); n.link(v, rel.inputs[0]); nr = n('ShaderNodeVectorMath', operation='NORMALIZE'); n.link(rel.outputs[0], nr.inputs[0]); dt = n('ShaderNodeVectorMath', operation='DOT_PRODUCT', i={1: (math.sin(math.radians(ROAD)), math.cos(math.radians(ROAD)), 0)}); n.link(nr.outputs[0], dt.inputs[0]); road = n.m('POWER', n.ramp(dt.outputs['Value'], .990, .9998), 1.3); g_ = n.m('MULTIPLY', n.ramp(gl, .44, .62), n.ramp(gl2, .28, .60, .35, 1.0)); base = n.mix(g_, (.018, .028, .055), (.17, .080, .085)); n.link(n.mix(road, base, n.mix(n.ramp(gl, .44, .60), (.075, .040, .055), (.95, .30, .055))), b.inputs['Emission Color'])          # the evening sky broken up on the ripples
    sh = b.outputs[0]
    if live:          # tinted mirror: a real sea at dusk takes the orange of the horizon but stays darker than the sky
        gb = n('ShaderNodeBsdfAnisotropic', i={'Color': (.23, .135, .115, 1), 'Roughness': .11}); n.link(q.outputs[0], gb.inputs['Normal']); em = n('ShaderNodeEmission'); n.link(b.inputs['Emission Color'].links[0].from_socket, em.inputs[0]); ad = n('ShaderNodeAddShader'); n.link(gb.outputs[0], ad.inputs[0]); n.link(em.outputs[0], ad.inputs[1]); sh = ad.outputs[0]
    k = dict(HAZE); HAZE.update(dict(far=5200, near=300, max=.80)) if live and HAZE else 0; out(n, sh); HAZE.update(k); poly('sea', [(-30000, 1500, SEA), (30000, 1500, SEA), (30000, 60000, SEA), (-30000, 60000, SEA)], np.array([[0, 1, 2, 3]]), 'sea', False)
def boats(P, seed=3):
    """fishing boats at anchor: wooden hull, one mast with a furled or set sail, a lamp"""
    if 'boat' not in M: plain('boat', (.11, .050, .022), .85, sc=9, kind='obj', dirt=(.03, .02, .015)); plain('sail', (.62, .50, .36), .9, sc=5, kind='obj', dirt=(.30, .20, .12)); emit('lamp', (1.0, .45, .12), 9)
    g = np.random.default_rng(seed); R = []
    for x, y, L in P:
        n_, k = 15, 9; t = np.linspace(-1, 1, n_); a = np.linspace(0, np.pi, k); w = L * .17 * (1 - np.abs(t) ** 2.4) + .05; d = L * .15 * (1 - .5 * np.abs(t) ** 3); sh = L * .10 * np.abs(t) ** 2.2; v = np.stack([np.repeat((t * L / 2)[:, None], k, 1), w[:, None] * np.cos(a)[None], sh[:, None] - d[:, None] * np.sin(a)[None] + L * .07], -1).reshape(-1, 3); f = np.array([[i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j] for i in range(n_ - 1) for j in range(k - 1)]); h = poly('hull', v, f, 'boat'); q = h.modifiers.new('s', 'SOLIDIFY'); q.thickness = L * .02
        mv, mf = tube(np.array([(0, 0, 0), (0, 0, L * .85)]), np.array([.018, .010]) * L, 8); yv, yf = tube(np.array([(-L * .32, 0, L * .42), (L * .30, 0, L * .88)]), np.array([.010, .008]) * L, 6); mm = poly('mast', *merge([(mv, mf), (yv, yf)]), 'boat'); u, s_ = np.meshgrid(np.linspace(0, 1, 10), np.linspace(0, 1, 10)); top = np.stack([-L * .32 + .62 * L * u, 0 * u, L * (.42 + .46 * u)], -1); bot = np.stack([-L * .30 + .52 * L * u, 0 * u, L * (.20 + .0 * u)], -1); sv = top * (1 - s_[..., None]) + bot * s_[..., None]; sv[..., 1] += L * .10 * np.sin(np.pi * s_) * np.sin(np.pi * u); s1 = poly('sail', sv.reshape(-1, 3), grid(10, 10), 'sail'); lv, lf = sphere(10, 8); lm = poly('lampb', lv * L * .035 + V(L * .42, 0, L * .24), lf, 'lamp'); yaw = g.uniform(0, 6.28)
        for o in (h, mm, s1, lm): o.location = (x, y, SEA); o.rotation_euler = (g.normal() * .04, g.normal() * .03, yaw)
        R.append([h, mm, s1, lm])
    return R
def ashlar(name='ashlar', course=.55, tone=(1.0, .86, .66)):
    """Jerusalem stone: dressed blocks in courses, uneven colour, worn joints"""
    m, n = look.new(name); v = n.attr('rest', True); br = n('ShaderNodeTexBrick', offset=.5, i={'Scale': 1.0, 'Mortar Size': .035, 'Mortar Smooth': .5, 'Brick Width': course * 2.1, 'Row Height': course, 'Color1': (.55, .55, .55, 1), 'Color2': (1, 1, 1, 1), 'Mortar': (.25, .25, .25, 1)}); uv = n('ShaderNodeTexCoord').outputs['UV']; n.link(uv, br.inputs['Vector']); p = coord(n, 'world'); c = hsv(n, tx(n, p, 'coast_sand_rocks_02_diff', 3.1), .5, .55, 1.5); c = n.mix(1.0, c, tone, blend='MULTIPLY'); c = n.mix(1.0, c, n.mix(.55, (1, 1, 1), br.outputs['Color']), blend='MULTIPLY'); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(p, .35, 5, .65), .50, .70), .5), c, (.12, .085, .055))
    b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .92, 'Specular IOR Level': .2}); n.link(c, b.inputs['Base Color']); q = n('ShaderNodeBump', i={'Strength': .9, 'Distance': .05}); n.link(n.m('ADD', n.m('MULTIPLY', br.outputs['Fac'], -1.0), n.m('MULTIPLY', n.noise(p, 3.0, 6, .7), .7)), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); out(n, b.outputs[0]); return m
class Blocks:
    """collects walls with real-size block UVs, plus glowing windows, and joins them into two meshes"""
    def __init__(s): s.v, s.f, s.u, s.w, s.n, s.lw, s.lf, s.ln = [], [], [], [], 0, [], [], 0
    def box(s, c, size, yaw=0, jit=.0, g=None):
        x, y, z = (q / 2 for q in size); ca, sa = math.cos(yaw), math.sin(yaw); P = np.array([(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)], float)
        if jit: P = P * (1 + g.normal(size=(8, 3)) * jit)
        for q in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)):
            p = P[list(q)]; a = np.linalg.norm(p[1] - p[0]); h = np.linalg.norm(p[3] - p[0]); o = (s.n * .37) % 5; s.u.append([(o, 0), (o + a, 0), (o + a, h), (o, h)]); r = p.copy(); r[:, 0], r[:, 1] = p[:, 0] * ca - p[:, 1] * sa, p[:, 0] * sa + p[:, 1] * ca; s.v.append(r + np.asarray(c, float)); s.f.append(np.arange(4) + s.n); s.n += 4
    def light(s, c, size, yaw, off):
        w, h = size[0] / 2, size[1] / 2; ca, sa = math.cos(yaw), math.sin(yaw); r = np.array([(-w, -off, -h), (w, -off, -h), (w, -off, h * .55), (w * .6, -off, h), (-w * .6, -off, h), (-w, -off, h * .55)]); q = r.copy(); q[:, 0], q[:, 1] = r[:, 0] * ca - r[:, 1] * sa, r[:, 0] * sa + r[:, 1] * ca; s.lw.append(q + np.asarray(c, float)); s.lf.append(np.arange(6) + s.ln); s.ln += 6
    def done(s, mat='ashlar', lmat='window'):
        if s.v: poly('blocks', np.vstack(s.v), np.array(s.f), mat, False, uv=np.vstack(s.u))
        if s.lw: poly('lights', np.vstack(s.lw), np.array(s.lf), lmat, False)
def house(B, x, y, g, sc=1.0, lit=.6, hz=None):
    a = g.uniform(0, 6.28) if g.random() < .3 else g.choice([0, 1.57]) + g.normal() * .15; w, d, h = g.uniform(4.5, 8) * sc, g.uniform(4.5, 8) * sc, g.uniform(3.2, 6.5) * sc; z = (h1(x, y) if hz is None else hz) - .8 * sc; B.box((x, y, z + h / 2), (w, d, h + 1), a, .012, g); t = z + h + .5; p = .28 * sc
    for i, (l, q) in enumerate(((w, d), (d, w), (w, d), (d, w))): yy = a + i * math.pi / 2; B.box((x + math.sin(yy) * (q / 2 - p / 2), y - math.cos(yy) * (q / 2 - p / 2), t + .3 * sc), (l, p, .75 * sc), yy)
    if g.random() < .45: B.box((x + g.uniform(-.2, .2) * w, y + g.uniform(-.2, .2) * d, t + 1.2 * sc), (w * .5, d * .5, 2.6 * sc), a, .01, g)
    for i in range(4):
        yy = a + i * math.pi / 2; q = (d if i % 2 == 0 else w) / 2; l = (w if i % 2 == 0 else d)
        for k in range(2):
            if g.random() < lit: o = (k - .5) * l * .5; e = z + h * g.choice([.45, .72]); cx, cy = x + math.cos(yy) * o, y + math.sin(yy) * o; B.light((cx, cy, e), (.55 * sc, .95 * sc), yy, q + .06)
def city(c=CITY, n=170, seed=4, wall=True, lit=.42, glow=2.2):
    ashlar(); emit('window', (1.0, .42, .11), glow, True); g = np.random.default_rng(seed); B = Blocks(); cx, cy, R = c; P = []
    ang = np.linspace(0, 2 * np.pi, 15)[:-1]; rad = R * (1 + .16 * np.sin(ang * 2 + 1) + .10 * np.sin(ang * 3)); V2 = np.stack([cx + rad * np.cos(ang), cy + rad * np.sin(ang)], -1)
    for k in range(n * 5):
        if len(P) >= n: break
        a, r = g.uniform(0, 6.28), R * .93 * g.uniform(0, 1) ** .5; x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        if r > np.interp(a, ang, rad) - 6 or any((x - p) ** 2 + (y - q) ** 2 < 34 for p, q in P): continue
        P.append((x, y)); house(B, x, y, g, .92, lit)
    if wall:
        for i in range(14):
            p, q = V2[i], V2[(i + 1) % 14]; L = np.linalg.norm(q - p); a = math.atan2(*(q - p)[::-1]); m = max(2, int(L / 3.2)); z = [h1(*(p + (q - p) * k / m)) for k in range(m + 1)]
            for k in range(m):
                s_ = p + (q - p) * (k + .5) / m; zz = min(z[k], z[k + 1]) - 2.5; top = (z[k] + z[k + 1]) / 2 + 7.5; top = round(top / 1.1) * 1.1; B.box((*s_, (zz + top) / 2), (L / m + .02, 2.2, top - zz), a)
                for u in (-.25, .25): e = s_ + (q - p) / L * u * L / m; B.box((*(e + V(math.sin(a), -math.cos(a)) * .8), top + .5), (L / m * .30, .6, 1.0), a)
            z0 = h1(*p); B.box((*p, z0 + 4), (5.6, 5.6, 16), a)
            for u in range(4):
                for w in (-1, 0, 1): b = a + u * math.pi / 2; B.box((p[0] + math.cos(b) * w * 2.05 + math.sin(b) * 2.5, p[1] + math.sin(b) * w * 2.05 - math.cos(b) * 2.5, z0 + 12.5), (1.1, .6, 1.1), b)
            for u in range(4): B.light((*p, z0 + 8.4), (.5, 1.2), a + u * math.pi / 2, 2.86)
    B.done()
    for i in range(16): a, r = i * 2.4, R * .8 * math.sqrt((i + .5) / 16); x, y = cx + r * math.cos(a), cy + r * math.sin(a); point((x, y, h1(x, y) + 9), 1.5, 1500, (1.0, .46, .16))
    return V2
def haifa(n=230, seed=8, sc=2.0, spread=(95, 60), glow=False):
    """the friend's town: a slope full of lit houses above the sea"""
    if 'ashlar' not in M: ashlar(); 
    if 'window' not in M: emit('window', (1.0, .42, .11), 2.2, True)
    if glow: ashlar('ashlar2', tone=(2.6, 2.1, 1.55))
    emit('window2', (1.0, .50, .16), 6.0); g = np.random.default_rng(seed); B = Blocks()
    for i in range(n): x, y = HAIFA[0] + g.normal() * spread[0], HAIFA[1] + g.normal() * spread[1]; house(B, x, y, g, sc, .85) if not COAST[0] or h1(x, y) > SEA + 6 else None
    if glow:          # what makes it read as a town: domes, a tall tower, a lighthouse on the shore
        plain('dome', (.62, .50, .36), .8, sc=.4, kind='world', dirt=(.30, .22, .14)); L_ = []
        for i in range(26):
            x, y = HAIFA[0] - 10 + g.normal() * spread[0] * .75, HAIFA[1] - 20 + g.normal() * spread[1] * .75; z = h1(x, y)
            if z < SEA + 10: continue
            R0 = g.uniform(3.4, 6.0) * sc / 2.2; v_, f_ = sphere(24, 16); v_ = v_.copy(); v_[:, 2] = np.maximum(v_[:, 2], -.1); L_.append((v_ * R0 + V(x, y, z + 7.0 * sc), f_)); B.box((x, y, z + 3 * sc), (R0 * 2.1, R0 * 2.1, 8 * sc), .3); B.light((x, y, z + 4.5 * sc), (1.3, 2.4), .3 - .3, R0 * 1.06 + .1)
        poly('domes', *merge(L_), 'dome')
        for x, y, h_, w_ in ((HAIFA[0] + 14, HAIFA[1] - 6, 46, 11), (HAIFA[0] - 52, HAIFA[1] - 30, 34, 9), (HAIFA[0] + 60, HAIFA[1] - 20, 36, 9)):
            z = h1(x, y); B.box((x, y, z + h_ / 2 - 3), (w_, w_, h_), .2); B.box((x, y, z + h_ - 2), (w_ * 1.25, w_ * 1.25, 3), .2)
            for q in range(4): [B.light((x, y, z + e), (1.8, 3.4), .2 + q * math.pi / 2, w_ / 2 + .1) for e in (h_ * .45, h_ * .75)]
    if glow:          # lanterns in the lanes, so the walls are not black against the sunset
        for i in range(26): a, r = i * 2.4, math.sqrt((i + .5) / 26) * 1.7; x, y = HAIFA[0] - 20 + spread[0] * r * math.cos(a), HAIFA[1] - 25 + spread[1] * r * math.sin(a); point((x, y, h1(x, y) + 15), 3, 5000, (1.0, .50, .20)).visible_glossy = False
    B.done('ashlar2' if glow else 'ashlar', 'window2')
def babel(at=(112, 1935), seed=5, s=1.0):
    """Babylon far away: a stepped temple tower, a blue gate and lit mud-brick houses"""
    if 'ashlar' not in M: ashlar()
    if 'window' not in M: emit('window', (1.0, .42, .11), 2.2, True)
    emit('window2', (1.0, .50, .16), 6.0); x, y = at; z = h1(x, y); B = Blocks(); g = np.random.default_rng(seed); t = z - 4
    for i, (w, h) in enumerate(((120, 26), (96, 18), (74, 14), (54, 12), (36, 11), (20, 13))):
        B.box((x, y, t + h / 2), (w * s, w * s, h * s), .35); t += h * s
        B.box((x, y, t - .8 * s), (w * s + 1.6 * s, w * s + 1.6 * s, 1.3 * s), .35)          # ledge under the parapet, ribs of brick between the windows, notched parapet: the walls are not bare boxes
        nq = max(1, int(w / 12))
        for k in range(4):
            a = .35 + k * math.pi / 2; nx, ny = math.sin(a), -math.cos(a)
            for sg in ((1,) if k < 2 else (-1,)):
                for q in range(nq + 1): o = (q * w / nq - w / 2) * .97; B.box((x + math.cos(a) * o * s + nx * w * s / 2, y + math.sin(a) * o * s + ny * w * s / 2, t - h * s * .5 - .8 * s), (1.9 * s, 1.5 * s, h * s - 1.6 * s), a)
                for q in range(nq * 3): o = ((q + .5) / (nq * 3) - .5) * w; B.box((x + math.cos(a) * o * s + nx * w * s / 2, y + math.sin(a) * o * s + ny * w * s / 2, t + .7 * s), (2.0 * s, .9 * s, 1.5 * s), a)
        for k in range(4):
            for q in range(max(1, int(w / 12))): a = .35 + k * math.pi / 2; o = (q + .5) * w / max(1, int(w / 12)) - w / 2; B.light((x + math.cos(a) * o * s, y + math.sin(a) * o * s, t - h * s * .45), (2.2 * s, 4.2 * s), a, w * s / 2 + .2)
    for i in range(170): a, r = g.uniform(0, 6.28), g.uniform(75, 210); house(B, x + r * math.cos(a), y + r * math.sin(a) * .7, g, 2.0, .85)
    B.done('ashlar', 'window2')
def rock(seed, k=40, m=26):
    g = np.random.default_rng(seed); v, f = sphere(k, m); v = v * g.uniform(.6, 1.15, 3) * (1, 1, .72); v = v * (1 + .30 * fb3(v * 1.1 + seed * 9, 3))[:, None]
    for _ in range(7): d = g.normal(size=3); d /= np.linalg.norm(d); h = g.uniform(.45, .72); q = v @ d; v = v - np.maximum(0, q - h)[:, None] * d * .88          # flat broken faces
    return v + .035 * fb3(v * 5 + seed, 4)[:, None] * v, f
def tuft(seed, n=46, h=.30, sp=.10):
    """dry grass: bent blades"""
    g = np.random.default_rng(seed); L = []; tg = []
    for i in range(n):
        a, r = g.uniform(0, 6.28), sp * g.uniform(0, 1) ** .5; p = V(r * math.cos(a), r * math.sin(a), -.02); d = V(math.cos(a), math.sin(a), 0) * g.uniform(.1, .7) + V(*g.normal(size=2) * .15, 0); l = h * g.uniform(.45, 1.15); w = g.uniform(.0016, .0034); s = np.cross(d, (0, 0, 1)); s /= np.linalg.norm(s) + 1e-6; t = np.linspace(0, 1, 5)[:, None]; c = p + V(0, 0, l) * (t - .22 * t ** 3 * np.linalg.norm(d)) + d * l * t ** 2; q = s * w * (1 - t ** 2 * .9); L.append((np.stack([c - q, c + q], 1).reshape(-1, 3), np.array([[2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2] for j in range(4)]))); tg.append(np.repeat(t[:, 0], 2))
    return *merge(L), np.concatenate(tg)
def shrub(seed, n=1500, r=.42):
    """thorny burnet: a dense low cushion of tiny leaves on twigs"""
    g = np.random.default_rng(seed); L = []; mi = []
    for i in range(46): d = g.normal(size=3); d[2] = abs(d[2]) * .8 + .1; d /= np.linalg.norm(d); q = d * r * g.uniform(.75, 1.05); P = np.linspace((0, 0, 0), q, 6) + np.cumsum(g.normal(size=(6, 3)), 0) * .012; vf = tube(P, np.linspace(.008, .002, 6), 5, False); L.append(vf); mi += [0] * len(vf[1])
    d = g.normal(size=(n, 3)); d[:, 2] = np.abs(d[:, 2]) * .85; d /= np.linalg.norm(d, axis=1)[:, None]; c = d * r * (g.uniform(.35, 1, n) ** .4)[:, None] * (1 + .25 * fb3(d * 2.2 + seed, 2))[:, None]; a = g.normal(size=(n, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, d + g.normal(size=(n, 3)) * .4); b /= np.linalg.norm(b, axis=1)[:, None]; s = g.uniform(.010, .021, n)[:, None]
    v = np.stack([c - a * s, c + b * s * .45, c + a * s, c - b * s * .45], 1).reshape(-1, 3); L.append((v, np.arange(4 * n).reshape(n, 4))); mi += [1] * n; return *merge(L), mi
def leafmat(name, col, var, trans=.35, haze=True):
    m, n = look.new(name); o = n('ShaderNodeObjectInfo'); v = coord(n, 'obj'); c = n.mix(n.ramp(n.noise(v, 9, 3), .3, .7), col, var); c = hsv(n, c, .5, 1.0, 1.0); hs = c.node; n.link(n.ramp(o.outputs['Random'], 0, 1, .65, 1.35), hs.inputs['Value']); d = n('ShaderNodeBsdfDiffuse'); t = n('ShaderNodeBsdfTranslucent'); n.link(c, d.inputs[0]); n.link(c, t.inputs[0]); x = n('ShaderNodeMixShader', i={0: trans}); n.link(d.outputs[0], x.inputs[1]); n.link(t.outputs[0], x.inputs[2]); out(n, x.outputs[0], haze); return m
def flora():
    """stock shapes hidden below the ground: scattered as light instances"""
    scan('stone', 'coast_sand_rocks_02', .9, 'obj', tint=(1.45, 1.28, 1.02), sat=.75, val=1.15, bump=.9, dist=.03, dirt=(.10, .075, .045), dk=.45); leafmat('straw', (.40, .27, .10), (.24, .17, .07), .4); leafmat('leaf', (.055, .070, .026), (.095, .080, .032), .25); plain('twig', (.10, .065, .038), .9, sc=60, kind='obj')
    R = [poly(f'rk{i}', *rock(i), 'stone') for i in range(7)]; T = [(lambda q: poly(f'tf{i}', q[0], q[1], 'straw', False, tags=dict(along=q[2])))(tuft(i, *a)) for i, a in enumerate(((46, .30, .10), (60, .20, .16), (30, .44, .07), (70, .13, .18)))]; B = []
    for i in range(4): v, f, mi = shrub(i); B.append(poly(f'sb{i}', v, f, 'twig', False, mats=['twig', 'leaf'], mi=mi))
    for o in R + T + B: o.location = (0, 0, -500); o.hide_render = True
    return R, T, B
def trees(which='ab'):
    r = []
    for k in which: o = asset(f'tree_{k}')[0]; tint(o, (.80, .86, .78) if k == 'a' else (.66, .70, .62), .95, .55); o.location = (0, 0, -500); o.hide_render = True; r.append(o)
    return r
def scatter(objs, n, box_, seed, sc=(.5, 1.2), avoid=(), sink=.0, keep=None, tilt=.1, clump=0.0, power=1.0):
    """n instances over x0,x1,y0,y1; avoid = [(x, y, r)]; clump > 0 keeps only noisy patches"""
    g = np.random.default_rng(seed); x = g.uniform(box_[0], box_[1], n); y = g.uniform(box_[2], box_[3], n); ok = np.ones(n, bool)
    for a, b, r in avoid: ok &= np.hypot(x - a, y - b) > r
    if clump: ok &= fb(x / clump + seed, y / clump, 3) > .02
    if keep is not None: ok &= keep(x, y)
    x, y = x[ok], y[ok]; z = H(x, y) if len(x) else x; R = []
    for a, b, c in zip(x, y, z): s = sc[0] + (sc[1] - sc[0]) * g.random() ** power; o = inst(objs[g.integers(len(objs))], (a, b, c - sink * s), (g.normal() * tilt, g.normal() * tilt, g.uniform(0, 6.28)), s); o.hide_render = False; R.append(o)
    return R
def nature(F, near=((-9, 9, -9, 9)), avoid=(), tr=None, cone=None, dens=1.0, far=True, seed=1):
    """stones, tufts and shrubs around the camera, trees on the slopes"""
    R, T, B = F; x0, x1, y0, y1 = near; a = (x1 - x0) * (y1 - y0); d = lambda k: int(k * a * dens)
    scatter(T, d(3.2), near, seed, (.6, 1.5), avoid, tilt=.15, clump=2.2); scatter(T[3:] + T[1:2], d(2.2), near, seed + 1, (.6, 1.3), avoid, tilt=.15); scatter(R, d(.9), near, seed + 2, (.03, .16), avoid, .25, tilt=.6, power=2.5); scatter(R, d(.05), near, seed + 3, (.2, .5), [(p, q, r + .8) for p, q, r in avoid], .3, tilt=.3, power=2); scatter(B, d(.16), near, seed + 4, (.5, 1.2), [(p, q, r + .8) for p, q, r in avoid], .02, clump=4)
    if far:
        b = (x0 - 60, x1 + 60, y0 - 20, y1 + 110); scatter(B, 1500, b, seed + 5, (.8, 2.2), avoid, .05, clump=14, keep=cone); scatter(R, 900, b, seed + 6, (.15, 1.0), [(p, q, r + 3) for p, q, r in avoid], .3, tilt=.4, power=3, keep=cone)
        if tr: scatter(tr, 900, (-420, 420, 30, 760), seed + 7, (.9, 1.7), [(h[0], h[1], 22) for h in HILLS], .1, tilt=.05, clump=55, keep=cone); scatter(B, 2600, (-300, 300, 90, 620), seed + 8, (2.5, 5.5), [(h[0], h[1], 8) for h in HILLS], .1, clump=26, keep=cone)
def wedge(c, az, half, r0=0): return lambda x, y: (np.abs((np.degrees(np.arctan2(y - c[1], x - c[0])) - az + 180) % 360 - 180) < half) & (np.hypot(x - c[0], y - c[1]) > r0)
def bark(name='bark', char=.0):
    """bark: long broken plates; char = burnt share"""
    m, n = look.new(name); v = n.attr('rest', True); ds = n('ShaderNodeVectorMath', operation='SCALE', i={'Scale': .055}); nz = n('ShaderNodeTexNoise', i={'Scale': 9.0, 'Detail': 4}); n.link(v, nz.inputs['Vector']); n.link(nz.outputs['Color'], ds.inputs[0]); ad = n('ShaderNodeVectorMath', operation='ADD'); n.link(v, ad.inputs[0]); n.link(ds.outputs[0], ad.inputs[1]); mp = n('ShaderNodeVectorMath', operation='MULTIPLY', i={1: (1, 1, .10)}); n.link(ad.outputs[0], mp.inputs[0])
    a = n.noise(mp.outputs[0], 60, 7, .72, .5); w = n('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE', i={'Scale': 75, 'Randomness': 1.0}); n.link(mp.outputs[0], w.inputs['Vector']); cr = n.m('MULTIPLY', n.ramp(w.outputs['Distance'], .16, .02), n.ramp(n.noise(v, 14, 3), .40, .60))
    c = n.mix(n.ramp(a, .30, .70), (.075, .043, .025), (.34, .235, .150)); c = n.mix(n.m('MULTIPLY', cr, .75), c, (.022, .013, .008)); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, 5, 5, .7), .52, .66), .55), c, (.27, .27, .20)); ch = n('ShaderNodeValue'); ch.name = 'char'; ch.outputs[0].default_value = char; c = n.mix(n.m('MULTIPLY', ch.outputs[0], n.ramp(n.noise(v, 9, 5), .3, .6, .55, 1), clamp=True), c, (.012, .010, .009))
    b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .92, 'Specular IOR Level': .15}); n.link(c, b.inputs['Base Color']); q = n('ShaderNodeBump', i={'Strength': 1.0, 'Distance': .012}); n.link(n.m('SUBTRACT', a, n.m('MULTIPLY', cr, .8)), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); out(n, b.outputs[0])
    m, n = look.new(name + '_cut'); v = n.attr('rest', True); s = n('ShaderNodeSeparateXYZ'); n.link(v, s.inputs[0]); r = n.m('SQRT', n.m('ADD', n.m('MULTIPLY', s.outputs[0], s.outputs[0]), n.m('MULTIPLY', s.outputs[1], s.outputs[1]))); rg = n.m('SINE', n.m('ADD', n.m('MULTIPLY', r, 900), n.m('MULTIPLY', n.noise(v, 18, 4), 14))); c = n.mix(n.ramp(rg, -1, 1), (.40, .24, .12), (.58, .40, .23)); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .9, 'Specular IOR Level': .15}); n.link(c, b.inputs['Base Color']); out(n, b.outputs[0])
def log(p, q, r, seed, mat='bark', k=22, crook=.045):
    """a real branch: crooked, knotty, thinner at the top, with a sawn end"""
    g = np.random.default_rng(seed); p, q = V(*p), V(*q); L = np.linalg.norm(q - p); n = max(8, int(L * 16)); t = np.linspace(0, 1, n); c = p + (q - p) * t[:, None]; w = np.stack([pn(t * 2.3 + 9 * i + seed, t * 0 + seed * .37) for i in range(3)], -1) * crook * L * np.sin(np.pi * t)[:, None] * 1.4; c = c + w; a = np.linspace(0, 2 * np.pi, k, endpoint=False); R = r * (1 - .28 * t)[:, None] * (1 + .10 * pn(np.cos(a)[None] * 1.3 + seed, t[:, None] * L * 3 + np.sin(a)[None] * 1.3) + .05 * pn(np.cos(a)[None] * 4 + seed, t[:, None] * L * 9 + 4 * np.sin(a)[None]))
    for _ in range(3): kt, ka = g.uniform(.15, .9), g.uniform(0, 6.28); R = R + r * .30 * np.exp(-((t[:, None] - kt) * L / .05) ** 2 - ((a[None] - ka + np.pi) % (2 * np.pi) - np.pi) ** 2 / .10)
    v, f = tube(c, R, k); rest = np.vstack([np.stack([np.repeat(np.cos(a)[None] * r, n, 0).ravel(), np.repeat(np.sin(a)[None] * r, n, 0).ravel(), np.repeat(t * L, k)], -1), (0, 0, 0), (0, 0, L)]) + V(0, 0, seed * 1.7); mi = np.zeros(len(f), int); mi[-k:] = 1; return poly('log', v, f, mat, rest=rest, mats=[mat, mat + '_cut'], mi=mi)
def pyre(loc=(0, 0), h=1.45, seed=5, n=24):
    """bonfire stack: leaning trunks around a core of split wood, kindling and dry brush at the foot, a ring of stones"""
    g = np.random.default_rng(seed); x, y = loc; z = h1(x, y); L = []
    for i in range(n):
        a = i * 2 * math.pi / 15 * (1 if i < 15 else 1.7) + g.normal() * .09; r = g.uniform(.62, .80) if i < 15 else g.uniform(.34, .5); top = g.uniform(.90, 1.12) * h; lean = a + math.pi + g.normal() * .28; o = .10 + .10 * g.random(); L.append(log((x + r * math.cos(a), y + r * math.sin(a), z - .05), (x + o * math.cos(lean), y + o * math.sin(lean), z + top), g.uniform(.045, .078), seed * 50 + i))
    for i in range(16): a = g.uniform(0, 6.28); c = V(x, y, z) + V(*g.normal(size=2) * .20, .05 + .03 * i); d = V(math.cos(a), math.sin(a), g.normal() * .15) * g.uniform(.25, .42); L.append(log(c - d, c + d, g.uniform(.020, .036), seed * 90 + i, k=12))
    v = []; 
    for i in range(150): a = g.uniform(0, 6.28); r = g.uniform(.35, .85); c = V(x + r * math.cos(a), y + r * math.sin(a), z + g.uniform(0, .16)); d = V(*g.normal(size=2), abs(g.normal()) * .5); d = d / np.linalg.norm(d) * g.uniform(.06, .22); P = np.linspace(c - d, c + d, 4) + g.normal(size=(4, 3)) * .008; v.append(tube(P, np.linspace(.0055, .002, 4), 5))
    vv, ff = merge(v); L.append(poly('kindling', vv, ff, 'twig')); return L, V(x, y, z)
def ring(R, c, rad=1.05, n=15, seed=2):
    g = np.random.default_rng(seed)
    for i in range(n): a = 2 * math.pi * i / n + g.normal() * .05; x, y = c[0] + rad * math.cos(a), c[1] + rad * math.sin(a); o = inst(R[g.integers(len(R))], (x, y, h1(x, y) + .03), tuple(g.uniform(0, .5, 2)) + (g.uniform(0, 6.28),), g.uniform(.11, .19)); o.hide_render = False
