# "how does an eraser work, and why not on pen". table shots in cm; the paper macro is its own world
#   python3 scenes.py OUT WIDTH SAMPLES JOB/NJOBS "shots" [still]
import sys, os, math; D2 = os.path.dirname(os.path.abspath(__file__)); R2 = os.path.dirname(D2); sys.path[:0] = [D2, R2 + '/shoptag']
from times import S as TIMES, rel
import macro as MC; from macro import *
from mathutils.bvhtree import BVHTree
import parts as PT
MC.TIMES = TIMES; REG = MC.REG; REG.clear(); shot = MC.shot
FONT = D2 + '/hand.ttf'; heb = lambda s: s[::-1]
RNG = np.random.default_rng
def pbsdf(name, col, rough=.5, metal=0.0, spec=.3, var=.25, sc=6.0, bump=.4, dist=.02, sheen=0.0, trans=0.0):
    m, n = look.new(name); v = n('ShaderNodeNewGeometry').outputs['Position']
    nz = n.noise(v, sc, 4, .6); c = n.mix(n.m('MULTIPLY', n.ramp(nz, .35, .65), var * 2), col, tuple(x * .6 for x in col))
    b = n('ShaderNodeBsdfPrincipled', i={'Roughness': rough, 'Metallic': metal, 'Specular IOR Level': spec, 'Sheen Weight': sheen, 'Transmission Weight': trans}); n.link(c, b.inputs['Base Color'])
    bp = n('ShaderNodeBump', i={'Strength': bump, 'Distance': dist}); n.link(n.noise(v, sc * 9, 4, .65), bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); out(n, b.outputs[0]); return m
def mats():
    look.rubber('pink', (.66, .17, .20), (.80, .36, .38)); look.rubber('blue', (.015, .07, .34), (.08, .18, .55))
    look.plastic('yellow', (.80, .50, .012), (.55, .32, .006), (.92, .66, .10), .40, 90, .8); look.plastic('penb', (.012, .030, .16), (.008, .02, .10), (.06, .10, .32), .34, 70, .6)
    look.plastic('white', (.66, .66, .64), (.50, .50, .49), (.82, .82, .80), .55, 80, 1.0)
    pbsdf('graph', (.028, .028, .032), .40, .65, .5, .3, 9, .8, .03); pbsdf('woodp', (.55, .33, .16), .7, 0, .25, .35, 3, .6, .03); pbsdf('ferr', (.55, .55, .56), .34, 1.0, .5, .2, 8, .4, .01)
    pbsdf('crumb', (.62, .24, .27), .85, 0, .2, .65, 14, 1.0, .03); pbsdf('lead', (.06, .06, .068), .5, .4, .4, .5, 30, .7, .01)
    pbsdf('frost', (.60, .68, .76), .75, 0, .35, .25, 1.6, 1.0, .12); pbsdf('wall', (.62, .66, .70), .45, 0, .4, .08, .5, .3, .05); pbsdf('wire', (.45, .46, .48), .38, 1.0, .5, .15, 4, .2, .01)
    m, n = look.new('ice'); b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (.82, .92, 1.0), 'Roughness': .16, 'Transmission Weight': .92, 'IOR': 1.31}); v = n('ShaderNodeNewGeometry').outputs['Position']; bp = n('ShaderNodeBump', i={'Strength': .8, 'Distance': .15}); n.link(n.noise(v, 2.5, 4, .6), bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); out(n, b.outputs[0])
    m, n = look.new('drop'); b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (.02, .05, .50), 'Roughness': .04, 'Transmission Weight': .55, 'IOR': 1.36, 'Coat Weight': .5}); out(n, b.outputs[0])
# ---------------- shapes ----------------
def noisy(v, a, sc, seed=0):
    g = RNG(seed); d = np.zeros_like(v)
    for i in range(3):
        for o in range(4):
            k = g.normal(size=3); k = k / np.linalg.norm(k) * sc * (1.7 ** o); d[:, i] += np.sin(v @ k + g.random() * 6.3) / (1.6 ** o)
    return v + a * d / 2.2
def rbox(c, s, n=26, r=.18, amp=0.0, sc=3.0, seed=0, shear=0.0):
    """rounded, slightly worn box as a fine quad grid. shear slants the two end faces"""
    V_, F = [], []; h = np.array(s, float) / 2
    for ax in range(3):
        for sg in (-1, 1):
            a, b = [i for i in range(3) if i != ax]; u = np.linspace(-1, 1, n + 1); U, W_ = np.meshgrid(u, u); p = np.zeros((n + 1, n + 1, 3)); p[..., ax] = sg * h[ax]; p[..., a] = U * h[a]; p[..., b] = W_ * h[b]
            base = len(V_); V_ += list(p.reshape(-1, 3)); I = base + np.arange((n + 1) ** 2).reshape(n + 1, n + 1); q = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)
            flip = (sg < 0) ^ (ax == 1); F += (q[:, ::-1] if flip else q).tolist()
    v = np.array(V_); core = np.clip(v, -(h - r), h - r); d = v - core; L = np.linalg.norm(d, axis=1)[:, None]; v = core + d / np.maximum(L, 1e-9) * np.minimum(L, r) if r else v
    if amp: v = noisy(v, amp, sc, seed)
    v[:, 0] += shear * v[:, 2]
    return v + np.array(c, float), F
def weld(o):
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts[:], dist=2e-3); bmesh.ops.recalc_face_normals(b, faces=b.faces[:]); b.to_mesh(o.data); b.free(); o.data.polygons.foreach_set('use_smooth', np.ones(len(o.data.polygons), bool)); o.data.update(); return o
def eraser(two=True):
    """the school eraser, 5.2 x 1.8 x 1.2, slanted ends; pink with a blue end. local: bottom at z=0, long axis x, blue at +x"""
    O = []
    if two:
        for cx, w, m, seed in ((-.85, 3.3, 'pink', 1), (1.72, 1.82, 'blue', 2)):
            v, f = rbox((cx, 0, .6), (w, 1.8, 1.2), 30, .17, .018, 5, seed, 0); v[:, 0] += .55 * (v[:, 2] - .6); O.append(weld(mesh('er', v, f, m, rest=v)))
    else:
        v, f = rbox((0, 0, .6), (5.2, 1.8, 1.2), 34, .2, .02, 5, 3, 0); v[:, 0] += .55 * (v[:, 2] - .6); O.append(weld(mesh('er', v, f, 'pink', rest=v)))
    return empty('eraser', O)
def ribbon_path(name, pts, w, mat, z=.012, wav=1.0):
    p = np.asarray(pts, float); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; nrm = np.c_[-t[:, 1], t[:, 0]]; wv = w * (1 + wav * (.18 * np.sin(np.arange(len(p)) * .9) + .1 * np.sin(np.arange(len(p)) * 2.3)))
    wv[:4] *= np.linspace(.25, 1, 4)[:len(wv[:4])]; a = np.c_[p + nrm * wv[:, None] / 2, np.full(len(p), z)]; b = np.c_[p - nrm * wv[:, None] / 2, np.full(len(p), z)]; v = np.vstack([a, b]); n = len(p); f = [(i, n + i, n + i + 1, i + 1) for i in range(n - 1)]
    o = mesh(name, v, f, mat, smooth=False, rest=v); o.visible_shadow = False; return o
def scribble(x0, x1, y, n=240, amp=.42, seed=2):
    """a loopy hand-written-looking pen line"""
    u = np.linspace(0, 1, n); g = RNG(seed); x = x0 + (x1 - x0) * u + .30 * np.sin(u * 46) * np.sin(u * math.pi); yy = y + amp * np.cos(u * 46 + .6) * (.55 + .45 * np.sin(u * 17 + g.random() * 6)) * np.sin(u * math.pi) ** .3; return np.c_[x, yy]
def sheet(w=17.0, d=24.0, c=(0, 1.0), rz=-6, hole=None, seed=0, z=.06):
    """a squared notebook page lying on the table, a little curled at one corner. rest = page coordinates"""
    nx, ny = int(w * 9), int(d * 9); xs = np.linspace(-w / 2, w / 2, nx); ys = np.linspace(-d / 2, d / 2, ny); X, Y = np.meshgrid(xs, ys)
    Z = z + .9 * np.clip((X / w + Y / d - .55) * 2.2, 0, 1) ** 2 + .015 * np.sin(X * .9 + 1) * np.sin(Y * .7); v = np.stack([X, Y, Z], -1).reshape(-1, 3); I = np.arange(nx * ny).reshape(ny, nx); f = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)
    if hole:
        hx, hy, hr = hole; cv = v[f].mean(1); a = np.arctan2(cv[:, 1] - hy, cv[:, 0] - hx); r = hr * (1 + .28 * np.sin(3 * a + 1) + .18 * np.sin(7 * a) + .10 * np.sin(13 * a + 2)); f = f[np.hypot((cv[:, 0] - hx) / 1.35, cv[:, 1] - hy) > r]
    vr = v
    if hole:
        dx_, dy_ = (v[:, 0] - hx) / 1.35, v[:, 1] - hy; a_ = np.arctan2(dy_, dx_); rb = hr * (1 + .28 * np.sin(3 * a_ + 1) + .18 * np.sin(7 * a_) + .10 * np.sin(13 * a_ + 2)); near = np.clip(1 - (np.hypot(dx_, dy_) - rb) / .75, 0, 1); vr = v.copy(); vr[:, 2] += near ** 2 * (.20 + .34 * np.clip(np.sin(2 * a_ + .7), 0, 1))
    o = mesh('page', vr, f.tolist(), 'paper', rest=v); o.location = (c[0], c[1], 0); o.rotation_euler.z = math.radians(rz); return o
def on_page(o, c=(0, 1.0), rz=-6): o.location = (c[0], c[1], 0); o.rotation_euler.z = math.radians(rz); return o
def pencil(L=13.0):
    """tip at the origin, body up +z"""
    O = [PT.lathe('gt', [(0, 0), (.02, 0), (.10, .34), (0, .34)], 'graph', 24), PT.lathe('wd', [(0, .34), (.10, .34), (.40, 1.55), (0, 1.55)], 'woodp', 6), PT.lathe('bd', [(0, 1.55), (.40, 1.55), (.40, L), (0, L)], 'yellow', 6),
         PT.lathe('fr', [(0, L), (.43, L), (.43, L + .15), (.40, L + .2), (.43, L + .28), (.40, L + .36), (.43, L + .5), (.43, L + .8), (0, L + .8)], 'ferr', 40), PT.lathe('rb', [(0, L + .8), (.40, L + .8), (.38, L + 1.6), (.22, L + 1.75), (0, L + 1.75)], 'pink', 40)]
    for o in O[1:3]:
        for p in o.data.polygons: p.use_smooth = False
    return empty('pencil', O)
def pen(erasable=True, L=12.5):
    """tip at the origin, body up +z; the soft white rubber sits on the top end"""
    O = [PT.lathe('nib', [(0, 0), (.035, .02), (.14, .55), (0, .55)], 'ferr', 40), PT.lathe('cone', [(0, .55), (.16, .55), (.46, 1.6), (0, 1.6)], 'ferr', 48), PT.lathe('grip', [(0, 1.6), (.50, 1.6), (.52, 2.0), (.52, 4.4), (.48, 4.6), (0, 4.6)], 'white' if not erasable else 'penb', 48)]
    O += [PT.lathe('gr%d' % i, [(.50, 2.0 + .24 * i), (.555, 2.04 + .24 * i), (.555, 2.12 + .24 * i), (.50, 2.16 + .24 * i)], 'penb', 48) for i in range(10)]
    O += [PT.lathe('body', [(0, 4.6), (.47, 4.6), (.47, L - 1.0), (.50, L - .9), (.50, L), (0, L)], 'penb', 48), PT.lathe('ring', [(.47, 4.7), (.52, 4.72), (.52, 5.0), (.47, 5.02)], 'ferr', 48),
          PT.lathe('knob', [(0, L), (.40, L), (.40, L + .55), (.30, L + .85), (.12, L + .98), (0, L + 1.0)], 'white', 48)]
    O.append(world.box('clip', (0, -.62, L - 2.6), (.34, .14, 3.6), 'ferr', .06)); O.append(world.box('clipb', (0, -.52, L - .95), (.34, .3, .4), 'ferr', .05))
    return empty('pen', O)
def aim(o, tip, up, roll=0.0):
    """put an object built along +z with its origin at 'tip', pointing along 'up'"""
    q = Vector(up).normalized().to_track_quat('Z', 'Y'); o.matrix_world = Matrix.Translation(Vector(tip)) @ q.to_matrix().to_4x4() @ Matrix.Rotation(roll, 4, 'Z')
def sphere(r, k=40, m=24):
    a = np.linspace(0, 2 * np.pi, k, endpoint=False); b = np.linspace(0, np.pi, m); v = np.array([(r * math.sin(q) * math.cos(p), r * math.sin(q) * math.sin(p), r * math.cos(q)) for q in b for p in a]); f = [(j * k + i, (j + 1) * k + i, (j + 1) * k + (i + 1) % k, j * k + (i + 1) % k) for j in range(m - 1) for i in range(k)]; return v, f
def crumbs(c, n=26, spread=(1.6, 1.0), size=(.05, .11), mat='crumb', seed=4, z=.07):
    """rolled-up eraser crumbs: short twisted worms"""
    g = RNG(seed); O = []
    for i in range(n):
        p0 = np.array((c[0] + g.normal() * spread[0], c[1] + g.normal() * spread[1], z)); a = g.random() * 6.3; L = g.uniform(.2, .75); u = np.linspace(0, 1, 14); r = g.uniform(*size)
        P = p0 + np.c_[np.cos(a) * L * (u - .5) + .05 * np.sin(u * 14 + i), np.sin(a) * L * (u - .5) + .05 * np.cos(u * 11 + i), r + .02 * np.sin(u * 9)]; rr = r * (.35 + .65 * np.sin(np.pi * np.clip(u * .9 + .05, 0, 1)) ** .5) * (1 + .25 * np.sin(u * 23 + i))
        v, f = MC.kit_tube(P, rr, 8); O.append(mesh('cr', v, f, mat, rest=v))
    return O
def txt(s, size, mat, loc, rz=0.0):
    o = world.kit_text(s, size, mat) if False else None
    c = D.curves.new('t', 'FONT'); c.body = heb(s); c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.resolution_u = 10; c.offset = size * .004; c.font = D.fonts.load(FONT, check_existing=True); o = D.objects.new('t', c); look.S.collection.objects.link(o); o.location = loc; o.rotation_euler.z = math.radians(rz); c.materials.append(look.M[mat] if hasattr(look, 'M') else D.materials[mat]); o.visible_shadow = False; return o
def fademat(name, col):
    """ink that is visible only beyond a moving border: value 'x' (world x), 'dir' +1 shows the right side"""
    m, n = look.new(name); p = n.attr('rest', True) if False else n('ShaderNodeNewGeometry').outputs['Position']; s = n('ShaderNodeSeparateXYZ'); n.link(p, s.inputs[0]); x = n('ShaderNodeValue'); x.name = 'x'; k = n('ShaderNodeValue'); k.name = 'k'; k.outputs[0].default_value = 1
    wob = n.m('MULTIPLY', n.m('SUBTRACT', n.noise(p, 2.0, 3, .6), .5), 1.2); d = n.m('MULTIPLY', n.m('ADD', n.m('SUBTRACT', s.outputs[0], x.outputs[0]), wob), k.outputs[0]); vis = n.ramp(d, -.5, .9)
    b = n('ShaderNodeBsdfPrincipled', i={'Base Color': col, 'Roughness': .3}); t = n('ShaderNodeBsdfTransparent'); mx = n('ShaderNodeMixShader'); n.link(vis, mx.inputs[0]); n.link(t.outputs[0], mx.inputs[1]); n.link(b.outputs[0], mx.inputs[2]); out(n, mx.outputs[0]); return m
def fade(name, x, k=1.0): nd = D.materials[name].node_tree.nodes; nd['x'].outputs[0].default_value = x; nd['k'].outputs[0].default_value = k
def hold(side='r', curl=None): return Pinch(side=side, curl=curl or dict(thumb=(10, 14, 14), index=(30, 34, 18)))
# ---------------- table shots ----------------
class Page(Desk):
    def lay(s, key=.9, rim=1.0, exp=-.45): s.set(key=key * .42, rim=rim * .65); mats(); look.S.view_settings.exposure += exp
@shot
class s1(Page):
    """hook: the eraser rubs a blue pen line. the line stays; the page only gets dirty"""
    def build(s):
        s.lay(); sheet(); s.line = ribbon_path('ink', scribble(-6.4, 6.0, .4), .16, 'inkline', .10); s.e = eraser(); s.h = hold(); crumbs((-.4, -1.0), 40, (1.3, .6), z=.09)
        for i, (dy, a) in enumerate(((.55, .9), (-.35, 1.0), (.05, .8))): ribbon_path('smear%d' % i, np.c_[np.linspace(-3.2, 1.4, 80), .4 + dy + .12 * np.sin(np.linspace(0, 19, 80) + i)], .16 * a, 'crumb', .075 + .002 * i)
        look.area((-8, -12, 13), (0, 0, 1), 3, 520, WARM); look.area((9, 6, 7), (0, 0, 0), 4, 260, COLD)
    def frame(s, t, d):
        x = -.6 + 1.7 * math.sin(2 * math.pi * 1.9 * t); tilt = math.radians(-34)          # the pink end touches the page
        M_ = Matrix.Translation((x, .35, .11)) @ Matrix.Rotation(math.radians(14), 4, 'Z') @ Matrix.Rotation(tilt, 4, 'Y') @ Matrix.Translation((2.55, 0, .35)); s.e.matrix_world = M_
        s.h.pose(M_ @ Vector((.5, 0, .7)), (-.55, .28, -.55), (.35, -.25, .9))
        cam([(0, V(-6.5, -21, 19), V(-.2, .1, .9), 52), (d, V(-4.5, -17.5, 15.5), V(.1, .1, .9), 58)], t, focus=V(x + .4, -.4, .9), fstop=7)
@shot
class s1b(Page):
    """rubbing harder: the page buckles into creases, the blue line does not move at all"""
    def build(s):
        s.lay(rim=1.3); s.pg = sheet(); s.line = ribbon_path('ink', scribble(-6.4, 6.0, .4, 1600), .16, 'inkline', .10, 0.0); s.e = eraser(); s.h = hold(); s.cr = crumbs((-1.6, -1.1), 55, (1.6, .5), z=.09)
        P = np.empty(len(s.pg.data.vertices) * 3, np.float32); s.pg.data.vertices.foreach_get('co', P); s.P = P.reshape(-1, 3)
        L = s.line.data; Q = np.empty(len(L.vertices) * 3, np.float32); L.vertices.foreach_get('co', Q); s.Q = Q.reshape(-1, 3)
        s.faces = [list(p.vertices) for p in s.pg.data.polygons]; s.C = []
        for o in s.cr:
            C = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', C); s.C.append(C.reshape(-1, 3)); o.data.polygons.foreach_set('use_smooth', np.ones(len(o.data.polygons), bool)); md = o.modifiers.new('sub', 'SUBSURF'); md.levels = md.render_levels = 2
        look.area((-10, -4, 5), (0, 0, 0), 2, 420, WARM); look.area((9, 6, 7), (0, 0, 0), 4, 220, COLD)
    def fold(s, x, y, k):
        d = np.hypot((x - .2) / 3.4, (y + .2) / 2.2); soft = lambda a: 1 - np.sqrt(np.sin(a) ** 2 + .035); return k * np.exp(-d * d) * (.40 * soft(x * 2.2 + y * .9 + np.sin(y * 2.1 + x * .6)) ** 2 + .22 * soft(x * 1.2 - y * 2.6 + np.sin(x * 1.7) + 1) ** 2)
    def frame(s, t, d):
        k = .25 + .95 * ease(t / d); o = s.pg; c, sn = math.cos(o.rotation_euler.z), math.sin(o.rotation_euler.z); P = s.P.copy(); wx = o.location.x + c * P[:, 0] - sn * P[:, 1]; wy = o.location.y + sn * P[:, 0] + c * P[:, 1]; P[:, 2] += s.fold(wx, wy, k); o.data.vertices.foreach_set('co', P.astype(np.float32).ravel()); o.data.update()
        T_ = BVHTree.FromPolygons([tuple(map(float, q)) for q in np.c_[wx, wy, P[:, 2]]], s.faces)
        def surf(x, y):
            h = T_.ray_cast(Vector((float(x), float(y), 20.0)), Vector((0, 0, -1)))[0]; return h.z if h else .06
        Q = s.Q.copy(); n_ = len(Q) // 2; h_ = np.array([surf(q[0], q[1]) for q in Q]); h_ = np.maximum(h_[:n_], h_[n_:]); h_ = np.maximum(h_, np.convolve(h_, np.ones(15) / 15, 'same')); Q[:n_, 2] = h_ + .04; Q[n_:, 2] = h_ + .04; s.line.data.vertices.foreach_set('co', Q.astype(np.float32).ravel()); s.line.data.update()
        for q, C in zip(s.cr, s.C):
            C2 = C.copy(); m_ = C.mean(0); C2[:, 2] += surf(m_[0], m_[1]) - .06; q.data.vertices.foreach_set('co', C2.astype(np.float32).ravel()); q.data.update()
        x = -.2 + 2.0 * math.sin(2 * math.pi * 2.6 * t); M_ = Matrix.Translation((x, .25, 0)) @ Matrix.Rotation(math.radians(14), 4, 'Z') @ Matrix.Rotation(math.radians(-34), 4, 'Y') @ Matrix.Translation((2.55, 0, .35)); s.e.matrix_world = M_; bpy.context.view_layer.update()
        W_ = [ch.matrix_world @ v.co for ch in s.e.children for v in ch.data.vertices]; W_.sort(key=lambda v: v.z); gap = min(v.z - surf(v.x, v.y) for v in W_[:2500])
        M_ = Matrix.Translation((0, 0, -gap - .012)) @ M_; s.e.matrix_world = M_; s.h.pose(M_ @ Vector((.5, 0, .7)), (-.55, .28, -.55), (.35, -.25, .9))
        cam([(0, V(-9.5, -13.5, 7.5), V(-.2, .1, .7), 58), (d, V(-6.5, -11.5, 6.0), V(.1, .1, .8), 66)], t, focus=V(.2, -.2, .5), fstop=7)
@shot
class s2(Page):
    """with pencil it works: the eraser sweeps and the line is simply gone, the pencil lies beside it"""
    def build(s):
        s.lay(rim=1.2); sheet(); s.path = scribble(-6.0, 5.2, .5, 340, .55, 7); s.p = pencil(); aim(s.p, (-5.6, -3.4, .5), (.96, .24, 0.02), .4); s.e = eraser(); s.h = hold(); s.o = []
        look.area((-9, -8, 12), (0, 0, 0), 3, 520, WARM); look.area((8, 7, 5), (0, 0, 0), 3, 300, COLD)
    def frame(s, t, d):
        x = -3.4 + 7.0 * ease(t / d); [bpy.data.objects.remove(o) for o in s.o]; keep = s.path[s.path[:, 0] > x + .5]; s.o = []
        if len(keep) > 5: s.o = [ribbon_path('pl', keep, .24, 'lead', .085), ribbon_path('pl2', keep + (.01, .09), .09, 'lead', .086), ribbon_path('pl3', keep - (.0, .11), .07, 'lead', .087)]
        xx = x + .35 * math.sin(2 * math.pi * 2.6 * t); M_ = Matrix.Translation((xx, .45, .11)) @ Matrix.Rotation(math.radians(14), 4, 'Z') @ Matrix.Rotation(math.radians(-34), 4, 'Y') @ Matrix.Translation((2.55, 0, .35)); s.e.matrix_world = M_; s.h.pose(M_ @ Vector((.5, 0, .7)), (-.55, .28, -.55), (.35, -.25, .9))
        s.o += crumbs((x - 1.6, -.6), 34, (1.2, .5), (.04, .10), 'crumb', 5, .09) + crumbs((x - 1.2, -.2), 16, (1.0, .5), (.03, .06), 'lead', 6, .09)
        cam([(0, V(-5.0, -20, 19), V(0, -.2, .6), 52), (d, V(-1.5, -17.0, 16), V(.3, -.2, .6), 56)], t, focus=V(x, -.2, .5), fstop=7)
@shot
class s6(Page):
    """the blue end grinds the page itself: fibres peel off, a hole opens"""
    def build(s):
        s.lay(key=1.3, rim=1.25, exp=-.3); s.hx, s.hy = .9, -.2; sheet(c=(.45, 1.25), rz=-8.5, z=.008); pg = sheet(hole=(s.hx, s.hy, 1.25)); s.pg = pg; n_ = len(pg.data.vertices); A = np.empty(n_ * 3, np.float32); pg.data.vertices.foreach_get('co', A); B = np.empty(n_ * 3, np.float32); pg.data.attributes['rest'].data.foreach_get('vector', B); s.lifted, s.flat = A, B; ribbon_path('ink', scribble(-6.4, -.4, -.1), .15, 'inkline', .10); s.e = eraser(); s.h = hold('r')
        g = RNG(5); M_ = Matrix.Translation((0, 1.0, 0)) @ Matrix.Rotation(math.radians(-6), 4, 'Z')
        rad = lambda a: 1.25 * (1 + .28 * math.sin(3 * a + 1) + .18 * math.sin(7 * a) + .10 * math.sin(13 * a + 2)); lift = lambda a: .20 + .34 * max(0, math.sin(2 * a + .7))
        before = set(D.objects)          # everything from here on is the damage; it appears on the word 'ולפעמים'
        N = 260; V_, F = [], []          # the torn lip: a bright ragged strip all round, thicker than the page
        for k in range(N):
            a = 2 * math.pi * k / N; r = rad(a); jag = g.uniform(-.16, .05) + .07 * math.sin(k * 2.3)
            for rr, z in ((r + .14 + g.uniform(-.03, .05), lift(a) * .62 + .075), (r + jag, lift(a) + .06 + g.uniform(0, .05))): V_.append(M_ @ Vector((s.hx + 1.35 * rr * math.cos(a), s.hy + rr * math.sin(a), z)))
        F = [(2 * k, 2 * ((k + 1) % N), 2 * ((k + 1) % N) + 1, 2 * k + 1) for k in range(N)]; V_ = np.array(V_); mesh('lip', V_, F, 'white', rest=V_)
        for i in range(260):
            a = g.random() * 6.3; r = rad(a) - g.uniform(-.02, .06); p0 = np.array((s.hx + 1.35 * r * math.cos(a), s.hy + r * math.sin(a), lift(a) + .07)); u = np.linspace(0, 1, 4); P = p0 + np.outer(u * g.uniform(.05, .17), (-math.cos(a), -math.sin(a), g.uniform(-.6, .4)))
            v, f = MC.kit_tube(P, np.linspace(.014, .003, 4), 4); v = np.array([M_ @ Vector(q) for q in v]); mesh('fib', v, f, 'white', rest=v)
        nu, nv = 16, 12; FV = []          # the flap that the eraser pushed back, curled over itself
        for j in range(nv):
            q = j / (nv - 1)
            for i in range(nu):
                p = i / (nu - 1); a = 3.5 + 1.15 * p; r = rad(a); w_ = math.sin(math.pi * p) ** .7; L = 1.15 * q * w_; ang = q * 2.5
                x = s.hx + 1.35 * r * math.cos(a) + math.cos(a) * L * math.cos(ang); y = s.hy + r * math.sin(a) + math.sin(a) * L * math.cos(ang); FV.append((x, y, lift(a) + .07 + .55 * w_ * math.sin(ang * .75) * q))
        rest_ = np.array(FV); FW = np.array([M_ @ Vector(q) for q in FV]); FF = [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)]; mesh('flap', FW, FF, 'paper', rest=rest_)
        s.tear = list(set(D.objects) - before)
        K = 90; ring = [(s.hx + 1.35 * (rad(a) + .3) * math.cos(a), s.hy + (rad(a) + .3) * math.sin(a), .064) for a in np.linspace(0, 2 * math.pi, K, endpoint=False)]; PV = np.array([(s.hx, s.hy, .064)] + ring); s.patch = mesh('patch', np.array([M_ @ Vector(q) for q in PV]), [(0, 1 + i, 1 + (i + 1) % K) for i in range(K)], 'paper', smooth=False, rest=PV)
        crumbs((2.4, -1.3), 60, (.9, .6), (.03, .09), 'white', 9, .09); crumbs((2.0, -1.0), 22, (.8, .6), (.04, .08), 'blue', 11, .09)
        look.area((-7, -10, 11), (0, 0, 0), 3, 480, WARM); look.area((8, 6, 5), (1, 0, 0), 2.5, 340, COLD)
    def frame(s, t, d):
        M0 = Matrix.Translation((0, 1.0, 0)) @ Matrix.Rotation(math.radians(-6), 4, 'Z'); c = M0 @ Vector((s.hx, s.hy, .0)); x = c.x + 1.9 + .55 * math.sin(2 * math.pi * 2.2 * t)
        M_ = Matrix.Translation((x, c.y - .15, .05)) @ Matrix.Rotation(math.radians(-10), 4, 'Z') @ Matrix.Rotation(math.radians(38), 4, 'Y') @ Matrix.Translation((-2.55, 0, -.02)); s.e.matrix_world = M_
        torn = t >= rel('s6', 'ולפעמים'); s.patch.hide_render = torn; s.pg.data.vertices.foreach_set('co', s.lifted if torn else s.flat); s.pg.data.update()
        for o in s.tear: o.hide_render = not torn
        s.h.pose(M_ @ Vector((-1.3, 0, .75)), (-.62, -.20, -.66), (.55, .10, .83))
        cam([(0, V(-4.5, -17.0, 16.0), V(c.x + .5, c.y - .2, .5), 62), (d, V(-2.5, -13.0, 12.5), V(c.x + .3, c.y - .2, .3), 74)], t, focus=V(c.x + .5, c.y - .3, .4), fstop=7)
@shot
class s7(Page):
    """the erasable pen: its rubber tip rubs, warmth, the writing melts away"""
    def build(s):
        s.lay(rim=1.1, exp=-.6); sheet(); fademat('fink', (.006, .026, .36, 1)); s.t = txt('הסוד שלי', 2.9, 'fink', (0, .3, .10), -6); s.p = pen(); s.h = hold('r', dict(thumb=(16, 24, 22), index=(34, 40, 22), middle=(44, 50, 30))); crumbs((1.0, -1.8), 8, (1.0, .4), (.02, .05), 'white', 3, .08)
        look.area((-8, -11, 12), (0, 0, 0), 3, 430, WARM); look.area((9, 7, 6), (0, 0, 0), 3, 260, COLD); s.g = look.area((0, 0, .8), (0, 0, 0), .9, 0, (1.0, .36, .08), 180)
        m, n = look.new('heat'); e = n('ShaderNodeEmission', i={'Color': (1.0, .45, .12, 1), 'Strength': 2.4}); tr = n('ShaderNodeBsdfTransparent'); mx = n('ShaderNodeMixShader', i={0: .38}); n.link(tr.outputs[0], mx.inputs[1]); n.link(e.outputs[0], mx.inputs[2]); out(n, mx.outputs[0]); s.w = []
    def frame(s, t, d):
        cx = 2.9 - 5.0 * ease(t / d); tip = V(cx + .75 * math.sin(2 * math.pi * 2.4 * t), .15, .12); up = Vector((.34, -.36, .87)).normalized(); fade('fink', cx + .2, -1.0)
        aim(s.p, tip + up * 13.5, -up, 0); s.h.pose(tip + up * 6.6, (-.78, .42, -.46), (.45, -.10, .89)); s.g.location = (tip[0], tip[1] - .2, .9); s.g.data.energy = 70
        [bpy.data.objects.remove(o) for o in s.w]; s.w = []
        for i in range(5):
            u = np.linspace(0, 1, 24); ph = (t * 1.3 + i * .21) % 1; P = np.c_[tip[0] - 1.1 + .55 * i + .16 * np.sin(u * 9 + i + t * 6), np.full(24, tip[1] - .35 + .12 * (i % 2)) , .25 + ph * .7 + u * 1.0]; v, f = MC.kit_tube(P, .04 * np.sin(np.pi * u) + .003, 6); o = mesh('hw', v, f, 'heat'); o.visible_shadow = False; s.w.append(o)
        cam([(0, V(-6.0, -22, 23), V(0, .2, 2.0), 50), (d, V(-4.5, -19.5, 20), V(0, .2, 1.8), 54)], t, focus=V(tip[0], .1, .3), fstop=8)
@shot
class s9(Page):
    """the writing is back; a hand hurries to cover the secret"""
    def build(s):
        s.lay(exp=-.5); sheet(); s.t = txt('הסוד שלי', 2.9, 'inkline', (0, .3, .10), -6); s.p = pen(); aim(s.p, (-6.2, -3.6, .62), (.97, .22, 0.0)); s.e = eraser(); s.e.matrix_world = Matrix.Translation((5.0, -4.2, .07)) @ Matrix.Rotation(.5, 4, 'Z')
        s.h = Pinch(side='r', curl=dict(thumb=(4, 6, 6), index=(6, 8, 5), middle=(8, 10, 6), ring=(10, 12, 7), pinky=(12, 14, 8))); look.area((-8, -11, 12), (0, 0, 0), 3, 430, WARM); look.area((9, 7, 6), (0, 0, 0), 3, 280, COLD)
    def frame(s, t, d):
        k = ease((t - .2) / (d * .75)); s.h.pose(V(6, 0, 2), (-.93, .34, -.16), (.0, -.05, 1)); bpy.context.view_layer.update(); tip = s.h.bone('index_03', True); want = Vector((8.0 - 8.2 * k, .9 - .5 * k, 1.7 - .9 * k)); s.h.root.matrix_world = Matrix.Translation(want - tip) @ s.h.root.matrix_world
        cam([(0, V(-1.0, -17, 17), V(0, 0, .6), 52), (d, V(.5, -13.5, 13.5), V(.3, .1, .6), 58)], t, focus=V(0, .2, .3), fstop=8)
# ---------------- inside the paper (its own world) ----------------
HM = None
def fibres(n=3000, seed=1, depth=15.0):
    """a felt of cellulose fibres, cut clean along y = 0 so that we look into the page from its side"""
    g = RNG(seed); V_, F, H = [], [], {}; base = 0
    for i in range(n):
        x, y = g.uniform(-24, 24), g.uniform(-3, 26); a = g.normal() * .9 + (0 if g.random() < .6 else 1.57); L = g.uniform(7, 19); u = np.linspace(-.5, .5, 44); z = -(g.random() ** 1.25) * depth; r = g.uniform(.17, .34) if g.random() < .72 else g.uniform(.04, .08)
        wig = g.uniform(.2, .9) * np.sin(u * g.uniform(5, 13) + g.random() * 6); P = np.c_[x + u * L * math.cos(a) - wig * math.sin(a), y + u * L * math.sin(a) + wig * math.cos(a), z + .30 * np.sin(u * g.uniform(6, 14) + g.random() * 6)]
        ok = P[:, 1] >= 0; idx = np.flatnonzero(ok)
        if len(idx) < 4: continue
        for run in np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1):
            if len(run) < 4: continue
            Q = P[run]; rr = r * (1 + .22 * np.sin(np.arange(len(Q)) * .7 + i) + .12 * np.sin(np.arange(len(Q)) * 2.1)); v, f = MC.kit_tube(Q, rr, 9); v = np.array(v); v[:len(Q) * 9, 2] = np.repeat(Q[:, 2], 9) + (v[:len(Q) * 9, 2] - np.repeat(Q[:, 2], 9)) * .55; V_.append(v); F += [[int(j) + base for j in q_] for q_ in f]; base += len(v)
            for q, w in zip(Q, rr):
                key = (int(q[0] // .5), int(q[1] // .5)); H[key] = max(H.get(key, -9), q[2] + w * .55)
    v = np.vstack(V_); return v, F, H
def top(H, x, y): return max((H.get((int(x // .5) + i, int(y // .5) + j), -9) for i in (-1, 0, 1) for j in (-1, 0, 1)), default=0) if H else 0
def fibremat():
    m, n = look.new('fibre'); v = n.attr('rest', True); ink = n('ShaderNodeAttribute', attribute_name='glow').outputs['Fac']
    a = n.noise(v, .35, 3, .6); fine = n.noise(n.sc(v, (1, 1, 1)), 9, 4, .7); c = n.mix(n.ramp(a, .35, .65), (.66, .58, .43), (.84, .79, .66)); c = n.mix(n.m('MULTIPLY', n.ramp(fine, .45, .72), .5), c, (.45, .37, .25))
    blue = n.mix(n.m('MULTIPLY', n.ramp(fine, .4, .7), .6), (.012, .040, .46), (.004, .012, .20)); c = n.mix(n.ramp(ink, .08, .75), c, blue)
    b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .74, 'Specular IOR Level': .25, 'Sheen Weight': .35}); n.link(c, b.inputs['Base Color']); n.link(n.m('SUBTRACT', .74, n.m('MULTIPLY', ink, .55)), b.inputs['Roughness']); bp = n('ShaderNodeBump', i={'Strength': .9, 'Distance': .06}); n.link(fine, bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); out(n, b.outputs[0]); return m
def flake(g, r, mat='graph'):
    k = 7; a = np.sort(g.random(k) * 6.3); R_ = r * g.uniform(.55, 1.25, k); h = r * g.uniform(.18, .4)
    v = np.vstack([np.c_[R_ * np.cos(a), R_ * np.sin(a), np.zeros(k)], np.c_[R_ * .7 * np.cos(a + .3), R_ * .7 * np.sin(a + .3), np.full(k, h)]]); f = [tuple(range(k))[::-1], tuple(range(k, 2 * k))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]
    return mesh('fl', v, f, mat, smooth=False, rest=v + g.random(3) * 9)
class Macro:
    seed = 1
    def __init__(s): s.build(); bpy.context.view_layer.update()
    def world_(s, expo=-.25):
        mats(); fibremat(); W = bpy.data.worlds.new('mw'); look.S.world = W; W.use_nodes = True; bg = W.node_tree.nodes['Background']; bg.inputs[0].default_value = (.012, .11, .07, 1); bg.inputs[1].default_value = .9
        v, F, s.H = fibres(seed=s.seed); s.fv = v; s.f = mesh('felt', v, F, 'fibre', rest=v, glow=lambda q: np.zeros(len(q)))
        for o in (s.f,): pass
        look.area((-26, -14, 26), (0, 6, -2), 12, 15000, (1.0, .82, .60)); look.area((22, 24, 14), (0, 6, -2), 10, 9000, (.55, .80, 1.0)); look.area((8, -28, 2), (0, 2, -3), 14, 1700, (.86, .92, 1.0)); look.S.view_settings.exposure += expo
    def graphite(s, n=520, seed=3, x=(-13, 13), y=(.1, 7.0)):
        g = RNG(seed); s.G = []
        for i in range(n):
            px = g.uniform(*x); py = y[0] + (y[1] - y[0]) * min(1, max(0, .42 + g.normal() * .22)); o = flake(g, g.uniform(.12, .46) if g.random() < .93 else .7); z = top(s.H, px, py) - .12
            o.location = (px, py, z); o.rotation_euler = (g.normal() * .25, g.normal() * .25, g.random() * 6.3); s.G.append((o, px, py, z, g.random()))
@shot
class s3(Macro):
    """grains of graphite settle on top of the fibres; none of them goes inside"""
    def build(s): s.world_(); s.graphite()
    def frame(s, t, d):
        for o, x, y, z, ph in s.G:
            u = ease((t - .15 - ph * 1.1) / .5); o.location = (x, y, z + (1 - u) * 7); o.scale = (1, 1, 1) if t > .1 + ph * 1.1 else (1e-3,) * 3
        cam([(0, V(-9, -32, 27), V(0, 3.5, -2.0), 58), (d, V(-4, -23, 18), V(.3, 2.5, -1.6), 66)], t, focus=V(0, 1.6, -.2), fstop=8)
def usedrubber():
    """the pink end after a day at school: grain, scratches, and grey graphite rubbed into the working end"""
    m = look.rubber('used', (.66, .17, .20), (.82, .40, .42)); n = look.NT(m); b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); src = b.inputs['Base Color'].links[0].from_socket
    r = n.attr('rest', True); x = n('ShaderNodeSeparateXYZ'); n.link(r, x.inputs[0]); near = n.ramp(n.m('ADD', x.outputs[2], n.m('MULTIPLY', n.noise(r, 3.2, 5, .7), .9)), 1.05, .30); sm = n.ramp(n.noise(n.sc(r, (1.5, 9, 9)), 1.0, 4, .7), .38, .66)
    n.link(n.mix(n.m('MULTIPLY', near, n.m('ADD', sm, .25)), src, (.035, .030, .034)), b.inputs['Base Color'])
def block(seed=2):
    """pink end of the eraser at paper scale. local: working edge at the origin, body going up and to +x"""
    usedrubber(); v, f = rbox((2.3, 0, 1.25), (4.6, 4.2, 2.5), 60, .34, .028, 3.0, seed); v[:, 0] += .45 * (v[:, 2] - 1.25); o = weld(mesh('block', v, f, 'used', rest=v - (0, 0, 0)))
    v2, f2 = rbox((5.9, 0, 1.25), (2.6, 4.2, 2.5), 40, .34, .028, 3.0, seed + 1); v2[:, 0] += .45 * (v2[:, 2] - 1.25); o2 = weld(mesh('blockb', v2, f2, 'blue', rest=v2)); o2.parent = o
    c = D.curves.new('br', 'FONT'); c.body = 'the.dan.studio'; c.size = .72; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.font = D.fonts.load(R2 + '/popcorn/rubik-la.ttf', check_existing=True); c.materials.append(D.materials['white'] if 'white' in D.materials else look.M['white']); t = D.objects.new('br', c); look.S.collection.objects.link(t); t.location = (3.0, -2.14, 1.35); t.rotation_euler = (math.radians(90), 0, 0); t.parent = o
    return o
@shot
class s4(Macro):
    """the rubber passes: the grains stick to it and roll away inside crumbs"""
    seed = 1
    def build(s):
        s.world_(); s.graphite(); s.b = block(); g = RNG(8); s.stick = []
        for i in range(190):
            o = flake(g, g.uniform(.12, .40)); s.stick.append((o, g.uniform(-4.1, 4.3), g.uniform(.0, 7.0), g.uniform(-.2, .25), g.normal(), g.normal()))
        s.cr = []
        for i in range(110):
            o = flake(g, g.uniform(.06, .17)); o.parent = s.b; o.location = (abs(g.normal()) * 1.1 + .15, -2.13, .1 + abs(g.normal()) * .45); o.rotation_euler = (math.pi / 2 + g.normal() * .2, g.normal() * .2, g.random() * 6.3)
        for i in range(30):
            u = np.linspace(0, 1, 26); L = g.uniform(1.4, 3.6); r = g.uniform(.22, .55); a = 1.57 + g.normal() * .45; P = np.c_[L * (u - .5) * math.cos(a) + .18 * np.sin(u * 13 + i), L * (u - .5) * math.sin(a), .16 * np.cos(u * 11 + i)]
            v, f = MC.kit_tube(P, r * np.sin(np.pi * (u * .92 + .04)) ** .6 * (1 + .25 * np.sin(u * 19 + i)), 10); o = mesh('cr', v, f, 'crumb', rest=v + i); kids = []
            for k in range(14):
                j = g.integers(4, 22); q = flake(g, g.uniform(.09, .2)); q.parent = o; dirv_ = Vector((g.normal(), g.normal() * .4, abs(g.normal()) + .2)).normalized(); q.location = Vector(P[j]) + dirv_ * r * .85; q.rotation_euler = dirv_.to_track_quat('Z', 'Y').to_euler()
            s.cr.append((o, g.uniform(.0, 1.0), g.uniform(.1, 6.5), g.random() * 6.3))
    def frame(s, t, d):
        bx = -6.0 + 9.0 * ease(t / d); s.b.location = (bx - .2, 2.4, .55 + .05 * math.sin(20 * t)); s.b.rotation_euler = (0, math.radians(-33), math.radians(-6))
        for o, x, y, z, ph in s.G: o.location = (x, y, z); o.scale = (1e-3,) * 3 if x < bx + .6 else (1, 1, 1)
        for o, dx, y, z, a, b in s.stick: o.location = (bx + .2 + abs(dx) * .28, y * .62 + .2, .45 + abs(z) + abs(dx) * .12); o.rotation_euler = (a * .5 + math.pi, b * .5 - .5, a * 3)
        for o, ph, y, rz in s.cr:
            x = bx - 3.0 - ph * 9; vis = x > -14; o.location = (x, y, top(s.H, x, y) + .35); o.rotation_euler = (0, 0, .25 * math.sin(rz)); o.scale = (1, 1, 1) if vis else (1e-3,) * 3
        cam([(0, V(-8, -29, 20), V(-1.0, 2.5, -.6), 55), (d, V(-1, -28, 19), V(.3, 2.5, -.6), 58)], t, focus=V(bx - 1.0, .8, .6), fstop=9)
@shot
class s5(Macro):
    """ink is a liquid: it sinks deep between the fibres, the rubber only touches the surface"""
    def build(s):
        s.world_(); s.b = block(3); g = RNG(12)
        v, f = rbox((0, 0, 0), (5.2, 4.6, .9), 30, .44, .05, 1.4, 5); s.pool = weld(mesh('pool', v, f, 'drop', rest=v))
        s.dr = [mesh('dr', *sphere(r), 'drop') for r in (.55, .26, .22, .17, .34)]
        g = RNG(31); sv, sf = sphere(1.0, 12, 8); s.sv = np.array(sv); s.sf = sf; s.bl = np.c_[g.uniform(-3.6, 3.6, 620), g.uniform(.45, 1.3, 620), -g.uniform(0, 5.6, 620) ** 1.0]; s.br = g.uniform(.09, .25, 620); s.liq = None
    def frame(s, t, d):
        u = ease(t / (d * .8)); P = s.fv; a = s.f.data.attributes['glow']; wob = .9 * np.sin(P[:, 0] * 1.1 + P[:, 2] * 1.7) + .7 * np.sin(P[:, 2] * 2.6 - P[:, 1] * .9)
        rx, rz = 1.2 + 2.3 * u, 1.0 + 4.4 * u; dist = np.sqrt((P[:, 0] / rx) ** 2 + (np.minimum(P[:, 2], 0) / rz) ** 2 + (np.maximum(P[:, 1] - 3, 0) / 3) ** 2) + wob * .10; a.data.foreach_set('value', np.clip((1.06 - dist) / .16, 0, 1).astype(np.float32)); s.f.data.update()
        B = s.bl; inside = (B[:, 0] / (rx * .9)) ** 2 + (B[:, 2] / (rz * .9)) ** 2 < 1; idx = np.flatnonzero(inside)
        if s.liq: bpy.data.objects.remove(s.liq)
        V_ = np.vstack([s.sv * s.br[i] + B[i] for i in idx]); F_ = [tuple(q + len(s.sv) * j for q in f_) for j in range(len(idx)) for f_ in s.sf]; s.liq = mesh('liq', V_, F_, 'drop', rest=V_)
        md = s.liq.modifiers.new('r', 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = .06; md.use_smooth_shade = True; md = s.liq.modifiers.new('s', 'SMOOTH'); md.iterations = 8; md.factor = .6
        s.pool.location = (0, 2.4, .15); s.pool.scale = (.72 * (1 - .4 * u), .72 * (1 - .4 * u), .6 * (1 - .6 * u))
        for k, (o, p) in enumerate(zip(s.dr, ((-.6, .2, -.7 - 2.2 * u), (1.7, .0, -1.0 - 3.0 * u), (-2.2, .1, -.6 - 2.0 * u), (.9, .0, -1.8 - 3.4 * u), (.4, 2.4, .75)))): o.location = p; o.scale = (1, .8, 1.35) if k < 4 else (1.6 * (1 - u), 1.4 * (1 - u), .8 * (1 - u) + .01)
        s.b.location = (-11 + 9.6 * ease((t - .8) / (d - .8)), 2.6, 1.0); s.b.rotation_euler = (0, math.radians(-33), math.radians(-6))
        cam([(0, V(-5, -30, 17), V(0, 2, -1.6), 56), (d, V(2, -29, 12.0), V(0, 1.5, -2.2), 58)], t, focus=V(0, .2, -1.5), fstop=8)
# ---------------- the freezer ----------------
@shot
class s8:
    """into the freezer: frost on everything, and the writing comes back"""
    def __init__(s): s.build(); bpy.context.view_layer.update()
    def build(s):
        mats(); look.paper(); W = bpy.data.worlds.new('fw'); look.S.world = W; W.use_nodes = True; bg = W.node_tree.nodes['Background']; bg.inputs[0].default_value = (.05, .09, .16, 1); bg.inputs[1].default_value = .6; g = RNG(21)
        def slab(c, sz, m, r=.3, amp=.0, seed=0): v, f = rbox(c, sz, 34, r, amp, 1.1, seed); return weld(mesh('slab', v, f, m, rest=v))
        slab((0, 0, -3.4), (34, 24, 1.0), 'wall'); slab((0, 12.5, 7), (34, 1.0, 22), 'wall'); slab((-17, 0, 7), (1.0, 24, 22), 'wall'); slab((17, 0, 7), (1.0, 24, 22), 'wall')
        for y in np.linspace(-9, 10, 13): v, f = MC.kit_tube(np.c_[np.linspace(-16.5, 16.5, 40), np.full(40, y), np.full(40, -.32)], .17, 10, (0, 1, 0)); mesh('rk', v, f, 'wire')
        for x in (-15, -5, 5, 15): v, f = MC.kit_tube(np.c_[np.full(30, x), np.linspace(-10, 11, 30), np.full(30, -.6)], .24, 10); mesh('rk2', v, f, 'wire')
        v, f = rbox((0, 0, 0), (13.5, 9.5, .10), 40, .03, .012, .8, 2); weld(mesh('note', v, f, 'paper', rest=v)).location = (0, -1.0, -.08)
        fademat('frz', (.006, .026, .36, 1)); txt('הסוד שלי', 2.7, 'frz', (0, -1.0, .02))
        # frost: drifts along the walls, fur of little needles, flakes on the page corners
        for i in range(70): x = g.choice([-1, 1]) * g.uniform(12, 16.4); c = (x, g.uniform(-9, 11), g.uniform(-2.9, -1.6)) if i < 30 else (g.uniform(-16, 16), 11.7, g.uniform(-2.5, 17) if i > 50 else g.uniform(-2.8, -.5)); slab(c, tuple(g.uniform(.8, 3.6, 3) * (1, .7, .7)), 'frost', .35, .28, i)
        def needles(n, fn, L=(.12, .5), r=.035):
            v0 = np.array([(r, 0, 0), (-r / 2, r * .87, 0), (-r / 2, -r * .87, 0), (0, 0, 1)]); f0 = [(0, 2, 1), (0, 1, 3), (1, 2, 3), (2, 0, 3)]; V_, F = [], []
            for i in range(n):
                p, nrm = fn(); d_ = Vector(nrm) + Vector((g.normal(), g.normal(), g.normal())) * .6; R = np.array(d_.normalized().to_track_quat('Z', 'Y').to_matrix()); l = g.uniform(*L); V_.append((v0 * (1, 1, l)) @ R.T + p); F += [tuple(q + 4 * i for q in t_) for t_ in f0]
            o = mesh('ndl', np.vstack(V_), F, 'frost', smooth=False); return o
        needles(5200, lambda: (np.array((g.uniform(-16.5, 16.5), 12.0, g.uniform(-2.8, 17))), (0, -1, 0))); needles(2600, lambda: (np.array((g.choice([-16.5, 16.5]), g.uniform(-9, 12), g.uniform(-2.8, 16))), (1 if g.random() < .5 else -1, 0, 0))); needles(2400, lambda: (np.array((g.uniform(-16.5, 16.5), g.uniform(-9, 11), -.2)) if g.random() < .25 else np.array((g.uniform(-16.5, 16.5), g.uniform(-9, 11), -2.9)), (0, 0, 1)), (.08, .3))
        edge = lambda: (np.array((g.choice([-1, 1]) * (6.7 - abs(g.normal()) * .5), g.uniform(-5.7, 3.7), -.02)) if g.random() < .5 else np.array((g.uniform(-6.7, 6.7), -1.0 + g.choice([-1, 1]) * (4.7 - abs(g.normal()) * .4), -.02)), (0, 0, 1)); needles(1500, edge, (.05, .26), .022)
        m, n = look.new('pea'); p = n('ShaderNodeNewGeometry').outputs['Position']; c = n.mix(n.ramp(n.noise(p, 1.1, 3, .6), .35, .65), (.075, .25, .020), (.20, .46, .055)); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(p, 5.5, 5, .75), .52, .68), .85), c, (.78, .84, .88)); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .58, 'Specular IOR Level': .35}); n.link(c, b.inputs['Base Color']); bp = n('ShaderNodeBump', i={'Strength': .9, 'Distance': .05}); n.link(n.noise(p, 7, 4, .65), bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); out(n, b.outputs[0])
        pbsdf('bagm', (.70, .73, .72), .30, 0, .55, .12, .8, 1.0, .16); pbsdf('bagg', (.03, .22, .09), .34, 0, .5, .2, 1.0, 1.0, .14); pbsdf('tray', (.02, .20, .55), .42, 0, .4, .25, 2, .5, .02); pbsdf('seal', (.16, .17, .19), .75, 0, .2, .2, 3, .5, .02)
        pv, pf = sphere(1.0, 16, 10); pv = noisy(np.array(pv), .05, 3.0, 4)
        def peas(P_, rr):
            mesh('peas', np.vstack([pv * r_ + p_ for p_, r_ in zip(P_, rr)]), [tuple(q + len(pv) * i for q in f_) for i in range(len(P_)) for f_ in pf], 'pea')
        P_ = []
        for i in range(330):          # a heap that pours out of the bag's mouth
            u = g.random(); x = -.4 + 4.6 * u + g.normal() * .45; y = 8.8 + g.normal() * (.5 + .9 * u); top_ = max(.0, 2.0 - 2.1 * u); P_.append(np.array((min(x, 5.2), y, .12 + g.random() * top_)))
        peas(P_, g.uniform(.25, .34, len(P_))); peas([np.array((g.uniform(-2.5, 6), g.uniform(5.4, 7.4), .10)) for _ in range(22)], g.uniform(.25, .33, 22))
        v, f = rbox((6.2, 9.3, 2.6), (5.4, 3.4, 5.2), 46, 1.5, .34, 1.6, 31); weld(mesh('bag', v, f, 'bagm', rest=v)); v, f = rbox((6.3, 9.15, 2.6), (5.0, 3.5, 2.2), 40, 1.0, .34, 1.6, 31); weld(mesh('band', v, f, 'bagg', rest=v))
        tx = -6.4          # ice tray: a blue frame of cells, a cloudy cube standing proud in each
        slab((tx, 8.6, .15), (8.6, 4.4, .5), 'tray', .12)
        for k in range(6): slab((tx - 4.25 + 1.7 * k, 8.6, .85), (.24, 4.4, 1.0), 'tray', .08)
        for yy in (6.5, 8.6, 10.7): slab((tx, yy, .85), (8.7, .24, 1.0), 'tray', .08)
        for k in range(5):
            for yy in (7.55, 9.65): v, f = rbox((0, 0, 0), (1.34, 1.72, 1.25), 16, .3, .05, 2.2, k + int(yy)); o = weld(mesh('cube', v, f, 'ice', rest=v)); o.location = (tx - 3.4 + 1.7 * k, yy, 1.05 + g.uniform(-.06, .12))
        for x in (-13.6, 13.6): slab((x, -10.5, 6), (1.5, 1.4, 22), 'seal', .6); slab((x * 1.14, -10.3, 6), (2.6, 1.0, 22), 'wall', .3)
        for x, y, sc_ in ((-11.2, 2.6, 1.9), (11.6, 1.8, 1.6), (-10.2, -2.4, 1.2)): v, f = rbox((0, 0, 0), (sc_, sc_, sc_), 18, .45, .07, 2.0, int(sc_ * 10)); o = weld(mesh('cube', v, f, 'ice', rest=v)); o.location = (x, y, sc_ / 2 - .2); o.rotation_euler = (0, 0, x)
        look.area((0, -3, 19), (0, 1, 0), 9, 4200, (.80, .90, 1.0)); look.area((-13, -14, 8), (0, 0, 0), 5, 1500, (.55, .75, 1.0)); look.area((14, -10, 6), (0, 0, 0), 4, 900, (1.0, .86, .66)); look.area((0, 9, 9), (0, 0, 3), 6, 900, (.45, .70, 1.0)); look.S.view_settings.exposure += -.35
    def frame(s, t, d):
        fade('frz', 7.0 - 15.0 * ease((t - .1) / (d * .82)), 1.0)
        cam([(0, V(-3.5, -30, 19), V(0, 1.0, 1.0), 45), (d, V(-.8, -20, 14), V(0, -.4, .3), 52)], t, focus=V(0, -1.0, 0), fstop=8)
def main():
    O, WD, SMP, job, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5].split(); names = names or [q[0] for q in TIMES]; still = len(sys.argv) > 6; os.makedirs(O, exist_ok=True); k, n = map(int, job.split('/')); todo = []
    for nm in names:
        nm, *u = nm.split('@'); q = next(x for x in TIMES if x[0] == nm); f0, f1 = round(q[1] * FPS), round(q[2] * FPS)
        if still: u_ = float(u[0]) if u else q[3]; todo.append((nm, f0 + round((f1 - f0 - 1) * u_), f'{nm}{"_" + u[0] if u else ""}.png'))
        else: a, b = map(int, os.environ.get('FRM', '0-99999').split('-')); todo += [(nm, f, f'f{f:04d}.png') for f in range(f0, f1) if f % int(os.environ.get('STEP', 1)) == 0 and a <= f <= b]
    if still: todo = todo[k::n]
    else: todo = todo[k::n]          # every machine takes every n-th frame: the heavy paper shots are shared out
    cur = None
    import time
    for nm, f, fn in todo:
        t0 = time.time()
        if nm != cur: SH = begin(REG[nm], WD, SMP); cur = nm; print(nm, 'built', f'{time.time() - t0:.1f}s', flush=True); t0 = time.time()
        q = next(x for x in TIMES if x[0] == nm); look.S.render.use_motion_blur = False; SH.frame(f / FPS - q[1], q[2] - q[1]); look.render(f'{O}/{fn}'); print(nm, f, f'{time.time() - t0:.1f}s', flush=True)
if __name__ == '__main__': main()
