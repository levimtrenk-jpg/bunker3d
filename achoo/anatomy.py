# glass head, brain, nerves, throat, lungs. everything in the man's size, relative to the middle of the brain; XHead scales it into a character
from base import *
def world(c=(.004, .022, .014), c2=(.028, .115, .066), k=1.0, amb=.35):
    """soft pine green studio: brighter in the middle of the picture"""
    w = D.worlds.new('gw'); look.S.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); n = NT(w); tc = n('ShaderNodeTexCoord'); mp = n('ShaderNodeVectorMath', operation='DISTANCE', i={1: (.5, .56, 0)}); n.link(tc.outputs['Window'], mp.inputs[0]); a = n('ShaderNodeBackground', i={'Strength': k}); n.link(n.mix(n.ramp(mp.outputs['Value'], .62, .02), c, c2), a.inputs[0])
    b = n('ShaderNodeBackground', i={'Color': (.55, .75, .68, 1), 'Strength': amb}); lp = n('ShaderNodeLightPath'); q = n('ShaderNodeMixShader'); n.link(lp.outputs['Is Camera Ray'], q.inputs[0]); n.link(b.outputs[0], q.inputs[1]); n.link(a.outputs[0], q.inputs[2]); o = n('ShaderNodeOutputWorld'); n.link(q.outputs[0], o.inputs[0])
def val(n, name, v=0.0): q = n('ShaderNodeValue'); q.name = name; q.outputs[0].default_value = v; return q.outputs[0]
def setv(m, name, v): M[m].node_tree.nodes[name].outputs[0].default_value = float(v)
def glass(name='shell', col=(.45, .85, .75), lo=.035, hi=.75, em=.5):
    """see-through skin: clear where it faces us, a bright rim, pores and folds still visible"""
    m, n = look.new(name); v = coord(n, 'rest'); lw = n('ShaderNodeLayerWeight', i={'Blend': .30}); f = n.ramp(lw.outputs['Facing'], .10, .98, lo, hi); bp = n('ShaderNodeBump', i={'Strength': .5, 'Distance': .0012}); n.link(n.noise(v, 260, 4, .6), bp.inputs['Height'])
    b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (*col, 1), 'Roughness': .30, 'Specular IOR Level': .5, 'Emission Color': (*col, 1), 'Emission Strength': em}); n.link(bp.outputs[0], b.inputs['Normal']); n.link(n.m('MULTIPLY', n.m('POWER', lw.outputs['Facing'], 2.5), em), b.inputs['Emission Strength']); t = n('ShaderNodeBsdfTransparent'); x = n('ShaderNodeMixShader'); ge = n('ShaderNodeNewGeometry')
    n.link(n.m('MULTIPLY', f, n.m('SUBTRACT', 1.0, n.m('MULTIPLY', ge.outputs['Backfacing'], .8))), x.inputs[0]); n.link(t.outputs[0], x.inputs[1]); n.link(b.outputs[0], x.inputs[2]); look.out(n, x.outputs[0], False); return m
def flesh(name, c0, c1, rough=.42, bump=.5, dist=.0008, sc=90, vein=0.0, wet=.5, sss=.15, em=None, vsc=26):
    """living tissue: colour drift, fine relief, small vessels, a wet film. value nodes: glow (0..1), and gx gy gz gr = where it glows"""
    m, n = look.new(name); v = coord(n, 'rest'); a = n.noise(v, sc * .35, 5, .62, .4); c = n.mix(n.ramp(a, .32, .68), c0, c1)
    if vein: vo = n('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE', i={'Scale': vsc}); wv = n('ShaderNodeVectorMath', operation='ADD'); nz = n('ShaderNodeTexNoise', i={'Scale': vsc * .8, 'Detail': 4}); n.link(v, nz.inputs['Vector']); mv = n('ShaderNodeVectorMath', operation='SCALE', i={'Scale': .8 / vsc}); n.link(nz.outputs['Color'], mv.inputs[0]); n.link(v, wv.inputs[0]); n.link(mv.outputs[0], wv.inputs[1]); n.link(wv.outputs[0], vo.inputs['Vector']); c = n.mix(n.m('MULTIPLY', n.m('MULTIPLY', n.ramp(vo.outputs['Distance'], .045, .006), n.ramp(n.noise(v, vsc * .4, 2), .42, .58)), vein), c, (.34, .015, .02))
    b = n('ShaderNodeBsdfPrincipled', i={'Specular IOR Level': .5, 'Coat Weight': wet, 'Coat Roughness': .16, 'Subsurface Weight': sss, 'Subsurface Radius': (1, .3, .2), 'Subsurface Scale': .006}); g = n.attr('groove'); c = n.mix(n.m('MULTIPLY', g, .75), c, tuple(q * .30 for q in c0)); n.link(c, b.inputs['Base Color']); n.link(n.ramp(n.noise(v, sc, 4), .3, .7, rough - .1, rough + .14), b.inputs['Roughness'])
    bp = n('ShaderNodeBump', i={'Strength': bump, 'Distance': dist}); n.link(n.m('ADD', n.noise(v, sc * 2.4, 5, .65), n.m('MULTIPLY', a, .8)), bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal'])
    ds = n('ShaderNodeVectorMath', operation='DISTANCE'); cb = n('ShaderNodeCombineXYZ'); [n.link(val(n, k), cb.inputs[i]) for i, k in enumerate(('gx', 'gy', 'gz'))]; n.link(n('ShaderNodeNewGeometry').outputs['Position'], ds.inputs[0]); n.link(cb.outputs[0], ds.inputs[1]); u = n.m('DIVIDE', ds.outputs['Value'], val(n, 'gr', .05)); e = n.m('MULTIPLY', n.m('EXPONENT', n.m('MULTIPLY', n.m('MULTIPLY', u, u), -1)), val(n, 'glow'))
    ci = b.inputs['Base Color'].links[0].from_socket; n.link(n.mix(n.m('MINIMUM', n.m('MULTIPLY', e, .9), .92), ci, tuple(.8 * q for q in (em or (1.0, .022, .006)))), b.inputs['Base Color']); b.inputs['Emission Color'].default_value = (*(em or (1.0, .022, .006)), 1); n.link(n.m('MULTIPLY', n.m('MULTIPLY', e, .55), n.m('SUBTRACT', 1.0, n.m('MULTIPLY', g, .7))), b.inputs['Emission Strength']); look.out(n, b.outputs[0], False); return m
def nerve(name, base, col, es=3.2, w=.010, dim=.25):
    """a nerve: pale sheath; light runs through it. value nodes: p0 (place of the pulse in metres), lit (how much of it stays lit behind the pulse), amp"""
    m, n = look.new(name); v = coord(n, 'rest'); al = n.attr('along'); d = n.m('SUBTRACT', al, val(n, 'p0', -1)); u = n.m('DIVIDE', d, w); pu = n.m('EXPONENT', n.m('MULTIPLY', n.m('MULTIPLY', u, u), -1)); tr = n.m('MULTIPLY', n.ramp(d, .004, -.004), val(n, 'lit', 0)); e = n.m('MULTIPLY', n.m('ADD', n.m('ADD', pu, n.m('MULTIPLY', tr, .35)), dim * .1), val(n, 'amp', 1.0))
    b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .4, 'Specular IOR Level': .5, 'Emission Color': (*col, 1)}); n.link(n.mix(n.ramp(n.noise(v, 300, 4, .6), .35, .65), base, tuple(x * .6 for x in base)), b.inputs['Base Color']); n.link(n.m('MULTIPLY', e, es), b.inputs['Emission Strength']); bp = n('ShaderNodeBump', i={'Strength': .5, 'Distance': .0004}); n.link(n.noise(v, 500, 3), bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); look.out(n, b.outputs[0], False); return m
def spline(P, n=60):
    from scipy.interpolate import CubicSpline
    P = np.asarray(P, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return CubicSpline(l, P)(np.linspace(0, l[-1], n)), np.linspace(0, l[-1], n)
def wire(name, P, r, mat, X=None, k=10, n=60, off=0.0):
    q, l = spline(P, n); r = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(r)), r) if np.ndim(r) else np.full(n, r); v, f = tube(q, r, k); al = np.r_[np.repeat(l + off, k), l[0] + off, l[-1] + off]; return poly(name, v if X is None else X(v), f, mat, rest=v, tags={'along': al}), l[-1]
def ico(s):
    import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=s, radius=1); v = np.array([q.co for q in bm.verts]); f = np.array([[q.index for q in p.verts] for p in bm.faces]); bm.free(); return v, f
def brain_mesh(sub=7):
    """two hemispheres with real folded gyri; returns v, f, groove depth"""
    d, f = ico(sub); s = np.sign(d[:, 0]) + (d[:, 0] == 0); w = d + .16 * np.stack([pn3(d * 2.6 + k * 9) for k in range(3)], -1) + s[:, None] * V(3.1, 0, 0); a = np.abs(pn3(w * 4.3)); b = np.abs(pn3(w * 5.6 + 5)); g = 1 - ss(a, .0, .20); g2 = (1 - ss(b, 0, .13)) * .75; gr = np.maximum(g, g2)
    fis = np.exp(-(d[:, 0] / .055) ** 2) * ss(d[:, 2], -.55, .05); syl = np.exp(-((d[:, 2] + .18 - .35 * (d[:, 1] + .2)) / .055) ** 2) * ss(np.abs(d[:, 0]), .45, .75) * ss(-d[:, 1], -.45, .0); gr = np.clip(np.maximum.reduce([gr, fis, syl * .9]), 0, 1)
    v = d * V(.066, .086, .058); v[:, 2] = np.where(v[:, 2] < 0, v[:, 2] * (.62 + .25 * np.exp(-((v[:, 1] + .02) / .03) ** 2)), v[:, 2]); v[:, 0] *= 1 + .06 * np.cos(v[:, 1] * 28); v = v * (1.0 + .012 * fb3(d * 3, 2) - .075 * gr - .16 * fis)[:, None]; return v, f, gr
def cerebellum(sub=6):
    d, f = ico(sub); w = d[:, 2] * 34 + 3 * fb3(d * 2, 2); gr = ss(np.abs(np.sin(w * .5)), .35, .0); mid = np.exp(-(d[:, 0] / .10) ** 2); return d * V(.050, .030, .026) * (1 - .06 * gr - .16 * mid)[:, None] + V(0, .052, -.047), f, gr
TG = [(.012, .004, -.052), (.024, -.022, -.055), (.024, -.052, -.048), (.016, -.082, -.056), (.010, -.103, -.074), (.007, -.113, -.090)]          # trigeminal nerve: brainstem -> nose
OP = [(.031, -.070, -.054), (.020, -.045, -.048), (.004, -.020, -.044), (.018, .010, -.034), (.022, .045, -.018), (.014, .074, -.006)]          # optic nerve: eye -> back of the brain
class XHead:
    KS = dict(man=1.0, boy=.885); OO = dict(man=(0, -.055, 1.785), boy=(0, -.045, 1.299))
    def __init__(s, who='boy', zlo=None, brain=True, shell=(.45, .85, .75), sub=7, throat=True):
        s.k = k = s.KS[who]; s.O = O = V(*s.OO[who]); s.X = lambda v: np.asarray(v, float) * k + O; rig = s.rig = hload.load_character(who, LIB); glass(col=shell); body = next(o for o in rig.children_recursive if o.name.endswith('.body')); [setattr(q, 'show_viewport', False) for q in body.modifiers if q.name == 'Hide covered' or q.name.startswith('Delete')]; bpy.context.view_layer.update(); a = verts(body); s.body = bake(body, 'shellm', 'shell', a[:, 2] > (zlo if zlo is not None else O[2] - .75 * k)); s.body.visible_shadow = False
        for o in rig.children_recursive:
            if not any(q in o.name for q in ('high-poly', 'teeth', 'tongue')): o.hide_render = True
            else: o.visible_shadow = False
        flesh('brain', (.62, .33, .27), (.80, .52, .42), .45, .5, .0007, 95, .35, .35, .2); flesh('stem', (.72, .52, .38), (.82, .66, .50), .45, .4, .0006, 120)
        if brain:
            v, f, g = brain_mesh(sub); s.br = poly('brain', s.X(v), f, 'brain', rest=v, tags={'groove': g}); v, f, g = cerebellum(sub - 1); poly('cereb', s.X(v), f, 'brain', rest=v, tags={'groove': g}); wire('bst', [(0, -.002, -.030), (0, .004, -.055), (0, .016, -.090), (0, .024, -.14), (0, .030, -.30)], [.013, .016, .011, .008, .008], 'stem', s.X, 20, 80)
        nerve('ntri', (.80, .70, .42), (.04, .34, 1.0)); nerve('nopt', (.82, .66, .42), (1.0, .42, .03)); s.lt = s.lo = 0
        for sd in (1, -1):
            m = V(sd, 1, 1); _, s.lt = wire('tri', V(*TG[::-1]).reshape(-1, 3) * m if False else np.array(TG[::-1]) * m, [.0010, .0015, .0021, .0030, .0036, .0034], 'ntri', s.X); _, s.lo = wire('opt', np.array(OP) * m, [.0032, .0034, .0032, .0028, .0024, .0016], 'nopt', s.X)
            g = np.random.default_rng(4); q, l = spline(np.array(TG[::-1]) * m, 60)
            for i in range(26): j = int(g.integers(0, 16)); e = q[j] + V(sd * g.uniform(-.004, .010), g.uniform(-.004, .022), g.uniform(-.012, .012)); wire('tw', [q[j], (q[j] + e) / 2 + g.normal(size=3) * .003, e], [.0008, .0005, .0002], 'ntri', s.X, 6, 14, l[j])
            for b in ([(.024, -.022, -.055), (.030, -.050, -.082), (.026, -.078, -.094), (.022, -.088, -.105)], [(.024, -.022, -.055), (.044, -.018, -.095), (.045, -.040, -.135), (.024, -.082, -.150)]): wire('trb', np.array(b) * m, [.003, .0022, .0014, .0006], 'stem', s.X, 8, 50)
        # the inside of the nose: three curled shelves on each side, floor and throat
        flesh('mucosa', (.62, .16, .13), (.80, .30, .24), .30, .5, .0007, 70, .5, .8, .2)
        for sd in (1, -1):
            for z, y0, y1, r in ((-.092, -.095, -.032, .0062), (-.078, -.090, -.030, .0054), (-.064, -.076, -.034, .0040)):
                P, _ = spline([(sd * .011, y0, z), (sd * .013, (y0 + y1) / 2, z + .003), (sd * .012, y1, z - .001)], 30); v, f = tube(P, r * np.sin(np.linspace(.35, 2.9, 30)) ** .5, 14); v = v * V(.62, 1, 1) + V(sd * .012 * .38, 0, 0); poly('conc', s.X(v), f, 'mucosa', rest=v)
        if throat: glass('tubes', (1.0, .45, .36), .22, .85, .35); s.TH, _ = spline([(0, -.030, -.074), (0, -.006, -.088), (0, .002, -.120), (0, .000, -.160), (0, -.012, -.200), (0, -.020, -.235), (0, -.016, -.36)], 120); s.thr = np.interp(np.linspace(0, 1, 120), [0, .1, .3, .5, .56, .62, 1], [.010, .013, .012, .010, .0085, .0095, .0095]) * (1 + .05 * np.sin(np.linspace(0, 1, 120) * 160) * (np.linspace(0, 1, 120) > .6)); v, f = tube(s.TH, s.thr, 32, False); s.tube = poly('thr', s.X(v), f, 'tubes', rest=v)
    def glow(s, mat, p, r, k): p = s.X(p); [setv(mat, a, b) for a, b in zip(('gx', 'gy', 'gz', 'gr', 'glow'), (*p, r * s.k, k))]
def motes(n, c, r, size=.0006, seed=1, col=(.7, 1.0, .85), es=.6):
    emit('mote', col, es); g = np.random.default_rng(seed); S0 = sphere(6, 4); v, f = merge([(S0[0] * size * g.uniform(.4, 1.6) + V(*c) + g.uniform(-1, 1, 3) * r, S0[1]) for _ in range(n)]); o = poly('motes', v, f, 'mote'); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o
def halo(name, p, r, col, k, cam_):
    """soft round glow that faces the camera"""
    if name not in M:
        m, n = look.new(name); uv = n('ShaderNodeTexCoord').outputs['UV']; d = n('ShaderNodeVectorMath', operation='DISTANCE', i={1: (.5, .5, 0)}); n.link(uv, d.inputs[0]); a = n.m('POWER', n.ramp(d.outputs['Value'], .5, .0), 2.6); e = n('ShaderNodeEmission', i={'Color': (*col, 1)}); n.link(n.m('MULTIPLY', a, val(n, 'k', k)), e.inputs['Strength']); t = n('ShaderNodeBsdfTransparent'); x = n('ShaderNodeAddShader'); n.link(t.outputs[0], x.inputs[0]); n.link(e.outputs[0], x.inputs[1]); look.out(n, x.outputs[0], False)
    o = poly('halo', [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], np.array([[0, 1, 2, 3]]), name, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; aim(o, p, r, cam_); return o
def aim(o, p, r, cam_): d = Vector(cam_) - Vector(p); o.location = p; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.scale = (max(r, 1e-5),) * 3
