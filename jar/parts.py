# the sweating jar and everything around it: unglazed clay with wet patches and salt, living drops, eggplants that rot, crate, stand, awning, fly.  metres
import os, sys
R1 = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R1 + '/pigeon']
from kit import *; import kit, look, world as W_
from world import rock, tuft, log
def catm(P, n):
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); u = np.linspace(0, len(P) - 1 - 1e-6, n); i = u.astype(int); t = (u - i)[:, None]; a, b, c, d = (Q[i + k] for k in range(4)); return .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
def setco(o, v): o.data.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()); o.data.update(); o.update_tag()
def settag(o, k, a): o.data.attributes[k].data.foreach_set('value', np.asarray(a, np.float32).ravel()); o.data.update(); o.update_tag()
def cells(p, sc, seed=3):
    """distance to scattered points (numpy worley, for pits and grit)"""
    from scipy.spatial import cKDTree; g = np.random.default_rng(seed); q = p * sc; lo, hi = q.min(0) - 1, q.max(0) + 1; n = int(np.prod(np.maximum(1, hi - lo))); n = min(n, 900000); t = cKDTree(g.uniform(lo, hi, (n, 3))); return t.query(q, k=1)
# ---------- clay ----------
def claymat(name='clay', wetk=1.0, haze=True, base=((.50, .200, .085), (.66, .33, .16), (.30, .105, .045)), grit=1.0, scale=1.0):
    """unglazed fired clay: three oranges, sand grit, smoke stains, dark damp patches that shine a little, white salt at their edge"""
    m, n = look.new(name); v = n.attr('rest', True); s = scale; a = n.noise(v, 9 / s, 6, .62, .5); c = n.mix(n.ramp(a, .34, .66), base[0], base[1]); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, 3.1 / s, 5, .65, .8), .54, .74), .7), c, base[2])
    st = n('ShaderNodeMapping', i={'Scale': (7 / s, 7 / s, 160 / s)}); n.link(v, st.inputs[0]); rg = n.noise(st.outputs[0], 1.0, 4, .6); c = n.mix(n.m('MULTIPLY', n.ramp(rg, .52, .72), .35), c, base[2])          # wiping marks of the potter's hand
    dv = n('ShaderNodeTexNoise', i={'Scale': 1100 / s, 'Detail': 2}); n.link(v, dv.inputs['Vector']); ds = n('ShaderNodeVectorMath', operation='SCALE', i={'Scale': .0011 * s}); n.link(dv.outputs['Color'], ds.inputs[0]); va = n('ShaderNodeVectorMath', operation='ADD'); n.link(v, va.inputs[0]); n.link(ds.outputs[0], va.inputs[1]); gr = n('ShaderNodeTexVoronoi', feature='F1', i={'Scale': 620 / s}); n.link(va.outputs[0], gr.inputs['Vector']); cl = n('ShaderNodeSeparateColor'); n.link(gr.outputs['Color'], cl.inputs[0]); rr = n.m('MULTIPLY', n.m('POWER', cl.outputs[2], 2.2), .46); sp = n.ramp(n.m('SUBTRACT', gr.outputs['Distance'], rr), .03, -.06); c = n.mix(n.m('MULTIPLY', n.m('MULTIPLY', sp, n.ramp(cl.outputs[0], .62, .70)), .75 * grit), c, (.80, .62, .42)); c = n.mix(n.m('MULTIPLY', n.m('MULTIPLY', sp, n.ramp(cl.outputs[1], .70, .78)), .8 * grit), c, (.10, .045, .025))
    fine = n.noise(v, 900 / s, 3, .6); c = n.mix(1.0, c, n.mix(n.ramp(fine, .3, .7), (.80, .78, .76), (1.14, 1.12, 1.10)), blend='MULTIPLY')
    w = n.m('ADD', n.attr('wet'), n.m('MULTIPLY', n.m('SUBTRACT', n.noise(v, 38 / s, 5, .65), .5), .55)); wt = n.m('MULTIPLY', n.ramp(w, .34, .62), wetk); sl = n.m('MULTIPLY', n.attr('salt'), n.ramp(n.noise(v, 75 / s, 6, .72, .4), .44, .60)); sl = n.m('MULTIPLY', sl, n.m('SUBTRACT', 1.0, wt))
    dk = n.mix(1.0, c, (.40, .33, .30), blend='MULTIPLY'); c = n.mix(wt, c, dk); c = n.mix(n.m('MULTIPLY', sl, .85), c, (.78, .70, .60)); c = n.mix(n.m('MULTIPLY', n.attr('cav'), .55), c, (.12, .050, .026))
    b = n('ShaderNodeBsdfPrincipled', i={'Specular IOR Level': .32}); n.link(c, b.inputs['Base Color']); n.link(n.mix(wt, n.ramp(a, .3, .7, .80, .97), n.ramp(fine, .3, .7, .34, .58), 'FLOAT'), b.inputs['Roughness'])
    h = n.m('ADD', n.m('ADD', n.m('MULTIPLY', n.noise(v, 260 / s, 5, .68), .55), n.m('MULTIPLY', sp, .10 * grit)), n.m('ADD', n.m('MULTIPLY', fine, .16), n.m('MULTIPLY', rg, .5))); q = n('ShaderNodeBump', i={'Distance': .0011 * s}); n.link(n.mix(wt, .95, .50, 'FLOAT'), q.inputs['Strength']); n.link(h, q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); out(n, b.outputs[0], haze); return m
BIG = [(.0, .0), (.085, .0), (.118, .012), (.172, .085), (.222, .180), (.236, .265), (.212, .355), (.160, .428), (.110, .470), (.092, .505), (.094, .535), (.118, .556), (.133, .564), (.134, .580), (.120, .588), (.104, .580), (.086, .545), (.080, .505), (.096, .468), (.146, .420), (.196, .350), (.215, .265), (.200, .185), (.150, .095), (.09, .03), (.0, .022)]
class Jar:
    """thrown jar as one closed skin (outside, lip, inside). P(theta, z) gives the real surface so drops sit on it"""
    def __init__(s, prof=BIG, k=1.0, seed=3, nt=900, nz=820, mat='clay', wet=1.0, salt=1.0, band=True, mouth=.588, chips=5, focus=None):
        g = np.random.default_rng(seed); s.k = k; q = catm(prof, 4000); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; it = int(np.argmax(q[:, 1])); u = np.r_[np.linspace(0, L[it], int(nz * .72)), np.linspace(L[it], L[-1], nz - int(nz * .72) + 1)[1:]]; r = np.interp(u, L, q[:, 0]); z = np.interp(u, L, q[:, 1]); s.nz, s.nt = len(u), nt; s.io = int(nz * .72); a = np.linspace(0, 2 * np.pi, nt, endpoint=False)
        if focus: th0, w, z0, hw = focus; b_ = np.linspace(-np.pi, np.pi, 6000); d_ = 1 + 7 * np.exp(-(b_ / w) ** 4); c_ = np.cumsum(d_); a = th0 + np.interp((np.arange(nt) + .5) / nt, c_ / c_[-1], b_); a = np.sort(a % (2 * np.pi)); uz = u[:s.io]; k_ = 1 + 6 * np.exp(-((np.interp(uz, L, q[:, 1]) - z0) / hw) ** 4); c_ = np.cumsum(k_); u[:s.io] = np.interp(np.linspace(0, 1, s.io), (c_ - c_[0]) / (c_[-1] - c_[0]), uz); r = np.interp(u, L, q[:, 0]); z = np.interp(u, L, q[:, 1])          # finer skin where the camera goes close          # rows below io are the outside
        dr, dz = np.gradient(r, u), np.gradient(z, u); s.a = a; A, Zz = np.meshgrid(a, z); R_ = np.repeat(r[:, None], nt, 1); N = np.stack([np.cos(A) * dz[:, None], np.sin(A) * dz[:, None], np.repeat(-dr[:, None], nt, 1)], -1); p = np.stack([R_ * np.cos(A), R_ * np.sin(A), Zz], -1); f3 = lambda sc, o=4, off=0.: fb3(p.reshape(-1, 3) * sc + seed * 7.1 + off, o).reshape(p.shape[:2]); out_ = (np.arange(s.nz) < s.io)[:, None]
        body = ss(R_, .03, .08); lo = f3(5, 3) * .0042 + f3(17, 3, 5.) * .0013; ph = Zz * 2 * np.pi / .0125 + 1.6 * f3(4, 2, 9.) + A * 1.0; rings = (.5 + .5 * np.sin(ph)) ** 2 * .0009 * (.35 + .65 * ss(f3(6, 2, 3.), -.3, .3)); d = lo + rings + f3(70, 4, 2.) * .00050
        pit, _ = cells(p.reshape(-1, 3), 62, seed); pit = pit.reshape(p.shape[:2]); hole = ss(pit, .20, .06) * ss(f3(9, 2, 11.), -.05, .3); d = d - .0013 * hole; cav = hole * .9
        if band and prof is BIG:          # two combed wavy lines and a row of fingernail marks round the shoulder
            for z0, am, fr in ((.392, .0060, 11), (.408, .0060, 11)): l = np.abs(Zz - z0 - am * np.sin(A * fr + .3 * np.sin(A * 3)) - .0015 * f3(8, 2, z0)); g_ = ss(l, .0026, .0008) * out_; d = d - .0021 * g_; cav = np.maximum(cav, g_ * .8); d = d + .0007 * ss(np.abs(l - .0034), .0014, 0) * out_
            for z0 in (.440,): c_ = (A * 26 / (2 * np.pi)) % 1; m_ = ss(np.hypot((c_ - .5) * .022 / .5 * .7, (Zz - z0) * 1.0 - (c_ - .5) * .006), .0062, .0030) * out_; d = d - .0024 * m_; cav = np.maximum(cav, .6 * m_)
        top = p[..., 2].max()
        for i in range(chips): th = g.uniform(0, 6.28); w = g.uniform(.05, .13); e = ss(np.abs((A - th + np.pi) % (2 * np.pi) - np.pi) + .02 * f3(60, 2, i), w, w * .5) * ss(Zz, top - g.uniform(.006, .014), top - .001) * ss(R_, r[s.io] - .02, r[s.io]); d = d - .0045 * e * (1 + .5 * f3(120, 3, 4.))
        v = p + N * (d * body)[..., None]
        s.v = v.reshape(-1, 3) * k; F_ = np.arange(s.nz * nt).reshape(s.nz, nt); f = np.stack([F_[:-1], np.roll(F_, -1, 1)[:-1], np.roll(F_, -1, 1)[1:], F_[1:]], -1).reshape(-1, 4); s.V = v * k; s.A = A; s.Z = Zz * k
        pt = f3(4.2, 4, 21.); low = ss(Zz / top, .82, .30); w = np.clip(.62 * ss(pt + .55 * low, -.10, .62) + .55 * low * ss(Zz / top, .0, .10) - .35 * ss(Zz / top, .80, .95), 0, 1) * wet * out_ + (~out_) * .9 * wet; edge = ss(w, .12, .30) * ss(w, .62, .34); s.wet0 = w; s.salt = np.clip(edge * 1.1 + .8 * ss(Zz / top, .16, .03), 0, 1) * salt * out_
        s.o = poly('jar', s.v, f, mat, tags=dict(wet=w, salt=s.salt, cav=np.clip(cav, 0, 1)), rest=p.reshape(-1, 3) * k); s.wet = w.copy()
    def at(s, th, z):
        """point and normal of the outside skin; arrays allowed; local to the jar"""
        th, z = np.atleast_1d(np.asarray(th, float)) % (2 * np.pi), np.atleast_1d(np.asarray(z, float)); zz = s.Z[:s.io, 0]; i = np.interp(z, zz, np.arange(s.io)); j = np.interp(th, np.r_[s.a, s.a[0] + 2 * np.pi], np.arange(s.nt + 1.)) if len(th) else th
        j = np.where(th < s.a[0], np.interp(th + 2 * np.pi, np.r_[s.a, s.a[0] + 2 * np.pi], np.arange(s.nt + 1.)), j)
        def q(i, j): i = np.clip(i, 0, s.io - 1.001); a, b = i.astype(int), np.floor(j).astype(int); u, w = (i - a)[:, None], (j - b)[:, None]; b0, b1 = b % s.nt, (b + 1) % s.nt; return (s.V[a, b0] * (1 - w) + s.V[a, b1] * w) * (1 - u) + (s.V[a + 1, b0] * (1 - w) + s.V[a + 1, b1] * w) * u
        p = q(i, j); du = q(i + 3, j) - q(i - 3, j); dv = q(i, j + 3) - q(i, j - 3); n = np.cross(dv, du); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; return p, n
# ---------- water ----------
def watermat(name='water', col=(.97, .99, 1.0), rough=.0, L=(.45, -.55, .70), glow=((1.0, .50, .20), .62), deep=(.42, .33, .30)):
    """a bead in hard sun: dark on the side of the light, a bright crescent where the light is gathered on the far side, a sharp glint, a real shadow with a light spot in it"""
    m, n = look.new(name); l = Vector(L).normalized(); ge = n('ShaderNodeNewGeometry'); dt = n('ShaderNodeVectorMath', operation='DOT_PRODUCT', i={1: tuple(l)}); n.link(ge.outputs['Normal'], dt.inputs[0]); d = dt.outputs['Value']; c = n.mix(n.ramp(d, .85, -.10), tuple(x * y for x, y in zip(col, deep)), col)
    b = n('ShaderNodeBsdfPrincipled', i={'Roughness': rough, 'IOR': 1.40, 'Transmission Weight': 1.0, 'Specular IOR Level': .8, 'Emission Color': (*glow[0], 1)}); n.link(c, b.inputs['Base Color']); fc = n('ShaderNodeLayerWeight', i={'Blend': .5}); n.link(n.m('MULTIPLY', n.m('MULTIPLY', n.m('POWER', n.ramp(d, .55, -.55), 1.5), n.ramp(fc.outputs['Facing'], .85, .35)), glow[1]), b.inputs['Emission Strength'])
    lp = n('ShaderNodeLightPath'); t = n('ShaderNodeBsdfTransparent'); n.link(n.mix(n.ramp(fc.outputs['Facing'], .30, .75), (1, .98, .95), (.14, .10, .08)), t.inputs[0]); gs = n('ShaderNodeBsdfAnisotropic', i={'Color': (.16, .155, .15, 1), 'Roughness': .16}); ad = n('ShaderNodeAddShader'); n.link(b.outputs[0], ad.inputs[0]); n.link(gs.outputs[0], ad.inputs[1]); q = n('ShaderNodeMixShader'); n.link(lp.outputs['Is Shadow Ray'], q.inputs[0]); n.link(ad.outputs[0], q.inputs[1]); n.link(t.outputs[0], q.inputs[2]); out(n, q.outputs[0], False); return m
def _dome(k=18, m=9):
    a = np.linspace(0, 2 * np.pi, k, endpoint=False); t = np.linspace(0, 1, m) ** .8 * np.pi / 2; v = np.stack([np.sin(t)[:, None] * np.cos(a), np.sin(t)[:, None] * np.sin(a), np.repeat(np.cos(t)[:, None], k, 1)], -1); v[0] = (0, 0, 1); i = np.arange(m * k).reshape(m, k); f = np.stack([i[:-1], i[1:], np.roll(i, -1, 1)[1:], np.roll(i, -1, 1)[:-1]], -1).reshape(-1, 4); return v.reshape(-1, 3), f
DOME = {}
def domes(P, N, r, tall=.62, sag=.35, stretch=1.0, k=18, m=9, down=(0, 0, -1), seed=1):
    """many beads at once: flat contact, belly hanging a little toward the ground, wobbly outline"""
    P, N = np.asarray(P, float), np.asarray(N, float); n = len(P); r = np.broadcast_to(np.asarray(r, float), (n,)); st = np.broadcast_to(np.asarray(stretch, float), (n,)); tall = np.broadcast_to(np.asarray(tall, float), (n,)); v, f = DOME.setdefault((k, m), _dome(k, m)); d = np.asarray(down, float); y = d - N * (N @ d)[:, None]; l = np.linalg.norm(y, axis=1); y = np.where(l[:, None] > .05, y / np.maximum(l, 1e-6)[:, None], np.cross(N, (1, 0, 0))); x = np.cross(y, N); g = np.random.default_rng(seed); ph = g.uniform(0, 6.28, (n, 2))
    a = np.arctan2(v[:, 1], v[:, 0]); wob = 1 + .07 * np.sin(2 * a[None] + ph[:, :1]) + .05 * np.sin(3 * a[None] + ph[:, 1:]); X = v[None, :, 0] * wob; Y = v[None, :, 1] * wob; Z = np.repeat(v[None, :, 2], n, 0); Yy = np.where(Y > 0, Y, Y * st[:, None]) + sag * Z * .55; Z = Z * tall[:, None] * (1 + sag * .5 * Y) - .10
    w = P[:, None] + r[:, None, None] * (X[..., None] * x[:, None] + Yy[..., None] * y[:, None] + Z[..., None] * N[:, None]); F_ = (f[None] + (np.arange(n) * len(v))[:, None, None]).reshape(-1, 4); return w.reshape(-1, 3), F_
class Sweat:
    """drops of one jar. every drop has a life: swells out of a pore, waits, lets go and runs, leaving a damp trail"""
    def __init__(s, jar, n=900, seed=4, run=40, r=(.0010, .0036), th=None, z=None, t0=(-6, 3), loc=(0, 0, 0), rot=0, mat='water', ring=2.5, keep=None, k=18, runr=(.0024, .0036), runs=None):
        g = np.random.default_rng(seed); s.j = jar; s.loc = np.asarray(loc, float); s.rot = rot; s.mat = mat; s.k = k; top = jar.Z.max(); th = th or (0, 2 * np.pi); z = z or (.03 * jar.k, .43 * jar.k); T_, Z_ = g.uniform(*th, n * 6), g.uniform(*z, n * 6); i = np.interp(Z_, jar.Z[:jar.io, 0], np.arange(jar.io)).astype(int); w = jar.wet0[i, np.searchsorted(jar.a, T_ % (2 * np.pi)) % jar.nt]; ok = np.nonzero(g.uniform(0, 1, len(w)) < .10 + 1.1 * w)[0][:n]; s.th, s.z = T_[ok], Z_[ok]; n = len(ok); u = g.uniform(0, 1, n) ** 2.6; s.r = r[0] + (r[1] - r[0]) * u; s.t0 = g.uniform(*t0, n); s.sp = g.uniform(.5, 1.6, n); s.o = None; s.g = g
        # drops too close are one drop
        from scipy.spatial import cKDTree; p, _ = jar.at(s.th, s.z); tr = cKDTree(p); dead = set(); od = np.argsort(-s.r)
        for a in od:
            if a in dead: continue
            for b in tr.query_ball_point(p[a], s.r[a] * 1.9):
                if b != a: dead.add(b)
        q = np.array([i for i in range(n) if i not in dead]); s.th, s.z, s.r, s.t0, s.sp = (x[q] for x in (s.th, s.z, s.r, s.t0, s.sp)); s.P, s.N = jar.at(s.th, s.z); W0 = jar.wet0.ravel(); s.tr = cKDTree(jar.V[:jar.io].reshape(-1, 3))
        for p_, c in zip(s.P, s.r): i = np.array(s.tr.query_ball_point(p_ + V(0, 0, -c * .3), c * 2.6), int); W0[i] = np.maximum(W0[i], .85 * ss(np.linalg.norm(jar.v[i] - p_ - V(0, 0, -c * .3), axis=1), c * ring, c * 1.0))
        settag(jar.o, 'wet', W0)
        if runs is None: runs = [(g.uniform(*th), g.uniform(z[0] + .35 * (z[1] - z[0]), z[1]), g.uniform(-1.5, 3.0), g.uniform(.05, .13) * jar.k, g.uniform(*runr)) for _ in range(run)]
        s.runs = [(a, b, c, d, e, g.uniform(0, 9)) for a, b, c, d, e in runs]
    def path(s, th0, z0, sd, dz):
        """a run wanders: it follows the relief sideways"""
        return th0 + (.012 * np.sin(dz * 90 + sd) + .020 * np.sin(dz * 37 + 2 * sd)) * np.minimum(1, dz * 60), z0 - dz
    def frame(s, t):
        if s.o: D.objects.remove(s.o); s.o = None
        j = s.j; grow = np.clip((t - s.t0) / (1.1 / s.sp), 0, 1); grow = 1 - (1 - grow) ** 2.2; r = s.r * grow; L = []; gone = np.zeros(len(r), bool); wet = j.wet0.copy(); zz = j.Z[:j.io, 0]
        for a, z0, t0, sp, r1, sd in s.runs:
            u = t - t0
            if u <= 0: continue
            wait = .28; rr = r1 * (1 - math.exp(-u / .10)); q = max(0, u - wait); dz = sp * (q - .10 * (1 - math.exp(-q / .10))) + .010 * math.sin(q * 7 + sd) * min(1, q); dz = min(max(0, dz), z0 - .012); n_ = max(2, int(dz / .0011)); w = np.linspace(0, dz, n_); th, z = s.path(a, z0, sd, w); p, nn = j.at(th, z); L.append(domes(p[-1:], nn[-1:], [rr], tall=.80, sag=.7, stretch=1 + min(1.3, q * 6), k=28, m=14, seed=int(sd * 99)))
            if dz > .002:          # beads left behind, and the thin film
                b = np.arange(3, n_ - 3, 5); b = b[(np.sin(b * 12.9898 + sd * 78.2) * 43758.5453) % 1 > .55]; L.append(domes(p[b], nn[b], rr * (.12 + .28 * ((np.sin(b * 7.1 + sd) * 991.7) % 1)), tall=.5, k=12, m=6, seed=7)) if len(b) else None
                age = np.clip(1 - (dz - w) / .30, .25, 1); q_ = p[::2]; W_1 = wet.ravel()
                for p_, g_, ii in zip(q_, age[::2], s.tr.query_ball_point(q_, rr * 1.35)): i = np.array(ii, int); W_1[i] = np.maximum(W_1[i], g_ * ss(np.linalg.norm(j.v[i] / 1.0 - p_, axis=1), rr * 1.35, rr * .75))
                d = np.linalg.norm(s.P[:, None] - p[None, ::3], axis=2).min(1); gone |= d < rr * 1.25          # the run swallows what it meets
        k = (r > .00025) & ~gone; L.append(domes(s.P[k], s.N[k], r[k], tall=.72, sag=.45, k=s.k, m=s.k // 2, seed=3)); v, f = merge(L); ca, sa = math.cos(s.rot), math.sin(s.rot); v = v @ np.array([[ca, sa, 0], [-sa, ca, 0], [0, 0, 1]]) + s.loc; s.o = poly('sweat', v, f, s.mat); s.o.visible_shadow = True
        if s.runs: settag(j.o, 'wet', wet)
        return s.o
# ---------- eggplant ----------
def eggmats(haze=False):
    m, n = look.new('eggskin'); v = n.attr('rest', True); rt = n.attr('rot'); st = n('ShaderNodeMapping', i={'Scale': (26, 26, 3.2)}); n.link(v, st.inputs[0]); a = n.noise(st.outputs[0], 1.0, 4, .6); c = n.mix(n.ramp(a, .3, .7), (.0125, .0045, .0170), (.050, .0100, .056)); nk = n.attr('nk'); c = n.mix(n.m('MULTIPLY', nk, .75), c, (.22, .10, .17)); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, 60, 4, .7), .62, .70), .35), c, (.20, .12, .09))
    sp = n.noise(v, 21, 5, .68, .7); bl = n.ramp(n.m('ADD', sp, n.m('MULTIPLY', rt, .30)), .66, .84); br = n.mix(n.ramp(n.noise(v, 55, 4, .65), .35, .65), (.085, .034, .013), (.21, .105, .045)); c = n.mix(n.m('MULTIPLY', bl, n.ramp(rt, .05, .5)), c, br); mo = n.m('MULTIPLY', n.ramp(n.m('ADD', n.noise(v, 14, 3, .5), n.m('MULTIPLY', rt, .12)), .71, .78), n.ramp(rt, .6, .95)); fz = n.noise(v, 420, 4, .7); c = n.mix(n.m('MULTIPLY', mo, n.ramp(fz, .30, .62, .45, 1.0)), c, n.mix(n.ramp(n.noise(v, 40, 3), .45, .6), (.62, .62, .54), (.16, .21, .12)))
    b = n('ShaderNodeBsdfPrincipled', i={'Specular IOR Level': .42}); n.link(c, b.inputs['Base Color']); r0 = n.ramp(n.noise(v, 34, 4, .65), .3, .7, .27, .44); n.link(n.mix(n.m('MAXIMUM', n.m('MULTIPLY', bl, .8), mo), r0, .88, 'FLOAT'), b.inputs['Roughness']); q = n('ShaderNodeBump', i={'Strength': .5, 'Distance': .0010}); n.link(n.m('ADD', n.m('MULTIPLY', n.noise(v, 170, 4, .6), .5), n.m('ADD', n.m('MULTIPLY', n.m('MULTIPLY', a, rt), 1.4), n.m('MULTIPLY', n.m('MULTIPLY', fz, mo), 2.2))), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); out(n, b.outputs[0], haze)
    m, n = look.new('calyx'); v = n.attr('rest', True); rt = n.attr('rot'); c = n.mix(n.ramp(n.noise(v, 45, 5, .65), .32, .68), (.060, .115, .022), (.155, .215, .060)); c = n.mix(n.ramp(n.noise(v, 130, 3, .6), .55, .7, 0, .5), c, (.26, .20, .10)); c = n.mix(n.m('MULTIPLY', rt, .9), c, (.105, .062, .028)); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .8, 'Specular IOR Level': .25}); n.link(c, b.inputs['Base Color']); q = n('ShaderNodeBump', i={'Strength': .8, 'Distance': .0012}); n.link(n.noise(v, 210, 5, .7), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); out(n, b.outputs[0], haze)
class Egg:
    """one eggplant along +Z (stem up), bent; set(rot) shrivels the same skin"""
    def __init__(s, seed=1, L=.185, R=.043, nt=120, nz=150, bend=.02, haze=False):
        if 'eggskin' not in M: eggmats(haze)
        g = np.random.default_rng(seed); s.sd = seed; s.L, s.R = L, R; q = catm([(0, 0), (.42, .004), (.80, .06), (1.0, .25), (.96, .45), (.74, .68), (.52, .86), (.44, .97), (.40, 1.0)], 800); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q * (R, L), axis=0), axis=1))]; u = np.linspace(0, l[-1], nz); s.r = np.interp(u, l, q[:, 0]) * R; s.z = np.interp(u, l, q[:, 1]) * L; s.a = np.linspace(0, 2 * np.pi, nt, endpoint=False); A, Z = np.meshgrid(s.a, s.z); s.A, s.Z = A, Z; s.Rr = np.repeat(s.r[:, None], nt, 1); s.p0 = np.stack([s.Rr * np.cos(A), s.Rr * np.sin(A), Z], -1); s.bend, s.bd = bend, g.uniform(0, 6.28); f3 = lambda p, o=3: fb3(p.reshape(-1, 3) + seed * 5.3, o).reshape(A.shape)
        s.lump = f3(s.p0 * 14) * .0022 + .0012 * np.cos(3 * A + seed); w = np.stack([np.cos(A) * 2.2, np.sin(A) * 2.2, Z * 9], -1); s.fold = 1 - np.abs(f3(w * 1.6 + .5 * f3(s.p0 * 40)[..., None], 3)) * 2.3; s.fine = 1 - np.abs(f3(np.stack([np.cos(A) * 7, np.sin(A) * 7, Z * 45], -1), 3)) * 2.2; s.sink = ss(f3(s.p0 * 22 + 9, 2), .05, .5); s.lump2 = f3(s.p0 * 8 + 4, 2)
        i = np.arange(nz * nt).reshape(nz, nt); f = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4); s.sk = poly('egg', s.p0.reshape(-1, 3), f, 'eggskin', tags=dict(rot=np.zeros(nz * nt), nk=ss(Z / L, .93, 1.0)))
        # calyx: five pointed leaves hugging the neck, and a ridged stalk
        CV, CF, b = [], [], 0; s.cn = []; na, nl = 13, 22
        for k in range(5):
            th = k * 2 * np.pi / 5 + g.normal() * .10; ln = L * g.uniform(.20, .30); uu, ww = np.meshgrid(np.linspace(0, 1, nl), np.linspace(-1, 1, na), indexing='ij'); s.cn.append((th, ln, uu, ww, g.uniform(.05, .35), g.uniform(-1, 1)))
            for side in (0, 1): CF.append(grid(na, nl)[:, ::(-1 if side else 1)] + b); b += na * nl
        s.st = tube(np.array([(0, 0, L * .985), (0.001, 0, L * 1.03), (.004, .002, L * 1.10), (.012, .004, L * 1.17), (.020, .003, L * 1.20)]), np.array([.0085, .0062, .0054, .0060, .0078])[:, None] * (1 + .10 * np.cos(5 * np.linspace(0, 2 * np.pi, 20, endpoint=False)))[None], 20); CF.append(s.st[1] + b); n = b + len(s.st[0]); s.ca = poly('calyx', np.zeros((n, 3)) + g.normal(size=(n, 3)) * 1e-4, np.vstack(CF), 'calyx', tags=dict(rot=np.zeros(n))); s.ob = [s.sk, s.ca]; s.rot = None; s.set(0)
        a = s.ca.data.attributes['rest']; v = np.empty(n * 3, np.float32); s.ca.data.vertices.foreach_get('co', v); a.data.foreach_set('vector', v)
    def shape(s, A, Z, r, x):
        """radius after x of the rotting"""
        return r * (1 - .20 * x)
    def warp(s, v, x):
        b = s.bend * (1 + .9 * x); u = v[..., 2] / s.L; o = b * (u - .45) ** 2 * 2.2; q = v.copy(); q[..., 0] += o * math.cos(s.bd); q[..., 1] += o * math.sin(s.bd); q[..., 2] *= 1 - .07 * x; return q
    def set(s, x):
        if x == s.rot: return
        s.rot = x; k = ss(s.Rr, .002, .022); d = s.lump * k + x * k * (-.0058 * np.clip(s.fold, 0, 1) ** 2 - .0020 * np.clip(s.fine, 0, 1) - .0085 * s.sink + .003 * s.lump2); R_ = s.Rr * (1 - .13 * x) + d; v = np.stack([R_ * np.cos(s.A), R_ * np.sin(s.A), s.Z], -1); setco(s.sk, s.warp(v, x).reshape(-1, 3)); settag(s.sk, 'rot', np.full(v.shape[:2], x)); L_ = []
        for th, ln, uu, ww, curl, tw in s.cn:
            w = (.62 * np.sin(np.pi * np.clip(uu * .80 + .20, 0, 1)) ** .8 * (1 - uu ** 3)) * ww; a = th + w * 1.15 * (1 - .30 * uu); z = s.L * (1.0 - .0 * uu) - uu * ln; rr = np.interp(z.ravel(), s.z, s.r).reshape(z.shape) * (1 - .13 * x); rr = np.maximum(rr, .0080 * (1 - uu) + 0); lift = .0016 + .0020 * np.abs(ww) ** 2 * uu + (curl * .020 + x * .016) * np.clip(uu - .55, 0, 1) ** 1.6 * 2.2 + .0009 * np.cos(ww * 6) ; 
            for side in (0, 1): R_ = rr + lift - side * .0014; L_.append(np.stack([R_ * np.cos(a), R_ * np.sin(a), z + (.5 * x * .012) * uu * tw], -1).reshape(-1, 3))
        L_.append(s.st[0]); v = np.vstack(L_); setco(s.ca, s.warp(v, x)); settag(s.ca, 'rot', np.full(len(v), x))
    def put(s, loc, R=None, sc=1.0):
        m = Matrix.Translation(Vector(loc)) @ (Matrix(R.tolist()).to_4x4() if isinstance(R, np.ndarray) else (R or Matrix()).to_4x4()) @ Matrix.Scale(sc, 4)
        for o in s.ob: o.matrix_world = m
        return s
# ---------- wood, crate, stand, awning ----------
def woodmats(haze=True):
    scan('plank', 'weathered_brown_planks', .55, 'rest', tint=(1.55, 1.25, .92), sat=.75, val=1.0, bump=1.0, dist=.004, dirt=(.10, .06, .035), dk=.4, dsc=1.0, haze=haze); scan('pole', 'weathered_brown_planks', .30, 'rest', tint=(1.25, .98, .70), sat=.6, bump=1.0, dist=.004, dirt=(.05, .03, .02), dk=.5, haze=haze); plain('pole_cut', (.42, .28, .16), .9, (.26, .16, .09), 40, .5, .002, haze=haze); scan('cord', 'Fabric086', .03, 'rest', tint=(1.3, .95, .55), sat=.5, bump=1, dist=.002, haze=haze)
def slat(L, w, h, seed, rest0=0):
    """one rough sawn board along X: bowed, split ends, worn edges"""
    g = np.random.default_rng(seed); n, m = 34, 16; x = np.linspace(-L / 2, L / 2, n); a = np.linspace(0, 2 * np.pi, m, endpoint=False) + .2; c, s_ = np.cos(a), np.sin(a); k = 5.0; q = (np.abs(c) ** k + np.abs(s_) ** k) ** (-1 / k); Y = q * c * w / 2; Z = q * s_ * h / 2; X_, _ = np.meshgrid(x, a, indexing='ij'); p = np.stack([X_, np.repeat(Y[None], n, 0), np.repeat(Z[None], n, 0)], -1); d = fb3(p.reshape(-1, 3) * (9, 60, 60) + seed, 3).reshape(n, m); p[..., 1] += d * w * .035; p[..., 2] += d * h * .06 + g.normal() * .004 * (x / L * 2)[:, None] ** 2; p[..., 0] += (np.abs(X_) > L / 2 - 1e-6) * g.normal(size=m)[None] * .0022; i = np.arange(n * m).reshape(n, m); f = [np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)]; v = p.reshape(-1, 3); e = []
    for r_, fl in ((i[0], 1), (i[-1], -1)):
        for j in range(m // 2 - 1): q_ = [r_[j], r_[j + 1], r_[m - 2 - j], r_[m - 1 - j]]; e.append(q_[::fl])
    return v, np.vstack(f + [np.array(e)])
def crate(L=.46, W=.32, H_=.19, seed=2):
    g = np.random.default_rng(seed); P = []
    def add(v, f, R, c, sh): P.append((v @ np.asarray(R).T + V(*c), f, v + V(sh, sh * 1.7, 0)))
    X, Yr = np.eye(3), rot(0, 0, 90); up = rot(0, -90, 0)
    for i in range(3):
        z = .034 + i * .060
        for sy in (-1, 1): add(*slat(L + g.normal() * .004, .047, .010, seed * 50 + i * 4 + sy), rot(90 + g.normal() * 1.5, g.normal() * .8, 0), (0, sy * W / 2, z), g.uniform(0, 9))
        for sx in (-1, 1): add(*slat(W + .010, .047, .010, seed * 70 + i * 4 + sx), Yr @ rot(90, g.normal() * .8, 0), (sx * (L / 2 - .012), 0, z), g.uniform(0, 9))
    for i in range(5): add(*slat(L - .01, .054, .009, seed * 90 + i), X, (0, (i - 2) * .061, .006), g.uniform(0, 9))
    for sx in (-1, 1):
        for sy in (-1, 1): add(*slat(H_ + .012, .026, .024, seed * 30 + sx + 3 * sy), up, (sx * (L / 2 - .030), sy * (W / 2 - .018), H_ / 2), g.uniform(0, 9))
    v, f = merge([(a, b) for a, b, _ in P]); o = poly('crate', v, f, 'plank', rest=np.vstack([r for *_, r in P])); N = []; 
    for sx in (-1, 1):
        for sy in (-1, 1):
            for i in range(3): sv, sf = sphere(10, 6); N.append((sv * (.0035, .0014, .0035) + V(sx * (L / 2 - .030) + g.normal() * .002, sy * (W / 2 + .0058), .034 + i * .060 + g.normal() * .004), sf))
    if 'nail' not in M: plain('nail', (.16, .10, .075), .7, (.28, .12, .05), 300, .5, .0005, metal=.6, haze=False)
    return [o, poly('nails', *merge(N), 'nail')]
def stand(h=.46, r=.165, seed=4):
    """three-legged wooden stand with two rings of bent branch, tied with cord"""
    O = []; T_ = []
    for i in range(3): a = i * 2 * np.pi / 3 + .45; p, q = V(math.cos(a) * r * 1.42, math.sin(a) * r * 1.42, -.03), V(math.cos(a) * r * 1.02, math.sin(a) * r * 1.02, h + .085); O.append(log(p, q, .019, seed + i, 'pole', 18, .012)); T_.append((a, p, q))
    for z, rr, k in ((h * .985, r * 1.035, .016), (h * .30, r * 1.30, .012)):
        t = np.linspace(0, 2 * np.pi, 72); w = 1 + .012 * np.sin(3 * t + z * 9); v, f = tube(np.stack([rr * w * np.cos(t), rr * w * np.sin(t), z + .004 * np.sin(2 * t)], -1), k * (1 + .10 * fb(t * 2.1, t * 0 + z * 7, 3))[:, None] * np.ones((1, 12)), 12, False); O.append(poly('ring', v, f, 'pole', rest=np.stack([np.tile(np.linspace(0, .1, 12), 72), np.repeat(t * rr, 12), v[:, 2] * 0], -1)))
        for a, p, q in T_:
            u = (z - p[2]) / (q[2] - p[2]); c = p + (q - p) * u; s_ = np.linspace(0, 2 * np.pi * 4, 90); n_ = V(math.cos(a), math.sin(a), 0); w_ = V(0, 0, 1); O.append(poly('tie', *tube(c - n_ * .006 + np.stack([np.cos(s_) * .030, np.cos(s_) * 0, np.sin(s_) * .030], -1) @ np.array([n_, np.cross(w_, n_), w_]) + np.cross(w_, n_) * ((s_ / s_[-1] - .5) * .030)[:, None], .0032, 7), 'cord'))
    return O
def clothmat(name='tentcloth', stripes=((.055, .036, .026), (.32, .20, .105), (.20, .050, .028)), haze=True):
    """goat-hair weave in stripes, sun-bleached, light glows through a little"""
    m, n = look.new(name); v = n.attr('rest', True); sp = n('ShaderNodeSeparateXYZ'); n.link(v, sp.inputs[0]); w = tx(n, v, 'Fabric086_diff', .09, flat=True); wb = n('ShaderNodeRGBToBW'); n.link(w, wb.inputs[0]); q = n.m('FRACT', n.m('MULTIPLY', n.m('ADD', sp.outputs[1], n.m('MULTIPLY', n.noise(v, 7, 3), .012)), 1 / .92)); c = n.mix(n.ramp(q, .30, .315), stripes[0], stripes[1]); c = n.mix(n.m('MULTIPLY', n.ramp(q, .44, .455), n.ramp(q, .575, .56)), c, stripes[2]); c = n.mix(n.ramp(q, .70, .715), c, stripes[0]); c = n.mix(n.m('MULTIPLY', n.ramp(q, .82, .835), n.ramp(q, .885, .87)), c, stripes[1]); c = n.mix(1.0, c, n.mix(n.ramp(wb.outputs[0], .05, .5), (.45, .45, .45), (1.45, 1.42, 1.36)), blend='MULTIPLY'); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, 1.3, 5, .65, .5), .42, .72), .35), c, (.34, .24, .15))
    d = n('ShaderNodeBsdfDiffuse', i={'Roughness': .8}); t = n('ShaderNodeBsdfTranslucent'); n.link(c, d.inputs[0]); n.link(n.mix(1.0, c, (1.8, 1.2, .7), blend='MULTIPLY'), t.inputs[0]); b = n('ShaderNodeBump', i={'Strength': .9, 'Distance': .003}); n.link(tx(n, v, 'Fabric086_disp', .09, True, flat=True), b.inputs['Height']); n.link(b.outputs[0], d.inputs['Normal']); x = n('ShaderNodeMixShader', i={0: .30}); n.link(d.outputs[0], x.inputs[1]); n.link(t.outputs[0], x.inputs[2]); out(n, x.outputs[0], haze); return m
class Awning:
    """cloth roof on poles: sags between its ties, the free edge flaps in the hot wind"""
    def __init__(s, c, W=3.4, L=2.6, h=(2.25, 1.75), yaw=0, n=110, seed=3, zf=None):
        s.c = np.asarray(c, float); s.yaw = math.radians(yaw); u, w = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, n)); s.u, s.w = u, w; s.W, s.L, s.h = W, L, h; s.wr = fb(u * 2.2 + 3, w * 5, 4) * .035 + fb(u * 9, w * 14, 3) * .008; r = np.stack([u * W / 2, w * L, 0 * u], -1); s.o = poly('awning', s.co(0), grid(n, n), 'tentcloth', rest=r.reshape(-1, 3)); q = s.o.modifiers.new('s', 'SOLIDIFY'); q.thickness = .004; q.offset = 0; s.px = (-1, 0, 1); s.P = []
        for x in s.px:
            for y, hh in ((0, h[0]), (1, h[1])):
                p = s.tr(V(x * W / 2 * .985, y * L, 0)); z0 = zf(p[0], p[1]) if zf else 0; tilt_ = V(x * .05, -.05 if y == 0 else .05, 0); s.P.append(log((*(p + s.dr(tilt_ * 3))[:2], z0 - .1), (p[0], p[1], s.c[2] + hh + .09 + (.05 if x == 0 else 0)), .024, seed + x * 3 + y, 'pole', 16, .02))
                if x or y == 0: g_ = p + s.dr(V(x * 1.1, -1.35 if y == 0 else 1.2, 0)); z1 = zf(g_[0], g_[1]) if zf else 0; e = np.array([(p[0], p[1], s.c[2] + hh + .03), (g_[0], g_[1], z1 + .05)]); t = np.linspace(0, 1, 24)[:, None]; P_ = e[0] + (e[1] - e[0]) * t; P_[:, 2] -= .10 * 4 * (t * (1 - t))[:, 0]; poly('rope', *tube(P_, .0055, 8), 'cord'); log((g_[0], g_[1], z1 - .12), (g_[0] + (g_[0] - p[0]) * .06, g_[1] + (g_[1] - p[1]) * .06, z1 + .13), .013, seed + 9, 'pole', 10, .01)
        fr = np.random.default_rng(5); L_ = []          # a fringe along the front edge
        s.fx = np.sort(fr.uniform(-1, 1, 260)); s.fl = fr.uniform(.06, .13, 260); s.fr = None; s.frame(0)
    def dr(s, v): a = s.yaw; return np.stack([v[..., 0] * math.cos(a) - v[..., 1] * math.sin(a), v[..., 0] * math.sin(a) + v[..., 1] * math.cos(a), v[..., 2]], -1)
    def tr(s, v): return s.dr(v) + s.c
    def z(s, u, w, t): sag = .17 * (1 - np.abs(np.cos(np.pi * u)) ** .8) + .13 * 4 * w * (1 - w) * (.6 + .4 * np.sin(np.pi * u) ** 2); fl = .035 * np.sin(5.2 * t - 4 * w - 3 * u) * np.sin(np.pi * u) ** 2 + .018 * np.sin(8.7 * t + 7 * u - 5 * w) * np.sin(np.pi * u) ** 2 * (.3 + w); return s.h[0] * (1 - w) + s.h[1] * w - sag + fl
    def co(s, t): return s.tr(np.stack([s.u * s.W / 2 * (1 - .02 * np.sin(np.pi * s.w)), s.w * s.L, s.z(s.u, s.w, t) + s.wr], -1)).reshape(-1, 3)
    def frame(s, t):
        setco(s.o, s.co(t)); 
        if s.fr: D.objects.remove(s.fr)
        L_ = []
        for x, l in zip(s.fx, s.fl): q = np.linspace(0, 1, 5); p = np.stack([x * s.W / 2 + .014 * q * math.sin(5 * t + x * 9), -.006 - .05 * q * q * (.5 + .5 * math.sin(4.1 * t + 5 * x)), s.z(x, 0., t) + .003 - l * q], -1); L_.append(tube(s.tr(p), np.array([.0045, .0040, .0036, .0040, .0060]), 5))
        s.fr = poly('fringe', *merge(L_), 'cord')
def fly(sc=1.0):
    """house fly ~8 mm: bristly thorax, striped belly, red eyes, veined wings, six jointed legs"""
    if 'flyb' not in M: plain('flyb', (.030, .30, .16), .26, (.02, .16, .30), 260, .5, .0002, spec=.6, metal=.75, haze=False); plain('flye', (.22, .018, .010), .30, (.10, .006, .004), 2500, .5, .0001, spec=.5, haze=False); m, n = look.new('flyw'); b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (.70, .66, .58, 1), 'Roughness': .25, 'Alpha': .28}); out(n, b.outputs[0], False)
    S_, F_ = sphere(24, 14); e = lambda c, r: (S_ * r + V(*c), F_); g = np.random.default_rng(3); B = [e((0, 0, .0024), (.00115, .0016, .00115)), e((0, .0028, .0022), (.0012, .0021, .0011)), e((0, -.0021, .0024), (.0010, .0007, .0009))]; O = []
    for sx in (-1, 1):
        for i, (y, ln) in enumerate(((-.0008, -.0022), (.0002, .0), (.0010, .0026))): B.append(tube(np.array([(sx * .0008, y, .0018), (sx * .0024, y + ln * .5, .0030), (sx * .0034, y + ln * .9, .0008), (sx * .0044, y + ln * 1.15, .00005)]), [.00022, .00016, .00012, .00008], 6))
    for _ in range(90): d = g.normal(size=3); d[2] = abs(d[2]); d /= np.linalg.norm(d); c = V(0, g.choice([0, .0028]), .0024); p = c + d * (.00112, .0018, .00112); B.append(tube(np.array([p, p + d * .0007 + V(0, .0003, 0)]), [.00004, .00001], 4))
    O.append(poly('fly', *merge(B), 'flyb')); O.append(poly('flyeye', *merge([e((sx * .00072, -.00225, .0026), (.00055, .0006, .00075)) for sx in (-1, 1)]), 'flye')); W2 = []
    for sx in (-1, 1): t = np.linspace(0, 1, 12); w = .0014 * np.sin(np.pi * t ** .75) ** .7; c = np.stack([sx * (.0007 + .0017 * t), -.0002 + .0058 * t, .0036 + .0004 * t], -1); W2.append((np.stack([c + np.outer(w, (sx * .9, -.3, .05)), c - np.outer(w, (sx * .9, -.3, .05))], 1).reshape(-1, 3), np.array([[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(11)])))
    O.append(poly('flywing', *merge(W2), 'flyw')); r = link(D.objects.new('flyroot', None))
    for o in O: o.parent = r
    r.scale = (sc,) * 3; return r, O

def ball(name, col, s, rim=.18):
    """a glowing bead that still looks round: bright in the middle, deep and dark towards its edge"""
    m, n = look.new(name); lw = n('ShaderNodeLayerWeight', i={'Blend': .5}); e = n('ShaderNodeEmission'); f = lw.outputs['Facing']; n.link(n.mix(n.ramp(f, .15, .95), tuple(min(1, q * 1.05 + .05) for q in col), tuple(q * (.35 + .5 * (q == max(col))) for q in col)), e.inputs[0]); n.link(n.ramp(f, .10, .98, s * 1.15, s * rim), e.inputs[1]); d = n('ShaderNodeBsdfPrincipled', i={'Base Color': (*col, 1), 'Roughness': .45}); a = n('ShaderNodeAddShader'); n.link(e.outputs[0], a.inputs[0]); n.link(d.outputs[0], a.inputs[1]); out(n, a.outputs[0], False); return m
