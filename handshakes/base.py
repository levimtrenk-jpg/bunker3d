# "six handshakes": the shared world. 1967, real size in metres. Runs on the tools of the pigeon film (people, cameras, scanned materials).
import os, sys, math, json, re; D1 = os.path.dirname(os.path.abspath(__file__)); R1 = os.path.dirname(D1); sys.path[:0] = [R1 + '/pigeon']
from film import *; import film as PF, kit; REG.clear(); PF.SHOTS.clear(); sys.path.insert(0, D1)
from act import Arm
A1 = D1 + '/assets'; HEF, LAF = R1 + '/popcorn/rubik-he.ttf', R1 + '/popcorn/rubik-la.ttf'; WARM, COLD = (1.0, .74, .48), (.50, .72, 1.0); UP, DN = Vector((0, 0, 1)), Vector((0, 0, -1))
def _img(name, nc=False):
    p = next(q for q in (f'{A1}/tex/{name}.jpg', f'{A1}/tex/{name}.png', f'{kit.AS}/tex/{name}.jpg') if os.path.exists(q)); k = name + ('_nc' if nc else ''); im = D.images.get(k)
    if not im: im = D.images.load(p); im.name = k; im.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'
    return im
kit.img = _img
_scan = scan
def scan(name, tex, size, kind='world', **k): k.setdefault('haze', False); return _scan(name, tex, size, kind, **k)
_plain = plain
def plain(name, col, rough=.6, *a, **k): k.setdefault('haze', False); return _plain(name, col, rough, *a, **k)
def pano(name, rot=0, light=1.0, view=1.0, tint=(1, 1, 1), sat=1.0, gam=1.0, flip=False):
    """a photographed place all around: it lights the scene and, out of focus, it is the far background"""
    w = D.worlds.new('pano'); look.S.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); n = NT(w); tc = n('ShaderNodeTexCoord'); mp = n('ShaderNodeMapping', i={'Rotation': (0, 0, math.radians(rot)), 'Scale': (-1 if flip else 1, 1, 1)}); n.link(tc.outputs['Generated'], mp.inputs[0]); t = n('ShaderNodeTexEnvironment'); p = f'{A1}/hdr/{name}.hdr'; t.image = D.images.load(p if os.path.exists(p) else f'{kit.AS}/hdr/{name}.hdr', check_existing=True); n.link(mp.outputs[0], t.inputs[0]); c = hsv(n, t.outputs[0], .5, sat, 1.0); c = n.mix(1.0, c, tint, blend='MULTIPLY'); g = n('ShaderNodeGamma', i={'Gamma': gam}); n.link(c, g.inputs[0])
    a, b = (n('ShaderNodeBackground', i={'Strength': k}) for k in (light, view)); n.link(c, a.inputs[0]); n.link(g.outputs[0], b.inputs[0]); lp = n('ShaderNodeLightPath'); q = n('ShaderNodeMixShader'); n.link(lp.outputs['Is Camera Ray'], q.inputs[0]); n.link(a.outputs[0], q.inputs[1]); n.link(b.outputs[0], q.inputs[2]); o = n('ShaderNodeOutputWorld'); n.link(q.outputs[0], o.inputs[0]); w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 1024
_GL = {}
def model(name, pick=None, loc=(0, 0, 0), rz=0, sc=1.0, tint=None, val=1.0, sat=1.0, rough=None):
    """a scanned object of the period (Poly Haven, CC0). pick = part of the name of the pieces wanted"""
    if name not in _GL or _GL[name][0] is not look.S:
        old = set(D.objects); bpy.ops.object.select_all(action='DESELECT') if bpy.context.view_layer.objects.active else None; bpy.ops.import_scene.gltf(filepath=f'{A1}/models/{name}/{name}.gltf'); bpy.context.view_layer.update(); L = []
        for o in set(D.objects) - old:
            if o.type == 'MESH': m = o.matrix_world.copy(); o.parent = None; o.matrix_world = m; L.append(o)
        for o in set(D.objects) - old - set(L): D.objects.remove(o)
        for o in L: o.hide_render = True; o.hide_viewport = True
        _GL[name] = (look.S, sorted(L, key=lambda o: o.name))
    R = []; e = link(D.objects.new(name, None)); e.location = loc; e.rotation_euler = (0, 0, math.radians(rz)); e.scale = (sc,) * 3
    for o in _GL[name][1]:
        if pick and not any(p in o.name for p in ([pick] if isinstance(pick, str) else pick)): continue
        q = link(D.objects.new(o.name, o.data)); q.matrix_basis = o.matrix_world.copy(); q.parent = e; R.append(q)
        if tint or val != 1 or sat != 1 or rough:
            q.data = o.data.copy()
            for i, m in enumerate(q.data.materials):
                m = m.copy(); q.data.materials[i] = m; n = NT(m); b = next((x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)
                if b and b.inputs['Base Color'].links: s_ = b.inputs['Base Color'].links[0].from_socket; n.link(n.mix(1.0, hsv(n, s_, .5, sat, val), tint or (1, 1, 1), blend='MULTIPLY'), b.inputs['Base Color'])
                if b and rough: [n.l.remove(l) for l in list(b.inputs['Roughness'].links)]; b.inputs['Roughness'].default_value = rough
    return e, R
def bx(c, s, mat, bev=.004, R=None, rest=None): v, f = box(c, s, R, bev); return poly('bx', v, f, mat, rest=v if rest is None else v + V(*rest))
def cyl(c, r, h, mat, k=24, axis=2, r2=None):
    P = np.zeros((2, 3)); P[0, axis] = -h / 2; P[1, axis] = h / 2; r2 = r if r2 is None else r2; e = min(.12 * r, .3 * h); q = np.zeros((4, 3)); q[:, axis] = [-h / 2, -h / 2 + e, h / 2 - e, h / 2]; return poly('cyl', *[x if i else x + V(*c) for i, x in enumerate(tube(q, [r - e, r, r2, r2 - e], k))], mat)
FACE = lambda *k: {**{q: 0 for d_ in (hface.SCARED, hface.SURPRISE, hface.FOCUS, hface.SMILE, hface.BLINK) for q in d_}, **{a: b for d_ in k for a, b in d_.items()}}
CALM = FACE(dict(eyeBlinkLeft=0, eyeBlinkRight=0, mouthSmileLeft=.25, mouthSmileRight=.25)); WARMF = FACE(dict(eyeBlinkLeft=.05, eyeBlinkRight=.05, mouthSmileLeft=.62, mouthSmileRight=.62, cheekSquintLeft=.3, cheekSquintRight=.3)); BLINK = lambda f: {**f, 'eyeBlinkLeft': 1, 'eyeBlinkRight': 1}
