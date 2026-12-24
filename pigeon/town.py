# the friend's town: every house is different (one to three floors, joined wings, tiled / flat / domed / vaulted roofs, balconies, stairs, shutters), standing in rows along the slope, with cypresses between
from kit import *
import world as W_
class Bag:
    """quads of one material, joined into one mesh; tone = the colour of each house"""
    def __init__(s): s.v, s.f, s.t, s.n = [], [], [], 0
    def q(s, P, tone=0): P = np.asarray(P, float).reshape(-1, 4, 3); k = len(P) * 4; s.v.append(P.reshape(-1, 3)); s.f.append(np.arange(k).reshape(-1, 4) + s.n); s.t.append(np.full(k, tone)); s.n += k
    def done(s, name, mat): return poly(name, np.vstack(s.v), np.vstack(s.f), mat, False, tags=dict(tone=np.concatenate(s.t))) if s.n else None
class Frame:
    def __init__(s, c, yaw): s.c, s.R = np.asarray(c, float), rot(0, 0, math.degrees(yaw))
    def __call__(s, P): return np.asarray(P, float) @ s.R.T + s.c
def cube(x0, x1, y0, y1, z0, z1, top=True):
    a, b, c, d, e, f, g, h = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1); return [(a, b, f, e), (b, c, g, f), (c, d, h, g), (d, a, e, h)] + ([(e, f, g, h)] if top else [])
def mats(glow):
    m, n = look.new('twall'); v = coord(n, 'world'); t = n.attr('tone'); c = n.mix(n.ramp(t, 0, .5), (.95, .72, .46), (1.15, 1.0, .76)); c = n.mix(n.ramp(t, .5, 1), c, (.92, .58, .38)); c = n.mix(1.0, c, hsv(n, tx(n, v, 'coast_sand_rocks_02_diff', 5.2), .5, .35, 3.0), blend='MULTIPLY'); st = n('ShaderNodeMapping', i={'Scale': (1, 1, .18)}); n.link(v, st.inputs[0]); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(st.outputs[0], .55, 5, .65), .50, .72), .42), c, (.24, .165, .11)); c = n.mix(1.0, c, n.mix(n.ramp(n.noise(v, .30, 4), .3, .7), (.75, .73, .74), (1.15, 1.1, 1.05)), blend='MULTIPLY')
    b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .92, 'Specular IOR Level': .15}); n.link(c, b.inputs['Base Color']); q = n('ShaderNodeBump', i={'Strength': .7, 'Distance': .06}); n.link(n.noise(v, 2.2, 6, .7), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal'])
    if glow: n.link(n.mix(1.0, c, (.19, .115, .085), blend='MULTIPLY'), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.0          # light of the evening sky on the shaded walls
    out(n, b.outputs[0])
    m, n = look.new('ttile'); v = coord(n, 'world'); t = n.attr('tone'); c = n.mix(t, (.62, .16, .06), (.85, .32, .13)); w = n('ShaderNodeTexWave', wave_type='BANDS', bands_direction='Z', i={'Scale': .75, 'Distortion': .6, 'Detail': 2}); n.link(v, w.inputs['Vector']); c = n.mix(1.0, c, n.mix(w.outputs['Fac'], (.55, .52, .50), (1.25, 1.2, 1.15)), blend='MULTIPLY'); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, .8, 5, .7), .52, .7), .6), c, (.13, .075, .05)); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .85, 'Specular IOR Level': .2}); n.link(c, b.inputs['Base Color']); q = n('ShaderNodeBump', i={'Strength': .8, 'Distance': .08}); n.link(w.outputs['Fac'], q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); out(n, b.outputs[0])
    plain('tdome', (.70, .60, .46), .85, sc=.4, kind='world', dirt=(.30, .22, .14)); plain('twood', (.10, .060, .035), .85, sc=1.2, kind='world'); plain('tshut', (.050, .13, .15), .8, (.035, .085, .10), .9, kind='world'); plain('tdark', (.018, .020, .028), .35, spec=.5, bump=0, kind='world'); emit('window2', (1.0, .46, .13), 3.6); emit('window3', (1.0, .34, .08), 1.7); W_.leafmat('cypress', (.022, .040, .018), (.045, .058, .024), .15)
def house(B, F, g, w, d, fl, s, kind, lit):
    """local frame: x along the slope, -y looks down to the sea; s = size of a storey"""
    tone = g.random(); h = 3.0 * s * fl * g.uniform(.94, 1.1); x0, x1, y0, y1 = -w / 2, w / 2, -d / 2, d / 2; B['w'].q(F(cube(x0, x1, y0, y1, -9 * s, h, kind != 'tile')), tone); e = .30 * s
    if kind == 'tile':          # hipped or gabled roof of red tiles, eaves over the wall
        rh = min(w, d) * g.uniform(.24, .34); hip = g.random() < .6; X0, X1, Y0, Y1 = x0 - e, x1 + e, y0 - e, y1 + e; L = w > d; a, b, c_, d_ = (X0, Y0, h), (X1, Y0, h), (X1, Y1, h), (X0, Y1, h); k = min(w, d) / 2 if hip else -.0
        r0, r1 = ((X0 + k, 0, h + rh), (X1 - k, 0, h + rh)) if L else ((0, Y0 + k, h + rh), (0, Y1 - k, h + rh))
        T_ = [(a, b, r1, r0), (c_, d_, r0, r1), (b, c_, r1, r1), (d_, a, r0, r0)] if L else [(b, c_, r1, r0), (d_, a, r0, r1), (a, b, r0, r0), (c_, d_, r1, r1)]; B['t'].q(F(T_[:2]), g.random()); (B['t'] if hip else B['w']).q(F(T_[2:]), g.random() if hip else tone); B['o'].q(F(cube(X0, X1, Y0, Y1, h - .16 * s, h, False)), 0)
        if g.random() < .5: cx = g.uniform(-.3, .3) * w; B['w'].q(F(cube(cx - .4 * s, cx + .4 * s, .1 * d, .1 * d + .8 * s, h, h + rh + 1.1 * s)), tone)
    else:
        p = .28 * s; ph = .8 * s
        for q in ((x0, x1, y0, y0 + p), (x0, x1, y1 - p, y1), (x0, x0 + p, y0, y1), (x1 - p, x1, y0, y1)): B['w'].q(F(cube(*q, h, h + ph)), tone)
        if kind == 'dome': r = min(w, d) * .40; v, f = sphere(18, 12); v = v * r; v[:, 2] = np.maximum(v[:, 2] * .92, -.1 * s); v = v + V(0, 0, h + .3 * s); B['d'].q(F(v[f].reshape(-1, 3)), 0)
        elif kind == 'vault': a = np.linspace(0, np.pi, 9); r = d * .42; P = np.stack([0 * a, -r * np.cos(a), h + .2 * s + r * .75 * np.sin(a)], -1); B['d'].q(F([(P[i] + V(x0 * .9, 0, 0), P[i] + V(x1 * .9, 0, 0), P[i + 1] + V(x1 * .9, 0, 0), P[i + 1] + V(x0 * .9, 0, 0)) for i in range(8)]), 0); [B['w'].q(F([(P[i] + V(sx, 0, 0), P[i + 1] + V(sx, 0, 0), (sx, 0, h), (sx, 0, h)) for i in range(8)]), tone) for sx in (x0 * .9, x1 * .9)]
        elif g.random() < .45: a0 = g.uniform(-.35, .1) * w; B['w'].q(F(cube(a0, a0 + .38 * w, -.05 * d, .42 * d, h, h + 2.5 * s)), tone)          # a room on the roof
        elif g.random() < .4:          # a pergola of poles
            for sx in (-.35, .0, .35): B['o'].q(F(cube(sx * w - .09 * s, sx * w + .09 * s, -.4 * d, -.4 * d + .18 * s, h, h + 2.3 * s)), 0); B['o'].q(F(cube(sx * w - .07 * s, sx * w + .07 * s, -.45 * d, .3 * d, h + 2.3 * s, h + 2.42 * s)), 0)
    # openings: rows of windows on the front and the sides, some lit, shutters, a door, a balcony
    for side in range(3):
        W = w if side == 0 else d; n = max(1, int(W / (3.0 * s))); G = (lambda x, z, o: (x, y0 - o, z)) if side == 0 else (lambda x, z, o: (x1 + o, x, z)) if side == 1 else (lambda x, z, o: (x0 - o, -x, z))
        for f in range(fl):
            for i in range(n):
                if g.random() < (.10 if side == 0 else .42): continue
                x = (i + .5) / n * W - W / 2 + g.normal() * .10 * s; ww, wh = g.uniform(.42, .58) * s, g.uniform(.62, .85) * s; z = (f + .52) * h / fl; door = side == 0 and f == 0 and i == n // 2
                if door: ww, wh, z = .62 * s, 1.15 * s, 1.15 * s
                arch = g.random() < .35; pane = lambda k, o: [(G(x - ww * k, z - wh * k, o), G(x + ww * k, z - wh * k, o), G(x + ww * k * (.7 if arch else 1), z + wh * k, o), G(x - ww * k * (.7 if arch else 1), z + wh * k, o))]
                r = g.random(); B['o' if door else 'w'].q(F(pane(1.28, .05 * s)), min(1, tone * .5 + .25)); B['o' if door and r > .3 else 'l' if r < lit * .55 else 'm' if r < lit else 'k'].q(F(pane(1.0, .10 * s)), 0)
                if not door and g.random() < .45: [B['s'].q(F([(G(x + sx * ww * 1.05, z - wh, .13 * s), G(x + sx * ww * 1.95, z - wh, .13 * s), G(x + sx * ww * 1.95, z + wh, .13 * s), G(x + sx * ww * 1.05, z + wh, .13 * s))]), 0) for sx in (-1, 1)]
                if side == 0 and f and g.random() < .30: bx = 1.35 * s; zb = z - wh * 1.25; B['w'].q(F(cube(x - bx, x + bx, y0 - 1.15 * s, y0, zb - .18 * s, zb)), tone); [B['o'].q(F(cube(x - bx, x + bx, y0 - 1.15 * s, y0 - 1.09 * s, zb + q, zb + q + .07 * s)), 0) for q in (.35 * s, .85 * s)]; [B['o'].q(F(cube(x + k * bx - .05 * s, x + k * bx + .05 * s, y0 - 1.15 * s, y0 - 1.08 * s, zb, zb + .9 * s)), 0) for k in (-.97, -.5, 0, .5, .97)]
    if g.random() < .3: [B['w'].q(F(cube(x1, x1 + 1.1 * s, y1 - (k + 1) * .55 * s, y1 - k * .55 * s, -6 * s, h / fl - k * .42 * s)), tone) for k in range(6)]          # outside stairs
    return h
def town(n=520, seed=8, sc=2.1, spread=(92, 62), glow=False):
    mats(glow); g = np.random.default_rng(seed); B = {k: Bag() for k in 'wtdoslmk'}; HX, HY = W_.HAIFA; N = n * 9; x, y = HX + g.normal(size=N) * spread[0], HY + g.normal(size=N) * spread[1]; H = lambda a, b: W_.H(a, b, False); z = H(x, y); e = 4.0; gx, gy = (H(x + e, y) - H(x - e, y)) / (2 * e), (H(x, y + e) - H(x, y - e)) / (2 * e); keep = []; P = np.zeros((0, 3))
    for i in range(N):          # rows along the slope with lanes between them; nobody stands inside a neighbour
        if len(keep) >= n: break
        if z[i] < W_.SEA + 6: continue
        big = g.random(); w = g.uniform(3.6, 5.2) * (1 if big < .55 else 1.45 if big < .9 else 2.0) * sc * .86; d = min(w, g.uniform(3.4, 5.0) * sc * .86) * g.uniform(.85, 1.1); r = .5 * math.hypot(w, d) * .84
        if len(P) and (np.hypot(P[:, 0] - x[i], P[:, 1] - y[i]) < P[:, 2] + r).any(): continue
        P = np.vstack([P, (x[i], y[i], r)]); keep.append((i, w, d))
    for i, w, d in keep:
        sl = math.hypot(gx[i], gy[i]); yaw = math.atan2(-gy[i], -gx[i]) + math.pi / 2 if sl > .06 else g.uniform(0, 6.28); yaw += g.normal() * .14; F = Frame((x[i], y[i], z[i] - sl * d * .12), yaw); s = sc * .66 * g.uniform(.9, 1.15); fl = int(g.choice([1, 2, 3], p=[.50, .42, .08])); kind = str(g.choice(['tile', 'flat', 'dome', 'vault'], p=[.55, .29, .07, .09])); house(B, F, g, w, d, fl, s, kind, .50)
        if g.random() < .40: w2, d2 = w * g.uniform(.4, .6), d * g.uniform(.6, .9); q = Frame(F([((w + w2) / 2 - .3) * g.choice([-1, 1]), g.uniform(-.2, .25) * d, 0]), yaw); house(B, q, g, w2, d2, max(1, fl - 1), s, str(g.choice(['flat', 'tile'])), .45)
    a = sorted(keep, key=lambda q: -z[q[0]])[len(keep) // 12]          # the landmark: a tall tower with a pointed roof, and a lighthouse by the water
    for i, w_, h_ in ((a[0], 4.2, 27), (min(keep, key=lambda q: z[q[0]])[0], 3.4, 20)):
        F = Frame((x[i] + 7, y[i] - 5, z[i] - 2), .3); k = w_ * sc / 2; hh = h_ * sc * .62; B['w'].q(F(cube(-k / 2, k / 2, -k / 2, k / 2, -8, hh)), .4); B['w'].q(F(cube(-k * .62, k * .62, -k * .62, k * .62, hh - 1.2, hh)), .5); c = (0, 0, hh + k * 1.3); r = k * .6; e_ = [(-r, -r, hh), (r, -r, hh), (r, r, hh), (-r, r, hh)]; B['t'].q(F([(e_[q], e_[(q + 1) % 4], c, c) for q in range(4)]), .3)
        for q in range(4): F2 = Frame(F([0, 0, 0]), .3 + q * math.pi / 2); [B['l'].q(F2([[(-.8, -k / 2 - .1, e_), (.8, -k / 2 - .1, e_), (.55, -k / 2 - .1, e_ + 3), (-.55, -k / 2 - .1, e_ + 3)]]), 0) for e_ in (hh * .4, hh * .72)]
    for k, nm, mt in (('w', 'twalls', 'twall'), ('t', 'troofs', 'ttile'), ('d', 'tdomes', 'tdome'), ('o', 'twoods', 'twood'), ('s', 'tshuts', 'tshut'), ('k', 'tpanes', 'tdark'), ('l', 'tlit', 'window2'), ('m', 'tdim', 'window3')): B[k].done(nm, mt)
    v, f = sphere(14, 18); v = v * V(.13, .13, .5) + V(0, 0, .5); v = v * (1 + .22 * fb3(v * 9, 3))[:, None]; v[:, :2] *= (1.15 - .75 * v[:, 2:3]); cy = poly('cypress', v, f, 'cypress'); cy.location = (0, 0, -600); cy.hide_render = True; k = 0
    for i in range(N - 1, 0, -1):
        if k > n * .55: break
        if z[i] < W_.SEA + 5 or (np.hypot(P[:, 0] - x[i], P[:, 1] - y[i]) < P[:, 2] * .92).any(): continue
        t = g.uniform(5, 10) * sc * .62; o = inst(cy, (x[i], y[i], z[i] - .6), (0, 0, g.uniform(0, 6.28)), (t * g.uniform(.9, 1.5), t * g.uniform(.9, 1.5), t)); o.hide_render = False; k += 1
    if glow:          # lanterns in the lanes, so the walls are not black against the sunset
        for i in range(26): a, r = i * 2.4, math.sqrt((i + .5) / 26) * 1.7; X, Y = HX - 20 + spread[0] * r * math.cos(a), HY - 25 + spread[1] * r * math.sin(a); point((X, Y, W_.h1(X, Y) + 15), 3, 5000, (1.0, .50, .20)).visible_glossy = False
    print('town', len(keep), 'houses', k, 'cypresses', sum(b.n for b in B.values()) // 4, 'quads', flush=True)
