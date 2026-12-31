# who was Sylvester.  python3 film.py OUT WIDTH SAMPLES JOB/N "shots" [still]     still: name or name@share
import os, sys, math, json, time; D1 = os.path.dirname(os.path.abspath(__file__)); R1 = os.path.dirname(D1); sys.path[:0] = [R1 + '/pigeon', R1 + '/angler', R1 + '/humans', R1 + '/dandruff', R1 + '/crust']
from film import *; import film as PF, kit
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, R1 + '/giraffe')
from skimage import measure
REG.clear(); HEF = R1 + '/popcorn/rubik-he.ttf'; LAF = R1 + '/popcorn/rubik-la.ttf'; END = 46.7; UP = V(0, 0, 1)
SHOTS = [('a1', 0, 2.15, .6), ('a2', 2.15, 3.52, .75), ('b1', 3.52, 5.95, .6), ('b2', 5.95, 8.15, .6), ('c1', 8.15, 10.55, .75), ('c2', 10.55, 12.30, .7), ('d1', 12.30, 14.9, .5), ('d2', 14.9, 18.45, .7), ('e1', 18.45, 22.75, .75), ('e2', 22.75, 27.0, .75), ('f1', 27.0, 29.35, .6), ('f2', 29.35, 33.35, .6), ('e3', 33.35, 35.95, .8), ('g1', 35.95, 38.0, .6), ('g2', 38.0, 41.4, .75), ('a3', 41.4, 44.6, .6), ('a4', 44.6, END, .6)]
_sc, _pl = scan, plain
def scan(*a, **k): k.setdefault('haze', False); return _sc(*a, **k)
def plain(*a, **k): k.setdefault('haze', False); return _pl(*a, **k)
def sst(u, a, b): u = min(1, max(0, (u - a) / (b - a))); return u * u * (3 - 2 * u)
def back(u): u = min(1, max(0, u)) - 1; return 1 + 2.7 * u ** 3 + 1.7 * u * u
def bx(c, s, mat, bev=.01, R=None, smooth=False): v, f = box(c, s, R, bev); o = poly('bx', v, f, mat, smooth); return o
def rnd(o, w, n=3): m = o.modifiers.new('b', 'BEVEL'); m.width = w; m.segments = n; return o
def lat(prof, mat, k=48, loc=(0, 0, 0), fn=None):
    """turned shape: [(radius, z)...]"""
    P = np.array(prof, float); a = np.linspace(0, 2 * np.pi, k, endpoint=False); v = np.concatenate([np.stack([(r if fn is None else fn(r, a, z)) * np.cos(a), (r if fn is None else fn(r, a, z)) * np.sin(a), np.full(k, z)], -1) for r, z in P]); f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(P) - 1) for j in range(k)]
    f += [tuple(range(k))[::-1], tuple(range((len(P) - 1) * k, len(P) * k))]; o = poly('lat', v, f, mat); o.location = loc; return o
def dark(c=(.01, .015, .04), k=1.0): w = D.worlds.new('w'); look.S.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (*c, 1); b.inputs[1].default_value = k
def heb(t): return t[::-1] if any('\u0590' <= x <= '\u05ff' for x in t) else t
EN_ = dict(zip('סילבסטר דצמבר ראשון גרמניה וינה פראג מרץ אפריל מאי יוני יולי אוגוסט ספטמבר אוקטובר נובמבר ינואר פברואר'.split(), 'SYLVESTER December FIRST GERMANY VIENNA PRAGUE March April May June July August September October November January February'.split())) if os.environ.get('EN') else {}
if EN_: EN_['31.12.335'] = 'DEC 31, 335'
def words(lines, w=1024, h=512, size=200, fill=255, font=HEF, gap=1.15, y0=None):
    im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); H = sum(s for _, s in [(l if isinstance(l, tuple) else (l, size)) for l in lines]) * gap; y = (h - H) / 2 if y0 is None else y0
    for l in lines:
        t, s = l if isinstance(l, tuple) else (l, size); t = EN_.get(t, t); s0 = s; fn_ = font if any('\u0590' <= x <= '\u05ff' for x in t) else LAF; wd = ImageFont.truetype(fn_, int(s), layout_engine=ImageFont.Layout.BASIC).getbbox(t); s = s * min(1, (.95 if t.isupper() else .76) * w / (wd[2] - wd[0])) if EN_ else s; y += (s0 - s) * gap / 2; f = ImageFont.truetype(font if any('\u0590' <= x <= '\u05ff' for x in t) else LAF, int(s), layout_engine=ImageFont.Layout.BASIC); b = f.getbbox(heb(t)); d.text(((w - b[2] + b[0]) / 2 - b[0], y + (s * gap - (b[3] - b[1])) / 2 - b[1]), heb(t), font=f, fill=fill); y += s * gap + (s0 - s) * gap / 2
    return im
_n = [0]
def decal(im, c, W, H, mat_col=(.02, .015, .01), R=None, glow=None, rough=.7, metal=0, depth=.004):
    """ink, paint or carved gold on a surface: a thin card that follows it (faces -Y). returns (object, emission node)"""
    _n[0] += 1; p = f'/tmp/dec_{os.getpid()}_{_n[0]}.png'; im.save(p); m, n = look.new(f'dec{_n[0]}'); t = n('ShaderNodeTexImage', image=D.images.load(p)); t.image.colorspace_settings.name = 'Non-Color'; n.link(n('ShaderNodeTexCoord').outputs['UV'], t.inputs[0])
    b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (*mat_col, 1), 'Roughness': rough, 'Metallic': metal, 'Specular IOR Level': .3}); wear = n.ramp(n.noise(n('ShaderNodeTexCoord').outputs['Object'], 26, 4, .65), .30, .44, .55, 1.0); bp = n('ShaderNodeBump', i={'Strength': .5, 'Distance': depth}); n.link(t.outputs[0], bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal'])
    if glow: b.inputs['Emission Color'].default_value = (*glow, 1)
    b.inputs['Emission Strength'].default_value = 0; tr = n('ShaderNodeBsdfTransparent'); x = n('ShaderNodeMixShader'); n.link(n.m('MULTIPLY', t.outputs[0], wear), x.inputs[0]); n.link(tr.outputs[0], x.inputs[1]); n.link(b.outputs[0], x.inputs[2]); look.out(n, x.outputs[0], False) if False else kit.out(n, x.outputs[0], False)
    v = np.array([(-W / 2, 0, -H / 2), (W / 2, 0, -H / 2), (W / 2, 0, H / 2), (-W / 2, 0, H / 2)]); o = poly('dec', v, np.array([[0, 1, 2, 3]]), m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); o.location = tuple(c)
    if R: o.rotation_euler = R
    return o, b
def veins(name, k=.75):
    """grey and gold veins, chips and grime in the corners"""
    m = M[name]; n = NT(m); b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); c = b.inputs['Base Color'].links[0].from_socket; v = coord(n, 'rest'); a = n.noise(v, 1.1, 8, .62, 1.6); w = n.m('ABSOLUTE', n.m('SUBTRACT', a, .5)); c = n.mix(n.m('MULTIPLY', n.ramp(w, .030, .0), k), c, (.30, .27, .25)); a2 = n.noise(v, 2.7, 7, .6, 2.2); c = n.mix(n.m('MULTIPLY', n.ramp(n.m('ABSOLUTE', n.m('SUBTRACT', a2, .5)), .012, .0), k * .8), c, (.42, .29, .14)); ao = n('ShaderNodeAmbientOcclusion', i={'Distance': .16}); ao.samples = 4; ao.only_local = True; c = n.mix(n.ramp(ao.outputs[1], .25, .85), n.mix(1.0, c, (.42, .34, .26), blend='MULTIPLY'), c); n.link(c, b.inputs['Base Color'])
def drape(x0, x1, z0, z1, y, mat, folds=9, seed=0):
    X, Z = np.meshgrid(np.linspace(0, 1, 150), np.linspace(0, 1, 40)); f = np.sin(X * folds * 2 * np.pi + 1.2 * np.sin(X * 7 + seed) + .5 * Z); poly('drp', np.stack([x0 + (x1 - x0) * X + .03 * f * Z, y + .07 * f * (.35 + .65 * Z) + .03 * pn(X * 9, Z * 5 + seed), z1 + (z0 - z1) * Z], -1).reshape(-1, 3), grid(150, 40), mat).modifiers.new('s', 'SOLIDIFY').thickness = .012; poly('drt', *tube(np.array([(x0 - .1, y, z1), (x1 + .1, y, z1)]), .025, 12)[:2], 'gold')
def garland(P, seed=0, r=.055, n=150):
    """laurel leaves and berries along a line"""
    if 'lfg' not in M: plain('lfg', (.050, .13, .030), .55, (.10, .17, .045), 9, .4, .003, spec=.4); plain('bry', (.42, .03, .02), .35)
    g = np.random.default_rng(seed); P = np.asarray(P, float); L, B = [], []; T_ = np.gradient(P, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None] + 1e-9
    for i in range(n):
        k = int(g.integers(len(P))); d = T_[k] * .8 + g.normal(size=3) * .55; d /= np.linalg.norm(d); q = np.cross(d, g.normal(size=3)); q /= np.linalg.norm(q); u = np.cross(q, d); p = P[k] + g.normal(size=3) * r * .45; l = g.uniform(.07, .12); w = l * .20; L.append((np.array([p, p + d * l * .35 + q * w + u * .006, p + d * l * .5 + u * .014, p + d * l * .35 - q * w + u * .006, p + d * l]), np.array([[0, 1, 2, 3], [1, 4, 3, 2]])))
        if i % 9 == 0: v, f = sphere(10, 8); B.append((v * .013 + p + u * .02, f))
    v, f = merge(L); poly('lfs', v, f, 'lfg'); v, f = merge(B); poly('brs', v, f, 'bry')
def mats():
    scan('stone', 'Plaster001', 1.4, 'rest', tint=(1.12, 1.02, .86), sat=.35, bump=.8, dist=.01, dirt=(.20, .15, .10), dk=.45, dsc=1.4)
    scan('marble', 'Plaster001', 2.2, 'rest', tint=(1.45, 1.38, 1.25), sat=.2, bump=.35, dist=.006, dirt=(.45, .38, .30), dk=.35, dsc=2.2)
    scan('pave', 'aerial_rocks_02', 3.2, 'world', tint=(1.5, 1.32, 1.05), sat=.35, bump=.5, dist=.02)
    scan('rock', 'aerial_rocks_02', 2.4, 'rest', tint=(.62, .50, .42), sat=.7, bump=1.1, dist=.06)
    scan('planks', 'weathered_brown_planks', 1.8, 'world', bump=.8, dist=.01); scan('ivory', 'Fabric085', .16, 'rest', tint=(1.75, 1.60, 1.32), sat=.15, bump=1.0, dist=.004, dirt=(.42, .34, .24), dk=.30, dsc=.8, sheen=.1)
    scan('crimson', 'Fabric086', .10, 'rest', tint=(1.15, .060, .055), sat=1.0, bump=1.0, dist=.004, sheen=.25); scan('purple', 'Fabric086', .10, 'rest', tint=(.34, .06, .42), sat=1.0, bump=1.0, dist=.004, sheen=.25); veins('marble', .45); veins('stone', .16); scan('leather', 'Fabric087', .20, 'rest', tint=(.50, .20, .08), bump=.5, dist=.002)
    plain('gold', (.66, .40, .10), .36, (.42, .24, .06), 30, .5, .002, metal=1); plain('iron', (.20, .20, .21), .45, (.10, .09, .08), 40, .6, .002, metal=.9); plain('sandal', (.10, .045, .02), .7, sc=40, kind='obj'); scan('rope', 'Fabric086', .03, 'rest', tint=(1.1, .8, .45), sat=.5, bump=1, dist=.002); plain('blackc', (.015, .015, .018), .8)
# ---------- the pope
def bone_parent(g, o, bone):
    bpy.context.view_layer.update(); m = o.matrix_world.copy(); o.parent = g.rig; o.parent_type = 'BONE'; o.parent_bone = bone; o.matrix_world = m; bpy.context.view_layer.update()
def mitre(g, party=False):
    """tall pointed hat, two shells, gold bands"""
    hd = g.w((0, 0, 0)); top = Vector(g.pt('head', True)); base = Vector(g.pt('head')); fw = g.d((0, -1, 0)); L = []; zc = base.z + (top.z - base.z) * .62; cc = Vector((base.x, base.y, zc)) + fw * .018
    n, m = 72, 26; a = np.linspace(0, 2 * np.pi, n, endpoint=False); v = []
    for j in range(m):
        t = j / (m - 1); tip = 1 - .62 * np.abs(np.cos(a)) ** 1.6; z = t * .31 * tip; w = .094 + .016 * np.sin(np.pi * t * .8); dp = (.112 + .006 * math.sin(math.pi * t)) * (1 - .86 * t ** 1.7); v.append(np.stack([w * np.cos(a) * (1 - .10 * t), dp * np.sin(a), z], -1))
    v = np.concatenate(v); f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)]
    o = poly('mitre', v, f, 'ivory'); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .006; L.append(o)
    ring = lambda t: v[int(t * (m - 1)) * n:int(t * (m - 1)) * n + n] * np.array((1.03, 1.03, 1))
    for t in (.04, .16): P = ring(t); L.append(poly('band', *tube(np.vstack([P, P[:1]]), .0062, 8)[:2], 'gold'))
    col = [v[j * n + 3 * n // 4] + V(0, -.004, 0) for j in range(4, m - 1)]; L.append(poly('band', *tube(np.array(col), .0075, 8)[:2], 'gold')); q = v[13 * n + 3 * n // 4] + V(0, -.006, 0); L.append(poly('band', *tube(np.array([q + V(-.036, .004, 0), q, q + V(.036, .004, 0)]), .0075, 8)[:2], 'gold'))
    R = Matrix.Rotation(math.radians(g.yaw), 4, 'Z')
    for o in L: o.matrix_world = Matrix.Translation(cc) @ R; bone_parent(g, o, 'head')
    return L
def fill_arm(b):
    """close the two openings on top of the shoulders (small loops of about 30 edges)"""
    E = {e for e in b.edges if e.is_boundary}
    while E:
        e = E.pop(); L = [e]; st = [e]
        while st:
            for v in st.pop().verts:
                for f in v.link_edges:
                    if f in E: E.remove(f); L.append(f); st.append(f)
        c = np.array([v.co for e in L for v in e.verts])
        if len(L) < 40 and abs(c.mean(0)[0]) > .10 and np.ptp(c[:, 2]) < .12:
            r_ = bmesh.ops.holes_fill(b, edges=L, sides=0)['faces']; r_ = bmesh.ops.triangulate(b, faces=r_)['faces']; ed = list({e for f in r_ for e in f.edges}); r_ = bmesh.ops.subdivide_edges(b, edges=ed, cuts=2, use_grid_fill=True); vs = [v for v in r_['geom_inner'] if isinstance(v, bmesh.types.BMVert)]
            for _ in range(8): bmesh.ops.smooth_vert(b, verts=vs, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
import bmesh
def mantle(g, seed, col):
    """long robe and a shoulder cape: the hood of the old cloak is cut off at the neck"""
    import bmesh; H0 = {o: o.hide_render for o in g.rig.children_recursive}; robe(g, 'ivory', seed=seed, hood=True)
    for o in g.rig.children_recursive:
        if o.name.startswith('cape'): o.hide_render = True; continue
        if False:
            b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.z > (.862 + .040 * max(0, min(1, (-v.co.y - .02) / .06))) * g.h], context='VERTS'); b.to_mesh(o.data); b.free(); o.data.materials.clear(); o.data.materials.append(M[col])
        if o.name.startswith('threads') and max((v.co.z for v in o.data.vertices), default=0) > .5 * g.h and min(v.co.z for v in o.data.vertices) > .5 * g.h: o.hide_render = True
        if any(p in o.name for p in ('hair', 'short02')) and o in H0: o.hide_render = H0[o]
    ro = next(o for o in g.rig.children_recursive if o.name.startswith('robe')); q = ro.copy(); q.data = ro.data.copy(); link(q); q.name = 'mant'; h = g.h; co = np.array([v.co for v in q.data.vertices]); no = np.array([v.normal for v in q.data.vertices]); lim = .715 * h + .10 * h * np.clip((np.abs(co[:, 0]) - .10) / .22, 0, 1) ** 2; kill = (co[:, 2] < lim) | (np.abs(co[:, 0]) > .33); co += no * .013; q.data.vertices.foreach_set('co', co.astype(np.float32).ravel()); b = bmesh.new(); b.from_mesh(q.data); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.verts[i] for i in np.nonzero(kill)[0]], context='VERTS')
    for _ in range(6): bmesh.ops.smooth_vert(b, verts=[v for v in b.verts if v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    fill_arm(b); b.to_mesh(q.data); b.free(); q.data.materials.clear(); q.data.materials.append(M[col]); no_w = [v.index for v in q.data.vertices if sum(x.weight for x in v.groups) < .5]; vg = q.vertex_groups.get('spine_03') or q.vertex_groups.new(name='spine_03'); [vg.add([i], 1.0, 'REPLACE') for i in no_w]; print('mantle filled', len(no_w))
def pope(loc, yaw, staff=True, hat=True):
    g = Guy('dold', loc, yaw); g.realskin() if hasattr(g, 'realskin') else None; mantle(g, 4, 'crimson')
    # red stole with gold crosses down the front, following the robe
    ro = next(o for o in g.rig.children_recursive if o.name.startswith('robe')); Q = np.array([tuple(x.co) for x in ro.data.vertices]); h = g.h
    front = lambda x, z: min([q[1] for q in Q[(np.abs(Q[:, 0] - x) < .035) & (np.abs(Q[:, 2] - z) < .03)]] or [-.12]); rig = g.rig
    from scipy.ndimage import gaussian_filter1d as gf
    for sg in (1, -1):
        z = np.linspace(.728 * h, .26 * h, 40); x = sg * np.interp(np.linspace(0, 1, 40), [0, .12, .35, 1], [.075, .085, .078, .088]); w = .042; Y = []
        for dx in (-w, 0, w): Y.append(gf(np.array([front(a + dx, b) for a, b in zip(x, z)]), 2.2) - .014)
        v = np.concatenate([np.stack([x + dx, y, z], -1) for dx, y in zip((-w, 0, w), Y)]); f = [(k * 40 + i, k * 40 + i + 1, (k + 1) * 40 + i + 1, (k + 1) * 40 + i) for k in range(2) for i in range(39)]
        o = poly('stole', v, f, 'crimson'); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .006; L = [o]
        for k in (0, 2): L.append(poly('trim', *tube(v[k * 40:(k + 1) * 40] + V(0, -.003, 0), .0042, 6)[:2], 'gold'))
        for i in (13, 24, 35): c = v[40 + i] + V(0, -.007, 0); L += [poly('cr', *tube(np.array([c + V(0, 0, -.030), c + V(0, 0, .030)]), .006, 6)[:2], 'gold'), poly('cr', *tube(np.array([c + V(-.022, 0, .006), c + V(.022, 0, .006)]), .006, 6)[:2], 'gold')]
        for o in L:
            o.parent = rig; vz = np.array([q.co.z for q in o.data.vertices]) / h
            for b, wt in (('spine_03', np.clip((vz - .68) / .10, 0, 1)), ('spine_01', np.clip((vz - .52) / .10, 0, 1) - np.clip((vz - .68) / .10, 0, 1)), ('pelvis', 1 - np.clip((vz - .52) / .10, 0, 1))): vg = o.vertex_groups.new(name=b); [vg.add([i], float(x_), 'REPLACE') for i, x_ in enumerate(wt) if x_ > 0]
            a = o.modifiers.new('a', 'ARMATURE'); a.object = rig
    if hat: mitre(g)
    g.step('l', [(0, -.03, 0, 0)]); g.step('r', [(0, .03, 0, 0)])
    return g
def crosier():
    """gold shepherd staff, grip at the origin, +Z up"""
    a = np.linspace(0, 1, 60); th = a * 2 * np.pi * 1.35; r = .105 * (1 - .62 * a); hk = np.stack([.105 - r * np.cos(th), 0 * a, .70 + r * np.sin(th)], -1); P = np.vstack([[(0, 0, -1.0)], [(0, 0, -.5)], [(0, 0, 0)], [(0, 0, .45)], [(0, 0, .62)], hk]); L = [poly('cros', *tube(P, .0125, 12)[:2], 'gold')]
    for z in (.42, .56): L.append(lat([(.012, -.02), (.026, -.008), (.026, .008), (.012, .02)], 'gold', 24, (0, 0, z)))
    return L
def rest_arm(g, side, keys=((0, 0),)): k = 1 if side == 'l' else -1; h = g.h / 1.75; g.arm(side, [(t, g.w((k * .262, -.03 + dy, .84 * h)), -Vector((0, 0, 1)) + g.d((0, -.2, 0)), g.d((-k, 0, 0)), g.w((k * .55, .35, 1.08 * h))) for t, dy in keys]); g.grip(side, 26, 14)
SM = {**{k: 0 for k in hface.SCARED}, **hface.SMILE, 'eyeBlinkLeft': 0, 'eyeBlinkRight': 0, 'eyeSquintLeft': .15, 'eyeSquintRight': .15, 'cheekSquintLeft': .3, 'cheekSquintRight': .3}; CALM = {**{k: 0 for k in {**hface.SCARED, **hface.SMILE, **hface.SURPRISE}}, 'mouthSmileLeft': .3, 'mouthSmileRight': .3}; WOW = {**{k: 0 for k in hface.SMILE}, **hface.SURPRISE}
# ---------- tonight: a roof party
class Party(Shot):
    haze = None; expo = .15
    def deck(s, fw=True):
        mats(); dark((.012, .020, .060), 1.0); bx((0, 1, -.05), (9, 9, .1), 'planks'); g = np.random.default_rng(3)
        emit('win', (1.0, .62, .26), 1.6); emit('win2', (.55, .75, 1.0), 1.1); plain('bld', (.030, .036, .060), .9, (.018, .022, .040), 3); emit('bulb', (1.0, .52, .16), 7); plain('rail', (.05, .05, .055), .5, metal=.6)
        L, W1, W2 = [], [], []
        for i in range(70):
            x, y = g.uniform(-60, 60), g.uniform(26, 90); w, d, h = g.uniform(4, 9), g.uniform(4, 8), g.uniform(5, 26) * (1 if abs(x) > 8 else .62); L.append(box((x, y, h / 2 - 16), (w, d, h)))
            for zz in np.arange(-15 + 1.2, h - 16.8, 1.5):
                for xx in np.arange(x - w / 2 + .7, x + w / 2 - .5, 1.15):
                    if g.random() < .42: (W1 if g.random() < .8 else W2).append(box((xx, y - d / 2 - .02, zz), (.62, .03, .85)))
        for q, m in ((L, 'bld'), (W1, 'win'), (W2, 'win2')): v, f = merge(q); poly('city', v, f, m, False)
        for x in np.arange(-4.2, 4.3, .30): bx((x, 3.6, .52), (.02, .02, 1.0), 'rail', .004)
        bx((0, 3.6, 1.05), (8.8, .06, .05), 'rail', .01); bx((0, 3.6, .06), (8.8, .04, .04), 'rail', .01); B = []; WR = []
        for k, (y0, z0) in enumerate(((3.2, 2.9), (1.6, 3.05), (.2, 3.15))):
            t = np.linspace(-1, 1, 60); P = np.stack([t * 4.4, np.full(60, y0) + .25 * t, z0 - .42 * (1 - t * t)], -1); WR.append(tube(P, .006, 6)[:2])
            for i in range(2, 58, 4): v, f = sphere(14, 10); B.append((v * .034 + P[i] - V(0, 0, .05), f))
        v, f = merge(B); s.bulbs = poly('bulbs', v, f, 'bulb'); v, f = merge(WR); poly('wire', v, f, 'blackc')
        for i, c in enumerate(((.9, .06, .05), (1.0, .62, .04), (.05, .32, .85), (.9, .9, .85), (.06, .55, .22))): plain(f'conf{i}', c, .5, emi=c, es=.12)
        r = np.random.default_rng(8); s.cf = [(r.uniform(-1.9, 1.9), r.uniform(-.7, 2.6), r.uniform(0, 3.4), r.uniform(.35, .75), r.uniform(0, 6.3), r.uniform(3, 9), int(r.integers(5))) for _ in range(260)]; s.co = [None] * 5
        s.fwk = [(-7.5, 40, 12, .0, (1.0, .30, .10)), (6.5, 42, 16, .35, (.25, .55, 1.0)), (-1.5, 46, 20, .9, (1.0, .75, .20)), (10, 44, 11, 1.3, (.35, 1.0, .45)), (-11, 42, 17, 1.7, (1.0, .25, .55))]; s.fo = []
        for i, q in enumerate(s.fwk): emit(f'fw{i}', q[4], 3.2)
        s.table()
        area((-2.4, -2.6, 2.8), (0, .3, 1.3), 1.1, 120, (1.0, .72, .45)); area((2.6, -1.8, 2.5), (0, .4, 1.3), 1.0, 55, (1.0, .55, .30)); area((0, 3.0, 2.9), (0, .2, 1.4), 1.6, 70, (.45, .60, 1.0))
    def table(s):
        plain('cloth', (.62, .58, .50), .8, sc=60, bump=.5, dist=.002); plain('bot', (.010, .045, .016), .12, spec=.5); plain('foil2', (.60, .42, .10), .35, metal=1); plain('cake', (.62, .42, .24), .8, (.45, .26, .12), 30, .6, .004); plain('cream', (.80, .74, .64), .5, sc=30); rnd(bx((0, 2.72, .78), (4.2, .80, .05), 'cloth'), .015)
        x, z = np.meshgrid(np.linspace(-2.1, 2.1, 240), np.linspace(0, 1, 20)); poly('tcl', np.stack([x, 2.31 - .03 * np.sin(x * 21) * z - .02 * np.sin(x * 9), .79 - .52 * z], -1).reshape(-1, 3), grid(240, 20), 'cloth'); g = np.random.default_rng(12)
        for x in (-1.75, -1.45, -.95, 1.05, 1.5, 1.8): lat([(.040, 0), (.044, .02), (.044, .19), (.030, .25), (.015, .29), (.015, .345)], 'bot', 28, (x, 2.75 + g.uniform(-.12, .12), .805)); lat([(.017, .26), (.018, .35), (.020, .355), (.012, .372)], 'foil2', 20, (x, 2.75, .805)) if 0 else None
        for k, (r_, z_, h_) in enumerate(((.20, .82, .10), (.145, .92, .09), (.09, 1.01, .08))): lat([(r_, 0), (r_, h_ * .9), (r_ * .95, h_)], 'cream', 48, (-1.18, 2.60, z_ - .015)); v, f = merge([(lambda q: (q[0] * .014 + V(-1.18 + r_ * math.cos(a), 2.60 + r_ * math.sin(a), z_ - .008), q[1]))(sphere(10, 8)) for a in np.linspace(0, 6.28, int(r_ * 130))]); poly('prl', v, f, 'conf0')
        for x in (1.25, .75): lat([(.05, 0), (.012, .02), (.012, .12), (.16, .14), (.165, .15)], 'cream', 36, (x, 2.62, .805)); v, f = merge([(lambda q: (q[0] * V(.032, .032, .024) + V(x + .10 * math.cos(a) * w, 2.62 + .10 * math.sin(a) * w, .985 + (.03 if w < .5 else 0)), q[1]))(sphere(14, 10)) for w in (1.1, .4) for a in np.linspace(0, 5.6, 8 if w > .5 else 3)]); poly('sfg', v, f, 'cake')
        for x, y in ((-2.75, 2.9), (2.75, 2.9)):
            lat([(.20, 0), (.26, .38), (.28, .42), (.24, .42)], 'bld', 36, (x, y, 0)); garland(np.stack([x + .30 * np.sin(np.linspace(0, 40, 300)) * np.linspace(1, .2, 300), y + .30 * np.cos(np.linspace(0, 40, 300)) * np.linspace(1, .2, 300), np.linspace(.45, 1.55, 300)], -1), int(x * 3 + 20), .16, 900)
        n_ = decal(words([('2027', 430)], 1100, 480), (0, 3.45, 2.30), 2.0, .873, (.7, .42, .08), glow=(1.0, .50, .10)); n_[1].inputs['Emission Strength'].default_value = 1.1
    def sky_(s, t):
        for o in s.fo: D.objects.remove(o)
        s.fo = []
        for i, (x, y, z, t0, c) in enumerate(s.fwk):
            u = ((t + .55 - t0) % 2.2) / 1.5
            if not 0 < u < 1: continue
            g = np.random.default_rng(i); L = []; dd = g.normal(size=(90, 3)); dd /= np.linalg.norm(dd, axis=1)[:, None]; R = 7.0 * (1 - (1 - u) ** 2.4); r0 = 7.0 * (1 - (1 - max(0, u - .16)) ** 2.4); th = .075 * (1 - u) ** .8 + .006
            for d_ in dd: L.append(tube(np.array([d_ * r0, d_ * (r0 + R) / 2, d_ * R]) + V(x, y, z - 3.0 * u * u), [th * .3, th * .7, th], 5)[:2])
            v, f = merge(L); o = poly('fw', v, f, f'fw{i}', False); o.visible_shadow = False; s.fo.append(o)
        for k in range(5):
            if s.co[k]: D.objects.remove(s.co[k])
            L = []
            for x, y, z, sp, a, w, c in s.cf:
                if c != k: continue
                zz = (z - sp * t) % 3.4; q = rot(math.degrees(a + w * t), 40 * math.sin(a + 2 * t), math.degrees(a)); v = np.array([(-.014, -.009, 0), (.014, -.009, 0), (.014, .009, 0), (-.014, .009, 0)]) @ q.T + V(x + .08 * math.sin(3 * t + a), y, zz); L.append((v, np.array([[0, 1, 2, 3]])))
            v, f = merge(L); s.co[k] = poly('conf', v, f, f'conf{k}', False)
    def hatp(s, g, c):
        """a paper party cone with a pompom"""
        base = Vector(g.pt('head')); top = Vector(g.pt('head', True)); m = Matrix.Translation(Vector((base.x, base.y, base.z + (top.z - base.z) * .82)) + g.d((0, .012, 0))) @ Matrix.Rotation(math.radians(-8), 4, 'X'); o = lat([(.074, 0), (.050, .075), (.026, .15), (.003, .215)], c, 40); p = sphere(16, 12); q = poly('pom', p[0] * .024 + V(0, 0, .217), p[1], 'conf1')
        for x in (o, q): x.matrix_world = m; bone_parent(g, x, 'head')
    def glass(s, g, side):
        n, m = look.new('glassm') if 'glassm' not in M else (None, None)
        if m: b = m('ShaderNodeBsdfTransparent', i={'Color': (.90, .95, .97, 1)}); gl = m('ShaderNodeBsdfGlossy', i={'Roughness': .03}); fr = m('ShaderNodeFresnel', i={'IOR': 1.4}); x = m('ShaderNodeMixShader'); m.link(fr.outputs[0], x.inputs[0]); m.link(b.outputs[0], x.inputs[1]); m.link(gl.outputs[0], x.inputs[2]); kit.out(m, x.outputs[0], False); plain('wine', (.85, .52, .10), .15, emi=(.9, .45, .06), es=.25)
        L = [lat([(.032, -.085), (.030, -.080), (.0045, -.074), (.0045, .02), (.018, .034), (.026, .07), (.025, .135)], 'glassm', 32), lat([(.004, .024), (.016, .036), (.024, .070), (.0245, .100)], 'wine', 28)]; g.hold(side, L, 0); return L
    def people(s, look_back=False):
        s.p1 = a = Guy('dafm', (-.50, .55, 0), 20); s.p2 = b = Guy('dman', (.50, .55, 0), -22)
        try: b.recolor('casualsuit', .56, top=(.05, .16, .30), k=.9)
        except Exception as e: print(e)
        s.hatp(a, 'conf0'); s.hatp(b, 'conf2')
        for g, sd, ph in ((a, 'l', 0), (b, 'r', 0)):
            k = 1 if sd == 'l' else -1; h = g.h / 1.75; K = []
            for i in range(12): t = i * .32; q_ = .05 * (i % 2); hh_ = V(-.10 if g is a else .10, .10, 1.50 + q_) - V(.05 if g is a else -.05, 0, 0) * (1 - i % 2); K.append((t, hh_, hh_ + V(0, 0, 1), g.w((k * .62, .02, 1.05 * h))))
            g.stick(sd, K); g.grip(sd, 62, 34); s.glass(g, sd)
            rest_arm(g, 'l' if sd == 'r' else 'r', [(0, 0), (1, -.05), (2, .02), (3.4, -.03)])
            g.pose([(i * .32, {'spine_01': (0, 0, 3 * (-1) ** i), 'spine_03': (-3, 0, 3 * (-1) ** i), 'head': (0, 0, (8 if g is a else -8) + 3 * (-1) ** i)}, (.012 * (-1) ** i, 0, -.008 * (i % 2))) for i in range(12)]); g.face([(0, SM), (1.2, SM), (1.28, {**SM, 'eyeBlinkLeft': 1, 'eyeBlinkRight': 1}), (1.36, SM), (3.5, SM)])
@shot
class a1(Party):
    """countdown on the roof: glasses up, fireworks"""
    def build(s): s.deck(); s.people()
    def frame(s, t, d): s.set(t); s.sky_(t); kcam([(0, V(-.40, -2.6, 1.20), V(.0, .6, 1.58), 31), (d, V(.20, -2.0, 1.32), V(.0, .6, 1.58), 31)], t, focus=(0, .5, 1.5), fstop=6, shake=.012)
@shot
class a2(Party):
    """confetti parts and there he is, between them"""
    def build(s):
        s.deck(); s.g = g = pope((0, 1.15, 0), 0); g.pose([(0, {'head': (16, 0, 0), 'spine_03': (4, 0, 0)}, (0, 0, 0)), (.45, {'head': (0, 0, 0)}, (0, 0, 0)), (1.0, {'head': (2, 8, 6)}, (0, 0, 0)), (1.5, {'head': (2, 9, 6)}, (0, 0, 0))])
        for sd, k in (('l', 1), ('r', -1)): g.arm(sd, [(0, g.w((k * .27, -.05, .85)), -UPv + g.d((0, -.2, 0)), g.d((-k, 0, 0)), g.w((k * .6, .3, 1.05))), (.45, g.w((k * .27, -.05, .85)), -UPv + g.d((0, -.2, 0)), g.d((-k, 0, 0)), g.w((k * .6, .3, 1.05))), (.85, g.w((k * .44, -.30, 1.14)), g.d((k * .7, -.7, .15)), UPv, g.w((k * .52, .2, .88))), (1.5, g.w((k * .45, -.30, 1.15)), g.d((k * .7, -.7, .15)), UPv, g.w((k * .52, .2, .88)))]); g.grip(sd, 14, 8)
        g.face([(0, CALM), (.5, CALM), (.9, {**CALM, 'browInnerUp': .9, 'browOuterUpLeft': .8, 'browOuterUpRight': .8}), (1.4, {**CALM, 'browInnerUp': .9, 'browOuterUpLeft': .8, 'browOuterUpRight': .8})]); area((0, -1.6, 2.4), (0, 1.1, 1.6), .7, 60, (1.0, .84, .66))
    def frame(s, t, d): s.set(t); s.sky_(t + 2.1); kcam([(0, V(0, -1.75, 1.55), V(0, 1.1, 1.50), 38), (.5, V(.05, -1.25, 1.56), V(0, 1.1, 1.56), 40), (d, V(.10, -1.10, 1.56), V(0, 1.1, 1.57), 40)], t, focus=(0, 1.0, 1.65), fstop=5, shake=.006)
UPv = Vector((0, 0, 1))
@shot
class a3(Party):
    """back at the party: a toast, and the guest of honour is behind them"""
    def build(s): s.deck(); s.people(); s.g = g = pope((0, 1.9, 0), 0); s.hatp2(g); rest_arm(g, 'l'); rest_arm(g, 'r'); g.pose([(0, {'head': (4, 0, -14)}, (0, 0, 0)), (1.2, {'head': (4, 0, 14)}, (0, 0, 0)), (2.4, {'head': (4, 0, -10)}, (0, 0, 0)), (3.2, {'head': (2, 0, 0)}, (0, 0, 0))]); g.face([(0, CALM), (1.5, CALM), (1.58, {**CALM, 'eyeBlinkLeft': 1, 'eyeBlinkRight': 1}), (1.66, CALM)]); area((0, -.9, 2.7), (0, 1.7, 1.6), .7, 60, (1.0, .84, .66))
    def hatp2(s, g): pass
    def frame(s, t, d): s.set(t); s.sky_(t + .6); kcam([(0, V(.30, -2.5, 1.40), V(0, .8, 1.52), 31), (d, V(-.06, -1.8, 1.62), V(0, 1.0, 1.60), 32)], t, focus=(0, .8, 1.55), fstop=8, shake=.010)
@shot
class a4(Party):
    """he winks at us"""
    def build(s):
        s.deck(); s.g = g = pope((0, 1.15, 0), 0); rest_arm(g, 'l'); s.f = g.w; h = g.h / 1.75; g.arm('r', [(0, g.w((-.27, -.05, .85)), -UPv + g.d((0, -.2, 0)), g.d((1, 0, 0)), g.w((-.6, .3, 1.05))), (.25, g.w((-.27, -.05, .85)), -UPv + g.d((0, -.2, 0)), g.d((1, 0, 0)), g.w((-.6, .3, 1.05))), (.75, g.w((-.33, -.26, 1.42 * h)), g.d((.05, -.1, 1)), g.d((0, -1, 0)), g.w((-.52, .1, 1.0))), (1.05, g.w((-.36, -.26, 1.43 * h)), g.d((-.25, -.1, 1)), g.d((0, -1, 0)), g.w((-.54, .1, 1.0))), (1.35, g.w((-.32, -.26, 1.42 * h)), g.d((.20, -.1, 1)), g.d((0, -1, 0)), g.w((-.52, .1, 1.0))), (2.1, g.w((-.35, -.26, 1.42 * h)), g.d((-.1, -.1, 1)), g.d((0, -1, 0)), g.w((-.52, .1, 1.0)))]); g.grip('r', 10, 6)
        g.pose([(0, {'head': (4, 0, 8)}, (0, 0, 0)), (.6, {'head': (0, -5, 0)}, (0, 0, 0)), (2.1, {'head': (0, -7, -3)}, (0, 0, 0))]); g.face([(0, CALM), (.8, SM), (1.10, SM), (1.18, {**SM, 'eyeBlinkLeft': 1}), (1.42, {**SM, 'eyeBlinkLeft': 1}), (1.52, SM), (2.1, SM)]); area((0, -1.6, 2.4), (0, 1.1, 1.6), .7, 60, (1.0, .84, .66))
    def frame(s, t, d): s.set(t); s.sky_(t + 1.4); kcam([(0, V(-.10, -1.10, 1.52), V(0, 1.1, 1.52), 38), (d, V(.06, -.62, 1.58), V(0, 1.1, 1.60), 42)], t, focus=(0, 1.0, 1.65), fstop=5, shake=.006)
# ---------- Rome
def oldtown(y0=16, y1=46, x0=-30, x1=40, seed=6, n=60):
    if 'tile' not in M: scan('tile', 'aerial_rocks_02', 1.1, 'rest', tint=(1.5, .52, .28), bump=1, dist=.05); scan('stucco', 'Plaster001', 3.0, 'rest', tint=(1.25, .92, .62), sat=.7, bump=.6, dist=.02, dirt=(.25, .15, .09), dk=.5)
    g = np.random.default_rng(seed); W, R_, K_ = [], [], []
    for _ in range(n):
        x, y = g.uniform(x0, x1), g.uniform(y0, y1); w, d, h = g.uniform(3, 6), g.uniform(3, 5), g.uniform(2.6, 5.0) + (y - y0) * .10; W.append(box((x, y, h / 2), (w, d, h))); e = .35; R_.append((np.array([(x - w / 2 - e, y - d / 2 - e, h), (x + w / 2 + e, y - d / 2 - e, h), (x + w / 2 + e, y + d / 2 + e, h), (x - w / 2 - e, y + d / 2 + e, h), (x - w / 2 - e, y, h + d * .28), (x + w / 2 + e, y, h + d * .28)]), [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)]))
        for q in np.arange(x - w / 2 + .6, x + w / 2 - .4, 1.1): K_.append(box((q, y - d / 2 - .01, h * .66), (.36, .05, .60)))
    v, f = merge(W); poly('tw', v, f, 'stucco', False); v = np.concatenate([q[0] for q in R_]); f = [tuple(i + 6 * k for i in p) for k, q in enumerate(R_) for p in q[1]]; poly('tr', v, f, 'tile', False); v, f = merge(K_); poly('tk', v, f, 'blackc', False)
    if 'cyp' not in M: plain('cyp', (.020, .050, .018), .8, (.045, .080, .025), 6, 1, .05)
    C_ = []
    for _ in range(26):
        x, y, h = g.uniform(x0, x1), g.uniform(y0 - 3, y1 - 8), g.uniform(4, 7.5); v, f = sphere(26, 30); k = 1 + .22 * fb3(v * V(5, 5, 11) + h, 4); C_.append((v * k[:, None] * V(.55, .55, h / 2) + V(x, y, h / 2), f))
    v, f = merge(C_); poly('cyps', v, f, 'cyp')
def column(x, y, h=5.2, r=.36):
    fl = lambda R, a, z: R * (1 - .055 * np.maximum(0, np.cos(a * 20)) ** .6) if .5 < z < h - .62 else R * np.ones_like(a); L = [lat([(r * 1.30, 0), (r * 1.30, .16), (r * 1.36, .22), (r * 1.18, .30), (r * 1.22, .38), (r, .46)] + [(r * (1 - .14 * t ** 1.6), .5 + (h - 1.12) * t) for t in np.linspace(0.001, 1, 10)] + [(r * .95, h - .60), (r * .90, h - .55), (r * 1.10, h - .40), (r * 1.34, h - .22), (r * 1.42, h - .18)], 'marble', 120, (x, y, 0), fl), rnd(bx((x, y, h - .09), (r * 3.0, r * 3.0, .18), 'marble'), .02), rnd(bx((x, y, -.06), (r * 3.0, r * 3.0, .20), 'marble'), .02)]; return L
def temple(y=9.0, n=6, w=2.05, h=5.2, z0=.9):
    for k in range(4): rnd(bx((0, y - 1.1 + .34 * k + 3, .11 + .22 * k), ((n - 1) * w + 3.4 - .4 * k, 8, .22), 'marble'), .02)
    for i in range(n):
        for o in column((i - (n - 1) / 2) * w, y, h): o.location.z += z0
        if i in (0, n - 1):
            for j in (1, 2):
                for o in column((i - (n - 1) / 2) * w, y + j * w, h): o.location.z += z0
    W = (n - 1) * w + 1.5; z = z0 + h; rnd(bx((0, y + 2, z + .30), (W, 5.4, .60), 'marble'), .02); rnd(bx((0, y + 2, z + .72), (W + .5, 5.9, .26), 'stone'), .03); bx((0, y + 3.4, z0 + h / 2), (W - 1.2, .4, h), 'stone')
    t = z + .85; H = W * .17; v = np.array([(-W / 2 - .25, y - .9, t), (W / 2 + .25, y - .9, t), (0, y - .9, t + H), (-W / 2 - .25, y + 4.9, t), (W / 2 + .25, y + 4.9, t), (0, y + 4.9, t + H)]); poly('ped', v, [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], 'stone', False); bx((0, y + .6, z0 + 1.7), (1.5, .3, 3.4), 'blackc')
    lat([(.30, 0), (.34, .10), (.20, .18), (.30, .40), (.22, .62), (.02, .78)], 'marble', 30, (0, y - .95, t + H - .10))
    for sg in (1, -1): a = math.degrees(math.atan2(H, W / 2 + .25)); rnd(bx((sg * (W / 4 + .1), y - 1.0, t + H / 2 + .08), (math.hypot(W / 2 + .4, H) + .1, .5, .20), 'marble', R=rot(0, sg * a, 0)), .02)
class Rome(Shot):
    haze = None; expo = -.25
    def forum(s):
        mats(); sky('kloofendal_48d_partly_cloudy_puresky_2k', sun_az=215, light=.75, view=.62, sat=1.25, top=(.45, .62, 1.0), topk=.4); sun(222, 34, 4.2, (1.0, .82, .60), 1.0); L = []; g = np.random.default_rng(2); n = 0
        for x in np.arange(-11, 11, 1.1):
            for y in np.arange(-4, 13, .8): L.append(box((x + (.55 if int(round(y / .8)) % 2 else 0), y, -.06 + g.uniform(-.006, .006)), (1.085, .785, .12)))
        v, f = merge(L); rnd(poly('pave', v, f, 'pave', False), .012, 2); temple(); oldtown(17, 44, -34, 34, 6, 60); [drape(sx * 5.15 - .55, sx * 5.15 + .55, 1.7, 4.6, 8.35, 'crimson', 4, sx) for sx in (-.6, .6)]; garland(np.stack([np.linspace(-5, 5, 160), np.full(160, 7.35), 5.75 - .35 * np.abs(np.sin(np.linspace(0, 5, 160) * np.pi))], -1), 3, .08, 900)
        for sx in (-1, 1):
            for i, y in enumerate((-.2, 3.2, 6.4)): column(sx * 4.6, y, 4.6 if i else 2.4 if sx > 0 else 4.6, .32)
        s.br = []
        for x, y in ((-3.0, 4.6), (3.0, 4.6)): lat([(.30, 0), (.30, .06), (.10, .12), (.08, .85), (.16, .95), (.40, 1.10), (.42, 1.16)], 'iron', 40, (x, y, 0)); s.br.append(Fire((x, y, 1.05), 1.1, 'fireA', 40, len(s.br), len(s.br) * .9, .1, 1, 1.0))
@shot
class b1(Rome):
    """Sylvester was a pope in Rome"""
    def build(s):
        s.forum(); s.g = g = pope((0, 1.6, 0), 0); h = g.h / 1.75; S_ = crosier(); g.stick('r', [(0, g.w((-.36, -.24, 1.12 * h)), g.w((-.37, -.25, 2.4))), (1.2, g.w((-.37, -.25, 1.14 * h)), g.w((-.38, -.26, 2.4))), (2.5, g.w((-.36, -.24, 1.12 * h)), g.w((-.37, -.25, 2.4)))]); g.grip('r', 74, 40); g.hold('r', S_, 0)
        g.arm('l', [(0, g.w((.27, -.06, .86 * h)), -UPv + g.d((0, -.2, 0)), g.d((-1, 0, 0)), g.w((.6, .3, 1.05))), (.35, g.w((.27, -.06, .86 * h)), -UPv + g.d((0, -.2, 0)), g.d((-1, 0, 0)), g.w((.6, .3, 1.05))), (1.15, g.w((.34, -.32, 1.38 * h)), g.d((.06, -.15, 1)), g.d((0, -1, 0)), g.w((.50, .10, .98))), (2.5, g.w((.36, -.32, 1.40 * h)), g.d((.10, -.15, 1)), g.d((0, -1, 0)), g.w((.50, .10, .98)))]); g.grip('l', 12, 8)
        g.pose([(0, {'head': (10, 0, 10)}, (0, 0, 0)), (.9, {'head': (0, 0, 0)}, (0, 0, 0)), (2.5, {'head': (-2, 0, -4)}, (0, 0, 0))]); g.face([(0, CALM), (1.4, CALM), (1.48, {**CALM, 'eyeBlinkLeft': 1, 'eyeBlinkRight': 1}), (1.56, CALM)])
    def frame(s, t, d): s.set(t); c = kcam([(0, V(-1.3, -1.9, .80), V(.10, 2.2, 1.95), 27), (d, V(-.45, -.65, 1.35), V(.0, 1.7, 1.62), 32)], t, focus=(0, 1.6, 1.5), fstop=9, shake=.004); [f.frame(t, c) for f in s.br]
@shot
class b2(Rome):
    """long ago: he walks up to the temple, the camera rises over the forum"""
    def build(s): s.forum(); s.g = g = pope((0, 3.2, 0), 180); rest_arm(g, 'l', [(0, .05), (.6, -.08), (1.2, .06), (1.8, -.08), (2.4, .05)]); S_ = crosier(); g.stick('r', [(t, g.w((-.36, -.24 - .05 * math.sin(t * 5), 1.10)), g.w((-.37, -.25 - .1 * math.sin(t * 5), 2.4))) for t in np.arange(0, 2.6, .2)]); g.grip('r', 74, 40); g.hold('r', S_, 0); g.pose([(t, {'spine_01': (3, 0, 3 * math.sin(t * 5)), 'head': (-8, 0, 0)}, (0, 0, .012 * abs(math.sin(t * 5)))) for t in np.arange(0, 2.6, .2)]); s.x0 = g.rig.location.copy()
    def frame(s, t, d): s.set(t); c = kcam([(0, V(1.3, -.6, 1.0), V(-.1, 5.5, 2.4), 24), (d, V(2.4, -3.2, 4.4), V(-.2, 7.5, 3.2), 24)], t, fstop=0, shake=.004); [f.frame(t, c) for f in s.br]
# ---------- the dragon under the city
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def ell(p, c, r): q = (p - V(*c)) / V(*r); l = np.sqrt((q * q).sum(-1)) + 1e-9; return (l - 1) * min(r)
def march(f, lo, hi, h):
    ax = [np.arange(l, u + h, h) for l, u in zip(lo, hi)]; X = np.stack(np.meshgrid(*ax, indexing='ij'), -1); v, t, _, _ = measure.marching_cubes(f(X).astype(np.float32), 0.0, spacing=(h,) * 3, gradient_direction='ascent'); return v + V(*lo), t
def scales(name, col, col2, belly=False):
    m, n = look.new(name); v = coord(n, 'rest'); vo = n('ShaderNodeTexVoronoi', feature='F1', i={'Scale': 13.0 if not belly else 7.0, 'Randomness': .55}); n.link(v, vo.inputs['Vector']); ve = n('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE', i={'Scale': 13.0 if not belly else 7.0, 'Randomness': .55}); n.link(v, ve.inputs['Vector']); e = n.ramp(ve.outputs[0], .0, .09)
    c = n.mix(n.ramp(n.noise(v, 1.6, 4, .6), .35, .65), col, col2); c = n.mix(1.0, c, n.mix(e, (.18, .16, .16), (1.15, 1.12, 1.08)), blend='MULTIPLY'); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .52, 'Specular IOR Level': .4}); n.link(c, b.inputs['Base Color']); h = n.m('ADD', n.m('MULTIPLY', e, .8), n.m('MULTIPLY', n.m('SUBTRACT', 1, vo.outputs[0]), .5)); q = n('ShaderNodeBump', i={'Strength': .85, 'Distance': .022}); n.link(h, q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); kit.out(n, b.outputs[0], False)
class Dragon:
    """head built from a distance field; neck, body, wings from splines. head space: nose toward -Y, 1 unit = 1 m"""
    def __init__(s):
        scales('dsc', (.030, .115, .050), (.055, .060, .022)); scales('dbel', (.30, .20, .08), (.20, .12, .05), True); plain('horn', (.20, .15, .10), .6, (.08, .055, .035), 14, .6, .01); plain('tooth', (.62, .55, .40), .4, (.45, .36, .22), 20); emit('dey', (1.0, .52, .05), 7); plain('pup', (.004, .004, .004), .2); plain('mth', (.30, .030, .022), .4, emi=(1.0, .16, .02), es=.6, sc=10); plain('wng', (.13, .040, .030), .7, (.07, .022, .018), 5, .6, .02, sss=.1); s.e = link(D.objects.new('dh', None)); s.j = link(D.objects.new('dj', None)); s.j.parent = s.e; s.j.location = (0, .10, -.10)
        def up_(p):
            q = p.copy(); q[..., 0] = np.abs(q[..., 0]); d = ell(q, (0, .10, .06), (.30, .36, .25)); d = smin(d, ell(q, (0, -.42, -.01), (.185, .50, .135)), .12); d = smin(d, ell(q, (.10, -.80, .035), (.085, .11, .075)), .05); d = smin(d, ell(q, (.19, -.08, .20), (.085, .21, .060)), .05); d = smin(d, ell(q, (.22, .08, -.03), (.11, .20, .13)), .08)
            d = np.maximum(d, -ell(q, (.105, -.875, .060), (.028, .040, .024))); d = np.maximum(d, -ell(q, (.265, -.13, .125), (.075, .080, .058))); return np.maximum(d, -(q[..., 2] + .085))
        def jw(p): q = p.copy(); q[..., 0] = np.abs(q[..., 0]); d = ell(q, (0, -.42, -.03), (.165, .56, .085)); d = smin(d, ell(q, (.17, .02, .0), (.09, .16, .10)), .06); d = smin(d, ell(q, (0, -.86, -.07), (.06, .08, .06)), .04); return np.maximum(d, (q[..., 2] - .012 - .05 * np.clip(-q[..., 1] - .8, 0, 1)))
        v, f = march(up_, (-.5, -1.1, -.35), (.5, .6, .45), .018); s.put('up', v, f, 'dsc', s.e); v, f = march(jw, (-.4, -1.15, -.25), (.4, .35, .2), .018); s.put('jaw', v, f, 'dsc', s.j)
        s.put('pal', *box((0, -.40, -.088), (.26, .86, .012)), 'mth', s.e); s.put('tong', *tube(np.array([(0, .05, .02), (0, -.35, .045), (0, -.62, .075), (0, -.78, .05)]), [.07, .065, .045, .012], 14)[:2], 'mth', s.j)
        for sg in (1, -1):
            for i in range(9): y = -.90 + i * .10; x = sg * float(np.interp(y, [-.9, -.7, -.3, 0], [.075, .125, .165, .20])); L = (.115 if i in (0, 1) else .062) * (1 - .04 * i); s.put('t', *tube(np.array([(x, y, -.075), (x * .98, y - .006, -.075 - L * .6), (x * .95, y + .012, -.075 - L)]), [.021, .014, .002], 10)[:2], 'tooth', s.e)
            for i in range(8): y = -.92 + i * .105; x = sg * float(np.interp(y, [-.95, -.7, -.3, 0], [.050, .115, .150, .17])); s.put('t', *tube(np.array([(x, y, 0), (x * .97, y, .042), (x * .94, y + .008, .072)]), [.018, .012, .002], 10)[:2], 'tooth', s.j)
            v, f = sphere(28, 20); s.put('ey', v * .062 + V(sg * .222, -.13, .125), f, 'dey', s.e); s.put('pu', v * V(.012, .010, .046) + V(sg * .279, -.150, .125), f, 'pup', s.e); t = np.linspace(0, 1, 16)
            s.put('hr', *tube(np.stack([sg * (.15 + .16 * t), .22 + .62 * t, .20 + .28 * np.sin(t * 2.0)], -1), .062 * (1 - t) ** .8 + .003, 16)[:2], 'horn', s.e); s.put('hr', *tube(np.stack([sg * (.26 + .15 * t), .16 + .34 * t, .02 + .05 * t], -1), .040 * (1 - t) ** .8 + .002, 12)[:2], 'horn', s.e)
            for i in range(4): s.put('sp', *tube(np.array([(sg * (.20 + .02 * i), .02 + .07 * i, .20 - .02 * i), (sg * (.25 + .03 * i), .10 + .08 * i, .28 - .03 * i)]), [.026, .003], 8)[:2], 'horn', s.e)
        s.neck = None; s.lt = point((0, -.35, -.06), .06, 0, (1.0, .30, .06)); s.lt.parent = s.e
    def put(s, n, v, f, m, p): o = poly(n, v, f, m); o.parent = p; return o
    def pose(s, head, aim_, jaw, root, bend, t=0, roll=0):
        """head = where the back of the skull is, aim_ = what the nose points at, root = where the neck leaves the body"""
        d = (Vector(aim_) - Vector(head)).normalized(); s.e.matrix_world = Matrix.Translation(Vector(head)) @ d.to_track_quat('-Y', 'Z').to_matrix().to_4x4() @ Matrix.Rotation(math.radians(roll), 4, 'Y'); s.j.rotation_euler = (math.radians(jaw), 0, 0); s.lt.data.energy = 14 * min(1, jaw / 20)
        for o in s.neck or []: D.objects.remove(o)
        a, b = Vector(root), Vector(head) - d * .25; u = np.linspace(0, 1, 60)[:, None]; c1 = np.array(a + Vector(bend)); c2 = np.array(b - d * 1.5 + Vector((0, 0, .35))); a, b = np.array(a), np.array(b); P = (1 - u) ** 3 * a + 3 * (1 - u) ** 2 * u * c1 + 3 * (1 - u) * u * u * c2 + u ** 3 * b; r = np.interp(u[:, 0], [0, .3, .8, 1], [.62, .40, .27, .25]) * (1 + .02 * math.sin(3 * t)); v, f = tube(P, r, 36)[:2]; w = np.linspace(0, 1, len(v)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        k = len(v) // 60; ang = np.tile(np.linspace(0, 2 * np.pi, 36, endpoint=False), 60); rest = np.stack([np.cos(ang) * .4, np.repeat(L, 36), np.sin(ang) * .4], -1); rest = np.vstack([rest, np.zeros((len(v) - len(rest), 3))]) if len(v) > len(rest) else rest[:len(v)]
        s.neck = [poly('neck', v, f, 'dsc', rest=rest)]; T_ = np.gradient(P, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; Q = []
        for i in range(3, 58, 3): n_ = V(0, 0, 1) - T_[i] * T_[i][2]; n_ /= np.linalg.norm(n_) + 1e-6; h_ = .34 * math.sin(math.pi * i / 60) + .10; Q.append(tube(np.array([P[i] + n_ * r[i] * .9, P[i] + n_ * (r[i] + h_ * .55) - T_[i] * .06, P[i] + n_ * (r[i] + h_) - T_[i] * .18]), [.075, .045, .004], 8)[:2])
        v, f = merge(Q); s.neck.append(poly('spk', v, f, 'horn'))
    def body(s, c, yaw=0):
        """the coiled mass behind, and two folded wings"""
        t = np.linspace(0, 1, 90); P = np.stack([c[0] + 2.0 * np.cos(t * 5.2 + 1.2) * (1 - .25 * t), c[1] + 1.2 * np.sin(t * 5.2 + 1.2) + .3, c[2] + .55 - .22 * t], -1); poly('bod', *tube(P, .75 * (1 - t) ** .55 + .05, 40)[:2], 'dsc')
        for sg in (1, -1):
            R0 = V(c[0] + sg * .7, c[1] + .4, c[2] + 1.0); tips = [V(sg * x, y, z) for x, y, z in ((1.1, .5, 2.9), (2.3, .6, 2.3), (3.0, .7, 1.2), (3.0, .7, .1))]; F = [np.stack([R0 + (q * u + V(0, .1, .5) * math.sin(math.pi * u)) for u in np.linspace(0, 1, 16)]) for q in tips]
            for q in F: poly('wb', *tube(q, np.linspace(.085, .018, 16), 12)[:2], 'dsc')
            for a, b in zip(F, F[1:]): G = np.stack([[a[i] * (1 - w) + b[i] * w + V(0, .12 * math.sin(math.pi * w), -.16 * math.sin(math.pi * w) * i / 15) for w in np.linspace(0, 1, 12)] for i in range(16)]).reshape(-1, 3); poly('wm', G, grid(12, 16), 'wng')
class Cave(Shot):
    haze = None; expo = .75
    def cave(s):
        mats(); dark((.010, .013, .022), 1.0); n, m = 220, 110; a = np.linspace(-.25 * np.pi, 1.25 * np.pi, n); y = np.linspace(-6, 9, m); A, Y = np.meshgrid(a, y); r = 4.6 + 1.7 * fb(A * 2.2 + 3, Y * .45, 5) + .5 * fb(A * 7, Y * 1.6 + 9, 4); X = r * np.cos(A) * 1.05; Z = r * np.sin(A) * .95 + .6; poly('cv', np.stack([X, Y, Z], -1).reshape(-1, 3), grid(n, m)[:, ::-1], 'rock', rest=np.stack([A * 4.5, Y, Z * .3], -1).reshape(-1, 3))
        x = np.linspace(-6, 6, 160); y = np.linspace(-6, 9, 200); X, Y = np.meshgrid(x, y); Z = .16 * fb(X * .9, Y * .9, 5) + .05 * fb(X * 4, Y * 4, 4) + .04 * X * X * .4 - .02; poly('fl', np.stack([X, Y, Z], -1).reshape(-1, 3), grid(160, 200), 'rock'); g = np.random.default_rng(5)
        for i in range(34):
            x, y, h = g.uniform(-3.4, 3.4), g.uniform(1, 8), g.uniform(.5, 1.7); o = lat([(.24 * h * .6 * (1 - u) ** .8 + .01, -h * u) for u in np.linspace(0, 1, 8)], 'rock', 18, (x, y, 5.0 - .12 * x * x + g.uniform(-.2, .3)))
        poly('bk', *box((0, 9, 3), (14, .3, 10))[:2], 'rock'); s.F = []
        for i, (x, y) in enumerate(((-2.5, .2), (2.7, 1.0))): lat([(.05, 0), (.045, 1.25), (.13, 1.36), (.15, 1.46)], 'iron', 24, (x, y, .05)); s.F.append(Fire((x, y, 1.42), .95, 'fireA', 150, i, i * .8, .1, 2, 1.0, embers=24))
        # broken columns of the city above, light falls through a hole
        for x, y, h in ((-3.0, 3.6, 1.5), (3.3, 4.4, 2.2)): [setattr(o, 'location', (x, y, -.1)) for o in [lat([(.36, 0), (.35, h * .5), (.33, h)], 'marble', 60, (x, y, -.1), lambda R, a, z: R * (1 - .06 * np.maximum(0, np.cos(a * 18))))]]
        area((.6, 3.4, 5.6), (0, 2.8, 0), 1.4, 900, (.60, .74, 1.0)); area((3.0, -1.6, 3.4), (.7, 2.4, 1.8), 1.4, 330, (1.0, .62, .34)); area((-3.0, -2.2, 2.6), (-.6, 1.0, 1.2), 1.2, 110, (.55, .70, 1.0)); s.dg = Dragon(); s.dg.body((.4, 5.6, .2))
@shot
class c1(Cave):
    """the legend: he faces the dragon, it lunges and roars"""
    def build(s):
        s.cave(); s.g = g = pope((-.95, .1, .10), 150); h = g.h / 1.75; S_ = crosier(); g.stick('r', [(0, g.w((-.30, -.34, 1.10 * h)), g.w((-.34, -.42, 2.4))), (.9, g.w((-.30, -.34, 1.10 * h)), g.w((-.34, -.42, 2.4))), (1.35, g.w((-.22, -.50, 1.36 * h)), g.w((-.24, -.80, 2.7))), (2.5, g.w((-.22, -.50, 1.38 * h)), g.w((-.24, -.80, 2.7)))]); g.grip('r', 74, 40); g.hold('r', S_, 0); rest_arm(g, 'l')
        g.pose([(0, {'head': (-14, 0, 0)}, (0, 0, 0)), (.7, {'spine_01': (-6, 0, 0), 'head': (-18, 0, 0)}, (0, .06, 0)), (1.35, {'spine_01': (6, 0, 0), 'head': (-16, 0, 0)}, (0, -.04, -.02)), (2.5, {'spine_01': (6, 0, 0), 'head': (-14, 0, 0)}, (0, -.04, -.02))])
    def frame(s, t, d):
        s.set(t); H, A, J = K([(0, V(1.1, 4.0, 3.0), V(.2, 0, 2.4), 6), (.55, V(1.1, 3.6, 3.3), V(-.1, 0, 2.0), 12), (1.0, V(.85, 2.25, 2.45), V(-.5, 0, 1.5), 34), (1.7, V(1.0, 2.6, 2.75), V(-.5, 0, 1.5), 26), (d, V(1.05, 2.8, 2.5), V(-.5, 0, 1.4), 12)], t); s.dg.pose(H, A, float(J) + 2 * math.sin(20 * t), (.4, 5.4, .8), (-.6, -.2, 2.6), t, 4 * math.sin(2 * t)); c = kcam([(0, V(-.75, -2.9, .85), V(.15, 1.6, 1.95), 25), (.9, V(-.55, -2.7, .90), V(.10, 1.6, 1.95), 25), (d, V(-.25, -2.3, 1.05), V(.08, 1.6, 1.85), 26)], t, focus=(0, 1.2, 1.8), fstop=11, shake=.012); [f.frame(t, c) for f in s.F]
@shot
class c2(Cave):
    """and it gives in: the head sinks to the ground before him"""
    def build(s):
        s.cave(); s.g = g = pope((-1.05, 1.0, .10), 100); h = g.h / 1.75; S_ = crosier(); g.stick('r', [(0, g.w((-.36, -.24, 1.12 * h)), g.w((-.37, -.25, 2.4))), (2, g.w((-.36, -.24, 1.12 * h)), g.w((-.37, -.25, 2.4)))]); g.grip('r', 74, 40); g.hold('r', S_, 0)
        g.arm('l', [(0, g.w((.24, -.30, 1.45 * h)), g.d((0, -.5, 1)), g.d((0, -1, -.4)), g.w((.52, .10, 1.0))), (1.0, g.w((.20, -.48, 1.12 * h)), g.d((0, -1, .1)), -UPv, g.w((.52, .05, .98))), (2, g.w((.20, -.50, 1.06 * h)), g.d((0, -1, 0)), -UPv, g.w((.52, .05, .96)))]); g.grip('l', 10, 6); g.pose([(0, {'head': (6, 0, 0)}, (0, 0, 0)), (1, {'head': (22, 0, 0), 'spine_01': (5, 0, 0)}, (0, 0, 0)), (2, {'head': (24, 0, 0), 'spine_01': (6, 0, 0)}, (0, 0, 0))]); g.face([(0, CALM), (2, CALM)])
    def frame(s, t, d):
        s.set(t); H, A, J = K([(0, V(1.1, 2.3, 1.9), V(-.7, .6, 1.4), 10), (.95, V(.75, 1.55, .52), V(-.55, .2, .20), 2), (d, V(.75, 1.52, .48), V(-.55, .2, .16), 1)], t); s.dg.pose(H, A, float(J), (.6, 5.4, .8), (.9, -.8, 1.7), t); c = kcam([(0, V(-.35, -2.35, 1.35), V(.05, 1.3, 1.15), 27), (d, V(-.15, -1.85, 1.05), V(-.05, 1.2, .95), 28)], t, focus=(0, .9, .9), fstop=9, shake=.005); [f.frame(t, c) for f in s.F]
# ---------- the tomb
class Tomb(Shot):
    top = False
    haze = None; expo = .1
    def room(s):
        mats(); dark((.010, .012, .022), 1.0); bx((0, 0, -.05), (9, 9, .1), 'pave'); bx((0, 2.6, 2.4), (9, .3, 5), 'stone'); [column(x, 1.9, 4.4, .30) for x in (-2.0, 2.0)]
        rnd(bx((0, .8, .14), (2.9, 1.5, .28), 'marble'), .03); rnd(bx((0, .8, .68), (2.3, .95, .80), 'marble'), .03); [rnd(bx((x, .8, .68), (.16, 1.03, .80), 'stone'), .03) for x in (-1.12, 1.12)]
        drape(-1.7, -.75, .6, 4.1, 2.25, 'crimson', 5, 1); drape(.75, 1.7, .6, 4.1, 2.25, 'crimson', 5, 4); a_ = np.linspace(0, 2 * np.pi, 120); garland(np.stack([.42 * np.cos(a_), np.full(120, 2.36), 2.95 + .42 * np.sin(a_)], -1), 2, .06, 420); x_ = np.linspace(-1.05, 1.05, 90); garland(np.stack([x_, np.full(90, .285), .98 - .10 * (1 - np.abs(np.sin(x_ * 2.99)))], -1), 7, .035, 0 or 1); [poly('mld', *tube(np.array([(-1.03, .322, z), (1.03, .322, z)]), .022, 10)[:2], 'gold') for z in (.36, .99)]; s.lid = rnd(bx((0, 0, 0), (2.5, 1.12, .20), 'marble'), .05); s.F = []; emit('flm', (1.0, .52, .14), 22); plain('wax', (.80, .70, .52), .5, sss=.3); s.fl = []
        g = np.random.default_rng(1)
        P_ = [(sg * x, .17 - .05 * (i % 2), .28, h) for sg in (-1, 1) for i, (x, h) in enumerate(((.62, .13), (.78, .22), (.95, .17), (1.10, .30), (1.26, .20)))] + [(sg * (1.55 + .24 * i), -.30 - .22 * (i % 2), 0, .3 + .16 * i) for sg in (-1, 1) for i in range(3)] + ([(sg * x, .55 + .14 * (i % 2), 1.28, h) for sg in (-1, 1) for i, (x, h) in enumerate(((.72, .16), (.88, .28), (1.03, .20)))] if s.top else [])
        for x, y, z, h in P_:
            lat([(.045, 0), (.044, h * .9), (.038, h), (.012, h - .006)], 'wax', 28, (x, y, z)); o = lat([(.002, 0), (.013, .018), (.015, .032), (.008, .060), (.001, .092)], 'flm', 18, (x, y, z + h + .006)); o.visible_shadow = False; s.fl.append((o, point((x, y, z + h + .09), .03, 3.0, (1.0, .50, .18)), g.uniform(0, 6)))
        area((-2.6, -2.4, 3.6), (0, .8, .8), 1.2, 42, (.50, .66, 1.0)); area((1.8, -2.6, 2.2), (0, .8, 1.0), 1.0, 14, (1.0, .72, .46))
    def flick(s, t):
        for o, l, p in s.fl: k = 1 + .10 * math.sin(11 * t + p) + .07 * math.sin(23 * t + 2 * p); o.scale = (1, 1, k); o.rotation_euler = (.08 * math.sin(5 * t + p), .10 * math.sin(6.3 * t + p), 0); l.data.energy = 1.5 * k
@shot
class d1(Tomb):
    """a stone page: this day carries his name"""
    top = True
    def build(s):
        s.room(); s.lid.location = (0, .8, 1.18); s.pg = link(D.objects.new('pg', None)); a = [rnd(bx((0, 0, 0), (1.10, .10, 1.36), 'stone'), .035)]; a.append(decal(words([('31', 420), ('דצמבר', 210)], 1024, 1024), (0, -.0525, .10), 1.0, 1.0, (.05, .028, .012))[0]); s.nm = decal(words([('סילבסטר', 230)], 1024, 300), (0, -.0530, -.47), .90, .264, (.40, .05, .03), glow=(1.0, .35, .05)); a.append(s.nm[0]); [setattr(o, 'parent', s.pg) for o in a]
    def frame(s, t, d):
        s.set(t); s.flick(t); u = back(sst(t, 0, .7)); s.pg.location = (0, .42, 1.98 - .5 * (1 - u) * (t < .7)); s.pg.rotation_euler = (math.radians(-7), 0, math.radians(26 * (1 - u))); k = sst(t, 1.0, 1.6); s.nm[1].inputs['Emission Strength'].default_value = 0.35 * k; s.nm[0].scale = (.001 + .999 * k,) * 3; kcam([(0, V(.9, -2.7, 1.55), V(0, .4, 1.80), 27), (d, V(-.25, -2.1, 1.72), V(0, .4, 1.84), 28)], t, focus=(0, .36, 1.8), fstop=6, shake=.004)
@shot
class d2(Tomb):
    """the lid slides shut over the tomb; his hat and staff stay on top"""
    def build(s):
        s.room(); s.in_ = bx((0, .8, 1.075), (2.0, .70, .02), 'blackc'); s.k = link(D.objects.new('k', None)); L = crosier(); [setattr(o, 'parent', s.k) for o in L]; s.k.rotation_euler = (0, math.radians(90), math.radians(6)); s.k.scale = (.80,) * 3; s.nm = decal(words([('סילבסטר', 220)], 1024, 300), (0, .318, .80), 1.3, .381, (.10, .055, .02), glow=(1.0, .5, .12)); s.dt = decal(words([('31.12.335', 200)], 1024, 260), (0, .318, .50), 1.0, .254, (.10, .055, .02), glow=(1.0, .5, .12)); g = Guy('dold', (0, 40, 0), 0); s.hat = mitre(g); bpy.context.view_layer.update(); c = Vector(g.pt('head')); s.m0 = [(o, o.matrix_world.copy()) for o in s.hat]
        for o, m in s.m0: o.parent = None; o.matrix_world = m
        zz = min(m.translation.z for _, m in s.m0); s.hx = Vector((s.m0[0][1].translation.x, s.m0[0][1].translation.y, s.m0[0][1].translation.z)); [setattr(o, 'hide_render', True) for o in g.rig.children_recursive]
    def frame(s, t, d):
        s.set(t); s.flick(t); u = sst(t, .15, 1.55); x = -1.35 * (1 - u); s.lid.location = (x, .8, 1.18 + .02 * (1 - u)); s.k.location = (x + .20, .62, 1.312); T_ = Matrix.Translation(Vector((x - .62, .86, 1.285)) - s.hx)
        for o, m in s.m0: o.matrix_world = T_ @ m
        k = sst(t, 1.55, 2.0); s.nm[1].inputs['Emission Strength'].default_value = .10 * k; s.dt[1].inputs['Emission Strength'].default_value = .10 * sst(t, 2.1, 2.6); kcam([(0, V(1.5, -2.3, 2.2), V(-.1, .7, .95), 29), (1.6, V(.6, -2.1, 1.75), V(-.05, .7, 1.0), 28), (d, V(-.25, -1.65, 1.45), V(-.08, .7, .98), 28)], t, focus=(0, .4, .9), fstop=8, shake=.004)
# ---------- the months, as a row of stones
MON = ['מרץ', 'אפריל', 'מאי', 'יוני', 'יולי', 'אוגוסט', 'ספטמבר', 'אוקטובר', 'נובמבר', 'דצמבר', 'ינואר', 'פברואר']; STP = 1.02
class Months(Shot):
    haze = None; expo = -.15
    def row(s):
        mats(); sky('kloofendal_48d_partly_cloudy_puresky_2k', sun_az=215, light=.60, view=.55, sat=1.3, top=(.45, .62, 1.0), topk=.4); sun(232, 38, 3.8, (1.0, .82, .60), 1.0); L = []
        for x in np.arange(-10, 22, 1.2):
            for y in np.arange(-5, 9, .9): L.append(box((x + (.6 if int(round(y / .9)) % 2 else 0), y, -.06), (1.185, .885, .12)))
        v, f = merge(L); rnd(poly('pave', v, f, 'pave', False), .012, 2); [column(x, 4.2, 5.0, .34) for x in np.arange(-8, 22, 2.4)]; rnd(bx((6, 4.2, 5.35), (32, 1.2, .7), 'marble'), .02); oldtown(11, 40, -22, 36, 9, 70); xx = np.linspace(-8, 21, 500); garland(np.stack([xx, np.full(500, 3.55), 4.75 - .45 * np.abs(np.sin((xx + 8) / 2.4 * np.pi))], -1), 5, .07, 2600); s.T = []
        for i, m in enumerate(MON):
            e = link(D.objects.new(f'm{i}', None)); hi = 1.62; b = rnd(bx((0, 0, hi / 2), (.86, .26, hi), 'marble' if i < 10 else 'stone'), .04); tp = rnd(bx((0, 0, hi + .04), (.96, .34, .10), 'stone'), .03); nm = decal(words([(m, 270 if len(m) < 6 else 215)], 1024, 420), (0, -.1335, .52), .82, .336, (.08, .035, .015)); nu = decal(words([(str(i + 1), 520)], 640, 640), (0, -.1335, 1.10), .70, .70, (.40, .17, .02), glow=(1.0, .30, .01), rough=.35); [setattr(o, 'parent', e) for o in (b, tp, nm[0], nu[0], poly('fr', *tube(np.array([(-.36, -.132, .10), (.36, -.132, .10), (.36, -.132, 1.52), (-.36, -.132, 1.52), (-.36, -.132, .10)]), .013, 6)[:2], 'stone'))]; e.location = (i * STP, 1.0, 0); s.T.append((e, nu))
    def num(s, i, k): s.T[i][1][1].inputs['Emission Strength'].default_value = .55 * k
@shot
class e1(Months):
    """December: the name itself says ten"""
    def build(s): s.row(); x = 9 * STP; s.X = x; s.dc = decal(words([('DECEM', 260)], 1024, 360), (x, .72, 2.15), 1.5, .527, (.45, .26, .06), glow=(1.0, .36, .02)); [setattr(s.T[9][1][0], 'scale', (.001,) * 3)]
    def frame(s, t, d):
        s.set(t); X = s.X; a = back(sst(t, 2.05, 2.6)); s.dc[0].scale = (max(.001, a),) * 3; s.dc[0].location.z = 2.10 + .03 * math.sin(2 * t); s.dc[1].inputs['Emission Strength'].default_value = .9; k = sst(t, 2.75, 3.1); s.T[9][1][0].scale = (max(.001, back(k)),) * 3; s.num(9, k); s.T[9][0].location.z = .10 * sst(t, 1.3, 1.7)
        kcam([(0, V(X + 2.4, -2.9, 1.25), V(X - .2, 1.0, 1.05), 28), (1.4, V(X + .5, -1.85, 1.25), V(X, 1.0, 1.10), 31), (2.0, V(X + .35, -1.95, 1.35), V(X, 1.0, 1.35), 30), (d, V(X - .15, -1.90, 1.40), V(X, 1.0, 1.36), 30)], t, focus=(X, .85, 1.2), fstop=7, shake=.004)
@shot
class e2(Months):
    """count back along the row: ten ... one, March is first"""
    def build(s): s.row(); s.fl = decal(words([('ראשון', 250)], 1024, 360), (0, .70, 2.12), 1.25, .44, (.45, .26, .06), glow=(1.0, .36, .02))
    def frame(s, t, d):
        s.set(t); u = ease((t - .15) / 2.55); x = 9 * STP * (1 - u)
        for i in range(12): k = max(0, 1 - abs(x - i * STP) / .55) if i < 10 else 0; s.T[i][0].location.z = .10 * k; s.num(i, .12 + .88 * k if i < 10 else 0)
        a = back(sst(t, 2.9, 3.35)); s.fl[0].scale = (max(.001, a),) * 3; s.fl[1].inputs['Emission Strength'].default_value = .9; e = sst(t, 2.6, 3.4); kcam([(0, V(9 * STP + 1.1, -2.25, 1.45), V(9 * STP, 1.0, 1.05), 29), (.15, V(9 * STP + 1.1, -2.25, 1.45), V(9 * STP, 1.0, 1.05), 29), (2.7, V(.9, -2.25, 1.45), V(0, 1.0, 1.10), 29), (d, V(.25, -2.0, 1.42), V(0, 1.0, 1.32), 30)], t, focus=(x, .85, 1.1), fstop=7, shake=.004)
@shot
class e3(Months):
    """January and February leave the back of the line and land in front"""
    def build(s): s.row()
    def frame(s, t, d):
        s.set(t)
        for j, i in enumerate((11, 10)):          # February first, then January in front of it
            u = ease((t - .10 - .42 * j) / 1.15); x0, x1 = 2.6 + (i - 10) * STP, -(j + 1) * STP; e = s.T[i][0]; e.location = (x0 + (x1 - x0) * u, 1.0 - 1.0 * math.sin(math.pi * u), 1.9 * math.sin(math.pi * u)); e.rotation_euler = (0, math.radians(-10 * math.sin(2 * math.pi * u)), 0)
            ld = sst(t, 1.24 + .42 * j, 1.30 + .42 * j)
        for i in range(10): s.T[i][0].location.x = i * STP + (3.6 if i > 1 else 0)
        for i in range(12): s.num(i, 0); s.T[i][1][0].scale = (.001,) * 3
        if not hasattr(s, 'nn'):
            s.nn = [decal(words([(q, 520)], 640, 640), (0, -.1335, 1.10), .70, .70, (.40, .17, .02), glow=(1.0, .30, .01), rough=.35) for q in ('1', '2', '3')]
            for o, i in zip(s.nn, (10, 11, 0)): o[0].parent = s.T[i][0]
        for q, (o, b) in enumerate(s.nn): k = sst(t, 1.72 + .12 * q, 1.95 + .12 * q); o.scale = (max(.001, back(k)),) * 3; b.inputs['Emission Strength'].default_value = .55 * k
        kcam([(0, V(1.9, -3.7, 1.75), V(1.0, 1.0, 1.20), 25), (1.7, V(-1.0, -3.1, 1.65), V(-.95, 1.0, 1.05), 26), (d, V(-1.35, -2.75, 1.50), V(-1.15, 1.0, 1.02), 27)], t, focus=(-.8, .9, 1.0), fstop=9, shake=.006)
# ---------- revolt in Spain: a wall of Roman shields moves in
def shield(seed=0):
    a = np.linspace(-.95, .95, 26); z = np.linspace(-.55, .55, 24); A, Z = np.meshgrid(a, z); R = .46; v = np.stack([R * np.sin(A), R - R * np.cos(A) - .02, Z], -1).reshape(-1, 3); o = poly('sh', v, grid(26, 24)[:, ::-1], 'crimson'); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .022; L = [o]; f = lambda x, zz: V(R * math.sin(x), R - R * math.cos(x) - .036, zz)
    e = [f(x, .55) for x in a] + [f(.95, q) for q in z[::-1]] + [f(x, -.55) for x in a[::-1]] + [f(-.95, q) for q in z]; L.append(poly('rim', *tube(np.array(e), .013, 8)[:2], 'gold')); s_ = sphere(28, 18); L.append(poly('boss', s_[0] * V(.105, .075, .105) + V(0, -.040, 0), s_[1], 'gold'))
    for sg in (1, -1):
        for w in (-.34, 0, .34): L.append(poly('ray', *tube(np.array([f(.10 + .05 * abs(w), sg * .13), f(w * 1.3 + .02 * sg, sg * .46)]), .010, 6)[:2], 'gold'))
        t = np.linspace(.26, .78, 14); L.append(poly('wing', *tube(np.array([f(sg * q, .10 * math.sin((q - .26) * 6)) for q in t]), .012, 6)[:2], 'gold'))
    return L
class War(Shot):
    haze = None; expo = .05
    def field(s):
        mats(); sky('dusk', sun_az=95, light=.85, view=.85); sun(120, 9, 3.6, (1.0, .52, .26), 2); g = np.random.default_rng(4); x = np.linspace(-14, 14, 260); y = np.linspace(-6, 40, 260); X, Y = np.meshgrid(x, y); Z = .18 * fb(X * .5, Y * .5, 5) + .06 * fb(X * 2.5, Y * 2.5, 4) + np.maximum(0, Y - 14) * .16 * (.6 + .5 * fb(X * .12, Y * .1 + 4, 3)) - .05; scan('mud', 'Ground110', 2.2, 'world', tint=(.80, .62, .44), bump=1.0, dist=.05); poly('gr', np.stack([X, Y, Z], -1).reshape(-1, 3), grid(260, 260), 'mud'); s.U = []; plain('wdk', (.16, .09, .045), .8, (.09, .05, .025), 18, .5, .004)
        S0 = shield()
        for r in range(4):
            for i in range(11):
                e = link(D.objects.new('u', None)); e.location = ((i - 5) * .80 + (.4 if r % 2 else 0), 2.6 + r * 1.05, 0); K_ = [inst(o, (0, 0, 0)) for o in S0]
                for a, b in zip(K_, S0):
                    a.parent = e; a.location = (0, 0, .95 + (.02 * g.normal()))
                    for q in b.modifiers: w = a.modifiers.new(q.name, q.type); w.thickness = q.thickness
                hv = lat([(.135, 1.50), (.150, 1.54), (.128, 1.60), (.122, 1.70), (.085, 1.80), (.03, 1.845), (.004, 1.85)], 'iron', 28); hv.parent = e; hv.location = (0, .30, 0); t = np.linspace(-1.25, 1.25, 12); cr = poly('crest', *tube(np.stack([0 * t, .30 + .135 * np.sin(t), 1.745 + .150 * np.cos(t) * .98], -1), .030, 8)[:2], 'crimson'); cr.parent = e; fc = poly('dk', *box((0, .30, 1.44), (.19, .16, .22))[:2], 'blackc'); fc.parent = e; bd = poly('bd', *box((0, .42, 1.02), (.40, .24, .72))[:2], 'crimson'); bd.parent = e; lg = poly('lg', *merge([tube(np.array([(q, .42, .72), (q, .34 + .14 * (q > 0), .40), (q, .42, .05), (q, .30, .04)]), [.085, .062, .045, .05], 12)[:2] for q in (-.11, .11)]), 'sandal'); lg.parent = e; sp = [poly('sp', *tube(np.array([(.34, .22, .2), (.34, .10, 2.35)]), .014, 8)[:2], 'wdk'), poly('spt', *tube(np.array([(.34, .10, 2.35), (.34, .096, 2.42), (.34, .085, 2.60)]), [.012, .030, .002], 8)[:2], 'iron')]; [setattr(o, 'parent', e) for o in sp]; s.U.append((e, g.uniform(0, 6.3), r, i))
        [setattr(o, 'hide_render', True) for o in S0]; s.F = [Fire((x_, y_, .1), h_, 'fireA', p_, i, i * .7, .35, 1, 1.0, embers=20) for i, (x_, y_, h_, p_) in enumerate(((-3.4, 9, 4.6, 700), (3.0, 10.5, 5.0, 800), (.2, 14, 6.0, 600)))]; s.AR = [(g.uniform(-3.4, 3.4), g.uniform(-.4, 2.2), g.uniform(.15, 2.0), g.uniform(-.2, .2)) for _ in range(22)]; s.ao = [[poly('ar', *tube(np.array([(0, 0, 0), (0, .62, .30)]), .006, 6)[:2], 'wdk'), poly('af', *box((0, .60, .29), (.05, .09, .05))[:2], 'crimson')] for _ in s.AR]; area((-2.5, -3.2, 2.6), (0, 2.6, 1.2), 1.6, 160, (1.0, .74, .50))
    def march_(s, t, v=.55):
        for e, p, r, i in s.U: st = math.sin(6.2 * t + r * .4); e.location.y = 2.6 + r * 1.05 - v * t; e.location.z = .035 * abs(st); e.rotation_euler = (math.radians(1.5 * math.sin(6.2 * t + p * .2)), 0, math.radians(2.0 * math.sin(3.1 * t + p)))
        for (x, y, t0, dx), L in zip(s.AR, s.ao):
            u = min(1, max(0, (t - t0) / .38)); q = V(x + dx * 3 * (1 - u), y + 5.5 * (1 - u), .02 + 3.4 * (1 - u) - .4 * math.sin(math.pi * u))
            for o in L: o.location = q; o.hide_render = t < t0; o.rotation_euler = (math.radians(4 * math.sin(40 * (t - t0)) * math.exp(-8 * max(0, t - t0 - .38))) if u >= 1 else 0, 0, dx)
@shot
class f1(War):
    def build(s): s.field()
    def frame(s, t, d): s.set(t); s.march_(t); c = kcam([(0, V(-2.3, -1.2, .50), V(.3, 3.0, 1.15), 27), (d, V(-.8, -1.15, .75), V(.2, 2.4, 1.02), 27)], t, focus=(0, 2.2, 1.1), fstop=8, shake=.018); [f.frame(t, c) for f in s.F]
@shot
class f2(Rome):
    """new leaders are needed sooner: two men in white climb the steps of power, the laurel changes heads"""
    def build(s):
        s.forum(); s.A = []
        for k, (nm, x, yw) in enumerate((('dman', -.62, 24), ('dafm', .62, -24))):
            g = Guy(nm, (x, 1.7, 0), yw); mantle(g, k + 2, 'crimson' if k == 0 else 'purple'); rest_arm(g, 'l' if k else 'r', [(0, 0), (2, -.04), (4, 0)]); sd = 'r' if k else 'l'; kk = 1 if sd == 'l' else -1; h = g.h / 1.75; g.arm(sd, [(0, g.w((kk * .27, -.06, .86 * h)), -UPv + g.d((0, -.2, 0)), g.d((-kk, 0, 0)), g.w((kk * .6, .3, 1.05))), (1.1, g.w((kk * .27, -.06, .86 * h)), -UPv + g.d((0, -.2, 0)), g.d((-kk, 0, 0)), g.w((kk * .6, .3, 1.05))), (1.8, g.w((kk * .36, -.30, 1.42 * h)), g.d((.08 * kk, -.1, 1)), g.d((0, -1, 0)), g.w((kk * .56, .10, 1.0))), (4, g.w((kk * .36, -.30, 1.44 * h)), g.d((.08 * kk, -.1, 1)), g.d((0, -1, 0)), g.w((kk * .56, .10, 1.0)))]); g.grip(sd, 10, 6)
            g.pose([(0, {'head': (14, 0, 0)}, (0, 0, 0)), (1.0, {'head': (10, 0, 0)}, (0, 0, 0)), (1.8, {'head': (-4, 0, -20 if k == 0 else 20), 'spine_03': (-3, 0, 0)}, (0, 0, 0)), (4, {'head': (-4, 0, -22 if k == 0 else 22), 'spine_03': (-3, 0, 0)}, (0, 0, 0))]); g.face([(0, CALM), (2.2, CALM), (2.28, {**CALM, 'eyeBlinkLeft': 1, 'eyeBlinkRight': 1}), (2.36, SM), (4, SM)]); s.A.append((g, s.laurel(g)))
    def laurel(s, g):
        plain('leaf', (.55, .38, .08), .4, (.36, .24, .05), 30, .4, .002, metal=1); top = Vector(g.pt('head', True)); b = Vector(g.pt('head')); c = Vector((b.x, b.y, b.z + (top.z - b.z) * .66)) + g.d((0, -.005, 0)); L = []; e = link(D.objects.new('lr', None)); e.location = c; e.rotation_euler = (0, 0, math.radians(g.yaw))
        for i in range(30):
            a = -math.pi / 2 + (.12 + .88 * (i // 2) / 14) * math.pi * (1 if i % 2 else -1); p = V(.098 * math.cos(a), .118 * math.sin(a), .010 * math.sin(i * 2)); d_ = V(-math.sin(a), math.cos(a), 0) * (1 if i % 2 else -1); q = V(math.cos(a), math.sin(a), 0); v = np.array([p, p + d_ * .025 + UP * .016 + q * .012, p + d_ * .062 + q * .020 + UP * .006, p + d_ * .025 - UP * .014 + q * .012]); L.append((v, np.array([[0, 1, 2, 3]])))
        v, f = merge(L); o = poly('lau', v, f, 'leaf'); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .003; o.parent = e; return e, c, g
    def frame(s, t, d):
        s.set(t)
        for g, (e, c, _) in s.A:
            u = ease((t - .15) / .95); hb = g.rig.matrix_world @ g.pb['head'].matrix @ g.rig.data.bones['head'].matrix_local.inverted() @ g.mw.inverted() if False else None; h0 = Vector(g.pt('head')); tp = Vector(g.pt('head', True)); ax = (tp - h0).normalized(); p = h0 + (tp - h0) * .66; e.location = p + UPv * .75 * (1 - u); q = Vector((0, 0, 1)).rotation_difference(ax * .5 + UPv * .5); e.rotation_mode = 'QUATERNION'; e.rotation_quaternion = q @ Euler((0, 0, math.radians(g.yaw + (720 if False else 0) + 160 * (1 - u)))).to_quaternion()
        c = kcam([(0, V(.75, -1.25, 1.75), V(0, 1.7, 1.62), 30), (1.3, V(.35, -1.1, 1.50), V(0, 1.7, 1.55), 30), (d, V(-.55, -1.75, 1.15), V(0, 2.1, 1.85), 27)], t, focus=(0, 1.5, 1.55), fstop=7, shake=.005); [f.frame(t, c) for f in s.br]
# ---------- the name comes by ship
class Dock(Shot):
    haze = None; expo = -.1
    def port(s):
        mats(); sky('spruit_sunrise_2k', sun_az=60, light=.9, view=.75, sat=1.2); sun(150, 22, 3.4, (1.0, .74, .46), 1.5); bx((0, 0, -.06), (12, 5.0, .12), 'planks'); [lat([(.13, -1.5), (.13, .42), (.15, .46), (.10, .52)], 'planks', 28, (x, 2.3, 0)) for x in (-2.6, 2.4)]
        m, n = look.new('seaw'); v = n('ShaderNodeNewGeometry').outputs['Position']; b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (.012, .060, .085, 1), 'Roughness': .12, 'Specular IOR Level': .5}); s.wv = n('ShaderNodeVectorMath', operation='ADD'); n.link(v, s.wv.inputs[0]); q = n('ShaderNodeBump', i={'Strength': .7, 'Distance': .35}); n.link(n.noise(s.wv.outputs[0], .55, 6, .6), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); kit.out(n, b.outputs[0], False); bx((0, 210, -1.3), (900, 415, .1), 'seaw')
        plain('hull', (.030, .034, .045), .5, (.10, .045, .03), .4, .3, .02, kind='obj'); plain('whitep', (.72, .70, .64), .5, (.55, .48, .40), .5, kind='obj'); plain('redp', (.50, .05, .03), .5, (.32, .04, .03), .6, kind='obj'); s.sh = link(D.objects.new('ship', None)); x = np.linspace(-1, 1, 50); L = []
        for z, k in ((-1.5, .80), (0, .92), (2.4, 1.0), (3.4, 1.03)): hw = 2.6 * np.clip(1 - np.abs(x) ** 4.0, 0, 1) ** .55 * k; L.append(np.concatenate([np.stack([x * 17 * (1 + .04 * z / 3), hw, np.full(50, z + .9 * np.clip(x, 0, 1) ** 3 * (z > 2))], -1), np.stack([x[::-1] * 17 * (1 + .04 * z / 3), -hw[::-1], np.full(50, z + .9 * np.clip(x[::-1], 0, 1) ** 3 * (z > 2))], -1)]))
        v = np.concatenate(L); f = [(j * 100 + i, j * 100 + (i + 1) % 100, (j + 1) * 100 + (i + 1) % 100, (j + 1) * 100 + i) for j in range(3) for i in range(100)] + [tuple(range(300, 400))]; O = [poly('hul', v, f, 'hull'), bx((-1, 0, 4.3), (20, 4.0, 1.9), 'whitep', .05), bx((-1, 0, 6.0), (15, 3.4, 1.7), 'whitep', .05), bx((5.0, 0, 7.6), (3.2, 3.6, 1.6), 'whitep', .05), poly('wl', *merge([tube(np.array([(xx, sg * 2.02, 4.4), (xx, sg * 2.06, 4.4)]), .24, 14)[:2] for xx in np.arange(-10, 8.4, 1.05) for sg in (1, -1)]), 'blackc')]
        for xx in (-5.0, -.6): O += [lat([(.95, 0), (.95, 3.1)], 'redp', 36, (xx, 0, 6.8)), lat([(.98, 0), (.98, .7)], 'blackc', 36, (xx, 0, 9.3))]
        for xx in (-14, 12): O.append(poly('mst', *tube(np.array([(xx, 0, 3), (xx, 0, 13)]), [.14, .06], 10)[:2], 'blackc'))
        [setattr(o, 'parent', s.sh) for o in O]; s.sh.location = (3, 44, -1.0); s.sh.rotation_euler = (0, 0, math.radians(158)); m, n = look.new('smk'); lw = n('ShaderNodeLayerWeight', i={'Blend': .5}); b = n('ShaderNodeBsdfDiffuse', i={'Color': (.34, .34, .37, 1)}); tr = n('ShaderNodeBsdfTransparent'); x_ = n('ShaderNodeMixShader'); n.link(n.m('MULTIPLY', n.ramp(lw.outputs['Facing'], .75, .15), n.m('MULTIPLY', n.ramp(n.noise(n('ShaderNodeTexCoord').outputs['Object'], 1.6, 5, .6), .30, .70), .75)), x_.inputs[0]); n.link(tr.outputs[0], x_.inputs[1]); n.link(b.outputs[0], x_.inputs[2]); kit.out(n, x_.outputs[0], False); s.sm = []
        for i in range(16): v, f = sphere(24, 16); r = 1 + .30 * fb3(v * 1.7 + i, 4); o = poly('smk', v * r[:, None], f, 'smk'); o.visible_shadow = False; s.sm.append(o)
        s.bg = link(D.objects.new('bag', None)); s.ld = link(D.objects.new('ld', None)); s.ld.parent = s.bg; s.ld.location = (0, .24, .30); W, Dp = .92, .48; P = [rnd(bx((0, 0, .02), (W, Dp, .03), 'leather'), .01), rnd(bx((0, -Dp / 2, .16), (W, .025, .28), 'leather'), .01), rnd(bx((0, Dp / 2, .16), (W, .025, .28), 'leather'), .01), rnd(bx((-W / 2, 0, .16), (.025, Dp, .28), 'leather'), .01), rnd(bx((W / 2, 0, .16), (.025, Dp, .28), 'leather'), .01)]
        for sx in (-1, 1):
            for sy in (-1, 1): P.append(rnd(bx((sx * W / 2, sy * Dp / 2, .16), (.07, .07, .30), 'gold'), .015))
        for x_ in (-.27, .27): P += [bx((x_, -Dp / 2 - .014, .16), (.05, .010, .29), 'blackc', .002), rnd(bx((x_, -Dp / 2 - .022, .24), (.07, .014, .05), 'gold'), .004)]
        hd = tube(np.array([(-.11, -Dp / 2 - .015, .14), (-.10, -Dp / 2 - .07, .15), (.10, -Dp / 2 - .07, .15), (.11, -Dp / 2 - .015, .14)]), .014, 10)[:2]; P.append(poly('hnd', *hd, 'blackc')); [setattr(o, 'parent', s.bg) for o in P]
        Q = [rnd(bx((0, -Dp / 2, .05), (W + .03, Dp + .03, .10), 'leather'), .02), bx((0, -Dp / 2, -.004), (W - .06, Dp - .06, .006), 'crimson')] + [bx((x_, -Dp / 2, .102), (.05, Dp + .05, .008), 'blackc', .002) for x_ in (-.27, .27)]; [setattr(o, 'parent', s.ld) for o in Q]; plain('paper', (.80, .72, .52), .8, (.66, .55, .36), 12)
        for i, (t_, x_, z_, r_) in enumerate((('גרמניה', 0, .062, -5), ('וינה', -.36, .22, 8), ('פראג', .37, .075, -9))): c = rnd(bx((0, 0, 0), (.21, .004, .085), 'paper'), .003); dd = decal(words([(t_, 200)], 640, 260), (0, -.0035, 0), .20, .081, (.35, .04, .03)); e = link(D.objects.new('lb', None)); c.parent = e; dd[0].parent = e; e.parent = s.bg; e.location = (x_, -Dp / 2 - .030, z_); e.rotation_euler = (0, math.radians(r_), 0)
        area((-1.6, -2.8, 2.2), (0, 0, .6), 1.4, 95, (1.0, .84, .64)); s.sg = link(D.objects.new('sg', None)); s.sg.parent = s.bg; bd = rnd(bx((0, 0, 0), (.98, .05, .30), 'ivory'), .02); s.nm = decal(words([('סילבסטר', 260)], 1024, 313), (0, -.0265, 0), .92, .281, (.50, .015, .010), glow=(1.0, .03, .01)); fr = poly('fr', *tube(np.array([(-.49, -.02, -.15), (.49, -.02, -.15), (.49, -.02, .15), (-.49, -.02, .15), (-.49, -.02, -.15)]), .012, 8)[:2], 'gold'); [setattr(o, 'parent', s.sg) for o in (bd, s.nm[0], fr)]
        for i, (x_, y_, w_, h_, z_, r_) in enumerate(((1.35, 1.0, .8, .5, .25, 14), (1.45, 1.05, .6, .34, .67, -8), (-1.5, 1.2, .7, .46, .23, -12), (-2.2, .9, .8, .56, .28, 9))): o = rnd(bx((0, 0, 0), (w_, .45, h_), 'planks' if i in (0, 3) else 'leather'), .02); o.location = (x_, y_, z_); o.rotation_euler = (0, 0, math.radians(r_))
    def sea_(s, t):
        s.wv.inputs[1].default_value = (.5 * t, .3 * t, .45 * t); s.sh.location.x = 3 - .9 * t; s.sh.location.z = -1.0 + .06 * math.sin(1.4 * t)
        for i, o in enumerate(s.sm): k = i / 16; u = (k + .10 * t) % 1; xx = (-5.0, -.6)[i % 2]; p = s.sh.matrix_world @ Vector((xx, 0, 10.2)); o.location = (p.x + 9 * u, p.y + 2 * u, p.z + 4.5 * u ** .8); o.scale = (.7 + 2.6 * u,) * 3
@shot
class g1(Dock):
    def build(s): s.port()
    def frame(s, t, d): s.set(t); s.sea_(t); u = 1 - sst(t, .30, .75); s.bg.location = (0, 0, .0 + 1.0 * u * u); s.bg.rotation_euler = (0, math.radians(5 * u), math.radians(-8)); s.ld.rotation_euler = (0, 0, 0); s.sg.scale = (.001,) * 3; kcam([(0, V(-1.3, -2.7, 1.55), V(.4, 3.0, 1.35), 27), (d, V(-.65, -2.1, 1.05), V(.10, .8, .75), 28)], t, focus=(0, 0, .5), fstop=8, shake=.005)
@shot
class g2(Dock):
    def build(s): s.port(); g = np.random.default_rng(3); [emit(f'sk{i}', c, 1.2) for i, c in enumerate(((1.0, .60, .08), (.9, .08, .05), (.10, .40, .95)))]; s.cf = [(g.normal() * .55, g.normal() * .28 - .10, g.uniform(1.8, 3.1), g.uniform(0, 6.3), i % 3) for i in range(110)]; s.co = [None] * 3
    def frame(s, t, d):
        s.set(t); s.sea_(t + 2.05); s.bg.rotation_euler = (0, 0, math.radians(-8 + 5 * sst(t, 0, 3))); s.ld.rotation_euler = (math.radians(-112 * back(sst(t, .25, .85))), 0, 0); u = back(sst(t, .50, 1.05)); s.sg.scale = (max(.001, u),) * 3; s.sg.location = (0, .02, .10 + .62 * u + .012 * math.sin(3 * t)); s.sg.rotation_euler = (math.radians(-6), 0, math.radians(3 * math.sin(2 * t))); s.nm[1].inputs['Emission Strength'].default_value = .10
        for k in range(3):
            if s.co[k]: D.objects.remove(s.co[k]); s.co[k] = None
            q = t - .52
            if q > 0: v, f = merge([(np.array([(-.012, 0, -.008), (.012, 0, -.008), (.012, 0, .008), (-.012, 0, .008)]) @ rot(math.degrees(a + 7 * q), math.degrees(a * 2 + 5 * q), 0).T + V(vx * q * 1.1, vy * q, max(.012, .3 + vz * q - 2.3 * q * q)), np.array([[0, 1, 2, 3]])) for vx, vy, vz, a, c in s.cf if c == k]); s.co[k] = poly('cf', v, f, f'sk{k}', False)
        kcam([(0, V(-.55, -1.95, 1.05), V(.0, .2, .62), 29), (1.2, V(-.25, -1.75, 1.12), V(0, .2, .74), 30), (d, V(.25, -1.55, 1.05), V(0, .2, .74), 31)], t, focus=(0, 0, .7), fstop=7, shake=.004)
if __name__ == '__main__':
    O, WD, SMP, job, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], (sys.argv[5] if len(sys.argv) > 5 else '').split() or [q[0] for q in SHOTS]; still = len(sys.argv) > 6 and bool(sys.argv[6]); os.makedirs(O, exist_ok=True); k, n = map(int, job.split('/')); Shot.WD, Shot.SMP = WD, SMP; lo, hi = map(int, os.environ.get('FRM', '0-99999').split('-')); st = int(os.environ.get('STEP', 1)); todo = []
    for nm in names:
        nm, *at = nm.split('@'); q = next(x for x in SHOTS if x[0] == nm); f0, f1 = round(q[1] * FPS), round(q[2] * FPS)
        if still: todo += [(nm, f0 + round((f1 - f0 - 1) * float(u)), f'{nm}_{u}.png') for u in (at or [q[3]])]
        else: todo += [(nm, f, f'f{f:04d}.png') for f in range(f0, f1) if f % st == 0 and lo <= f <= hi]
    todo = todo[k::n] if still else todo[k * len(todo) // n:(k + 1) * len(todo) // n]; cur = None; todo = [q for q in todo if not os.path.exists(f'{O}/{q[2]}')]
    for nm, f, fn in todo:
        t0 = time.time()
        if nm != cur: SH = REG[nm](); cur = nm; print(nm, 'built', f'{time.time() - t0:.1f}s', flush=True); t0 = time.time()
        q = next(x for x in SHOTS if x[0] == nm); look.S.render.use_motion_blur = False; SH.frame(f / FPS - q[1], q[2] - q[1]); bpy.context.view_layer.update(); render(f'{O}/{fn}'); print(nm, f, f'{time.time() - t0:.1f}s', flush=True)
