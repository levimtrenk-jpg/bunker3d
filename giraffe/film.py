# stand-up giraffe.  python3 film.py OUTDIR WIDTH SAMPLES JOB/NJOBS "shots" [still]     env THR LIMIT FRM FURK STEP
import os, sys, math, time; FD = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, FD)
import bpy, numpy as np; from mathutils import Vector, Matrix; import body as B; from body import *
E = os.environ.get; C = bpy.context; FPS = 30; FURK = float(E('FURK', '1')); RX = lambda a: Matrix.Rotation(math.radians(a), 3, 'X'); RY = lambda a: Matrix.Rotation(math.radians(a), 3, 'Y'); RZ = lambda a: Matrix.Rotation(math.radians(a), 3, 'Z')
bpy.ops.wm.read_factory_settings(use_empty=True); S = C.scene; M = {}
def mat(name, col=(.5, .5, .5), rough=.6, spec=.3, metal=0, attr=None, noise=None, bump=None, sheen=0, sss=0, coat=0, emit=None):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec; b.inputs['Metallic'].default_value = metal
    b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Coat Weight'].default_value = coat; src = None
    if sheen: b.inputs['Sheen Roughness'].default_value = .35; b.inputs['Sheen Tint'].default_value = (*[min(1, c * 3 + .1) for c in col], 1)
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.01, .004, .003); b.inputs['Subsurface Scale'].default_value = 1
    tc = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
    if attr: a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = attr; src = a.outputs['Color']; L(src, b.inputs['Base Color'])
    if noise:
        sc, amt, rv = noise; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = 6; L(tc, n.inputs['Vector']); h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Color'].default_value = (*col, 1)
        if src: L(src, h.inputs['Color'])
        r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .3; r.inputs['From Max'].default_value = .7; r.inputs['To Min'].default_value = 1 - amt; r.inputs['To Max'].default_value = 1 + amt; L(n.outputs['Fac'], r.inputs['Value']); L(r.outputs[0], h.inputs['Value']); L(h.outputs[0], b.inputs['Base Color'])
        q = nt.nodes.new('ShaderNodeMapRange'); q.inputs['From Min'].default_value = .3; q.inputs['From Max'].default_value = .7; q.inputs['To Min'].default_value = rough - rv; q.inputs['To Max'].default_value = rough + rv; L(n.outputs['Fac'], q.inputs['Value']); L(q.outputs[0], b.inputs['Roughness'])
    if bump:
        sc, st, ds = bump; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = 8; L(tc, n.inputs['Vector']); q = nt.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value = st; q.inputs['Distance'].default_value = ds; L(n.outputs['Fac'], q.inputs['Height']); L(q.outputs[0], b.inputs['Normal'])
    if emit: b.inputs['Emission Color'].default_value = (*emit[:3], 1); b.inputs['Emission Strength'].default_value = emit[3]
    M[name] = m; return m
def mats():
    mat('skin', attr='col', rough=.62, spec=.25, bump=(260, .35, .0015), noise=(60, .12, .08), sss=.08); mat('gum', (.36, .075, .07), .35, .4, sss=.3, bump=(120, .3, .002)); mat('tongue', (.30, .10, .15), .38, .4, sss=.3, bump=(300, .5, .002)); mat('teeth', (.80, .74, .60), .24, .45, sss=.12, noise=(70, .07, .05))
    h = D.materials.new('fur'); h.use_nodes = True; nt = h.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF']); p = nt.nodes.new('ShaderNodeBsdfHairPrincipled'); p.parametrization = 'COLOR'; a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'col'; nt.links.new(a.outputs['Color'], p.inputs['Color'])
    for k, v in (('Roughness', .42), ('Radial Roughness', .55), ('Random Color', .22), ('Random Roughness', .2)):
        if k in p.inputs: p.inputs[k].default_value = v
    nt.links.new(p.outputs[0], nt.nodes['Material Output'].inputs['Surface']); M['fur'] = h
    mat('hoof', (.040, .026, .018), .42, .35, noise=(40, .3, .12), bump=(90, .3, .002)); mat('lash', (.008, .006, .005), .5); mat('lid', attr='col', rough=.6, spec=.2, bump=(200, .4, .001))
    mat('frame', (.006, .006, .007), .22, .5, coat=.3); mat('metal', (.60, .60, .62), .30, .5, 1, noise=(30, .1, .1)); mat('dark', (.012, .012, .013), .48, .35, noise=(25, .3, .1), bump=(500, .2, .0006)); mat('blackmetal', (.018, .018, .019), .38, .4, .6, noise=(20, .3, .12)); mat('grille', (.42, .42, .44), .36, .5, 1)
    mat('velvet', (.27, .006, .010), .85, .15, sheen=.55, noise=(5, .22, .05), bump=(420, .25, .001)); mat('trim', (.55, .33, .07), .5, .3, .5, sheen=.2, bump=(300, .5, .002)); mat('stool', (.20, .085, .032), .5, .3, noise=(14, .35, .12), bump=(40, .2, .002)); mat('water', (.9, .95, 1), .02); 
    for n, col, ior in (('glass', (1, 1, 1), 1.45),): m = D.materials.new(n); m.use_nodes = True; nt = m.node_tree; g = nt.nodes.new('ShaderNodeBsdfGlass'); g.inputs['IOR'].default_value = ior; g.inputs['Roughness'].default_value = .01; nt.links.new(g.outputs[0], nt.nodes['Material Output'].inputs[0]); M[n] = m
    m = D.materials.new('lens'); m.use_nodes = True; nt = m.node_tree; t = nt.nodes.new('ShaderNodeBsdfTransparent'); g = nt.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .02; f = nt.nodes.new('ShaderNodeFresnel'); f.inputs['IOR'].default_value = 1.35; x = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(f.outputs[0], x.inputs[0]); nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(g.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], nt.nodes['Material Output'].inputs[0]); M['lens'] = m
    # eye: radius from the forward axis (local -Y) paints pupil, iris, limbus, white
    m = mat('eye', (.8, .78, .74), .06, .6, coat=1); nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new; tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], sx.inputs[0]); v = nt.nodes.new('ShaderNodeCombineXYZ'); L(sx.outputs[0], v.inputs[0]); L(sx.outputs[2], v.inputs[2]); ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L(v.outputs[0], ln.inputs[0]); r = nt.nodes.new('ShaderNodeValToRGB'); cr = r.color_ramp; L(ln.outputs['Value'], r.inputs[0]); cr.elements[0].position = 0; cr.elements[0].color = (.002, .002, .002, 1); cr.elements[1].position = 1; cr.elements[1].color = (.70, .62, .55, 1)
    for ps, c in ((.36, (.002, .002, .002)), (.385, (.16, .065, .016)), (.53, (.27, .11, .03)), (.62, (.05, .018, .008)), (.68, (.74, .69, .63))): e = cr.elements.new(ps); e.color = (*c, 1)
    L(r.outputs[0], b.inputs['Base Color'])
    m = mat('satin', (.02, .10, .42), .38, .4, sheen=.3, bump=(700, .2, .0004)); nt = m.node_tree; b = nt.nodes['Principled BSDF']; a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'col'; nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
    m = mat('boards', (.030, .024, .021), .34, .4); nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new; tc = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']; mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.pi / 2); L(tc, mp.inputs[0]); br = nt.nodes.new('ShaderNodeTexBrick'); L(mp.outputs[0], br.inputs['Vector'])
    for k, v in (('Color1', (.036, .028, .024, 1)), ('Color2', (.020, .016, .014, 1)), ('Mortar', (.002, .002, .002, 1)), ('Scale', 1.), ('Mortar Size', .004), ('Brick Width', 2.2), ('Row Height', .14)): br.inputs[k].default_value = v
    L(br.outputs['Color'], b.inputs['Base Color']); mg = nt.nodes.new('ShaderNodeMapping'); mg.inputs['Scale'].default_value = (60, 2.5, 1); L(tc, mg.inputs[0]); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1; n.inputs['Detail'].default_value = 8; L(mg.outputs[0], n.inputs['Vector']); rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = .20; rr.inputs['To Max'].default_value = .52; L(n.outputs['Fac'], rr.inputs['Value']); L(rr.outputs[0], b.inputs['Roughness'])
    ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; L(n.outputs['Fac'], ad.inputs[0]); ad.inputs[1].default_value = .12; iv = nt.nodes.new('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1; L(br.outputs['Fac'], iv.inputs[1]); L(iv.outputs[0], ad.inputs[2]); bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .5; bu.inputs['Distance'].default_value = .004; L(ad.outputs[0], bu.inputs['Height']); L(bu.outputs[0], b.inputs['Normal'])
    m = mat('bricks', (.05, .03, .025), .8, .2); nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new; tc = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']; mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (math.pi / 2, 0, 0); L(tc, mp.inputs[0]); br = nt.nodes.new('ShaderNodeTexBrick'); L(mp.outputs[0], br.inputs['Vector'])
    for k, v in (('Color1', (.19, .060, .032, 1)), ('Color2', (.085, .030, .020, 1)), ('Mortar', (.055, .048, .042, 1)), ('Scale', 1.), ('Mortar Size', .010), ('Mortar Smooth', .3), ('Brick Width', .25), ('Row Height', .083)): br.inputs[k].default_value = v
    L(br.outputs['Color'], b.inputs['Base Color']); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 45; n.inputs['Detail'].default_value = 8; L(tc, n.inputs['Vector']); iv = nt.nodes.new('ShaderNodeMath'); iv.operation = 'SUBTRACT'; L(n.outputs['Fac'], iv.inputs[0]); L(br.outputs['Fac'], iv.inputs[1]); bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .8; bu.inputs['Distance'].default_value = .012; L(iv.outputs[0], bu.inputs['Height']); L(bu.outputs[0], b.inputs['Normal'])
# ---------------------------------------------------------------- small mesh helpers
def tube(name, pts, r, m, seg=14, closed=False):
    c = D.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 5; c.use_fill_caps = True; s = c.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = closed
    for q, p in zip(s.points, pts): q.co = (*p, 1)
    c.materials.append(M[m]); o = D.objects.new(name, c); C.collection.objects.link(o); [setattr(s, 'use_smooth', True)]; return o
def lathe(name, prof, m, n=48):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); P = np.array(prof, float); v = np.stack([np.outer(P[:, 0], np.cos(a)), np.outer(P[:, 0], np.sin(a)), np.repeat(P[:, 1:2], n, 1)], -1).reshape(-1, 3); k = len(P); f = np.array([(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)]); o = mesh(name, v, f, [M[m]]); md = o.modifiers.new('e', 'EDGE_SPLIT'); md.split_angle = math.radians(40); return o
def rbox(name, size, m, bev=.01, loc=(0, 0, 0), rot=(0, 0, 0)):
    x, y, z = np.array(size) / 2; v = np.array([(a, b, c) for a in (-x, x) for b in (-y, y) for c in (-z, z)]); f = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); o = mesh(name, v, f, [M[m]]); b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 4; o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; o.modifiers.new('w', 'WEIGHTED_NORMAL'); return o
def sphere(name, r, m, n=48):
    th = np.linspace(0, np.pi, n // 2 + 1); return lathe(name, [(max(r * math.sin(a), 1e-5), -r * math.cos(a)) for a in th], m, n)
# ---------------------------------------------------------------- the comedian
HS = 1.14; HB = V3(0, -.06, 2.06)
def cached(key, fn):
    p = f'/tmp/gir_{key}.npz'
    if os.path.exists(p) and not E('FRESH'): z = np.load(p); return z['v'], z['f']
    v, f = fn(); np.savez(p, v=v, f=f); return v, f
class Giraffe:
    def __init__(s, q=1.0):
        s.hv, s.hf = cached('head', lambda: march(head_sdf, (-.135, -.535, -.292), (.135, .175, .30), .0032)); s.bv, s.bf = cached('body', lambda: march(body_sdf, (-.63, -.24, -.03), (.63, .25, 1.94), .0075)); s.bv = stretch(s.bv); g = np.random.default_rng(3)
        s.bc = Coat(s.bv, lambda p: .088 - .038 * ss(p[:, 2], 1.25, 2.0) - .030 * ss(np.abs(p[:, 0]), .25, .5) - .022 * (1 - ss(p[:, 2], .25, .75)), 11); s.hc = Coat(s.hv, lambda p: .034 + 0 * p[:, 0], 12); s.dyn = []
        hcol = head_col(s.hc, s.hv); ins = s.inside(s.hv); hcol[ins] = V3(.30, .055, .05); s.ho = mesh('head', s.hv, s.hf, [M['skin']], hcol); s.bo = mesh('body', s.bv, s.bf, [M['skin']], body_col(s.bc, s.bv)); s.bw = weights(s.bv)
        def skipH(p, n): x, y, z = p.T; m = np.abs(z - ZM(y)); return s.inside(p) | ((m < .0055) & (y < YC)) | (ell(np.c_[np.abs(x), y, z], (.082, -.115, .046), (.043, .046, .038)) < 0) | (ell(np.c_[np.abs(x), y, z], (.046, -.492, -.104), (.017, .026, .013)) < 0) | (z < -.262)
        Lh = lambda p: .0150 - .0075 * ss(-p[:, 1], .16, .40) + .006 * ss(p[:, 2], .18, .25); ch = lambda p: np.stack([.25 * np.sign(p[:, 0]) * (p[:, 2] < .12), .9 * np.ones(len(p)), np.where(p[:, 2] > .12, .9, -.35)], -1)
        s.hP, s.hQ = fur(s.hv, s.hf, int(260000 * FURK * q), 21, Lh, ch, skipH); s.hw = curves('hfur', s.hQ, [[.00042 / math.sqrt(FURK)]], head_col(s.hc, s.hP), M['fur'])
        Lb = lambda p: .021 - .004 * ss(np.abs(p[:, 0]), .3, .5) - .003 * (1 - ss(p[:, 2], .1, .6)); s.bP, s.bQ = fur(s.bv, s.bf, int(560000 * FURK * q), 22, Lb, lambda p: np.tile(V3(0, .12, -1), (len(p), 1)), lambda p, n: (p[:, 2] < .03) | (p[:, 2] > float(ST(1.915)))); s.bfw = weights(s.bP); s.bf_ = curves('bfur', s.bQ, [[.00062 / math.sqrt(FURK)]], body_col(s.bc, s.bP), M['fur'])
        # mane: stiff brown crest on the back of head and neck
        n = int(9000 * q); z = g.uniform(1.18, 2.24, n); yb = np.interp(z, [1.18, 1.30, 1.56, 1.92, 2.05, 2.24], [.165, .140, .092, .055, .06, .04]); hx = z > 1.93; P = np.stack([g.normal(0, .010, n), yb - .012, z], -1); P[hx] = np.stack([g.normal(0, .010, hx.sum()), .118 - .10 * ss(z[hx], 1.98, 2.24), (z[hx] - 1.93) * .85 - .12], -1); P[~hx] = stretch(P[~hx]); s.mh = hx; Lm = g.uniform(.035, .060, n); dr = np.stack([g.normal(0, .18, n), np.ones(n), np.full(n, .35)], -1); Q = np.stack([P + dr * Lm[:, None] * u + V3(0, 0, -1) * (Lm * .3 * u * u)[:, None] for u in (0, .34, .68, 1.)], 1); s.mP, s.mQ = P, Q; s.mw = weights(P); s.mo = curves('mane', Q, [[.0011]], np.tile(BROWN * .55, (n, 1)) * g.uniform(.6, 1.3, (n, 1)), M['fur'])
        s.build_mouth(); s.build_face(); s.build_wear()
    @staticmethod
    def inside(p): return (ell(p, (0, -.33, -.168), (.0615, .127, .062)) < 0) & (np.abs(p[:, 2] - ZM(p[:, 1])) < .0245)
    def build_mouth(s):
        s.tu, s.tl, Tu, Tl, Fu, Fl = [], [], [], [], [], []; th = np.linspace(-1.18, 1.18, 14); k = 7
        def tooth(c, a, w, h, up):
            u = np.linspace(-1, 1, k); gx, gz = np.meshgrid(u, u); r = (1 - np.clip(np.abs(gx), 0, 1) ** 4) ** .25; v = []; 
            for sd in (-1, 1): bul = .0042 * np.sqrt(np.clip(1 - gx ** 4, 0, 1)) * np.sqrt(np.clip(1 - .55 * np.clip(gz * (-1 if up else 1), 0, 1) ** 4, 0, 1)); v.append(np.stack([gx * w / 2 * (1 - .10 * np.clip(gz * (1 if up else -1), 0, 1)), sd * bul, gz * h / 2 * (1 - .16 * gx ** 4)], -1).reshape(-1, 3))
            v = np.concatenate(v); ca, sa = math.cos(a), math.sin(a); v = np.stack([v[:, 0] * ca - v[:, 1] * sa, v[:, 0] * sa + v[:, 1] * ca, v[:, 2]], -1) + c; q = np.arange(k * k).reshape(k, k); f = [(q[i, j], q[i, j + 1], q[i + 1, j + 1], q[i + 1, j]) for i in range(k - 1) for j in range(k - 1)]; f += [tuple(x + k * k for x in t[::-1]) for t in f]; ed = [*q[0, :], *q[1:, -1], *q[-1, -2::-1], *q[-2:0, 0]]; f += [(ed[i], ed[(i + 1) % len(ed)] , ed[(i + 1) % len(ed)] + k * k, ed[i] + k * k)[::-1] for i in range(len(ed))]; return v, np.array(f)
        for up, T, F in ((True, Tu, Fu), (False, Tl, Fl)):
            n0 = 0; rx, ry = (.054, .106) if up else (.047, .097)
            for i, a in enumerate(th):
                x, y = rx * math.sin(a), -.352 - ry * math.cos(a) * (1 if abs(a) < 9 else 1); cen = abs(a) / 1.2; w = (.0153 if up else .0140) * (1.12 - .22 * cen); h = (.032 if up else .026) * (1 - .15 * cen); z = ZM(y) + (.0085 if up else -.0085); tang = math.atan2(ry * math.sin(a), rx * math.cos(a)); v, f = tooth(V3(x, y, z), tang, w, h, up); T.append(v); F.append(f + n0); n0 += len(v)
        s.Tu, s.Tl = np.concatenate(Tu), np.concatenate(Tl); s.otu = mesh('tu', s.Tu, np.concatenate(Fu), [M['teeth']]); s.otl = mesh('tl', s.Tl, np.concatenate(Fl), [M['teeth']])
        for up, rx, ry, dz, T in ((1, .055, .106, .0225, 'gu'), (0, .048, .097, -.0205, 'gl_')):
            c = []; n = 40; an = np.linspace(-1.42, 1.42, n)
            for a in an: y = -.352 - ry * math.cos(a); p = V3(rx * math.sin(a), y, ZM(y) + dz); tg = V3(rx * math.cos(a), ry * math.sin(a), 0); tg /= np.linalg.norm(tg); o_ = V3(tg[1], -tg[0], 0); c.append([p + o_ * .0085 * math.cos(w) + V3(0, 0, .0095 * math.sin(w)) for w in np.linspace(0, 2 * np.pi, 12, endpoint=False)])
            v = np.array(c).reshape(-1, 3); fc = np.array([(i * 12 + j, i * 12 + (j + 1) % 12, (i + 1) * 12 + (j + 1) % 12, (i + 1) * 12 + j) for i in range(n - 1) for j in range(12)]); setattr(s, T, (mesh(T, v, fc, [M['gum']]), v))
        f = lambda p: smin(ell(p, (0, -.335, -.178), (.036, .100, .011)), ell(p, (0, -.24, -.166), (.036, .07, .018)), .02) + .003 * np.exp(-(p[..., 0] / .005) ** 2); s.To, ft = cached('tongue', lambda: march(f, (-.05, -.45, -.21), (.05, -.16, -.13), .0035)); s.oto = mesh('tongue', s.To, ft, [M['tongue']])
    def build_face(s):
        s.eyeC = [V3(k * .081, -.114, .050) for k in (1, -1)]; s.er = .0385; s.eyes = []; s.lids = []
        for c, k in zip(s.eyeC, (1, -1)):
            o = sphere('eye', 1.0, 'eye', 64); o.scale = (s.er * HS,) * 3; s.eyes.append(o)
            a, b = np.meshgrid(np.linspace(-1.75, 1.75, 40), np.linspace(0, 1, 14)); s.lg = (a, b); q = np.arange(a.size).reshape(a.shape); f = np.array([(q[i, j], q[i, j + 1], q[i + 1, j + 1], q[i + 1, j]) for i in range(13) for j in range(39)])
            for up in (1, -1): o = mesh('lid', np.zeros((a.size, 3)), f, [M['lid']], np.tile(TAN * .42 if up > 0 else TAN * .5, (a.size, 1))); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .003; m.offset = 1; s.lids.append((o, c, k, up))
        N2 = 48; s.lash = curves('lash', np.zeros((N2, 5, 3)) + np.arange(5)[None, :, None] * .001, [[.0019]], np.tile(V3(.01, .007, .005), (N2, 1)), M['lash'])
        # ears
        f = lambda p: smax(ell(p, (.085, 0, 0), (.100, .024, .046)), -ell(p, (.095, -.026, .0), (.085, .026, .034)), .010); v, t = cached('ear', lambda: march(f, (-.02, -.03, -.05), (.19, .03, .05), .0032)); s.ears = []; s.ev = v; inn = (ss(-v[:, 1], -.012, .004) * (np.abs(v[:, 2]) < .033) * (v[:, 0] > .02))[:, None]; col = (CREAM * .55 + TAN * .45) * (1 - inn) + V3(.50, .27, .19) * inn
        P, Q = fur(v, t, int(16000 * max(.5, FURK)), 31, lambda p: .010 + 0 * p[:, 0], lambda p: np.tile(V3(1, 0, -.15), (len(p), 1)), lambda p, n: (p[:, 1] < .002) & (np.abs(p[:, 2]) < .028) & (n[:, 1] < -.3) & (np.random.default_rng(1).random(len(p)) < .8)); s.eQ = Q
        for k in (1, -1): s.ears.append((mesh('ear', v, t if k > 0 else t[:, ::-1], [M['skin']], col), curves('earf', Q, [[.0005]], np.tile(CREAM * .5 + TAN * .5, (len(Q), 1)), M['fur']), k))
        # hooves
        def hf(p): q = p.copy(); q[..., 0] = np.abs(p[..., 0]); d = cone(q, (.018, 0, 0), (.026, -.006, -.075), .034, .040, (1, 1.12, 1)); d = smax(d, -p[..., 2] - .092, .006); d = smax(d, p[..., 2] - .012, .012); return smax(d, .0042 - q[..., 0] - .5 * np.clip(p[..., 1] - .02, 0, None), .004)
        v, t = cached('hoof', lambda: march(hf, (-.08, -.07, -.11), (.08, .07, .03), .004)); s.hoofs = {n: mesh('hoof', v, t, [M['hoof']]) for n in ('hol', 'hor', 'ftl', 'ftr')}
    def build_wear(s):
        s.wear = []; r, yy, zz, xx = .054, -.192, .064, .0790; fr = lambda k: [(k * xx + r * 1.04 * math.copysign(abs(math.cos(a)) ** .86, math.cos(a)), yy + .16 * abs(k * xx + r * math.cos(a)) ** 1 * .9 - .012, zz + r * .94 * math.copysign(abs(math.sin(a)) ** .86, math.sin(a))) for a in np.linspace(0, 2 * np.pi, 72, endpoint=False)]
        for k in (1, -1):
            p = fr(k); s.wear.append(tube('fr', p, .0058, 'frame', closed=True)); c = np.mean(p, 0); v = np.concatenate([[c + V3(0, -.006, 0)], *[np.array(p) * u + (c + V3(0, -.006 * (1 - u * u), 0)) * (1 - u) for u in (.33, .66, 1.)]]); n = 72; f = [(0, 1 + (j + 1) % n, 1 + j, 1 + j) for j in range(n)]; f = [(0, 1 + (j + 1) % n, 1 + j) for j in range(n)]; f2 = [(1 + i * n + j, 1 + i * n + (j + 1) % n, 1 + (i + 1) * n + (j + 1) % n, 1 + (i + 1) * n + j) for i in range(2) for j in range(n)]; f += [t for q in f2 for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))]; s.wear.append(mesh('lens', v, np.array(f), [M['lens']]))
            e = p[4]; s.wear.append(tube('tmp', [e, (k * .150, yy + .035, zz + .018), (k * .152, -.04, zz + .024), (k * .128, .045, zz + .02), (k * .120, .085, zz - .012)], .0046, 'frame'))
        s.wear.append(tube('brd', [(-.022, yy - .006, zz + .020), (-.011, yy - .014, zz + .030), (0, yy - .016, zz + .033), (.011, yy - .014, zz + .030), (.022, yy - .006, zz + .020)], .0056, 'frame'))
        def bow(p):
            q = p.copy(); q[..., 0] = np.abs(p[..., 0]); x, y, z = q[..., 0], q[..., 1], q[..., 2]; hh = .020 + .052 * ss(x, .012, .10); th = .013 + .012 * np.sin(np.clip(x / .125, 0, 1) * np.pi); fold = .0045 * np.cos(z / hh * 5.5) * np.exp(-x / .05); d = np.sqrt(((np.abs(z) / hh) ** 4 + (np.abs(y + fold) / th) ** 2.5) + 1e-9) ** .7 - 1; d = d * .014; d = smax(d, x - .125, .012); return smin(d, ell(p, (0, -.006, 0), (.021, .021, .026)), .003)
        v, t = cached('bow', lambda: march(bow, (-.14, -.05, -.09), (.14, .05, .09), .0032)); g = 1 - ss(np.hypot((v[:, 0] / .030 + .5 * (np.round(v[:, 2] / .026) % 2)) % 1 - .5, (v[:, 2] / .026 + .5) % 1 - .5), .17, .21); g = g * (np.abs(v[:, 0]) > .024); col = V3(.012, .075, .36) * (1 - g[:, None]) + V3(.82, .80, .74) * g[:, None]; s.bow = mesh('bow', v, t, [M['satin']], col)
        a = np.linspace(0, 2 * np.pi, 60, endpoint=False); b = np.linspace(-.016, .016, 5); v = np.array([(.112 * math.cos(u), .112 * math.sin(u), w) for w in b for u in a]); f = np.array([(i * 60 + j, i * 60 + (j + 1) % 60, (i + 1) * 60 + (j + 1) % 60, (i + 1) * 60 + j) for i in range(4) for j in range(60)]); s.band = mesh('band', v, f, [M['satin']], np.tile(V3(.012, .075, .36), (len(v), 1))); m = s.band.modifiers.new('s', 'SOLIDIFY'); m.thickness = .006
    # ------------------------------------------------ pose
    def pose(s, lean=0, sway=0, turn=0, ny=0, np_=0, nr=0, hy=0, hp=0, hr=0, hl=(.52, -.20, 1.05), hr_=(-.42, -.40, 1.12), el=(.6, .35, -.6), er=(-.6, .35, -.6), jaw=0, wide=0, lift=0, smile=.5, blink=0, look=(0, 0), brow=0, ear=(0, 0), hip=0, press=0, fv=0):
        A = {}; J = {n: (V3(*a), V3(*b)) for n, (a, b) in BN.items()}; Rp = np.array(RZ(turn) @ RY(sway) @ RX(-lean)); I = np.eye(3); P0 = V3(hip, 0, 0) + J['pel'][0]; A['pel'] = (np.array(RZ(turn * .3) @ RY(sway * .4)), J['pel'][0], P0); q = A['pel'][0] @ (J['pel'][1] - J['pel'][0]) + P0; A['che'] = (Rp, J['che'][0], q); q = Rp @ (J['che'][1] - J['che'][0]) + q; Rn = Rp
        for i, n in enumerate(('nk1', 'nk2', 'hd')): Rn = Rn @ np.array(RZ(ny / 3) @ RY(nr / 3) @ RX(-np_ / 3)); A[n] = (Rn, J[n][0], q); q = Rn @ (J[n][1] - J[n][0]) + q
        s.HR = Rn @ np.array(RZ(hy) @ RY(hr) @ RX(-hp)); s.HO = q
        al = lambda a, b: np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())
        for k, tg, pol in (('l', hl, el), ('r', hr_, er)):
            sh = A['che'][0] @ (J['ua' + k][0] - A['che'][1]) + A['che'][2]; L1, L2 = [np.linalg.norm(J[n + k][1] - J[n + k][0]) for n in ('ua', 'fa')]; d = V3(*tg) - sh; dl = min(np.linalg.norm(d), L1 + L2 - .004); u = d / np.linalg.norm(d); a = (L1 ** 2 - L2 ** 2 + dl ** 2) / (2 * dl); h = math.sqrt(max(0, L1 ** 2 - a * a)); po = V3(*pol); po = po - u * (po @ u); po /= np.linalg.norm(po); eb = sh + u * a + po * h; wr = sh + u * dl; f = wr - eb; f /= np.linalg.norm(f)
            A['ua' + k] = (al(J['ua' + k][1] - J['ua' + k][0], eb - sh), J['ua' + k][0], sh); R = al(J['fa' + k][1] - J['fa' + k][0], f); A['fa' + k] = (R, J['fa' + k][0], eb); hd = f * .75 + V3(0, -.35, .25); A['ho' + k] = (al(J['ho' + k][1] - J['ho' + k][0], hd), J['ho' + k][0], wr)
        for k in 'lr':
            for n in ('th', 'sh', 'ft'): A[n + k] = (np.eye(3), J[n + k][0], J[n + k][0])
            hj = A['pel'][0] @ (J['th' + k][0] - J['pel'][0]) + A['pel'][2]; an = J['sh' + k][1]; L1, L2 = [np.linalg.norm(J[n + k][1] - J[n + k][0]) for n in ('th', 'sh')]; d = an - hj; dl = min(np.linalg.norm(d), L1 + L2 - .002); u = d / np.linalg.norm(d); a = (L1 ** 2 - L2 ** 2 + dl ** 2) / (2 * dl); h = math.sqrt(max(0, L1 ** 2 - a * a)); po = V3(0, -1, 0); po = po - u * (po @ u); po /= np.linalg.norm(po); kn = hj + u * a + po * h; A['th' + k] = (al(J['th' + k][1] - J['th' + k][0], kn - hj), J['th' + k][0], hj); A['sh' + k] = (al(J['sh' + k][1] - J['sh' + k][0], an - kn), J['sh' + k][0], kn)
        s.A = A; T = [(A[n][0], A[n][2] - A[n][0] @ A[n][1]) for n in NAMES]
        def lbs(p, w):
            o = np.zeros_like(p)
            for i, (R, t) in enumerate(T):
                k = w[:, i] > 0
                if k.any(): o[k] += w[k, i][:, None] * (p[k] @ R.T + t)
            return o
        def setm(o, v): o.data.vertices.foreach_set('co', v.astype(np.float32).ravel()); o.data.update()
        def setc(o, Q): o.data.attributes['position'].data.foreach_set('vector', Q.astype(np.float32).ravel()); o.data.update_tag()
        def bones(Q, w): sh = Q.shape; return lbs(Q.reshape(-1, 3), np.repeat(w, sh[1], 0)).reshape(sh)
        setm(s.bo, lbs(s.bv, s.bw)); setc(s.bf_, bones(s.bQ, s.bfw)); HW = lambda p: (p * HS) @ s.HR.T + s.HO; face = dict(jaw=jaw, wide=wide, lift=lift, smile=smile, press=press, fv=fv)
        def bro(p): ax = np.abs(p[..., 0]); k = np.exp(-(((ax - .072) / .035) ** 2 + ((p[..., 1] + .11) / .05) ** 2 + ((p[..., 2] - .098) / .022) ** 2)); p = p.copy(); p[..., 2] += .012 * brow * k; return p
        FD_ = lambda p: HW(talk(bro(p), **face)); setm(s.ho, FD_(s.hv)); setc(s.hw, FD_(s.hQ)); m = bones(s.mQ, s.mw); m[s.mh] = HW(s.mQ[s.mh]); setc(s.mo, m)
        R = np.array(RX(jaw)); jw = lambda p: (p - HINGE) @ R.T + HINGE; setm(s.otu, HW(s.Tu)); setm(s.gu[0], HW(s.gu[1])); setm(s.gl_[0], HW(jw(s.gl_[1]))); setm(s.otl, HW(jw(s.Tl))); setm(s.oto, HW(jw(s.To) + V3(0, 0, .0004 * jaw)))
        Hm = Matrix.Translation(s.HO) @ Matrix(s.HR.tolist()).to_4x4() @ Matrix.Scale(HS, 4); la = []
        for o, c, k in zip(s.eyes, s.eyeC, (1, -1)): o.matrix_world = Hm @ Matrix.Translation(c) @ (RZ(k * 15 + look[0]) @ RX(-look[1] - 2)).to_4x4() @ Matrix.Scale(s.er, 4)
        a, b = s.lg
        for o, c, k, up in s.lids:
            ed = (33 + 8 * brow) * (1 - blink) - 14 * blink if up > 0 else -32 * (1 - blink) - 15 * blink; ph = np.radians(ed + (up * 82 - ed) * b); edge = ph - up * .30 * (np.abs(a) / 1.75) ** 2 * (1 - b); r = s.er * 1.035; v = np.stack([r * np.sin(a) * np.cos(edge), -r * np.cos(a) * np.cos(edge), r * np.sin(edge)], -1).reshape(-1, 3) @ np.array(RZ(k * 15)).T + c; setm(o, HW(v))
            if up > 0:
                aa = np.linspace(-1.35, 1.35, 24); e2 = np.radians(ed) - .30 * (np.abs(aa) / 1.75) ** 2; dr = np.stack([np.sin(aa) * np.cos(e2), -np.cos(aa) * np.cos(e2), np.sin(e2)], -1); out = np.stack([np.sin(aa * 1.15), -np.cos(aa), np.zeros(24)], -1); Ln = (.030 + .012 * np.clip(aa * k, 0, 1.3)); la.append(HW(np.stack([dr * r * 1.02 + (out * u + V3(0, 0, 1) * (.95 * u * u + .05 * u))[:] * Ln[:, None] for u in np.linspace(0, 1, 5)], 1).reshape(-1, 3) @ np.array(RZ(k * 15)).T + c).reshape(24, 5, 3))
        if E('DBG'): q = np.concatenate(la); print('lash', q.min((0, 1)), q.max((0, 1)), 'head', s.HO)
        setc(s.lash, np.concatenate(la)); [setattr(o, 'matrix_world', Hm) for o in s.wear]
        for (o, f, k), e in zip(s.ears, ear): m = Hm @ Matrix.Translation((k * .098, .045, .030)) @ (RY(-k * (14 + e)) @ RZ(-k * 12)).to_4x4() @ Matrix.Diagonal((k, 1, 1, 1)); o.matrix_world = m; f.matrix_world = m
        for n, o in s.hoofs.items(): R, a, t = A[n]; e = R @ (V3(*BN[n][1]) - a) * (.62 if n[0] == 'h' else .55) + t; dr = R @ (V3(*BN[n][1]) - V3(*BN[n][0])) if n[0] == 'h' else V3(0, 0, -1); o.matrix_world = Matrix.Translation(e) @ (Matrix(al(V3(0, 0, -1), dr).tolist()) if n[0] == 'h' else Matrix.Identity(3)).to_4x4() @ Matrix.Scale(1.12 if n[0] == 'h' else 1.22, 4)
        R, a, t = A['nk2']; q = R @ (V3(0, -.012, 1.90) - a) + t; Bm = Matrix.Translation(q) @ Matrix(R.tolist()).to_4x4(); s.band.matrix_world = Bm; s.bow.matrix_world = Bm @ Matrix.Translation((0, -.128, .0)) @ RX(-4).to_4x4()
# ---------------------------------------------------------------- the club
def curtain(name, x0, x1, y, h=4.6, seed=1, gather=0.):
    g = np.random.default_rng(seed); nx, nz = 520, 60; u = np.linspace(0, 1, nx); z = np.linspace(0, h, nz); U, Z = np.meshgrid(u, z); n = 9; ph = np.cumsum(g.uniform(.75, 1.3, n * 2)); ph = np.interp(U * n * 2, np.arange(n * 2 + 1), np.r_[0, ph]) * np.pi * .98; sp = 1 - Z / h; am = .085 + .035 * sp; f = np.sin(ph); Y = y + am * np.sign(f) * np.abs(f) ** .8 + .022 * np.sin(ph * 2.3 + 1.3) + .012 * np.sin(Z * 2.1 + U * 23); X = x0 + (x1 - x0) * U + .030 * np.sin(ph * 2) * (1) + .02 * sp * np.sin(U * 40 + seed); q = np.arange(nx * nz).reshape(nz, nx); f = np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], -1).reshape(-1, 4); v = np.stack([X, Y, Z + .015], -1).reshape(-1, 3); o = mesh(name, v, f, [M['velvet'], M['trim']]); mi = np.zeros(len(f), int); zc = v[f].mean(1)[:, 2]; mi[(zc > .10) & (zc < .19)] = 1; o.data.polygons.foreach_set('material_index', mi); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .012; return o
def light(kind, loc, tgt, power, col, size=.3, spot=30, blend=.4):
    l = D.lights.new('l', kind); l.energy = power; l.color = col; o = D.objects.new('l', l); C.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if kind == 'SPOT': l.spot_size = math.radians(spot); l.spot_blend = blend; l.shadow_soft_size = size
    else: l.size = size
    o.visible_camera = False; return o
def beam(a, b, r):
    m = D.materials.new('beam'); m.use_nodes = True; nt = m.node_tree; L = nt.links.new; t = nt.nodes.new('ShaderNodeBsdfTransparent'); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, .86, .68, 1); lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], sx.inputs[0])
    f = nt.nodes.new('ShaderNodeMath'); f.operation = 'SUBTRACT'; f.inputs[0].default_value = 1; L(lw.outputs['Facing'], f.inputs[1]); q = nt.nodes.new('ShaderNodeMath'); q.operation = 'POWER'; L(f.outputs[0], q.inputs[0]); q.inputs[1].default_value = 2.2; z = nt.nodes.new('ShaderNodeMapRange'); L(sx.outputs[2], z.inputs[0]); z.inputs['From Min'].default_value = 0; z.inputs['From Max'].default_value = 5.6; z.inputs['To Min'].default_value = 0; z.inputs['To Max'].default_value = .045; k = nt.nodes.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; L(q.outputs[0], k.inputs[0]); L(z.outputs[0], k.inputs[1]); L(k.outputs[0], e.inputs[1]); ad = nt.nodes.new('ShaderNodeAddShader'); L(t.outputs[0], ad.inputs[0]); L(e.outputs[0], ad.inputs[1]); L(ad.outputs[0], nt.nodes['Material Output'].inputs[0])
    an = np.linspace(0, 2 * np.pi, 96, endpoint=False); zs = np.linspace(.02, 1, 30); v = np.array([V3(*b) * (1 - u) + V3(*a) * u + V3(math.cos(w), math.sin(w), 0) * r * (1 - u) + V3(math.cos(w), math.sin(w), 0) * .02 for u in zs for w in an]); fc = np.array([(i * 96 + j, i * 96 + (j + 1) % 96, (i + 1) * 96 + (j + 1) % 96, (i + 1) * 96 + j) for i in range(29) for j in range(96)]); M['beam'] = m; o = mesh('beam', v, fc, [m]); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
def club():
    v = np.array([(-6, -5, 0), (6, -5, 0), (6, 3, 0), (-6, 3, 0)], float); mesh('floor', v, np.array([(0, 1, 2, 3)]), [M['boards']], smooth=False); v = np.array([(-6, 2.2, 0), (6, 2.2, 0), (6, 2.2, 6), (-6, 2.2, 6)], float); mesh('wall', v, np.array([(0, 1, 2, 3)]), [M['bricks']], smooth=False)
    curtain('cl', -3.7, -.42, 1.55, seed=1); curtain('cr', .42, 3.7, 1.55, seed=2)
    # mic on its stand, a little to her left so the face stays open
    X, Y, UP = .23, -.80, .10; lathe('base', [(.001, 0), (.150, 0), (.150, .012), (.143, .020), (.040, .026), (.020, .045), (.001, .045)], 'blackmetal').location = (X, Y, 0); tube('pole', [(X, Y, .03), (X, Y, 1.02)], .0125, 'blackmetal'); tube('pole2', [(X, Y, 1.0), (X, Y, 1.625 + UP)], .0085, 'metal'); lathe('clutch', [(.001, -.03), (.019, -.03), (.021, -.02), (.021, .02), (.017, .035), (.001, .035)], 'dark').location = (X, Y, 1.02)
    a, b = V3(X + .015, Y - .035, 1.605 + UP), V3(.055, -.735, 1.745 + UP); d = (b - a) / np.linalg.norm(b - a); R = Vector((0, 0, 1)).rotation_difference(Vector(d)).to_matrix().to_4x4()
    body = lathe('mic', [(.001, 0), (.0105, 0), (.0125, .01), (.0165, .125), (.0175, .150), (.0255, .160), (.0262, .172), (.001, .172)], 'dark'); body.matrix_world = Matrix.Translation(a) @ R; lathe('ring', [(.0266, .170), (.0285, .172), (.0285, .182), (.0266, .184)], 'metal').matrix_world = Matrix.Translation(a) @ R
    n = 26; sp = sphere('ball0', .0262, 'dark', 40); sp.matrix_world = Matrix.Translation(a + d * .194) @ R
    for i in range(n):
        for sg in (1, -1): t = np.linspace(-1.25, 1.35, 26); p = [(.0278 * math.cos(q) * math.cos(sg * q * 1.1 + i * 2 * np.pi / n), .0278 * math.cos(q) * math.sin(sg * q * 1.1 + i * 2 * np.pi / n), .0278 * math.sin(q)) for q in t]; tube('gr', p, .00062, 'grille').matrix_world = Matrix.Translation(a + d * .194) @ R
    lathe('clip', [(.0165, .045), (.0195, .045), (.0205, .075), (.0175, .075)], 'dark').matrix_world = Matrix.Translation(a) @ R; tube('cable', [tuple(a + (V3(X + .02, Y - .07, 1.5 + UP) - a) * u + V3(0, -.03 * math.sin(u * 3.1), 0)) for u in np.linspace(0, 1, 8)] + [(X + .02 + .014 * math.sin(z * 9), Y - .06 + .014 * math.cos(z * 9), z) for z in np.linspace(1.48 + UP, .06, 60)] + [(X + .05 + .5 * u, Y - .05 - .25 * math.sin(u * 4), .008) for u in np.linspace(0, 1.6, 30)], .0036, 'dark')
    # speaker on a tripod, floor monitor, stool with water
    def speaker(loc, rz, s=1.0):
        e = D.objects.new('sp', None); C.collection.objects.link(e); o = [rbox('cab', (.40, .36, .66), 'dark', .022), rbox('grl', (.35, .012, .60), 'blackmetal', .012, (0, -.184, 0))]
        for z, r in ((-.10, .150), (.205, .062)): c = lathe('cone', [(.001, .004), (r * .28, .004), (r * .32, -.012), (r * .85, .020), (r * .93, .030), (r, .024), (r * 1.07, .024), (r * 1.07, .0)], 'dark'); c.rotation_euler = (math.pi / 2, 0, 0); c.location = (0, -.192, z); o.append(c); k = lathe('rim', [(r * 1.05, 0), (r * 1.05, .034), (r * 1.13, .034), (r * 1.13, 0)], 'metal'); k.rotation_euler = (math.pi / 2, 0, 0); k.location = (0, -.190, z); o.append(k)
        for q in o: q.parent = e
        e.location = loc; e.rotation_euler = (0, 0, math.radians(rz)); e.scale = (s,) * 3; return e
    x, y = 1.02, .62; speaker((x, y, 1.62), -24); tube('st', [(x, y, .35), (x, y, 1.34)], .018, 'blackmetal')
    for k in range(3): q = math.radians(90 + 120 * k); tube('lg', [(x, y, .72), (x + .36 * math.cos(q), y + .36 * math.sin(q), .012)], .012, 'blackmetal')
    x, y = -.86, .28; lathe('seat', [(.001, .70), (.165, .70), (.172, .706), (.172, .730), (.160, .738), (.001, .736)], 'stool').location = (x, y, 0)
    for k in range(4): q = math.radians(45 + 90 * k); tube('sl', [(x + .10 * math.cos(q), y + .10 * math.sin(q), .70), (x + .185 * math.cos(q), y + .185 * math.sin(q), .01)], .0135, 'stool')
    tube('sr', [(x + .155 * math.cos(q), y + .155 * math.sin(q), .27) for q in np.linspace(0, 2 * np.pi, 40, endpoint=False)], .007, 'metal', closed=True); g = lathe('gl', [(.001, .0), (.030, .0), (.036, .125), (.0335, .125), (.028, .009), (.001, .009)], 'glass'); g.location = (x + .03, y - .03, .738); w = lathe('wt', [(.001, .0092), (.0279, .0092), (.0318, .082), (.001, .082)], 'glass'); w.location = (x + .03, y - .03, .738)
    # light: warm follow spot, violet and amber back light, red wash on the velvet
    light('SPOT', (-2.0, -5.2, 4.8), (0, -.15, 1.45), 1750, (1, .84, .64), .10, 26, .12); light('AREA', (2.6, -3.6, 2.2), (0, 0, 1.5), 22, (1, .80, .62), 1.6); light('SPOT', (2.2, 1.25, 4.3), (0, 0, 1.6), 620, (.62, .45, 1.), .15, 45, .5); light('SPOT', (-2.3, 1.2, 4.2), (0, 0, 1.6), 560, (1, .55, .25), .15, 45, .5)
    light('SPOT', (.25, -.7, 5.6), (0, -.15, 0), 900, (1, .90, .76), .04, 21, .06); beam((.25, -.7, 5.6), (0, -.15, 0), 1.04)
    for x in (-1.9, 1.9): light('SPOT', (x, -.4, 4.8), (x * .85, 1.5, 1.1), 420, (1, .34, .24), .3, 62, .9)
    light('SPOT', (0, 1.0, 4.6), (0, 2.2, 1.4), 90, (1, .6, .3), .2, 60, .8); w = D.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.010, .009, .014, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1
def cam(loc, tgt, lens, fs=4.0, roll=0):
    if not S.camera: c = D.cameras.new('c'); S.camera = D.objects.new('c', c); C.collection.objects.link(S.camera)
    o = S.camera; o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); c = o.data; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.lens = lens; c.clip_start = .02; c.dof.use_dof = True; c.dof.aperture_fstop = fs; return c
SHOTS = {}
def shot(f): SHOTS[f.__name__] = f; return f
@shot
def wide(G, t):
    """whole stage: she stands at the mic, one hoof on the stand"""
    G.pose(lean=2, sway=2, turn=-4, ny=2, np_=6, hy=0, hp=-10, hr=-5, jaw=11, lift=.7, smile=.9, wide=.35, look=(-2, -2), brow=.5, ear=(4, -8), hl=(.255, -.60, 1.22), hr_=(-.62, -.42, 1.42), el=(.7, .5, -.6), er=(-.5, .4, -.8)); c = cam((-.35, -6.6, 1.45), (.02, .1, 1.40), 62, 5.6); c.dof.focus_distance = 6.2
@shot
def close(G, t):
    """medium close up: face, glasses, bow tie, teeth"""
    G.pose(lean=2, sway=1, turn=-6, ny=3, np_=8, hy=1, hp=-13, hr=-7, jaw=13, lift=.9, smile=1., wide=.4, look=(-4, 0), brow=.8, ear=(6, -10), hl=(.255, -.60, 1.22), hr_=(-.52, -.50, 1.62), el=(.7, .5, -.6), er=(-.7, .3, -.7)); c = cam((-.42, -3.3, 1.98), (.0, -.15, 2.06), 74, 3.2); c.dof.focus_distance = 2.85
if __name__ == '__main__':
    out, W, smp, job, only = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], (sys.argv[5] if len(sys.argv) > 5 else '')
    if not only.startswith('talk') and int(job.split('/')[0]) >= len(only.split() or SHOTS) and len(sys.argv) > 6: sys.exit()
    os.makedirs(out, exist_ok=True); T0 = time.time(); mats(); G = Giraffe(); club(); print('built', round(time.time() - T0), 's', flush=True)
    r = S.render; r.engine = 'CYCLES'; r.resolution_x = W; r.resolution_y = W * 16 // 9; cy = S.cycles; cy.samples = smp; cy.use_adaptive_sampling = True; cy.adaptive_threshold = float(E('THR', '.03')); cy.use_denoising = True; cy.max_bounces = 7; cy.transparent_max_bounces = 12; cy.device = 'CPU'; r.use_persistent_data = False; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = float(E('EXPO', '0')); r.image_settings.file_format = 'PNG'
    S.cycles_curves.shape = 'RIBBONS'
    if only.startswith('talk'):
        import act; m = act.Mouth(); j_, n_ = map(int, job.split('/')); fr = [int(q) for q in only.split(':')[1].split(',')] if ':' in only else range(int(act.DUR * 30)); r.use_persistent_data = True
        for i in list(fr)[j_::n_]:
            if os.path.exists(f'{out}/f{i:04d}.png'): continue
            t = (i + .5) / 30; t1 = time.time(); G.pose(**act.pose(m, t)); l, g_, ln, fo = act.camera(t); c = cam(l, g_, ln, 4.0); c.dof.focus_distance = fo; C.view_layer.update(); r.filepath = f'{out}/f{i:04d}.png'; bpy.ops.render.render(write_still=True); print(i, round(time.time() - t1), 's', flush=True)
        sys.exit()
    names = [n for n in (only.split() or SHOTS)]; j_, n_ = map(int, job.split('/')); names = names[j_::n_]
    for n in names:
        if E('CROP'): r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = map(float, E('CROP').split(','))
        t1 = time.time(); SHOTS[n.split('@')[0]](G, 0.); C.view_layer.update(); r.filepath = f'{out}/{n}.png'; bpy.ops.render.render(write_still=True); print(n, round(time.time() - t1), 's', flush=True)
