# the clothes shop, full size in metres: x right, y into the shop, doorway at y = 0, the gate at y = .55
import os, sys, math; D1 = os.path.dirname(os.path.abspath(__file__)); R1 = os.path.dirname(D1); sys.path[:0] = [R1 + '/pigeon']
from film import *; import film as PF, kit; REG.clear(); PF.SHOTS.clear()
sys.path.insert(0, D1); HEF, LAF = R1 + '/popcorn/rubik-he.ttf', R1 + '/popcorn/rubik-la.ttf'
WARM, COLD = (1.0, .74, .48), (.50, .72, 1.0); GAR = np.load(D1 + '/garments.npz'); GY = .55; GX = .92
PAL = [(.42, .035, .028), (.030, .085, .20), (.62, .34, .045), (.055, .16, .115), (.60, .53, .42), (.045, .045, .055), (.44, .15, .055), (.16, .21, .30), (.52, .20, .19), (.20, .115, .070), (.70, .66, .58), (.10, .055, .13)]
# ---------- materials
def cloth_mat(name='cloth', tex='Fabric086', size=.11, fold=1.0):
    """knitted cotton: colour of the object, photographed weave, stitched hem, faded folds. alpha of the object colour below 1 = stripes"""
    m, n = look.new(name); v = n.attr('rest', True); oi = n('ShaderNodeObjectInfo'); c = oi.outputs['Color']; wv = tx(n, v, tex + '_disp', size, True); x = n('ShaderNodeSeparateXYZ'); n.link(v, x.inputs[0])
    st = n.m('MULTIPLY', n.ramp(n.m('SINE', n.m('MULTIPLY', x.outputs[2], 105.0)), .10, .22), n.m('SUBTRACT', 1.0, oi.outputs['Alpha'])); c = n.mix(st, c, n.mix(.85, c, (.70, .66, .58)))
    c = n.mix(1.0, c, n.mix(n.ramp(wv, .25, .75), (.55, .55, .57), (1.30, 1.26, 1.20)), blend='MULTIPLY'); c = n.mix(1.0, c, n.mix(n.ramp(n.noise(v, 7, 5, .62), .32, .70), (.78, .78, .80), (1.16, 1.14, 1.10)), blend='MULTIPLY'); fib = n.noise(n.sc(v, (900, 900, 260)) if hasattr(n, 'sc') else v, 1.0 if hasattr(n, 'sc') else 420, 2, .6); c = n.mix(n.m('MULTIPLY', n.ramp(fib, .56, .74), .22), c, n.mix(.5, c, (.8, .78, .72)))
    hz = n.attr('hem'); ln = n.m('MULTIPLY', n.ramp(n.m('ABSOLUTE', n.m('SUBTRACT', hz, .022)), .0022, .0010), n.ramp(n.m('SINE', n.m('MULTIPLY', n.m('ADD', x.outputs[0], x.outputs[1]), 1500.0)), -.3, .2)); c = n.mix(n.m('MULTIPLY', ln, .65), c, n.mix(.55, c, (.85, .82, .75))); edge = n.ramp(n.m('ABSOLUTE', n.m('SUBTRACT', hz, .027)), .0030, .0010); c = n.mix(n.m('MULTIPLY', edge, .5), c, (.01, .01, .01))
    b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .92, 'Specular IOR Level': .16, 'Sheen Weight': .10, 'Sheen Roughness': .6}); n.link(c, b.inputs['Base Color']); q = n('ShaderNodeBump', i={'Strength': .75, 'Distance': .0014}); n.link(n.m('SUBTRACT', n.m('ADD', wv, n.m('MULTIPLY', ln, .8)), n.m('MULTIPLY', edge, 1.2)), q.inputs['Height']); q1 = n('ShaderNodeBump', i={'Strength': .35 * fold, 'Distance': .012}); n.link(n.noise(v, 16, 3, .55, .8), q1.inputs['Height']); n.link(q1.outputs[0], q.inputs['Normal']); n.link(q.outputs[0], b.inputs['Normal']); out(n, b.outputs[0], False); return m
def tiles(name='tiles', s=.60, a=(.42, .38, .33), b=(.52, .48, .42)):
    """honed stone floor of the mall: joints, veins, scuffs, a soft worn shine"""
    m, n = look.new(name); v = coord(n, 'world'); x = n('ShaderNodeSeparateXYZ'); n.link(v, x.inputs[0]); g = [n.m('ABSOLUTE', n.m('SUBTRACT', n.m('FRACT', n.m('ADD', n.m('DIVIDE', x.outputs[i], s), 100.25)), .5)) for i in (0, 1)]; jo = n.ramp(n.m('MAXIMUM', *g), .4935, .4965); w = n('ShaderNodeTexWhiteNoise', noise_dimensions='2D'); cb = n('ShaderNodeCombineXYZ'); [n.link(n.m('FLOOR', n.m('ADD', n.m('DIVIDE', x.outputs[i], s), 100.25)), cb.inputs[i]) for i in (0, 1)]; n.link(cb.outputs[0], w.inputs['Vector'])
    c = n.mix(w.outputs['Value'], a, b); ve = n.noise(v, 3.2, 7, .68, 1.6); c = n.mix(n.m('MULTIPLY', n.ramp(n.m('ABSOLUTE', n.m('SUBTRACT', ve, .5)), .035, .0), .30), c, (.24, .19, .15)); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, 38, 5, .7), .50, .72), .22), c, (.20, .17, .14)); c = n.mix(n.m('MULTIPLY', jo, .85), c, (.09, .08, .07))
    b_ = n('ShaderNodeBsdfPrincipled', i={'Specular IOR Level': .38}); n.link(c, b_.inputs['Base Color']); n.link(n.m('ADD', n.ramp(n.noise(v, 5.5, 5, .65), .3, .7, .24, .48), n.m('MULTIPLY', jo, .3)), b_.inputs['Roughness']); q = n('ShaderNodeBump', i={'Strength': .5, 'Distance': .002}); n.link(n.m('SUBTRACT', n.m('MULTIPLY', n.noise(v, 90, 4), .15), jo), q.inputs['Height']); n.link(q.outputs[0], b_.inputs['Normal']); out(n, b_.outputs[0], False); return m
def acrylic(name='acryl'):
    m, n = look.new(name); g = n('ShaderNodeBsdfGlossy', i={'Roughness': .12, 'Color': (.7, .8, .85, 1)}); t = n('ShaderNodeBsdfTransparent', i={'Color': (.90, .95, .96, 1)}); lw = n('ShaderNodeLayerWeight', i={'Blend': .25}); x = n('ShaderNodeMixShader'); n.link(n.m('ADD', n.m('MULTIPLY', lw.outputs['Fresnel'], .5), n.m('MULTIPLY', n.ramp(n.noise(coord(n, 'world'), 14, 5, .7), .55, .8), .06)), x.inputs[0]); n.link(t.outputs[0], x.inputs[1]); n.link(g.outputs[0], x.inputs[2]); out(n, x.outputs[0], False); return m
def mats():
    cloth_mat(); tiles(); acrylic(); scan('floor', 'WoodFloor051', 1.9, 'world', tint=(1.0, .80, .60), val=.9, sat=.9, bump=.5, dist=.003, rough=(.42, .75), spec=.32, dirt=(.10, .06, .035), dk=.35, dsc=1.2, haze=False); scan('wallp', 'Plaster001', 1.5, 'world', tint=(.72, .60, .47), val=.85, bump=.6, dist=.008, dirt=(.20, .15, .10), dk=.4, dsc=1.1, haze=False); scan('oakw', 'wood_table_worn', 1.2, 'rest', tint=(1.0, .82, .62), bump=.7, dist=.003, rough=(.45, .85), haze=False); scan('slat', 'weathered_brown_planks', 1.3, 'rest', tint=(.62, .47, .36), bump=.8, dist=.006, haze=False)
    plain('blk', (.022, .022, .024), .55, (.045, .043, .040), 40, .25, .0008, spec=.35, haze=False, kind='world', dirt=(.12, .10, .08), dk=.3); plain('chrome', (.55, .54, .53), .30, (.38, .37, .36), 70, .25, .0003, metal=1.0, haze=False, dirt=(.22, .17, .12), dk=.35, dsc=9); plain('gplas', (.66, .64, .59), .52, (.55, .53, .48), 26, .35, .0009, spec=.40, haze=False, dirt=(.24, .20, .15), dk=.55, dsc=5); plain('foot', (.14, .14, .145), .5, (.08, .08, .085), 50, .4, .0008, haze=False, dirt=(.28, .23, .17), dk=.6, dsc=8)
    plain('ceil', (.030, .028, .027), .9, haze=False, kind='world'); plain('hangw', (.36, .19, .085), .6, (.24, .11, .045), 30, .5, .0008, haze=False); plain('scrn', (.01, .011, .013), .25, spec=.5, haze=False); plain('kraft', (.50, .33, .185), .88, (.42, .265, .14), 60, .6, .0008, spec=.15, haze=False, dirt=(.30, .18, .09), dk=.35, dsc=9); plain('rope', (.62, .50, .34), .95, (.40, .30, .18), 220, 1, .0008, haze=False); plain('ink', (.035, .030, .028), .8, haze=False); plain('white', (.72, .69, .62), .8, (.62, .58, .50), 30, .3, .0006, haze=False)
    emit('spot', (1.0, .78, .52), 9); emit('strip', (1.0, .70, .40), 3.2); emit('lampr', (1.0, .035, .012), .06); emit('lampg', (.10, 1.0, .32), 1.4); emit('sgn', (1.0, .82, .60), 1.7); emit('poss', (.30, .60, 1.0), .9)
def setem(name, s, col=None): e = M[name].node_tree.nodes['e']; e.inputs[1].default_value = s; col and setattr(e.inputs[0], 'default_value', (*col, 1))
# ---------- parts
def bx(c, s, mat, bev=.004, R=None, rest=None): v, f = box(c, s, R, bev); return poly('bx', v, f, mat, rest=v if rest is None else v + V(*rest))
def heb(s, size, mat, loc, rx=90, rz=0, depth=.004, la=False, align='CENTER'):
    """solid letters; Hebrew is stored right to left, digits stay in order"""
    import re; t = s if la else ''.join(p if re.match(r'[\d.]+$', p) else p[::-1] for p in re.split(r'([\d.]+)', s)[::-1]); c = D.curves.new('tx', 'FONT'); c.body = t; c.size = size; c.align_x = align; c.align_y = 'CENTER'; c.extrude = depth / 2; c.bevel_depth = depth * .12; c.font = D.fonts.load(LAF if la else HEF, check_existing=True); c.materials.append(M[mat]); o = link(D.objects.new('tx', c)); o.location = loc; o.rotation_euler = (math.radians(rx), 0, math.radians(rz)); return o
def rrect(w, h, r, n=10):
    a = np.linspace(0, np.pi / 2, n); return np.concatenate([np.stack([sx * (w / 2 - r) + r * np.cos(a + k), sy * (h / 2 - r) + r * np.sin(a + k)], -1) for (sx, sy, k) in ((1, 1, 0), (-1, 1, np.pi / 2), (-1, -1, np.pi), (1, -1, 1.5 * np.pi))])
def loop(P, prof, mat, name='loop'):
    """closed frame: profile (in, across) swept round a closed path lying in the y-z plane"""
    P = np.asarray(P, float); T = np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([T[:, 1], -T[:, 0]], -1); q = np.asarray(prof, float); n, k = len(P), len(q); v = np.zeros((n, k, 3)); v[..., 0] = q[None, :, 1]; v[..., 1] = P[:, None, 0] + N[:, None, 0] * q[None, :, 0]; v[..., 2] = P[:, None, 1] + N[:, None, 1] * q[None, :, 0]; i = np.arange(n * k).reshape(n, k); f = np.stack([i, np.roll(i, -1, 1), np.roll(np.roll(i, -1, 0), -1, 1), np.roll(i, -1, 0)], -1).reshape(-1, 4); return poly(name, v.reshape(-1, 3), f, mat)
class Gate:
    """one pedestal: moulded loop with a seam, clear panel, cross bars, cable foot screwed to the floor, alarm lamp on top"""
    def __init__(s, x, y=GY, tag=''):
        W, H, r = .46, 1.56, .15; P = rrect(W, H, r, 14) + V(0, H / 2 + .06); a = np.linspace(0, 2 * np.pi, 20, endpoint=False); pr = np.stack([.034 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .6, .030 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .6], -1); L = [loop(P, pr, 'gplas')]
        c2 = rrect(W - .05, H - .05, r - .025, 12); v = np.concatenate([np.stack([np.full(len(c2), sx), c2[:, 0], c2[:, 1] + H / 2 + .06], -1) for sx in (-.004, .004)]); k = len(c2); L.append(poly('pan', v, [tuple(range(k))[::-1], tuple(range(k, 2 * k))], 'acryl', False)); L += [bx((0, 0, z), (.040, W - .03, h), 'gplas', .010) for z, h in ((.52, .045), (1.10, .045))]; L += [bx((0, 0, .81), (.022, .016, .56), 'gplas', .005), bx((0, 0, .045), (.115, W + .06, .09), 'foot', .014), bx((0, 0, .006), (.16, W + .12, .012), 'chrome', .003)]
        for sy in (-1, 1): L += [cyl((sx * .062, sy * (W / 2 + .035), .010), .009, .008, 'chrome', 14) for sx in (-1, 1)]
        for sx in (-1, 1): q = tube(np.stack([np.full(40, sx * .031), *(rrect(W, H, r, 10) * V(1.0, 1.0) + V(0, H / 2 + .06)).T], -1), .0011, 5, False); L.append(poly('seam', *q, 'foot'))
        z1 = H + .06; m = D.materials[M['lampr'].name].copy(); s.m = m; b = np.linspace(-1, 1, 24); lam = tube(np.stack([0 * b, .105 * b, z1 + .040 - .020 * np.abs(b) ** 3], -1), .020 * (1 - np.abs(b) ** 6) ** .5 + .004, 18); L += [poly('lamp', *lam, m), bx((0, 0, z1 + .024), (.052, .25, .020), 'foot', .008)]; s.L = L
        for o in L: o.location = V(*o.location) + V(x, y, 0)
        s.p = V(x, y, z1 + .04); s.li = look.point(tuple(s.p + V(0, 0, .05)), .05, 0, (1.0, .06, .02)); s.on(0)
    def on(s, k): e = s.m.node_tree.nodes['e']; e.inputs[1].default_value = .06 + 9 * k; e.inputs[0].default_value = (1.0, .05 + .06 * k, .015, 1); s.li.data.energy = 95 * k
def garment(kind, col, stripe=False):
    k = kind + '_'; 
    if kind not in GM:
        v, r, f = GAR[k + 'v'], GAR[k + 'r'], GAR[k + 'f']; F_ = [tuple(int(a) for a in p if a >= 0) for p in f]; from collections import Counter; c = Counter(tuple(sorted((p[i], p[(i + 1) % len(p)]))) for p in F_ for i in range(len(p))); b = np.array(sorted({i for e, n in c.items() if n == 1 for i in e})); from scipy.spatial import cKDTree; o = poly('gar', v, F_, 'cloth', rest=r, tags=dict(hem=cKDTree(r[b]).query(r)[0])); z = o.modifiers.new('s', 'SUBSURF'); z.levels = 0; z.render_levels = 1; GM[kind] = o; o.hide_render = True
    o = D.objects.new('gar', GM[kind].data); link(o); z = o.modifiers.new('s', 'SUBSURF'); z.levels = 0; z.render_levels = 1; o.color = (*col, 0.0 if stripe else 1.0); return o
GM = {}; HG = []
def hanger():
    if not HG: t = np.linspace(-1, 1, 30); a = np.linspace(-.5 * np.pi, .95 * np.pi, 16); v, f = merge([tube(np.stack([.200 * t, 0 * t, .006 - .052 * np.abs(t) ** 1.4], -1), .0075, 10)]); o = poly('hg', v, f, 'hangw'); w = tube(np.concatenate([[(0, 0, .006), (0, 0, .055)], np.stack([.022 * np.cos(a), 0 * a, .080 + .022 * np.sin(a)], -1)]), .0021, 8); q = poly('hk', *w, 'chrome'); HG.extend([o, q]); [setattr(x, 'hide_render', True) for x in HG]
    r = []
    for o in HG: q = D.objects.new('hg', o.data); link(q); r.append(q)
    return r
def hang(p, yaw, kind, col, stripe=False, tilt=0):
    """a garment on its hanger; p = the top of the rail"""
    R = []
    for o in hanger() + [garment(kind, col, stripe)]: o.location = V(*p) - V(0, 0, .105); o.rotation_euler = (math.radians(tilt), 0, math.radians(yaw)); R.append(o)
    return R
KS = ['tee0', 'tee1', 'long0', 'long1', 'loose0', 'loose1']
def rack(x, y, L=1.3, yaw=0, h=1.42, seed=1, pal=PAL, n=None, dress=False, stand=True):
    """free standing rail full of shirts, uneven spacing, the first one turned a little toward the shopper"""
    g = np.random.default_rng(seed); a = math.radians(yaw); d = V(math.cos(a), math.sin(a), 0); w = V(-d[1], d[0], 0); c = V(x, y, 0); P = [c - d * L / 2 + V(0, 0, h), c + d * L / 2 + V(0, 0, h)]; O = [poly('rail', *tube([P[0] - d * .03, P[0], P[1], P[1] + d * .03], .0125, 14), 'chrome')]
    if stand:
        for q in P: O += [poly('leg', *tube([q - V(0, 0, h - .03), q], .0125, 14), 'chrome'), poly('ft', *tube([q * V(1, 1, 0) - w * .25 + V(0, 0, .03), q * V(1, 1, 0) + w * .25 + V(0, 0, .03)], .0125, 12), 'chrome')]
    n = n or int(L / .062); base = int(g.integers(len(pal)))
    for i in range(n): u = (i + .5 + g.normal() * .22) / n; k = 'dress0' if dress and g.random() < .7 else KS[g.integers(6)]; hang(P[0] + d * (u * L * .94 + .03 * L) + V(0, 0, .012), yaw + 90 + g.normal() * 7, k, pal[(base + i // int(g.integers(2, 5))) % len(pal)], g.random() < .14, g.normal() * 2)
    return O
FD = {}
def folded(p, yaw, col, stripe=False, seed=0, w=.25, d=.31, h=.030):
    """a folded shirt: two soft layers with a rolled front edge"""
    k = seed % 5
    if k not in FD:
        g = np.random.default_rng(k + 40); L = []
        for j in range(3): sv, sf = sphere(48, 26); q = np.sign(sv) * np.abs(sv) ** np.array([.22, .22, .75]); wj, dj = w * (1 - .03 * j + g.normal() * .012), d * (1 - .02 * j + g.normal() * .012); q = q * V(wj / 2, dj / 2, h * .22) + V(g.normal() * .003, g.normal() * .004, h * (.19 + .30 * j)); q[:, 2] += .0035 * fb(q[:, 0] * 14 + j * 5 + k, q[:, 1] * 14) + .0025 * pn(q[:, 0] * 40, q[:, 1] * 9 + k); q[:, :2] += .0022 * np.stack([pn(q[:, 1] * 22 + j, q[:, 2] * 60), pn(q[:, 0] * 22 + j, q[:, 2] * 60 + 7)], -1); L.append((q, sf))
        v, f = merge(L); FD[k] = poly('fold', v, f, 'cloth', tags=dict(hem=np.full(len(v), 1.0))); FD[k].hide_render = True
    o = D.objects.new('fold', FD[k].data); link(o); o.location = p; o.rotation_euler.z = math.radians(yaw); o.color = (*col, 0.0 if stripe else 1.0); return o
def stack(p, n, yaw=0, seed=1, pal=PAL):
    g = np.random.default_rng(seed); c = pal[g.integers(len(pal))]; [folded(V(*p) + V(g.normal() * .006, g.normal() * .008, i * .0275), yaw + g.normal() * 2.5, c if g.random() < .7 else pal[g.integers(len(pal))], g.random() < .12, seed * 7 + i) for i in range(n)]
def shelf(x, y, w=1.8, yaw=0, rows=5, z0=.35, dz=.40, seed=1):
    """wall unit: oak boards on black uprights, stacks of folded shirts, warm light strip under each board"""
    g = np.random.default_rng(seed); a = math.radians(yaw); R = rot(0, 0, yaw); at_ = lambda q: V(x, y, 0) + R @ V(*q)
    for sx in (-1, 0, 1): bx(at_((sx * w / 2, .16, 1.15)), (.03, .03, 2.3), 'blk', .003, R)
    for r in range(rows):
        z = z0 + r * dz; bx(at_((0, 0, z)), (w + .04, .36, .028), 'oakw', .004, R, rest=(r * 1.7, r, 0)); st = bx(at_((0, -.15, z - .019)), (w - .06, .012, .006), 'strip', .001, R); n = int(w / .31)
        for i in range(n):
            if g.random() < .92: q = at_(((i + .5) / n * (w - .08) - w / 2 + .04, -.01, z + .015)); stack(q, int(g.integers(3, 8)), yaw + g.normal() * 2, seed * 100 + r * 10 + i)
def paperbag(name='bag', w=.30, h=.36, d=.125, seed=2, crush=1.0, txt=True):
    """paper carrier: folded gussets, creases, turned rim, twisted paper handles. origin = middle of the grip"""
    g = np.random.default_rng(seed); nz, k = 26, 14; Z = np.linspace(0, h, nz); per = []; ed = np.linspace(-1, 1, k, endpoint=False); ring_ = [(x * w / 2, -d / 2) for x in ed] + [(w / 2, y * d / 2) for y in ed] + [(-x * w / 2, d / 2) for x in ed] + [(-w / 2, -y * d / 2) for y in ed]; q = np.array(ring_); v = []
    for z in Z: u = z / h; p = q.copy(); side = np.abs(q[:, 0]) > w / 2 - 1e-6; p[side, 0] -= np.sign(q[side, 0]) * .030 * u ** 1.5 * (1 - np.abs(q[side, 1]) / (d / 2)); p[:, 1] *= 1 - .10 * u; b = crush * .0045 * fb(q[:, 0] * 9 + 3 * seed, np.full(len(q), z * 9)) + crush * .003 * np.abs(pn(q[:, 0] * 16 + z * 11, np.full(len(q), z * 13))); p[:, 1] += np.sign(q[:, 1]) * b * (1 - side); p[:, 0] += np.sign(q[:, 0]) * b * side; v.append(np.c_[p, np.full(len(p), z)])
    v = np.concatenate(v); m = len(q); i = np.arange(nz * m).reshape(nz, m); f = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4).tolist() + [i[0][::-1].tolist()]; top = h + .135; O = [poly(name, v - V(0, 0, top), [tuple(x) for x in f], 'kraft', False)]; z_ = O[0].modifiers.new('s', 'SOLIDIFY'); z_.thickness = .0009; bv = O[0].modifiers.new('b', 'BEVEL'); bv.width = .002; bv.segments = 2; bv.limit_method = 'ANGLE'
    for sy in (-1, 1): t = np.linspace(0, 1, 40); y = sy * (d * .45 * (1 - np.sin(np.pi * t) ** .7) + .006); P_ = np.stack([.055 * np.cos(np.pi * (1 - t)), y, h - .03 + .165 * np.sin(np.pi * t) ** .8], -1) - V(0, 0, top); a = np.linspace(0, 2 * np.pi, 9, endpoint=False); O.append(poly('hdl', *tube(P_, np.array([[.0030, .0022, .0030, .0022, .0030, .0022, .0030, .0022, .0026]] * 40), 9, True, 60), 'rope'))
    if txt:
        for sy, rz in ((-1, 0), (1, 180)): o = heb('the.dan.studio', .036, 'ink', (0, sy * (d / 2 * .93 + .0035), h * .52 - top), 90, rz, .0006, True); O.append(o)
    return O
def spotl(p, tgt, power, ang=46, col=WARM, size=.05, vis=True):
    l = D.lights.new('sp', 'SPOT'); l.energy = power; l.color = col; l.spot_size = math.radians(ang); l.spot_blend = .7; l.shadow_soft_size = size; o = link(D.objects.new('sp', l)); o.location = p; q = (Vector(tgt) - Vector(p)).to_track_quat('-Z', 'Y'); o.rotation_euler = q.to_euler(); o.visible_camera = False
    if vis:
        d = V(*(Vector(tgt) - Vector(p)).normalized()); poly('can', *tube([V(*p) - d * .13, V(*p) - d * .125, V(*p) - d * .01, V(*p)], [.028, .040, .040, .037], 22), 'blk'); poly('len', *tube([V(*p) + d * .0005, V(*p) + d * .002], .033, 22), 'spot'); poly('arm', *tube([V(*p) - d * .07, V(p[0], p[1], 3.0)], .007, 8), 'blk')
    return o
def shop(full=True, seed=3):
    """the whole room"""
    GM.clear(); HG.clear(); FD.clear(); mats(); w = D.worlds.new('w'); look.S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .62, .75, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .045; X, Y, H = 4.3, 9.5, 3.15
    q = lambda a, b, m: poly('pl', a, b, m, False); q([(-9, -9, 0), (9, -9, 0), (9, 0, 0), (-9, 0, 0)], np.array([[0, 1, 2, 3]]), 'tiles'); q([(-X, 0, .001), (X, 0, .001), (X, Y, .001), (-X, Y, .001)], np.array([[0, 1, 2, 3]]), 'floor'); bx((0, 0, .004), (4.6, .05, .012), 'chrome', .003)
    q([(-X, Y, 0), (X, Y, 0), (X, Y, H), (-X, Y, H)], np.array([[0, 1, 2, 3]]), 'wallp'); q([(-X, 0, 0), (-X, Y, 0), (-X, Y, H), (-X, 0, H)], np.array([[0, 1, 2, 3]]), 'wallp'); q([(X, 0, 0), (X, Y, 0), (X, Y, H), (X, 0, H)], np.array([[3, 2, 1, 0]]), 'wallp'); q([(-X, 0, H), (X, 0, H), (X, Y, H), (-X, Y, H)], np.array([[0, 1, 2, 3]]), 'ceil')
    for sx in (-1, 1): bx((sx * 2.42, .10, 1.45), (.24, .30, 2.9), 'blk', .01); bx((sx * 5.6, .12, 1.55), (6.1, .14, 3.1), 'slat', .004)
    bx((0, .10, 2.86), (5.1, .30, .34), 'blk', .01); heb('the.dan.studio', .23, 'sgn', (0, -.075, 2.86), 90, 0, .03, True); bx((0, .1, 3.6), (18, .14, 1.2), 'slat', .004)
    for x in (-2.0, 0, 2.0): bx((x, Y / 2, 3.02), (.035, Y - .6, .03), 'blk', .003)
    # goods
    rack(-2.15, 2.5, 1.35, 90, seed=seed); rack(2.25, 2.3, 1.25, 90, seed=seed + 1); rack(-2.0, 4.6, 1.5, 78, seed=seed + 2, dress=True); shelf(-3.0, Y - .22, 2.2, 0, seed=4); shelf(-.4, Y - .22, 2.2, 0, seed=5)
    for y, s_ in ((2.0, 11), (4.4, 12), (6.8, 13)): shelf(-X + .20, y, 2.0, 90, seed=s_); shelf(X - .20, y, 2.0, -90, seed=s_ + 5)
    # low table with folded shirts
    for z, a in ((.74, 1.0), (.30, .92)): bx((-.05, 5.2, z), (1.25 * a, .80 * a, .045), 'oakw', .006, None, (3, 1, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): bx((-.05 + sx * .56, 5.2 + sy * .34, .37), (.04, .04, .74), 'blk', .004)
    [stack((-.05 + (i - 1.5) * .29, 5.2 + (j - .5) * .37, .765), 3 + (i * 3 + j) % 4, 0, 60 + i * 2 + j) for i in range(4) for j in range(2)]
    # till: oak front, stone top, screen, sign
    cx, cy = 2.05, 6.6; bx((cx, cy, .49), (1.9, .62, .98), 'slat', .008, None, (5, 2, 0)); bx((cx, cy, 1.0), (2.0, .72, .045), 'tiles', .008); bx((cx + .45, cy + .05, 1.05), (.16, .16, .02), 'blk', .004); bx((cx + .45, cy + .08, 1.14), (.03, .03, .2), 'blk', .004); bx((cx + .45, cy + .05, 1.33), (.40, .035, .27), 'blk', .008, rot(12, 0, 0)); bx((cx, cy + .02, 2.42), (.90, .05, .30), 'blk', .01); heb('קופה', .20, 'sgn', (cx, cy - .012, 2.42), 90, 0, .015); [poly('wire', *tube([(cx + a, cy + .02, 2.55), (cx + a, cy + .02, 3.1)], .003, 6), 'chrome') for a in (-.35, .35)]
    for x, y, p in ((-2.0, 1.4, (-2.2, 2.6, .9)), (2.0, 1.3, (2.3, 2.3, .9)), (-2.0, 3.6, (-2.0, 4.7, .9)), (0, 4.0, (-.05, 5.2, .8)), (2.0, 5.4, (2.0, 6.6, 1.2))): spotl((x, y, 2.88), p, 150)
    for sx in (-1, 1):
        for y in (2.0, 4.4, 6.8): spotl((sx * 2.0, y, 2.88), (sx * 4.1, y, 1.4), 85, 80, vis=False)
    for x in (-3.0, -.4): spotl((x, 7.4, 2.88), (x, 9.2, 1.4), 120, 80, vis=False)
    for x, y in ((-3.2, 1.6), (3.2, 1.4), (0, 6.6)): look.area((x, y, 3.05), (x, y, 0), .8, 14, WARM)
    s = [Gate(-GX), Gate(GX)]; return s
class Shop(PF.Shot):
    haze = {}; expo = .15
    def shop(s, **k): s.G = shop(**k)
    def alarm(s, t, t0, k=1.0):
        """both lamps flash together, 3.4 times a second"""
        q = 0 if t < t0 else k * (1.0 if ((t - t0) * 3.4) % 1 < .55 else .10); [g.on(q) for g in s.G]; return q
