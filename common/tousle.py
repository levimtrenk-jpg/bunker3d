# messy real hair for any kid (approved look: achoo close up). exec this file inside a scene namespace that has look, link, bpy, np
import bpy, numpy as np
def tousle(rig, n=45000):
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
    return bpy.data.objects['tous']
