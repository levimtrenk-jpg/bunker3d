# "six handshakes", every shot.  python3 film67.py OUTDIR WIDTH SAMPLES JOB/NJOBS "shots" [still]
from base import *
FPS = 30
SHOTS = [('s01', 0, 3.0, .12), ('s02', 3.0, 5.88, .6), ('s03', 5.88, 8.50, .6), ('s04', 8.50, 10.42, .5), ('s05', 10.42, 11.86, .7), ('s06', 11.86, 15.06, .5), ('s07', 15.06, 17.80, .5), ('s08', 17.80, 20.50, .5), ('s09', 20.50, 23.50, .5), ('s10', 23.50, 25.85, .5), ('s11', 25.85, 28.14, .5), ('s12', 28.14, 30.38, .5), ('s13', 30.38, 32.55, .5), ('s14', 32.55, 37.10, .5), ('s15', 37.10, 41.95, .5), ('s16', 41.95, 44.40, .5), ('s17', 44.40, 48.40, .5), ('s18', 48.40, 52.70, .5), ('s19', 52.70, 55.55, .5), ('s20', 55.55, 60.40, .5), ('s21', 60.40, 65.30, .5), ('s22', 65.30, 67.50, .5)]
class St(Shot):
    haze = {}
@shot
class s01(St):
    """two hands meet on the letter; at the last moment the wind takes it, it flies past us with the year on it, and is gone"""
    def build(s):
        s.sun = street(); f, r = az(78), az(78 - 90); s.f, s.r = f, r; H0 = s.H0 = V(0, 0, 1.17) + f * .86; up = V(0, 0, 1); n1 = up * .86 - f * .50; d1 = r + up * .10
        a = s.a = Guy('dafm', tuple(H0 * V(1, 1, 0) - r * .80 + f * .20), yawto(r)); b = s.b = Guy('dold', tuple(H0 * V(1, 1, 0) + r * .84 - f * .08), yawto(-r)); a.realskin('r'); b.realskin('r')
        e1 = Vector(a.w((-.52, .30, .92))); e2 = Vector(b.w((-.50, .28, .80))); d2 = -r + up * .12; n2 = up * .92 - f * .40; T0 = .47
        a.pose([(0, {'spine_01': (4, 0, 0), 'spine_03': (4, 0, 8), 'head': (10, 0, 0)}, (0, -.02, 0)), (.5, {'spine_01': (5, 0, 0), 'spine_03': (6, 0, 10), 'head': (10, 0, 0)}, (0, -.04, 0)), (1.1, {'spine_01': (0, 0, 0), 'spine_03': (0, 0, 0), 'head': (-8, 0, -14)}, (0, .02, 0))]); b.pose([(0, {'spine_01': (4, 0, 0), 'spine_03': (4, 0, 6), 'head': (12, 0, 0)}, (0, 0, 0)), (.5, {'spine_01': (7, 0, 0), 'spine_03': (6, 0, 10), 'head': (10, 0, 0)}, (0, -.04, 0)), (1.1, {'spine_01': (0, 0, 0), 'spine_03': (0, 0, 4), 'head': (-6, 0, 14)}, (0, .02, 0))])
        arm_letter(a, 'r', [(0, H0 - r * .05 - up * .01, d1, n1, e1), (T0 - .05, H0 - r * .005, d1, n1, e1), (T0 + .22, H0 - r * .10 + up * .03, d1 + up * .25, n1, e1), (1.2, H0 - r * .12 + up * .05, d1 + up * .3, n1, e1)]); fingers_letter(a, 'r', 0); fingers_letter(a, 'r', T0 - .10); fingers_letter(a, 'r', T0 + .10, 0)
        arm_letter(b, 'r', [(0, H0 + r * .13 + up * .0, d2, n2, e2), (T0 - .02, H0 + r * .045 + up * .004, d2, n2, e2), (T0 + .20, H0 + r * .035 + up * .02, d2, n2, e2), (1.2, H0 + r * .06 + up * .06, d2 + up * .2, n2, e2)]); fingers_letter(b, 'r', 0, 0); fingers_letter(b, 'r', T0 - .06, .25); fingers_letter(b, 'r', T0 + .12, 1.0); fingers_letter(b, 'r', .95, .9); fingers_letter(b, 'r', 1.25, 0)
        s.L = Letter(); s.T0 = T0; s.lv = leaves(26); s.set(T0); s.m0 = held(a, 'r'); s.key = area(tuple(H0 - f * .9 + r * .9 + up * .7), tuple(H0), .5, 10, WARM); area(tuple(H0 + f * .8 - r * .4 + up * .9), tuple(H0), .5, 9, COLD)
    def path(s, u):
        """flight of the letter after the gust, seconds u: place, tumbling"""
        f, r, H0 = s.f, s.r, s.H0; P = [(0, H0 - V(0, 0, 0)), (.22, H0 - r * .10 + V(0, 0, .16)), (.55, az(98) * .74 + V(0, 0, 1.45)), (1.05, az(118) * .60 + V(0, 0, 1.52)), (1.70, az(134) * .72 + V(0, 0, 1.60)), (2.10, az(140) * 1.9 + V(0, 0, 1.95)), (2.53, az(139) * 6.0 + V(0, 0, 3.1))]; ts = np.array([p[0] for p in P]); Q = np.array([p[1] for p in P]); from scipy.interpolate import CubicSpline; return CubicSpline(ts, Q)(min(u, 2.53))
    def frame(s, t, d):
        s.set(t); u = t - s.T0
        if u <= 0: M_ = held(s.a, 'r'); s.L.shape(bend=-.10 - .15 * math.sin(6 * t), wave=.002 * t / s.T0, ph=20 * t)
        else:
            p = s.path(u); c0 = V(0, 0, 1.52); to = c0 - p; to /= np.linalg.norm(to); rt = np.cross(-to, (0, 0, 1)); rt /= np.linalg.norm(rt); fac = frame_of(p, tuple(rt + V(0, 0, .16)), tuple(to)); k = ease((u - .05) / .75) * (1 - ease((u - 1.55) / .5)); sp = Matrix.Rotation(2 * math.pi * (1 - ease(u / .95)) * -1 + .35 * math.sin(3.2 * u), 4, 'X') @ Matrix.Rotation(.9 * (1 - k) + .22 * math.sin(4.1 * u + 1), 4, 'Y') @ Matrix.Rotation(max(0, u - 1.6) * 7.0, 4, 'Y'); M_ = fac @ sp; M_ = lerpm(s.m0, M_, ease(u / .16)); M_.translation = Vector(p); s.L.shape(bend=.55 * math.sin(5.5 * u + .5) * (1 - .55 * k), wave=.007 * (1 - .4 * k), ph=17 * u, roll=.25 * math.sin(7 * u))
        s.L.put(M_); f, r, H0 = s.f, s.r, s.H0; g_ = max(0, t - .32)
        for i, (o, ax, w, k_) in enumerate(s.lv): q = (g_ * (1.5 + .35 * (i % 4)) + (i * .137) % 1 * 1.1 - .55); a_ = 60 + 62 * q; R_ = 1.0 + (i * .37) % 1 * 1.6; o.location = az(a_) * R_ + V(0, 0, .75 + (i * .71) % 1 * 1.3 + .22 * math.sin(5 * q + i)) if t > .30 else (0, 0, -5); o.rotation_euler = Euler([w * t * x + i for x in ax]); o.scale = (k_,) * 3
        c0 = V(0, 0, 1.44) - f * .02; v = 0 if u < 0 else ease(u / .55); tgt = (H0 + V(0, 0, .01)) * (1 - v) + (s.path(max(0, u)) if u > 0 else H0) * v + V(0, 0, .02) * v
        kcam([(0, c0, tgt, 40), (3, c0, tgt, 40)], t, focus=tuple(np.array(M_.translation)), fstop=3.2, shake=.006, blur=False); c = look.S.camera
        if .3 < t < 2.9:          # the pan is keyed on the neighbouring frames, so the street smears behind the sharp letter
            f0 = look.S.frame_current_final; q0 = c.rotation_euler.to_quaternion()
            for df in (-1, 1): uu = u + df / FPS; vv = 0 if uu < 0 else ease(uu / .55); tg = (H0 + V(0, 0, .01)) * (1 - vv) + (s.path(max(0, uu)) if uu > 0 else H0) * vv + V(0, 0, .02) * vv; c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = (Vector(tg) - Vector(c0 + hand(t, .006))).to_track_quat('-Z', 'Y'); c.keyframe_insert('rotation_quaternion', frame=f0 + df); s.L.o.location = Vector(s.path(max(0, uu))) if u > 0 else s.L.o.location; s.L.o.keyframe_insert('location', frame=f0 + df) if u > 0 else 0
            look.S.render.use_motion_blur = True
exec(compile(open(D1 + '/more.py').read(), 'more.py', 'exec')) if os.path.exists(D1 + '/more.py') else None
if __name__ == '__main__':
    O, WD, SMP, job, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5].split() or [s[0] for s in SHOTS if s[0] in REG]; still = len(sys.argv) > 6; os.makedirs(O, exist_ok=True); k, n = map(int, job.split('/')); Shot.WD, Shot.SMP = WD, SMP; LIM = float(os.environ.get('LIMIT', 999)); todo = []
    for nm in names:
        nm, *at = nm.split('@'); q = next(x for x in SHOTS if x[0] == nm); f0, f1 = round(q[1] * FPS), round(min(q[2], LIM) * FPS)
        if still: u = float(at[0]) if at else q[3]; todo.append((nm, f0 + round((f1 - f0 - 1) * u), f'{nm}{"_" + at[0] if at else ""}.png'))
        else: todo += [(nm, f, f'f{f:04d}.png') for f in range(f0, f1) if f % int(os.environ.get('STEP', 1)) == 0 and (lambda r: int(r[0]) <= f <= int(r[1]))(os.environ.get('FRM', '0-99999').split('-'))]
    if still: todo = todo[k::n]
    else: q = -(-len(todo) // n); todo = todo[k * q:(k + 1) * q]
    cur = None
    for nm, f, fn in todo:
        t0 = time.time()
        if nm != cur: SH = REG[nm](); cur = nm; print(nm, 'built', f'{time.time() - t0:.1f}s', flush=True); t0 = time.time()
        q = next(x for x in SHOTS if x[0] == nm); look.S.render.use_motion_blur = False; SH.frame(f / FPS - q[1], q[2] - q[1]); render(f'{O}/{fn}'); print(nm, f, f'{time.time() - t0:.1f}s', flush=True)
