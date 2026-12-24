# shared kit for the pigeon film: node helper, scanned materials with distance haze, sky, terrain, scattering, fire cards
import bpy, os, sys, math, numpy as np
D0 = os.path.dirname(os.path.abspath(__file__)); AS = D0 + '/assets'
sys.path[:0] = [D0, D0 + '/../angler', D0 + '/../humans', D0 + '/../dandruff', D0 + '/../crust']
import look
from look import NT, area, point, render
from mathutils import Vector, Matrix, Euler
D, M = bpy.data, look.M; V = lambda *a: np.array(a, float); HAZE = {}
def S(): return look.S
def link(o): look.S.collection.objects.link(o); return o
# ---------- noise (vectorised gradient noise, 2D and 3D) ----------
_p = np.random.default_rng(7).permutation(4096).astype(np.int32)
def _h(i, j, k=0): return _p[(_p[(_p[i & 4095] + j) & 4095] + k) & 4095]
from numba import njit, prange
@njit(parallel=True, fastmath=True, cache=True)
def _pn(x, y, P):
    o = np.empty(x.size)
    for i in prange(x.size):
        xi, yi = math.floor(x[i]), math.floor(y[i]); a, b = x[i] - xi, y[i] - yi; u = a * a * a * (a * (a * 6 - 15) + 10); v = b * b * b * (b * (b * 6 - 15) + 10); r = 0.0
        for p in (0, 1):
            for q in (0, 1): h = P[(P[(P[(int(xi) + p) & 4095] + int(yi) + q) & 4095]) & 4095] * (2 * math.pi / 4096); r += (math.cos(h) * (a - p) + math.sin(h) * (b - q)) * (u if p else 1 - u) * (v if q else 1 - v)
        o[i] = r * 1.5
    return o
def pn(x, y): x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); return _pn(x.ravel(), y.ravel(), _p).reshape(x.shape)
def fb(x, y, o=5, g=.5, l=2.03):
    r, a = 0, 1
    for i in range(o): r = r + a * pn(x + 17.3 * i, y - 9.1 * i); x, y, a = x * l, y * l, a * g
    return r
def pn3(p):
    i = np.floor(p).astype(np.int64); f = p - i; u = f * f * f * (f * (f * 6 - 15) + 10); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                h = _h(i[:, 0] + a, i[:, 1] + b, i[:, 2] + c); t = h * (2 * np.pi / 4096); z = ((h * 37) % 4096) / 2048 - 1; q = np.sqrt(1 - z * z); w = (u[:, 0] if a else 1 - u[:, 0]) * (u[:, 1] if b else 1 - u[:, 1]) * (u[:, 2] if c else 1 - u[:, 2])
                r = r + w * (q * np.cos(t) * (f[:, 0] - a) + q * np.sin(t) * (f[:, 1] - b) + z * (f[:, 2] - c))
    return r * 1.6
def fb3(p, o=4, g=.5):
    r, a = 0, 1
    for i in range(o): r = r + a * pn3(p + 13.7 * i); p, a = p * 2.03, a * g
    return r
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def ease(u): u = min(1, max(0, u)); return u * u * u * (u * (u * 6 - 15) + 10)
# ---------- materials ----------
def out(n, sh, haze=True, disp=None):
    """distance haze: far things melt into the sky colour, warmer on the sunset side (camera rays only)"""
    o = n('ShaderNodeOutputMaterial')
    if not haze or not HAZE: n.link(sh, o.inputs[0]); return o
    lp = n('ShaderNodeLightPath'); cd = n('ShaderNodeCameraData'); ge = n('ShaderNodeNewGeometry'); dt = n('ShaderNodeVectorMath', operation='DOT_PRODUCT', i={1: tuple(-x for x in HAZE['sun'])}); n.link(ge.outputs['Incoming'], dt.inputs[0])
    f = n.m('MULTIPLY', n.m('SUBTRACT', 1.0, n.m('EXPONENT', n.m('MULTIPLY', n.m('MAXIMUM', n.m('SUBTRACT', cd.outputs['View Distance'], HAZE.get('near', 0)), 0), -1 / HAZE['far']))), n.m('MULTIPLY', lp.outputs['Is Camera Ray'], HAZE.get('max', .96)))
    e = n('ShaderNodeEmission', i={'Strength': 1.0}); e.name = 'hz'; n.link(n.mix(n.ramp(dt.outputs['Value'], -.2, 1.0), HAZE['cool'], HAZE['warm']), e.inputs[0]); q = n('ShaderNodeMixShader'); n.link(f, q.inputs[0]); n.link(sh, q.inputs[1]); n.link(e.outputs[0], q.inputs[2]); n.link(q.outputs[0], o.inputs[0]); return o
def img(name, nc=False):
    p = f'{AS}/tex/{name}.jpg'; k = name + ('_nc' if nc else ''); im = D.images.get(k)
    if not im: im = D.images.load(p); im.name = k; im.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'
    return im
def coord(n, kind):
    """world = by place (terrain, buildings), rest = by the attribute, obj = object space"""
    return n('ShaderNodeNewGeometry').outputs['Position'] if kind == 'world' else n.attr('rest', True) if kind == 'rest' else n('ShaderNodeTexCoord').outputs['UV' if kind == 'uv' else 'Object']
def tx(n, v, name, size, nc=False, blend=.25, rot=0, flat=False):
    mp = n('ShaderNodeMapping', i={'Scale': (1 / size,) * 3, 'Rotation': (0, 0, rot)}); n.link(v, mp.inputs[0]); t = n('ShaderNodeTexImage', projection='FLAT' if flat else 'BOX', image=img(name, nc)); 
    if not flat: t.projection_blend = blend
    n.link(mp.outputs[0], t.inputs[0]); return t.outputs[0]
def hsv(n, c, h=.5, s=1.0, v=1.0): q = n('ShaderNodeHueSaturation', i={'Hue': h, 'Saturation': s, 'Value': v}); n.link(c, q.inputs['Color']); return q.outputs[0]
def scan(name, tex, size, kind='world', tint=None, tk=1.0, sat=1.0, val=1.0, hue=.5, bump=.6, dist=.02, rough=(.62, .95), spec=.25, dirt=None, dk=.5, dsc=2.0, haze=True, flat=False, sheen=0, sss=0, trans=0):
    """photo scanned surface: colour photo, relief from its height map, roughness photo, large soft variation so tiles never show"""
    m, n = look.new(name); v = coord(n, kind); c = hsv(n, tx(n, v, tex + '_diff', size, flat=flat), hue, sat, val)
    if tint: c = n.mix(tk, c, tint, blend='MULTIPLY')
    big = n.noise(v, .37 / size, 4, .6); c = n.mix(1.0, c, n.mix(n.ramp(big, .3, .7), (.70, .70, .72), (1.18, 1.15, 1.10)), blend='MULTIPLY')
    if dirt: c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, dsc / size, 5, .65, .3), .45, .70), dk), c, dirt)
    h = n.m('ADD', tx(n, v, tex + '_disp', size, True, flat=flat), n.m('MULTIPLY', n.noise(v, 22 / size, 4, .6), .12)); b = n('ShaderNodeBsdfPrincipled', i={'Specular IOR Level': spec, 'Sheen Weight': sheen, 'Subsurface Weight': sss, 'Subsurface Scale': .01, 'Transmission Weight': trans}); n.link(c, b.inputs['Base Color'])
    q = n('ShaderNodeBump', i={'Strength': bump, 'Distance': dist}); n.link(h, q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); n.link(n.ramp(tx(n, v, tex + '_rough', size, True, flat=flat), .1, .9, *rough), b.inputs['Roughness']); out(n, b.outputs[0], haze); return m
def plain(name, col, rough=.6, var=None, sc=20, bump=.3, dist=.004, spec=.3, metal=0, emi=None, es=0, kind='rest', haze=True, sss=0, srad=(1, .4, .25), ssc=.01, sheen=0, coat=0, dirt=None, dk=.5, dsc=6):
    """painted / dyed / metal surface with colour drift, dirt and fine relief"""
    m, n = look.new(name); v = coord(n, kind); b = n('ShaderNodeBsdfPrincipled', i={'Specular IOR Level': spec, 'Metallic': metal, 'Subsurface Weight': sss, 'Subsurface Radius': srad, 'Subsurface Scale': ssc, 'Sheen Weight': sheen, 'Coat Weight': coat, 'Coat Roughness': .2}); a = n.noise(v, sc, 5, .62, .3); c = n.mix(n.ramp(a, .32, .68), col, var or tuple(x * .6 for x in col))
    if dirt: c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, dsc, 6, .7, .6), .46, .68), dk), c, dirt)
    n.link(c, b.inputs['Base Color']); n.link(n.ramp(n.noise(v, sc * 1.7, 4, .6), .3, .7, max(.05, rough - .10), min(1, rough + .12)), b.inputs['Roughness'])
    if emi: b.inputs['Emission Color'].default_value = (*emi, 1); b.inputs['Emission Strength'].default_value = es
    q = n('ShaderNodeBump', i={'Strength': bump, 'Distance': dist}); n.link(n.m('ADD', n.noise(v, sc * 3, 5, .65), n.m('MULTIPLY', a, .6)), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); out(n, b.outputs[0], haze); return m
def emit(name, col, s, haze=False): m, n = look.new(name); e = n('ShaderNodeEmission', i={'Color': (*col, 1), 'Strength': s}); e.name = 'e'; out(n, e.outputs[0], haze); return m
# ---------- sky ----------
def sky(hdr='dusk', sun_az=90, src_az=0, light=.35, view=.45, tint=(1, 1, 1), sat=1.55, top=(.10, .17, .40), topk=.85, lo=0.0, hi=.55, gam=None, lift=1.0, gold=0.0):
    """photographed sky; `sun_az` = where the bright side goes (degrees from +X). The top is graded toward night blue. The ground half is hidden behind the terrain."""
    w = D.worlds.new('sky'); look.S.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); n = NT(w); tc = n('ShaderNodeTexCoord'); s = n('ShaderNodeSeparateXYZ'); n.link(tc.outputs['Generated'], s.inputs[0]); z = n.m('MAXIMUM', s.outputs[2], .02)
    cb = n('ShaderNodeCombineXYZ'); n.link(s.outputs[0], cb.inputs[0]); n.link(s.outputs[1], cb.inputs[1]); n.link(n.m('MULTIPLY', z, lift) if lift != 1 else z, cb.inputs[2]); mp = n('ShaderNodeMapping', i={'Rotation': (0, 0, math.radians(src_az - sun_az))}); n.link(cb.outputs[0], mp.inputs[0]); nz = n('ShaderNodeVectorMath', operation='NORMALIZE'); n.link(mp.outputs[0], nz.inputs[0])
    t = n('ShaderNodeTexEnvironment'); t.image = D.images.load(f'{AS}/hdr/{hdr}.hdr', check_existing=True); n.link(nz.outputs[0], t.inputs[0]); c = hsv(n, t.outputs[0], .5, sat, 1.0); c = n.mix(1.0, c, tint, blend='MULTIPLY'); g = n.m('MULTIPLY', n.ramp(z, lo, hi), topk); c = n.mix(g, c, n.mix(1.0, c, top, blend='MULTIPLY'))
    if gold:          # low sun: cream and gold along the horizon, warm lit cloud tops, a softer blue above
        lm = n('ShaderNodeRGBToBW'); n.link(c, lm.inputs[0]); c = n.mix(n.m('MULTIPLY', n.ramp(lm.outputs[0], .35, 1.1), gold), c, n.mix(1.0, c, (1.30, .98, .66), blend='MULTIPLY')); az = n('ShaderNodeVectorMath', operation='DOT_PRODUCT', i={1: (math.cos(math.radians(sun_az)), math.sin(math.radians(sun_az)), 0)}); n.link(tc.outputs['Generated'], az.inputs[0]); w_ = n.ramp(az.outputs['Value'], -.6, 1.0, .45, 1.0); c = n.mix(n.m('MULTIPLY', n.m('MULTIPLY', n.m('POWER', n.ramp(s.outputs[2], .27, .0), 1.25), n.m('ADD', .35, n.m('MULTIPLY', w_, .65))), .85 * gold), c, (1.05, .74, .42))
    a, b = (n('ShaderNodeBackground', i={'Strength': k}) for k in (light, view)); n.link(c, a.inputs[0]); gm = n('ShaderNodeGamma', i={'Gamma': gam or (1.35 if hdr == 'dusk' else .92)}); n.link(c, gm.inputs[0]); n.link(gm.outputs[0], b.inputs[0]); lp = n('ShaderNodeLightPath'); q = n('ShaderNodeMixShader'); n.link(lp.outputs['Is Camera Ray'], q.inputs[0]); n.link(a.outputs[0], q.inputs[1]); n.link(b.outputs[0], q.inputs[2]); o = n('ShaderNodeOutputWorld'); n.link(q.outputs[0], o.inputs[0]); w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 512
def sun(az, el, power, col, ang=1.5): l = D.lights.new('sun', 'SUN'); l.energy = power; l.color = col; l.angle = math.radians(ang); o = D.objects.new('sun', l); a, e = math.radians(az), math.radians(el); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); return link(o)
# ---------- meshes ----------
def poly(name, v, f, mat, smooth=True, rest=None, tags=None, uv=None, mats=None, mi=None):
    """v (N,3), f list of polygons or (M,k) array"""
    me = D.meshes.new(name); f = np.asarray(f, np.int32) if not isinstance(f, list) else f
    if isinstance(f, np.ndarray): k = f.shape[1]; me.vertices.add(len(v)); me.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, k, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(f), k, np.int32)); me.update(calc_edges=True)
    else: me.from_pydata([tuple(map(float, p)) for p in v], [], f)
    a = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.asarray(v if rest is None else rest, np.float32).ravel())
    for k, t in (tags or {}).items(): a = me.attributes.new(k, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(t, np.float32).ravel())
    if uv is not None: l = me.uv_layers.new(name='uv'); i = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', i); l.data.foreach_set('uv', np.asarray(uv, np.float32)[i].ravel())
    for q in (mats or [mat]): me.materials.append(M[q] if isinstance(q, str) else q)
    if mi is not None: me.polygons.foreach_set('material_index', np.asarray(mi, np.int32))
    me.polygons.foreach_set('use_smooth', np.full(len(me.polygons), smooth)); o = D.objects.new(name, me); return link(o)
def grid(nx, ny): i = np.arange(nx * ny).reshape(ny, nx); return np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
def tube(P, r, k=10, cap=True, twist=0):
    """swept tube with smooth frames; r = number, list or (n,k) array of radii. returns v, f(quads+tri fans as quads), along, uv"""
    P = np.asarray(P, float); n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; u = np.cross(T[0], (0, 0, 1) if abs(T[0][2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); U = []
    for t in T: u = u - t * (u @ t); u /= np.linalg.norm(u) + 1e-9; U.append(u.copy())
    U = np.array(U); W = np.cross(T, U); a = np.linspace(0, 2 * np.pi, k, endpoint=False)[None] + twist * np.linspace(0, 1, n)[:, None]; R = np.broadcast_to(np.asarray(r, float).reshape(n, -1) if np.ndim(r) else np.full((n, 1), r), (n, k)); v = P[:, None] + (np.cos(a) * R)[..., None] * U[:, None] + (np.sin(a) * R)[..., None] * W[:, None]; v = v.reshape(-1, 3)
    i = np.arange(n * k).reshape(n, k); f = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)
    if cap:
        b = len(v); v = np.vstack([v, P[0], P[-1]]); j = np.arange(0, k, 2); f = np.vstack([f, np.stack([np.full(len(j), b), i[0][(j + 2) % k], i[0][(j + 1) % k], i[0][j]], -1), np.stack([np.full(len(j), b + 1), i[-1][j], i[-1][(j + 1) % k], i[-1][(j + 2) % k]], -1)])
    return v, f
def merge(L):
    V_, F_, b = [], [], 0
    for v, f in L: V_.append(np.asarray(v)); F_.append(np.asarray(f) + b); b += len(v)
    return np.vstack(V_), np.vstack(F_)
def sphere(k=24, m=16):
    """quad sphere (poles closed with thin quads)"""
    a = np.linspace(0, 2 * np.pi, k, endpoint=False); t = np.linspace(.0001, np.pi - .0001, m); v = np.stack([np.sin(t)[:, None] * np.cos(a), np.sin(t)[:, None] * np.sin(a), np.repeat(np.cos(t)[:, None], k, 1)], -1).reshape(-1, 3); i = np.arange(m * k).reshape(m, k); return v, np.stack([i[:-1], i[1:], np.roll(i, -1, 1)[1:], np.roll(i, -1, 1)[:-1]], -1).reshape(-1, 4)
def box(c, s, R=None, bev=0):
    """bevelled box as vertices + quads (3x3 patches keep the edges round)"""
    s = np.asarray(s, float) / 2; b = min(bev, s.min() * .9); q = []; F_ = []
    ax = [[-1, -1, 1, 1], [-1, 1, 1, -1]]; L = []
    for a in range(3):
        for sg in (-1, 1):
            g = [np.array([-1., -1, 1, 1]), np.array([-1., -1, 1, 1])]; e = [0, 1]; pts = np.zeros((4, 4, 3)); o = [(a + 1) % 3, (a + 2) % 3]
            for i in range(4):
                for j in range(4): p = np.zeros(3); p[a] = sg * (s[a] - (b if i in (0, 3) or j in (0, 3) else 0) * .3); p[o[0]] = (-1, -1, 1, 1)[i] * (s[o[0]] - (0 if i in (0, 3) else b) - (b * .3 if i in (0, 3) else 0)); p[o[1]] = (-1, -1, 1, 1)[j] * (s[o[1]] - (0 if j in (0, 3) else b) - (b * .3 if j in (0, 3) else 0)); pts[i, j] = p
            f = grid(4, 4); L.append((pts.reshape(-1, 3), f if sg < 0 else f[:, ::-1]))
    v, f = merge(L); v = v @ np.asarray(R).T if R is not None else v; return v + np.asarray(c, float), f
def rot(rx=0, ry=0, rz=0): return np.array(Euler([math.radians(a) for a in (rx, ry, rz)]).to_matrix())
def place(o, loc, rotz=0, sc=1, rx=0, ry=0): o.location = loc; o.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rotz)); o.scale = (sc,) * 3 if np.isscalar(sc) else sc; return o
def inst(o, loc, r=(0, 0, 0), sc=1): q = D.objects.new(o.name, o.data); q.location = loc; q.rotation_euler = r; q.scale = (sc,) * 3 if np.isscalar(sc) else sc; return link(q)
def asset(name):
    with D.libraries.load(f'{AS}/{name}.blend') as (a, b): b.objects = a.objects
    r = [o for o in b.objects if o and o.type == 'MESH']; [link(o) for o in r]; return r
def tint(o, mul, val=1.0, sat=1.0, haze=True):
    """regrade the photo material of a library object and add our haze"""
    for m in {s.material for s in o.material_slots if s.material}:
        if m.get('t'): continue
        m['t'] = 1; n = NT(m); b = next((q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'), None); l = b.inputs['Base Color'].links if b else ()
        if l: s_ = l[0].from_socket; n.link(n.mix(1.0, hsv(n, s_, .5, sat, val), mul, blend='MULTIPLY'), b.inputs['Base Color'])
        ou = next(q for q in m.node_tree.nodes if q.type == 'OUTPUT_MATERIAL' and q.is_active_output); sh = ou.inputs[0].links[0].from_socket
        if haze and HAZE: k = out(n, sh); m.node_tree.nodes.remove(ou); k.is_active_output = True
# ---------- fire ----------
FIRE = {}
def firepics(name):
    if name not in FIRE: z = np.load(f'{D0}/cache/{name}.npz'); FIRE[name] = (z['heat'], z['smoke'])
    return FIRE[name]
class Fire:
    """bonfire = a card that always faces the camera, showing the solver's flames, plus lights that follow their strength. h = flame box height in metres"""
    def __init__(s, loc, h=3.4, name='fireA', power=900, seed=0, phase=0, smoke=.2, lights=3, gain=1.0, embers=0, spark_r=.0042):
        s.H, s.K = firepics(name); s.loc = np.array(loc, float); s.h = h; s.pw = power; s.ph = phase; s.lv = 1.0; N, a, b = s.H.shape; w = h * b / a; s.im = D.images.new(f'fi{id(s)}', b, a, alpha=False, float_buffer=True); s.im.colorspace_settings.name = 'Non-Color'
        m, n = look.new(f'fire{id(s)}'); t = n('ShaderNodeTexImage', image=s.im, extension='CLIP', interpolation='Cubic'); 
        uv = n('ShaderNodeTexCoord').outputs['UV']; s.mv = n('ShaderNodeCombineXYZ', i={0: seed * 3.7, 1: 0.0, 2: seed * 1.9}); k0 = max(1.0, h / 1.1)          # licks finer than the solver's grid: thin sheets that stream upwards and tear the edge
        def up(sx, sy, det, d=.6): q = n('ShaderNodeVectorMath', operation='MULTIPLY_ADD', i={0: uv, 1: (sx * k0 ** .5, sy * k0 ** .5, 1), 2: s.mv.outputs[0]}); return n('ShaderNodeTexNoise', i={'Scale': 1.0, 'Detail': det, 'Roughness': .62, 'Distortion': d, 'Vector': q.outputs[0]})
        w1 = up(7, 3.0, 3); wv = n('ShaderNodeVectorMath', operation='MULTIPLY_ADD', i={0: w1.outputs['Color'], 1: (.050, .022, 0), 2: (-.025, -.011, 0)}); ad0 = n('ShaderNodeVectorMath', operation='ADD', i={0: uv, 1: wv.outputs[0]}); n.link(ad0.outputs[0], t.inputs[0]); fil = up(10, 4.4, 5, 1.7).outputs[0]; sp = n('ShaderNodeSeparateColor'); n.link(t.outputs[0], sp.inputs[0]); s.g = n('ShaderNodeValue'); s.g.outputs[0].default_value = gain
        h_ = n.m('MULTIPLY', n.m('MULTIPLY', n.m('POWER', n.m('MAXIMUM', sp.outputs[0], 0), 1.45), 1.12), s.g.outputs[0]); h_ = n.m('MULTIPLY', h_, n.ramp(fil, .30, .70, .66, 1.20)); cr = n('ShaderNodeValToRGB'); n.link(h_, cr.inputs[0]); el = cr.color_ramp.elements       # black-body like: deep red skirt, orange body, yellow core
        for i, (p, c) in enumerate(((0, (0, 0, 0)), (.16, (.05, .004, .0)), (.34, (.42, .038, .001)), (.55, (1.35, .26, .004)), (.76, (2.3, .82, .018)), (1.0, (3.2, 1.75, .07)))):
            e_ = el[i] if i < 2 else el.new(p); e_.position = p; e_.color = (*c, 1)
        e = n('ShaderNodeEmission', i={'Strength': 1.0}); n.link(cr.outputs[0], e.inputs[0]); tr = n('ShaderNodeBsdfTransparent'); sm = n.m('MULTIPLY', n.m('SUBTRACT', 1.0, n.m('MULTIPLY', n.ramp(sp.outputs[1], .10, .9), smoke)), n.ramp(h_, .20, .62, 1.0, .10)); cc = n('ShaderNodeCombineColor'); [n.link(sm, cc.inputs[i]) for i in range(3)]; n.link(cc.outputs[0], tr.inputs[0]); ad = n('ShaderNodeAddShader'); n.link(e.outputs[0], ad.inputs[0]); n.link(tr.outputs[0], ad.inputs[1]); out(n, ad.outputs[0], False)
        s.o = poly('fire', [(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], np.array([[0, 1, 2, 3]]), m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); s.o.location = loc; s.o.visible_diffuse = s.o.visible_shadow = s.o.visible_glossy = False
        g = np.random.default_rng(seed + 3); s.L = [(point(tuple(s.loc + V(g.normal() * .10 * h * .3, g.normal() * .10 * h * .3, h * z)), .10 * h, power * k, c), k, V(0, 0, h * z)) for z, k, c in ((.16, .45, (1.0, .36, .09)), (.34, .40, (1.0, .42, .12)), (.55, .20, (1.0, .50, .18)))[:lights]] if power else []
        s.sp = None
        if embers:
            s.em = [(g.uniform(0, 3), g.uniform(.9, 2.2), g.uniform(0, 6.3), g.uniform(.05, .5), g.uniform(1.4, 3.0), g.uniform(.5, 1.4), g.uniform(2, 7)) for _ in range(embers)]; s.r = spark_r; s.sp = None; s.sm = f'spark{id(s)}'; emit(s.sm, (1.0, .16, .012), 5)
    def rad(s, q):
        y, x = np.mgrid[0:q[0], 0:q[1]]; return (ss(np.abs(x / q[1] - .5), .46, .20) * ss(y / q[0], .02, .35)).astype(np.float32)
    def frame(s, t, cam, level=1.0, grow=1.0):
        s.mv.inputs[1].default_value = -(t + s.ph) * 4.2; s.mv.inputs[2].default_value = (t + s.ph) * .9 + s.ph; N = len(s.H); f = ((t + s.ph) * 30) % (2 * N - 2); f = f if f < N else 2 * N - 2 - f; i = int(f); i2 = min(N - 1, i + 1); u = f - i; mx = lambda A: ((A[i] * (1 - u) + A[i2] * u) / 255.0); a = mx(s.H).astype(np.float32); b = mx(s.K).astype(np.float32)
        px = np.ones((*a.shape, 4), np.float32); edge = np.minimum(1, np.minimum(np.arange(a.shape[1]), np.arange(a.shape[1])[::-1]) / 9)[None] * np.clip((np.arange(a.shape[0])[::-1][:, None] - 90 * np.clip(np.abs(np.arange(a.shape[1]) / a.shape[1] - .5) - .06, 0, 1)[None] ** 1.0) / 22, 0, 1) * np.minimum(1, np.arange(a.shape[0]) / 26)[:, None]; px[..., 0] = a * edge * level; px[..., 1] = b * edge * s.rad(a.shape); s.im.pixels.foreach_set(px[::-1].ravel()); s.im.update(); s.im.update_tag()
        s.o.scale = (.45 + .55 * min(1, grow * 1.4), 1, max(.02, grow)); d = np.array(cam, float) - s.loc; s.o.rotation_euler = (0, 0, math.atan2(d[1], d[0]) + math.pi / 2); q = float((a ** 3).mean()) * 9
        fl = .82 + .13 * math.sin(11.3 * t + s.ph * 5) + .09 * math.sin(23.1 * t + 2 + s.ph) + .07 * math.sin(37 * t + 1)
        for j, (l, k, p) in enumerate(s.L): l.data.energy = s.pw * k * level * fl * (1 + .10 * math.sin(17 * t + j * 2)); l.location = s.loc + p + V(math.sin(7 * t + j * 2) * .05, math.cos(8.3 * t + j) * .05, .06 * math.sin(9.7 * t + j)) * s.h * .4
        if getattr(s, 'sm', None): s.sparks(t + s.ph, level)
        return fl
    def sparks(s, t, level):
        if s.sp: D.objects.remove(s.sp); s.sp = None
        L = []
        for t0, life, a, r, v, amp, fr in s.em:
            u = ((t + t0) % life) / life
            if level <= 0 or t - u * life < getattr(s, 'born', -99): continue
            def P(x): z = v * x * life * (1 - .25 * x); return V(r * math.cos(a) * (1 + x * 1.4) + .22 * amp * x * math.sin(fr * x * 3 + a) + .5 * x * x, r * math.sin(a) * (1 + x) + .22 * amp * x * math.cos(fr * x * 2.6 + a), .35 * s.h * .3 + z) * (s.h / 3.4)
            p, q = P(u), P(min(1, u + .010 / life)); k = s.r * (1 - u) ** .5 * (.6 + .6 * ((a * 7) % 1)); L.append(tube(np.linspace(p, q, 3), [k * .6, k, k * .5], 6))
        if L: v, f = merge(L); s.sp = poly('sp', v + s.loc, f, s.sm, smooth=False); s.sp.visible_diffuse = s.sp.visible_shadow = False
def cam(loc, tgt, lens=35, focus=None, fstop=4.0, roll=0.0): c = look.camera(tuple(loc), tuple(tgt), lens, focus, fstop, roll); c.data.clip_end = 20000; return c
def begin(w=540, smp=32, thr=.04, expo=0.0, haze=None, look_='AgX - Medium High Contrast'):
    look.reset(); HAZE.clear(); HAZE.update(haze or {}); FIRE.clear(); look.settings(w, w * 16 // 9, smp, thr); r = look.S; r.view_settings.exposure = expo + float(os.environ.get('EXPO', 0)); r.view_settings.look = look_; c = r.cycles; c.transparent_max_bounces = 24; c.sample_clamp_indirect = 6; c.use_light_tree = True; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'; c.denoising_quality = 'HIGH'; r.render.motion_blur_shutter = .22; return r
