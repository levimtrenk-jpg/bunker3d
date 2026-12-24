# Fast vectorised hair groom (numpy): tens of thousands of real strands, clumped, combed, following the skull. Works in the head bone's space.
import bpy, math, sys, os, numpy as np
from mathutils import Vector, bvhtree
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "humans"); sys.path.insert(0, H)
import hhair
from micro import noise3
def nrm(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
class Skull:
    """radius of head surface on a lat/long grid around the head centre + scalp mask from the hair card"""
    NT, NP = 90, 180
    def __init__(s, rig, body, card):
        s.rig = rig; hn = hhair.HEAD(rig); s.hb = rig.matrix_world @ rig.pose.bones[hn].matrix; s.hn = hn
        up = (s.hb.to_3x3() @ Vector((0, 1, 0))).normalized(); f = rig.matrix_world.to_3x3() @ Vector((0, -1, 0)); f = (f - up * f.dot(up)).normalized(); sd = up.cross(f)
        s.ax = np.array([sd, f, up])               # rows: left(+x of character), forward, up
        hid = [(m, m.show_viewport) for m in body.modifiers if m.type in ('MASK',)]
        dg = bpy.context.evaluated_depsgraph_get(); bt, _, _ = hhair._tree(body, dg); ch = card.hide_viewport; card.hide_viewport = False; bpy.context.view_layer.update(); ct, _, _ = hhair._tree(card, bpy.context.evaluated_depsgraph_get()); card.hide_viewport = ch
        hc = s.hb @ Vector((0, rig.pose.bones[hn].length * 0.4, 0)); s.c = np.array(hc); s.R = np.zeros((s.NT, s.NP)); s.M = np.zeros((s.NT, s.NP))
        for i in range(s.NT):
            th = math.pi * i / (s.NT - 1)
            for j in range(s.NP):
                ph = 2 * math.pi * j / s.NP; d = Vector(s.ax[0]) * math.sin(th) * math.sin(ph) + Vector(s.ax[1]) * math.sin(th) * math.cos(ph) + Vector(s.ax[2]) * math.cos(th)
                h = bt.ray_cast(hc + d * 0.35, -d, 0.35); s.R[i, j] = 0.35 - h[3] if h[0] else 0.09
                q = hc + d * (s.R[i, j] + 0.0015); k = ct.ray_cast(q, d, 0.05); s.M[i, j] = 1.0 if k[0] else 0.0
        for _ in range(3): s.M = s._blur(s.M)
        s.Rs = s.R.copy()
        for _ in range(2): s.Rs = s._blur(s.Rs)
    @staticmethod
    def _blur(a): b = (np.roll(a, 1, 1) + np.roll(a, -1, 1) + 2 * a) / 4; p = np.pad(b, ((1, 1), (0, 0)), 'edge'); return (p[:-2] + p[2:] + 2 * b) / 4
    def look(s, G, p):                              # p in head frame (left, fwd, up) relative to centre
        r = np.maximum(np.linalg.norm(p, axis=-1), 1e-6); th = np.arccos(np.clip(p[..., 2] / r, -1, 1)) / math.pi * (s.NT - 1); ph = (np.arctan2(p[..., 0], p[..., 1]) / (2 * math.pi) % 1) * s.NP
        i = np.clip(th.astype(int), 0, s.NT - 2); j = ph.astype(int) % s.NP; a = th - i; b = ph - np.floor(ph); j2 = (j + 1) % s.NP
        return (G[i, j] * (1 - a) + G[i + 1, j] * a) * (1 - b) + (G[i, j2] * (1 - a) + G[i + 1, j2] * a) * b
    def normal(s, p):
        e = 0.004; d = nrm(p); g = np.zeros_like(p)
        for k in range(3): o = np.zeros(3); o[k] = e; a = p + o; b = p - o; g[..., k] = (np.linalg.norm(a, axis=-1) - s.look(s.Rs, a)) - (np.linalg.norm(b, axis=-1) - s.look(s.Rs, b))
        return nrm(g)
def hairline(p, recede=0.0, nz=0.0035):
    """height above the hairline (m): forehead, temple corner, sideburn in front of the ear, nape"""
    az = np.degrees(np.arctan2(np.abs(p[:, 0]), p[:, 1])); z = np.interp(az, [0, 25, 42, 55, 66, 76, 84, 92, 180], [0.042, 0.043, 0.039, 0.019, -0.004, -0.022, -0.038, -0.05, -0.06])
    return p[:, 2] - z - recede * 0.03 * np.clip(1 - az / 75, 0, 1) - nz * noise3(p[:, 0] * 170, p[:, 1] * 170, p[:, 2] * 170 + 3)
def grow(sk, name, count=70000, top=0.055, side=0.016, clump=26, clumpk=0.72, mess=0.35, lift=0.55, wave=0.0, curl=0.0, sweep=(0.35, 1.0), melanin=0.93, redness=0.2, rad=(0.000050, 0.000018),
         steps=12, seed=1, recede=0.0, thin=0.0, wet=0.0, rough=0.32, low=-0.045, tint=(0.03, 0.02, 0.014), grey=0.0):
    g = np.random.default_rng(seed); P = np.zeros((0, 3)); 
    while len(P) < count:                           # roots: uniform on the sphere of directions, kept by the scalp mask
        d = nrm(g.normal(size=(count, 3))); m = sk.look(sk.M, d); r = sk.look(sk.R, d); p = d * r[:, None]
        hl = hairline(p, recede);         sb = noise3(p[:, 1] * 220, p[:, 2] * 220, 9) * 0.18; k = (m + sb > g.uniform(0.35, 1.0, count)) & (p[:, 2] > low) & (hl > np.where(np.abs(p[:, 0]) > 0.045, g.uniform(-0.013, 0.017, count), g.uniform(-0.002, 0.010, count)))
        if thin: k &= ~((p[:, 2] > 0.05) & (g.random(count) < thin))
        P = np.concatenate([P, p[k]])
    P = P[:count]; n = sk.normal(P); upn = np.clip((P[:, 2] - 0.02) / 0.055, 0, 1); upn = upn * upn * (3 - 2 * upn); L = (side + (top - side) * upn) * g.uniform(0.72, 1.08, count) * np.clip(0.35 + 0.75 * sk.look(sk.M, P), 0.3, 1) * np.clip(0.16 + hairline(P, recede) / np.where(np.abs(P[:, 0]) > 0.045, 0.036, 0.024), 0.16, 1)
    nc = max(8, count // clump); ci = g.choice(count, nc, replace=False); C = P[ci]                    # clump centres = nearest root
    from mathutils import kdtree
    kd = kdtree.KDTree(nc); [kd.insert(c, i) for i, c in enumerate(C)]; kd.balance(); cid = np.fromiter((kd.find(p)[1] for p in P), int, count)
    crown = np.array([0.012, -0.055, 0.085])
    def flow(p, n, s_):
        a = p - crown; a = a - n * (a * n).sum(-1, keepdims=True); a = nrm(a); fw = np.array([sweep[0], sweep[1], 0.1]); k = np.clip((p[..., 1] + 0.02) / 0.07, 0, 1)[..., None] * np.clip(p[..., 2] / 0.06, 0, 1)[..., None]
        f = a * (1 - k) + fw * k + np.array([0, -0.25, -0.75]) * (1 - np.clip(p[..., 2] / 0.05, 0, 1))[..., None]; return nrm(f)
    cr = g.normal(size=(nc, 3)); cl = g.uniform(0.6, 1.5, nc); cph = g.uniform(0, 6.28, nc)
    def trace(p0, L, rnd, lf, ph):
        X = [p0]; p = p0.copy(); nn = sk.normal(p); d = nrm(nn * 0.7 + flow(p, nn, 0) * 0.5 + rnd * mess * 0.6)
        for i in range(steps):
            t = (i + 1) / steps; nn = nrm(p); f = flow(p, nn, t); tgt = nrm(f * (0.45 + 0.75 * t) + nn * (lf[:, None] * (1.1 - 1.3 * t)) + rnd * mess * (0.35 + 0.5 * t) + np.array([0, 0, -0.35 - 0.9 * wet]) * t)
            d = nrm(d * 0.45 + tgt * 0.55); q = p + d * (L / steps)[:, None]
            if curl: a = ph + t * 6.28 * L / 0.011; e1 = nrm(np.cross(d, [0.3, 0.5, 0.8])); e2 = np.cross(d, e1); q = q + (e1 * np.cos(a)[:, None] + e2 * np.sin(a)[:, None]) * curl
            rr = np.linalg.norm(q, axis=-1); mn = sk.look(sk.Rs, q) + 0.0006 + 0.0035 * t * (1 - wet) * np.clip(L / 0.03, 0.2, 1); q = q * np.maximum(1, mn / rr)[:, None]; X.append(q); p = q
        return np.stack(X, 1)
    lfC = lift * cl; XC = trace(C, L[ci], cr, lfC, cph); X = trace(P, L, 0.35 * g.normal(size=(count, 3)) + 0.75 * cr[cid], lfC[cid] * g.uniform(0.75, 1.25, count), cph[cid] + g.normal(0, 0.5, count))
    t = np.linspace(0, 1, steps + 1)[None, :, None]; pull = clumpk * (t ** 1.3); k0 = g.uniform(0.5, 1.0, count)[:, None, None]
    off = (P - C[cid])[:, None] * 0.35; X = X * (1 - pull * k0) + (XC[cid] + off * (1 - t)) * pull * k0
    X = X + wave * np.sin(t * 9 + cph[cid][:, None, None]) * cr[cid][:, None] * t; X = X + g.normal(0, 0.0005, X.shape) * t
    r = np.linalg.norm(X, axis=-1); mn = sk.look(sk.Rs, X) + 0.0003; X = X * np.maximum(1, mn / r)[..., None]
    W = X @ sk.ax + sk.c; inv = np.array(sk.hb.inverted()); Q = W @ inv[:3, :3].T + inv[:3, 3]
    cv = bpy.data.hair_curves.new(name); cv.add_curves([steps + 1] * count); cv.attributes["position"].data.foreach_set("vector", Q.astype(np.float32).ravel())
    rr = np.linspace(rad[0], rad[1], steps + 1)[None] * g.uniform(0.75, 1.25, (count, 1)); (cv.attributes.get("radius") or cv.attributes.new("radius", 'FLOAT', 'POINT')).data.foreach_set("value", rr.astype(np.float32).ravel())
    ob = bpy.data.objects.new(name, cv); bpy.context.scene.collection.objects.link(ob); ob.parent = sk.rig; ob.parent_type = 'BONE'; ob.parent_bone = sk.hn; bpy.context.view_layer.update(); ob.matrix_world = sk.hb
    hhair._hair_mat(cv, name, melanin, redness, rough); h = [n_ for n_ in cv.materials[0].node_tree.nodes if n_.type == 'BSDF_HAIR_PRINCIPLED'][0]; h.inputs["Random Color"].default_value = 0.25 + grey
    if wet: h.inputs["Coat"].default_value = 0.8; h.inputs["Roughness"].default_value = 0.16
    ob["X"] = 0; ob_W = W; return ob, W
def tint_scalp(sk, body, rgb=(0.05, 0.035, 0.025), strength=0.8, low=-0.045, recede=0.0):
    me = body.data; n = len(me.vertices); co = np.zeros(n * 3, np.float32); me.vertices.foreach_get("co", co); mw = np.array(body.matrix_world)
    dg = bpy.context.evaluated_depsgraph_get(); st = [(m, m.show_viewport) for m in body.modifiers]
    for m, _ in st:
        if m.type != 'ARMATURE': m.show_viewport = False
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); m2 = ev.to_mesh(); co = np.zeros(n * 3, np.float32); m2.vertices.foreach_get("co", co); ev.to_mesh_clear()
    for m, v in st: m.show_viewport = v
    W = co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]; p = (W - sk.c) @ sk.ax.T; r = np.linalg.norm(p, axis=1); m = sk.look(sk.M, p); near = np.abs(r - sk.look(sk.R, p)) < 0.012
    hl = np.clip((hairline(p, recede) + 0.004) / 0.022, 0, 1)
    w = np.clip((m - 0.5) / 0.35, 0, 1) * near * np.clip((p[:, 2] - low) / 0.015, 0, 1) * hl * strength
    at = me.color_attributes.get("scalp_tint") or me.color_attributes.new("scalp_tint", 'FLOAT_COLOR', 'POINT'); at.data.foreach_set("color", np.repeat(w[:, None], 4, 1).astype(np.float32).ravel()); hhair.skin_tint(body, "scalp_tint", rgb, strength=1.0)
def flake_mat(name="flake"):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.90, 0.87, 0.80, 1); b.inputs["Roughness"].default_value = 0.7
    b.inputs["Subsurface Weight"].default_value = 0.4; b.inputs["Subsurface Scale"].default_value = 0.0006; b.inputs["Specular IOR Level"].default_value = 0.3
    N = m.node_tree.nodes; L = m.node_tree.links; tc = N.new("ShaderNodeTexCoord"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 4; n.inputs["Detail"].default_value = 10; L.new(tc.outputs["Object"], n.inputs[0])
    r = N.new("ShaderNodeMapRange"); r.inputs[1].default_value = 0.3; r.inputs[2].default_value = 0.65; r.inputs[3].default_value = 0.55; r.inputs[4].default_value = 1.0; L.new(n.outputs["Fac"], r.inputs[0]); L.new(r.outputs[0], b.inputs["Alpha"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.8; bp.inputs["Distance"].default_value = 0.00015; L.new(n.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"]); return m
