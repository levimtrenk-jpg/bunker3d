# materials, light, sea and render settings for the anglerfish film (bpy 5.3, Cycles CPU)
import bpy, numpy as np, math, os
from mathutils import Vector
D, S, M = bpy.data, None, {}
FOG = (0.0035, 0.050, 0.075)
def reset():
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; M.clear(); return S
class NT:
    def __init__(s, m): s.t = m.node_tree; s.n = s.t.nodes; s.l = s.t.links
    def __call__(s, ty, **k):
        q = s.n.new(ty); inp = k.pop('i', {}); [setattr(q, a, b) for a, b in k.items()]
        for a, b in inp.items():
            if isinstance(b, bpy.types.NodeSocket): s.l.new(b, q.inputs[a])
            else: q.inputs[a].default_value = b
        return q
    def link(s, a, b): s.l.new(a, b)
    def m(s, op, a, b=0.0, c=None, clamp=False):
        q = s('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b) + (() if c is None else (c,))):
            if isinstance(v, bpy.types.NodeSocket): s.l.new(v, q.inputs[i])
            else: q.inputs[i].default_value = v
        return q.outputs[0]
    def mix(s, f, a, b, ty='RGBA', blend='MIX'):
        q = s('ShaderNodeMix', data_type=ty); 
        if ty == 'RGBA': q.blend_type = blend
        o = {'RGBA': (6, 7, 2), 'FLOAT': (2, 3, 0)}[ty]
        for i, v in ((0, f), (o[0], a), (o[1], b)):
            if isinstance(v, bpy.types.NodeSocket): s.l.new(v, q.inputs[i])
            else: q.inputs[i].default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 else v
        return q.outputs[o[2]]
    def ramp(s, f, a, b, c0=0.0, c1=1.0):
        q = s('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP', i={'From Min': a, 'From Max': b, 'To Min': c0, 'To Max': c1}); s.l.new(f, q.inputs[0]); return q.outputs[0]
    def noise(s, v, sc, det=4, rough=.55, dist=0.0):
        q = s('ShaderNodeTexNoise', i={'Scale': sc, 'Detail': det, 'Roughness': rough, 'Distortion': dist}); s.l.new(v, q.inputs['Vector']); return q.outputs[0]
    def attr(s, n, vec=False): q = s('ShaderNodeAttribute', attribute_name=n); return q.outputs['Vector' if vec else 'Fac']
def new(name):
    m = D.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); M[name] = m; return m, NT(m)
def out(n, sh, fog=True, near=7.0, far=30.0):
    """depth haze: the sea colour takes over with distance (camera rays only), so far things sink into the dark"""
    o = n('ShaderNodeOutputMaterial')
    if not fog: n.link(sh, o.inputs[0]); return o
    lp = n('ShaderNodeLightPath'); cd = n('ShaderNodeCameraData'); f = n.m('MULTIPLY', n.ramp(cd.outputs['View Distance'], near, far, 0, .97), lp.outputs['Is Camera Ray'])
    e = n('ShaderNodeEmission', i={'Color': (*FOG, 1), 'Strength': 1.0}); q = n('ShaderNodeMixShader'); n.link(f, q.inputs[0]); n.link(sh, q.inputs[1]); n.link(e.outputs[0], q.inputs[2]); n.link(q.outputs[0], o.inputs[0]); return o
def skin(name='skin', free=False, veins=1.0, xr_=False, only=None):
    """one shader for both fish: brown-black hide for her, thin pink veined skin for him, an inflamed red band where they meet"""
    m, n = new(name); v = n.attr('rest', True); pk, rd, mo = n.attr('pink'), n.attr('red'), n.attr('mouth')
    if only is not None: q = n('ShaderNodeValue'); q.outputs[0].default_value = only; pk = q.outputs[0]          # all hide (0) or all his skin (1): Cycles drops the other half, twice as fast and the same picture
    # --- her hide
    a = n.attr('na'); b = n.attr('nb'); c = n.noise(v, 34, 3, .6)
    hide = n.mix(n.ramp(a, .38, .64), (.0100, .0050, .0048), (.050, .0165, .0110)); hide = n.mix(n.ramp(b, .48, .72), hide, (.092, .032, .019)); hide = n.mix(n.m('MULTIPLY', n.ramp(n.attr('nc'), .56, .74), .55), hide, (.026, .032, .036))
    hide = n.mix(n.m('MULTIPLY', n.ramp(c, .56, .70), .40), hide, (.17, .085, .055)); hide = n.mix(n.m('MULTIPLY', n.ramp(c, .44, .32), .6), hide, (.006, .003, .003))
    spk = n('ShaderNodeTexVoronoi', feature='F1', i={'Scale': 41.0}); n.link(v, spk.inputs['Vector']); hide = n.mix(n.m('MULTIPLY', n.ramp(spk.outputs['Distance'], .17, .08), n.ramp(b, .50, .60)), hide, (.30, .20, .145))
    pt = n.attr('cav'); hide = n.mix(n.m('MULTIPLY', pt, .85), hide, (.0045, .002, .002))
    # --- his skin
    p1 = n.attr('np'); base = (n.mix(n.ramp(p1, .35, .68), (.40, .130, .095), (.70, .375, .285)) if not free else n.mix(n.ramp(p1, .35, .68), (.155, .046, .040), (.41, .175, .135)))
    if free: base = n.mix(n.m('MULTIPLY', n.ramp(n.attr('nc'), .47, .60), .72), base, (.060, .020, .018)); base = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, 30, 3, .65), .56, .66), .5), base, (.52, .30, .24))
    base = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, 46 if not free else 26, 2, .6), 
        .50, .70), .55), base, (.30, .062, .046))
    w = n('ShaderNodeCombineXYZ'); [n.link(n.attr(k), w.inputs[i]) for i, k in enumerate(('w0', 'w1', 'w2'))]
    vo = n('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE', i={'Scale': 10.0 if not free else 5.5, 'Randomness': 1.0}); n.link(w.outputs[0], vo.inputs['Vector'])
    thin = n.m('MULTIPLY', n.ramp(vo.outputs['Distance'], .060, .004), n.ramp(n.attr('nv'), .42, .58))
    vo2 = n('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE', i={'Scale': 25.0 if not free else 13.0}); n.link(w.outputs[0], vo2.inputs['Vector'])
    fine = n.m('MULTIPLY', n.ramp(vo2.outputs['Distance'], .060, .006), n.ramp(n.attr('nw'), .46, .62)); vein = n.m('MULTIPLY', n.m('MAXIMUM', thin, n.m('MULTIPLY', fine, .6)), veins)
    base = n.mix(n.m('MULTIPLY', vein, .58), base, (.36, .040, .036))
    if not free: base = n.mix(n.m('MULTIPLY', n.attr('fresh'), .85), base, n.mix(n.ramp(p1, .35, .68), (.155, .046, .040), (.41, .175, .135)))
    col = n.mix(pk, hide, base)
    # --- inflamed join: blotchy, deepest right at the seam
    r2 = n.m('MULTIPLY', rd, n.ramp(n.attr('nr'), .26, .62, .35, 1.0)); rc = n.mix(n.ramp(b, .4, .65), (.42, .012, .010), (.62, .045, .028)); col = n.mix(n.m('MULTIPLY', r2, .93, clamp=True), col, rc)
    # --- inside of the mouth
    inm = n.mix(n.ramp(n.attr('nb'), .35, .7), (.030, .003, .004), (.115, .012, .012)); col = n.mix(mo, col, inm)
    # --- relief: folds, grain, pores, veins that stand out
    pore = n('ShaderNodeTexVoronoi', feature='F1', i={'Scale': 78.0}); n.link(v, pore.inputs['Vector']); g1 = n.noise(v, 21 if not free else 16, 4, .62)
    cd = n('ShaderNodeCameraData'); vd = cd.outputs['View Distance']; near = n.ramp(vd, 2.7, 1.2); far = n.ramp(vd, 7.0, 3.4, .30, 1.0)          # detail by distance: grain under a pixel in size only flickers, and a macro shot needs more than the wide one
    mg = n.m('MULTIPLY', n.m('SUBTRACT', n.noise(v, 105, 3, .62), .5), near)
    hf = n.m('ADD', n.m('ADD', n.m('MULTIPLY', g1, .62), n.m('MULTIPLY', mg, .16)), n.m('MULTIPLY', n.ramp(pore.outputs['Distance'], .05, .45), n.m('MULTIPLY', far, .13))); hp = n.m('ADD', n.m('ADD', n.m('ADD', n.m('MULTIPLY', g1, .42), n.m('MULTIPLY', mg, .15)), n.m('MULTIPLY', vein, .12)), n.m('MULTIPLY', n.ramp(pore.outputs['Distance'], .05, .5), .075))
    col = n.mix(n.ramp(mg, .04, .22, 0, .30), col, n.mix(.5, col, (.95, .62, .50))); col = n.mix(n.ramp(mg, -.04, -.20, 0, .34), col, n.mix(.55, col, (.10, .012, .012)))
    h = n.mix(pk, hf, hp, 'FLOAT'); bp = n('ShaderNodeBump', i={'Strength': .85, 'Distance': .026 if not free else .020}); n.link(h, bp.inputs['Height'])
    ro = n.mix(pk, n.ramp(b, .32, .68, .50, .70), n.ramp(p1, .3, .7, .50, .66), 'FLOAT')
    b = n('ShaderNodeBsdfPrincipled', i={'Specular IOR Level': .38, 'Subsurface Radius': (1.0, .30, .18), 'Subsurface Scale': .035 if not free else .030}); n.link(col, b.inputs['Base Color']); n.link(ro, b.inputs['Roughness']); n.link(bp.outputs[0], b.inputs['Normal']); n.link(n.m('ADD', n.m('MULTIPLY', pk, .55), .03), b.inputs['Subsurface Weight'])
    if not xr_: out(n, b.outputs[0]); return m           # plain skin has no transparency: shadows stay cheap
    xr = n('ShaderNodeValue'); xr.name = 'xr'; xr.outputs[0].default_value = 0; xc = n('ShaderNodeCombineXYZ'); xc.name = 'xc'; rad = n('ShaderNodeValue'); rad.name = 'xrad'; rad.outputs[0].default_value = .8
    ds = n('ShaderNodeVectorMath', operation='DISTANCE'); n.link(v, ds.inputs[0]); n.link(xc.outputs[0], ds.inputs[1]); dd = n.m('ADD', n.m('DIVIDE', ds.outputs['Value'], rad.outputs[0]), n.m('MULTIPLY', n.m('SUBTRACT', n.noise(v, 5, 3), .5), .35))
    mk = n.m('MULTIPLY', n.ramp(dd, 1.0, .72), xr.outputs[0]); lw = n('ShaderNodeLayerWeight', i={'Blend': .42}); n.link(bp.outputs[0], lw.inputs['Normal']); fr = n.ramp(lw.outputs['Facing'], .15, .95, .10, .80)
    gl = n('ShaderNodeBsdfPrincipled', i={'Base Color': (.04, .16, .22, 1), 'Roughness': .42, 'Specular IOR Level': .35}); n.link(bp.outputs[0], gl.inputs['Normal']); tr = n('ShaderNodeBsdfTransparent', i={'Color': (.80, .93, .97, 1)}); gx = n('ShaderNodeMixShader'); n.link(fr, gx.inputs[0]); n.link(tr.outputs[0], gx.inputs[1]); n.link(gl.outputs[0], gx.inputs[2])
    fx = n('ShaderNodeMixShader'); n.link(mk, fx.inputs[0]); n.link(b.outputs[0], fx.inputs[1]); n.link(gx.outputs[0], fx.inputs[2]); out(n, fx.outputs[0]); return m
def finmat(name, ray, mem, warm=(.5, .2, .15), alpha=.42):
    """rays: jointed like the real ones (a dark ring every segment), fleshy at the root, glassy at the tip. membrane: blotched, veined, frayed at the edge"""
    m, n = new(name + '_ray'); v = n.attr('rest', True); al = n.attr('along'); seg = n.m('FRACT', n.m('MULTIPLY', n.m('ADD', al, n.m('MULTIPLY', n.noise(v, 6, 2), .06)), 15.0)); joint = n.m('MAXIMUM', n.ramp(seg, .20, .02), n.ramp(seg, .86, 1.0))
    c = n.mix(n.ramp(n.noise(v, 26, 4, .65), .36, .66), ray, tuple(x * .42 for x in ray)); c = n.mix(n.ramp(al, .0, .45, .75, 0), c, warm); c = n.mix(n.m('MULTIPLY', joint, .62), c, tuple(x * .22 for x in ray)); c = n.mix(n.ramp(al, .60, 1.0, 0, .45), c, (.50, .47, .42))
    b = n('ShaderNodeBsdfPrincipled', i={'Specular IOR Level': .4, 'Subsurface Weight': .30, 'Subsurface Radius': (1, .5, .3), 'Subsurface Scale': .02}); n.link(c, b.inputs['Base Color']); n.link(n.ramp(n.noise(v, 40, 3), .35, .65, .38, .68), b.inputs['Roughness']); q = n('ShaderNodeBump', i={'Strength': .8, 'Distance': .005}); n.link(n.m('ADD', n.m('MULTIPLY', joint, -.7), n.noise(v, 80, 3)), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); out(n, b.outputs[0])
    m, n = new(name + '_mem'); v = n.attr('rest', True); al = n.attr('along'); bl = n.noise(v, 9, 5, .65, .8); c = n.mix(n.ramp(bl, .36, .66), mem, warm); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, 38, 3, .6), .55, .68), .6), c, tuple(x * .25 for x in mem)); vo = n('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE', i={'Scale': 19.0}); n.link(v, vo.inputs['Vector']); vn = n.ramp(vo.outputs['Distance'], .05, .005); c = n.mix(n.m('MULTIPLY', vn, .55), c, tuple(x * .5 for x in warm)); c = n.mix(n.ramp(al, 0, .4, .7, 0), c, warm)
    d = n('ShaderNodeBsdfDiffuse'); t = n('ShaderNodeBsdfTranslucent'); g = n('ShaderNodeBsdfGlossy', i={'Roughness': .42, 'Color': (.5, .7, .8, 1)}); n.link(c, d.inputs[0]); n.link(c, t.inputs[0]); bp = n('ShaderNodeBump', i={'Strength': .8, 'Distance': .012}); n.link(n.m('ADD', n.noise(v, 48, 3), n.m('MULTIPLY', vn, .4)), bp.inputs['Height']); [n.link(bp.outputs[0], q.inputs['Normal']) for q in (d, t, g)]
    x = n('ShaderNodeMixShader', i={0: .5}); n.link(d.outputs[0], x.inputs[1]); n.link(t.outputs[0], x.inputs[2]); y = n('ShaderNodeMixShader', i={0: .09}); n.link(x.outputs[0], y.inputs[1]); n.link(g.outputs[0], y.inputs[2])
    a = n.m('ADD', n.ramp(bl, .3, .7, alpha - .10, alpha + .22), n.m('ADD', n.m('MULTIPLY', vn, .25), n.ramp(al, 0, .35, .25, 0))); fray = n.ramp(n.m('ADD', al, n.m('MULTIPLY', n.m('SUBTRACT', n.noise(v, 30, 4, .7), .5), 1.1)), .86, .96, 1, 0)
    tr = n('ShaderNodeBsdfTransparent'); z = n('ShaderNodeMixShader'); n.link(n.m('MULTIPLY', a, fray, clamp=True), z.inputs[0]); n.link(tr.outputs[0], z.inputs[1]); n.link(y.outputs[0], z.inputs[2]); out(n, z.outputs[0])
def simple(name, col, rough=.5, sss=0, emi=None, es=0, spec=.4, bump=0, bs=30, var=None, trans=0, scale=.02, fog=True, rad=(1, .5, .3)):
    m, n = new(name); v = n.attr('rest', True); b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (*col, 1), 'Roughness': rough, 'Specular IOR Level': spec, 'Subsurface Weight': sss, 'Subsurface Scale': scale, 'Subsurface Radius': rad, 'Transmission Weight': trans})
    if var: n.link(n.mix(n.ramp(n.noise(v, bs * .4, 5, .6, .4), .35, .68), col, var), b.inputs['Base Color'])
    if emi: b.inputs['Emission Color'].default_value = (*emi, 1); b.inputs['Emission Strength'].default_value = es
    if bump: q = n('ShaderNodeBump', i={'Strength': bump, 'Distance': .01}); n.link(n.noise(v, bs, 5, .6), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal'])
    out(n, b.outputs[0], fog); return m
def toothmat():
    m, n = new('tooth'); v = n.attr('rest', True); t = n.attr('along'); c = n.mix(n.ramp(t, 0.0, .42), (.17, .060, .040), (.52, .49, .38)); c = n.mix(n.ramp(t, .55, 1.0, 0, .55), c, (.42, .50, .50)); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, 22, 5, .65), .46, .68), .55), c, (.27, .20, .12))
    b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .30, 'Specular IOR Level': .5, 'Subsurface Weight': .5, 'Subsurface Radius': (1, .8, .6), 'Subsurface Scale': .025}); n.link(c, b.inputs['Base Color']); q = n('ShaderNodeBump', i={'Strength': .45, 'Distance': .004}); mp = n('ShaderNodeVectorMath', operation='MULTIPLY', i={1: (1, 1, .12)}); n.link(v, mp.inputs[0]); n.link(n.noise(mp.outputs[0], 170, 3), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); out(n, b.outputs[0])
def eyemat(name, iris, ring, pupil=.40, cloud=0.0, iris_r=.68, sclera=(.35, .33, .27)):
    """ball in local space, looking along +X: pupil, streaked iris, dark limbus, sclera; `cloud` turns it milky"""
    m, n = new(name); tc = n('ShaderNodeTexCoord'); s = n('ShaderNodeSeparateXYZ'); n.link(tc.outputs['Object'], s.inputs[0]); r = n.m('SQRT', n.m('ADD', n.m('MULTIPLY', s.outputs[1], s.outputs[1]), n.m('MULTIPLY', s.outputs[2], s.outputs[2]))); r = n.m('ADD', r, n.m('MULTIPLY', n.m('LESS_THAN', s.outputs[0], 0), 2))
    an = n.m('ARCTAN2', s.outputs[2], s.outputs[1]); cb = n('ShaderNodeCombineXYZ'); n.link(n.m('MULTIPLY', an, 4.0), cb.inputs[0]); n.link(n.m('MULTIPLY', r, 1.2), cb.inputs[1]); st = n.noise(cb.outputs[0], 3.2, 5, .7)
    ir = n.mix(n.ramp(st, .35, .65), tuple(x * .45 for x in iris), iris); ir = n.mix(n.ramp(r, pupil + .02, pupil + .16), ring, ir); ir = n.mix(n.ramp(r, iris_r - .10, iris_r), ir, (.015, .012, .010)); c = n.mix(n.ramp(r, iris_r - .01, iris_r + .02), ir, n.mix(n.ramp(n.noise(tc.outputs['Object'], 5, 5), .4, .7), sclera, tuple(x * .6 for x in sclera))); c = n.mix(n.ramp(r, pupil - .015, pupil + .015), (.002, .002, .003), c)
    ob = tc.outputs['Object']; cl = n('ShaderNodeValue'); cl.name = 'cloud'; cl.outputs[0].default_value = cloud; fl = n('ShaderNodeValue'); fl.name = 'film'; fl.outputs[0].default_value = 0; K = cl.outputs[0]
    mk = n.mix(n.ramp(n.noise(ob, 1.7, 3, .5, 1.2), .34, .66), (.56, .63, .66), (.27, .33, .35)); mk = n.mix(n.m('MULTIPLY', n.ramp(n.noise(ob, 3.4, 3, .5, 2.0), .54, .74), .6), mk, (.80, .80, .74))          # milky, uneven, like a cataract in a preserved fish
    c = n.mix(n.m('MULTIPLY', K, n.ramp(n.noise(ob, 1.8, 4, .6, .8), .30, .66, .52, .80), clamp=True), c, mk)
    wp = n('ShaderNodeVectorMath', operation='ADD'); q = n('ShaderNodeTexNoise', i={'Scale': 2.6, 'Detail': 3}); n.link(ob, q.inputs['Vector']); n.link(ob, wp.inputs[0]); n.link(q.outputs['Color'], wp.inputs[1]); vo = n('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE', i={'Scale': 3.4}); n.link(wp.outputs[0], vo.inputs['Vector']); vn = n.m('MULTIPLY', n.ramp(vo.outputs['Distance'], .15, .03), n.m('MULTIPLY', K, n.ramp(r, .30, .80)))
    c = n.mix(n.m('MULTIPLY', vn, .8), c, (.36, .030, .024))
    ed = n.m('ADD', r, n.m('MULTIPLY', n.m('SUBTRACT', n.noise(ob, 3.2, 5, .65), .5), .55)); fm = n.m('MULTIPLY', n.ramp(n.m('SUBTRACT', ed, n.m('SUBTRACT', 1.08, n.m('MULTIPLY', fl.outputs[0], 1.25))), -.06, .05), n.m('GREATER_THAN', fl.outputs[0], .001))          # his own skin creeps in from the rim
    c = n.mix(fm, c, n.mix(n.ramp(n.noise(ob, 5, 5, .65), .36, .66), (.56, .150, .108), (.86, .42, .315)))
    b = n('ShaderNodeBsdfPrincipled', i={'Specular IOR Level': .5, 'Coat Roughness': .05, 'Subsurface Radius': (1, .35, .22), 'Subsurface Scale': .25}); n.link(c, b.inputs['Base Color']); n.link(n.m('ADD', .16, n.m('MULTIPLY', K, .10)), b.inputs['Roughness']); n.link(n.m('SUBTRACT', .6, n.m('MULTIPLY', K, .25)), b.inputs['Coat Weight']); n.link(n.m('MULTIPLY', K, .5), b.inputs['Subsurface Weight'])
    h = n.m('ADD', n.m('MULTIPLY', n.m('ADD', n.noise(ob, 2.6, 3, .5, 1.2), n.m('MULTIPLY', vn, .30)), K), n.m('MULTIPLY', fm, 1.3)); bp = n('ShaderNodeBump', i={'Strength': .28, 'Distance': .05}); n.link(h, bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); out(n, b.outputs[0]); return m
def vessel(name='vessel', col=(.55, .010, .012), hot=(1.0, .10, .05)):
    m, n = new(name); al = n.attr('along'); v = n.attr('rest', True); g = n('ShaderNodeValue'); g.name = 'grow'; g.outputs[0].default_value = 2; ph = n('ShaderNodeValue'); ph.name = 'phase'
    fr = n.m('FRACT', n.m('SUBTRACT', n.m('MULTIPLY', al, 2.2), ph.outputs[0])); pu = n.m('POWER', n.ramp(n.m('ABSOLUTE', n.m('SUBTRACT', fr, .5)), .5, .12, 0, 1), 2.0)
    b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .36, 'Specular IOR Level': .5, 'Subsurface Weight': .5, 'Subsurface Scale': .02, 'Subsurface Radius': (1, .2, .1)}); n.link(n.mix(n.ramp(n.noise(v, 30, 4), .35, .7), col, tuple(x * .6 for x in col)), b.inputs['Base Color']); b.inputs['Emission Color'].default_value = (*hot, 1); n.link(n.m('ADD', n.m('MULTIPLY', pu, .55), .025), b.inputs['Emission Strength'])
    q = n('ShaderNodeBump', i={'Strength': .4, 'Distance': .006}); n.link(n.noise(v, 45, 4), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); t = n('ShaderNodeBsdfTransparent'); x = n('ShaderNodeMixShader'); n.link(n.m('GREATER_THAN', al, g.outputs[0]), x.inputs[0]); n.link(b.outputs[0], x.inputs[1]); n.link(t.outputs[0], x.inputs[2]); out(n, x.outputs[0]); return m
def val(mat, node, x): M[mat].node_tree.nodes[node].outputs[0].default_value = x
def split(o, pink):
    """faces that are only her hide or only his skin get the short shader"""
    me = o.data; [me.materials.append(M[k]) for k in ('skinx', 'skin0', 'skin1')]; p = np.asarray(pink, np.float32); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); q = p[li].reshape(-1, 3); lo, hi = q.min(1), q.max(1)
    me.polygons.foreach_set('material_index', np.where(hi < .002, 2, np.where(lo > .998, 3, 0)).astype(np.int32)); me.update()
def xray_faces(o, c, r):
    """only the faces inside the window get the see-through material"""
    me = o.data
    if len(me.materials) == 1: me.materials.append(M['skinx'])
    v = np.empty(len(me.vertices) * 3, np.float32); me.attributes['rest'].data.foreach_get('vector', v); v = v.reshape(-1, 3); i = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_start', i); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li)
    mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi); mi[np.linalg.norm(v[li[i]] - np.asarray(c, np.float32), axis=1) < r * 1.2] = 1; me.polygons.foreach_set('material_index', mi); me.update()
def xray(x, c=(0, 0, 0), r=.8, mat='skinx'):
    nd = M[mat].node_tree.nodes; nd['xr'].outputs[0].default_value = x; nd['xrad'].outputs[0].default_value = r
    for i in range(3): nd['xc'].inputs[i].default_value = float(c[i])
def esca():
    """the bacteria lamp: milky skin lit from inside, brighter in the core, with faint blotches"""
    m, n = new('esca'); v = n.attr('rest', True); lw = n('ShaderNodeLayerWeight', i={'Blend': .35}); f = n.ramp(lw.outputs['Facing'], .05, .85, 1.0, .25); c = n.mix(n.ramp(n.noise(v, 14, 5, .6, .5), .35, .7), (.05, .55, .47), (.30, .95, .78)); fk = n.m('MAXIMUM', n.ramp(n.noise(v, 55, 3, .6), .57, .66), n.ramp(n.noise(v, 22, 4, .7, 2.0), .60, .66)); c = n.mix(n.m('MULTIPLY', fk, .75), c, (.03, .10, .08)); st = n.m('MULTIPLY', n.m('MULTIPLY', f, n.ramp(n.noise(v, 10, 4), .3, .7, .35, 1.15)), 1.7)
    b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (.22, .33, .30, 1), 'Roughness': .30, 'Subsurface Weight': .6, 'Subsurface Scale': .05}); q = n('ShaderNodeBump', i={'Strength': .6, 'Distance': .006}); n.link(n.noise(v, 40, 4), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); n.link(n.mix(n.m('MULTIPLY', fk, .7), (.24, .36, .33), (.05, .035, .025)), b.inputs['Base Color']); n.link(c, b.inputs['Emission Color']); n.link(st, b.inputs['Emission Strength']); out(n, b.outputs[0])
def materials():
    skin(); skin('skinx', xr_=True); skin('skin0', only=0.0); skin('skin1', only=1.0); skin('skinfree', True, .8); toothmat(); esca()
    finmat('ffin', (.36, .17, .10), (.16, .055, .035), (.035, .018, .016), .50); finmat('mfin', (.66, .37, .27), (.42, .20, .16), (.40, .10, .07), .42)
    eyemat('eyeF', (.030, .045, .040), (.24, .22, .11), .60, iris_r=.84, sclera=(.03, .02, .015)); eyemat('eyeM', (.20, .25, .11), (.46, .44, .20), .50, iris_r=.86, sclera=(.26, .13, .09))
    simple('stalk', (.15, .050, .030), .5, .15, bump=1.0, bs=46, var=(.022, .010, .009)); simple('pore', (.62, .56, .47), .5, .4, var=(.40, .30, .22)); simple('fil', (.26, .40, .38), .35, .4, (.10, .80, .70), .40); simple('tip', (.5, .7, .66), .3, 0, (.25, 1.0, .85), 2.2)
    vessel(); simple('gut', (.62, .30, .22), .42, .4, bump=.5, bs=34, var=(.45, .14, .10)); simple('liver', (.22, .035, .028), .45, .3, bump=.5, bs=22, var=(.12, .015, .014)); simple('testis', (.72, .60, .44), .42, .5, bump=.35, bs=16, var=(.55, .36, .25)); simple('heart', (.60, .018, .018), .33, .4, (1, .05, .03), .12, bump=.5, bs=18, var=(.32, .008, .010))
    simple('cell', (.40, .48, .88), .46, .6, bump=.8, bs=6, var=(.16, .13, .50), scale=.22, rad=(.6, .5, 1.0)); simple('silver', (.42, .50, .55), .28, .1, bump=.5, bs=60, var=(.16, .22, .26), spec=.8); simple('yellow', (.80, .30, .018), .45, bump=.12, bs=60, var=(.62, .20, .012)); simple('black', (.018, .018, .020), .5, bump=.2, bs=80, var=(.05, .05, .055)); simple('steel', (.35, .37, .40), .34, spec=.8, var=(.20, .21, .23)); simple('glass', (.02, .05, .07), .08, spec=.8); simple('lamp', (1, 1, 1), .4, 0, (1, .95, .82), 9)
    simple('barb', (.16, .060, .042), .5, .3, bump=.6, bs=50, var=(.32, .15, .11)); simple('bead', (.24, .42, .48), .3, .4, (.15, .70, 1.0), .35); m, n = new('snow'); n2 = n('ShaderNodeEmission', i={'Color': (.45, .62, .66, 1), 'Strength': .55}); out(n, n2.outputs[0], True, 6, 16)
def mesh(name, vf, mat, tags=None, rest=None, along=None, smooth=True):
    v, f = vf; me = D.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()); me.loops.add(len(f) * 3); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, len(f) * 3, 3, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(f), 3, np.int32))
    me.update(calc_edges=True)
    a = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.asarray(v if rest is None else rest, np.float32).ravel())
    for k, t in (tags or {}).items(): a = me.attributes.new(k, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(t, np.float32))
    if along is not None: a = me.attributes.new('along', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(along, np.float32))
    if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
    me.materials.append(M[mat]); o = D.objects.new(name, me); S.collection.objects.link(o); return o
def area(loc, tgt, size, power, col, name='L', spread=140):
    l = D.lights.new(name, 'AREA'); l.shape = 'DISK'; l.size = size; l.energy = power; l.color = col; l.spread = math.radians(spread); o = D.objects.new(name, l); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; S.collection.objects.link(o); return o
def point(loc, r, power, col):
    l = D.lights.new('P', 'POINT'); l.shadow_soft_size = r; l.energy = power; l.color = col; o = D.objects.new('P', l); o.location = loc; o.visible_camera = False; S.collection.objects.link(o); return o
def sea(amb=.55):
    """background only the camera sees: teal glow fading to near black at the edges; dim blue ambience lights the shadows"""
    w = D.worlds.new('sea'); S.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); n = NT(w); tc = n('ShaderNodeTexCoord'); s = n('ShaderNodeSeparateXYZ'); n.link(tc.outputs['Window'], s.inputs[0])
    dx = n.m('MULTIPLY', n.m('SUBTRACT', s.outputs[0], .56), .80); dy = n.m('SUBTRACT', s.outputs[1], .60); r = n.m('SQRT', n.m('ADD', n.m('MULTIPLY', dx, dx), n.m('MULTIPLY', dy, dy))); r = n.m('ADD', r, n.m('MULTIPLY', n.m('SUBTRACT', n.noise(tc.outputs['Window'], 2.2, 3), .5), .12))
    c = n.mix(n.ramp(r, 0, .72), (.0035, .064, .096), (.0006, .0085, .0155)); cam = n('ShaderNodeBackground'); n.link(c, cam.inputs[0]); am = n('ShaderNodeBackground', i={'Color': (.010, .085, .135, 1), 'Strength': amb}); lp = n('ShaderNodeLightPath'); q = n('ShaderNodeMixShader'); n.link(lp.outputs['Is Camera Ray'], q.inputs[0]); n.link(am.outputs[0], q.inputs[1]); n.link(cam.outputs[0], q.inputs[2]); o = n('ShaderNodeOutputWorld'); n.link(q.outputs[0], o.inputs[0])
def snow(cam, tgt, n=420, seed=1, near=1.2, far=12, size=.0021, drift=(0, 0, 0)):
    """marine snow: flakes of uneven shape spread through the view cone"""
    import creature as c
    rg = np.random.default_rng(seed); cam, tgt = np.array(cam, float), np.array(tgt, float); d = tgt - cam; d /= np.linalg.norm(d); u = np.cross(d, (0, 0, 1)); u /= np.linalg.norm(u); w = np.cross(u, d); L = []
    for k in range(n):
        z = near + (far - near) * rg.random() ** .6; p = cam + d * z + u * rg.uniform(-.40, .40) * z + w * rg.uniform(-.62, .62) * z + np.array(drift); s = size * z ** .55 * rg.choice([.5, .7, 1, 1.7], p=[.4, .3, .22, .08]); v, f = c.ball((0, 0, 0), s * rg.uniform(.5, 1.5, 3), 7, 5); v += rg.normal(size=v.shape).astype(np.float32) * s * .22; L.append((v + p.astype(np.float32), f))
    o = mesh('snow', c.merge(L), 'snow', smooth=False); o.visible_diffuse = o.visible_glossy = o.visible_shadow = False; return o
def camera(loc, tgt, lens=50, focus=None, fstop=2.8, roll=0.0):
    c = S.camera
    if c is None: cd = D.cameras.new('cam'); c = D.objects.new('cam', cd); S.collection.objects.link(c); S.camera = c
    c.data.sensor_fit = 'VERTICAL'; c.data.sensor_height = 36; c.data.lens = lens; c.data.clip_start = .01; c.location = loc; q = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y'); e = q.to_matrix().to_4x4()
    if roll: from mathutils import Matrix; e = e @ Matrix.Rotation(math.radians(roll), 4, 'Z')
    c.rotation_euler = e.to_euler(); c.data.dof.use_dof = fstop > 0; c.data.dof.focus_distance = (Vector(tgt if focus is None else focus) - Vector(loc)).length; c.data.dof.aperture_fstop = max(fstop, .1); return c
def settings(w=540, h=960, smp=32, thr=.04, mb=False):
    S.render.engine = 'CYCLES'; c = S.cycles; c.device = 'CPU'; c.samples = smp; c.use_adaptive_sampling = True; c.adaptive_threshold = thr; c.adaptive_min_samples = 8; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = 'NONE'; c.max_bounces = 7; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transparent_max_bounces = 14; c.transmission_bounces = 4; c.sample_clamp_indirect = 4; c.sample_clamp_direct = 12
    S.render.resolution_x, S.render.resolution_y = w, h; S.render.resolution_percentage = 100; S.render.use_persistent_data = True; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = float(os.environ.get('EXPO', 0)); S.render.use_motion_blur = mb; S.render.motion_blur_shutter = .32; S.render.image_settings.file_format = 'PNG'
def render(path): S.render.filepath = path; bpy.ops.render.render(write_still=True)
