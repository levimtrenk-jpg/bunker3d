# small scene kit for the missile film: plain bpy, everything from code
import bpy, math, os, sys, time, numpy as np
from mathutils import Vector, Matrix
D_ = os.path.dirname(os.path.abspath(__file__)); R_ = os.path.dirname(D_)
C, D = bpy.context, bpy.data
for o in list(D.objects): D.objects.remove(o)
S = C.scene; M = {}; V = lambda *a: np.array(a, float)
def ss(u, a=0., b=1.): u = min(1., max(0., (u - a) / (b - a))); return u * u * (3 - 2 * u)
def outc(u): u = min(1., max(0., u)); return 1 - (1 - u) ** 3
def inc(u): u = min(1., max(0., u)); return u ** 3
def lerp(a, b, u): return np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * u
class NT:
    def __init__(s, nt): s.nt = nt
    def __call__(s, t, i={}, **k):
        n = s.nt.nodes.new('ShaderNode' + t)
        for a, b in k.items(): setattr(n, a, b)
        for a, b in i.items(): s.put(n.inputs[a], b)
        return n
    def put(s, sock, b):
        if isinstance(b, bpy.types.NodeSocket): s.nt.links.new(b, sock)
        elif isinstance(b, tuple) and len(b) == 3 and sock.type == 'RGBA': sock.default_value = (*b, 1)
        else: sock.default_value = b
    def m(s, op, a, b=0., c=0., clamp=False): n = s('Math', operation=op, use_clamp=clamp); s.put(n.inputs[0], a); s.put(n.inputs[1], b); s.put(n.inputs[2], c); return n.outputs[0]
    def noise(s, v, sc=3., det=5., r=.6): return s('TexNoise', {'Vector': v, 'Scale': sc, 'Detail': det, 'Roughness': r}).outputs[0]
    def mix(s, f, a, b): n = s('Mix', data_type='RGBA'); s.put(n.inputs[0], f); s.put(n.inputs[6], a); s.put(n.inputs[7], b); return n.outputs[2]
    def step(s, x, a, b): n = s('MapRange', interpolation_type='SMOOTHSTEP'); s.put(n.inputs[0], x); s.put(n.inputs[1], a); s.put(n.inputs[2], b); return n.outputs[0]
def new(name):
    m = D.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); M[name] = m; return NT(m.node_tree)
def out(n, x): n.nt.links.new(x, n('OutputMaterial').inputs[0])
PH = {}
def mat(name, c, rough=.62, metal=0., c2=None, sc=2., bump=.25, dist=.01, dirt=.5, emi=None, es=0., spec=.3):
    """painted / worn surface: colour drift, grime, roughness drift, relief"""
    n = new(name); t = n('TexCoord').outputs['Object']; a = n.noise(t, sc, 6, .65); b = n.noise(t, sc * 9, 5, .7); c2 = c2 or tuple(q * .55 for q in c)
    k = n.step(a, .35, .72); col = n.mix(n.m('MULTIPLY', k, dirt), c, c2); col = n.mix(n.m('MULTIPLY', n.step(b, .58, .75), .35 * dirt), col, tuple(q * .3 for q in c))
    r = n.m('ADD', rough - .1, n.m('MULTIPLY', b, .22)); bp = n('Bump', {'Strength': bump, 'Distance': dist, 'Height': n.m('ADD', b, n.m('MULTIPLY', a, .5))}).outputs[0]
    if name in PH and has(PH[name]['name'] + '_diff.jpg') and has(PH[name]['name'] + '_rough.jpg'): col, r, hh = photo(n, t, PH[name]); bp = n('Bump', {'Strength': PH[name]['bump'], 'Distance': PH[name]['dist'], 'Height': hh}).outputs[0]
    p = n('BsdfPrincipled', {'Base Color': col, 'Roughness': r, 'Metallic': metal, 'Normal': bp, 'Specular IOR Level': spec}); 
    if emi: p.inputs['Emission Color'].default_value = (*emi, 1); p.inputs['Emission Strength'].default_value = es
    out(n, p.outputs[0]); return M[name]
def emit(name, c, k=5.): n = new(name); e = n('Emission', {'Color': c, 'Strength': k}); e.name = 'E'; out(n, e.outputs[0]); return M[name]
def setk(name, k): M[name].node_tree.nodes['E'].inputs[1].default_value = float(k)
def glowtail(name, c0, c1, k=12.):
    """fire trail: uv.x 0 = head (hot), 1 = tail (gone)"""
    n = new(name); u = n('SeparateXYZ', {0: n('UVMap').outputs[0]}).outputs[0]; f = n.m('POWER', n.m('SUBTRACT', 1., u), 2.2); lw = n.m('SUBTRACT', 1., n('LayerWeight', {'Blend': .5}).outputs['Facing']); a = n.m('MULTIPLY', f, n.m('POWER', lw, 1.4)); e = n('Emission', {'Color': n.mix(n.m('POWER', u, .55), c0, c1), 'Strength': n.m('MULTIPLY', f, k)}); x = n('MixShader', {0: a}); n.put(x.inputs[1], n('BsdfTransparent').outputs[0]); n.put(x.inputs[2], e.outputs[0]); out(n, x.outputs[0]); return M[name]
def smokemat(name, c=(.62, .60, .58), glow=None, k=0., soft=2.2, sc=1.6):
    """billowy smoke: soft edges, lit relief, optional fire inside"""
    n = new(name); t = n('TexCoord').outputs['Object']; a = n.noise(t, sc, 8, .68); bp = n('Bump', {'Strength': .45, 'Distance': .25, 'Height': a}).outputs[0]; p = n('BsdfPrincipled', {'Base Color': n.mix(n.step(a, .3, .7), tuple(q * .6 for q in c), c), 'Roughness': 1., 'Specular IOR Level': 0., 'Normal': bp})
    if glow: n.put(p.inputs['Emission Color'], n.mix(n.step(a, .42, .66), glow, tuple(min(1, q * .5 + o) for q, o in zip(glow, (.5, .32, .12))))); e = n.m('MULTIPLY', n.step(a, .44, .60), k); q = e.node; q.name = 'G'; n.put(p.inputs['Emission Strength'], e)
    f = n.m('POWER', n.step(n.m('ADD', n('LayerWeight', {'Blend': .5}).outputs['Facing'], n.m('MULTIPLY', n.m('SUBTRACT', a, .5), .5)), .05, .85), soft * .42); op = n('Value'); op.name = 'O'; op.outputs[0].default_value = 1.; x = n('MixShader', {0: n.m('MULTIPLY', n.m('SUBTRACT', 1., f), op.outputs[0], clamp=True)}); n.put(x.inputs[1], n('BsdfTransparent').outputs[0]); n.put(x.inputs[2], p.outputs[0]); out(n, x.outputs[0]); return M[name]
def sets(name, glow=None, op=None):
    nn = M[name].node_tree.nodes
    if glow is not None: nn['G'].inputs[1].default_value = float(glow)
    if op is not None: nn['O'].outputs[0].default_value = float(op)
# ---- geometry: parts are (verts, faces[, uv])
def box(c, s, R=None):
    x = np.array([(a, b, d) for a in (-.5, .5) for b in (-.5, .5) for d in (-.5, .5)]) * np.asarray(s, float)
    if R is not None: x = x @ np.asarray(R).T
    return x + np.asarray(c, float), [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
def frame_of(d):
    d = np.asarray(d, float); d = d / (np.linalg.norm(d) + 1e-9); h = V(0, 0, 1) if abs(d[2]) < .95 else V(0, 1, 0); u = np.cross(d, h); u /= np.linalg.norm(u); return u, np.cross(u, d), d
def tube(P, r, n=14, caps=True):
    P = np.asarray(P, float); r = np.broadcast_to(np.asarray(r, float), (len(P),)); a = np.linspace(0, 2 * np.pi, n, endpoint=False); T = np.gradient(P, axis=0); v = []; u = None
    for p, q, t in zip(P, r, T):
        if u is None: u, w, d = frame_of(t)
        else: d = t / (np.linalg.norm(t) + 1e-9); u = u - d * (u @ d); u /= np.linalg.norm(u) + 1e-9; w = np.cross(d, u)
        v.append(p + q * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w))
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)]
    if caps: f += [tuple(range(n))[::-1], tuple((len(P) - 1) * n + j for j in range(n))]
    return np.concatenate(v), f
def cyl(a, b, r0, r1=None, n=20): return tube([a, b], [r0, r0 if r1 is None else r1], n)
def lathe(prof, n=40, ax='y'):
    """[(radius, along)...] around an axis"""
    P = np.array(prof, float); a = np.linspace(0, 2 * np.pi, n, endpoint=False); ca, sa = np.cos(a), np.sin(a); r, h = P[:, :1], np.repeat(P[:, 1:], n, 1); q = (r * ca, r * sa); v = np.stack({'z': (q[0], q[1], h), 'y': (q[0], h, q[1]), 'x': (h, q[0], q[1])}[ax], -1).reshape(-1, 3)
    return v, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)]
def ball(n=24, m=16):
    th, ph = np.meshgrid(np.linspace(0, np.pi, m), np.linspace(0, 2 * np.pi, n, endpoint=False), indexing='ij'); v = np.stack([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)], -1).reshape(-1, 3); return v, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]
def at(p, c=(0, 0, 0), s=1., R=None): v = p[0] * np.asarray(s, float); v = v @ np.asarray(R).T if R is not None else v; return v + np.asarray(c, float), p[1]
def merge(L):
    v, f, k = [], [], 0
    for p in L: v.append(p[0]); f += [tuple(i + k for i in q) for q in p[1]]; k += len(p[0])
    return np.concatenate(v), f
def obj(L, m, smooth=False, bev=0., parent=None, name='o', uv=None):
    v, f = merge(L) if isinstance(L, list) else L; me = D.meshes.new(name); me.from_pydata([tuple(q) for q in v], [], f); me.materials.append(M[m] if isinstance(m, str) else m)
    if uv is not None: l = me.uv_layers.new(name='UVMap'); idx = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', idx); l.data.foreach_set('uv', np.asarray(uv)[idx].astype(np.float32).ravel())
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = D.objects.new(name, me); C.collection.objects.link(o)
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 2; b.limit_method = 'ANGLE'
    if parent: o.parent = parent
    return o
def empty(loc=(0, 0, 0), parent=None): e = D.objects.new('e', None); C.collection.objects.link(e); e.location = loc; e.parent = parent; return e
def inst(o, loc, rot=(0, 0, 0), sc=1., parent=None): q = D.objects.new(o.name, o.data); C.collection.objects.link(q); q.location = loc; q.rotation_euler = rot; q.scale = (sc,) * 3 if np.isscalar(sc) else sc; q.parent = parent; [q.modifiers.new('b', 'BEVEL') and (setattr(q.modifiers[-1], 'width', m.width), setattr(q.modifiers[-1], 'segments', 2), setattr(q.modifiers[-1], 'limit_method', 'ANGLE')) for m in o.modifiers if m.type == 'BEVEL']; return q
def trail(P, r0, r1, m, n=14):
    """ribbon tube with uv.x along: 0 at the first point"""
    P = np.asarray(P, float); k = len(P); v, f = tube(P, np.linspace(r0, r1, k), n, False); uv = np.stack([np.repeat(np.linspace(0, 1, k), n), np.tile(np.linspace(0, 1, n), k)], -1); return obj((v, f), m, True, uv=uv, name='trail')
_N = np.random.default_rng(5); _DIR = _N.normal(size=(24, 3)); _PH = _N.uniform(0, 6.3, 24)
def bumpy(v, seed=0, k=.28, fr=2.2):
    z = 0; 
    for i in range(18): q = fr * (1 + .35 * (i // 3) * 1.6); z = z + np.sin(v @ _DIR[(i + seed) % 24] * q + _PH[(i * 3 + seed) % 24]) / (1 + .7 * (i // 3))
    return v * (1 + k * z / 3.)[:, None]
_B = {}
def puffs(items, m, hi=False):
    """[(centre, radius, seed)] one mesh of billows"""
    L = []
    for c, r, sd in items:
        key = (sd % 12, hi)
        if key not in _B: b = ball(48, 32) if hi else ball(26, 18); _B[key] = (bumpy(b[0], sd % 12), b[1])
        b = _B[key]; L.append((b[0] * np.asarray(r, float) + np.asarray(c, float), b[1]))
    return obj(L, m, True, name='puff') if L else None
def stand(e, spin=0., tilt=0.): e.rotation_euler = (Matrix.Rotation(tilt, 3, 'Y') @ Matrix.Rotation(math.pi / 2, 3, 'X') @ Matrix.Rotation(spin, 3, 'Y')).to_euler()
BB = []; PY = D_ + '/pyro/'; AS = D_ + '/assets/'
def has(f): return os.path.exists(AS + f)
def card(c, w, h, img, fimg, fire=6., tint=(1, 1, 1), op=1., axis=None, flip=False, crop=(0, 1)):
    """a picture of simulated smoke and fire; axis = direction it is stretched along (None: upright)"""
    m = D.materials.new('pyc'); m.use_nodes = True; m.node_tree.nodes.clear(); n = NT(m.node_tree); uv = n('UVMap').outputs[0]; a = n('TexImage', {'Vector': uv}); a.image = D.images.load(img, check_existing=True); a.extension = 'CLIP'; col = n('VectorMath', operation='MULTIPLY'); n.put(col.inputs[0], a.outputs[0]); col.inputs[1].default_value = tint; e = n('Emission', {'Color': col.outputs[0], 'Strength': 1.})
    al = n.m('MULTIPLY', a.outputs[1], op); x = n('MixShader', {0: al}); n.put(x.inputs[1], n('BsdfTransparent').outputs[0]); n.put(x.inputs[2], e.outputs[0]); z = x
    if fimg: b = n('TexImage', {'Vector': uv}); b.image = D.images.load(fimg, check_existing=True); b.extension = 'CLIP'; e2 = n('Emission', {'Color': b.outputs[0], 'Strength': fire}); z = n('AddShader'); n.put(z.inputs[0], x.outputs[0]); n.put(z.inputs[1], e2.outputs[0])
    out(n, z.outputs[0]); m.cycles.emission_sampling = 'NONE' if hasattr(m.cycles, 'emission_sampling') else m.cycles.emission_sampling; q = np.array([(0, crop[0]), (1, crop[0]), (1, crop[1]), (0, crop[1])], float)
    if flip: q[:, 0] = 1 - q[:, 0]
    o = obj((np.array([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], float), [(0, 1, 2, 3)]), m, uv=q, name='card'); o.location = Vector(c); o.visible_shadow = False; BB.append((o.name, axis)); return o
def face():
    C.view_layer.update(); cl = np.array(_cam.location); up = np.array(_cam.rotation_euler.to_matrix() @ Vector((0, 1, 0)))
    for nm, ax in BB:
        if nm not in D.objects: continue
        o = D.objects[nm]; z = cl - np.array(o.location); z /= np.linalg.norm(z); y = np.array(ax, float) if ax is not None else V(0, 0, 1); y /= np.linalg.norm(y); x = np.cross(y, z); x /= np.linalg.norm(x) + 1e-9; z = np.cross(x, y); o.rotation_euler = Matrix([list(x), list(y), list(z)]).transposed().to_euler()
def texs(name, sc=1., tint=(1, 1, 1), rough=.0, gray=0., bump=.5, dist=.02, mix=1.):
    """photographed surface wrapped from all sides"""
    return dict(name=name, sc=sc, tint=tint, rough=rough, gray=gray, bump=bump, dist=dist, mix=mix)
def photo(n, t, q):
    im = lambda s, cs: (lambda x: (setattr(x, 'image', D.images.load(AS + q['name'] + s + '.jpg', check_existing=True)), setattr(x.image.colorspace_settings, 'name', cs), setattr(x, 'projection', 'BOX'), setattr(x, 'projection_blend', .3), x)[-1])(n('TexImage', {'Vector': n('Mapping', {'Vector': t, 'Scale': (q['sc'],) * 3}).outputs[0]})); c = im('_diff', 'sRGB').outputs[0]; r = im('_rough', 'Non-Color').outputs[0]
    if q['gray']: bw = n('RGBToBW', {0: c}).outputs[0]; c = n.mix(q['gray'], c, n('CombineXYZ', {0: bw, 1: bw, 2: bw}).outputs[0])
    v = n('VectorMath', operation='MULTIPLY'); n.put(v.inputs[0], c); v.inputs[1].default_value = q['tint']; return v.outputs[0], n.m('ADD', r, q['rough'], clamp=True), n('RGBToBW', {0: c}).outputs[0]
# ---- light, camera, sky
def area(loc, tgt, size, w, c=(1, .9, .8)):
    l = D.lights.new('a', 'AREA'); l.size = size; l.energy = w * .36; l.color = c; o = D.objects.new('a', l); C.collection.objects.link(o); o.visible_camera = False; aim(o, loc, tgt); return o
def sun(d, w, c=(1, .95, .88), ang=.6): l = D.lights.new('s', 'SUN'); l.energy = w; l.color = c; l.angle = math.radians(ang); o = D.objects.new('s', l); C.collection.objects.link(o); o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); return o
def point(loc, r, w, c): l = D.lights.new('p', 'POINT'); l.shadow_soft_size = r; l.energy = w; l.color = c; o = D.objects.new('p', l); C.collection.objects.link(o); o.location = loc; o.visible_camera = False; return o
def aim(o, loc, tgt, roll=0.): o.location = Vector(loc); q = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_matrix(); o.rotation_euler = (q @ Matrix.Rotation(math.radians(roll), 3, 'Z')).to_euler()
_cam = D.objects.new('cam', D.cameras.new('cam')); C.collection.objects.link(_cam); S.camera = _cam; _cam.data.clip_end = 60000; _cam.data.clip_start = .03
def cam(loc, tgt, lens=35, roll=0., shake=0., t=0., fs=0., focus=None):
    j = shake * V(math.sin(37 * t) + .6 * math.sin(61 * t + 1), math.sin(43 * t + 2) + .5 * math.sin(71 * t), math.sin(53 * t + 4) + .6 * math.sin(29 * t)); aim(_cam, np.asarray(loc, float) + j, np.asarray(tgt, float) + .6 * j, roll + 12 * shake / (shake + 1) * math.sin(31 * t)); c = _cam.data; c.lens = lens; c.dof.use_dof = fs > 0
    if fs: c.dof.aperture_fstop = fs; c.dof.focus_distance = focus or float(np.linalg.norm(np.asarray(loc, float) - np.asarray(tgt, float)))
def path(K, t):
    """[(time, loc, tgt, lens, roll)] smooth camera path"""
    i = max(0, min(len(K) - 2, sum(t >= k[0] for k in K) - 1)); a, b = K[i], K[i + 1]; u = ss(t, a[0], b[0]) if len(K) > 2 else outc((t - a[0]) / (b[0] - a[0])) * .75 + .25 * min(1, (t - a[0]) / (b[0] - a[0])); return [lerp(a[q], b[q], u) if q < 3 else a[q] + (b[q] - a[q]) * u for q in range(1, 5)]
def sky(stars=1., hor=(.16, .09, .10), low=(.035, .05, .11), top=(.004, .008, .028), k=1.):
    w = D.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); n = NT(w.node_tree); d = n('TexCoord').outputs['Generated']; z = n('SeparateXYZ', {0: d}).outputs[2]; r = n.mix(n.step(z, -.05, .22), hor, low); r = n.mix(n.step(z, .1, .8), r, top); b = n('Background', {'Color': r, 'Strength': k}); vo = n('TexVoronoi', {'Vector': d, 'Scale': 130.}); rn = n('SeparateXYZ', {0: vo.outputs['Color']}).outputs[0]; s = n.m('MULTIPLY', n.m('MULTIPLY', n.m('SUBTRACT', 1., n.step(vo.outputs['Distance'], .02, .085)), n.step(rn, .55, 1.)), n.step(z, -.3 if hor == top else .02, .3)); e = n('Background', {'Color': (.85, .92, 1.), 'Strength': n.m('MULTIPLY', s, 2.6 * stars)}); a = n('AddShader'); n.put(a.inputs[0], b.outputs[0]); n.put(a.inputs[1], e.outputs[0]); n.nt.links.new(a.outputs[0], n('OutputWorld').inputs[0])
BASE = .28; REG = {}; 

def shot(c): REG[c.__name__] = c; return c
class Set:
    expo = 0.; glow = .55
    def __init__(s): s.L = []; s.build()
    def dyn(s, o): s.L.append(o); return o
    def clr(s):
        BB.clear()
        for o in s.L:
            if o: me = o.data; D.objects.remove(o); me.users == 0 and isinstance(me, bpy.types.Mesh) and D.meshes.remove(me)
        s.L = []
def bloom(f, k):
    from PIL import Image; from scipy.ndimage import gaussian_filter as G
    a = np.asarray(Image.open(f).convert('RGB'), np.float32) / 255; w = a.shape[1]; l = a.max(-1); h = a * np.clip((l - .80) / .20, 0, 1)[..., None]; b = sum(q * np.stack([G(h[..., c], w * s) for c in range(3)], -1) for s, q in ((.006, .9), (.02, .9), (.06, .9))); a = 1 - (1 - a) * (1 - np.clip(b * k, 0, 1)); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(f)
def main(SHOTS, FPS=30):
    O, WD, SMP, job = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; names = (sys.argv[5] if len(sys.argv) > 5 else '').split() or [q[0] for q in SHOTS]; still = len(sys.argv) > 6 and bool(sys.argv[6]); os.makedirs(O, exist_ok=True); k, n = map(int, job.split('/')); lo, hi = map(int, os.environ.get('FRM', '0-99999').split('-')); st = int(os.environ.get('STEP', 1)); todo = []
    for nm in names:
        nm, *at_ = nm.split('@'); q = next(x for x in SHOTS if x[0] == nm); f0, f1 = round(q[1] * FPS), round(q[2] * FPS)
        if still: todo += [(nm, f0 + round((f1 - f0 - 1) * float(u)), f'{nm}_{u}.png') for u in (at_ or ['.55'])]
        else: todo += [(nm, f, f'f{f:04d}.png') for f in range(f0, f1) if f % st == 0 and lo <= f <= hi]
    todo = todo[k::n] if still else todo[k * len(todo) // n:(k + 1) * len(todo) // n]; todo = [q for q in todo if not os.path.exists(f'{O}/{q[2]}')]; cur = None
    r = S.render; r.engine = 'CYCLES'; r.resolution_x = WD; r.resolution_y = WD * 16 // 9; cy = S.cycles; cy.device = 'CPU'; cy.samples = SMP; cy.use_adaptive_sampling = True; cy.adaptive_threshold = float(os.environ.get('THR', '.06')); cy.use_denoising = True; cy.max_bounces = 5; cy.transparent_max_bounces = 24; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 4; r.use_persistent_data = False; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; r.image_settings.file_format = 'PNG'
    for nm, f, fn in todo:
        t0 = time.time()
        if nm != cur:
            for o in list(D.objects):
                if o != _cam: D.objects.remove(o)
            for me in list(D.meshes): D.meshes.remove(me)
            M.clear(); [D.materials.remove(m) for m in list(D.materials)]; SH = REG[nm](); cur = nm; print(nm, 'built', f'{time.time() - t0:.1f}s', flush=True); t0 = time.time()
        q = next(x for x in SHOTS if x[0] == nm); S.view_settings.exposure = SH.expo + BASE; SH.clr(); SH.frame(f / FPS - q[1], q[2] - q[1]); face(); C.view_layer.update(); r.filepath = f'{O}/{fn}'; bpy.ops.render.render(write_still=True); bloom(f'{O}/{fn}', SH.glow); print(nm, f, f'{time.time() - t0:.1f}s', flush=True)

PH.update(tan=texs('green_metal_rust', .30, (1.30, 1.02, .70), .05, .75, .35, .01), tand=texs('green_metal_rust', .4, (.72, .55, .36), .05, .8, .4, .01), soil=texs('coast_sand_rocks_02', .16, (.62, .55, .46), 0, 0, 1., .12), conc=texs('concrete_wall_008', .35, (.8, .78, .74), 0, 0, .6, .02), road=texs('asphalt_02', .12, (.55, .55, .6), -.25, 0, .5, .02), wallp=texs('beige_wall_001', .45, (.86, .80, .72), 0, 0, .5, .01), step=texs('concrete_floor_worn_001', .5, (.9, .88, .84), 0, 0, .6, .01), floor_=texs('concrete_floor_worn_001', .4, (.9, .8, .68), -.1, 0, .4, .01), olive=texs('metal_plate', .35, (.20, .23, .15), .15, 1., .25, .006), door_=texs('white_plaster_02', .8, (.62, .63, .60), -.25, .4, .15, .003), white=texs('white_plaster_02', .9, (.92, .92, .90), -.3, .5, .12, .003))
def sky_photo(h, k_=1., rot=0., stars=True):
    w = D.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); n = NT(w.node_tree); e = n('TexEnvironment', {'Vector': n('Mapping', {'Vector': n('TexCoord').outputs['Generated'], 'Rotation': (0, 0, rot)}).outputs[0]}); e.image = D.images.load(AS + h, check_existing=True); ht = n('VectorMath', operation='MULTIPLY'); n.put(ht.inputs[0], e.outputs[0]); ht.inputs[1].default_value = (.80, .88, 1.15); b = n('Background', {'Color': ht.outputs[0], 'Strength': k_}); n.nt.links.new(b.outputs[0], n('OutputWorld').inputs[0])
