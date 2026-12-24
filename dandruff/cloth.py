# real fabric on the MakeHuman garments: jersey stitches / denim twill / wool in metres on the UV (no swimming), heather fibres, wear, hems with double stitching
import bpy, numpy as np
KIND = {"casualsuit06": "tee+jeans", "worksuit01": "tee+denim", "casualsuit01": "shirt+jeans", "fisherman": "wool", "wool_pants": "pants", "t-shirt": "tee"}
def attr(me, n, v): a = me.attributes.get(n) or me.attributes.new(n, 'FLOAT', 'POINT'); a.data.foreach_set("value", np.asarray(v, 'f'))
def prep(o):
    """edge distance (m), garment part (1 = legs), metres per UV unit"""
    me = o.data; n = len(me.vertices); P = np.empty(n * 3); me.vertices.foreach_get("co", P); P = P.reshape(-1, 3) * np.array(o.matrix_world.to_scale()); E = np.empty(len(me.edges) * 2, 'i'); me.edges.foreach_get("vertices", E); E = E.reshape(-1, 2)
    cnt = {}; par = list(range(n))
    for p in me.polygons:
        for k in p.edge_keys: cnt[k] = cnt.get(k, 0) + 1
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for a, b in E: par[f(int(a))] = f(int(b))
    root = np.array([f(i) for i in range(n)]); bv = np.array(sorted({v for k, c in cnt.items() if c == 1 for v in k}), int); d = np.full(n, 1.0)
    for r in np.unique(root):
        i = np.where(root == r)[0]; b = bv[root[bv] == r]
        if len(b): d[i] = np.sqrt(((P[i, None] - P[None, b]) ** 2).sum(-1)).min(1)
    leg = np.zeros(n); zmin, zmax = P[:, 2].min(), P[:, 2].max()
    for r in np.unique(root):
        i = root == r
        if zmax - zmin > 1.2 and P[i, 2].min() < zmin + 0.35 and P[i, 2].max() < zmax - 0.25: leg[i] = 1
    if leg.sum() == 0 and zmax - zmin > 1.2: leg = (P[:, 2] < zmin + 0.545 * (zmax - zmin)).astype(float)      # one welded suit: shirt above, trousers below
    rig = o.parent; arm = np.full(n, 1.0); mw = o.matrix_world
    for sd in "lr":
        bn = rig.data.bones.get("upperarm_" + sd) if rig and rig.type == 'ARMATURE' else None
        if bn:
            h = np.array(bn.head_local) * np.array(rig.matrix_world.to_scale()); sg = 1 if h[0] > 0 else -1; k = (P[:, 0] * sg > 0.05) & (P[:, 2] > h[2] - 0.24); arm[k] = ((P - h) @ np.array([sg * 0.97, 0, 0.24]))[k] - 0.006
    attr(me, "armh", arm); uv = np.empty(len(me.loops) * 2); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); a3 = au = 0
    for p in me.polygons:
        q = uv[p.loop_start:p.loop_start + p.loop_total]; au += abs(sum(q[i][0] * q[i - 1][1] - q[i - 1][0] * q[i][1] for i in range(len(q)))) / 2; a3 += p.area
    attr(me, "edged", d); attr(me, "leg", leg); print("cloth", o.name, "parts", len(np.unique(root)), "legs", int(leg.sum()), "of", n, flush=True)
    return (a3 * o.matrix_world.to_scale()[0] ** 2 / max(au, 1e-9)) ** 0.5
def fabric(rig, fold=0.18, thread=1.0):
    for o in rig.children_recursive:
        kd = next((v for k, v in KIND.items() if k in o.name), None)
        if o.type != 'MESH' or not kd or o.get("fab"): continue
        o["fab"] = 1; s = prep(o)
        if kd == "pants":                                  # looser trousers with creases, not tights
            zz = np.array([v.co.z for v in o.data.vertices]); vg = o.vertex_groups.new(name="loosen"); [vg.add([i], float(np.clip((zz.max() - 0.13 - z_) / 0.12, 0, 1)), 'REPLACE') for i, z_ in enumerate(zz)]
            for nm, st_, ns in (("loose", 0.010, None), ("crease", 0.016, 0.075)):
                dd = o.modifiers.new(nm, 'DISPLACE'); dd.vertex_group = "loosen"; dd.strength = st_; dd.mid_level = 0.0 if ns is None else 0.35
                if ns: tx = bpy.data.textures.new("crease", 'CLOUDS'); tx.noise_scale = ns; tx.contrast = 1.6; em = bpy.data.objects.new("creaseax", None); bpy.context.scene.collection.objects.link(em); em.parent = rig; em.scale = (1.4, 1.4, 0.7); em.rotation_euler = (0.5, 0.35, 0); dd.texture = tx; dd.texture_coords = 'OBJECT'; dd.texture_coords_object = em
            sb = o.modifiers.new("sb", 'SUBSURF'); sb.levels = sb.render_levels = 2
        for ms in o.material_slots:
            m = ms.material; T = m.node_tree; N = T.nodes; L = T.links
            def mt(op, a, b=0.0, c=0.0):
                n = N.new("ShaderNodeMath"); n.operation = op
                for i, v in enumerate((a, b, c)):
                    if isinstance(v, (int, float)): n.inputs[i].default_value = v
                    else: L.new(v, n.inputs[i])
                return n.outputs[0]
            def noise(vec, sc, det=4, scale3=None):
                n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = sc; n.inputs["Detail"].default_value = det
                if scale3: mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = scale3; L.new(vec, mp.inputs[0]); vec = mp.outputs[0]
                L.new(vec, n.inputs["Vector"]); return n.outputs["Fac"]
            def at(nm): a = N.new("ShaderNodeAttribute"); a.attribute_name = nm; return a.outputs["Fac"]
            u_ = N.new("ShaderNodeUVMap"); vm = N.new("ShaderNodeVectorMath"); vm.operation = 'SCALE'; vm.inputs["Scale"].default_value = s; L.new(u_.outputs[0], vm.inputs[0]); uv = vm.outputs[0]     # UV in metres
            sp = N.new("ShaderNodeSeparateXYZ"); L.new(uv, sp.inputs[0]); U, V = sp.outputs[0], sp.outputs[1]
            w = 0.0017; tri = mt('ABSOLUTE', mt('SUBTRACT', mt('FRACT', mt('DIVIDE', U, w)), 0.5)); jer = mt('ADD', mt('MULTIPLY', mt('SINE', mt('MULTIPLY', mt('ADD', mt('DIVIDE', V, w * 0.8), mt('MULTIPLY', tri, 1.3)), 6.283)), 0.35), mt('MULTIPLY', mt('SUBTRACT', 0.5, tri), 1.1))
            tw = mt('ADD', mt('MULTIPLY', mt('SINE', mt('MULTIPLY', mt('ADD', U, mt('MULTIPLY', V, 0.6)), 6.283 / 0.0021)), 0.5), 0.5)
            if kd == "pants": tw = noise(uv, 330, 3)      # felted wool: soft fibres, no lines that turn into moire
            leg = at("leg"); isleg = {"tee+jeans": leg, "tee+denim": leg, "shirt+jeans": leg, "wool": 0.0, "pants": 1.0, "tee": 0.0}[kd]
            hthr = mt('ADD', mt('MULTIPLY', jer, mt('SUBTRACT', 1.0, isleg)), mt('MULTIPLY', tw, isleg))
            fib = noise(uv, 1.0, 3, (170, 620, 1)); blot = noise(uv, 22, 5); wear = noise(uv, 5.5, 3); fuzz = noise(uv, 1500, 2)
            # albedo: fibres, blotches, darker between threads, washed-out legs
            k = mt('ADD', 1.0, mt('MULTIPLY', mt('SUBTRACT', fib, 0.5), 1.7 if kd != "wool" else 0.6)); k = mt('MULTIPLY', k, mt('ADD', 0.72, mt('MULTIPLY', blot, 0.56))); k = mt('MULTIPLY', k, mt('ADD', 0.66, mt('MULTIPLY', hthr, 0.52)))
            ed = at("edged"); band = lambda c, h: mt('LESS_THAN', mt('ABSOLUTE', mt('SUBTRACT', ed, c)), h); st = mt('MULTIPLY', mt('ADD', band(0.0165, 0.0008), band(0.0225, 0.0008)), mt('GREATER_THAN', mt('SINE', mt('MULTIPLY', mt('ADD', U, V), 6.283 / 0.0042)), -0.45)); hem = mt('MAXIMUM', mt('LESS_THAN', mt('ABSOLUTE', mt('SUBTRACT', ed, 0.0245)), 0.0011), mt('LESS_THAN', mt('ABSOLUTE', at("armh")), 0.0013) if kd != "wool" else 0.0)
            k = mt('MULTIPLY', k, mt('SUBTRACT', 1.0, mt('MULTIPLY', hem, 0.55)))
            for b in [n for n in N if n.type == 'BSDF_PRINCIPLED']:
                b.inputs["Roughness"].default_value = 0.95; [L.remove(x) for x in list(b.inputs["Roughness"].links)]; b.inputs["Specular IOR Level"].default_value = 0.08; b.inputs["Sheen Weight"].default_value = 0.06; b.inputs["Sheen Roughness"].default_value = 0.6
                bc = b.inputs["Base Color"]; src = bc.links[0].from_socket if bc.links else None
                vs = N.new("ShaderNodeVectorMath"); vs.operation = 'SCALE'; L.new(k, vs.inputs["Scale"])
                if src and "basic_tucked" in o.name:                                       # mustard T-shirt: her green one sank into the green lift wall
                    tn = N.new("ShaderNodeVectorMath"); tn.operation = 'MULTIPLY'; tn.inputs[1].default_value = (7.0, 1.15, 0.16); L.new(src, tn.inputs[0]); src = tn.outputs[0]
                if src: L.new(src, vs.inputs[0])
                else: vs.inputs[0].default_value = bc.default_value[:3]
                col = vs.outputs[0]
                if kd in ("tee+jeans", "shirt+jeans", "pants"):                                    # denim: indigo warp, pale weft, faded thighs
                    ramp = N.new("ShaderNodeValToRGB"); e = ramp.color_ramp.elements; pal = ((0.016, 0.026, 0.055), (0.11, 0.16, 0.25)) if kd != "pants" else ((0.040, 0.028, 0.020), (0.24, 0.165, 0.105)); e[0].color = (*pal[0], 1); e[1].color = (*pal[1], 1); e[0].position = 0.18; e[1].position = 0.95
                    L.new(mt('ADD', mt('MULTIPLY', mt('SUBTRACT', wear, 0.30), 1.0), mt('ADD', mt('MULTIPLY', mt('SUBTRACT', fib, 0.5), 0.9), mt('MULTIPLY', tw, 0.34 if kd != 'pants' else 0.5))), ramp.inputs[0]); mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; L.new(col, mx.inputs["A"]); L.new(ramp.outputs[0], mx.inputs["B"])
                    if isinstance(isleg, float): mx.inputs["Factor"].default_value = isleg
                    else: L.new(isleg, mx.inputs["Factor"])
                    col = mx.outputs[2]
                ms_ = N.new("ShaderNodeMix"); ms_.data_type = 'RGBA'; L.new(mt('MULTIPLY', st, 0.75), ms_.inputs["Factor"]); L.new(col, ms_.inputs["A"]); vs2 = N.new("ShaderNodeVectorMath"); vs2.operation = 'MULTIPLY_ADD'; L.new(col, vs2.inputs[0]); vs2.inputs[1].default_value = (1.7,) * 3; vs2.inputs[2].default_value = (0.045, 0.042, 0.040); L.new(vs2.outputs[0], ms_.inputs["B"]); L.new(ms_.outputs[2], bc)
                nrm = b.inputs["Normal"].links[0].from_socket if b.inputs["Normal"].links else None
                H = mt('ADD', mt('ADD', mt('MULTIPLY', hthr, 0.75 if kd != "wool" else 0.0), mt('MULTIPLY', fuzz, 0.45)), mt('SUBTRACT', mt('MULTIPLY', st, 0.9), mt('MULTIPLY', hem, 1.6)))
                bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.8 * thread; bp.inputs["Distance"].default_value = 0.0006; L.new(H, bp.inputs["Height"])
                if nrm: L.new(nrm, bp.inputs["Normal"])
                L.new(bp.outputs[0], b.inputs["Normal"])
