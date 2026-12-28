# flamingo film models: greater flamingo (pink that can fade to white or flash blue), grey chick, kingfisher, bowl of blueberries, brine shrimp, single feather
# body space (metres): +x forward, +y left, +z up. Built on the pigeon kit (feathers, sdf, poly, tube)
from kit import *
import sdf
from bird import feathers, fmerge, Bird, nrm
PKMATS = []
def vmul(n, v, k): return n('ShaderNodeVectorMath', operation='MULTIPLY', i={1: k}).outputs[0] if False else _vm(n, v, k)
def _vm(n, v, k): q = n('ShaderNodeVectorMath', operation='MULTIPLY'); n.link(v, q.inputs[0]); q.inputs[1].default_value = k; return q.outputs[0]
def setpk(pk, blue=0.0):
    """pk 1 = full pink, 0 = faded white; blue 1 = the imagined all-blue bird"""
    for m in PKMATS:
        nd = m.node_tree.nodes
        if 'pk' in nd: nd['pk'].outputs[0].default_value = pk
        if 'bl' in nd: nd['bl'].outputs[0].default_value = blue
def _pkval(n, name, v):
    q = n('ShaderNodeValue'); q.name = name; q.outputs[0].default_value = v; return q.outputs[0]
def flfeather(name='flf', haze=True, reg=True):
    """feathers: col = pink colour, wh = colour once faded, both per vertex; barbs and soft edges in the shader"""
    m, n = look.new(name); PKMATS.append(m) if reg else 0; pk, bl = _pkval(n, 'pk', 1.0), _pkval(n, 'bl', 0.0)
    c = n.mix(pk, n.attr('wh', True), n.attr('col', True)); c = n.mix(n.m('MULTIPLY', bl, n.attr('nb')), c, (.012, .085, .52))
    s = n('ShaderNodeSeparateXYZ'); n.link(n.attr('fuv', True), s.inputs[0]); u, w, r = s.outputs; aw = n.m('ABSOLUTE', w); cb = n('ShaderNodeCombineXYZ'); n.link(n.m('ADD', n.m('MULTIPLY', u, 70.0), n.m('MULTIPLY', aw, -16.0)), cb.inputs[0]); n.link(n.m('ADD', n.m('MULTIPLY', r, 50.0), n.m('MULTIPLY', aw, 1.2)), cb.inputs[1])
    barb = n.noise(cb.outputs[0], 1.0, 4, .65); c = n.mix(.55, c, n.mix(n.ramp(barb, .30, .70), (.80, .80, .82), (1.15, 1.15, 1.15)), blend='MULTIPLY'); sh = n.ramp(aw, .09, .03); c = n.mix(n.m('MULTIPLY', sh, .25), c, (.55, .45, .45), blend='MULTIPLY'); c = n.mix(1.0, c, n.mix(r, (.88, .88, .90), (1.10, 1.10, 1.10)), blend='MULTIPLY')
    b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .70, 'Specular IOR Level': .22, 'Sheen Weight': .35, 'Sheen Roughness': .4}); n.link(c, b.inputs['Base Color']); q = n('ShaderNodeBump', i={'Strength': .5, 'Distance': .0008}); n.link(n.m('ADD', barb, n.m('MULTIPLY', sh, .8)), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal'])
    t = n('ShaderNodeBsdfTranslucent'); n.link(c, t.inputs[0]); y = n('ShaderNodeMixShader', i={0: .20}); n.link(b.outputs[0], y.inputs[1]); n.link(t.outputs[0], y.inputs[2]); out(n, y.outputs[0], haze); return m
def flskin(name, pink, white, rough=.75, sc=900, haze=True, blue=True, reg=True):
    """the short velvet feathers of neck and head: a mesh with a fine feather grain"""
    m, n = look.new(name); PKMATS.append(m) if reg else 0; pk, bl = _pkval(n, 'pk', 1.0), _pkval(n, 'bl', 0.0); v = n.attr('rest', True)
    c = n.mix(pk, white, pink)
    if blue: c = n.mix(bl, c, (.012, .085, .52))
    g = n.noise(vmul(n, v, (1, 1, 2.2)), sc, 5, .7); c = n.mix(n.ramp(g, .3, .75), c, n.mix(.5, c, (.7, .7, .72), blend='MULTIPLY')); big = n.noise(v, 9, 3, .5); c = n.mix(n.ramp(big, .35, .7), c, n.mix(.15, c, (1.2, 1.1, 1.1), blend='MULTIPLY'))
    b = n('ShaderNodeBsdfPrincipled', i={'Roughness': rough, 'Specular IOR Level': .2, 'Sheen Weight': .5, 'Sheen Roughness': .35, 'Subsurface Weight': .05}); n.link(c, b.inputs['Base Color']); q = n('ShaderNodeBump', i={'Strength': .35, 'Distance': .0006}); n.link(g, q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); out(n, b.outputs[0], haze); return m
def fobj(name, q, wh, mat, nb=None):
    v, f, c, u, r = q; o = poly(name, v, f, mat, tags=dict(nb=np.ones(len(v)) if nb is None else nb))
    for k, a_ in (('col', c), ('wh', wh)): a = o.data.attributes.new(k, 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.asarray(a_, np.float32).ravel())
    a = o.data.attributes.new('fuv', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.concatenate([u, r[:, None]], 1).astype(np.float32).ravel()); return o
PINK, PINKD, BLK = V(.90, .22, .30), V(.82, .07, .13), V(.012, .011, .012)
POSES = dict(          # neck control points from the chest, head forward direction, head up direction
    up=([(.15, 0, .05), (.25, 0, .13), (.29, 0, .25), (.21, 0, .36), (.18, 0, .46), (.23, 0, .55), (.30, 0, .57)], (.80, 0, -.55), (.55, 0, .80)),
    look=([(.15, 0, .05), (.25, 0, .13), (.29, 0, .24), (.25, 0, .33), (.30, 0, .40), (.38, 0, .38)], (.45, 0, -.89), (.89, 0, .45)),
    feed=([(.15, 0, .05), (.26, 0, .07), (.36, 0, -.02), (.42, 0, -.25), (.46, 0, -.52), (.46, 0, -.70), (.42, 0, -.80)], (-.30, 0, -.95), (-.95, 0, .30)),
    bowl=([(.15, 0, .05), (.26, 0, .07), (.38, 0, -.02), (.46, 0, -.22), (.52, 0, -.46), (.53, 0, -.62), (.55, 0, -.70)], (.25, 0, -.97), (.97, 0, .25)),
    rest=([(.15, 0, .05), (.24, 0, .13), (.24, 0, .24), (.15, 0, .32), (.13, 0, .42), (.19, 0, .47), (.26, 0, .48)], (.85, 0, -.35), (.35, 0, .93)))
class Flamingo:
    """greater flamingo, about 1.25 m tall. pk() fades the pink to white, blue flashes the imagined blue bird"""
    H = .86          # body centre above the feet
    def __init__(s, name='fl', dens=1.0, seed=1, mat=None, wade=0.0, sfx=''):
        s.name = name; s.root = link(D.objects.new(name, None)); s.g = np.random.default_rng(seed); s.dyn = []; s.wade = wade; s.sfx = sfx
        if 'flf' + sfx not in M: r_ = sfx == ''; flfeather('flf' + sfx, reg=r_); flskin('flneck' + sfx, (.88, .26, .34), (.80, .78, .75), reg=r_); flskin('flface' + sfx, (.92, .45, .48), (.86, .80, .76), sc=1400, reg=r_)
        if 'flbill' not in M:
            plain('flbill', (.86, .60, .58), .45, (.70, .42, .42), 300, .4, .0006, spec=.4, sss=.1, ssc=.002); plain('flbtip', (.012, .011, .012), .35, (.03, .028, .03), 400, .3, .0004, spec=.5, coat=.3)
            plain('flleg', (.80, .30, .34), .55, (.60, .20, .24), 260, 1.0, .0012, sss=.25, srad=(1, .3, .25), ssc=.006); plain('fleye', (.95, .78, .10), .12, (.8, .55, .05), 600, 0, spec=.7, coat=.9); plain('pupil', (.004, .004, .005), .05, spec=.6, coat=1.0, bump=0)
        s.mat = mat or ('flf' + sfx); s.plumage(dens); s.legs(); s.neck('up')
    def plumage(s, dens):
        g = s.g
        def fn(p):
            p = p.astype(np.float32); d = sdf.ell(p, (0, 0, 0), (.24, .118, .110)); d = sdf.smin(d, sdf.ell(p, (.11, 0, -.005), (.12, .100, .105)), .05); d = sdf.smin(d, sdf.ell(p, (-.04, 0, .030), (.23, .125, .085)), .05); d = sdf.smin(d, sdf.cap(p, (-.15, 0, .02), (-.31, 0, .035), .075, .025), .05); return sdf.smin(d, sdf.cap(p, (.14, 0, .04), (.19, 0, .12), .055, .040), .04)
        v, f = sdf.march(fn, (-.36, -.16, -.16), (.30, .16, .20), .006); nn = sdf.vnormals(v, f).astype(float); v = v.astype(float); nn = nn * np.sign(((v - v.mean(0)) * nn).sum(1).mean())
        ar = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1); c = v[f].mean(1); sz = .020 + .045 * ss(-c[:, 0], -.10, .20) * (.6 + .4 * ss(c[:, 2], -.05, .08)); w = ar / sz ** 1.8; n = int(11000 * dens); idx = g.choice(len(f), n, p=w / w.sum()); P = c[idx]; Nn = nrm(nn[f[idx]].mean(1)); L = sz[idx] * g.uniform(.85, 1.2, n)
        fl = V(-1, 0, -.15) + np.c_[np.zeros(n), np.zeros(n), -1.6 * ss(-Nn[:, 2], .2, .7)]; T_ = nrm(fl - Nn * (fl * Nn).sum(1)[:, None]); T_ = nrm(T_ + g.normal(size=T_.shape) * .08); o_ = np.argsort(P[:, 0])[::-1]; P, Nn, L, T_ = P[o_], Nn[o_], L[o_], T_[o_]
        wing = ss(P[:, 2], -.01, .05) * ss(np.abs(P[:, 1]), .04, .09) * ss(P[:, 0], .12, .02); C = PINK + (PINKD - PINK) * wing[:, None]; C = C * g.uniform(.86, 1.12, n)[:, None]; C = C * (1 - .25 * ss(-P[:, 2], .02, .10))[:, None]; Wh = V(.84, .81, .77) + (V(.86, .70, .70) - V(.84, .81, .77)) * wing[:, None]; Wh = Wh * g.uniform(.94, 1.04, n)[:, None]
        L_ = [feathers(P + Nn * .0006, T_ + Nn * .030, Nn, L * 1.55, L * .62, C, .06, .12, 8, 5, 1.2)]; WH = [np.repeat(Wh, 40, 0)]
        for sy in (1, -1):          # the black flight feathers along the folded wing, under the pink coverts at the back
            k = 9; t = np.linspace(0, 1, k); p = np.stack([-.05 - .20 * t, sy * (.112 - .03 * t), .045 - .01 * t], -1); q = feathers(p, np.tile(V(-1, -sy * .08, -.10), (k, 1)), np.tile(V(0, sy * .7, .7), (k, 1)), .26 - .05 * t, .035, np.tile(BLK, (k, 1)), .04, .10, 12, 5, .9); L_.append(q); WH.append(np.tile(BLK, (len(q[0]), 1)))
            k = 12; t = np.linspace(0, 1, k); p = np.stack([.04 - .26 * t, sy * (.118 - .02 * t), .062 - .012 * t], -1); q = feathers(p, np.tile(V(-1, -sy * .05, -.08), (k, 1)), np.tile(V(0, sy * .5, .85), (k, 1)), .20 - .03 * t, .045, (PINKD * g.uniform(.9, 1.08, k)[:, None]), .05, .12, 10, 5, 1.2); L_.append(q); WH.append(np.repeat(V(.86, .72, .72)[None] * g.uniform(.95, 1.03, k)[:, None], len(q[0]) // k, 0))
        q = fmerge(L_); o = fobj(s.name + 'F', q, np.concatenate(WH), s.mat); o.parent = s.root
        u = poly(s.name + 'U', v - nn * .004, f, 'flneck' + s.sfx); u.parent = s.root; s.objs = [o, u]
    def legs(s):
        g = s.g; s.legsob = []
        for sy, ph in ((1, 0), (-1, .5)):
            hip, ank, ft = V(.02, sy * .055, -.09), V(-.045, sy * .062, -.47), V(-.005, sy * .060, -s.H)
            P = np.vstack([sdf.catmull([hip, (hip + ank) / 2 + V(0, 0, 0), ank], 16)[:-1], sdf.catmull([ank, (ank + ft) / 2 + V(.004, 0, 0), ft], 22)]); r = np.interp(np.linspace(0, 1, len(P)), [0, .15, .40, .43, .46, 1], [.022, .012, .010, .016, .010, .008])
            o = poly('leg', *tube(P, r, 12), 'flleg'); o.parent = s.root; s.legsob.append(o); sd = V(0, 1, 0)
            for a in (-38, 0, 38):          # three front toes joined by webbing
                d = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0); Q = sdf.catmull([ft, ft + d * .025 + V(0, 0, .004), ft + d * .055 + V(0, 0, .0015), ft + d * .075], 12); o = poly('toe', *tube(Q, np.linspace(.0065, .0025, 12), 8), 'flleg'); o.parent = s.root; s.legsob.append(o)
            a = np.radians(np.linspace(-38, 38, 9)); rr = np.interp(np.abs(np.linspace(-1, 1, 9)), [0, 1], [.050, .070]); v = [ft + V(0, 0, .003)] + [ft + V(math.cos(x) * q_ * .92, math.sin(x) * q_ * .92, .002) for x, q_ in zip(a, rr)]; o = poly('web', v, [(0, i + 1, i + 2) for i in range(8)], 'flleg'); o.parent = s.root; s.legsob.append(o)
    def neck(s, pose, pose2=None, u=0.0, sway=(0, 0, 0)):
        """rebuilds neck, head and bill: blend of two poses, plus a sideways sway"""
        for o in s.dyn: D.objects.remove(o)
        s.dyn = []; A, h1, u1 = POSES[pose]; A = sdf.catmull(A, 14); h1, u1 = V(*h1), V(*u1)
        if pose2: B, h2, u2 = POSES[pose2]; A = A * (1 - u) + sdf.catmull(B, 14) * u; h1 = h1 * (1 - u) + V(*h2) * u; u1 = u1 * (1 - u) + V(*u2) * u
        A = A + np.outer(np.linspace(0, 1, len(A)) ** 1.5, sway); hd = nrm(h1); hu = nrm(u1 - hd * (u1 @ hd)); hl = np.cross(hu, hd); R = np.stack([hd, hl, hu], 1)
        P = sdf.catmull(A, 70); r = np.interp(np.linspace(0, 1, 70), [0, .10, .5, .92, 1], [.062, .040, .032, .030, .034]); o = poly('neck', *tube(P, r, 18), 'flneck' + s.sfx); s.dyn.append(o); H0 = P[-1] + hd * .012 + hu * .010
        pl = lambda p: H0 + np.asarray(p) @ R.T; hv, hf = sphere(28, 18); s.dyn.append(poly('head', pl(hv * (.045, .030, .032)), hf, 'flface' + s.sfx))
        up = [(.020, 0, .004), (.050, 0, .006), (.080, 0, .000), (.100, 0, -.020), (.112, 0, -.048)]; Q = pl(sdf.catmull(up, 30)); rb = np.interp(np.linspace(0, 1, 30), [0, .35, .75, 1], [.021, .017, .011, .004]); s.dyn.append(poly('bill', *tube(Q[:19], rb[:19], 16), 'flbill')); s.dyn.append(poly('btip', *tube(Q[17:], rb[17:] * 1.03, 16), 'flbtip'))
        lo = [(.025, 0, -.012), (.060, 0, -.014), (.088, 0, -.024), (.100, 0, -.040)]; Q = pl(sdf.catmull(lo, 20)); s.dyn.append(poly('lowb', *tube(Q[:12], np.linspace(.015, .010, 12), 14), 'flbill')); s.dyn.append(poly('lowt', *tube(Q[11:], np.linspace(.010, .004, 9), 14), 'flbtip'))
        ev, ef = sphere(16, 10)
        for sy in (1, -1): e = pl((.008, sy * .027, .010)); s.dyn.append(poly('eye', ev * .0065 + e, ef, 'fleye')); s.dyn.append(poly('pup', ev * .0030 + e + hl * sy * .0050, ef, 'pupil'))
        for o in s.dyn: o.parent = s.root
        s.headp = H0; s.bill = pl((.112, 0, -.048))
    def put(s, loc, yaw=0.0, bob=0.0):
        s.root.location = (loc[0], loc[1], loc[2] + s.H + bob); s.root.rotation_euler = (0, 0, math.radians(yaw))
    def world(s, p): return np.array(s.root.matrix_world @ Vector(p))
def chick(name='chick'):
    """a grey downy chick a few days old: puffy round body, straight dark bill, pinkish grey legs"""
    plain('chbill', (.10, .10, .11), .5, sc=300, spec=.3); plain('pupil', (.004, .004, .005), .05, spec=.6, coat=1.0, bump=0); plain('chleg', (.42, .30, .30), .6, sc=300, sss=.2); root = link(D.objects.new(name, None)); g = np.random.default_rng(4)
    def fn(p): p = p.astype(np.float32); d = sdf.ell(p, (0, 0, .060), (.075, .060, .060)); return sdf.smin(d, sdf.ell(p, (.050, 0, .120), (.036, .032, .034)), .025)
    v, f = sdf.march(fn, (-.10, -.08, -.01), (.10, .08, .17), .0035); nn = sdf.vnormals(v, f).astype(float); v = v.astype(float); nn = nn * np.sign(((v - v.mean(0)) * nn).sum(1).mean())
    ar = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1); c = v[f].mean(1); n = 60000; idx = g.choice(len(f), n, p=ar / ar.sum()); P = c[idx]; Nn = nrm(nn[f[idx]].mean(1)); hd = np.linalg.norm(P - V(.05, 0, .12), axis=1) < .04; L = np.where(hd, .0055, .0105) * g.uniform(.7, 1.3, n)
    C = V(.52, .51, .50) * g.uniform(.88, 1.12, n)[:, None]; C[hd] = C[hd] * 1.1; T_ = nrm(Nn * .30 + V(-1, 0, -.25) * .8 + g.normal(size=(n, 3)) * .30)
    q = feathers(P, T_, nrm(np.cross(T_, g.normal(size=(n, 3)))), L, L * .10, C, .45, .05, 5, 3, 1.6); m = flfeather('chdown'); m.node_tree.nodes['pk'].outputs[0].default_value = 1; o = fobj('down', q, q[2], 'chdown', np.zeros(len(q[0]))); o.parent = root; u = poly('chu', v - nn * .003, f, 'chleg'); u.data.materials[0] = M['chdown'] if False else M['chleg']; u.parent = root
    H0 = V(.05, 0, .12); Q = sdf.catmull([H0 + V(.025, 0, 0), H0 + V(.042, 0, -.004), H0 + V(.054, 0, -.010)], 12); b = poly('cbill', *tube(Q, np.linspace(.007, .002, 12), 10), 'chbill'); b.parent = root; ev, ef = sphere(14, 8)
    for sy in (1, -1): e = poly('ceye', ev * .0060 + H0 + V(.016, sy * .028, .008), ef, 'pupil'); e.parent = root
    for sy in (1, -1): l = poly('cleg', *tube(sdf.catmull([V(0, sy * .03, .02), V(.01, sy * .032, -.010), V(.02, sy * .033, -.028)], 10), .006, 8), 'chleg'); l.parent = root
    return root
def nest(loc, r=.38, h=.24):
    """a cone of dried mud, cracked, a shallow cup on top"""
    plain('mud', (.30, .22, .15), .85, (.18, .13, .09), 9, 1.2, .010, dirt=(.42, .36, .28), dk=.6, dsc=4); n, m = 90, 30; a = np.linspace(0, 2 * np.pi, n, endpoint=False); t = np.linspace(0, 1, m); R = r * (1 - .42 * t) - .18 * r * ss(t, .85, 1.0) * 0; z = h * t; P = []
    for i, tt in enumerate(t):
        rr = r * (1 - .45 * tt ** .9) * (1 + .05 * np.sin(a * 5 + i * .2) + .03 * pn(np.cos(a) * 3, np.sin(a) * 3 + i * .1)); zz = h * ss(tt, 0, 1) ** .8 + .012 * pn(np.cos(a) * 4 + i, np.sin(a) * 4)
        P.append(np.stack([loc[0] + rr * np.cos(a), loc[1] + rr * np.sin(a), loc[2] + zz], -1))
    for tt in np.linspace(.9, 0, 8): rr = r * .55 * tt; P.append(np.stack([loc[0] + rr * np.cos(a), loc[1] + rr * np.sin(a), loc[2] + h - .05 * (1 - tt ** 2) + 0 * a], -1))
    P = np.array(P).reshape(-1, 3); k = len(P) // n; i = np.arange(k * n).reshape(k, n); f = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4); return poly('nest', P, f, 'mud'), loc[2] + h - .05
def berrymat():
    m, n = look.new('berry'); v = n.attr('rest', True); lw = n('ShaderNodeLayerWeight', i={'Blend': .45}); c = n.mix(n.ramp(lw.outputs['Facing'], .2, .9), (.012, .016, .060), (.07, .085, .18)); c = n.mix(n.ramp(n.noise(v, 140, 4, .6), .4, .7), c, (.025, .025, .08))
    b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .48, 'Specular IOR Level': .45, 'Subsurface Weight': .1, 'Subsurface Radius': (.3, .1, .6), 'Subsurface Scale': .002}); n.link(c, b.inputs['Base Color']); q = n('ShaderNodeBump', i={'Strength': .2, 'Distance': .0003}); n.link(n.noise(v, 400, 3), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); out(n, b.outputs[0]); return m
def berry(c, r, g, R=None):
    """one blueberry: slightly flat sphere with a five-pointed crown"""
    sv, sf = sphere(26, 16); z = sv[:, 2]; v = sv * (1, 1, .86) * r; top = ss(z, .80, 1.0); v[:, 2] -= top * r * .25; a = np.arctan2(sv[:, 1], sv[:, 0]); v[:, 2] -= top * r * .10 * (np.cos(a * 5) * .5 + .5); v = v * (1 + .03 * g.normal()) ; R = R if R is not None else rot(*g.uniform(-25, 25, 2), g.uniform(0, 360)); return v @ R.T + c, sf
def bowl(loc, n=150, seed=2, r=.19):
    """turned olive-wood bowl heaped with blueberries; returns the berry objects (top ones first) to eat away"""
    scan('bowlw', 'wood_table_worn', .25, 'rest', tint=(1.05, .78, .55), sat=.9, bump=.6, dist=.002, rough=(.4, .75), spec=.35); berrymat(); g = np.random.default_rng(seed)
    pr = [(0, 0), (r * .55, 0), (r * .62, .006), (r * .92, .040), (r, .085), (r * .97, .092), (r * .90, .055), (r * .55, .022), (0, .018)]; k = 64; a = np.linspace(0, 2 * np.pi, k, endpoint=False); P = np.array([[x * np.cos(a), x * np.sin(a), np.full(k, z)] for x, z in pr]).transpose(0, 2, 1).reshape(-1, 3); i = np.arange(len(pr) * k).reshape(len(pr), k); f = np.stack([i[:-1], i[1:], np.roll(i, -1, 1)[1:], np.roll(i, -1, 1)[:-1]], -1).reshape(-1, 4)
    b = poly('bowl', P + V(*loc), f, 'bowlw'); B = []
    for j in range(n):
        rr = r * .82 * math.sqrt(g.uniform()); th = g.uniform(0, 2 * np.pi); br = g.uniform(.0085, .0115); z = .022 + br + .065 * (1 - (rr / (r * .82)) ** 2) * min(1, j / n * 1.6) + g.uniform(0, .006); B.append((z, poly('berry', *berry(V(loc[0] + rr * math.cos(th), loc[1] + rr * math.sin(th), loc[2] + z), br, g), 'berry')))
    B.sort(key=lambda q: -q[0]); return b, [q[1] for q in B]
def kingfisher(scale=.60):
    """common kingfisher: the pigeon body recoloured (electric blue back, orange belly and cheeks, white throat), a long dagger bill"""
    b = Bird('pigeon', scale=scale); b.wings(0, fold=1.0, tail=.15, tz=-.02); b.body(.75, (0, -8), 'stand'); plain('kbill', (.02, .018, .018), .35, sc=300, spec=.5); plain('kfoot', (.85, .22, .06), .5, sc=300)
    Nk, H0, hd, hl, hu, Rh = b.headframe(.75, (0, -8))
    for k, o in list(b.obs.items()) + [(o.name, o) for o in b.obs.get('body', [])]:
        if not hasattr(o, 'data') or o.data is None or 'col' not in o.data.attributes: continue
        v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3).astype(float); dz = v[:, 2] - (.004 + .25 * v[:, 0]); head = np.linalg.norm(v - H0, axis=1) < .034
        C = np.tile(V(.0, .17, .50), (len(v), 1)); C[dz < -.012] = V(.72, .26, .05); hv = (v - H0) @ Rh; fr_ = hv[:, 0] > -.004; cheek = head & fr_ & (hv[:, 2] < .004) & (hv[:, 2] > -.010); C[cheek] = V(.80, .32, .06); thr = head & fr_ & (hv[:, 2] <= -.010) | ((v[:, 0] > .07) & (dz < -.012) & (v[:, 2] > .06)); C[thr] = V(.80, .78, .72)
        back = (v[:, 0] < -.04) & (v[:, 2] > .0) & (np.abs(v[:, 1]) < .02); C[back] = V(.05, .55, .72)
        if k in ('wl', 'wr'): C = np.tile(V(.006, .16, .30), (len(v), 1)); C[(v[:, 0] > -.02) & (v[:, 2] > .02)] = V(.02, .30, .46)
        if k == 'tail': C = np.tile(V(.006, .14, .34), (len(v), 1))
        C = C * np.random.default_rng(len(v)).uniform(.85, 1.12, len(v))[:, None]; o.data.attributes['col'].data.foreach_set('vector', C.astype(np.float32).ravel())
        if 'irid' in o.data.attributes: o.data.attributes['irid'].data.foreach_set('value', np.full(len(v), .25, np.float32))
    for o in b.obs['body']:
        if o.name.startswith(('beak', 'cere')): o.hide_render = True
        if o.name.startswith(('leg', 'toe')): o.data.materials[0] = M['kfoot']
    pl = lambda p: H0 + np.asarray(p) @ Rh.T
    for nm, pts, rr in (('kb1', [(.010, 0, .004), (.045, 0, .002), (.085, 0, -.003)], (.0085, .0005)), ('kb2', [(.010, 0, -.004), (.045, 0, -.004), (.082, 0, -.004)], (.0070, .0005))):
        o = poly(nm, *tube(pl(sdf.catmull(pts, 18)), np.linspace(*rr, 18), 12), 'kbill'); o.parent = b.root; b.obs['body'].append(o)
    return b
def shrimpmat():
    m, n = look.new('shrimp'); v = n.attr('rest', True); c = n.mix(n.ramp(n.noise(v, 30, 4), .3, .7), (.95, .22, .03), (.70, .07, .02)); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .28, 'Specular IOR Level': .5, 'Subsurface Weight': .6, 'Subsurface Radius': (1, .35, .15), 'Subsurface Scale': .02, 'Transmission Weight': .45, 'Coat Weight': .4}); n.link(c, b.inputs['Base Color']); out(n, b.outputs[0], False); return m
class Shrimp:
    """brine shrimp (artemia) at 10x: long segmented body, eleven pairs of leaf legs beating in a wave, eyes on stalks, forked tail"""
    def __init__(s, c, d, seed, sc=1.0):
        s.c, s.d, s.g, s.sc = np.asarray(c, float), nrm(np.asarray(d, float)), np.random.default_rng(seed), sc; s.ph = s.g.uniform(0, 6); s.o = []
    def frame(s, t):
        for o in s.o: D.objects.remove(o)
        s.o = []; sc = s.sc; x = s.d; up = nrm(np.cross(np.cross(x, (0, 0, 1)), x)) if abs(x[2]) < .95 else V(0, 1, 0); y = np.cross(up, x); c = s.c + x * .010 * t * sc + up * .002 * math.sin(t * 2 + s.ph) * sc
        u = np.linspace(0, 1, 40); w = .004 * np.sin(u * 4 - t * 5 + s.ph) * u * sc; P = c[None] - x[None] * (u[:, None] * .11 * sc) + y[None] * w[:, None]; r = np.interp(u, [0, .05, .35, .55, .9, 1], [.0045, .0065, .0062, .0038, .0024, .0012]) * sc * (1 + .10 * (np.sin(u * 70) > .3)); s.o.append(poly('sh', *tube(P, r, 12), 'shrimp'))
        for i in range(11):
            q = P[3 + i * 2]; a = math.sin(t * 14 - i * .55 + s.ph) * .9
            for sy in (1, -1): dd = nrm(y * sy * math.cos(a) * 1.0 - up * .6 + x * math.sin(a) * .6); n_ = nrm(np.cross(dd, x)); L = .022 * sc; q = q + dd * .004 * sc; v = [q + x * .0025 * sc, q + dd * L * .6 + x * .0045 * sc, q + dd * L, q + dd * L * .5 - x * .0045 * sc, q - x * .0025 * sc]; s.o.append(poly('lg', v, [(0, 1, 2, 3, 4)], 'shrimp'))
        for sy in (1, -1): e = P[0] + x * .004 * sc + y * sy * .006 * sc; s.o.append(poly('st', *tube([P[1], e], .0012 * sc, 6), 'shrimp')); ev, ef = sphere(10, 6); s.o.append(poly('se', ev * .0032 * sc + e, ef, 'pupil'))
        for sy in (1, -1): s.o.append(poly('tl', *tube([P[-1], P[-1] - x * .012 * sc + y * sy * .006 * sc], .0010 * sc, 6), 'shrimp'))
def feather(L=.30, wd=.075, nb=70, seed=3, curve=.06):
    """one big contour feather: shaft and barbs, every vertex knows where it is along the feather (fu 0 base -> 1 tip)"""
    g = np.random.default_rng(seed); u = np.linspace(0, 1, 50); S_ = np.stack([u * L, np.zeros_like(u), -curve * L * u ** 2], -1); vv, ff = tube(S_, np.interp(u, [0, 1], [.0032, .0007]), 10); B = [(vv, ff)]; fu = [np.repeat(u, 10).tolist() + [0, 1]]
    for j in range(nb):
        t = .10 + .88 * j / nb
        for sy in (1, -1):
            w_ = wd * math.sin(math.pi * min(1, t * 1.15)) ** .7 * (1 - .3 * t) * g.uniform(.92, 1.06); k = 9; q = np.linspace(0, 1, k); base = V(t * L, 0, -curve * L * t ** 2); P = base + np.stack([q * w_ * .55 + q ** 2 * w_ * .10, sy * q * w_, -.004 * q ** 2], -1); B.append(tube(P, np.linspace(.0009, .0003, k), 4, False)); fu.append(np.repeat(t + .55 * q * w_ / L, 4).tolist())
    v, f = merge(B); return v, f, np.concatenate([np.asarray(a, float) for a in fu])
def feathermat2(name, c0, c1, front=True, haze=False, blue=None):
    """a single feather whose colour front travels from the base (fu) to the tip as the value 'fr' grows"""
    m, n = look.new(name); fr = _pkval(n, 'fr', 0.0); u = n.attr('fu'); k = n.ramp(n.m('SUBTRACT', fr, u), -.04, .06); c = n.mix(k, c0, c1); bl = _pkval(n, 'bl', 0.0)
    if blue: c = n.mix(bl, c, blue)
    b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .55, 'Sheen Weight': 0 if blue else .5, 'Subsurface Weight': .2, 'Subsurface Scale': .002}); n.link(c, b.inputs['Base Color'])
    if blue: e = n.m('MULTIPLY', bl, .7); b.inputs['Emission Color'].default_value = (*blue, 1); n.link(e, b.inputs['Emission Strength'])
    t = n('ShaderNodeBsdfTranslucent'); n.link(c, t.inputs[0]); y = n('ShaderNodeMixShader', i={0: .05 if blue else .3}); n.link(b.outputs[0], y.inputs[1]); n.link(t.outputs[0], y.inputs[2]); out(n, y.outputs[0], haze); return m
def fval(mat, name, x): M[mat].node_tree.nodes[name].outputs[0].default_value = x
