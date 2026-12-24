# small toolkit for the manhole film (bpy, Cycles CPU). Metres. One process renders many frames: build once, move things per frame.
import bpy, bmesh, math, os, random, numpy as np
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); D = bpy.data
S = None
def reset():
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.world = D.worlds.new('w'); return S
def ss(a, b, x): t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def ease(u): u = min(1, max(0, u)); return u * u * u * (u * (u * 6 - 15) + 10)
def mixv(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))
# ---------- materials
class NT:
    def __init__(s, m): s.t = m.node_tree; s.n = s.t.nodes; s.l = s.t.links
    def __call__(s, ty, **k):
        q = s.n.new(ty); inp = k.pop('i', {}); [setattr(q, a, b) for a, b in k.items()]
        for a, b in inp.items(): s.put(q.inputs[a], b)
        return q
    def put(s, sock, b):
        if isinstance(b, bpy.types.NodeSocket): s.l.new(b, sock)
        else: sock.default_value = (*b, 1) if isinstance(b, tuple) and len(b) == 3 and sock.type == 'RGBA' else b
    def m(s, op, a, b=0.0, c=None, clamp=False):
        q = s('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b) + (() if c is None else (c,))): s.put(q.inputs[i], v)
        return q.outputs[0]
    def mix(s, f, a, b, blend='MIX'):
        q = s('ShaderNodeMix', data_type='RGBA', blend_type=blend); s.put(q.inputs[0], f); s.put(q.inputs[6], a); s.put(q.inputs[7], b); return q.outputs[2]
    def ramp(s, f, a, b, c0=0.0, c1=1.0):
        q = s('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP', i={'From Min': a, 'From Max': b, 'To Min': c0, 'To Max': c1}); s.l.new(f, q.inputs[0]); return q.outputs[0]
    def noise(s, v, sc, det=4, rough=.55, dist=0.0): return s('ShaderNodeTexNoise', i={'Vector': v, 'Scale': sc, 'Detail': det, 'Roughness': rough, 'Distortion': dist}).outputs[0]
    def attr(s, n): return s('ShaderNodeAttribute', attribute_name=n).outputs['Fac']
    def obj(s): return s('ShaderNodeTexCoord').outputs['Object']
    def val(s, name, v=0.0): q = s('ShaderNodeValue'); q.name = name; q.outputs[0].default_value = v; return q.outputs[0]
    def img(s, path, v, nc=False, proj='FLAT'):
        q = s('ShaderNodeTexImage', projection=proj); q.image = D.images.load(path, check_existing=True); q.projection_blend = .2
        if nc: q.image.colorspace_settings.name = 'Non-Color'
        s.l.new(v, q.inputs[0]); return q.outputs[0]
    def bump(s, h, st=.3, dist=.001, nrm=None):
        q = s('ShaderNodeBump', i={'Height': h, 'Strength': st, 'Distance': dist})
        if nrm is not None: s.l.new(nrm, q.inputs['Normal'])
        return q.outputs[0]
def new(name): m = D.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); return m, NT(m)
def bsdf(nt, /, **k):
    b = nt('ShaderNodeBsdfPrincipled'); names = {'col': 'Base Color', 'rough': 'Roughness', 'metal': 'Metallic', 'spec': 'Specular IOR Level', 'coat': 'Coat Weight', 'coatr': 'Coat Roughness', 'n': 'Normal', 'trans': 'Transmission Weight', 'ior': 'IOR', 'ec': 'Emission Color', 'es': 'Emission Strength', 'sss': 'Subsurface Weight', 'aniso': 'Anisotropic', 'alpha': 'Alpha'}
    for a, v in k.items(): nt.put(b.inputs[names[a]], v)
    nt.l.new(b.outputs[0], nt('ShaderNodeOutputMaterial').inputs[0]); return b
def simple(name, col, rough=.6, metal=0.0, grain=0.0, gs=400, var=.25, spec=.35, coat=0.0, es=0.0):
    m = D.materials.get(name)
    if m: return m
    m, n = new(name); o = n.obj(); a = n.noise(o, gs * .06, 6, .6)
    c = n.mix(n.ramp(a, .35, .7), tuple(x * (1 - var) for x in col), tuple(min(1, x * (1 + var * .6)) for x in col))
    k = dict(col=c, rough=n.ramp(n.noise(o, gs * .2, 4), .3, .7, max(.03, rough - .08), min(1, rough + .08)), metal=metal, spec=spec, coat=coat)
    if grain: k['n'] = n.bump(n.noise(o, gs, 5, .6), grain, .001)
    if es: k['ec'] = col; k['es'] = es
    bsdf(n, **k); return m
# ---------- meshes
def mesh(name, V, F, mat=None, attrs=None, smooth=True, loc=(0, 0, 0), uv=None):
    V = np.asarray(V, np.float32); F = np.asarray(F, np.int32); me = D.meshes.new(name); k = F.shape[1]
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, k, dtype=np.int32))
    for a, v in (attrs or {}).items(): q = me.attributes.new(a, 'FLOAT', 'POINT'); q.data.foreach_set('value', np.asarray(v, np.float32).ravel())
    me.update(calc_edges=True); me.validate()
    if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    o = D.objects.new(name, me); S.collection.objects.link(o); o.location = loc
    if mat: me.materials.append(mat)
    return o
def grid_faces(n, m, wrap=False):
    """quads of an n x m vertex grid (row-major). wrap = the m direction closes on itself"""
    i = np.arange(n - 1)[:, None]; j = np.arange(m if wrap else m - 1)[None]; a = i * m + j; b = i * m + (j + 1) % m
    return np.stack([a, b, b + m, a + m], -1).reshape(-1, 4)
def revolve(name, prof, mat, seg=128, loc=(0, 0, 0), attrs=None):
    p = np.array(prof, float); a = np.linspace(0, 2 * np.pi, seg, endpoint=False); V = np.stack([p[:, 0, None] * np.cos(a), p[:, 0, None] * np.sin(a), np.repeat(p[:, 1, None], seg, 1)], -1).reshape(-1, 3)
    return mesh(name, V, grid_faces(len(p), seg, True), mat, attrs, loc=loc)
def box(name, loc, size, mat, bev=0.0, rot=(0, 0, 0), seg=2):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); [setattr(v, 'co', Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))) for v in bm.verts]
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bev, min(size) * .49), segments=seg, affect='EDGES', profile=.6)
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); o = D.objects.new(name, me); S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; me.materials.append(mat); return o
def cyl(loc, r, h, mat, rot=(0, 0, 0), seg=32, bev=0.0, r2=None, name='cyl'):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    if bev: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and any(len(f.verts) > 4 for f in e.link_faces)], offset=bev, segments=3, affect='EDGES')
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); o = D.objects.new(name, me); S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; me.materials.append(mat)
    for p in me.polygons: p.use_smooth = len(p.vertices) == 4
    return o
def ball(loc, r, mat, seg=16, name='ball'):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(4, seg // 2), radius=1.0); me = D.meshes.new(name); bm.to_mesh(me); bm.free(); me.shade_smooth()
    o = D.objects.new(name, me); S.collection.objects.link(o); o.location = loc; o.scale = r if hasattr(r, '__len__') else (r, r, r); me.materials.append(mat); return o
def torus(loc, R, r, mat, rot=(0, 0, 0), seg=64, rs=12, arc=1.0, sy=1.0, name='tor'):
    a = np.linspace(0, 2 * np.pi * arc, seg, endpoint=arc < 1); b = np.linspace(0, 2 * np.pi, rs, endpoint=False)
    V = np.stack([(R + r * np.cos(b)[None]) * np.cos(a)[:, None], (R * sy + r * np.cos(b)[None]) * np.sin(a)[:, None], np.repeat(r * np.sin(b)[None], seg, 0)], -1).reshape(-1, 3)
    F = grid_faces(seg, rs, True)
    if arc >= 1: k = np.arange(rs); l = (seg - 1) * rs; F = np.vstack([F, np.stack([l + k, l + (k + 1) % rs, (k + 1) % rs, k], -1)])
    o = mesh(name, V, F, mat); o.location = loc; o.rotation_euler = rot; return o
def tube(name, P, r, mat, seg=10):
    P = [Vector(p) for p in P]; V = []; up = Vector((0, 0, 1)); r = r if hasattr(r, '__len__') else [r] * len(P)
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = (d.cross(up if abs(d.z) < .9 else Vector((1, 0, 0))) if i == 0 else u - d * u.dot(d)).normalized(); w = d.cross(u)      # the frame is carried along, so a bend never pinches
        V += [tuple(p + (u * math.cos(2 * math.pi * k / seg) + w * math.sin(2 * math.pi * k / seg)) * r[i]) for k in range(seg)]
    return mesh(name, V, grid_faces(len(P), seg, True), mat)
def empty(name='e', loc=(0, 0, 0), kids=()):
    e = D.objects.new(name, None); S.collection.objects.link(e); e.location = loc
    for k in kids: k.parent = e
    return e
def scatter(name, tpl, mats4, mat, attrs=None):
    """one mesh out of many transformed copies of tpl = (V, F): cheap stones, leaves, dust"""
    V, F = tpl; n = len(mats4); M = np.array([np.array(m) for m in mats4]); W = np.einsum('kij,vj->kvi', M[:, :3, :3], V) + M[:, None, :3, 3]
    return mesh(name, W.reshape(-1, 3), (F[None] + (np.arange(n) * len(V))[:, None, None]).reshape(-1, F.shape[1]), mat, attrs)
# ---------- light, camera, render
FS = 1.35                                                                  # a little more depth of field than the samples had: Levi wants the subject fully sharp
def aim(o, t): o.rotation_euler = (Vector(t) - Vector(o.location)).to_track_quat('-Z', 'Y').to_euler(); return o
def area(loc, to, size, p, col=(1, 1, 1), sy=None):
    l = D.lights.new('area', 'AREA'); l.energy = p; l.color = col; l.size = size
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = D.objects.new('area', l); S.collection.objects.link(o); o.location = loc; o.visible_camera = False; return aim(o, to)
def sun(el, az, e, col=(1, .85, .65), ang=1.2):
    l = D.lights.new('sun', 'SUN'); l.energy = e; l.color = col; l.angle = math.radians(ang); o = D.objects.new('sun', l); S.collection.objects.link(o)
    a, b = math.radians(az), math.radians(el); o.location = (0, 0, 20); d = Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); return o
def hdri(path, st=1.0, rot=0.0, sat=1.0):
    w = S.world; w.use_nodes = True; w.node_tree.nodes.clear(); n = NT(w); mp = n('ShaderNodeMapping', i={'Rotation': (0, 0, math.radians(rot)), 'Vector': n('ShaderNodeTexCoord').outputs['Generated']})
    e = n('ShaderNodeTexEnvironment'); e.image = D.images.load(path, check_existing=True); n.l.new(mp.outputs[0], e.inputs[0]); h = n('ShaderNodeHueSaturation', i={'Saturation': sat, 'Color': e.outputs[0]})
    b = n('ShaderNodeBackground', i={'Color': h.outputs[0], 'Strength': st}); n.l.new(b.outputs[0], n('ShaderNodeOutputWorld').inputs[0])
def camera(): c = D.cameras.new('cam'); o = D.objects.new('cam', c); S.collection.objects.link(o); S.camera = o; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.sensor_width = 20.25; c.clip_start = .01; c.clip_end = 400; return o
def look(loc, to, lens=35, focus=None, fstop=4.0, roll=0.0):
    o = S.camera; o.location = loc; q = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y')
    if roll: q = q @ Euler((0, 0, math.radians(roll))).to_quaternion()
    o.rotation_euler = q.to_euler(); c = o.data; c.lens = lens; c.dof.use_dof = fstop < 60; c.dof.focus_distance = (Vector(focus if focus is not None else to) - Vector(loc)).length; c.dof.aperture_fstop = fstop * FS
def setup(w=720, smp=32, thr=.05, exposure=0.0, contrast='AgX - Medium High Contrast'):
    r = S.render; r.engine = 'CYCLES'; r.resolution_x = w; r.resolution_y = w * 16 // 9; r.resolution_percentage = 100; r.use_persistent_data = True; r.image_settings.file_format = 'PNG'
    c = S.cycles; c.device = 'CPU'; c.samples = smp; c.use_adaptive_sampling = True; c.adaptive_threshold = thr; c.adaptive_min_samples = 8; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 6; c.transparent_max_bounces = 48; c.sample_clamp_indirect = 6; c.blur_glossy = 1.0; c.caustics_reflective = False; c.caustics_refractive = False
    if w >= 1000: c.adaptive_threshold = min(thr, .04); c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'; c.denoising_quality = 'HIGH'          # finals: full size, careful denoise; what still changes from frame to frame is averaged out along the motion in compose (common/stab.py)
    S.view_settings.view_transform = 'AgX'; S.view_settings.look = contrast; S.view_settings.exposure = exposure
def render(path): S.render.filepath = path; bpy.ops.render.render(write_still=True)
