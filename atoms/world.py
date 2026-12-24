# the atomic world: crystal floor, xenon atoms, a needle built atom by atom, haze. 1 unit = radius of a nickel atom
import sys, os, math, random; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'manhole')]
import numpy as np, bpy, lib as L, bake
from mathutils import Vector as V, Matrix as M
D = bpy.data; HD = os.path.join(HERE, '..', 'manhole', 'assets', 'hdri', 'aarfontein_dusk_1k.hdr'); HAZE = (.010, .034, .036); XR = 1.45; XZ = math.sqrt((1 + XR) ** 2 - 2)
def world(st=.55, rot=110, haze=HAZE):
    """reflections and fill from a real evening sky, but the camera sees only coloured haze"""
    L.hdri(HD, st, rot, .85); w = L.S.world; n = L.NT(w); out = [q for q in n.n if q.type == 'OUTPUT_WORLD'][0]; bg = [q for q in n.n if q.type == 'BACKGROUND'][0]
    z = n('ShaderNodeSeparateXYZ', i={0: n('ShaderNodeTexCoord').outputs['Window']}).outputs[1]; xw = n('ShaderNodeSeparateXYZ', i={0: n('ShaderNodeTexCoord').outputs['Window']}).outputs[0]; c = n.mix(n.ramp(z, .30, 1.0), tuple(q * 1.5 for q in haze), tuple(q * .22 for q in haze)); wg = n.m('MULTIPLY', n.ramp(xw, .75, -.1), n.ramp(n.m('ABSOLUTE', n.m('SUBTRACT', z, .55)), .42, .0)); c = n.mix(n.m('MULTIPLY', wg, .55), c, (.085, .050, .020)); b2 = n('ShaderNodeBackground', i={'Color': c}); mx = n('ShaderNodeMixShader', i={0: n('ShaderNodeLightPath').outputs[0]}); n.l.new(bg.outputs[0], mx.inputs[1]); n.l.new(b2.outputs[0], mx.inputs[2]); n.l.new(mx.outputs[0], out.inputs[0])
def finish(n, b, near=40, far=150, haze=HAZE):
    """depth haze on top of a principled shader"""
    d = n('ShaderNodeCameraData').outputs['View Distance']; e = n('ShaderNodeEmission', i={'Color': haze}); mx = n('ShaderNodeMixShader', i={0: n.m('MULTIPLY', n.ramp(d, near, far), .97)}); n.l.new(b.outputs[0], mx.inputs[1]); n.l.new(e.outputs[0], mx.inputs[2]); o = [q for q in n.n if q.type == 'OUTPUT_MATERIAL'][0]; n.l.new(mx.outputs[0], o.inputs[0])
def skin(n, img, o):
    """the three baked channels, looked up by direction from the atom's centre"""
    x = n('ShaderNodeSeparateXYZ', i={0: n('ShaderNodeVectorMath', operation='NORMALIZE', i={0: o}).outputs[0]}); u = n.m('ADD', n.m('DIVIDE', n.m('ARCTAN2', x.outputs[1], x.outputs[0]), 2 * math.pi), .5); v = n.m('ADD', n.m('DIVIDE', n.m('ARCSINE', x.outputs[2]), math.pi), .5); t = n('ShaderNodeTexImage', interpolation='Linear'); t.image = img; n.l.new(n('ShaderNodeCombineXYZ', i={0: u, 1: v, 2: 0.0}).outputs[0], t.inputs[0]); c = n('ShaderNodeSeparateColor', i={0: t.outputs[0]}); return c.outputs[0], c.outputs[1], c.outputs[2]
def atom_mat(name, col, col2, rough=.34, metal=.75, near=40, far=150, rim=(.10, .55, .62), rimk=.35, wave=False, grain=1.0):
    """an atom you could touch: satin metal under a thin electron haze. attributes per atom: rnd (0-1), glow, wv (standing wave)"""
    m, n = L.new(name); o = n.obj(); ia = lambda a: n('ShaderNodeAttribute', attribute_name=a, attribute_type='INSTANCER').outputs['Fac']; r = ia('rnd'); sep = skin(n, bake.metal(), o); big, fine, h = sep
    c = n.mix(n.ramp(big, .32, .68), col, col2); c = n.mix(n.m('MULTIPLY', r, .55), c, tuple(q * .42 for q in col)); c = n.mix(n.m('MULTIPLY', n.ramp(fine, .56, .74), .5), c, tuple(q * .22 for q in col)); fc = n('ShaderNodeLayerWeight', i={'Blend': .35}).outputs['Facing']; edge = n.ramp(fc, .45, 1.0)
    es = n.m('MULTIPLY', edge, rimk * .4); ec = rim
    if wave: wv = ia('wv'); es = n.m('ADD', es, n.m('MULTIPLY', n.m('MULTIPLY', wv, wv), n.ramp(n('ShaderNodeSeparateXYZ', i={0: n('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2], .1, 1.0))); ec = n.mix(n.ramp(wv, .2, 1.1), rim, (.08, .85, .62))
    b = L.bsdf(n, col=c, rough=n.m('ADD', n.ramp(fine, .3, .7, rough - .08, rough + .14), n.m('MULTIPLY', n.ramp(big, .5, .7), .10)), metal=metal, spec=.5, n=n.bump(h, .30 * grain, .06), ec=ec, es=es); finish(n, b, near, far); return m
def xenon_mat(name='xe', col=(.80, .13, .006), near=60, far=220, k=1.0):
    """a xenon atom: glowing amber core seen through a cloudy shell with drifting swirls"""
    m, n = L.new(name); o = n.obj(); ia = lambda a: n('ShaderNodeAttribute', attribute_name=a, attribute_type='INSTANCER').outputs['Fac']; sw, fi, hx = skin(n, bake.xenon(), o); fc = n('ShaderNodeLayerWeight', i={'Blend': .5}).outputs['Facing']; core = n.ramp(fc, .85, .0); g = ia('glow')
    es = n.m('MULTIPLY', n.m('MULTIPLY', n.m('ADD', .12, n.m('MULTIPLY', core, .75)), n.ramp(sw, .25, .75, .5, 1.1)), n.m('MULTIPLY', g, k)); ec = n.mix(core, (1.0, .07, .002), (1.0, .26, .018)); b = L.bsdf(n, col=n.mix(n.ramp(sw, .35, .65), tuple(q * .35 for q in col), col), rough=n.ramp(fi, .3, .7, .20, .40), metal=0.0, spec=.6, coat=.25, coatr=.12, n=n.bump(hx, .22, .10), ec=ec, es=es); finish(n, b, near, far); return m
def cloud(name, objs_pts, at, sphere_r, mat, res=4):
    """thousands of atoms as instances on points. at = dict of per-atom values (sc = size). returns the point object: move its vertices to move atoms"""
    P = np.asarray(objs_pts, np.float32).reshape(-1, 3); me = D.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.ravel()); at = dict(at); at.setdefault('sc', np.ones(len(P))); at.setdefault('rnd', np.random.default_rng(len(P)).random(len(P))); at.setdefault('glow', np.ones(len(P))); at.setdefault('wv', np.zeros(len(P)))
    for a, v in at.items(): q = me.attributes.new(a, 'FLOAT', 'POINT'); q.data.foreach_set('value', np.asarray(v, np.float32))
    o = D.objects.new(name, me); L.S.collection.objects.link(o); import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=res, radius=sphere_r); s = D.meshes.new(name + '_s'); bm.to_mesh(s); bm.free(); s.polygons.foreach_set('use_smooth', np.ones(len(s.polygons), bool)); s.materials.append(mat); so = D.objects.new(name + '_s', s)
    g = D.node_groups.new(name, 'GeometryNodeTree'); g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); N = g.nodes; i, u = N.new('NodeGroupInput'), N.new('NodeGroupOutput'); ip = N.new('GeometryNodeInstanceOnPoints'); oi = N.new('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = so; oi.inputs['As Instance'].default_value = True; na = N.new('GeometryNodeInputNamedAttribute'); na.data_type = 'FLOAT'; na.inputs[0].default_value = 'sc'
    rt = N.new('FunctionNodeRandomValue'); rt.data_type = 'FLOAT_VECTOR'; rt.inputs[1].default_value = (6.28, 6.28, 6.28); eu = N.new('FunctionNodeEulerToRotation'); l = g.links.new; l(i.outputs[0], ip.inputs['Points']); l(oi.outputs['Geometry'], ip.inputs['Instance']); l(na.outputs[0], ip.inputs['Scale']); l([q for q in rt.outputs if q.type == 'VECTOR'][0], eu.inputs[0]); l(eu.outputs[0], ip.inputs['Rotation']); l(ip.outputs[0], u.inputs[0]); md = o.modifiers.new('i', 'NODES'); md.node_group = g; return o
def setpts(o, P, **at):
    me = o.data; me.vertices.foreach_set('co', np.asarray(P, np.float32).ravel())
    for a, v in at.items(): me.attributes[a].data.foreach_set('value', np.asarray(v, np.float32))
    me.update()
def lattice(nx=46, ny0=-24, ny1=80, seed=3, holes=10, steps=True, keep=lambda x, y: False):
    """square nickel face, two layers, a few missing atoms and one-atom-high terraces far away"""
    r = np.random.default_rng(seed); P = []
    for k in range(3):
        o = k % 2; x, y = np.meshgrid(np.arange(-nx, nx + 1) * 2.0 + o, np.arange(ny0 // 2, ny1 // 2) * 2.0 + o); q = np.stack([x.ravel(), y.ravel(), np.full(x.size, -k * math.sqrt(2))], -1); P.append(q)
    top = P[0]; bad = set()
    while len(bad) < holes:
        i = int(r.integers(len(top)))
        if not keep(*top[i, :2]): bad.add(i)
    P[0] = np.delete(top, list(bad), 0)
    if steps:
        e = lambda x: 34 + 7 * np.sin(x * .09 + 1) + 3 * np.sin(x * .31); x, y = np.meshgrid(np.arange(-nx, nx) * 2.0 + 1, np.arange(0, ny1 // 2) * 2.0 + 1); q = np.stack([x.ravel(), y.ravel(), np.full(x.size, math.sqrt(2))], -1); q = q[q[:, 1] > np.round(e(q[:, 0]) / 2) * 2]; P.append(q); q2 = q + [1, 1, math.sqrt(2)]; P.append(q2[q2[:, 1] > np.round(e(q2[:, 0] * .8 + 30) / 2) * 2 + 16])
    return np.vstack(P)
def waves(P, src, k=.80, amp=1.0, decay=.05):
    """electron standing waves round every adatom, as the real microscope shows them"""
    w = np.zeros(len(P))
    for s in src: d = np.hypot(P[:, 0] - s[0], P[:, 1] - s[1]); w += np.cos(k * d) * np.exp(-decay * d) / np.sqrt(1 + .35 * d)
    return np.clip(w * amp, 0, 1.4)
def tip(h=46, seed=5, blunt=0.0, prof=None):
    """tungsten needle end: stacked layers down to one single atom. returns points (apex at z = 0) and layer number"""
    r = np.random.default_rng(seed); P, K = [], []; prof = prof or (lambda z: .05 + .62 * z ** .92 if z < 14 else .05 + .62 * 14 ** .92 + (z - 14) * .34)
    for k in range(int(h / math.sqrt(2))):
        z = k * math.sqrt(2); R = prof(z); o = k % 2; m = int(R / 2) + 2; g = np.arange(-m, m + 1) * 2.0 + o; x, y = np.meshgrid(g, g); d = np.hypot(x, y); lim = R + .9 * (np.sin(3 * np.arctan2(y, x) + z * .25) + r.normal(0, .5, x.shape)) * min(1, z / 8); s = (d <= np.maximum(lim, 0)) & (d > R - 6.5); q = np.stack([x[s], y[s], np.full(s.sum(), z)], -1); P.append(q); K.append(np.full(len(q), k))
    P[0] = np.array([[0, 0, 0.0]]); K[0] = np.array([0]); P[1] = np.array([[a, b, math.sqrt(2)] for a in (-1, 1) for b in (-1, 1)]); K[1] = np.ones(4); return np.vstack(P), np.concatenate(K)
GLY = {'D': ['1110', '1001', '1001', '1001', '1110'], 'A': ['0110', '1001', '1111', '1001', '1001'], 'N': ['1001', '1101', '1011', '1001', '1001'], 'ד': ['11111', '00010', '00010', '00010', '00010'], 'נ': ['011', '001', '001', '001', '111'], 'י': ['1', '1', '0', '0', '0'], 'I': ['111', '010', '010', '010', '111'], 'B': ['1110', '1001', '1110', '1001', '1110'], 'M': ['10001', '11011', '10101', '10001', '10001']}
def word(w, pitch=4.0, rtl=True, gap=1):
    """atom sites (odd,odd hollows) that spell a word, centred on the origin, readable from -y"""
    c = 0; P = []; seq = w[::-1] if rtl and not w.isascii() else w
    for ch in seq:
        g = GLY[ch]
        for j, row in enumerate(g): P += [((c + i) * pitch, (len(g) - 1 - j) * pitch) for i, q in enumerate(row) if q == '1']
        c += len(g[0]) + gap
    P = np.array(P, float); P -= [np.round((P[:, 0].min() + P[:, 0].max()) / 4) * 2 - 1, np.round((P[:, 1].min() + P[:, 1].max()) / 4) * 2 - 1]; return np.c_[P, np.full(len(P), XZ)]
NI = dict(col=(.030, .20, .135), col2=(.055, .33, .24)); W_ = dict(col=(.42, .42, .43), col2=(.66, .65, .63))
