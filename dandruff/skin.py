# skin micro detail on the MakeHuman bodies: pores, fine lines, capillary mottling, uneven oiliness; long hair made of strands that follow the hair card
import bpy, numpy as np, bmesh, hhair, groom as G
from mathutils import Vector, bvhtree
def head_scale(o):
    me = o.data; zs = np.array([v.co.z for v in me.vertices]); zt = zs.max() - 0.22; uv = me.uv_layers[0].data; a3 = au = 0
    for p in me.polygons:
        if p.center.z < zt: continue
        q = [uv[i].uv for i in p.loop_indices]; au += abs(sum(q[i][0] * q[i - 1][1] - q[i - 1][0] * q[i][1] for i in range(len(q)))) / 2; a3 += p.area
    return (a3 / max(au, 1e-9)) ** 0.5
def detail(rig, amt=1.0):
    done = set()
    for o in rig.children_recursive:
        if o.type != 'MESH' or not o.name.split(".0")[0].endswith(".body"): continue
        s = head_scale(o); print("skin", o.name, round(s, 2), flush=True)
        for ms in o.material_slots:
            trees = [ms.material.node_tree] + [n.node_tree for n in ms.material.node_tree.nodes if n.type == 'GROUP']
            for t in trees:
                if t.name in done: continue
                done.add(t.name); N = t.nodes; L = t.links
                for b in [n for n in N if n.type == 'BSDF_PRINCIPLED']:
                    u = N.new("ShaderNodeUVMap"); vm = N.new("ShaderNodeVectorMath"); vm.operation = 'SCALE'; vm.inputs["Scale"].default_value = s; L.new(u.outputs[0], vm.inputs[0]); uv = vm.outputs[0]
                    def tex(kind, sc, det=3, **k):
                        n = N.new(kind); n.inputs["Scale"].default_value = sc; L.new(uv, n.inputs["Vector"])
                        if "Detail" in n.inputs: n.inputs["Detail"].default_value = det
                        for a, v in k.items(): setattr(n, a, v)
                        return n
                    def mt(op, a, bb=0.0, c=0.0):
                        n = N.new("ShaderNodeMath"); n.operation = op
                        for i, v in enumerate((a, bb, c)):
                            if isinstance(v, (int, float)): n.inputs[i].default_value = v
                            else: L.new(v, n.inputs[i])
                        return n.outputs[0]
                    pore = tex("ShaderNodeTexVoronoi", 640, 0); pit = mt('SMOOTH_MIN', pore.outputs["Distance"], 0.42, 0.15); line = tex("ShaderNodeTexVoronoi", 1300, 0, feature='DISTANCE_TO_EDGE'); ln = mt('MINIMUM', line.outputs["Distance"], 0.12)
                    m1 = tex("ShaderNodeTexNoise", 85, 5).outputs["Fac"]; m2 = tex("ShaderNodeTexNoise", 420, 3).outputs["Fac"]; oil = tex("ShaderNodeTexNoise", 45, 4).outputs["Fac"]
                    H = mt('ADD', mt('ADD', mt('MULTIPLY', pit, 1.0), mt('MULTIPLY', ln, 1.2)), mt('MULTIPLY', m2, 0.5)); bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.75 * amt; bp.inputs["Distance"].default_value = 0.0009; L.new(H, bp.inputs["Height"])
                    if b.inputs["Normal"].links: L.new(b.inputs["Normal"].links[0].from_socket, bp.inputs["Normal"])
                    L.new(bp.outputs[0], b.inputs["Normal"])
                    bc = b.inputs["Base Color"]
                    if bc.links:
                        src = bc.links[0].from_socket; r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position = 0.34; e[1].position = 0.66; e[0].color = (0.86, 0.80, 0.80, 1); e[1].color = (1.05, 1.06, 1.06, 1); mid = r.color_ramp.elements.new(0.5); mid.color = (1.0, 0.93, 0.92, 1)
                        L.new(mt('ADD', mt('MULTIPLY', m1, 0.6), mt('MULTIPLY', m2, 0.4)), r.inputs[0]); mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs["Factor"].default_value = min(1, 0.9 * amt); L.new(src, mx.inputs["A"]); L.new(r.outputs[0], mx.inputs["B"])
                        pd = N.new("ShaderNodeVectorMath"); pd.operation = 'SCALE'; L.new(mx.outputs[2], pd.inputs[0]); L.new(mt('ADD', 0.86, mt('MULTIPLY', pit, 0.34)), pd.inputs["Scale"]); L.new(pd.outputs[0], bc)
                    if not b.inputs["Roughness"].links: b.inputs["Roughness"].default_value = 0.5
                    rs = b.inputs["Roughness"]; o0 = rs.links[0].from_socket if rs.links else rs.default_value; L.new(mt('ADD', mt('MULTIPLY', o0, 0.7) if rs.links else 0.38, mt('MULTIPLY', oil, 0.36)), rs)
def cut_card(card, z):
    """trim the hair card at rest height z (its long tips went through the clothes)"""
    bm = bmesh.new(); bm.from_mesh(card.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < z], context='VERTS'); bm.to_mesh(card.data); bm.free()
def longhair(rig, card, name, n=26000, zcut=-0.16, seed=3, melanin=0.42, redness=0.95):
    """strands that run down along the card surface, clumped, with flyaways; zcut relative to the head bone"""
    hn = hhair.HEAD(rig); hb = rig.matrix_world @ rig.pose.bones[hn].matrix; h0 = hb.translation; dg = bpy.context.evaluated_depsgraph_get(); bt, vs, ps = hhair._tree(card, dg); g = np.random.default_rng(seed); vs = np.array(vs)
    c = np.array([h0.x, h0.y, h0.z + 0.07]); top = vs[:, 2].max(); cen = np.array([vs[ps[i][0]] for i in range(len(ps))]); w = np.clip((cen[:, 2] - (top - 0.13)) / 0.13, 0.02, 1); idx = g.choice(len(ps), n // 8, p=w / w.sum())
    ST = 34; X = []
    for k in idx:
        q = Vector(vs[list(ps[k])].T @ g.dirichlet([1] * len(ps[k]))); pts = []; d = Vector((0, 0, -1)); L = g.uniform(0.92, 1.05)
        for i in range(ST):
            loc, nn, _, dist = bt.find_nearest(q)
            if loc is None: break
            out = Vector(np.array(loc) - c); nn = nn if nn.dot(out) > 0 else -nn; pts.append(loc + nn * 0.0012); gdir = Vector((0.25 * (1 if out.x > 0.004 else -1) * max(0, 1 - i / 8), 0, -1)); t = gdir - nn * gdir.dot(nn); d = (d * 0.5 + t.normalized() * 0.5).normalized() if t.length > 1e-4 else d
            q = loc + d * 0.0125
            if q.z < h0.z + zcut * L: break
        if len(pts) < 5: continue
        P = np.array(pts); s = np.linspace(0, len(P) - 1, 20); P = np.stack([np.interp(s, np.arange(len(P)), P[:, a]) for a in range(3)], 1); t = np.linspace(0, 1, 20)[:, None]; out = G.nrm(P - c * [1, 1, 1] - [0, 0, 0])
        cr = g.normal(size=3) * 0.003
        for _ in range(8): fly = 1 + 5 * (g.random() < 0.05); r = g.normal(size=3); X.append(P + r * 0.0024 * (1 - 0.45 * t) + out * (abs(g.normal()) * 0.0035 + 0.0005) + np.sin(t * g.uniform(5, 9) + g.uniform(0, 6)) * (cr + g.normal(size=3) * 0.0008) * t * fly)
    X = np.array(X); inv = np.array(hb.inverted()); Q = X @ inv[:3, :3].T + inv[:3, 3]; cv = bpy.data.hair_curves.new(name); cv.add_curves([20] * len(X)); cv.attributes["position"].data.foreach_set("vector", Q.astype(np.float32).ravel())
    rr = np.linspace(0.000075, 0.00003, 20)[None] * g.uniform(.75, 1.25, (len(X), 1)); (cv.attributes.get("radius") or cv.attributes.new("radius", 'FLOAT', 'POINT')).data.foreach_set("value", rr.astype(np.float32).ravel())
    ob = bpy.data.objects.new(name, cv); bpy.context.scene.collection.objects.link(ob); ob.parent = rig; ob.parent_type = 'BONE'; ob.parent_bone = hn; bpy.context.view_layer.update(); ob.matrix_world = hb; hhair._hair_mat(cv, name, melanin, redness, 0.32); [n_ for n_ in cv.materials[0].node_tree.nodes if n_.type == 'BSDF_HAIR_PRINCIPLED'][0].inputs["Random Color"].default_value = 0.3; print("long hair", len(X), flush=True); return ob

def brows(rig, rgb=(0.022, 0.012, 0.008), n=460, seed=5):
    """real brow hairs woven into the brow card mesh: they copy its weights and shape keys, so they move with the face"""
    o = next((c for c in rig.children_recursive if c.type == 'MESH' and "eyebrow" in c.name), None)
    if not o or o.get("brow"): return
    o["brow"] = 1; me = o.data; g = np.random.default_rng(seed); img = next((nd.image for ms in o.material_slots for nd in ms.material.node_tree.nodes if nd.type == 'TEX_IMAGE' and nd.image and nd.image.channels == 4), None); W_, H_ = img.size; px = np.empty(W_ * H_ * 4, 'f'); img.pixels.foreach_get(px); al = px.reshape(H_, W_, 4)[..., 3]
    m = bpy.data.materials.new("browhair"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = 0.55; b.inputs["Specular IOR Level"].default_value = 0.25; me.materials.append(m); mi = len(me.materials) - 1
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); uvl = bm.loops.layers.uv.active; sh = list(bm.verts.layers.shape.values()); F = [f for f in bm.faces]; A_ = np.array([f.calc_area() for f in F]); made = 0
    for k in g.choice(len(F), 40000, p=A_ / A_.sum()):
        f = F[k]; w = g.dirichlet([1] * len(f.verts)); uv = sum((l[uvl].uv * w[i] for i, l in enumerate(f.loops)), f.loops[0][uvl].uv * 0)
        if al[int(uv.y % 1 * (H_ - 1)), int(uv.x % 1 * (W_ - 1))] < g.uniform(0.25, 0.9): continue
        p = sum((l.vert.co * w[i] for i, l in enumerate(f.loops)), Vector()); ex = f.verts[int(np.argmax(w))]; sg = 1 if p.x > 0 else -1; u = min(1, max(0, (abs(p.x) - 0.012) / 0.045)); nn = f.normal if f.normal.y < 0 else -f.normal
        d = Vector((sg * (0.35 + 0.65 * u), 0.10 * u, 0.85 * (1 - u) - 0.28 * u)) + Vector(g.normal(size=3)) * 0.16; d = (d - nn * d.dot(nn)).normalized(); L = g.uniform(0.0045, 0.0085) * (1 - 0.3 * u); sd = d.cross(nn).normalized(); row = []
        for i in range(5):
            t = i / 4; c = p + d * L * t + nn * (0.0004 + 0.0013 * math_sin(t * 2.6)) + Vector((0, 0, -0.0008 * t * t)); hw = 0.000055 * (1 - 0.75 * t); q = []
            for s_ in (-1, 1):
                v = bm.verts.new(c + sd * hw * s_, ex)
                for ly in sh: v[ly] = ex[ly] + (v.co - ex.co)
                q.append(v)
            row.append(q)
        for a, c in zip(row, row[1:]): fc = bm.faces.new((a[0], a[1], c[1], c[0])); fc.material_index = mi; fc.smooth = True
        made += 1
        if made >= 2 * n: break
    bm.to_mesh(me); bm.free(); print("brows", made, flush=True)
from math import sin as math_sin
