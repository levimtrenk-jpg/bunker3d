# "shalom to the computer": materials, modelling helpers, studio (our wooden table + a plaster wall that changes colour with the decade). 1 unit = 10 cm
import bpy, bmesh, os, sys, math, random, numpy as np
D0 = os.path.dirname(os.path.abspath(__file__)); R0 = os.path.dirname(D0); sys.path[:0] = [D0, R0 + '/angler']
import look
from look import NT, area
def point(loc, r, power, col): o = look.point(loc, r, power, col); o.visible_glossy = False; return o          # no lamp discs mirrored in glass
from mathutils import Vector, Matrix, Euler
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D, M = bpy.data, look.M; AS = D0 + '/assets/'; V = lambda *a: np.array(a, float); rad = math.radians
FLA, FHE = R0 + '/popcorn/rubik-la.ttf', R0 + '/popcorn/rubik-he.ttf'; MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
if os.path.exists(D0 + '/assets/mono.ttf'): MONO = D0 + '/assets/mono.ttf'
AMB = (1.0, .42, .045)          # the cursor: warm amber, close to the channel yellow
def link(o): look.S.collection.objects.link(o); return o
def ease(u): u = min(1, max(0, u)); return u * u * u * (u * (u * 6 - 15) + 10)
def back(u, k=1.7): u = min(1, max(0, u)) - 1; return 1 + (k + 1) * u ** 3 + k * u * u          # overshoot and settle
def outc(u): u = min(1, max(0, u)); return 1 - (1 - u) ** 3
# ---------- materials ----------
def out(n, sh): o = n('ShaderNodeOutputMaterial'); n.link(sh, o.inputs[0]); return o
def oc(n, off=True):
    """object coordinates in real units, shifted per object so no two parts share the same pattern"""
    c = n('ShaderNodeTexCoord').outputs['Object']
    if not off: return c
    i = n('ShaderNodeObjectInfo'); a = n('ShaderNodeVectorMath', operation='ADD'); q = n('ShaderNodeCombineXYZ'); r = n.m('MULTIPLY', i.outputs['Random'], 37.0); [n.link(r, q.inputs[k]) for k in range(3)]; n.link(c, a.inputs[0]); n.link(q.outputs[0], a.inputs[1]); return a.outputs[0]
def bsdf(n, col, rough, bump=None, st=.4, dist=.004, **k):
    b = n('ShaderNodeBsdfPrincipled'); 
    for a, v in {'Base Color': col, 'Roughness': rough, **{x.replace('_', ' '): y for x, y in k.items()}}.items():
        if isinstance(v, bpy.types.NodeSocket): n.link(v, b.inputs[a])
        else: b.inputs[a].default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 and a != 'Subsurface Radius' else v
    if bump is not None: q = n('ShaderNodeBump', i={'Strength': st, 'Distance': dist}); n.link(bump, q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal'])
    return b
def grime(n, d=.12, inside=False): a = n('ShaderNodeAmbientOcclusion', samples=4, inside=inside, i={'Distance': d}); return n.ramp(a.outputs['AO'], .35, .95, 1, 0)
def plastic(name, col, rough=.52, old=.35, grain=170, dirt=.55, spec=.42, dust=.25, age=0.0):
    """injection-moulded shell: fine leather grain, sun-yellowed clouds, dirt in the corners, dust on top faces, a few scuffs"""
    m, n = look.new(name); v = oc(n); big = n.noise(v, .9, 4, .6); yel = tuple(np.array(col) * (1.02, .84, .56)); c = n.mix(n.m('MULTIPLY', n.ramp(big, .36, .70), old), col, yel)
    sp = n.noise(v, 9, 5, .7); c = n.mix(n.m('MULTIPLY', n.ramp(sp, .56, .72), .16), c, tuple(x * .45 for x in col)); c = n.mix(n.m('MULTIPLY', grime(n), dirt), c, tuple(np.array(col) * (.26, .20, .13)))
    g = n('ShaderNodeNewGeometry'); z = n('ShaderNodeSeparateXYZ'); n.link(g.outputs['Normal'], z.inputs[0]); du = n.m('MULTIPLY', n.ramp(z.outputs[2], .75, 1.0), n.ramp(n.noise(v, 6, 6, .75), .40, .74)); c = n.mix(n.m('MULTIPLY', du, dust), c, (.55, .52, .46))
    if age:          # forty years on a desk: sun-yellow bands, hand grease, long and short scratches
        w0 = n.ramp(n.noise(v, .42, 4, .55, .6), .42, .58); c = n.mix(n.m('MULTIPLY', w0, .80 * age), c, tuple(np.array(col) * (.94, .68, .33))); gm = n.ramp(n.noise(v, 2.3, 7, .72, .5), .53, .68); c = n.mix(n.m('MULTIPLY', gm, .34 * age), c, tuple(np.array(col) * (.42, .33, .20)))
        spot = n.ramp(n.noise(v, 1.4, 3, .5, .3), .50, .64)          # scratches come in groups, where hands and boxes passed
        for sc_, ro, lo, am, tn in (((.35, 46, 46), (.5, .9, .62), .700, .50, 1.35), ((.5, 38, 38), (-.6, .5, 1.25), .705, .55, .45), ((.3, 60, 60), (.3, -.7, -.5), .710, .45, .5)):
            mq = n('ShaderNodeMapping', i={'Scale': sc_, 'Rotation': ro}); n.link(v, mq.inputs[0]); c = n.mix(n.m('MULTIPLY', n.m('MULTIPLY', n.ramp(n.noise(mq.outputs[0], 1.0, 0, .5), lo, lo + .05), spot), am * age), c, tuple(min(1, x * tn) for x in col))
    mp = n('ShaderNodeMapping', i={'Scale': (1, 26, 9), 'Rotation': (.3, .5, .7)}); n.link(v, mp.inputs[0]); scr = n.ramp(n.noise(mp.outputs[0], 3.0, 3, .7), .685, .73)
    gr = n('ShaderNodeTexVoronoi', feature='SMOOTH_F1', i={'Scale': grain}); n.link(v, gr.inputs['Vector']); h = n.m('ADD', n.m('MULTIPLY', gr.outputs['Distance'], .35), n.m('ADD', n.m('MULTIPLY', n.noise(v, 14, 3), .35), n.m('MULTIPLY', scr, -.5)))
    b = bsdf(n, c, n.m('ADD', n.ramp(sp, .3, .7, rough - .09, rough + .12), n.m('MULTIPLY', scr, .1)), h, .30, .0035, Specular_IOR_Level=spec, Subsurface_Weight=.04, Subsurface_Scale=.02); out(n, b.outputs[0]); return m
def metal(name, col=(.56, .56, .58), rough=.34, brush=(1, 60, 60), wear=.5, dark=(.10, .085, .07), sc=7):
    """machined steel: directional tool marks, stains, dirt in the corners"""
    m, n = look.new(name); v = oc(n); mp = n('ShaderNodeMapping', i={'Scale': brush}); n.link(v, mp.inputs[0]); br = n.noise(mp.outputs[0], sc, 4, .65); st = n.noise(v, 3.2, 6, .68, .6)
    c = n.mix(n.m('MULTIPLY', n.ramp(st, .46, .70), wear), col, tuple(np.array(col) * (.52, .45, .38))); c = n.mix(n.m('MULTIPLY', grime(n, .10), .8), c, dark); c = n.mix(n.ramp(br, .3, .7, 0, .28), c, tuple(x * .6 for x in col))
    b = bsdf(n, c, n.m('ADD', n.ramp(br, .3, .7, rough - .08, rough + .10), n.ramp(st, .45, .7, 0, .16)), br, .22, .003, Metallic=1.0, Anisotropic=.35); out(n, b.outputs[0]); return m
def crinkle(name, col, rough=.55, chips=.5):
    """hammered office-machine paint of the fifties, chipped down to steel"""
    m, n = look.new(name); v = oc(n); vo = n('ShaderNodeTexVoronoi', feature='SMOOTH_F1', i={'Scale': 34}); n.link(v, vo.inputs['Vector']); a = n.noise(v, 1.3, 5, .6); c = n.mix(n.ramp(a, .35, .68), col, tuple(x * .66 for x in col)); c = n.mix(n.m('MULTIPLY', grime(n, .16), .75), c, (.018, .014, .010))
    e = n('ShaderNodeAmbientOcclusion', samples=4, inside=True, i={'Distance': .05}); ch = n.m('MULTIPLY', n.ramp(e.outputs['AO'], .80, .45), n.ramp(n.noise(v, 7, 6, .7), .46, .54)); ch = n.m('MULTIPLY', ch, chips, clamp=True); c = n.mix(ch, c, (.46, .43, .40))
    b = bsdf(n, c, n.mix(ch, n.ramp(a, .3, .7, rough - .06, rough + .12), .38, 'FLOAT'), n.m('ADD', n.m('MULTIPLY', vo.outputs['Distance'], .9), n.m('MULTIPLY', ch, -1.2)), .55, .010, Specular_IOR_Level=.45); n.link(ch, b.inputs['Metallic']); out(n, b.outputs[0]); return m
def flat(name, col, rough=.6, var=.35, sc=12, bump=.25, dist=.004, **k):
    m, n = look.new(name); v = oc(n); a = n.noise(v, sc, 5, .62); c = n.mix(n.ramp(a, .32, .68), col, tuple(x * (1 - var) for x in col)); b = bsdf(n, c, n.ramp(n.noise(v, sc * 2.2, 4, .6), .3, .7, max(.04, rough - .09), min(1, rough + .1)), n.noise(v, sc * 6, 4, .6), bump, dist, **k); out(n, b.outputs[0]); return m
def emit(name, col, s): m, n = look.new(name); e = n('ShaderNodeEmission', i={'Color': (*col, 1), 'Strength': s}); e.name = 'e'; out(n, e.outputs[0]); return m
def setem(name, s): M[name].node_tree.nodes['e'].inputs[1].default_value = s
def cursor_mat(name='cur', s=1.0):
    """a lit filament inside amber glass: hot core, deeper edge"""
    m, n = look.new(name); lw = n('ShaderNodeLayerWeight', i={'Blend': .5}); f = lw.outputs['Facing']; e = n('ShaderNodeEmission'); e.name = 'e'; n.link(n.mix(n.ramp(f, .0, .75), (1.0, .36, .012), (1.0, .15, .001)), e.inputs[0]); e.inputs[1].default_value = s; g = n('ShaderNodeBsdfGlossy', i={'Roughness': .15}); q = n('ShaderNodeMixShader', i={0: .06}); n.link(e.outputs[0], q.inputs[1]); n.link(g.outputs[0], q.inputs[2]); out(n, q.outputs[0]); return m
def img(p, nc=False):
    k = os.path.basename(p) + ('n' if nc else ''); i = D.images.get(k)
    if not i: i = D.images.load(p); i.name = k; i.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'
    return i
def scan(name, tex, size, tint=(1, 1, 1), val=1.0, sat=1.0, bump=.5, dist=.01, rough=(.4, .8), spec=.35, rotz=0, dirt=0):
    m, n = look.new(name); v = oc(n); mp = n('ShaderNodeMapping', i={'Scale': (1 / size,) * 3, 'Rotation': (0, 0, rotz)}); n.link(v, mp.inputs[0]); T = []
    for k in ('diff', 'disp', 'rough'): t = n('ShaderNodeTexImage', projection='BOX', image=img(f'{AS}{tex}_{k}.jpg', k != 'diff')); t.projection_blend = .2; n.link(mp.outputs[0], t.inputs[0]); T.append(t.outputs[0])
    h = n('ShaderNodeHueSaturation', i={'Saturation': sat, 'Value': val}); n.link(T[0], h.inputs['Color']); c = n.mix(1.0, h.outputs[0], tint, blend='MULTIPLY'); c.node.name = 'tint'; c = n.mix(1.0, c, n.mix(n.ramp(n.noise(v, .33, 4, .6), .3, .7), (.74, .74, .76), (1.15, 1.12, 1.08)), blend='MULTIPLY')
    if dirt: c = n.mix(n.m('MULTIPLY', grime(n, .2), dirt), c, (.012, .007, .004))
    b = bsdf(n, c, n.ramp(T[2], .1, .9, *rough), n.m('ADD', T[1], n.m('MULTIPLY', n.noise(v, 60, 4), .10)), bump, dist, Specular_IOR_Level=spec); out(n, b.outputs[0]); return m
def common():
    """materials every scene uses"""
    scan('wood', 'wood_table_worn', 5.2, tint=(1.0, .90, .78), val=1.45, sat=.86, bump=.55, dist=.012, rough=(.38, .74), dirt=.8); flat('black', (.016, .016, .018), .52, .4, 14, .3, Specular_IOR_Level=.4); flat('rubber', (.022, .021, .020), .8, .4, 20, .4); metal('steel'); metal('dsteel', (.20, .20, .215), .42); metal('brass', (.60, .33, .075), .34, wear=.6, dark=(.05, .03, .01)); cursor_mat()
    flat('screw', (.42, .41, .40), .36, .4, 30, .3, Metallic=1.0)
# ---------- shapes ----------
def fin(bm, name, mat, loc=(0, 0, 0), rot=(0, 0, 0), smooth=True, par=None):
    me = D.meshes.new(name); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = link(D.objects.new(name, me)); [me.materials.append(M[x]) for x in ([mat] if isinstance(mat, str) else mat)]; o.location = loc; o.rotation_euler = [rad(a) for a in rot]
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); w = o.modifiers.new('wn', 'WEIGHTED_NORMAL'); w.keep_sharp = True
    if par: o.parent = par
    return o
def bev(bm, w, seg=4, ang=30, edges=None):
    e = edges or [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > rad(ang)]
    if w > 0: bmesh.ops.bevel(bm, geom=e, offset=w, segments=seg, profile=.6, affect='EDGES', clamp_overlap=True)
def rb(c, s, mat, w=.03, seg=4, rot=(0, 0, 0), par=None, name='b'):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(v, 'co', Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))) for v in bm.verts]; bev(bm, min(w, min(s) * .49), seg); return fin(bm, name, mat, c, rot, True, par)
def hexa(P, mat, w=.05, seg=4, inset=None, par=None, name='h', loc=(0, 0, 0)):
    """box from 8 corners: bottom 4 then top 4, counter-clockwise from front-left. inset = (margin, depth, material index) sinks the front face"""
    bm = bmesh.new(); v = [bm.verts.new(p) for p in P]; F = [bm.faces.new([v[i] for i in f]) for f in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if inset:
        f = F[2]; bmesh.ops.inset_region(bm, faces=[f], thickness=inset[0], use_even_offset=True); nr = f.normal.copy(); r = bmesh.ops.extrude_face_region(bm, geom=[f]); nv = [x for x in r['geom'] if isinstance(x, bmesh.types.BMVert)]; nf = [x for x in r['geom'] if isinstance(x, bmesh.types.BMFace)]; [setattr(x, 'co', x.co - nr * inset[1]) for x in nv]; bmesh.ops.delete(bm, geom=[f], context='FACES_ONLY')
        for x in nf: x.material_index = inset[2]
    bev(bm, w, seg, 20); return fin(bm, name, mat, loc, (0, 0, 0), True, par)
def cyl(c, r, h, mat, rot=(0, 0, 0), w=.01, k=40, par=None, r2=None, name='c'):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=k, radius1=r, radius2=r if r2 is None else r2, depth=h); bev(bm, w, 3, 50); return fin(bm, name, mat, c, rot, True, par)
def rr(w, h, r, n=8):
    P = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)): P += [(cx + r * math.cos(rad(a0 + 90 * k / n)), cy + r * math.sin(rad(a0 + 90 * k / n))) for k in range(n + 1)]
    return P
def slab(w, h, r, d, mat, bv=.02, seg=4, loc=(0, 0, 0), rot=(0, 0, 0), par=None, n=8, name='s'):
    """rounded rectangle in XY, thickness d along Z (from 0 up)"""
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, y, 0)) for x, y in rr(w, h, r, n)]); q = bmesh.ops.extrude_face_region(bm, geom=[f]); [setattr(v, 'co', v.co + Vector((0, 0, d))) for v in q['geom'] if isinstance(v, bmesh.types.BMVert)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bev(bm, bv, seg, 50); return fin(bm, name, mat, loc, rot, True, par)
def ring(L, mat, loc=(0, 0, 0), rot=(0, 0, 0), par=None, n=8, name='ring'):
    """loft through rounded rectangles: L = [(w, h, r, z)]"""
    bm = bmesh.new(); R = [[bm.verts.new((x, y, z)) for x, y in rr(w, h, r, n)] for w, h, r, z in L]; k = len(R[0])
    for a, b in zip(R, R[1:]): [bm.faces.new((a[i], a[(i + 1) % k], b[(i + 1) % k], b[i])) for i in range(k)]
    return fin(bm, name, mat, loc, rot, True, par)
def glassface(w, h, mat, bulge=.12, p=5.0, k=48, loc=(0, 0, 0), rot=(0, 0, 0), par=None, name='crt'):
    """picture tube front: rounded (superellipse) outline, bulging toward the viewer; uv = picture"""
    a = np.linspace(-1, 1, k); X, Y = np.meshgrid(a, a); s = (np.maximum(np.abs(X), np.abs(Y)) + 1e-9) / ((np.abs(X) ** p + np.abs(Y) ** p) ** (1 / p) + 1e-9); x, y = X * s, Y * s; z = bulge * (1 - .5 * (x * x + y * y)); v = np.stack([x * w / 2, y * h / 2, z], -1).reshape(-1, 3); i = np.arange(k * k).reshape(k, k); f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    me = D.meshes.new(name); me.from_pydata(v.tolist(), [], f.tolist()); u = me.uv_layers.new(name='uv'); uv = np.stack([x * .5 + .5, y * .5 + .5], -1).reshape(-1, 2); u.data.foreach_set('uv', uv[f.ravel()].astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True] * len(f)); me.materials.append(M[mat]); o = link(D.objects.new(name, me)); o.location = loc; o.rotation_euler = [rad(q) for q in rot]
    if par: o.parent = par
    return o
def card_plane(w, h, mat, loc=(0, 0, 0), rot=(0, 0, 0), par=None, name='pl'): return glassface(w, h, mat, 0, 400, 2, loc, rot, par, name)
def tube(P, r, mat, par=None, res=5, name='t', cyclic=False):
    cu = D.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = res; s = cu.splines.new('POLY' if len(P) > 30 else 'NURBS'); s.points.add(len(P) - 1); [setattr(s.points[i], 'co', (*map(float, p), 1)) for i, p in enumerate(P)]; s.use_cyclic_u = cyclic
    if s.type == 'NURBS': s.order_u = 4; s.use_endpoint_u = True
    s.use_smooth = True; cu.materials.append(M[mat]); cu.use_fill_caps = True; o = link(D.objects.new(name, cu)); o.parent = par; return o
def text(s, size, mat, loc=(0, 0, 0), rot=(90, 0, 0), depth=.06, bv=.012, font=None, par=None, align='CENTER', name='tx', sp=1.0):
    he = any('\u0590' <= c <= '\u05ff' for c in s); font = font or (FHE if he else FLA); c = D.curves.new(name, 'FONT'); c.font = D.fonts.load(font, check_existing=True); c.body = s[::-1] if he else s; c.size = size; c.align_x = align; c.align_y = 'BOTTOM_BASELINE'; c.extrude = depth / 2; c.bevel_depth = bv; c.bevel_resolution = 3; c.space_character = sp; c.materials.append(M[mat]) if isinstance(mat, str) else c.materials.append(mat); o = link(D.objects.new(name, c)); o.location = loc; o.rotation_euler = [rad(a) for a in rot]; o.parent = par; return o
def null(loc=(0, 0, 0), rot=(0, 0, 0), sc=1, par=None): o = link(D.objects.new('n', None)); o.location = loc; o.rotation_euler = [rad(a) for a in rot]; o.scale = (sc,) * 3; o.parent = par; return o
class Pic:
    """a live picture: draw with PIL, the material sees it at once"""
    def __init__(s, name, w, h): s.w, s.h = w, h; s.im = D.images.new(name, w, h, alpha=False); s.im.colorspace_settings.name = 'sRGB'
    def set(s, pil): a = np.asarray(pil.convert('RGBA').resize((s.w, s.h)), np.float32)[::-1] / 255; s.im.pixels.foreach_set(a.ravel()); s.im.update(); s.im.update_tag()
_f = {}
def F(sz, mono=False, he=False):
    k = (sz, mono, he)
    if k not in _f: _f[k] = ImageFont.truetype(MONO if mono else FHE if he else FLA, sz, layout_engine=ImageFont.Layout.BASIC)
    return _f[k]
def he(d, xy, s, sz, fill, anchor='mm', stroke=0):
    """Hebrew line drawn right to left, letter by letter; marks missing from the Hebrew font come from the Latin one"""
    if len(s) > 1 and not any('\u0590' <= c <= '\u05ff' for c in s): d.text(xy, s, font=F(sz), fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=fill); return
    q = [(c, F(sz, he='\u0590' <= c <= '\u05ff')) for c in s[::-1]]; w = [f.getlength(c) for c, f in q]; x = xy[0] - (sum(w) / 2 if anchor[0] == 'm' else sum(w) if anchor[0] == 'r' else 0); f0 = F(sz, he=True); bb = f0.getbbox('\u05dd'); y = xy[1] - (bb[1] + bb[3]) / 2
    for (c, f), a in zip(q, w): d.text((x, y), c, font=f, fill=fill, stroke_width=stroke, stroke_fill=fill); x += a
def screenmat(name, pic, st=2.0, lines=200, mask=True, rough=.10, off=(.012, .014, .013), spec=.5, bleed=.02, finger=None):
    """glass over glowing phosphor: scan lines and dot triads from the picture coordinates, faint dust and finger marks on the glass"""
    m, n = look.new(name); uv = n('ShaderNodeTexCoord').outputs['UV']; t = n('ShaderNodeTexImage', image=pic.im, extension='CLIP', interpolation='Cubic'); n.link(uv, t.inputs[0]); s = n('ShaderNodeSeparateXYZ'); n.link(uv, s.inputs[0]); c = t.outputs[0]
    if mask:
        w = n.m('ADD', n.m('MULTIPLY', n.m('SINE', n.m('MULTIPLY', s.outputs[1], lines * 2 * math.pi)), .30), .78); d = n.m('ADD', n.m('MULTIPLY', n.m('SINE', n.m('MULTIPLY', s.outputs[0], lines * 1.33 * 3 * math.pi)), .12), .88); k = n.m('MULTIPLY', w, d); q = n('ShaderNodeCombineColor'); [n.link(k, q.inputs[i]) for i in range(3)]; c = n.mix(1.0, c, q.outputs[0], blend='MULTIPLY')
    v = oc(n); sm = n.ramp(n.noise(v, 2.2, 6, .7, 1.2), .50, .72); ru = n.m('ADD', rough, n.m('MULTIPLY', sm, .16)); of_ = off
    if finger: fi = n('ShaderNodeTexImage', image=img(finger, False)) if 0 else n('ShaderNodeTexImage', image=D.images.load(finger, check_existing=True)); fi.image.colorspace_settings.name = 'Non-Color'; n.link(uv, fi.inputs[0]); ru = n.m('ADD', ru, n.m('MULTIPLY', fi.outputs[0], .34)); of_ = n.mix(fi.outputs[0], off, (.055, .06, .06))
    b = bsdf(n, of_, ru, None, Specular_IOR_Level=spec); n.link(c, b.inputs['Emission Color']); g = n('ShaderNodeValue'); g.name = 'g'; g.outputs[0].default_value = st; n.link(g.outputs[0], b.inputs['Emission Strength']); out(n, b.outputs[0]); return m
# ---------- studio ----------
def studio(wall, glow, wallp=900, key=520, rim=420, fill=70, amb=.10, keycol=(1.0, .80, .58), rimcol=(.55, .78, 1.0), wz=2.6, table=True, keyloc=(-5.2, -4.6, 6.4), rimloc=(4.6, 4.8, 5.2), tint=None):
    """wall = paint of the backdrop, glow = colour of the lamp that washes it"""
    common(); w = D.worlds.new('w'); look.S.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); n = NT(w); e = n('ShaderNodeTexEnvironment'); e.image = D.images.load(AS + 'room.hdr', check_existing=True); b = n('ShaderNodeBackground', i={'Strength': amb}); n.link(n.mix(.55, e.outputs[0], tint or tuple(.35 + .65 * x for x in glow), blend='MULTIPLY'), b.inputs[0]); o = n('ShaderNodeOutputWorld'); n.link(b.outputs[0], o.inputs[0])
    scan('wall', 'Plaster001', 7.0, tint=wall, val=1.1, bump=.35, dist=.03, rough=(.75, .95), spec=.15)
    bm = bmesh.new(); N = 24; P = [(8.5 + 0 * k, -14 + 34 * k / N) for k in range(N + 1)]; r = [[bm.verts.new((x, y, z)) for y, z in P] for x in (-70, 70)]; [bm.faces.new((r[0][i], r[1][i], r[1][i + 1], r[0][i + 1])) for i in range(N)]; fin(bm, 'wall', 'wall'); o_ = {}
    o_['wall'] = area((0, 3.6, -4.2), (0, 8.5, wz), 5.0, wallp, glow, 'wl', 150)
    if table: tabletop()
    o_['key'] = area(keyloc, (0, 0, .8), 2.6, key, keycol, 'key', 120); o_['rim'] = area(rimloc, (0, 0, 1.0), 1.8, rim, rimcol, 'rim', 120); o_['fill'] = area((5.5, -6.5, 2.6), (0, 0, 1), 5, fill, tuple(.5 + .5 * x for x in glow), 'fill', 150); return o_
def tabletop(z=0.0, x=26, y0=-6.2, y1=4.4, k=7, seed=3):
    g = random.Random(seed); d = (y1 - y0) / k
    for i in range(k): rb((g.uniform(-.1, .1), y0 + d * (i + .5), z - .22 + g.uniform(-.004, .004)), (x, d - .022, .44), 'wood', .022, 3, name='plank')
    rb((0, (y0 + y1) / 2, z - .30), (x - .4, y1 - y0 - .3, .3), 'black', .01, 1)
def floppy(loc, rot, col='blue'):
    """3.5 inch disk: shell, steel shutter, paper label"""
    if 'fd_' + col not in M: plastic('fd_' + col, dict(blue=(.03, .07, .24), black=(.03, .03, .034), grey=(.33, .31, .27), red=(.38, .03, .03))[col], .5, .1, 170, .5)
    if 'paper' not in M: flat('paper', (.66, .62, .52), .82, .22, 5, .3)
    if 'pen' not in M: flat('pen', (.03, .05, .22), .6)
    q = null(loc, rot); rb((0, 0, .017), (.90, .94, .033), 'fd_' + col, .012, 3, par=q); rb((-.02, .33, .020), (.46, .28, .036), 'steel', .006, 2, par=q); rb((.09, .33, .0215), (.09, .20, .036), 'black', .004, 1, par=q); rb((0, -.18, .0345), (.70, .52, .003), 'paper', .001, 1, par=q); [rb((-.02 * (k % 2), -.05 - .11 * k, .0365), (.52 - .10 * (k % 2), .014, .0015), 'pen', .0005, 1, (0, 0, 1 - k), par=q) for k in range(3)]; return q
def disc(loc, rot):
    """compact disc with real thin-film colours"""
    if 'cd' not in M:
        m, n = look.new('cd'); b = bsdf(n, (.80, .80, .82), .20, None, Metallic=1.0, Anisotropic=.45); b.inputs['Thin Film Thickness'].default_value = 480; b.inputs['Thin Film IOR'].default_value = 1.7; out(n, b.outputs[0])
    q = null(loc, rot); ring([(.15, .15, .075, 0), (1.2, 1.2, .6, 0), (1.2, 1.2, .6, .013), (.15, .15, .075, .013), (.15, .15, .075, 0)], 'cd', par=q, n=20); return q
def pencil(loc, rot, L=1.75):
    if 'pcl' not in M: flat('pcl', (.72, .40, .03), .42, .2, 9, .2); flat('pwood', (.62, .42, .24), .7, .3, 30, .4); flat('lead', (.03, .03, .035), .4); flat('eras', (.62, .22, .22), .8)
    q = null(loc, rot); cyl((0, 0, 0), .037, L, 'pcl', (0, 90, 0), .004, 6, q); cyl((L / 2 + .06, 0, 0), .036, .12, 'pwood', (0, 90, 0), .001, 16, q, .013); cyl((L / 2 + .135, 0, 0), .013, .035, 'lead', (0, 90, 0), 0, 12, q, .002); cyl((-L / 2 - .05, 0, 0), .039, .10, 'brass', (0, 90, 0), .006, 24, q); cyl((-L / 2 - .13, 0, 0), .035, .08, 'eras', (0, 90, 0), .012, 24, q); return q
def bar(w=.17, h=.62, d=.10, mat='cur', loc=(0, 0, 0), par=None):
    """the cursor: a rounded upright bar, origin at the middle"""
    o = slab(w, h, min(w, h) * .32, d, mat, min(w, d) * .30, 4, name='cursor', par=par); o.data.transform(Matrix.Translation((0, 0, -d / 2))); o.data.transform(Matrix.Rotation(rad(90), 4, 'X')); o.location = loc; return o

def cut(o, cutter):
    """subtract: the hole gets real walls"""
    m = o.modifiers.new('cut', 'BOOLEAN'); m.object = cutter; m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; o.modifiers.move(len(o.modifiers) - 1, 0); cutter.hide_render = True; cutter.hide_viewport = False; cutter.display_type = 'WIRE'
    for p in o.data.polygons: p.use_smooth = p.area < .25
def digits(s, size, mat, loc, rotz=0, par=None, gap=.03, depth=None, rx=90):
    """a year as four separate standing numbers, so each can pop up on its own; origin of every digit at its foot"""
    L, x = [], 0; bpy.context.view_layer.update(); r = null(loc, (0, 0, rotz), par=par)
    for c in s:
        q = null((0, 0, 0), par=r); o = text(c, size, mat, (0, 0, 0), (rx, 0, 0), depth or size * .30, size * .022, par=q, name='digit'); bpy.context.view_layer.update(); w = o.dimensions.x; q['w'] = w; q.location.x = x + w / 2; x += w + gap * size; L.append(q)
    for q in L: q.location.x -= (x - gap * size) / 2; q['x'] = q.location.x
    return L
def popup(L, t, t0, step=.07, dur=.42, h=0):
    for i, q in enumerate(L): u = (t - t0 - i * step) / dur; k = back(u, 2.2) if u > 0 else 0; q.scale = (max(1e-4, .55 + .45 * k) if u > 0 else 1e-4, max(1e-4, k), max(1e-4, k)); q.location.z = h

def fingerprints(p, W=720, H=1560, seed=4):
    """the grease of a day on a phone: a few prints with ridges and two swipes"""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); a = np.zeros((H, W), np.float32); g = np.random.default_rng(seed)
    for cx, cy, r, th in ((560, 965, 62, .7), (468, 1030, 58, .35), (585, 300, 56, .5)):
        u = (x - cx) * math.cos(th) + (y - cy) * math.sin(th); v = -(x - cx) * math.sin(th) + (y - cy) * math.cos(th); d = np.sqrt((u / r) ** 2 + (v / (r * 1.45)) ** 2); k = np.clip((1 - d) / .22, 0, 1); w = np.sqrt((u / 1.0) ** 2 + ((v + r * .25) / 1.35) ** 2) + 5 * np.sin(u / 23) + 4 * np.sin(v / 19); nz = np.asarray(Image.fromarray(g.integers(0, 255, (H // 26, W // 26), np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255; a = np.maximum(a, k * (.45 + .30 * np.sin(w * 2 * math.pi / 7.0)) * np.clip((nz - .22) * 2.2, 0, 1) * g.uniform(.55, .85))
    for x0, y0, x1, y1, w, s in ((470, 1120, 330, 520, 60, .55), (160, 1010, 250, 700, 48, .4)):
        L = math.hypot(x1 - x0, y1 - y0); t = ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / L ** 2; e = np.abs((x - x0) * (y1 - y0) - (y - y0) * (x1 - x0)) / L; a = np.maximum(a, s * np.clip(1 - e / w, 0, 1) ** .7 * np.clip(t / .1, 0, 1) * np.clip((1 - t) / .6, 0, 1) * (.6 + .4 * np.sin(e * .9 + 3 * t)))
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8)).save(p); return p
def softbox(P, N, C, w, h, power, dist=9.0, tilt=18, name='sbx'):
    """a window seen only in reflections: standing exactly where point P of a glass (normal N) mirrors it to camera C"""
    P, N, C = Vector(P), Vector(N).normalized(), Vector(C); d = (P - C).normalized(); r = d - 2 * d.dot(N) * N; emit(name, (1.0, .93, .82), power); bm = bmesh.new(); vs = [bm.verts.new((a * w / 2 + b * math.tan(rad(tilt)) * h / 2, b * h / 2, 0)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; bm.faces.new(vs); o = fin(bm, name, name, smooth=False) if 0 else fin(bm, name, name); o.location = P + r * dist; o.rotation_euler = (-r).to_track_quat('Z', 'Y').to_euler(); o.visible_camera = o.visible_diffuse = o.visible_shadow = o.visible_transmission = False; return o
