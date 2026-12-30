# the stapler's second setting. every shot on our table.  python3 film.py OUT WIDTH SAMPLES JOB/NJOBS "shots" [still]
import sys, os; D2 = os.path.dirname(os.path.abspath(__file__)); R2 = os.path.dirname(D2); sys.path[:0] = [D2]
import times; sys.path.insert(1, R2 + '/pizza'); import scenes as PZ; from scenes import *; from times import S as TIMES, rel
REG = PZ.REG; REG.clear(); PZ.TIMES = TIMES; shot = PZ.shot
def Ry(a): return Matrix.Rotation(math.radians(a), 4, 'Y')
def nz(name, col, rough=.6, metal=0.0, var=.3, sc=3.0, bump=.5, dist=.02, spec=.3):
    m, n = new(name); v = n.attr('rest', True); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, sc, 4, .6), .35, .65), var), col, tuple(x * .55 for x in col)); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': rough, 'Metallic': metal, 'Specular IOR Level': spec}); n.link(c, b.inputs['Base Color'])
    bp = n('ShaderNodeBump', i={'Strength': bump, 'Distance': dist}); n.link(n.noise(v, sc * 11, 4, .65), bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); out(n, b.outputs[0])
def stl(name, col, rough, br):
    """clean pressed steel: fine rolling lines, a few hairlines, soft fingerprints; no blotches"""
    m, n = new(name); v = n.attr('rest', True); l = n.noise(n.sc(v, br), 1.0, 4, .7); s1 = look.scratches(n, v, .45, .7); g = n.noise(v, .5, 3, .5, .3); c = n.mix(n.m('MULTIPLY', n.ramp(l, .3, .7), .30), col, tuple(x * .62 for x in col)); c = n.mix(n.m('MULTIPLY', s1, .5), c, tuple(min(1, x * 1.5) for x in col)); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, 1.1, 4, .6), .55, .8), .18), c, (.30, .22, .15))
    b = n('ShaderNodeBsdfPrincipled', i={'Metallic': 1.0}); n.link(c, b.inputs['Base Color']); n.link(n.m('ADD', n.m('ADD', rough, n.m('MULTIPLY', n.ramp(l, .3, .7), .10)), n.m('MULTIPLY', g, .08)), b.inputs['Roughness']); bp = n('ShaderNodeBump', i={'Strength': .35, 'Distance': .012}); n.link(n.m('SUBTRACT', l, n.m('MULTIPLY', s1, .8)), bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); out(n, b.outputs[0])
def big(h, p, k):
    """the stapler is built twice its real size: the hand grows with it, about the point it touches"""
    p = Vector(p); h.root.matrix_world = T4(p) @ Matrix.Scale(k, 4) @ T4(-p) @ h.root.matrix_world
def mats():
    look.plastic('body', (.60, .030, .018), (.36, .014, .009), (.86, .30, .22), .50, 40, .9, False, 2.2, .30, .7, var=.45); look.plastic('blackp', (.020, .021, .024), (.010, .010, .012), (.10, .10, .11), .62, 40, 1.1, False, 2.0, .28, .6)
    stl('st', (.50, .49, .47), .40, (1, 40, 40)); stl('plate', (.60, .59, .57), .36, (30, 1.2, 30)); stl('wire', (.66, .65, .62), .34, (3, 3, 3)); stl('blade', (.40, .42, .45), .40, (30, 30, .8)); stl('cutm', (.50, .43, .34), .55, (20, 1, .8))
    nz('pcut', (.80, .74, .62), .88, 0, .35, 1.1, .9, .06, .15); nz('pcut2', (.68, .60, .46), .9, 0, .35, 1.1, .9, .06, .15); nz('ptop', (.82, .78, .68), .9, 0, .15, .9, .7, .03, .15)
# ---------- shapes
def loft(name, X, hw, z0, z1, mat, p=4.0, k=40, y=0.0):
    """rounded bar along x: half width, bottom and top change along the length"""
    a = np.linspace(0, 2 * np.pi, k, endpoint=False); c, s_ = np.cos(a), np.sin(a); ex = 2 / p; cx = np.sign(c) * np.abs(c) ** ex; cz = np.sign(s_) * np.abs(s_) ** ex; V_ = []
    for x, w, a0, a1 in zip(X, hw, z0, z1): V_.append(np.c_[np.full(k, x), y + cx * w, (a0 + a1) / 2 + cz * (a1 - a0) / 2])
    n = len(X); F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)] + [tuple(range(k))[::-1], tuple((n - 1) * k + j for j in range(k))]; v = np.concatenate(V_); return fix(mesh(name, v, F, mat, rest=v))
def den(a, b, n):
    u = np.linspace(0, np.pi, n); return a + (b - a) * (1 - np.cos(u)) / 2
def ends(X, a, b, r):
    """0..1 profile that rounds both ends of a bar"""
    X = np.asarray(X, float); return np.sqrt(np.clip(1 - np.clip((a + r - X) / r, 0, 1) ** 2, 0, 1)) * np.sqrt(np.clip(1 - np.clip((X - b + r) / r, 0, 1) ** 2, 0, 1)) * .97 + .03
HALF, LEG, WR = 1.25, 1.35, .10          # staple in the stapler's own size
def swire(name, P, w, h, mat='wire'):
    """flat square wire along a path in the x-z plane"""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; N_ = np.c_[-T[:, 2], np.zeros(len(P)), T[:, 0]]; B_ = np.array((0, 1.0, 0)); q = .30; ring = [(-1, -1 + q), (-1 + q, -1), (1 - q, -1), (1, -1 + q), (1, 1 - q), (1 - q, 1), (-1 + q, 1), (-1, 1 - q)]
    v = np.concatenate([P[:, None] + a * w * B_ + b * h * N_[:, None] for a, b in ring], 1).reshape(-1, 3); n = len(P); k = 8; F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)] + [tuple(range(k))[::-1], tuple((n - 1) * k + j for j in range(k))]; return v, F
def path(half, leg, zc, zs, rho, out_=False, rc=None):
    """staple: crown at height zc, legs go down to the surface zs and follow a round groove of radius rho from there"""
    rc = rc or half * .13; side = [(half - rc + rc * math.sin(a), zc - rc + rc * math.cos(a)) for a in np.linspace(0, math.pi / 2, 7)]; down = min(leg, zc - zs) if zs is not None else leg; rest = leg - down; z_ = zc - down
    side += [(half, zc - rc - (down - rc) * u) for u in np.linspace(.08, 1, 14)]
    if rest > 1e-3:
        sg = 1 if out_ else -1
        for u in np.linspace(.04, 1, 26): a = u * rest / rho; side.append((half + sg * rho * (1 - math.cos(a)), z_ - rho * math.sin(a)))
    R_ = [(x, 0, z) for x, z in side]; Lf = [(-x, 0, z) for x, z in side][::-1]; mid = [(x, 0, zc) for x in np.linspace(-(half - rc), half - rc, 14)[1:-1]]; return Lf + mid + R_
class Staple:
    def __init__(s, half=6.0, leg=7.0, w=.42, y=0.0): s.a = (half, leg); s.w = w; s.y = y; s.o = None
    def set(s, zc, zs=None, rho=1.5, out_=False, M_=None):
        if s.o: me = s.o.data; D.objects.remove(s.o); D.meshes.remove(me)
        v, f = swire('sp', path(*s.a, zc, zs, rho, out_), s.w, s.w); v = v + (0, s.y, 0); s.o = mesh('sp', v, f, 'wire', rest=v); s.o.matrix_world = M_ or Matrix(); return s.o
def groove_z(x, y, y0, side_in):
    """depth of one pair of round grooves (crown along y) at plate point x,y"""
    dx = sst(np.abs(x), .255, .165)
    a = np.abs(y); c, r = (HALF - .42, .60) if side_in else (HALF + .36, .60); q = np.clip(1 - ((a - c) / r) ** 2, 0, 1); return dx * sst(q, 0, .16) * (.35 + .65 * q ** .5) * .30
class Plate:
    """round steel plate with two pairs of grooves, turns about its middle. inward pair at x=+.75, outward pair at x=-.75"""
    def __init__(s, R=2.35, n=430):
        r = np.r_[np.linspace(0, R - .12, n), R - .06, R - .015, R, R, 0]; a = np.linspace(0, 2 * np.pi, 1000, endpoint=False); RR, AA = np.meshgrid(r[:-1], a, indexing='ij'); x, y = RR * np.cos(AA), RR * np.sin(AA); z = .22 - groove_z(x - .62, y, 0, True) - groove_z(x + .62, y, 0, False); z[n] = .205; z[n + 1] = .16; z[n + 2] = .10; z[n + 3] = -.30
        v = np.stack([x, y, z], -1).reshape(-1, 3); s.o = mesh('plate', v, grid_faces(n + 4, 1000, wrap=True), 'plate', rest=v); s.o = fix(s.o); k = world.cyl('piv', (0, 0, .1), (0, 0, .27), .22, 'st', .04); s.e = empty('pl', [s.o, k])
    def turn(s, deg, M_=Matrix()): s.e.matrix_world = M_ @ Rz(deg)
AX, AZ = 10.6, 1.95          # where the plate sits
class Stapler:
    def __init__(s, plate=True):
        X = den(-13.4, 13.6, 70); e = ends(X, -13.4, 13.6, 2.6); K = [loft('foot', X, 3.15 * e, np.zeros(70) + .02, .75 * np.ones(70), 'blackp', 5), loft('base', X * .985, 2.95 * e, .70 * np.ones(70), 1.70 * np.ones(70), 'body', 5)]
        K += [world.box('post', (-11.3, 0, 2.9), (2.6, 3.5, 3.0), 'blackp', .25), world.cyl('pin', (-11.3, -1.95, 3.6), (-11.3, 1.95, 3.6), .42, 'st', .06), world.box('spring', (-5.4, 0, 2.05), (5.2, 1.5, .10), 'st', .03, (0, math.radians(-7), 0)), loft('seat', den(7.7, 13.2, 30), 2.62 * ends(den(7.7, 13.2, 30), 7.7, 13.2, 1.2), 1.6 * np.ones(30), 1.86 * np.ones(30), 'st', 5)]
        s.base = empty('base_', K); s.plate = Plate() if plate else None
        # the arm, built closed (level), turned about the pin
        m = [world.box('mb', (1.2, 0, 3.72), (24.4, 2.9, .12), 'st', .04)] + [world.box('ms', (1.2, y, 4.55), (24.4, .13, 1.75), 'st', .04) for y in (-1.5, 1.5)] + [world.box('mf', (13.42, 0, 4.62), (.16, 3.1, 1.9), 'st', .05)]
        for i in range(60): v, f = swire('s', path(HALF, LEG, 5.2, None, .3), .062, WR); m.append(mesh('row', v @ np.array(((0, 1, 0), (1, 0, 0), (0, 0, 1.0))) + (12.9 - i * .128, 0, 0), f, 'wire'))
        s.mag = empty('mag', m)
        X = den(-13.0, 14.0, 90); u = (X + 13) / 27; e = ends(X, -13.0, 14.0, 1.8); top = 6.3 + 1.5 * np.sin(np.pi * np.clip(u * .85 + .12, 0, 1)) + .35 * np.exp(-((X - 11) / 2.2) ** 2); mid = 5.0 + .25 * u
        c = [loft('cap', X, (2.10 + .25 * u) * e, mid - .1, mid + (top - mid) * (.25 + .75 * e), 'body', 3.4), loft('trim', X * .99, (2.16 + .25 * u) * e, mid - .25, mid + .16, 'blackp', 5)]
        world_ = loft('pad', den(6.4, 13.0, 30), 1.35 * ends(den(6.4, 13.0, 30), 6.4, 13.0, 1.5), 7.2 * np.ones(30), np.interp(den(6.4, 13.0, 30), X, top) + .10, 'blackp', 5); c.append(world_)
        printmat('pr_n', pil_img('nm', 1560, 180, lambda d, w, h: d.text((w / 2, h / 2), 'the.dan.studio', font=font(140), fill=(255, 255, 255, 255), anchor='mm')), (.86, .82, .72)); gx, gz = np.meshgrid(np.linspace(-5.2, 5.2, 60), np.linspace(5.55, 6.75, 14)); wx = np.interp(gx, X, (2.10 + .25 * u) * e); zb, zt = np.interp(gx, X, mid - .1), np.interp(gx, X, mid + (top - mid) * (.25 + .75 * e)); q = np.clip(np.abs(gz - (zb + zt) / 2) / ((zt - zb) / 2), 0, .999); v = np.stack([gx, -wx * (1 - q ** 3.4) ** (1 / 3.4) - .02, gz], -1).reshape(-1, 3); p = mesh('nm', v, grid_faces(14, 60), 'pr_n', rest=v); a_ = p.data.attributes.new('uv', 'FLOAT_VECTOR', 'POINT'); a_.data.foreach_set('vector', np.c_[(v[:, 0] + 5.2) / 10.4, (v[:, 2] - 5.55) / 1.2, 0 * v[:, 0]].astype(np.float32).ravel()); c.append(p); s.cap = empty('cap_', c); s.pose()
    def pose(s, a=13.0, press=0.0, M_=Matrix(), turn=0.0):
        """a = opening of the whole arm, press 0..1 = cap goes further down than the magazine"""
        s.base.matrix_world = M_; P_ = T4((-11.3, 0, 3.6)); s.mag.matrix_world = M_ @ P_ @ Ry(-a) @ P_.inverted(); s.cap.matrix_world = M_ @ P_ @ Ry(-a - 3.5 * (1 - press)) @ P_.inverted()
        if s.plate: s.plate.turn(turn, M_ @ T4((AX, 0, AZ)))
def page(name, w, d, M_, z=.05, curl=.5, seed=0):
    nx, ny = int(w * 5), int(d * 5); X, Y = np.meshgrid(np.linspace(-w / 2, w / 2, nx), np.linspace(-d / 2, d / 2, ny)); Z = z + curl * np.clip((X / w + Y / d - .55) * 2.2, 0, 1) ** 2 + .03 * np.sin(X * .7 + seed) * np.sin(Y * .5 + seed); v = np.stack([X, Y, Z], -1).reshape(-1, 3); o = mesh(name, v, grid_faces(ny, nx), 'paper', rest=v + (.13 * seed, .2 * seed, 0)); o.modifiers.new('t', 'SOLIDIFY').thickness = .03; o.matrix_world = M_; return o
# ---------- the cut-open world: x-z is the picture plane, front face at y=0
ZS, TH, N = 7.0, .50, 5          # top of the plate = underside of the paper; sheet thickness; sheets
RI, RO_ = 1.55, 3.0
def cut_profile(x):
    a = np.abs(x); d = np.zeros_like(a); q = np.clip(1 - ((a - (6 - RI)) / (RI + .55)) ** 2, 0, 1); d1 = np.sqrt(q) * (RI + .50); q2 = np.clip(1 - ((a - (6 + RO_)) / (RO_ + .6)) ** 2, 0, 1); d2 = np.sqrt(q2) * (RO_ + .3); return d1, d2
class Section:
    def __init__(s, out_=False, row=True):
        x = np.unique(np.r_[np.linspace(-14, 14, 700)]); d1, d2 = cut_profile(x); d = d2 * .82 if out_ else d1; zt = ZS - d; zb = np.full_like(x, .05); yb = 9.0; n = len(x); g0, g1 = .95, 1.2
        # three depth steps: front half of the groove is cut open, behind it the plate closes again
        V_ = np.concatenate([np.c_[x, 0 * x, zb], np.c_[x, 0 * x, zt], np.c_[x, 0 * x + g0, zt], np.c_[x, 0 * x + g1, np.full_like(x, ZS)], np.c_[x, 0 * x + yb, np.full_like(x, ZS)], np.c_[x, 0 * x + yb, zb]]); F = grid_faces(6, n); idx = np.repeat([1, 0, 0, 0, 0], n - 1); F += [tuple(i * n for i in range(6)), tuple(i * n + n - 1 for i in range(6))[::-1]]; idx = np.r_[idx, 0, 0]
        s.pl = two('anv', V_, F, ['plate', 'cutm'], idx); fix(s.pl)
        s.sh = []
        for i in range(N):
            z0 = ZS + .03 + i * TH; m = 120; X = np.linspace(-13.2 + .25 * math.sin(i * 2.1), 13.2 + .2 * math.cos(i * 1.7), m); w0 = .014 * np.sin(X * .7 + i) + .006 * np.sin(X * 2.9 + 2 * i); v = np.concatenate([np.c_[X, 0 * X, z0 + w0], np.c_[X, 0 * X, z0 + TH - .045 + w0], np.c_[X, 0 * X + 8.6, z0 + TH - .045 + w0], np.c_[X, 0 * X + 8.6, z0 + w0]]); F = grid_faces(4, m) + [tuple(3 * m + j for j in ()) for _ in ()]; F += [(3 * m + j, 3 * m + j + 1, j + 1, j) for j in range(m - 1)] + [(0, m, 2 * m, 3 * m), (m - 1, 4 * m - 1, 3 * m - 1, 2 * m - 1)]
            s.sh.append(fix(two('sh', v, F, ['pcut' if i % 2 else 'pcut2', 'paper'], np.r_[np.repeat([0, 1, 0], m - 1), np.repeat([0], m - 1), 0, 0]))); s.sh[-1].data.polygons.foreach_set('use_smooth', np.zeros(len(s.sh[-1].data.polygons), bool))
        s.ztop = ZS + N * TH + .42; s.st = Staple(y=-.05); s.bl = empty('bl', [world.box('blade', (0, .05, 9), (12.6, .62, 18), 'blade', .06)]); s.row = []
        for k in range(1, 16 if row else 1):
            q = Staple(w=.37, y=-.05 + k * .92); s.row.append(q)
        s.wl = [world.box('wall', (sg * 7.25, 3.8, 21.6), (.7, 8.4, 9.4), 'st', .08) for sg in (-1,)]
    def set(s, zc, out_=False, zrow=22.0, wall=True):
        """zc = crown height of the driven staple"""
        s.st.set(zc, ZS + .0, RO_ if out_ else RI, out_); s.bl.location.z = zc + .44; [q.set(zrow) for q in s.row]
        for w in s.wl: w.hide_render = not wall
class Bench(Desk):
    def lay(s, key=.9, rim=1.0, exp=0.0, c=(0, 0, 3), k=1.7): s.set(key=key, rim=rim, c=c, k=k); mats(); look.paper(); look.S.view_settings.exposure += exp
PT_ = dict(curl=None)
@shot
class a01(Bench):
    """hook: the page slides out of the stapler's mouth and the steel plate with its grooves is uncovered"""
    def build(s): s.lay(key=.85, rim=1.2); s.s = Stapler(); s.p = [page('pg', 15, 20, Matrix(), seed=i) for i in range(2)]; look.area((26, -22, 26), (10, 0, 3), 9, 2400, WARM)
    def frame(s, t, d):
        s.s.pose(13 - 10.5 * max(0, 1 - abs(t - .22) / .22) ** .7); u = .22 * sm(t, .45, 1.3) + .78 * sm(t, rel('a01', 'והוא') - .25, 1.15)
        for i, o in enumerate(s.p): o.matrix_world = T4((13.5 + 17 * u, -4 - 9 * u, 2.25 + .06 * i + 1.6 * math.sin(math.pi * u) * (u < 1))) @ Rz(-12 - 22 * u + 2 * i) @ Ry(3 * (1 - u))
        cam([(0, V(30, -44, 25), V(2, -1, 5), 48), (rel('a01', 'והוא'), V(32, -40, 26), V(5, -1, 5), 47), (d, V(28, -23, 22), V(10, 0, 3.6), 58)], t, fstop=8)
@shot
class a02(Bench):
    """one big straight staple stands on the table; its legs fold by themselves, then open again"""
    def build(s): s.lay(key=.9, rim=1.25, c=(0, 0, 5)); s.a = Staple(6, 7.6, .46); look.area((-20, -24, 20), (0, 0, 5), 8, 1800, WARM)
    def frame(s, t, d):
        u = sm(t, rel('a02', 'נסגרת') - .1, .8); z = 7.8 - 2.7 * u + 5 * (1 - min(1, max(0, t + .1) / .25)) ** 2
        s.a.set(z, z - 7.6 + 4.6 * u, 1.55, False, Rz(-24 + 16 * t)); cam([(0, V(-3, -46, 15), V(0, 0, 5), 50), (d, V(4, -36, 11), V(0, 0, 3.6), 56)], t, fstop=8)
@shot
class a03(Bench):
    """a finger presses the stapler shut over the pages"""
    def build(s): s.lay(key=.85, rim=1.2); s.s = Stapler(); s.p = [page('pg', 15, 20, T4((13.5, -4, 2.25 + .06 * i)) @ Rz(-12 + 2 * i), seed=i) for i in range(2)]; s.h = Point((.55, .62, -.42), (-.2, -.25, .95), (0, 0, -1), curl=dict(index=(14, 16, 10)))
    def frame(s, t, d):
        u = sm(t, rel('a03', 'לוחץ') - .12, .22) * (1 - .0); a = 12 - 9.6 * u; s.s.pose(a, u); P_ = T4((-11.3, 0, 3.6)); q = (s.s.cap.matrix_world @ Vector((9.8, 0, 7.30))) + Vector((-2, -6, 9)) * (1 - sm(t, 0, .4)); s.h.put(q); big(s.h, q, 1.45)
        cam([(0, V(22, -46, 24), V(5, 0, 6), 48), (d, V(24, -36, 18), V(8, 0, 5), 54)], t, fstop=8)
@shot
class a04(Bench):
    """cut open: the steel blade comes down on the first staple of the row and snaps it off"""
    def build(s): s.lay(key=.8, rim=1.2, c=(0, 0, 16), k=2.0); s.w = Section(); look.area((26, -30, 34), (0, 0, 20), 9, 3200, WARM)
    def frame(s, t, d):
        t1 = rel('a04', 'מנתק') + .05; zr = 22.0; come = sm(t, 0, t1 - .1); u = min(1, max(0, (t - t1) / .9)); s.w.set(zr - 5.2 * u * u); s.w.bl.location.z = (zr + .44 + 9 * (1 - come)) if t < t1 else zr - 5.2 * u * u + .44
        cam([(0, V(36, -36, 38), V(1, 4, 22), 40), (t1, V(35, -31, 35), V(1, 4, 20), 42), (d, V(33, -33, 31), V(0, 3, 17), 42)], t, fstop=8)
@shot
class a05(Bench):
    """it is pushed straight through all the sheets"""
    def build(s): s.lay(key=.8, rim=1.2, c=(0, 0, 10), k=1.9); s.w = Section(); look.area((20, -30, 26), (0, 0, 9), 9, 2800, WARM)
    def frame(s, t, d): u = min(1, max(0, t / (d - .35))); s.w.set(16.8 - 2.9 * u ** 1.4); cam([(0, V(11, -42, 23), V(0, 0, 11.6), 44), (d, V(6, -36, 17), V(0, 0, 10), 48)], t, fstop=9)
@shot
class a06(Bench):
    """the steel plate waits below: two round grooves"""
    def build(s): s.lay(key=.75, rim=1.3, c=(8, 0, 3)); s.s = Stapler(); look.area((18, -9, 9), (AX, 0, 2), 3, 420, WARM); look.area((16, 9, 7), (AX, 0, 2), 3, 260, COLD)
    def frame(s, t, d): s.s.pose(24); cam([(0, V(24, -17, 15), V(AX, 0, 2), 58), (d, V(18.5, -8.5, 11.5), V(AX + .5, 0, 2), 72)], t, fstop=9)
@shot
class a07(Bench):
    """the legs slide in the grooves, fold inward and lock the sheets"""
    def build(s): s.lay(key=.8, rim=1.2, c=(0, 0, 8), k=1.8); s.w = Section(); look.area((18, -30, 22), (0, 0, 7), 8, 2400, WARM)
    def frame(s, t, d):
        u = sm(t, .05, rel('a07', 'ונועלות') + .1); s.w.set(13.9 - (13.9 - s.w.ztop) * u); cam([(0, V(5, -48, 15), V(0, 0, 9.2), 47), (rel('a07', 'מתקפלות'), V(-3, -44, 9.5), V(0, 0, 7.8), 60), (d, V(-8, -44, 12), V(0, 0, 8.2), 60)], t, fstop=9)
@shot
class a08(Bench):
    """closer: on the same plate there is a second pair, wider apart"""
    def build(s): a06.build(s); look.area((6, -10, 8), (AX - .7, 0, 2), 2, 200, WARM)
    def frame(s, t, d): s.s.pose(24); k = rel('a08', 'עוד'); cam([(0, V(20, -9, 13), V(AX + .6, 0, 2), 62), (k, V(17, -5, 13.5), V(AX, 0, 2), 74), (d, V(15, -3, 13), V(AX - .4, 0, 2), 80)], t, fstop=10)
@shot
class a09(Bench):
    """a finger turns the plate half way round"""
    def build(s): a06.build(s); s.h = Point((.10, -.86, -.50), (.0, -.50, .86), (0, 0, -1), curl=dict(index=(16, 20, 12)))
    def frame(s, t, d):
        u = sm(t, .15, .95); an = 180 * u; s.s.pose(24, 0, Matrix(), an); b = math.radians(20 + min(an, 125)); q = Vector((AX + 1.75 * math.cos(b), 1.75 * math.sin(b), AZ + .24)) + Vector((1, 9, 6)) * (1 - sm(t, -.1, .25) + sm(t, 1.1, .4)); s.h.put(q); big(s.h, q, 1.5)
        cam([(0, V(23, -15, 13), V(AX, .6, 2.6), 54), (d, V(19, -14, 12), V(AX, .6, 2.6), 58)], t, fstop=9)
@shot
class a10(Bench):
    """the same press again, now the grooves send the legs outward"""
    def build(s): s.lay(key=.8, rim=1.2, c=(0, 0, 8), k=1.8); s.w = Section(True); look.area((18, -30, 22), (0, 0, 7), 8, 2400, WARM)
    def frame(s, t, d): u = sm(t, .0, rel('a10', 'החוצה') + .15); s.w.set(14.6 - (14.6 - s.w.ztop) * u, True); cam([(0, V(-5, -52, 14), V(0, 0, 9), 45), (d, V(5, -50, 9.5), V(0, 0, 7.8), 54)], t, fstop=9)
class Back(Bench):
    """the underside of the stapled pages: folded legs up"""
    def lay2(s):
        s.lay(key=.8, rim=1.2, c=(0, 0, 2)); s.pg = [page('pg', 34, 44, T4((0, -10, .06 + .09 * i)) @ Rz(-7 + 1.2 * i), curl=1.2, seed=i) for i in range(2)]; look.area((-16, -14, 8), (0, 2, 0), 3, 900, WARM); look.area((14, 12, 8), (0, 2, 0), 4, 500, COLD)
    def back_staple(s, M_, out_):
        q = Staple(4.2, 3.6, .24); q.set(0, -.55, 1.05 if not out_ else 6.5, out_, M_ @ T4((0, 0, -.36)) @ Rx(180)); return q
@shot
class a11(Back):
    """two staples on the back of the page: a normal one, and one with both legs sticking out"""
    def build(s):
        s.lay2(); s.a = s.back_staple(T4((-1.5, 8.0, .16)) @ Rz(-6), False); s.b = s.back_staple(T4((.5, .2, .16)) @ Rz(-6), True); s.B0 = s.b.o.matrix_world.copy(); v = np.array([s.B0 @ q.co for q in s.b.o.data.vertices]); s.tip = Vector(v[np.argmax(v[:, 0] + 1.5 * v[:, 2])]); s.h = Point((-.80, .18, -.42), (.30, -.40, .86), (-1, 0, 0), curl=dict(index=(14, 18, 12)))
    def frame(s, t, d):
        k = rel('a11', 'אבל', 2); k2 = rel('a11', 'ככה'); on = sm(t, k + .15, k2 - k - .15); out_ = sm(t, d - .55, .5); w = 0.0
        if t > k2: w = math.sin((t - k2) * 2 * math.pi / .78) * min(1, (t - k2) / .3) * (1 - sm(t, d - .7, .3))
        c = Vector((.5, .2, .16)); M_ = T4(c) @ Rz(-6) @ Ry(-2.4 * w) @ Rz(6) @ T4(-c); s.b.o.matrix_world = T4((-.55 * w, .10 * w, .05 * abs(w))) @ M_ @ s.B0; tp = s.b.o.matrix_world @ (s.B0.inverted() @ s.tip); q = tp + Vector((.12, -.05, -.25)) + Vector((9, -5, 6)) * (1 - on + out_); s.h.put(q); big(s.h, q, 1.35)
        cam([(0, V(-9, -20, 17), V(.8, 1.0, .4), 42), (k, V(-6, -21, 15), V(1.2, 2.4, .2), 36), (d, V(2, -24, 15), V(1.0, 2.4, .4), 38)], t, fstop=8)
@shot
class a12(Back):
    """two fingers pull the staple out from the front, the page stays whole"""
    def build(s): s.lay2(); s.a = Staple(4.2, 3.6, .24); s.h = Pinch(side='r')
    def frame(s, t, d):
        u = sm(t, rel('a12', 'לשלוף'), .9); z = .5 + 6.5 * u; q = min(1, z / 3.6); s.a.set(0, -.5 - 3.1 * min(1, u * 1.5), 6.5, True, T4((0, .2, z)) @ Rz(-6) @ Matrix.Rotation(.25 * u, 4, 'Y')); q = Vector((.6, 0, z + .1)) + Vector((9, -5, 6)) * (1 - sm(t, -.1, .4)); s.h.pose(q, (-.72, .38, -.50), (.25, -.35, .9)); big(s.h, q, 1.35)
        cam([(0, V(-10, -26, 18), V(0, 0, 2), 50), (d, V(-6, -28, 14), V(0, 0, 5), 48)], t, focus=V(0, -.2, z), fstop=8)
@shot
class a13(Bench):
    """back to the stapler: the plate turns once more, the page slides back in"""
    def build(s): a01.build(s)
    def frame(s, t, d):
        k = rel('a13', 'תסובב'); s.s.pose(13, 0, Matrix(), 180 * sm(t, k, .7)); u = 1 - sm(t, d - .75, .75)
        for i, o in enumerate(s.p): o.matrix_world = T4((13.5 + 17 * u, -4 - 9 * u, 2.25 + .06 * i + 1.6 * math.sin(math.pi * u) * (u < 1))) @ Rz(-12 - 22 * u + 2 * i) @ Ry(3 * (1 - u))
        cam([(0, V(36, -32, 25), V(6.5, 0, 4.5), 44), (k, V(27, -20, 20), V(10.8, 0, 3.8), 54), (k + .8, V(27, -20, 20), V(10.8, 0, 3.8), 54), (d, V(30, -44, 25), V(2, -1, 5), 48)], t, fstop=8)
if __name__ == '__main__': PZ.main()
