# "six handshakes", every shot.  python3 film67.py OUTDIR WIDTH SAMPLES JOB/NJOBS "shots" [still]
from base import *
FPS = 30
SHOTS = [('s01', 0, 3.0, .12), ('s02', 3.0, 5.88, .6), ('s03', 5.88, 8.50, .6), ('s04', 8.50, 10.42, .5), ('s05', 10.42, 11.86, .7), ('s06', 11.86, 15.06, .5), ('s07', 15.06, 17.80, .5), ('s08', 17.80, 20.50, .5), ('s09', 20.50, 23.50, .5), ('s10', 23.50, 25.85, .5), ('s11', 25.85, 28.14, .5), ('s12', 28.14, 30.38, .5), ('s13', 30.38, 32.55, .5), ('s14', 32.55, 37.10, .5), ('s15', 37.10, 41.95, .5), ('s16', 41.95, 44.40, .5), ('s17', 44.40, 48.40, .5), ('s18', 48.40, 52.70, .5), ('s19', 52.70, 55.55, .5), ('s20', 55.55, 60.40, .5), ('s21', 60.40, 65.30, .5), ('s22', 65.30, 67.50, .5), ('s23', 67.50, 70.50, .6)]
class St(Shot):
    haze = {}
    def __init__(s):
        super().__init__(); [D.objects.remove(o) for o in list(D.objects) if o.type == 'CURVES' and '.strands' in o.name and o.hide_render]; [D.hair_curves.remove(c) for c in list(D.hair_curves) if c.users == 0]; K = {}          # ten people bring ten copies of the same teeth: keep one of each picture, small ones where nobody looks
        for im in list(D.images):
            if im.source != 'FILE' or im.is_float: continue
            b = im.name[:-4] if len(im.name) > 4 and im.name[-4] == '.' and im.name[-3:].isdigit() else im.name; k = (b, im.colorspace_settings.name, tuple(im.size))
            if k in K: im.user_remap(K[k]); D.images.remove(im)
            else:
                K[k] = im
                if getattr(s, 'keep', None) and im.size[0] > 1024 and not b.startswith('env_') and not any(q in b for q in s.keep): im.scale(1024, 1024)
                if any(q in b.lower() for q in ('teeth', 'tongue', 'sss', '_ao', 'spec')) and im.size[0] >= 1024: im.scale(512, 512)
@shot
class s01(St):
    """two hands meet on the letter; at that very moment the wind takes it, it flies up to us with the year on it, and is gone"""
    def build(s):
        s.sun = street(ground=True); f, r = az(78), az(78 - 90); s.f, s.r = f, r; up = V(0, 0, 1); H0 = s.H0 = V(0, 0, 1.11) + f * .80; n1 = up * .80 - f * .60; d1 = r + up * .08
        a = s.a = Guy('dafm', tuple(H0 * V(1, 1, 0) - r * .78 + f * .16), yawto(r)); b = s.b = Guy('dold', tuple(H0 * V(1, 1, 0) + r * .66 + f * .14), yawto(-r)); a.realskin('r'); b.realskin('r')
        e1 = Vector(a.w((-.55, .25, .95))); e2 = Vector(b.w((-.10, .35, .75))); T0 = s.T0 = .56; d2 = -d1
        a.pose([(0, {'spine_01': (3, 0, 0), 'spine_03': (3, 0, 6), 'head': (12, 0, 0)}, (0, .03, 0)), (.42, {'spine_01': (6, 0, 0), 'spine_03': (5, 0, 10), 'head': (14, 0, 0)}, (0, -.02, 0)), (T0 + .1, {'spine_01': (5, 0, 0), 'spine_03': (4, 0, 9), 'head': (8, 0, -4)}, (0, -.02, 0)), (1.1, {'spine_01': (-2, 0, 0), 'spine_03': (-2, 0, 0), 'head': (-10, 0, -16)}, (0, .03, 0)), (2.2, {'spine_01': (-3, 0, 0), 'spine_03': (-2, 0, -8), 'head': (-14, 0, -34)}, (0, .03, 0))])
        b.pose([(0, {'spine_01': (2, 0, 0), 'spine_03': (2, 0, 2), 'head': (12, 0, 0)}, (0, .05, 0)), (.42, {'spine_01': (7, 0, 0), 'spine_03': (6, 0, 10), 'head': (13, 0, 0)}, (0, -.03, 0)), (T0 + .1, {'spine_01': (6, 0, 0), 'spine_03': (6, 0, 9), 'head': (6, 0, 4)}, (0, -.03, 0)), (1.1, {'spine_01': (-2, 0, 0), 'spine_03': (0, 0, 4), 'head': (-8, 0, 18)}, (0, .03, 0)), (2.2, {'spine_01': (-2, 0, 0), 'spine_03': (0, 0, 10), 'head': (-12, 0, 36)}, (0, .03, 0))])
        arm_letter(a, 'r', [(0, H0 - r * .055 - up * .012, d1, n1, e1), (.40, H0, d1, n1, e1), (T0, H0 + up * .004, d1, n1, e1), (T0 + .22, H0 - r * .05 + up * .05, d1 + up * .3, n1, e1), (.95, H0 - r * .03 + up * .09, d1 + up * .5, n1, e1), (1.6, H0 - r * .10 + up * .02, d1 + up * .3, n1, e1)]); [fingers_letter(a, 'r', t, k) for t, k in ((0, 1), (T0 - .02, 1), (T0 + .10, .1), (.95, 0), (1.6, .3))]
        arm_letter(b, 'r', [(0, H0 + r * .150 - up * .02, d2, n1, e2), (.36, H0 + r * .012, d2, n1, e2), (.44, H0, d2, n1, e2), (T0, H0 + up * .004, d2, n1, e2), (T0 + .22, H0 + r * .02 + up * .06, d2 + up * .3, n1, e2), (1.0, H0 + r * .02 + up * .12, d2 + up * .5, n1, e2), (1.7, H0 + r * .10 + up * .02, d2 + up * .3, n1, e2)]); [fingers_letter(b, 'r', t, k) for t, k in ((0, .0), (.30, .12), (.45, 1), (T0 - .02, 1), (T0 + .12, .25), (T0 + .24, .85), (1.0, .1), (1.7, .3))]
        s.L = Letter(); s.lv = leaves(40); s.set(T0); s.m0 = held(a, 'r'); area(tuple(H0 - f * .8 + r * .9 + up * .8), tuple(H0), .5, 7, WARM); area(tuple(H0 + f * .9 - r * .3 + up * 1.5), tuple(H0 + up * .3), .6, 16, (1, .88, .74)); [g.face([(0, CALM), (T0, CALM), (T0 + .3, FACE(hface.SURPRISE)), (2.4, FACE(hface.SURPRISE))]) for g in (a, b)]
    def path(s, u):
        """flight of the letter after the gust, seconds u"""
        f, r, H0 = s.f, s.r, s.H0; P = [(0, H0), (.16, H0 + V(0, 0, .10) - f * .03), (.42, az(84) * .60 + V(0, 0, 1.44)), (.90, az(98) * .47 + V(0, 0, 1.55)), (1.40, az(103) * .50 + V(0, 0, 1.66)), (1.62, az(101) * .72 + V(0, 0, 1.92)), (1.92, az(105) * 2.0 + V(0, 0, 2.75)), (2.44, az(112) * 5.0 + V(0, 0, 4.5))]; ts = np.array([p[0] for p in P]); Q = np.array([p[1] for p in P]); from scipy.interpolate import PchipInterpolator as C; return C(ts, Q)(min(max(u, 0), 2.44))
    def look_(s, t): u = t - s.T0; v = ease(u / .5); return (s.H0 + V(0, 0, .045)) * (1 - v) + (s.path(u) - V(0, 0, .02)) * v
    def frame(s, t, d):
        s.set(t); u = t - s.T0; c0 = V(0, 0, 1.50)
        if u <= 0: M_ = held(s.a, 'r'); s.L.shape(bend=-.10 - .06 * math.sin(6 * t), wave=.0015 * t / s.T0, ph=14 * t)
        else:
            p = s.path(u); to = c0 + V(0, 0, .02) - p; to /= np.linalg.norm(to); rt = np.cross(-to, (0, 0, 1)); rt /= np.linalg.norm(rt); fac = frame_of(p, tuple(rt + V(0, 0, .10 + .12 * math.sin(2.6 * u))), tuple(to)); k = ease((u - .05) / .5) * (1 - ease((u - 1.45) / .35)); sp = Matrix.Rotation(.30 * math.sin(3.1 * u + .4) * (.4 + .6 * k) - 1.1 * math.sin(math.pi * min(1, u / .5)), 4, 'X') @ Matrix.Rotation(.20 * math.sin(3.9 * u + 1), 4, 'Y') @ Matrix.Rotation(max(0, u - 1.5) * 8.0, 4, 'Y'); M_ = lerpm(s.m0, fac @ sp, ease(u / .22)); M_.translation = Vector(p); s.L.shape(bend=.42 * math.sin(5.0 * u + .5) * (1 - .55 * k), wave=.006 * (1 - .4 * k), ph=13 * u, roll=.2 * math.sin(6 * u))
        s.L.put(M_); g_ = max(0, t - .36)
        for i, (o, ax, w, k_) in enumerate(s.lv): q = g_ * (1.2 + .3 * (i % 4)) + (i * .137) % 1 * 2.4 - .75; a_ = 62 + 52 * q; R_ = 1.0 + (i * .37) % 1 * 2.0; o.location = az(a_) * R_ + V(0, 0, .75 + (i * .71) % 1 * 1.5 + .22 * math.sin(5 * q + i)) if t > .32 else (0, 0, -5); o.rotation_euler = Euler([w * t * x + i for x in ax]); o.scale = (k_,) * 3
        ln = 50 - 12 * ease(u / .6) if u > 0 else 50 - 2 * (1 - t / s.T0); kcam([(0, c0, s.look_(t), ln), (3, c0, s.look_(t), ln)], t, focus=tuple(np.array(M_.translation)), fstop=4.5, shake=.005)
def fast():
    """FAST=1: under half the time per frame (8 samples, THR .1: 85 -> 43 s on the heaviest shot, about 20 s on light ones, side by side looks the same): fewer light bounces, no light tree (one sun and a sky light everything), textures and kernels stay loaded between frames; the denoiser cleans the rest"""
    if not os.environ.get('FAST'): return
    c = look.S.cycles; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 4; c.transparent_max_bounces = 12; c.use_light_tree = False; c.adaptive_min_samples = 6; c.denoising_prefilter = 'ACCURATE'; c.denoising_quality = 'BALANCED'; look.S.render.use_persistent_data = True; c.sample_clamp_indirect = 3
for q_ in ('more.py', 'more2.py', 'more3.py'): exec(compile(open(D1 + '/' + q_).read(), q_, 'exec')) if os.path.exists(D1 + '/' + q_) else None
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
        if nm != cur: SH = REG[nm](); fast(); cur = nm; print(nm, 'built', f'{time.time() - t0:.1f}s', flush=True); t0 = time.time()
        q = next(x for x in SHOTS if x[0] == nm); look.S.render.use_motion_blur = False; SH.frame(f / FPS - q[1], q[2] - q[1]); render(f'{O}/{fn}'); print(nm, f, f'{time.time() - t0:.1f}s', flush=True)
