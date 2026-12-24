# rock pigeon and hawk: sculpted body under real rows of feathers; wings are rebuilt every frame from a small arm skeleton
# body space (metres): +x forward, +y left, +z up; origin in the chest. Colours are painted per vertex (attribute col), barbs and shafts in the shader.
from kit import *
import sdf
def nrm(a): a = np.asarray(a, float); return a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-9)
def feathers(P, D_, N_, L, Wd, col, bend=.10, camber=.10, n=8, m=5, tip=1.0, twist=0.0, tipcol=None, tipat=.8, edge=None):
    """many feathers at once: base points, directions, normals, lengths, widths -> vertices, quads, colour, (u, v)"""
    P, D_, N_ = np.asarray(P, float), nrm(D_), nrm(N_); K = len(P); L, Wd = np.broadcast_to(L, K).astype(float), np.broadcast_to(Wd, K).astype(float); S_ = nrm(np.cross(N_, D_)); N_ = np.cross(D_, S_); u = 1 - (1 - np.linspace(0, 1, n)) ** 1.75; w = np.linspace(-1, 1, m); e_ = np.clip(1 - (1 - u) / (.27 * tip), 0, 1); prof = np.clip((u / .10), 0, 1) ** .6 * np.sqrt(1 - e_ ** 2.2); prof[-1] = .10     # points crowd towards the tip: a round end, not a cut one
    U, WW = np.meshgrid(u, w, indexing='ij'); sweep = .10 * U ** 2
    X = P[:, None, None] + D_[:, None, None] * (U * L[:, None, None])[..., None] + S_[:, None, None] * ((WW * prof[:, None] + sweep) * Wd[:, None, None] * .5)[..., None] - N_[:, None, None] * ((bend * U ** 2) * L[:, None, None] + camber * WW ** 2 * prof[:, None] * Wd[:, None, None])[..., None]
    i = np.arange(n * m).reshape(n, m); f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); F_ = (f[None] + (np.arange(K) * n * m)[:, None, None]).reshape(-1, 4); C = np.broadcast_to(np.asarray(col, float).reshape(-1, 1, 1, 3), (K, n, m, 3)).copy()
    if tipcol is not None: k = ss(U, tipat - .06, tipat + .06)[None, ..., None]; C = C * (1 - k) + np.asarray(tipcol, float).reshape(-1, 1, 1, 3) * k
    if edge is not None: k = (ss(np.abs(WW), .62, .95) * .8 + ss(U, .90, .98) * .6).clip(0, 1)[None, ..., None]; C = C * (1 - k) + np.asarray(edge, float) * k
    return X.reshape(-1, 3), F_, C.reshape(-1, 3), np.stack([np.broadcast_to(U, (K, n, m)).ravel(), np.broadcast_to(WW, (K, n, m)).ravel()], -1), np.repeat(np.random.default_rng(K).uniform(0, 1, K), n * m)
def fmerge(L):
    v, f, c, u, r, b = [], [], [], [], [], 0
    for q in L: v.append(q[0]); f.append(q[1] + b); c.append(q[2]); u.append(q[3]); r.append(q[4]); b += len(q[0])
    return [np.concatenate(x) for x in (v, f, c, u, r)]
def feathermat(name='feather', irid=1.0, haze=True):
    m, n = look.new(name); c = n.attr('col', True); s = n('ShaderNodeSeparateXYZ'); n.link(n.attr('fuv', True), s.inputs[0]); u, w, r = s.outputs; aw = n.m('ABSOLUTE', w); cb = n('ShaderNodeCombineXYZ'); n.link(n.m('ADD', n.m('MULTIPLY', u, 60.0), n.m('MULTIPLY', aw, -14.0)), cb.inputs[0]); n.link(n.m('ADD', n.m('MULTIPLY', r, 50.0), n.m('MULTIPLY', aw, 1.2)), cb.inputs[1])
    barb = n.noise(cb.outputs[0], 1.0, 4, .65); sf = n.m('SUBTRACT', 1.0, n.m('MULTIPLY', n.attr('soft'), .72)); c = n.mix(sf, c, n.mix(n.ramp(barb, .30, .70), (.70, .70, .72), (1.22, 1.22, 1.22)), blend='MULTIPLY'); sh = n.m('MULTIPLY', n.ramp(aw, .09, .03), n.m('SUBTRACT', 1.0, n.attr('soft'))); c = n.mix(n.m('MULTIPLY', sh, .45), c, (.10, .10, .11)); c = n.mix(1.0, c, n.mix(r, (.82, .82, .84), (1.14, 1.14, 1.14)), blend='MULTIPLY')
    b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .62, 'Specular IOR Level': .30, 'Sheen Weight': .10}); n.link(c, b.inputs['Base Color']); q = n('ShaderNodeBump', i={'Strength': .55, 'Distance': .0006}); n.link(n.m('ADD', barb, n.m('MULTIPLY', sh, .8)), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal'])
    ir = n.attr('irid'); lw = n('ShaderNodeLayerWeight', i={'Blend': .35}); g = n('ShaderNodeBsdfGlossy', i={'Roughness': .38}); n.link(n.mix(n.ramp(n.m('ADD', lw.outputs['Facing'], n.m('MULTIPLY', n.m('SUBTRACT', r, .5), .35)), .15, .70), (.03, .42, .16), (.42, .05, .36)), g.inputs[0]); x = n('ShaderNodeMixShader'); n.link(n.m('MULTIPLY', ir, .55 * irid), x.inputs[0]); n.link(b.outputs[0], x.inputs[1]); n.link(g.outputs[0], x.inputs[2])
    t = n('ShaderNodeBsdfTranslucent'); n.link(c, t.inputs[0]); y = n('ShaderNodeMixShader', i={0: .22}); n.link(x.outputs[0], y.inputs[1]); n.link(t.outputs[0], y.inputs[2]); out(n, y.outputs[0], haze); return m
def carry(ref, B, Rh):
    """moves the plumage of the fixed pose along with the neck and the head: every feather stays rigid"""
    from scipy.spatial.transform import Rotation as Q; from scipy.spatial import cKDTree; import sdf
    n = 100; a, b = (sdf.catmull([tuple(x) for x in X], n) for X in (ref['A'], B)); ta, tb = (nrm(np.gradient(x, axis=0)) for x in (a, b)); u = np.linspace(0, 1, n); c = np.cross(ta, tb); sn = np.linalg.norm(c, axis=1); an = np.arctan2(sn, (ta * tb).sum(1)); Rt = Q.from_rotvec(c / (sn[:, None] + 1e-9) * an[:, None]); Rr = Q.from_matrix(Rh @ ref['Rh'].T); w = ss(u, .05, .95); Ru = Rt * Q.from_rotvec((Rt.inv() * Rr).as_rotvec() * w[:, None]); sb = ss(u, 0, .30); Ru = Q.from_rotvec(Ru.as_rotvec() * sb[:, None]).as_matrix(); ix_ = np.arange(n)
    def mv(p, root): U_, iv = np.unique(root, axis=0, return_inverse=True); d2 = ((U_[:, None] - a[None]) ** 2).sum(-1); dm = np.sqrt(d2.min(1)); g_ = np.exp(-(d2 - d2.min(1)[:, None]) / (2 * (.010 + .35 * dm)[:, None] * .012)); k = np.round((g_ * ix_).sum(1) / g_.sum(1)).astype(int)[iv.ravel()]; q = np.einsum('nij,nj->ni', Ru[k], p - a[k]) + a[k] + (b[k] - a[k]) * sb[k, None]; return q
    return mv
class Bird:
    """kind: 'pigeon' (blue-bar rock dove) or 'hawk' (brown, barred, hooked beak)"""
    def __init__(s, kind='pigeon', dens=1.0, scale=1.0, pale=False):
        s.kind = kind; hk = kind == 'hawk'; s.k = 1.75 * scale if hk else scale; s.root = link(D.objects.new(kind, None)); s.obs = {}; s.refs = {}; s.folded = False
        if 'feather' not in M: feathermat(); plain('horn', (.025, .022, .022), .45, sc=200, spec=.4, dist=.0004); plain('cere', (.62, .60, .58), .7, sc=300, dist=.0005); plain('bleg', (.50, .045, .035), .55, (.32, .03, .025), 380, .9, .0011, sss=.2, ssc=.002); plain('yleg', (.62, .36, .04), .55, (.42, .22, .03), 380, .9, .0011); plain('oeye', (.75, .16, .015), .10, (.9, .32, .02), 900, 0, spec=.6, coat=.8); plain('yeye', (.80, .50, .03), .10, (.9, .6, .05), 900, 0, spec=.6, coat=.8); plain('pupil', (.004, .004, .005), .05, spec=.6, coat=1.0, bump=0)
        s.G = np.random.default_rng(3); s.dens = dens
    def skeleton(s, neck, hz):
        """neck 0 = stretched forward in flight, 1 = upright standing"""
        a = np.array([(.070, 0, .012), (.108, 0, .026), (.140, 0, .034)]); b = np.array([(.066, 0, .020), (.088, 0, .062), (.098, 0, .108)]); return a * (1 - neck) + b * neck
    def headframe(s, neck, look_):
        hk = s.kind == 'hawk'; Nk = s.skeleton(neck, 0); H0 = Nk[2] + V(.010, 0, .012 if neck > .5 else .004) if False else Nk[2] + V(.010, 0, .004 + .008 * float(ss(neck, .3, .7))); yaw, pit = np.radians(look_); hd = nrm(V(math.cos(pit) * math.cos(yaw), math.cos(pit) * math.sin(yaw), math.sin(pit))); hl = nrm(np.cross((0, 0, 1), hd)); hu = np.cross(hd, hl); return Nk, H0, hd, hl, hu, np.stack([hd, hl, hu], 1)
    def plumage(s, neck):
        """the body feathers in one fixed pose. Sampled once: a feather keeps its place from frame to frame (sampling every pose again made them jump)"""
        if (neck, s.folded) in s.refs: return s.refs[neck, s.folded]
        hk = s.kind == 'hawk'; Nk, H0, hd, hl, hu, Rh = s.headframe(neck, (0, -5)); hr = (.0215, .0165, .0180) if not hk else (.0215, .0185, .0180)
        def fn(p):
            p = p.astype(np.float32); d = sdf.ell(p, (.012, 0, .000), (.098, .050, .053)); d = sdf.smin(d, sdf.ell(p, (.050, 0, -.004), (.056, .048, .052)), .02); d = sdf.smin(d, sdf.cap(p, (-.05, 0, .002), (-.135, 0, .012), .040, .013), .03); d = sdf.smin(d, sdf.tube(p, [Nk[0], Nk[1], Nk[2]], [.040, .028, .0205]), .025); return sdf.smin(d, sdf.ell(p, H0, hr, Rh), .012)
        v, f = sdf.march(fn, (-.17, -.075, -.075), (.21, .075, .18), .0032); nn = sdf.vnormals(v, f).astype(float); v = v.astype(float); nn = nn * np.sign(((v - v.mean(0)) * nn).sum(1).mean()); g = np.random.default_rng(5)
        # contour feathers: sampled by area, flowing from the beak to the tail, small on the head and long on the back
        ar = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1); c = v[f].mean(1); dH = np.linalg.norm(c - H0, axis=1); sz = .0042 + .0135 * ss(dH, .015, .14); sz = sz * (1 - (.34 if not hk else .15) * ss(nn[f].mean(1)[:, 0], .10, .60)); w = ar / sz ** 1.8; n = int(15000 * s.dens); idx = g.choice(len(f), n, p=w / w.sum()); P = c[idx]; Nn = nrm(nn[f[idx]].mean(1)); dh = dH[idx]; L = sz[idx] * g.uniform(.85, 1.2, n); axis = Nk[1] - H0; fl = np.where((dh < .075)[:, None], nrm(axis) * (1 - ss(dh, .03, .075))[:, None] + V(-1, 0, -.25) * ss(dh, .03, .075)[:, None], V(-1, 0, -.02)); fl = fl + V(0, 0, -2.6) * (ss(Nn[:, 0], .30, .75) * min(1, neck * 1.2))[:, None]; T_ = nrm(fl - Nn * (fl * Nn).sum(1)[:, None]); keep = ~(((P - H0) @ hd > hr[0] * .93) & (dh < .032) & (np.linalg.norm((P - H0) - ((P - H0) @ hd)[:, None] * hd, axis=1) < (.0050 if not hk else .02))); P, Nn, L, T_, dh = (q[keep] for q in (P, Nn, L, T_, dh))
        eye = [H0 + Rh @ V(.0065, sy * hr[1] * .90, .0035) for sy in (1, -1)]; ok = np.all([np.linalg.norm(P - e, axis=1) > .0074 for e in eye], axis=0); ok &= ~(s.folded & (P[:, 0] > -.10) & (P[:, 0] < .050) & (P[:, 2] > -.026) & (P[:, 2] < .046) & (np.abs(P[:, 1]) > .030)); P, Nn, L, T_, dh = (q[ok] for q in (P, Nn, L, T_, dh)); T_ = nrm(T_ + g.normal(size=T_.shape) * .10); o_ = np.argsort(-dh); P, Nn, L, T_, dh = (q[o_] for q in (P, Nn, L, T_, dh))
        if not hk:
            grey, slate, head = V(.215, .245, .285), V(.13, .155, .19), V(.085, .105, .135); neckz = ss(dh, .022, .045) * (1 - ss(dh, .062, .088)); C = grey + (head - grey) * (1 - ss(dh, .018, .035))[:, None]; C = C + (slate - C) * neckz[:, None]; C = C + (V(.30, .33, .37) - C) * ((ss(-P[:, 2], .02, .05)) * .5)[:, None]; C = C + (V(.72, .74, .76) - C) * (ss(-P[:, 0], .070, .090) * ss(P[:, 2], -.005, .012) * .8)[:, None]; ir = neckz
        else:
            br, cr = V(.12, .062, .030), V(.52, .40, .27); under = ss(-Nn[:, 2] + .25 * Nn[:, 0], -.15, .25); C = br + (cr - br) * under[:, None]; bars = (np.sin(P[:, 0] * 420 + 2 * np.sin(P[:, 1] * 160)) > .35) * under; C = C * (1 - bars[:, None] * .72); C = C + (V(.10, .055, .03) - C) * (1 - ss(dh, .02, .05))[:, None] * .8; ir = np.zeros(len(P))
        C = C * g.uniform(.86, 1.14, len(P))[:, None]; q = feathers(P + Nn * .0004, T_ + Nn * (.10 + .10 * (1 - ss(dh, .03, .09)))[:, None], Nn, L * 1.4, L * .86, C, .10, .10, 8, 5, 1.6, edge=None); R_ = dict(q=q, ir=np.repeat(ir, 40), root=np.repeat(P, 40, 0))
        R_.update(uv=v - nn * .0020, uf=f, A=np.array([*Nk, H0]), Rh=Rh); s.refs[neck, s.folded] = R_; return R_
    def body(s, neck=0.0, look_=(0, 0), legs='tuck', fold=0.0):
        """builds body feathers, head, beak, eyes, feet. Rebuilt only when the neck pose changes."""
        key = (round(neck, 3), tuple(np.round(look_, 1)), legs, s.folded); s.last = (neck, look_, legs)
        if s.obs.get('key') == key: return
        s.obs['key'] = key
        for o in s.obs.pop('body', []): D.objects.remove(o)
        hk = s.kind == 'hawk'; Nk, H0, hd, hl, hu, Rh = s.headframe(neck, look_); hr = (.0215, .0165, .0180) if not hk else (.0215, .0185, .0180); O = []
        eye = [H0 + Rh @ V(.0065, sy * hr[1] * .90, .0035) for sy in (1, -1)]
        ref = s.plumage(1.0 if s.folded else .35); q, ir = ref['q'], ref['ir']; mv = carry(ref, np.array([*Nk, H0]), Rh); O.append(s.fobj((mv(q[0], ref['root']), *q[1:]), ir, soft=.80)); vu = mv(ref['uv'], ref['uv'])
        b = poly('under', vu, ref['uf'], 'feather', tags=dict(irid=np.zeros(len(vu)))); a = b.data.attributes.new('col', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.tile(np.float32((.10, .115, .14) if not hk else (.16, .10, .06)), len(vu))); O.append(b)
        # head parts
        pl = lambda p: H0 + np.asarray(p) @ Rh.T
        if not hk:
            up = [(.0165, 0, .0012), (.0220, 0, .0016), (.0290, 0, .0006), (.0350, 0, -.0022), (.0380, 0, -.0058)]; O.append(poly('beak', *tube(pl(sdf.catmull(up, 22)), np.interp(np.linspace(0, 1, 22), [0, .3, .8, 1], [.0052, .0040, .0028, .0008]), 14), 'horn')); O.append(poly('beak2', *tube(pl(sdf.catmull([(.0165, 0, -.0032), (.026, 0, -.0032), (.0350, 0, -.0056)], 14)), np.linspace(.0040, .0010, 14), 12), 'horn')); sv, sf = sphere(16, 10)
            for sy in (1, -1): O.append(poly('cere', pl(sv * (.0046, .0028, .0024) + V(.0205, sy * .0021, .0044)), sf, 'cere'))
        else:
            up = [(.0150, 0, .0030), (.0215, 0, .0034), (.0275, 0, .0004), (.0300, 0, -.0050), (.0285, 0, -.0095)]; O.append(poly('beak', *tube(pl(sdf.catmull(up, 24)), np.interp(np.linspace(0, 1, 24), [0, .35, .8, 1], [.0072, .0058, .0030, .0006]), 14), 'horn')); O.append(poly('beak2', *tube(pl(sdf.catmull([(.0150, 0, -.0030), (.0220, 0, -.0040), (.0265, 0, -.0062)], 12)), np.linspace(.0050, .0016, 12), 12), 'horn')); sv, sf = sphere(16, 10); O.append(poly('cere', pl(sv * (.0052, .0066, .0056) + V(.0165, 0, .0026)), sf, 'yleg'))
        sv, sf = sphere(24, 16)
        for e, sy in zip(eye, (1, -1)): O.append(poly('eye', sv * .0046 + e - hl * sy * .0012, sf, 'oeye' if not hk else 'yeye')); O.append(poly('pup', sv * .0024 + e + hl * sy * .0018 + hd * .0003, sf, 'pupil')); O.append(poly('ring', *tube([e + Rh @ V(.0050 * math.cos(a), sy * .0008, .0050 * math.sin(a)) for a in np.linspace(0, 6.283, 22)], .0007, 8, False), 'cere' if not hk else 'horn'))
        O += s.feet(legs, hk); s.obs['body'] = O
        for o in O: o.parent = s.root
        s.root.scale = (s.k,) * 3
    def feet(s, mode, hk):
        O = []; mt = 'yleg' if hk else 'bleg'
        for sy in (1, -1):
            if mode == 'tuck': hip, ank, d = V(-.035, sy * .016, -.040), V(-.085, sy * .013, -.040), V(-1, 0, -.05); up = V(0, 0, -1)
            elif mode == 'stand': hip, ank, d = V(-.002, sy * .020, -.045), V(.004, sy * .022, -.101), V(1, 0, 0); up = V(0, 0, 1)
            else: hip, ank, d = V(.015, sy * .022, -.042), V(.055, sy * .026, -.090), V(.72, 0, -.70); up = V(.5, 0, .5)
            O.append(poly('leg', *tube(sdf.catmull([hip, (hip + ank) / 2 + V(-.004, 0, 0), ank], 14), np.linspace(.0072 if hk else .0060, .0034 if not hk else .0045, 14), 12), mt)); sd = nrm(np.cross(up, d)); lt = 1.35 if hk else 1.0
            for a, l in ((0, .034), (34, .028), (-34, .028), (180, .015)):
                q = nrm(d * math.cos(math.radians(a)) + sd * math.sin(math.radians(a))); l = l * lt; Q = sdf.catmull([ank, ank + q * l * .35 + up * .0028, ank + q * l * .75 + up * .0008, ank + q * l], 14); O.append(poly('toe', *tube(Q, np.linspace(.0032, .0017, 14) * lt * (1 + .12 * np.sin(np.linspace(0, 19, 14))), 10), mt)); O.append(poly('claw', *tube(sdf.catmull([Q[-1] - q * .001, Q[-1] + q * .004 * lt + up * .0012, Q[-1] + q * (.007 if not hk else .011) * lt - up * (.0024 if not hk else .006)], 8), np.linspace(.0014, .0002, 8) * lt, 8), 'horn'))
        return O
    def fobj(s, q, ir=None, name='feathers', soft=0):
        v, f, c, u, r = q; o = poly(name, v, f, 'feather', tags=dict(irid=np.zeros(len(v)) if ir is None else ir, soft=np.full(len(v), soft))); a = o.data.attributes.new('col', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', c.astype(np.float32).ravel()); a = o.data.attributes.new('fuv', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.concatenate([u, r[:, None]], 1).astype(np.float32).ravel()); return o
    def wings(s, up=0.0, spread=1.0, sweep=0.0, wrist=0.0, tail=.35, tz=0.0, fold=0.0):
        """up = shoulder angle in degrees, wrist = extra angle of the hand, spread 0..1, fold 1 = closed on the back"""
        for k in ('wl', 'wr', 'tail'):
            if k in s.obs: D.objects.remove(s.obs.pop(k))
        if s.folded != (fold >= .5):
            s.folded = fold >= .5
            if 'key' in s.obs: s.body(*s.last)
        hk = s.kind == 'hawk'; g = np.random.default_rng(9); col = dict(prim=V(.105, .110, .125), sec=V(.19, .215, .25), cov=V(.33, .37, .42), bar=V(.028, .030, .036), under=V(.45, .47, .50)) if not hk else dict(prim=V(.055, .034, .020), sec=V(.085, .048, .026), cov=V(.125, .068, .034), bar=V(.030, .018, .012), under=V(.45, .36, .26))
        for key, sy in (('wl', 1), ('wr', -1)):
            if fold < .5:
                a, b = math.radians(up), math.radians(up + wrist); sh = V(.040, sy * .034, .026); lu, lf, lh = .075, .088, .070; e1 = V(-.42 - .4 * sweep, sy * math.cos(a), math.sin(a)); e1 = nrm(e1); e2 = nrm(V(.55 - .6 * sweep, sy * math.cos((a * .4 + b * .6)), math.sin(a * .4 + b * .6))); e3 = nrm(V(-.05 - .9 * sweep, sy * math.cos(b), math.sin(b))); el = sh + e1 * lu * (.6 + .4 * spread); wr = el + e2 * lf * (.6 + .4 * spread); ti = wr + e3 * lh; nU = nrm(np.cross(e2, V(-1, 0, 0)) * -sy); nU = nU * np.sign(nU[2] + 1e-6); L = []; back = V(-1, 0, 0); nh = nrm(np.cross(e3, back)); nh = nh * (1 if nh @ nU > 0 else -1)
                n = 10; t = np.linspace(0, 1, n); P = wr + (ti - wr) * t[:, None]; ang = np.radians(np.interp(t, [0, 1], [74, 6]) * (1.0 + .10 * (1 - spread))); Dd = e3 * np.cos(ang)[:, None] + back * np.sin(ang)[:, None]; Lp = np.interp(t, [0, .55, 1], [.112, .150, .158]) * (1.12 if hk else 1); L.append(feathers(P - nh * .0012 * np.arange(n)[:, None], Dd, nh, Lp, .023 if not hk else .030, col['prim'] * g.uniform(.9, 1.1, n)[:, None], .06, .08, 14, 7, .9 if not hk else .7, tipcol=col['bar'], tipat=.72))
                n = 12; t = np.linspace(0, 1, n); P = el + (wr - el) * t[:, None] - e2 * .0; Dd = back + e2 * np.interp(t, [0, 1], [-.12, .26])[:, None]; L.append(feathers(P - nU * .0012 * np.arange(n)[:, None], Dd, nU, .100 if not hk else .125, .026, col['sec'] * g.uniform(.92, 1.08, n)[:, None], .07, .10, 12, 7, 1.0, tipcol=col['bar'], tipat=.80)); n = 6; t = np.linspace(.05, .95, n); P = sh + (el - sh) * t[:, None]; L.append(feathers(P, np.tile(V(-1, 0, -.05), (n, 1)), nU, .088, .030, col['sec'], .08, .10, 10, 7, 1.0, tipcol=col['bar'], tipat=.82))
                arm = np.concatenate([sh + (el - sh) * np.linspace(0, 1, 8)[:, None], el + (wr - el) * np.linspace(0, 1, 12)[1:, None], wr + (ti - wr) * np.linspace(0, .92, 9)[1:, None]]); Na = np.concatenate([np.tile(nU, (19, 1)), np.tile(nh, (8, 1))])
                for sd in (1, -1):
                    for j, (l, w, off, cc) in enumerate(((.062, .024, .000, col['cov'] if sd > 0 else col['under']), (.045, .021, .004, col['cov'] if sd > 0 else col['under']), (.030, .017, .008, col['cov'] * .92 if sd > 0 else col['under']), (.019, .013, .011, col['cov'] * .86 if sd > 0 else col['under']))):
                        q = np.repeat(arm, 2 if j else 1, 0)[:]; Nq = np.repeat(Na, 2 if j else 1, 0) * sd; q = q + g.normal(size=q.shape) * .0015 + V(.004 + off * .5, 0, 0) + Nq * (.0022 + .0011 * j); dd = np.tile(V(-1, 0, 0), (len(q), 1)) + np.repeat(np.concatenate([np.zeros((19, 3)), e3 * np.linspace(.1, 1.0, 8)[:, None]]), 2 if j else 1, 0); L.append(feathers(q, dd - Nq * .05, Nq, l * g.uniform(.92, 1.08, len(q)), w, cc * g.uniform(.92, 1.08, len(q))[:, None], .05, .14, 6, 5, 1.4, tipcol=col['bar'] if (j == 1 and sd > 0) else None, tipat=.70))
                L.append(s.arm_(arm, col['cov'])); s.obs[key] = s.fobj(fmerge(L), name=key)
            else:                                          # closed wing: long flight feathers over the rump, two dark bars across the coverts
                L = []; lay = lambda x, z: V(x, sy * (.0505 * math.sqrt(max(.05, 1 - ((x - .012) / .115) ** 2 * .8)) * math.sqrt(max(.10, 1 - ((z - .0) / .060) ** 2)) + .004), z)
                for i in range(9): z = .030 - .0030 * i; p = lay(-.030 - .004 * i, z); L.append(feathers([p + V(0, sy * .001 * (9 - i) * .3, 0)], [(-1, -sy * .24, .02 - .015 * i)], [(0, sy * .8, .6)], .130 - .005 * i, .018, col['prim'], .02, .08, 12, 5, .8))
                rows = [(-.050, .078, col['sec'], None), (-.030, .060, col['cov'], col['bar']), (-.008, .046, col['cov'], None), (.010, .044, col['cov'], col['bar']), (.030, .034, col['cov'], None), (.044, .028, col['cov'] * .95, None), (.057, .022, col['cov'] * .9, None)]
                for j, (x, l, cc, bar) in enumerate(rows):          # staggered rows, no two feathers alike: a real wing is not a tiled roof
                    n9 = 10 if j % 2 else 9; q9 = np.random.default_rng(91 + j + (sy > 0) * 20); zs = np.linspace(-.026, .046, 9)[:1] + (np.arange(n9) - (.5 if j % 2 else 0)) * .009 + q9.uniform(-.0012, .0012, n9); P = np.array([lay(x - .010 * abs(z - .01) / .03 + q9.uniform(-.0045, .0045), z) + V(0, sy * (.0012 * j + q9.uniform(0, .0007)), 0) for z in zs]); Nq = nrm(P * V(.25, 1, .9) + q9.normal(0, .0035, (n9, 3))); L.append(feathers(P, np.stack([np.full(n9, -1.0), -sy * .10 + q9.normal(0, .03, n9), -.10 + q9.normal(0, .075, n9)], 1) + Nq * .13, Nq, l * q9.uniform(.86, 1.12, n9), .0165 * q9.uniform(.92, 1.16, n9), cc * q9.uniform(.80, 1.10, n9)[:, None], .03, .10, 9, 5, 1.2, tipcol=bar, tipat=.66))
                s.obs[key] = s.fobj(fmerge(L), name=key)
            s.obs[key].parent = s.root
        n = 12; t = np.linspace(-1, 1, n); a = t * math.radians(6 + 42 * tail); P = np.stack([np.full(n, -.120), .012 * t, .012 + .0006 * (n - np.abs(np.arange(n) - 5.5) * 2) - .011 * t ** 2], -1); NR = np.stack([np.zeros(n), .85 * t, np.ones(n)], -1)          # the tail is a shallow roof: the outer feathers hang, so it never vanishes edge-on
        Dd = np.stack([-np.cos(a), np.sin(a), np.full(n, tz)], -1); base = V(.13, .15, .185) if not hk else V(.16, .085, .04); L = [feathers(P, Dd, NR, .118 if not hk else .150, .026, base, .03, .08, 14, 7, 1.3, tipcol=col['bar'], tipat=.74)]
        n = 9; t = np.linspace(-1, 1, n); a = t * math.radians(5 + 30 * tail); P = np.stack([np.full(n, -.085), .020 * t, .022 - .006 * t ** 2], -1); L.append(feathers(P, np.stack([-np.cos(a), np.sin(a), np.full(n, tz - .10)], -1), np.tile(V(0, 0, 1), (n, 1)), .075, .024, V(.55, .57, .60) if not hk else base, .04, .1, 8, 5, 1.4)); s.obs['tail'] = s.fobj(fmerge(L), name='tail'); s.obs['tail'].parent = s.root
    def arm_(s, arm, c): v, f = tube(arm, np.interp(np.linspace(0, 1, len(arm)), [0, .4, 1], [.0105, .0075, .0035]), 10); return v, f, np.tile(c * .8, (len(v), 1)), np.zeros((len(v), 2)), np.zeros(len(v))
    def fly(s, t, hz=6.0, neck=0.0, look_=(0, -6), legs='tuck', glide=0.0, ph=0.0, amp=1.0):
        """wing beat: fast down, slower up with the hand folding in"""
        s.body(neck, look_, legs); u = ((t + ph) * hz) % 1.0; dn = u < .45; q = math.cos(math.pi * u / .45) if dn else -math.cos(math.pi * (u - .45) / .55); a = (14 + 50 * q) * (1 - glide) * amp + 12 * glide; lag = (-20 * math.sin(math.pi * u / .45) * -1 if dn else -34 * math.sin(math.pi * (u - .45) / .55)) * (1 - glide); sp = 1.0 if dn else 1 - .42 * math.sin(math.pi * (u - .45) / .55) * (1 - glide); s.wings(a, sp, .30 * (1 - sp) + .10 * glide, lag, .28); return -.010 * q * (1 - glide)
    def put(s, loc, fwd=(1, 0, 0), roll=0.0, up=(0, 0, 1)):
        x = nrm(np.asarray(fwd, float)); y = nrm(np.cross(up, x)); z = np.cross(x, y); R = Matrix(np.stack([x, y, z], 1).tolist()) @ Matrix.Rotation(math.radians(roll), 3, 'X'); s.root.rotation_mode = 'QUATERNION'; s.root.rotation_quaternion = R.to_quaternion(); s.root.location = loc; s.root.scale = (s.k,) * 3
