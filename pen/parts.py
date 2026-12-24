# every part of the pen, built from its real shape. The pen's own axis is z: tip at 0, button on top. Angles in degrees, 0 = +x; the camera looks from -y (270).
import numpy as np, math, bpy
import look, mech
from look import mesh, D, M
from mathutils import Matrix, Vector
RL = 9.20                                    # height of the lowest tooth of the sleeve on the pen axis
A = lambda x: np.asarray(x, float)
P = lambda r, a, z: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z)
def lathe(name, prof, mat, n=96, a0=0, a1=360, closed=True, bevel=0.0, cutmat=None, ang=35, fn=None):
    """revolve a closed (r, z) outline; with a1-a0 < 360 the two cut faces are capped and can carry their own material"""
    full = abs(a1 - a0 - 360) < 1e-6; k = n if full else n + 1; T = np.linspace(a0, a1, n + 1)[:k]; m = len(prof); v = []; f = []
    for t in T:
        for r, z in prof: r2 = r if fn is None else fn(r, t, z); v.append(P(max(r2, 0), t, z))
    seg = m if closed else m - 1
    for i in range(n):
        j = (i + 1) % k
        for q in range(seg): w = (q + 1) % m; f.append((i * m + q, j * m + q, j * m + w, i * m + w))
    nf = len(f)
    if not full: f += [tuple(range(m))[::-1], tuple(n * m + q for q in range(m))]
    o = mesh(name, v, f, mat, bevel, ang=ang)
    if not full and cutmat:
        o.data.materials.append(M[cutmat]); c0, c1 = (math.radians(a0), math.radians(a1))
        for p in o.data.polygons:
            c = p.center; nrm = p.normal
            for a in (c0, c1):
                t = Vector((-math.sin(a), math.cos(a), 0))
                if abs(nrm.dot(t)) > .97 and abs(c.dot(t)) < .012 and c.dot(Vector((math.cos(a), math.sin(a), 0))) > 0: p.material_index = 1
    return o
def bezel(P0, k=5, r=.03):
    """round the corners of an (r, z) outline"""
    P0 = [A(p) for p in P0]; o = []
    for i, p in enumerate(P0):
        a, b = P0[i - 1] - p, P0[(i + 1) % len(P0)] - p; la, lb = np.linalg.norm(a), np.linalg.norm(b); q = min(r, la * .45, lb * .45)
        if q < 1e-4 or p[0] < 1e-5: o.append(tuple(p)); continue
        s, e = p + a / la * q, p + b / lb * q
        for u in np.linspace(0, 1, k): o.append(tuple((1 - u) ** 2 * s + 2 * u * (1 - u) * p + u * u * e))
    return o
# ---------- body
RO, RI = .56, .44
OUT = [(.60, 2.05), (.585, 2.3), (.565, 5.2), (.56, 7.10), (.56, 7.45), (.555, 9.0), (.545, 11.2), (.53, 11.9)]          # outer line of the plastic barrel
def shell(a0=0, a1=360, z0=2.0, z1=11.9, n=120, name='shell'):
    o = [(r, z) for r, z in OUT if z0 - 1e-6 <= z <= z1 + 1e-6]; ro = lambda z: float(np.interp(z, [q[1] for q in OUT], [q[0] for q in OUT])); o = [(ro(z0), z0)] + [q for q in o if z0 < q[1] < z1] + [(ro(z1), z1)]; pr = bezel([(RI, z1), (RI, z0)] + o, 4, .02)
    q = lathe(name, pr, 'barrel', n, a0, a1, bevel=0 if a1 - a0 == 360 else .008, cutmat='cut'); return q
def grips(a0=0, a1=360):
    """rubber grip: ribs that a finger can feel, over the lower barrel"""
    z0, z1, n = 2.15, 5.0, 11; pr = [(.575, z0), (.64, z0 + .05)]
    for i in range(n): z = z0 + .16 + i * (z1 - z0 - .30) / n; h = (z1 - z0 - .30) / n; pr += [(.655, z), (.668, z + h * .30), (.655, z + h * .58), (.612, z + h * .68), (.612, z + h * .90)]
    pr += [(.645, z1 - .06), (.575, z1)]; return lathe('grip', bezel(pr, 3, .012), 'grip', 120, a0, a1, bevel=0)
def nose(a0=0, a1=360):
    """metal cone, hollow, with the shoulder the spring stands on"""
    pr = [(.125, 0), (.150, .0), (.185, .10), (.30, .62), (.46, 1.30), (.565, 1.78), (.60, 1.92), (.60, 2.04), (.43, 2.04), (.43, 2.30), (.36, 2.30), (.36, 1.20), (.27, .95), (.175, .95), (.135, .72)]
    return lathe('nose', bezel(pr, 4, .018), 'chrome', 120, a0, a1, bevel=0 if a1 - a0 == 360 else .006, cutmat='brass')
def ringband(a0=0, a1=360): return lathe('band', bezel([(.55, 7.12), (.60, 7.12), (.612, 7.20), (.612, 7.36), (.60, 7.44), (.55, 7.44)], 4, .02), 'chrome', 120, a0, a1, cutmat='brass')
def topcap(a0=0, a1=360): return lathe('cap', bezel([(.385, 11.86), (.555, 11.86), (.555, 12.10), (.50, 12.24), (.385, 12.24)], 4, .03), 'chrome', 120, a0, a1, cutmat='brass')
def clip():
    """pressed steel clip: a bent strip with raised edges and a ball end"""
    L = A([(0, .50, 12.16), (0, .74, 12.17), (0, .87, 12.02), (0, .885, 11.6), (0, .875, 10.4), (0, .85, 9.2), (0, .80, 8.55), (0, .72, 8.28), (0, .76, 8.02)]); from scipy.interpolate import CubicSpline
    u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; c = CubicSpline(u, L); t = np.linspace(0, u[-1], 90); q = c(t); d = c(t, 1); v = []; f = []; W = np.interp(t, [0, .5, 1.2, u[-1] - .3, u[-1]], [.17, .20, .215, .15, .09]); X = np.linspace(-1, 1, 15); m = 15
    for p, dd, w in zip(q, d, W):
        no = np.cross(dd, (1, 0, 0)); no /= np.linalg.norm(no); no *= -1 if no[1] < 0 else 1
        for s in X: v.append(p + A([s * w, 0, 0]) + no * (.030 * (abs(s) > .72) - .016 * (abs(s) < .5)))
        for s in X[::-1]: v.append(p + A([s * w, 0, 0]) - no * .034)
    k = 2 * m
    for i in range(len(q) - 1):
        for j in range(k): f.append((i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j))
    f += [tuple(range(k)), tuple((len(q) - 1) * k + j for j in range(k))[::-1]]; o = mesh('clip', v, f, 'chrome', .006); return o
# ---------- mechanism
def block(a0, a1, r0, r1, zb, zt, n=8, m=2):
    """a wedge between two angles and radii, bottom zb(a), top zt(a): vertices and faces"""
    T = np.linspace(a0, a1, n + 1); v = []; f = []; R = np.linspace(r0, r1, m + 1)
    for t in T:
        for r in R: v += [P(r, t, zb(t)), P(r, t, zt(t))]
    k = 2 * (m + 1); g = lambda i, j, s: i * k + 2 * j + s
    for i in range(n):
        for j in range(m): f += [(g(i, j, 0), g(i, j + 1, 0), g(i + 1, j + 1, 0), g(i + 1, j, 0)), (g(i, j, 1), g(i + 1, j, 1), g(i + 1, j + 1, 1), g(i, j + 1, 1))]
        f += [(g(i, 0, 0), g(i + 1, 0, 0), g(i + 1, 0, 1), g(i, 0, 1)), (g(i, m, 0), g(i, m, 1), g(i + 1, m, 1), g(i + 1, m, 0))]
    f += [tuple([g(0, j, 0) for j in range(m + 1)][::-1] + [g(0, j, 1) for j in range(m + 1)]), tuple([g(n, j, 0) for j in range(m + 1)] + [g(n, j, 1) for j in range(m + 1)][::-1])]; return v, f
def merge(L):
    v, f = [], []
    for a, b in L: k = len(v); v += list(a); f += [tuple(x + k for x in q) for q in b]
    return v, f
SR0, SR1, SHA = .338, .432, .390             # sleeve: inner radius, outer radius, floor of the shallow channels
def sleeve(skip=(), top=1.55):
    """guide sleeve: 8 ribs with slanted feet, joined by a collar above. deep channels are open slots"""
    s, C = mech.S, mech.CW; L = []; zt = lambda a: top; e = .0
    for q in range(4):
        b = 90 * q; f1 = lambda a, b=b: s * (a - b - C); f2 = lambda a, b=b: s * (a - b - 45 - C)
        L.append(block(b + C, b + 45 - C, SR0, SR1, f1, zt, 10)); L.append(block(b + 45 - C, b + 45 + C, SHA, SR1, f1, zt, 8, 1)); L.append(block(b + 45 + C, b + 90 - C, SR0, SR1, f2, zt, 10))
    O = []
    for i, (v, f) in enumerate(L):
        if i in skip: continue
        # the glow attribute marks the slanted foot
        O.append(mesh(f'rib{i}', v, f, 'sleeve', .0075, glow=lambda p: np.clip(1 - (p[:, 2] - .32) / .10, 0, 1)))
    O.append(lathe('collar', bezel([(SR0, top - .02), (SR1, top - .02), (SR1, top + .42), (SR0, top + .42)], 3, .012), 'sleeve', 96)); return O
def wheel(n=14):
    """the hero: stem, hub, four wings with slanted tops, skirt that sits on the refill"""
    s = mech.S; B = lathe('hub', bezel([(0, .42), (.185, .42), (.185, -.17), (.300, -.20), (.300, -.50), (.245, -.54), (.245, -.92), (.165, -.92), (.165, -.60), (0, -.60)], 4, .016), 'wheel', 96); O = [B]
    for q in range(4):
        b = 90 * q; v, f = block(b - mech.LW, b + mech.LW, .172, .424, lambda a: -.47, lambda a, b=b: s * (a - b), n, 4); O.append(mesh(f'wing{q}', v, f, 'wheel', .010, 3, glow=lambda p: np.clip((np.hypot(p[:, 0], p[:, 1]) - .295) / .02, 0, 1)))
    # one wing carries a painted stripe, so the eye can follow the turn
    b = 270; v, f = block(b - 4.6, b + 4.6, .4215, .4275, lambda a: -.41, lambda a: -.13, 6, 1); O.append(mesh('mark', v, f, 'mark', .001)); return O
def button():
    """push button: domed head, body with 8 guide ribs, crown of 8 V teeth"""
    s = mech.S; H = 2.62; B = lathe('head', bezel([(0, H + 1.10), (.22, H + 1.09), (.335, H + 1.0), (.355, H + .80), (.355, 1.05), (.320, 1.02), (.320, .16), (.206, .16), (.206, .62), (0, .62)], 5, .03), 'button', 96); O = [B]; n = 192; v = []; f = []
    for i in range(n):
        a = i * 360 / n; z = float(mech.crown(a)); v += [P(.212, a, z), P(.322, a, z), P(.322, a, .22), P(.212, a, .22)]
    for i in range(n):
        j = (i + 1) % n
        for q in range(4): f.append((4 * i + q, 4 * j + q, 4 * j + (q + 1) % 4, 4 * i + (q + 1) % 4))
    O.append(mesh('crown', v, f, 'button', .005, 2, ang=30))
    for q in range(8): v, f = block(q * 45 - 7, q * 45 + 7, .30, .383, lambda a: .20, lambda a: .74, 5, 1); O.append(mesh(f'key{q}', v, f, 'button', .010))
    return O
def refill(ink=.955):
    """plastic tube with ink, crimp ears the spring pushes on, brass tip, steel ball. z = 0 at the ball's lowest point"""
    zt = RL + mech.REST - .60 + 0; O = []; T = 8.98; O.append(lathe('tube', bezel([(.112, 1.62), (.160, 1.62), (.160, T), (.112, T)], 3, .01), 'tube', 48)); O.append(lathe('ink', [(0, 1.50), (.108, 1.50), (.108, T * ink), (.07, T * ink - .05), (0, T * ink - .08)], 'ink', 40, closed=False)); O.append(lathe('ears', bezel([(.150, 3.02), (.262, 3.05), (.270, 3.12), (.262, 3.20), (.150, 3.26)], 4, .02), 'sleeve', 48))
    O.append(lathe('tip', bezel([(0, 1.80), (.108, 1.80), (.108, 1.62), (.162, 1.60), (.162, 1.42), (.115, 1.30), (.112, .52), (.088, .44), (.078, .20), (.045, .040), (.036, .034), (0, .06)], 4, .012), 'brass', 72)); b = lathe('ball', [(.0375 * math.sin(x), .0375 - .0375 * math.cos(x)) for x in np.linspace(0, math.pi, 25)], 'ball', 48, closed=False); O.append(b); return O
class Spring:
    """steel wire, ground closed ends; set(z0, z1) rebuilds it between two heights"""
    def __init__(s, turns=13.5, r=.226, w=.026, n=640, k=12): s.t, s.r, s.w, s.n, s.k = turns, r, w, n, k; v, f = s.geo(1.0, 2.0); s.o = mesh('spring', v, f, 'spring', rest=v); s.o.data.shade_smooth()
    def geo(s, z0, z1):
        u = np.linspace(0, 1, s.n); a = 2 * np.pi * s.t * u; c = 1.3 / s.t; q = np.clip((u - c) / (1 - 2 * c), 0, 1); d = 2 * s.w * 1.02; e = d * 1.3; z = z0 + s.w + np.minimum(u, c) / c * e + q * (z1 - z0 - 2 * s.w - 2 * e) + np.clip((u - 1 + c) / c, 0, 1) * e
        p = np.stack([s.r * np.cos(a), s.r * np.sin(a), z], 1); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n1 = np.stack([np.cos(a), np.sin(a), 0 * a], 1); n2 = np.cross(t, n1); th = np.arange(s.k) * 2 * np.pi / s.k
        v = (p[:, None] + s.w * (np.cos(th)[None, :, None] * n1[:, None] + np.sin(th)[None, :, None] * n2[:, None])).reshape(-1, 3); k = s.k; f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(s.n - 1) for j in range(k)] + [tuple(range(k))[::-1], tuple((s.n - 1) * k + j for j in range(k))]; return v, f
    def set(s, z0, z1): v, _ = s.geo(z0, z1); s.o.data.vertices.foreach_set('co', v.astype(np.float32).ravel()); s.o.data.update()
def empty(name, L, parent=None):
    e = D.objects.new(name, None); look.S.collection.objects.link(e)
    for o in L: o.parent = e
    if parent: e.parent = parent
    return e
CUT = (-158, -22)                            # the window: this part of the barrel is taken away (camera side)
class Pen:
    """whole pen. cut=True leaves the window open. state(angle, wheel z, button z) puts every moving part in place"""
    LIFT = .18                               # ball sits this far inside the nose when the pen is closed
    def __init__(s, cut=False, front=False, ribs=(), clip_=True):
        a0, a1 = (CUT[1], CUT[0] + 360) if cut else (0, 360); s.root = empty('pen', []); s.shell = shell(a0, a1); s.nose = nose(a0, a1); s.grip = grips(a0, a1); s.cap = topcap(); s.fixed = [s.shell, s.nose, s.grip, s.cap]
        s.sl = empty('sl', sleeve(ribs), s.root); s.sl.location.z = RL
        if clip_: s.fixed.append(clip())
        s.fixed.append(ringband(a0, a1))
        for o in s.fixed: o.parent = s.root
        s.wh = empty('wh', wheel(), s.root); s.bt = empty('bt', button(), s.root); s.rf = empty('rf', refill(), s.root); s.sp = Spring(); s.sp.o.parent = s.root; s.front = None
        if front: s.front = empty('front', [shell(CUT[0], CUT[1], name='f1'), grips(CUT[0], CUT[1]), nose(CUT[0], CUT[1]), ringband(CUT[0], CUT[1])], s.root)
        s.state(0, mech.REST, mech.REST)
    def state(s, f, z, b):
        s.wh.location.z = RL + z; s.wh.rotation_euler.z = math.radians(f); s.bt.location.z = RL + b; s.rf.location.z = s.LIFT + z - mech.REST; s.sp.set(.965, 3.03 + s.LIFT + z - mech.REST); s.now = (f, z, b)
