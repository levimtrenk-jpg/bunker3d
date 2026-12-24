# the things of this film: printed label (tears, peels), parcel, phone, sticky note, code blocks. 1 unit = 1 cm. Everything is a function of the state, nothing is keyframed
import bpy, numpy as np, math, os
import look, tex, qcode
from look import D, M, mesh, area, NT, new, out
from parts import empty
from mathutils import Vector, Matrix
V = lambda *a: np.array(a, float)
def ease(u): u = min(1, max(0, u)); return u * u * u * (u * (u * 6 - 15) + 10)
def im_float(name, A):
    """numpy picture (row 0 = top) -> blender image, data"""
    h, w = A.shape[:2]; i = D.images.new(name, w, h, alpha=True, float_buffer=True, is_data=True); q = np.ones((h, w, 4), np.float32); q[..., :A.shape[2]] = A; i.pixels.foreach_set(q[::-1].ravel()); i.pack(); i.update(); return i
def im_color(name, A):
    h, w = A.shape[:2]; i = D.images.get(name); q = np.ones((h, w, 4), np.float32); q[..., :A.shape[2]] = A
    j = D.images.new(name + 'n', w, h, alpha=True); j.pixels.foreach_set(q[::-1].ravel()); j.update()          # a fresh picture every frame: the renderer keeps old ones
    if i is not None:
        for m in D.materials:
            if m.use_nodes:
                for nd in m.node_tree.nodes:
                    if nd.type == 'TEX_IMAGE' and nd.image == i: nd.image = j
        D.images.remove(i)
    j.name = name; return j
_L = {}
def lab_im(key='main', **k):
    p = f'/tmp/qr_lab_{key}{"_en" if os.environ.get("EN") else ""}.npy'
    if key not in _L:
        if not os.path.exists(p): np.save(p, tex.label(2048, **k))
        _L[key] = np.load(p)
    return _L[key]
def label_mat(name, im, side, paper=(.78, .75, .68), tear=True, ink=(.012, .012, .015), back=False):
    """side -1 = the part that stays, +1 = the torn piece. value 'front' = how far the tear has run (place along the tear), 'glow' lights the ink"""
    m, n = new(name); uv = n('ShaderNodeAttribute', attribute_name='uv').outputs['Vector']; t = n('ShaderNodeTexImage', image=im, interpolation='Cubic', extension='EXTEND'); n.link(uv, t.inputs[0]); s = n('ShaderNodeSeparateColor'); n.link(t.outputs[0], s.inputs[0]); I, TD, TW, W = s.outputs[0], s.outputs[1], s.outputs[2], t.outputs[1]; v = n.attr('rest', True)
    fb = n.noise(v, 34, 4, .7); fib = n.noise(n.sc(v, (8, 60, 60)), 1.0, 2, .6); blot = n.noise(v, .35, 3, .6); c = n.mix(n.ramp(blot, .35, .7), paper, tuple(x * .86 for x in paper)); c = n.mix(n.m('MULTIPLY', n.ramp(fb, .42, .72), .18), c, (.52, .46, .36)); dirt = n.m('MULTIPLY', n.ramp(n.noise(v, .9, 4, .7), .60, .74), .30); c = n.mix(dirt, c, (.40, .31, .20))
    mo = n.ramp(n.noise(v, 16, 3, .65), .30, .72, .0, .55); ic = n.mix(mo, ink, tuple(x * 2.6 + .012 for x in ink)); ia = n.m('MULTIPLY', I, n.m('SUBTRACT', 1.0, n.m('MULTIPLY', W, .75)))
    if back: ia = n.m('MULTIPLY', I, .035)
    c = n.mix(ia, c, ic); h = n.m('ADD', n.m('MULTIPLY', fb, .5), n.m('SUBTRACT', n.m('MULTIPLY', ia, .5), n.m('MULTIPLY', W, 1.6))); ro = n.m('ADD', .80, n.m('MULTIPLY', ia, -.16)); b = n('ShaderNodeBsdfPrincipled', i={'Specular IOR Level': .22}); al = None
    if tear:
        dd = n.m('MULTIPLY', TD, side); fr = n('ShaderNodeValue'); fr.name = 'front'; fr.outputs[0].default_value = 99; opened = n.ramp(n.m('SUBTRACT', fr.outputs[0], TW), -.15, .35)
        w = n.m('ADD', .16, n.m('MULTIPLY', n.ramp(n.noise(v, 1.5, 4, .7), .30, .74), .75 if side < 0 else .30)); rim = n.m('MULTIPLY', n.ramp(n.m('SUBTRACT', w, dd), 0, .10), opened); fz = n.noise(v, 22, 5, .75, 1.2); c = n.mix(rim, c, n.mix(n.ramp(fz, .32, .70), (.60, .55, .46), (.90, .88, .83))); h = n.m('ADD', h, n.m('MULTIPLY', rim, n.m('SUBTRACT', n.m('MULTIPLY', fz, 3.0), 2.2))); al = n.ramp(n.m('ADD', dd, n.m('MULTIPLY', n.m('SUBTRACT', fz, .5), .22)), -.01, .02)
    bp = n('ShaderNodeBump', i={'Strength': .55, 'Distance': .012}); n.link(h, bp.inputs['Height']); [n.link(x, b.inputs[y]) for x, y in ((c, 'Base Color'), (ro, 'Roughness'), (bp.outputs[0], 'Normal'))]
    tl = n('ShaderNodeBsdfTranslucent'); n.link(c, tl.inputs[0]); mx = n('ShaderNodeMixShader', i={0: .10}); n.link(b.outputs[0], mx.inputs[1]); n.link(tl.outputs[0], mx.inputs[2]); sh = mx.outputs[0]
    if al is not None: x = n('ShaderNodeMixShader'); n.link(al, x.inputs[0]); n.link(n('ShaderNodeBsdfTransparent').outputs[0], x.inputs[1]); n.link(sh, x.inputs[2]); sh = x.outputs[0]
    out(n, sh); return m
class Sheet:
    """a square of paper w x w as a fine grid. shape(fn) moves every point: fn(P(n,3) flat, UV) -> P. local: x right, y up, z towards the viewer"""
    def __init__(s, name, w, mat, n=110, h=None, uv=(0, 1, 0, 1)):
        h = h or w; U, Vv = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n)); s.uv = np.stack([U.ravel(), Vv.ravel()], 1); s.P = np.stack([(s.uv[:, 0] - .5) * w, (s.uv[:, 1] - .5) * h, 0 * U.ravel()], 1); f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)]
        s.o = mesh(name, s.P, f, mat); a = s.o.data.attributes.new('uv', 'FLOAT_VECTOR', 'POINT'); q = np.zeros((len(s.uv), 3), np.float32); q[:, 0] = uv[0] + s.uv[:, 0] * (uv[1] - uv[0]); q[:, 1] = uv[2] + s.uv[:, 1] * (uv[3] - uv[2]); a.data.foreach_set('vector', q.ravel()); s.w, s.h = w, h
    def shape(s, fn): p = fn(s.P.copy(), s.uv); s.o.data.vertices.foreach_set('co', np.asarray(p, np.float32).ravel()); s.o.data.update()
def rnd(n, sc, seed): return tex.nz(n, sc, seed, 2)
class Label:
    """the printed code on a face. two sheets: what stays and the corner that is torn off. place(matrix) puts it; rip(front, pull) opens the tear"""
    def __init__(s, w=14.0, key='main', torn=True, paper=(.78, .75, .68), n=130, thick=.02):
        s.w = w; s.k = w / tex.S; I = im_float('lab_' + key, lab_im(key, **({} if key == 'main' else dict(seed=7, clean=True, m=qcode.matrix('Fake!' if os.environ.get('EN') else 'מזויף!', 5))))) if ('lab_' + key) not in D.images else D.images['lab_' + key]; s.torn = torn; nm = f'lab_{key}_'
        label_mat(nm + 'a', I, -1, paper, torn); s.a = Sheet('la', w, nm + 'a', n)
        if torn: label_mat(nm + 'b', I, 1, paper, True); s.b = Sheet('lb', w, nm + 'b', n)
        x = (s.a.uv[:, 0] * tex.S - tex.B); y = ((1 - s.a.uv[:, 1]) * tex.S - tex.B); s.tw = -x * tex.D[1] + y * tex.D[0]; s.td = x * tex.D[0] + y * tex.D[1] - tex.OFF * tex.N; wr = rnd(n, 5, 31)[::-1].ravel() * .035 + rnd(n, 14, 32)[::-1].ravel() * .012; s.wr = wr; s.nm = nm; s.root = empty(nm, [s.a.o] + ([s.b.o] if torn else [])); s.rest()
    def rest(s, lift=0): s.a.shape(lambda p, u: p + np.stack([0 * s.wr, 0 * s.wr, .03 + np.abs(s.wr)], 1))
    def front(s, f):
        for k in 'ab': M[s.nm + k].node_tree.nodes['front'].outputs[0].default_value = f
    def rip(s, f, pull, gap=.0, curl=.0):
        """f: the tear has reached this place (squares along it, -20..20). pull = Matrix of the loose corner. behind the front the piece follows the hand, ahead of it the paper is still flat"""
        s.front(f); k = s.k; q = np.clip((f - s.tw) / 9.0, 0, 1); q = q * q * (3 - 2 * q); dep = np.clip(s.td * k, 0, None)
        def A(p, u): e = np.clip((f - s.tw) / 3.0, 0, 1) * np.exp(-np.abs(s.td) * k / .55) * .34; return p + np.stack([-.10 * e, .10 * e, .03 + np.abs(s.wr) + e * (1 + .5 * np.sin(s.tw * 2.1))], 1)
        def Bf(p, u):
            r = np.asarray(pull); h = p @ r[:3, :3].T + r[:3, 3]; b = (1 - q)[:, None] * (p + np.array([0, 0, .035])) + q[:, None] * h; b[:, 2] += np.abs(s.wr) * 1.5 + curl * q * np.sin(np.clip(dep / 6, 0, 1) * np.pi); return b
        s.a.shape(A); s.b.shape(Bf)
    def finder(s, i): c = {0: (3.5, 3.5), 1: (21.5, 3.5), 2: (3.5, 21.5), 3: (21.5, 21.5)}[i]; return V((c[0] - 12.5) * s.k, (12.5 - c[1]) * s.k, .05)
def face(o, loc, tilt=0, yaw=0): o.matrix_world = Matrix.Translation(Vector(loc)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(90 + tilt), 4, 'X')
# ---- cardboard
def kraft(name='kraft', col=(.42, .265, .135), pr=None):
    """corrugated board: recycled fibres, faint flutes under the skin, rubbed edges, damp marks"""
    m, n = new(name); v = n.attr('rest', True); pt = n('ShaderNodeNewGeometry').outputs['Pointiness']; x = n('ShaderNodeSeparateXYZ'); n.link(v, x.inputs[0]); fl = n.m('SINE', n.m('MULTIPLY', n.m('ADD', x.outputs[0], n.m('MULTIPLY', n.noise(v, .3, 2), .3)), 9.0))
    a = n.noise(v, .22, 3, .6, .6); fb = n.noise(n.sc(v, (1.2, 1.2, .35)), 9, 4, .75); sp = n.noise(v, 26, 2, .6); c = n.mix(n.ramp(a, .32, .70), tuple(q * .78 for q in col), col); c = n.mix(n.m('MULTIPLY', n.ramp(fb, .44, .70), .40), c, tuple(q * 1.35 for q in col)); c = n.mix(n.m('MULTIPLY', n.ramp(sp, .62, .74), .55), c, tuple(q * .45 for q in col)); c = n.mix(n.m('MULTIPLY', n.ramp(sp, .36, .27), .35), c, (.72, .60, .42)); c = n.mix(n.m('MULTIPLY', n.ramp(fl, -.2, .9), .09), c, tuple(q * .6 for q in col))
    ed = n.m('MULTIPLY', n.ramp(pt, .52, .60), n.ramp(n.noise(v, 1.6, 4, .7), .34, .62)); c = n.mix(n.m('MULTIPLY', ed, .8), c, (.66, .50, .32)); st = n.m('MULTIPLY', n.ramp(n.noise(v, .13, 4, .6, .6), .60, .66), .22); c = n.mix(st, c, tuple(q * .5 for q in col))
    b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .86, 'Specular IOR Level': .18}); bp = n('ShaderNodeBump', i={'Strength': .6, 'Distance': .02}); n.link(n.m('ADD', n.m('MULTIPLY', fl, .35), n.m('ADD', n.m('MULTIPLY', fb, .9), n.m('MULTIPLY', sp, .4))), bp.inputs['Height']); n.link(c, b.inputs[0]); n.link(bp.outputs[0], b.inputs['Normal']); out(n, b.outputs[0]); return m
def tape(name='tape'):
    """brown packing tape: a little gloss, ripples and air bubbles"""
    m, n = new(name); v = n.attr('rest', True); w = n.noise(n.sc(v, (.5, 3.5, 3.5)), 1.0, 3, .6); bu = n.noise(v, 1.6, 2, .5, .8); c = n.mix(n.ramp(bu, .46, .74, 0, .6), (.27, .135, .045), (.38, .22, .09)); b = n('ShaderNodeBsdfPrincipled', i={'Specular IOR Level': .42}); n.link(c, b.inputs[0]); n.link(n.ramp(bu, .4, .7, .34, .52), b.inputs['Roughness']); bp = n('ShaderNodeBump', i={'Strength': .5, 'Distance': .03}); n.link(n.m('ADD', w, n.m('MULTIPLY', bu, .5)), bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); out(n, b.outputs[0]); return m
def rbox(name, s, mat, bev=.25, dent=.0, seed=1, sub=22):
    """a box with soft, slightly crushed edges: subdivided cube, pushed by noise near the edges"""
    import bmesh; b = bmesh.new(); bmesh.ops.create_cube(b, size=1); [setattr(v, 'co', Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))) for v in b.verts]; bmesh.ops.bevel(b, geom=b.edges[:], offset=bev, segments=4, profile=.6, affect='EDGES'); me = D.meshes.new(name); b.to_mesh(me); b.free(); v = np.array([q.co for q in me.vertices]); f = [tuple(p.vertices) for p in me.polygons]
    o = mesh(name, v, f, mat)
    if dent:
        su = o.modifiers.new('s', 'SUBSURF'); su.subdivision_type = 'SIMPLE'; su.levels = su.render_levels = 4; t = D.textures.new(name + 't', 'CLOUDS'); t.noise_scale = 3.2; d = o.modifiers.new('d', 'DISPLACE'); d.texture = t; d.strength = dent; d.mid_level = .5
    return o
def text_mesh(name, s, size, mat, font=None, depth=.0, bev=0):
    c = D.curves.new(name, 'FONT'); c.body = s; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = depth; c.bevel_depth = bev; c.resolution_u = 6; c.font = D.fonts.load(font or os.path.dirname(os.path.abspath(__file__)) + '/../popcorn/rubik-he.ttf', check_existing=True); o = D.objects.new(name, c); look.S.collection.objects.link(o); bpy.context.view_layer.update(); me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(o); v = [tuple(q.co) for q in me.vertices]; f = [tuple(p.vertices) for p in me.polygons]; return mesh(name, v, f, mat, smooth=False)
heb = lambda s: s[::-1]
def parcel(w=21.0, d=14.0, h=24.0):
    """a parcel that has travelled: front face at y = 0, tape over the top, printed marks"""
    kraft(); tape(); kraft('inkprint', (.10, .055, .032)); b = rbox('box', (w, d, h), 'kraft', .42, .12); b.location = (0, d / 2, h / 2); O = [b]
    t = rbox('tp', (4.8, .05, 2.6), 'tape', .02); t.location = (0, -.09, h - 1.2); O.append(t); t = rbox('tp2', (5.2, d + .1, .06), 'tape', .02); t.location = (0, d / 2, h + .10); O.append(t)
    for i, x in enumerate((-8.9, -7.3)):          # the two arrows "this side up"
        q = mesh('arr', V((-.55, 0, 0), (-.22, 0, 0), (-.22, 0, -1.7), (.22, 0, -1.7), (.22, 0, 0), (.55, 0, 0), (0, 0, .95)).reshape(-1, 3) if False else np.array([(-.62, 0, 0), (-.24, 0, 0), (-.24, 0, -1.5), (.24, 0, -1.5), (.24, 0, 0), (.62, 0, 0), (0, 0, .95)], float), [(0, 6, 5), (1, 4, 3, 2)], 'inkprint', smooth=False); q.location = (x, -.11, 2.3); O.append(q)
    return O
# ---- phone
def phone(w=15.4, h=7.4, t=.82):
    """a phone lying on its side in a wooden block. local: screen faces -y, x along the long side"""
    P = look.plastic; look.metal('frame', (.17, .18, .20), .38, k=1.2, warm=(.16, .15, .14), dark=.94, tarn=.0, nb=.10, scr=.35); P('bezel', (.008, .008, .010), (.004, .004, .005), (.05, .05, .055), .30, 60, .3, False, 2, .4, .5); b = rbox('ph', (w, t, h), 'frame', .30); import bmesh
    def rr(a, c, r, y, nm, mat):
        q = [(sx * (a / 2 - r) + r * math.cos(math.radians(an)), y, sz * (c / 2 - r) + r * math.sin(math.radians(an))) for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for an in np.linspace(a0, a0 + 90, 9)]; return mesh(nm, q, [tuple(range(len(q)))[::-1]], mat, smooth=False)
    g = rr(w - .16, h - .16, .92, -t / 2 - .004, 'glassb', 'bezel'); m, n = new('screen'); uv = n('ShaderNodeAttribute', attribute_name='uv').outputs['Vector']; im = D.images.get('scr') or D.images.new('scr', 1000, 460); im.colorspace_settings.name = 'sRGB'; tx = n('ShaderNodeTexImage', image=im); n.link(uv, tx.inputs[0]); e = n('ShaderNodeEmission', i={'Strength': 1.15}); n.link(tx.outputs[0], e.inputs[0]); gl = n('ShaderNodeBsdfGlossy', i={'Roughness': .12, 'Color': (.5, .55, .6)}); fr = n('ShaderNodeFresnel', i={'IOR': 1.35}); x = n('ShaderNodeMixShader'); n.link(n.m('MULTIPLY', fr.outputs[0], .5), x.inputs[0]); n.link(e.outputs[0], x.inputs[1]); n.link(gl.outputs[0], x.inputs[2]); out(n, x.outputs[0])
    s = rr(w - .62, h - .62, .70, -t / 2 - .010, 'scr', 'screen'); co = np.array([v.co for v in s.data.vertices]); a = s.data.attributes.new('uv', 'FLOAT_VECTOR', 'POINT'); q = np.zeros((len(co), 3), np.float32); q[:, 0] = co[:, 0] / (w - .62) + .5; q[:, 1] = co[:, 2] / (h - .62) + .5; a.data.foreach_set('vector', q.ravel())
    from world import cyl, box; O = [b, g, s, rbox('btn', (1.6, .26, .16), 'frame', .05)]; O[-1].location = (3.2, 0, h / 2 + .03); isl = rbox('isl', (3.0, .22, 3.0), 'frame', .10); isl.location = (-w / 2 + 2.3, t / 2 + .06, h / 2 - 2.3); O.append(isl)
    for dx, dz in ((-.65, .65), (.65, -.65), (-.65, -.65)): O.append(cyl('ln', (-w / 2 + 2.3 + dx, t / 2 + .1, h / 2 - 2.3 + dz), (-w / 2 + 2.3 + dx, t / 2 + .36, h / 2 - 2.3 + dz), .52, 'bezel', .05))
    return empty('phone', O)

# ---- code blocks: painted wooden cubes, one for every black square (1 cm each), on the printed sheet
def paints():
    P = look.plastic; P('blk', (.022, .021, .024), (.008, .008, .009), (.34, .24, .15), .56, 26, 1.5, False, .8, .32, .9, var=.5); P('wht', (.76, .72, .62), (.58, .52, .41), (.50, .33, .18), .60, 26, 1.3, False, .8, .30, .7, var=.35); P('hin', (.86, .47, .015), (.66, .30, .008), (.60, .38, .18), .56, 26, 1.4, False, .8, .32, .8, gcol=(1, .5, .03), var=.4); P('dig', (.80, .76, .66), (.62, .56, .44), (.9, .86, .78), .7, 50, 1, False, .6); P('digk', (.03, .028, .03), (.01, .01, .01), (.2, .15, .1), .7, 50, 1, False, .6); P('sheetp', (.62, .575, .48), (.50, .44, .34), (.86, .84, .78), .86, 22, 1.0, False, 3, .18, .15, var=.35); P('table2', (.3, .2, .1), (.2, .1, .05), (.5, .4, .3))
class Blocks:
    """sel = mask of squares that get a cube. set(i, z, rx, ry, s) one by one; pos = centre on the board"""
    def __init__(s, sel=None, mat=None, u=1.0, h=.92, n=25, gap=.035, tall=None):
        s.u = u; s.h = h; s.ob = {}; rg = np.random.default_rng(3); sel = qcode.QM if sel is None else sel; me = {}
        for r, c in zip(*np.nonzero(sel)):
            m = mat(r, c) if callable(mat) else (mat or 'blk'); H = tall(r, c) if tall else h; k = (m, int(rg.integers(5)), H)
            if k not in me:
                o = rbox('cb', ((1 - gap) * u, (1 - gap) * u, H * u), m, .045 * u); a = o.data.attributes['rest']; q = np.empty(len(o.data.vertices) * 3, np.float32); a.data.foreach_get('vector', q); q = q.reshape(-1, 3) + np.array([k[1] * 7.3, k[1] * 3.1, k[1] * 1.7]); a.data.foreach_set('vector', q.ravel().astype(np.float32)); me[k] = o.data; o.data.use_fake_user = True; D.objects.remove(o)
            o = D.objects.new('cb', me[k]); look.S.collection.objects.link(o); s.ob[(int(r), int(c))] = o; o['j'] = (float(rg.normal(0, .010)), float(rg.normal(0, .010)), float(rg.normal(0, .012)), H)
        s.root = Matrix()
    def pos(s, r, c): return V((c - 12) * s.u, (12 - r) * s.u, 0)
    def set(s, k, z=0, d=(0, 0), rx=0, ry=0, rz=0, sc=1):
        o = s.ob[k]; j = o['j']; p = s.pos(*k); H = j[3]; o.hide_render = sc < .02; o.matrix_world = s.root @ Matrix.Translation((p[0] + j[0] + d[0], p[1] + j[1] + d[1], z + H * s.u / 2)) @ Euler((rx, ry, rz + j[2])).to_matrix().to_4x4() @ Matrix.Scale(sc, 4)
from mathutils import Euler
def fin(r, c, _=0): return 0 if r < 7 and c < 7 else 1 if r < 7 and c > 17 else 2 if r > 17 and c < 7 else -1
def board(w=29.0, z=.0):
    """thick sheet of card under the cubes"""
    o = rbox('card', (w, w, .5), 'sheetp', .10); o.location = (0, 0, z - .25); return o
def bracket(i, u=1.0, r=4.35, w=.42, h=.5):
    """yellow corner frame around a finder: four little L shapes"""
    c = {0: (-9, 9), 1: (9, 9), 2: (-9, -9), 3: (9, -9)}[i]; O = []; L = 2.5
    for sx in (-1, 1):
        for sy in (-1, 1): a = rbox('br', (L, w, h), 'yel', .08); a.location = (sx * (r - L / 2 + w / 2), sy * r, 0); b = rbox('br', (w, L, h), 'yel', .08); b.location = (sx * r, sy * (r - L / 2 + w / 2), 0); O += [a, b]
    e = empty('brk', O); e['c'] = (c[0] * u, c[1] * u, 0); return e

def beam(name='beam', col=(1, .86, .62), e=.55):
    """soft cone of light: glows, fades towards the ground and at its rim. no volume"""
    m, n = new(name); v = n.attr('rest', True); x = n('ShaderNodeSeparateXYZ'); n.link(v, x.inputs[0]); lw = n('ShaderNodeLayerWeight', i={'Blend': .35}); a = n.m('MULTIPLY', n.ramp(lw.outputs['Facing'], .25, .95, 1, 0), n.ramp(x.outputs[2], -1, 0, .10, 1.0)); a = n.m('MULTIPLY', a, .30); em = n('ShaderNodeEmission', i={'Color': col, 'Strength': e}); t = n('ShaderNodeBsdfTransparent'); mx = n('ShaderNodeMixShader'); n.link(a, mx.inputs[0]); n.link(t.outputs[0], mx.inputs[1]); n.link(em.outputs[0], mx.inputs[2]); out(n, mx.outputs[0])
    k = 48; th = np.arange(k) * 2 * np.pi / k; v = [(r * math.cos(a_), r * math.sin(a_), z) for r, z in ((.08, 0), (.36, -.33), (.64, -.66), (.92, -1)) for a_ in th]; o = mesh('beam', v, [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(3) for j in range(k)], name); o.visible_shadow = False; return o
