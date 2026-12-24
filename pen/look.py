# scene, materials, light for the click-pen film (bpy 5.3, Cycles CPU). 1 unit = 1 cm. NT helper follows angler/look.py
import bpy, numpy as np, math, os
from mathutils import Vector, Matrix
D, S, M = bpy.data, None, {}
Sock = bpy.types.NodeSocket
def reset():
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; M.clear(); return S
class NT:
    def __init__(s, m): s.t = m.node_tree; s.n = s.t.nodes; s.l = s.t.links
    def __call__(s, ty, **k):
        q = s.n.new(ty); inp = k.pop('i', {}); [setattr(q, a, b) for a, b in k.items()]
        for a, b in inp.items():
            if isinstance(b, Sock): s.l.new(b, q.inputs[a])
            else: q.inputs[a].default_value = (*b, 1) if isinstance(b, tuple) and len(b) == 3 and q.inputs[a].type == 'RGBA' else b
        return q
    def link(s, a, b): s.l.new(a, b)
    def m(s, op, a, b=0.0, c=None, clamp=False):
        q = s('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b) + (() if c is None else (c,))):
            if isinstance(v, Sock): s.l.new(v, q.inputs[i])
            else: q.inputs[i].default_value = v
        return q.outputs[0]
    def mix(s, f, a, b, ty='RGBA', blend='MIX'):
        q = s('ShaderNodeMix', data_type=ty); o = {'RGBA': (6, 7, 2), 'FLOAT': (2, 3, 0)}[ty]
        if ty == 'RGBA': q.blend_type = blend
        for i, v in ((0, f), (o[0], a), (o[1], b)):
            if isinstance(v, Sock): s.l.new(v, q.inputs[i])
            else: q.inputs[i].default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 else v
        return q.outputs[o[2]]
    def ramp(s, f, a, b, c0=0.0, c1=1.0): q = s('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP', i={'From Min': a, 'From Max': b, 'To Min': c0, 'To Max': c1}); s.l.new(f, q.inputs[0]); return q.outputs[0]
    def noise(s, v, sc, det=4, rough=.55, dist=0.0): q = s('ShaderNodeTexNoise', i={'Scale': sc, 'Detail': det, 'Roughness': rough, 'Distortion': dist}); s.l.new(v, q.inputs['Vector']); return q.outputs[0]
    def attr(s, n, vec=False): return s('ShaderNodeAttribute', attribute_name=n).outputs['Vector' if vec else 'Fac']
    def sc(s, v, k): return s('ShaderNodeVectorMath', operation='MULTIPLY', i={0: v, 1: k}).outputs[0]
def new(name): m = D.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); M[name] = m; return m, NT(m)
def out(n, sh): o = n('ShaderNodeOutputMaterial'); n.link(sh, o.inputs[0]); return o
def scratches(n, v, sc=1.0, amt=.6, n3=3):
    """straight broken hairlines: noise pulled out along three directions, only its peaks, only in some patches. sc = lines per cm / 60"""
    r = 0
    for i, (rx, ry, rz) in enumerate(((.5, .25, .3), (1.2, .9, 2.0), (2.3, .4, 1.1))[:n3]):
        mp = n('ShaderNodeMapping', i={'Rotation': (rx, ry, rz), 'Scale': (95 * sc, 1.3 * sc, 95 * sc)}); n.link(v, mp.inputs[0]); q = n.noise(mp.outputs[0], 1.0, 0, .5)
        ln = n.m('MULTIPLY', n.ramp(q, .735, .80), n.ramp(n.noise(v, (2.1 + i * 1.3) * sc, 1), .50, .60)); r = ln if i == 0 else n.m('MAXIMUM', r, ln)
    return n.m('MULTIPLY', r, amt)
def plastic(name, col, dark, light, rough=.46, grain=70, g=1.0, seam=True, k=1.0, spec=.42, scr=.6, gcol=None, var=.30):
    """injection moulded part: one colour, spark-eroded grain, faint flow marks, parting line, hairline scratches, rubbed edges, grime in the corners, specks of dust. grain = bumps per cm, k = size of the part"""
    m, n = new(name); v = n.attr('rest', True); pt = n('ShaderNodeNewGeometry').outputs['Pointiness']
    big = n.noise(v, 1.7 / k, 2, .55, .5); smu = n.noise(v, 4.5 / k, 3, .6, 1.0); c = n.mix(n.m('MULTIPLY', n.ramp(big, .30, .72, 1, 0), var), col, dark); gr = n.noise(v, grain, 1, .5); c = n.mix(n.m('MULTIPLY', n.ramp(gr, .40, .66, 1, 0), .16), c, dark)
    s1 = scratches(n, v, .8 / k, scr); c = n.mix(n.m('MULTIPLY', s1, .60), c, light); ed = n.m('MULTIPLY', n.ramp(pt, .53, .62), n.ramp(n.noise(v, 9 / k, 2, .7), .38, .60, .10, .60)); c = n.mix(ed, c, light)
    cr = n.m('MULTIPLY', n.ramp(pt, .490, .43), n.ramp(n.noise(v, 11 / k, 2, .7), .30, .60, .25, 1)); c = n.mix(n.m('MULTIPLY', cr, .62), c, tuple(.22 * x + .012 for x in dark))
    sp = n('ShaderNodeTexVoronoi', feature='F1', i={'Scale': 30 / k}); n.link(v, sp.inputs['Vector']); du = n.m('MULTIPLY', n.ramp(sp.outputs['Distance'], .085, .045), n.ramp(n.noise(v, 5 / k, 1), .55, .62)); c = n.mix(n.m('MULTIPLY', du, .45), c, (.55, .52, .46))
    h = n.m('ADD', n.m('MULTIPLY', gr, .85 * g), n.m('MULTIPLY', big, .8)); h = n.m('SUBTRACT', h, n.m('MULTIPLY', s1, .9)); h = n.m('ADD', h, n.m('MULTIPLY', du, .6))
    if seam: x = n('ShaderNodeSeparateXYZ'); n.link(v, x.inputs[0]); a = n.m('ABSOLUTE', n.m('SUBTRACT', n.m('MULTIPLY', x.outputs[1], .42), x.outputs[0])); sm = n.ramp(a, .008 * k, .002 * k); h = n.m('ADD', h, n.m('MULTIPLY', sm, 1.1)); c = n.mix(n.m('MULTIPLY', sm, .22), c, light)
    ro = n.m('ADD', n.m('ADD', rough - .06, n.m('MULTIPLY', n.ramp(smu, .42, .64), .16)), n.m('MULTIPLY', s1, .12)); bp = n('ShaderNodeBump', i={'Strength': .60, 'Distance': .0050 * (.5 + .5 * k)}); n.link(h, bp.inputs['Height'])
    b = n('ShaderNodeBsdfPrincipled', i={'Specular IOR Level': spec}); [n.link(x, b.inputs[y]) for x, y in ((c, 'Base Color'), (ro, 'Roughness'), (bp.outputs[0], 'Normal'))]
    gl = n('ShaderNodeValue'); gl.name = 'glow'; gl.outputs[0].default_value = 0; b.inputs['Emission Color'].default_value = (*(gcol or col), 1); n.link(n.m('MULTIPLY', gl.outputs[0], n.attr('glow')), b.inputs['Emission Strength']); out(n, b.outputs[0]); return m
def metal(name, col=(.50, .49, .47), rough=.33, k=1.0, brush=None, dark=.45, warm=(.40, .30, .20), scr=.7, tarn=.5, nb=.35):
    m, n = new(name); v = n.attr('rest', True); pt = n('ShaderNodeNewGeometry').outputs['Pointiness']; a = n.noise(v, 2.2 / k, 3, .6, .4); s1 = scratches(n, v, 1.0 / k, scr); c = n.mix(n.ramp(a, .33, .68), tuple(x * dark for x in col), col); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, 9 / k, 3, .7), .56, .72), tarn), c, warm)
    c = n.mix(n.m('MULTIPLY', n.ramp(pt, .50, .43), .7), c, (.035, .028, .022)); c = n.mix(n.m('MULTIPLY', s1, .5), c, tuple(min(1, x * 1.5) for x in col)); h = n.m('SUBTRACT', n.m('MULTIPLY', n.noise(v, 90 / k, 3), nb), n.m('MULTIPLY', s1, .6))
    if brush: br = n.noise(n.sc(v, brush), 1.0, 3, .7); h = n.m('ADD', h, n.m('MULTIPLY', br, .45)); c = n.mix(n.m('MULTIPLY', n.ramp(br, .35, .65), .35), c, tuple(x * .55 for x in col))
    bp = n('ShaderNodeBump', i={'Strength': .45, 'Distance': .004 * k}); n.link(h, bp.inputs['Height']); ro = n.m('ADD', rough - .05, n.m('MULTIPLY', n.ramp(n.noise(v, 4.2 / k, 3, .6, 1.0), .38, .66), .22)); b = n('ShaderNodeBsdfPrincipled', i={'Metallic': 1.0}); [n.link(x, b.inputs[y]) for x, y in ((c, 'Base Color'), (ro, 'Roughness'), (bp.outputs[0], 'Normal'))]
    gl = n('ShaderNodeValue'); gl.name = 'glow'; gl.outputs[0].default_value = 0; b.inputs['Emission Color'].default_value = (1, .75, .35, 1); n.link(gl.outputs[0], b.inputs['Emission Strength']); out(n, b.outputs[0]); return m
def turned(name, col, rough=.30, lines=150, k=1.0, scr=.5, dark=.55):
    """clean metal from a lathe: fine rings around the axis, a few hairline scratches, dirt only deep in the corners. no blotches: a large pattern on metal reads as rust or stone"""
    m, n = new(name); v = n.attr('rest', True); pt = n('ShaderNodeNewGeometry').outputs['Pointiness']; br = n.noise(n.sc(v, (.5, .5, lines / k)), 1.0, 2, .6); b2 = n.noise(n.sc(v, (.3, .3, lines / k * .23)), 1.0, 1, .5); s1 = scratches(n, v, 1.3 / k, scr); c = n.mix(n.m('MULTIPLY', n.ramp(br, .30, .70), .22), col, tuple(x * dark for x in col)); c = n.mix(n.m('MULTIPLY', n.ramp(b2, .40, .65), .10), c, tuple(x * dark for x in col)); c = n.mix(n.m('MULTIPLY', s1, .45), c, tuple(min(1, x * 1.4) for x in col)); c = n.mix(n.m('MULTIPLY', n.ramp(pt, .44, .36), .55), c, tuple(x * .18 for x in col))
    h = n.m('SUBTRACT', n.m('MULTIPLY', br, .55), n.m('MULTIPLY', s1, .7)); bp = n('ShaderNodeBump', i={'Strength': .30, 'Distance': .0022 * k}); n.link(h, bp.inputs['Height']); ro = n.m('ADD', n.m('ADD', rough, n.m('MULTIPLY', n.ramp(br, .3, .7), .07)), n.m('MULTIPLY', n.ramp(n.noise(v, 3.0 / k, 2), .4, .65), .05)); b = n('ShaderNodeBsdfPrincipled', i={'Metallic': 1.0, 'Anisotropic': .35}); [n.link(x, b.inputs[y]) for x, y in ((c, 'Base Color'), (ro, 'Roughness'), (bp.outputs[0], 'Normal'))]
    gl = n('ShaderNodeValue'); gl.name = 'glow'; gl.outputs[0].default_value = 0; b.inputs['Emission Color'].default_value = (1, .75, .35, 1); n.link(gl.outputs[0], b.inputs['Emission Strength']); out(n, b.outputs[0]); return m
def tube(name='tube'):
    """the refill: milky polypropylene, ink shows through"""
    m, n = new(name); v = n.attr('rest', True); s1 = scratches(n, v, .9, .6); c = n.mix(n.ramp(n.noise(v, 5, 4), .35, .7), (.60, .66, .72), (.78, .82, .86)); g = n('ShaderNodeBsdfPrincipled', i={'Specular IOR Level': .4, 'Subsurface Weight': 0.0}); n.link(c, g.inputs['Base Color']); n.link(n.m('ADD', .34, n.m('MULTIPLY', s1, .3)), g.inputs['Roughness']); bp = n('ShaderNodeBump', i={'Strength': .5, 'Distance': .004}); n.link(n.m('SUBTRACT', n.noise(v, 40, 3), s1), bp.inputs['Height']); n.link(bp.outputs[0], g.inputs['Normal'])
    t = n('ShaderNodeBsdfTransparent', i={'Color': (.88, .93, .98)}); lw = n('ShaderNodeLayerWeight', i={'Blend': .45}); x = n('ShaderNodeMixShader'); n.link(n.m('ADD', n.ramp(lw.outputs['Facing'], .35, .98, .05, .85), n.m('MULTIPLY', s1, .3), clamp=True), x.inputs[0]); n.link(t.outputs[0], x.inputs[1]); n.link(g.outputs[0], x.inputs[2]); out(n, x.outputs[0]); return m
def rubber(name, col, light): return plastic(name, col, tuple(x * .55 for x in col), light, .74, 95, 1.6, True, 1.0, .26, .35)
def paper(name='paper'):
    """squared school notebook page: 5 mm grid printed in pale blue, fibres, a few dents"""
    m, n = new(name); v = n.attr('rest', True); x = n('ShaderNodeSeparateXYZ'); n.link(v, x.inputs[0]); wob = n.m('MULTIPLY', n.m('SUBTRACT', n.noise(v, 6, 3), .5), .012); L = 0
    for i in (0, 1): f = n.m('ABSOLUTE', n.m('SUBTRACT', n.m('FRACT', n.m('MULTIPLY', n.m('ADD', x.outputs[i], wob), 2.0)), .5)); q = n.ramp(f, .478, .492); L = q if i == 0 else n.m('MAXIMUM', L, q)
    fb = n.noise(v, 70, 5, .7); c = n.mix(n.ramp(n.noise(v, .8, 4), .3, .7), (.72, .67, .56), (.80, .76, .66)); c = n.mix(n.m('MULTIPLY', n.ramp(fb, .42, .70), .25), c, (.60, .54, .43)); c = n.mix(n.m('MULTIPLY', L, n.ramp(fb, .30, .66, .75, .40)), c, (.27, .46, .62))
    b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .88, 'Specular IOR Level': .2}); n.link(c, b.inputs['Base Color']); bp = n('ShaderNodeBump', i={'Strength': .6, 'Distance': .006}); n.link(n.m('ADD', fb, n.m('MULTIPLY', n.noise(n.sc(v, (1, .25, 1)), 190, 3, .7), .7)), bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); out(n, b.outputs[0]); return m
def ink(name='ink', col=(.006, .026, .36)): m, n = new(name); v = n.attr('rest', True); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .22, 'Specular IOR Level': .5}); n.link(n.mix(n.ramp(n.noise(v, 20, 4), .3, .7), tuple(x * .6 for x in col), col), b.inputs['Base Color']); out(n, b.outputs[0]); return m
def glowmat(name, col, e): m, n = new(name); q = n('ShaderNodeEmission', i={'Color': col, 'Strength': e}); q.name = 'e'; out(n, q.outputs[0]); return m
def materials():
    plastic('barrel', (.010, .100, .43), (.006, .062, .29), (.09, .27, .66), .42, 60); plastic('cut', (.040, .20, .66), (.030, .15, .54), (.12, .36, .82), .60, 85, 1.9, False, scr=.9)
    plastic('sleeve', (.69, .63, .50), (.55, .48, .35), (.80, .75, .63), .46, 115, k=.42); plastic('wheel', (.90, .40, .012), (.70, .25, .006), (.96, .58, .09), .42, 115, k=.42, gcol=(1, .30, .0)); plastic('button', (.72, .030, .016), (.50, .016, .010), (.88, .16, .09), .44, 80, 1.5, k=.6, scr=1.0)
    rubber('grip', (.018, .022, .034), (.075, .080, .095)); metal('steel'); turned('chrome', (.64, .63, .62), .30, 150); metal('rod', (.50, .50, .50), .30, k=2.4, brush=(1, 1, 45), scr=.5, dark=.78, tarn=.12); metal('spring', (.56, .54, .50), .30, k=.35, scr=.5, dark=.7, tarn=.2); turned('brass', (.78, .52, .20), .31, 170, .6, .4); metal('ball', (.62, .63, .66), .16, k=.08, scr=.35); metal('iron', (.13, .135, .145), .50, k=1.6, warm=(.20, .11, .06), dark=.55)
    tube(); ink(); ink('inkline', (.016, .040, .34)); M['inkline'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .55; paper(); glowmat('light', (1.0, .72, .25), 3.0); glowmat('arrow', (1.0, .97, .90), 1.15); plastic('mark', (.012, .012, .016), (.006, .006, .008), (.05, .05, .06), .62, 60, 1, False, .4, .25); glowmat('green', (.18, 1.0, .35), 2.0)
def val(mat, x): M[mat].node_tree.nodes['glow'].outputs[0].default_value = x
def mesh(name, v, f, mat, bevel=0.0, seg=2, smooth=True, glow=None, rest=None, ang=35):
    """v: (N,3); f: list of faces (quads or n-gons). bevel rounds every sharp edge"""
    me = D.meshes.new(name); me.from_pydata([tuple(map(float, p)) for p in v], [], [tuple(map(int, q)) for q in f]); me.validate(); me.update()
    if bevel:
        import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts[:], dist=1e-5); bmesh.ops.recalc_face_normals(b, faces=b.faces[:]); E = [e for e in b.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(ang)]
        bmesh.ops.bevel(b, geom=E, offset=bevel, offset_type='OFFSET', segments=seg, profile=.5, affect='EDGES', clamp_overlap=True); b.to_mesh(me); b.free()
    n = len(me.vertices); q = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', q); a = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', q if rest is None else np.asarray(rest, np.float32).ravel())
    if glow is not None: a = me.attributes.new('glow', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(glow(q.reshape(-1, 3)), np.float32))
    if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.set_sharp_from_angle(angle=math.radians(38))
    me.materials.append(M[mat]); o = D.objects.new(name, me); S.collection.objects.link(o); return o
def area(loc, tgt, size, power, col, spread=150, y=None):
    l = D.lights.new('L', 'AREA'); l.shape = 'RECTANGLE' if y else 'DISK'; l.size = size; l.energy = power; l.color = col; l.spread = math.radians(spread); o = D.objects.new('L', l)
    if y: l.size_y = y
    o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; S.collection.objects.link(o); return o
def camera(loc, tgt, lens=50, focus=None, fstop=4.0, roll=0.0):
    c = S.camera
    if c is None: cd = D.cameras.new('cam'); c = D.objects.new('cam', cd); S.collection.objects.link(c); S.camera = c
    d = c.data; d.sensor_fit = 'VERTICAL'; d.sensor_height = 36; d.lens = lens; d.clip_start = .02; d.clip_end = 3000; q = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_matrix().to_4x4()
    if roll: q = q @ Matrix.Rotation(math.radians(roll), 4, 'Z')
    c.matrix_world = Matrix.Translation(Vector(loc)) @ q; d.dof.use_dof = fstop > 0; d.dof.focus_distance = (Vector(tgt if focus is None else focus) - Vector(loc)).length; d.dof.aperture_fstop = max(.05, fstop); return c
def settings(w=540, h=960, smp=32, thr=.05):
    S.render.engine = 'CYCLES'; c = S.cycles; c.device = 'CPU'; c.samples = smp; c.use_adaptive_sampling = True; c.adaptive_threshold = thr; c.adaptive_min_samples = min(8, smp); c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'; c.denoising_quality = 'HIGH'; c.use_light_tree = False; c.max_bounces = 6; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transparent_max_bounces = 10; c.transmission_bounces = 4; c.sample_clamp_indirect = 4; c.sample_clamp_direct = 14
    S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = w, h, 100; S.render.use_persistent_data = True; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = float(os.environ.get('EXPO', 0)); S.render.motion_blur_shutter = .5; S.render.image_settings.file_format = 'PNG'; S.render.threads_mode = 'AUTO'
def render(p): S.render.filepath = p; bpy.ops.render.render(write_still=True)
