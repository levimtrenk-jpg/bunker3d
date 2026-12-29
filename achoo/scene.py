# "achoo": the sneeze close up.  python3 scene.py OUT.png WIDTH SAMPLES [PHASE]     phase: pre (the tickle) | blast
import sys, os, math
H = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else '/home/claude/bunker3d/achoo'; R = os.path.dirname(H)
sys.path[:0] = [R + '/pigeon', R + '/angler', R + '/humans', R + '/dandruff', R + '/crust']
import numpy as np, bpy
from mathutils import Vector, Matrix
import look
look.reset()
from kit import *
import hload, hmotion, hface, hacts
LIB = os.environ.get('HLIB', '/tmp/hlib'); MOC = R + '/humans/mocap/'; WHO = os.environ.get('WHO', 'boy')
OUT, WD, SMP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); PH = sys.argv[4] if len(sys.argv) > 4 else 'blast'
g = np.random.default_rng(3)

def grade_skin(rig):
    """living skin: pores, freckles, a flushed nose and cheeks, a thin film of sweat"""
    body = next(o for o in rig.children_recursive if o.type == 'MESH' and o.name.endswith('.body'))
    hb = rig.pose.bones['head']; hp = rig.matrix_world @ hb.head; face = Vector((hp.x, hp.y, hp.z)); print('head', [round(x, 3) for x in hp], 'tail', [round(x, 3) for x in rig.matrix_world @ hb.tail])
    for ms in body.material_slots:
        m = ms.material
        if not m or not m.node_tree: continue
        for b in [q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED']:
            n = NT(m); v = n('ShaderNodeTexCoord').outputs['Object']; inp = b.inputs['Base Color']; c = inp.links[0].from_socket if inp.links else None
            if c is None: continue
            tip = NOSE; P = n('ShaderNodeNewGeometry').outputs['Position']; ds = n('ShaderNodeVectorMath', operation='DISTANCE', i={1: tuple(tip)}); n.link(P, ds.inputs[0])
            c = n.mix(1.0, c, (.86, .74, .64), blend='MULTIPLY'); c = n.mix(n.m('MULTIPLY', n.ramp(ds.outputs['Value'], .042, .008), .55), c, (.55, .12, .08)); fr = n('ShaderNodeTexVoronoi', feature='F1', i={'Scale': 260.0}); n.link(v, fr.inputs['Vector'])
            c = n.mix(n.m('MULTIPLY', n.m('MULTIPLY', n.ramp(fr.outputs['Distance'], .22, .10), n.ramp(ds.outputs['Value'], .075, .03)), n.m('MULTIPLY', n.ramp(n.noise(v, 45, 3), .50, .60), .55)), c, (.30, .11, .05)); n.link(c, inp)
            old = b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].links else None
            vo = n('ShaderNodeTexVoronoi', feature='F1', i={'Scale': 1150.0}); n.link(v, vo.inputs['Vector']); h = n.m('ADD', n.m('MULTIPLY', n.ramp(vo.outputs['Distance'], .0, .45), .7), n.m('MULTIPLY', n.noise(v, 420, 4, .6), .6))
            q = n('ShaderNodeBump', i={'Strength': .42, 'Distance': .0006}); n.link(h, q.inputs['Height'])
            sp = n('ShaderNodeSeparateXYZ'); n.link(P, sp.inputs[0]); X, Z = n.m('SUBTRACT', sp.outputs[0], float(NOSE[0])), n.m('SUBTRACT', sp.outputs[2], float(NOSE[2])); wob = n.m('MULTIPLY', n.m('SUBTRACT', n.noise(P, 60, 3), .5), .010); gs = lambda a, c, w: n.m('EXPONENT', n.m('MULTIPLY', n.m('POWER', n.m('DIVIDE', n.m('SUBTRACT', a, c), w), 2), -1)); absx = n.m('ABSOLUTE', X)
            crease = lambda phase, k: n.m('POWER', n.m('ABSOLUTE', n.m('COSINE', n.m('MULTIPLY', n.m('ADD', phase, wob), k))), 5)
            w1 = n.m('MULTIPLY', crease(n.m('SUBTRACT', Z, n.m('MULTIPLY', absx, .55)), 520), n.m('MULTIPLY', gs(X, 0, .013), gs(Z, .034, .012)))
            w2 = n.m('MULTIPLY', crease(X, 420), n.m('MULTIPLY', gs(X, 0, .010), gs(Z, .056, .012))); w3 = n.m('MULTIPLY', crease(n.m('ADD', Z, n.m('MULTIPLY', absx, .5)), 560), n.m('MULTIPLY', gs(absx, .056, .010), gs(Z, .034, .015)))
            qw = n('ShaderNodeBump', i={'Strength': .9 if PH == 'blast' else .45, 'Distance': .0016, 'Invert': True} if False else {'Strength': 1.0 if PH == 'blast' else .6, 'Distance': .0055 if PH == 'blast' else .003}); qw.invert = True; n.link(n.m('ADD', n.m('ADD', w1, w2), w3), qw.inputs['Height'])
            if old: n.link(old, qw.inputs['Normal'])
            old = qw.outputs[0]; W3 = n.m('ADD', n.m('ADD', w1, w2), w3); ci = b.inputs['Base Color'].links[0].from_socket; n.link(n.mix(n.m('MULTIPLY', W3, .62 if PH == 'blast' else .35, clamp=True), ci, (.26, .075, .045)), b.inputs['Base Color'])
            if old: n.link(old, q.inputs['Normal'])
            n.link(q.outputs[0], b.inputs['Normal'])
            for l in list(b.inputs['Roughness'].links): m.node_tree.links.remove(l)
            n.link(n.ramp(n.noise(v, 70, 4, .65), .3, .7, .36, .60), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .45

def street():
    """sunny street behind him, far out of focus: lawn, path, trees, a pale house"""
    scan('grass', 'aerial_grass_rock', 2.0, 'world', tint=(1.1, 1.5, .7), sat=1.2, bump=1, dist=.03, haze=False); scan('path', 'Plaster001', 1.4, 'world', tint=(.80, .72, .60), sat=.4, haze=False); scan('house', 'Plaster001', 1.8, 'world', tint=(1.1, .90, .64), sat=.6, haze=False); plain('roof', (.42, .11, .05), .8, (.28, .06, .03), 6, 1, .02, haze=False); plain('bark', (.16, .10, .06), .9, haze=False)
    poly('lawn', [(-40, -10, 0), (40, -10, 0), (40, 60, 0), (-40, 60, 0)], np.array([[0, 1, 2, 3]]), 'grass', False); poly('pth', [(-3, -10, .01), (1.2, -10, .01), (.6, 60, .01), (-1.6, 60, .01)], np.array([[0, 1, 2, 3]]), 'path', False)
    import bmesh
    def bx(c, s, mat): bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); v = np.array([q.co for q in bm.verts]) * s + c; f = [[q.index for q in p.verts] for p in bm.faces]; bm.free(); poly('bx', v, f, mat, False)
    bx((-7.5, 24, 2.2), (7, 5, 4.4), 'house'); bx((-7.5, 24, 4.8), (8, 6, .9), 'roof'); bx((8, 30, 2.4), (8, 6, 4.8), 'house'); bx((8, 30, 5.2), (9, 7, .9), 'roof')
    m, n = look.new('lf'); P = n('ShaderNodeNewGeometry').outputs['Position']; c = n.mix(n.ramp(n.noise(P, 2, 3), .35, .65), (.04, .17, .015), (.20, .36, .03)); d = n('ShaderNodeBsdfDiffuse'); t = n('ShaderNodeBsdfTranslucent'); n.link(c, d.inputs[0]); n.link(c, t.inputs[0]); x = n('ShaderNodeMixShader', i={0: .45}); n.link(d.outputs[0], x.inputs[1]); n.link(t.outputs[0], x.inputs[2]); out(n, x.outputs[0], False)
    for tx_, ty, s in ((3.4, 9, 1.0), (-4.6, 12, 1.2), (6.0, 16, 1.4), (-2.6, 21, 1.2)):
        poly('tr', *tube(np.array([(tx_, ty, 0), (tx_ + .1, ty, 1.4 * s), (tx_, ty, 2.6 * s)]), .14 * s, 10)[:2], 'bark'); k = 9000; q = g.normal(size=(k, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; ctr = np.array((tx_, ty, 3.4 * s)) + q * (g.uniform(.5, 1, k) ** .5)[:, None] * np.array((1.6, 1.6, 1.25)) * s * (1 + .25 * fb3(q * 2 + tx_, 2))[:, None]
        a = g.normal(size=(k, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, g.normal(size=(k, 3))); b /= np.linalg.norm(b, axis=1)[:, None]; w = .075 * s; v = np.stack([ctr - a * w, ctr + b * w * .5, ctr + a * w, ctr - b * w * .5], 1).reshape(-1, 3); poly('lfs', v, np.arange(4 * k).reshape(-1, 4), 'lf', False)

rig = hload.load_character(WHO, LIB, location=(0, 0, 0), yaw=0); hmotion.apply_bvh(rig, MOC + '82_08.bvh', frame_start=1, src_start=30, src_end=30, in_place=True); bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
for o in rig.children_recursive:
    if o.name.endswith('_hair'): o.hide_render = False
bl = PH == 'blast'
def verts(o):
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); a = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', a); a = a.reshape(-1, 3); Mw = np.array(ev.matrix_world); a = a @ Mw[:3, :3].T + Mw[:3, 3]; ev.to_mesh_clear(); return a
body = next(o for o in rig.children_recursive if o.type == 'MESH' and o.name.endswith('.body')); a = verts(body); hb_ = rig.matrix_world @ rig.pose.bones['head'].head; NI = int(np.argmin(np.where((a[:, 2] > hb_.z) & (a[:, 2] < hb_.z + .07) & (abs(a[:, 0] - hb_.x) < .05), a[:, 1], 9)))
hacts.look_at(rig, (-.10, -1.0, .98) if bl else (0, -2.0, 1.9), 0, 1, 90, 91, amount=.72 if bl else .3)
E1 = dict(eyeBlinkLeft=1, eyeBlinkRight=1, eyeSquintLeft=1, eyeSquintRight=1, browDownLeft=1, browDownRight=1, noseSneerLeft=1, noseSneerRight=1, cheekSquintLeft=1, cheekSquintRight=1, jawOpen=.74, mouthStretchLeft=.55, mouthStretchRight=.55, mouthUpperUpLeft=.35, mouthUpperUpRight=.35, mouthLowerDownLeft=.5, mouthLowerDownRight=.5)
E0 = dict(eyeBlinkLeft=.72, eyeBlinkRight=.60, eyeSquintLeft=.5, eyeSquintRight=.5, browInnerUp=1, browDownLeft=.2, noseSneerLeft=.7, noseSneerRight=.85, mouthUpperUpLeft=.35, mouthUpperUpRight=.45, jawOpen=.34, eyeLookUpLeft=.8, eyeLookUpRight=.8)
for o in hface.meshes(rig):
    for kb in o.data.shape_keys.key_blocks: kb.slider_max = 2.0
if bl: E1.update(eyeSquintLeft=1.5, eyeSquintRight=1.5, noseSneerLeft=1.6, noseSneerRight=1.6, cheekSquintLeft=1.5, cheekSquintRight=1.5, browDownLeft=1.5, browDownRight=1.5, eyeBlinkLeft=1.08, eyeBlinkRight=1.08)
hface.key(rig, 1, E1 if bl else E0); bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
a = verts(body); NOSE = a[NI]; tv = verts(next(o for o in rig.children_recursive if 'teeth' in o.name.lower())); hb_ = np.array(rig.matrix_world @ rig.pose.bones['head'].head); FW = NOSE - (hb_ + np.array((0, 0, .02))); FW /= np.linalg.norm(FW); k = tv @ FW; MOUTH = tv[k > np.percentile(k, 93)].mean(0) + FW * .004; print('nose', NOSE.round(3), 'mouth', MOUTH.round(3), 'fw', FW.round(2))
grade_skin(rig); street()
def tousle(n=70000):
    """messy boy's hair: locks that sweep forward and to the side, every strand its own curve; roots come from the old hair cap"""
    old = [o for o in rig.children_recursive if 'hair_strands' in o.name]; rt = []
    for o in rig.children_recursive:
        if 'short02' in o.name: o.hide_render = True
    for o in old:
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); d = e.data; Mx = np.array(o.matrix_world)
        if o.type == 'CURVES':
            k = len(d.points); b = np.zeros(k * 3); d.attributes['position'].data.foreach_get('vector', b); f = np.zeros(len(d.curves) + 1, np.int32); d.curve_offset_data.foreach_get('value', f); rt.append((b.reshape(-1, 3)[f[:-1]]) @ Mx[:3, :3].T + Mx[:3, 3])
        else:
            b = np.zeros(len(d.vertices) * 3); d.vertices.foreach_get('co', b); rt.append(b.reshape(-1, 3) @ Mx[:3, :3].T + Mx[:3, 3])
        o.hide_render = True
    r = np.vstack(rt); print('roots', r.shape, r.min(0).round(3), r.max(0).round(3)); C0 = np.array(((r[:, 0].min() + r[:, 0].max()) / 2, (r[:, 1].min() + r[:, 1].max()) / 2, r[:, 2].max() - .085)); G_ = np.random.default_rng(5); r = r[G_.integers(0, len(r), n)] + G_.normal(size=(n, 3)) * .0009
    nr = r - C0; nr /= np.linalg.norm(nr, axis=1)[:, None]; K = 420; ck = r[G_.integers(0, n, K)]; from scipy.spatial import cKDTree; id_ = cKDTree(ck).query(r)[1]
    top = np.clip((r[:, 2] - C0[2]) / .085, 0, 1); L = (.016 + .040 * top ** 1.2) * (.75 + .5 * G_.random(K))[id_] * G_.uniform(.82, 1.12, n); ang = G_.normal(0, .50, K)[id_]; sweep = np.stack([.55 + .8 * np.sin(ang), -.75 * np.cos(ang), 0 * ang], -1); sweep /= np.linalg.norm(sweep, axis=1)[:, None]
    lift = (.50 + .45 * G_.random(K))[id_]; tg = sweep - (sweep * nr).sum(1)[:, None] * nr; tg /= np.linalg.norm(tg, axis=1)[:, None] + 1e-9; side = np.cross(nr, tg); down = np.array((0, 0, -1.0)); m_ = 9; U = np.linspace(0, 1, m_); fz = G_.normal(0, 1, (n, 2)); ph = G_.uniform(0, 6.28, K)[id_]
    tgw = np.clip(top * 1.5, .25, 1)[:, None]; dirn = tg * tgw + down * (1 - tgw) * .9; P = np.empty((n, m_, 3)); tip = ck[id_] - r
    for j, u in enumerate(U): P[:, j] = r + L[:, None] * (nr * (lift[:, None] * (u - .52 * u * u) * tgw + .10 * u) + dirn * u ** 1.35 * .95 + down * .22 * u * u) + side * (.0042 * np.sin(2.6 * u + ph) * u)[:, None] + tip * (.62 * u ** 1.5) + (side * fz[:, :1] + nr * fz[:, 1:]) * .0011 * u
    hc = bpy.data.hair_curves.new('tous'); hc.add_curves([m_] * n); hc.attributes['position'].data.foreach_set('vector', P.reshape(-1).astype(np.float32)) if 'position' in hc.attributes else hc.points.foreach_set('position', P.reshape(-1).astype(np.float32)); ra = hc.attributes.get('radius') or hc.attributes.new('radius', 'FLOAT', 'POINT'); ra.data.foreach_set('value', np.tile(.000050 * (1 - .75 * U), n).astype(np.float32))
    m, nn = look.new('hairm'); h = nn('ShaderNodeBsdfHairPrincipled', parametrization='MELANIN', i={'Melanin': .80, 'Melanin Redness': .45, 'Roughness': .32, 'Radial Roughness': .42, 'Random Color': .30, 'Random Roughness': .2}); look.out(nn, h.outputs[0], False); hc.materials.append(m); link(bpy.data.objects.new('tous', hc))
tousle()
for o in rig.children_recursive:
    if 'teeth' in o.name.lower():
        for ms in o.material_slots:
            for b in [q for q in ms.material.node_tree.nodes if q.type == 'BSDF_PRINCIPLED']:
                n = NT(ms.material); k = b.inputs['Base Color']
                if k.links: n.link(n.mix(1.0, k.links[0].from_socket, (1.75, 1.62, 1.42), blend='MULTIPLY'), k)
                b.inputs['Roughness'].default_value = .18; b.inputs['Subsurface Weight'].default_value = .2; b.inputs['Subsurface Scale'].default_value = .003
    if 'casualsuit' in o.name: scan('tee', 'Fabric085', .10, 'obj', tint=(2.6, 1.25, .16), sat=.2, bump=1.0, dist=.0012, haze=False, sheen=.2); o.data.materials.clear(); o.data.materials.append(M['tee'])
sky(hdr='kloofendal_48d_partly_cloudy_puresky_2k', sun_az=70, light=.30, view=.92, sat=1.25, top=(.35, .60, .98), topk=.4, gam=1.0); sun(52, 42, 8.0, (1.0, .84, .58), .6); sun(-152, 40, 4.2, (1.0, .86, .66), 1.2)
CAMP = NOSE + np.array((-.26, -.44, -.135)); AX = CAMP - MOUTH; AX /= np.linalg.norm(AX); AX = .62 * FW + .50 * AX + np.array((.10, 0, 0)); AX /= np.linalg.norm(AX); AU = np.cross(AX, (0, 0, 1)); AU /= np.linalg.norm(AU); AV = np.cross(AU, AX)
if bl:
    m, n = look.new('drop'); b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (.93, .97, 1, 1), 'Roughness': .03, 'IOR': 1.33, 'Transmission Weight': .95, 'Specular IOR Level': .9, 'Emission Color': (.85, .94, 1, 1), 'Emission Strength': .16}); out(n, b.outputs[0], False)
    S0, F0 = [], None; import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); S0 = np.array([v.co for v in bm.verts]); F0 = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    Vv, Ff = [], []; k = 5200
    for i in range(k):                                   # a cone of drops: fine mist, thousands of beads, a few big stretched blobs
        d = .02 + g.uniform(0, 1) ** .8 * .42; ang = abs(g.normal()) * .23; ph = g.uniform(0, 6.283); dr = AX * math.cos(ang) + math.sin(ang) * (AU * math.cos(ph) + AV * math.sin(ph)); dr /= np.linalg.norm(dr); p = MOUTH + dr * d + g.normal(size=3) * .004
        r = (.00035 + .0011 * g.random() ** 3) if i > 160 else g.uniform(.0014, .0034); st = 1 + g.uniform(.3, 2.2) * (1 - d); u = np.cross(dr, (0, 0, 1)); u /= np.linalg.norm(u); w = np.cross(dr, u); v = p + r * (S0[:, :1] * dr * st + S0[:, 1:2] * u + S0[:, 2:] * w); Ff.append(F0 + len(Vv) * len(S0)); Vv.append(v)
    poly('drops', np.vstack(Vv), np.vstack(Ff), 'drop')
    for j in range(4):                                   # strings of spit that tear into beads
        t = np.linspace(0, 1, 40); a0, e0 = g.uniform(-.5, .5), g.uniform(-.35, .1); P = MOUTH + AX * (.01 + .24 * t)[:, None] + AU * (.02 * a0 + a0 * .20 * t + .006 * np.sin(9 * t + j))[:, None] + AV * (e0 * .22 * t - .05 * t * t + .004 * np.sin(13 * t))[:, None]; poly('str', *tube(P, .0003 + .0007 * np.clip(np.sin(26 * t + j), 0, 1) ** 2, 8)[:2], 'drop')
    m, n = look.new('mist'); lw = n('ShaderNodeLayerWeight', i={'Blend': .5}); e = n('ShaderNodeEmission', i={'Color': (1, .97, .90, 1), 'Strength': 1.2}); t_ = n('ShaderNodeBsdfTransparent'); x = n('ShaderNodeMixShader'); n.link(n.m('MULTIPLY', n.m('POWER', n.m('SUBTRACT', 1.0, lw.outputs['Facing']), 2.2), .010), x.inputs[0]); n.link(t_.outputs[0], x.inputs[1]); n.link(e.outputs[0], x.inputs[2]); out(n, x.outputs[0], False); Vv, Ff = [], []
    for i in range(110): d = g.uniform(.04, .5); p = MOUTH + AX * d + (AU * g.normal() + AV * g.normal()) * .16 * d; Ff.append(F0 + len(Vv) * len(S0)); Vv.append(p + S0 * (.012 + .10 * d) * g.uniform(.6, 1.2))
    o = poly('mist', np.vstack(Vv), np.vstack(Ff), 'mist'); o.visible_shadow = False
c = bpy.data.cameras.new('c'); o = link(bpy.data.objects.new('c', c)); T = Vector(NOSE + np.array((0, .06, -.015 if bl else .015))); P = T + (Vector((-.26, -.50, -.12)) if bl else Vector((-.20, -.46, -.07))); o.location = P; P = Vector(P); o.rotation_euler = (T - P).to_track_quat('-Z', 'Y').to_euler(); c.lens = 50; c.clip_start = .01; c.clip_end = 500; c.dof.use_dof = True; c.dof.focus_distance = (Vector(NOSE) - P).length; c.dof.aperture_fstop = 7.0 if bl else 4.0
s = bpy.context.scene; s.camera = o; area(tuple(P + Vector((-.3, 0, .35))), tuple(NOSE), .25, 1.1, (1, .95, .88))
s.render.engine = 'CYCLES'; s.cycles.samples = SMP; s.cycles.use_denoising = True; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .03; s.cycles.max_bounces = 10; s.cycles.transparent_max_bounces = 48; s.render.resolution_x = WD; s.render.resolution_y = WD * 16 // 9
s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = float(os.environ.get('EXPO', -.25)); s.render.filepath = os.path.abspath(OUT); s.frame_set(1); bpy.ops.render.render(write_still=True); print('DONE')
