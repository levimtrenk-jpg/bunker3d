# close-up hands and feet of the library people, baked dense, with real wrinkle geometry that can grow (amp 0..1). units: cm
import bpy, os, sys, math, types, importlib.util, numpy as np
from mathutils import Vector, Matrix, Euler
def setup(NS):
    """NS: the film's globals (look, kit helpers). gives Hand9, Foot9"""
    D, M, look, poly = NS['D'], NS['M'], NS['look'], NS['poly']; R = NS['R9']; sys.path.insert(0, R + '/humans')
    pl = open(R + '/pen/look.py').read(); q = dict(bpy=bpy, Sock=bpy.types.NodeSocket); exec(pl[pl.index('class NT:'):pl.index('def new(name)')], q)
    def empty(name, L, parent=None):
        e = D.objects.new(name, None); look.S.collection.objects.link(e); [setattr(o, 'parent', e) for o in L]; return e
    src = open(R + '/pen/world.py').read(); i = src.index('class Hand:'); j = src.index('    def put(s, p, rx=0.0'); ns = dict(bpy=bpy, np=np, math=math, D=D, M=M, os=os, Vector=Vector, Matrix=Matrix, Euler=Euler, empty=empty, LIB=os.environ.get('HLIB', '/tmp/hlib'), look=types.SimpleNamespace(NT=q['NT'], out=lambda n, sh: NS['kit'].out(n, sh, False), S=look.S)); exec(src[i:j], ns); Hand = ns['Hand']; pn = NS['pn']
    FN = ('index', 'middle', 'ring', 'pinky', 'thumb')
    def bake(o, lv):
        for m in o.modifiers:
            if m.type == 'MASK' and (m.vertex_group == 'covered' or m.vertex_group.startswith('Delete')): m.show_viewport = False          # the arm under the sleeve too
            if m.type == 'SUBSURF': m.levels = m.render_levels = lv
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); me = D.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg); me.transform(ev.matrix_world); return me
    def grab(me, n, k=1): a = np.empty(len(me.vertices) * k, np.float32); me.attributes[n].data.foreach_get('value' if k == 1 else 'vector', a); return a if k == 1 else a.reshape(-1, 3)
    def field(a, b, sd, wide=1.0):
        """winding grooves that run along the finger (a: from the tip, b: across), 1 in a groove"""
        w = .20 * pn(a * 1.3 + sd, b * 1.8) + .07 * pn(a * 3.2, b * 4 + sd); n1 = pn((b + w) * 4.3 / wide + 3.1 * sd, a * .55 / wide + sd); n2 = pn((b - .6 * w) * 7.0 / wide + sd, a * 1.0 / wide + 9); g1 = np.exp(-(n1 / .20) ** 2); g2 = np.exp(-(n2 / .13) ** 2); return np.clip(g1 + .45 * g2, 0, 1.15)
    class Dense:
        def finish(s, me, mat, smooth_ref=None):
            s.o = D.objects.new('skin9', me); look.S.collection.objects.link(s.o); me.materials.clear(); me.materials.append(mat); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); s.amp = None
            for nm, v in (('wrk', s.f),): a = me.attributes.new(nm, 'FLOAT', 'POINT'); a.data.foreach_set('value', v.astype(np.float32))
            n = q['NT'](mat); b = next(x for x in n.n if x.type == 'BSDF_PRINCIPLED'); c0 = b.inputs['Base Color'].links[0].from_socket; v = n('ShaderNodeValue'); v.name = 'amp'; g = n.m('MULTIPLY', n.attr('wrk'), v.outputs[0]); c = n.mix(n.m('MULTIPLY', g, .80), c0, n.mix(1.0, c0, (.50, .24, .20), blend='MULTIPLY')); pal = n.m('MULTIPLY', n.m('MULTIPLY', v.outputs[0], n.attr('wmask')), .34); c = n.mix(pal, c, n.mix(1.0, c, (1.22, 1.16, 1.10), blend='MULTIPLY')); n.link(c, b.inputs['Base Color']); w = n('ShaderNodeValue'); w.name = 'wet'; w.outputs[0].default_value = .5; r0 = b.inputs['Roughness'].links[0].from_socket if b.inputs['Roughness'].links else b.inputs['Roughness'].default_value; n.link(n.mix(w.outputs[0], r0, .16, 'FLOAT'), b.inputs['Roughness']); b.inputs['Coat Weight'].default_value = .0; s.mat = mat
            a = me.attributes.new('wmask', 'FLOAT', 'POINT'); a.data.foreach_set('value', s.mask.astype(np.float32)); s.wrinkle(0)
        def wrinkle(s, amp, only=None, wet=None, extra=None):
            """amp 0..1 (per finger with only = {finger: amp}); extra: more displacement (N,3)"""
            A = np.full(len(s.v), float(amp)); 
            if only:
                for k, x in only.items(): A[s.own == FN.index(k)] = x
            v = s.v + (s.d * (A * s.dep)[:, None]) + (0 if extra is None else extra); s.o.data.vertices.foreach_set('co', v.astype(np.float32).ravel()); s.o.data.update(); s.cur = v
            nt = s.mat.node_tree.nodes; nt['amp'].outputs[0].default_value = float(amp)
            if only:
                a = s.o.data.attributes['wrk']; a.data.foreach_set('value', (s.f * A / max(amp, 1e-3)).astype(np.float32)); a = s.o.data.attributes['wmask']; a.data.foreach_set('value', (s.mask * A / max(amp, 1e-3)).astype(np.float32))
            if wet is not None: nt['wet'].outputs[0].default_value = wet
        def put(s, m): s.o.matrix_world = m
    class Hand9(Dense):
        """d: where the fingers point, n: where the back of the hand faces (in the baked frame), origin = middle knuckle"""
        def __init__(s, curl=None, d=(0, -1, 0), n=(0, 0, 1), side='r', who='man', lv=3, wrist=(0, 0, 0), dep=.125, spread=4):
            before = set(D.objects); h = Hand(side, {**dict(index=(6, 8, 5), middle=(6, 8, 5), ring=(8, 10, 6), pinky=(10, 12, 8), thumb=(8, 6, 8)), **(curl or {})}, who, wrist)
            for k, a in zip(('index', 'middle', 'ring', 'pinky'), (1.0, .15, -.6, -1.3)): b = h.rig.pose.bones[f'{k}_01_{side}']; b.rotation_euler.z += math.radians(a * spread)
            h.aim(d, [-x for x in n]); o = next(x for x in h.kids if x.name.endswith('body') and not x.hide_render); me = bake(o, lv); mat = o.material_slots[0].material; T = s.T = {}; B = h.rig.pose.bones; P = lambda b, t=False: np.array(h.rig.matrix_world @ (B[b].tail if t else B[b].head)); O = P(f'middle_01_{side}'); s.J = {f: [P(f'{f}_0{k}_{side}') - O for k in (1, 2, 3)] + [P(f'{f}_03_{side}', True) - O] for f in FN}; s.J['wrist'] = [P(f'hand_{side}') - O]
            rb = h.rig.data.bones; me.transform(Matrix.Translation(Vector(-O))); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3).astype(float); no = np.empty(len(v) * 3, np.float32); me.vertex_normals.foreach_get('vector', no); no = no.reshape(-1, 3); td, dor, nail, rest = grab(me, 'h_tipd'), grab(me, 'h_dor'), grab(me, 'h_nail'), grab(me, 'h_rest', 3)
            own = np.zeros(len(v), int) - 1; best = np.full(len(v), 1.25); bb = np.zeros(len(v)); aa = np.full(len(v), 9.)
            for k, f in enumerate(FN):
                a, e = np.array(rb[f'{f}_02_{side}'].head_local) * 100, np.array(rb[f'{f}_03_{side}'].tail_local) * 100; u = (e - a) / np.linalg.norm(e - a); t = np.clip((rest - a) @ u, 0, np.linalg.norm(e - a) + 1.0); ds = np.linalg.norm(rest - a - t[:, None] * u, axis=1); m = ds < best; best[m] = ds[m]; own[m] = k; dv = (np.array(rb[f'{f}_03_{side}'].head_local) - np.array(rb[f'{f}_02_{side}'].head_local)); z = np.array([0, 0, 1.0]); sd_ = np.cross(u, [0.0, -1, 0] if f != 'thumb' else z); nl = rest[(nail > .5) & m]
                if len(nl): dn = nl.mean(0) - a; dn -= u * dn.dot(u); sd_ = np.cross(u, dn / np.linalg.norm(dn))
                bb[m] = ((rest - a) @ sd_)[m]
            pal = 1 - np.clip((dor + .25) / .55, 0, 1); s.own = own; s.v = v; s.mask = pal * np.clip((2.75 - td) / 1.0, 0, 1) * (1 - np.clip(nail * 3, 0, 1)) * (own >= 0) * np.clip((td + .02) / .22, .25, 1); s.f = np.zeros(len(v))
            for k in range(5): m = own == k; s.f[m] = field(td[m], bb[m], 1.7 * k + .4)
            s.f *= s.mask; s.dep = dep; s.d = -no * (s.f - .22 * s.mask)[:, None]; s.no = no; s.td = td; s.bb = bb; s.pal = pal
            for x in set(D.objects) - before: D.objects.remove(x)
            s.finish(me, mat)
        def tip(s, f='index'):
            """the middle of a finger pad"""
            k = FN.index(f); m = (s.own == k) & (s.td > .5) & (s.td < 1.1) & (s.pal > .9); return s.v[m].mean(0)
    class Foot9(Dense):
        """sole down on z = 0, toes to -y, heel near the origin"""
        def __init__(s, side='l', who='man', lv=3, dep=.13):
            import hload; before = set(D.objects); rig = hload.load_character(who, os.environ.get('HLIB', '/tmp/hlib')); rig.scale = (100,) * 3; o = next(x for x in D.objects if x not in before and x.name.endswith('body')); g = [x.index for x in o.vertex_groups if x.name in (f'foot_{side}', f'ball_{side}', f'calf_{side}')]; vg = o.vertex_groups.new(name='ft'); bpy.context.view_layer.update(); mw = np.array(o.matrix_world)
            hi = [v.index for v in o.data.vertices if sum(q.weight for q in v.groups if q.group in g) > .5]; vg.add(hi, 1.0, 'REPLACE'); m = o.modifiers.new('ft', 'MASK'); m.vertex_group = 'ft'; o.modifiers.move(len(o.modifiers) - 1, 1); me = bake(o, lv); tr = [m.node_tree for m in o.data.materials if m and m.node_tree]; tr += [x.node_tree for t in list(tr) for x in t.nodes if x.type == 'GROUP' and x.node_tree]; im = next(x.image for t in tr for x in t.nodes if x.type == 'TEX_IMAGE' and x.image and 'sss' not in x.image.name)
            v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3).astype(float); z0 = v[:, 2].min(); low = v[:, 2] < z0 + 3; O = np.array([v[low, 0].mean(), v[low, 1].max() - 3, z0]); v -= O; me.transform(Matrix.Translation(Vector(-O))); no = np.empty(len(v) * 3, np.float32); me.vertex_normals.foreach_get('vector', no); no = no.reshape(-1, 3)
            s.v, s.no = v, no; s.own = np.zeros(len(v), int) - 1; sole = np.clip((-no[:, 2] - .15) / .5, 0, 1) * np.clip((3.5 - v[:, 2]) / 1.5, 0, 1); s.mask = sole; s.pal = sole; w = .5 * pn(v[:, 0] * .5, v[:, 1] * .5); s.f = np.clip(field(v[:, 1] * .8, v[:, 0] * .75 + w, 2.0, 1.25), 0, 1.1) * sole; s.dep = dep; s.d = -no * (s.f - .22 * sole)[:, None]; [D.objects.remove(x) for x in set(D.objects) - before]
            m = D.materials.new('footskin'); m.use_nodes = True; m.node_tree.nodes.clear(); n = q['NT'](m); t = n('ShaderNodeTexImage', image=im); n.link(n('ShaderNodeUVMap').outputs[0], t.inputs[0]); v3 = n('ShaderNodeTexCoord').outputs['Object']; c = n.mix(1.0, t.outputs[0], (1.14, 1.20, 1.24), blend='MULTIPLY'); c = n.mix(n.ramp(n.noise(v3, .8, 4, .6), .4, .7), c, n.mix(1.0, c, (1.06, .74, .70), blend='MULTIPLY')); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .5, 'Specular IOR Level': .42, 'Subsurface Weight': .85, 'Subsurface Radius': (1.0, .32, .16), 'Subsurface Scale': .14}); n.link(c, b.inputs['Base Color']); vo = n('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE', i={'Scale': 9.0}); n.link(v3, vo.inputs['Vector']); bp = n('ShaderNodeBump', i={'Strength': .5, 'Distance': .02}); n.link(n.m('ADD', n.ramp(vo.outputs['Distance'], 0, .10), n.noise(v3, 20, 3)), bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); NS['kit'].out(n, b.outputs[0], False); s.finish(me, m)
    return Hand9, Foot9
