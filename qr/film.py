# "how does a QR code work": all shots.   python3 film.py OUTDIR WIDTH SAMPLES JOB/NJOBS "shots" [still]
# still = one key frame per shot (name@share for others); otherwise every frame at 30 fps, frames split over the jobs by cost
from base import *; import time; D_ = bpy.data
EN = ui.EN; W_ = json.load(open(D0 + '/words.json')); HEAD = .10; _w = [x[2].strip('.,?!') for x in W_]; SPL = W_[_w.index('וכל')][0] - .06          # English: the same pictures at the same times, only the parts with words in them are rendered again
T = lambda v: v + HEAD
def at(w, k=0, end=False): i = [i for i, x in enumerate(_w) if x == w][k]; return T(W_[i][1 if end else 0])
A0 = lambda w, k=0: at(w, k) - .07
S_ = [('s01', 0), ('s02', A0('אבל')), ('s03', A0('כי')), ('s04', A0('הם', 0)), ('s05', A0('הממציא')), ('s06', A0('וחיפש')), ('s07', A0('ולמה')), ('s08', A0('לפי')), ('s09', T(SPL)), ('s10', A0('וביחד')), ('s11', A0('אבל', 1)), ('s12', A0('תקראו')), ('s13', A0('גם')), ('s14', A0('כי', 1)), ('s15', A0('אז', 1)), ('s16', A0('נוכלים')), ('s17', A0('אז', 2)), ('s18', A0('קוד', 2))]
END = at('תקלפו', end=True) + .55; SHOTS = [(n, a, S_[i + 1][1] if i + 1 < len(S_) else END) for i, (n, a) in enumerate(S_)]; TR = json.load(open(D0 + '/trial.json')) if os.path.exists(D0 + '/trial.json') else [[0, 3.4, '-']]; TR0 = math.ceil(END) + 1; SHOTS.append(('s00', TR0, TR0 + TR[-1][1] + .12)); STILL = dict(s00=.6, s01=.93, s02=.62, s03=.60, s04=.72, s05=.6, s06=.75, s07=.55, s08=.7, s09=.8, s10=.8, s11=.6, s12=.35, s13=.6, s14=.45, s15=.8, s16=.6, s17=.6, s18=.5); COST = dict(s01=60, s02=46, s03=44, s04=42, s05=50, s06=62, s07=52, s08=45, s09=50, s10=56, s11=54, s12=48, s13=54, s14=52, s15=50, s16=46, s17=45, s18=50, s00=50) if not EN else dict(s01=16, s02=17, s05=50, s06=62, s10=56, s12=20, s15=18, s16=24, s17=17, s18=24, s00=24)
LZ, LW, LY = 14.6, 14.0, -.10                           # the label on the parcel
_code = None
def code_pic(torn, note=0.0, key='main'):
    """the code as the phone sees it"""
    global _code
    a = kit.lab_im(key); g = tex.flat(a, False, n=512); im = np.dstack([(g * np.array(c))[..., None] if False else g * c * 255 for c in (.98, .93, .84)]).astype(np.uint8); al = np.full(g.shape, 255, np.uint8); q = a[::max(1, len(a) // 512), ::max(1, len(a) // 512)]
    if torn: al[q[..., 1] > 0] = 0; w = (q[..., 1] > -.55) & (q[..., 1] <= 0); im[w] = (228, 222, 210)
    I = Image.fromarray(np.dstack([im, al]))
    if note > 0: n = I.width; s = int(n * 9.6 / tex.S); ImageDraw.Draw(I).rectangle((int(n * 2.2 / tex.S), int(n * 2.2 / tex.S) - int((1 - note) * n * .5), int(n * 2.2 / tex.S) + s, int(n * 2.2 / tex.S) + s - int((1 - note) * n * .5)), fill=(222, 172, 40, 255))
    return I
def screen(img): kit.im_color('scr', np.asarray(img.convert('RGB'), np.float32) / 255)
def phone_ui(code, t, ok=-1, bad=-1, word='Gotcha!' if ui.EN else 'נתפסת!', jig=1.0, search=True):
    """ok / bad: seconds since the answer (negative = still looking)"""
    j = lambda k: jig * 5 * math.sin(3.1 * t + k); cx, cy, r = 270, 230, 172; q = [(cx - r + j(1), cy - r + j(2)), (cx + r + j(2), cy - r + 4 + j(3)), (cx + r - 3 + j(1), cy + r + j(4)), (cx - r + j(3), cy + r + j(2))]; im = ui.view(code, q); d = ImageDraw.Draw(im); d.rectangle((520, 0, 1000, 460), fill=(20, 21, 24))
    if ok >= 0: k = eout(ok / .16); e = 14 + 26 * (1 - k); ui.brackets(d, [(q[0][0] - e, q[0][1] - e), (q[1][0] + e, q[1][1] - e), (q[2][0] + e, q[2][1] + e), (q[3][0] - e, q[3][1] + e)], ui.GRN, 12); ui.tick(d, 760, 165, max(2, 92 * (k + .18 * math.sin(math.pi * min(1, ok / .3)))));
    elif bad >= 0: im.paste(Image.blend(im, Image.new('RGB', im.size, (10, 10, 12)), .45).crop((0, 0, 520, 460)), (0, 0)); d = ImageDraw.Draw(im); k = eout(bad / .16); ui.cross(d, 760 + 14 * math.sin(42 * bad) * math.exp(-6 * bad), 165, max(2, 92 * k))
    if ok >= 0: ui.he(d, word, (760, 350), 84, (255, 255, 255))
    elif bad >= 0: ui.he(d, 'No code' if ui.EN else 'לא רואה קוד', (760, 350), 66, (255, 255, 255))
    if ok < 0:
        e = 30 + 22 * math.sin(6 * t) if bad >= 0 else 24 + 12 * math.sin(7 * t); c = ui.YEL if bad < 0 else (150, 150, 155); ui.brackets(d, [(q[0][0] - e, q[0][1] - e), (q[1][0] + e, q[1][1] - e), (q[2][0] + e, q[2][1] + e), (q[3][0] - e, q[3][1] + e)], c, 9)
        if bad < 0: ui.he(d, 'Scanning' if ui.EN else 'סורק', (760, 350), 72, (200, 200, 205)); a = t * 7; [d.ellipse((760 + 62 * math.cos(a + i * .7) - 9, 165 + 62 * math.sin(a + i * .7) - 9, 760 + 62 * math.cos(a + i * .7) + 9, 165 + 62 * math.sin(a + i * .7) + 9), fill=(int(90 + 18 * i),) * 3) for i in range(9)]
    screen(im)
class Desk:
    def sweep(s, t, a, b):
        """the phone's search light: a thin bar of light that runs down the label and back"""
        u = (t - a) / (b - a); on = 0 < u < 1; q = 2 * u if u < .5 else 2 - 2 * u; s.sw.data.energy = 260 * min(1, 9 * u, 9 * (1 - u)) if on else 0; s.sw.location = (0, -1.9, 21.6 - 14 * ease(q)); s.sw.rotation_euler = (math.radians(90), 0, 0)
    """parcel with the label, phone in its block in front of it"""
    def __init__(s, sticker=False):
        world.table(); lights(.92, 1.15, .7, c=(0, -2, 11)); s.box = parcel(); s.sw = look.area((0, -3, 30), (0, 0, 30), 15, 0, (1, .93, .72), 100, .35); s.L = Label(LW); face(s.L.root, (0, LY, LZ)); s.ph = phone(); s.pm = Matrix.Translation((0, -5.6, 5.2)) @ Matrix.Rotation(math.radians(-14), 4, 'X'); s.ph.matrix_world = s.pm; s.bk = world.box('blk', (0, -5.3, .75), (9.5, 4.6, 1.5), 'woodp', .14); look.area((-3, -16, 16), (0, 0, 12), 5, 260, (1, .9, .78))
    LM = property(lambda s: s.L.root.matrix_world)
def torn_pull(u, swing=0.0):
    """where the loose corner is: u = 0 on the parcel, 1 = well off, in the hand"""
    c = Matrix.Translation((7, -7, 0)); return Matrix.Translation((1.0 * u + 9 * max(0, u - 1), -1.2 * u - 6 * max(0, u - 1), 3.4 * u + 7 * max(0, u - 1))) @ c @ Euler((math.radians(-34 * u + swing), math.radians(-38 * u), math.radians(-12 * u + .6 * swing))).to_matrix().to_4x4() @ c.inverted()
class s01(Desk):
    """the corner is ripped off; back: the phone still reads it"""
    def __init__(s): super().__init__(); s.h = Pinch()
    def frame(s, t, d):
        r0, r1 = .10, .62; u = min(1, max(0, (t - r0) / (r1 - r0))); f = -18 + 36 * (u ** 1.35) + 1.2 * math.sin(40 * t) * (0 < u < 1); g = .40 + .60 * ease((t - r0) / .55) + .9 * ease((t - r1) / .75); P = torn_pull(g, 8 * math.sin(9 * t) * math.exp(-2.2 * max(0, t - r1)) * (t > r1)); s.L.rip(max(f, -17.0 + 3 * ease(t / .1)), P, curl=.7 * (1 - .5 * ease((t - r1) / .4))); s.L.b.o.hide_render = t > 1.30; [setattr(o, 'hide_render', True) for o in s.h.kids if t > 1.30]; p = s.LM @ (P @ Vector((6.15, -6.15, .05))); s.h.pose(p, (-.5, .3, .8), (.7, .7, .2))
        k = at('נסרק') + .10; s.sweep(t, 1.36, k); phone_ui(code_pic(u > .5), t, t - k); e = ease((t - .72) / .62); s.ph.matrix_world = Matrix.Translation(((1 - e) * 24, -9 * (1 - e), 1.2 * (1 - e) + .10 * math.sin(math.pi * min(1, max(0, (t - 1.28) / .16))))) @ s.pm; s.bk.location.x = 24 * (1 - ease((t - .55) / .5))
        cam([(0, V(8.5, -23, 12.6), V(3.9, 0, 9.9), 50), (.62, V(7.6, -23.5, 13.4), V(3.4, 0, 10.6), 50), (1.55, V(-3.0, -47, 23), V(.0, -2, 7.4), 47), (d, V(-1.6, -44.0, 21.4), V(0, -2, 7.6), 47)], t, focus=V(*(np.array(p) if t < .7 else (0, -2, 11))), blur=.62 < t < 1.5, sh=.02)
class s02(Desk):
    """a small paper note over one corner square: the phone goes blind"""
    def __init__(s):
        super().__init__(); s.L.b.o.hide_render = True; s.nt = Sheet('note', 4.9, 'sticky', 60); s.h = Point((.74, .42, .46), (.10, -.86, .44), (0, 1, 0), 'l'); s.kd = np.array(s.LM.inverted() @ Vector((0, 0, 0)))
    def frame(s, t, d):
        k = at('פינה', 1) - S('s02'); u = ease((t - (k - .55)) / .50); off = ease((t - k - .55) / .5); c = s.L.finder(0) + V(.05, -.05, 0); s.L.rip(30, torn_pull(1)); w = 1 - u; lift = 1 - ease((t - k) / .22)
        tw = ease((t - at('למה') + S('s02')) / .4)
        def fn(p, uv): b = np.clip((.95 - uv[:, 1]) / .95, 0, 1); q = p.copy(); q[:, 2] = .10 + b ** 2 * (2.1 * lift + .42 + .10 * math.sin(4.2 * t)) + .02 * np.sin(p[:, 0] * 2); q[:, 1] += b ** 2 * (.7 * lift + .06); q[:, :2] += c[:2]; q += np.array([-3.5 * w, 4.5 * w, 8.5 * w]); return q
        s.nt.shape(fn); s.nt.o.matrix_world = s.LM; pr = s.LM @ Vector(tuple(c + V(-.2, 1.35 - .8 * ease((t - k) / .35) * (1 - off), .16) + V(-3.5 * w - 7 * off, 4.5 * w + 6 * off, 8.5 * w + 7 * off))); s.h.put(pr)
        b = at('לא') - S('s02') + .02; s.sweep(t, k + .18, b); phone_ui(code_pic(True, u), t + 3, t + .8 if t < k - .34 else -1, t - b)
        cam([(0, V(-1.6, -44.0, 21.4), V(0, -2, 7.6), 47), (k, V(-3.4, -42.5, 22), V(-.4, -2, 7.9), 47), (at('כלום') - S('s02') + .2, V(-2.6, -42, 20.5), V(-.1, -2, 7.5), 47), (d, V(-6.5, -25, 21), V(-3.0, 0, 15.2), 47)], t, focus=V(-2, -1, 13), sh=.02)
class Board:
    """the code as wooden cubes on its sheet, on the table"""
    U = .92
    def __init__(s, mat=None, sel=None, w=27.5):
        world.table(); [setattr(o, 'location', o.location + Vector((0, -13, 0))) for o in list(D.objects) if o.type == 'MESH' and o.name != 'Sphere' and o.dimensions.x < 400]; paints(); s.c = board(w); s.c.location.z = .30; s.z0 = .55; s.B = Blocks(sel, mat, s.U, tall=lambda r, c: 3.0 if fin(r, c) >= 0 else .92); lights(c=(0, 0, 1), k=1.0); s.K = list(s.B.ob); s.d = {k: float(np.hypot(*(s.B.pos(*k)[:2]))) for k in s.K}
    def all(s, fz):
        for k in s.K: s.B.set(k, **fz(k))
FL = -.74                                                # a cube sunk into the sheet: only its top shows, like print
class s03(Board):
    """three big squares grow out of the print, everything else sinks"""
    def frame(s, t, d):
        a = [at('בפינות') - S('s03') + .02, at('שלושה') - S('s03') - .06, at('ריבועים') - S('s03') - .08]; q = at('שבכלל') - S('s03') - .05; hp = at('להודעה') - S('s03') + .02
        def f(k):
            i = fin(*k)
            if i >= 0: r, c = k; m = max(abs(r - (3 if i < 2 else 21)), abs(c - (21 if i == 1 else 3))); u = t - a[i] - .035 * (3 - m); return dict(z=s.z0 - 2.82 * s.U + (1.85 + (.35 if m < 2 else 0)) * (ease(u / .30) + .16 * math.sin(min(1, max(0, (u - .22) / .30)) * math.pi)) + .62 * math.sin(min(1, max(0, (t - hp - .19 * i) / .30)) * math.pi))
            w = .10 * math.sin(3 * t + k[0] * .6 + k[1] * .4) * (1 - ease((t - q) / .3)); return dict(z=s.z0 + FL * s.U + .22 + w + (-.36) * ease((t - q - .012 * s.d[k]) / .35))
        s.all(f); cam([(0, V(-3, -36, 40), V(0, .2, -3.4), 43), (q, V(-13, -41, 32.5), V(-.6, 0, -1.8), 43), (d, V(-18.5, -39.5, 31.5), V(-2.0, .3, -1.4), 42)], t, focus=V(-2, -4, 1.5), fstop=4, sh=.02)
class s04(Board):
    """the phone looks for them: a frame snaps around each one"""
    def __init__(s): super().__init__(); s.ph = phone(); s.br = [bracket(i, s.U) for i in range(3)]; s.lt = look.area((0, 0, 9), (0, 0, 0), .8, 1500, (1, .90, .72), 40); s.bm = beam()
    def frame(s, t, d):
        s.all(lambda k: dict(z=s.z0 + FL * s.U - .14) if fin(*k) < 0 else dict(z=s.z0 - 2.82 * s.U + 1.85 + (.35 if max(abs(k[0] - (3 if fin(*k) < 2 else 21)), abs(k[1] - (21 if fin(*k) == 1 else 3))) < 2 else 0)))
        w = [at('הסימן') - S('s04') - .02, at('שהטלפון') - S('s04') + .05, at('מחפש') - S('s04') + .02]; X = keys([(-.2, V(-20, 13, 0)), (w[0], V(-9, 9, 0)), (w[1], V(8.4, 8.6, 0)), (w[2], V(-7.6, -7.4, 0)), (d + .3, V(-1, 0, 0))], t)[0] * s.U; hz = 16.5 + .3 * math.sin(3 * t)
        s.ph.matrix_world = Matrix.Translation((X[0] * .55 + 3.2, X[1] * .4 + 1.5, hz)) @ Matrix.Rotation(math.radians(6 * math.sin(2.2 * t) - .8 * X[0]), 4, 'Y') @ Matrix.Rotation(math.radians(-122), 4, 'X'); P = s.ph.matrix_world @ Vector((-4.4, .6, .4)); g = Vector((X[0], X[1], s.z0 + 1.8)); q = (g - P).to_track_quat('-Z', 'Y'); s.lt.location = P + (g - P).normalized() * .3; s.lt.rotation_euler = q.to_euler(); s.bm.matrix_world = Matrix.Translation(P) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((4.6, 4.6, (g - P).length, 1))
        for i, b in enumerate(s.br): u = t - w[i]; e = eout(u / .16); g = 1 + .75 * (1 - e) - .07 * math.sin(min(1, max(0, (u - .14) / .22)) * math.pi); c = b['c']; b.matrix_world = Matrix.Translation((c[0], c[1], s.z0 + .35 + 5 * (1 - e))) @ Matrix.Rotation(.7 * (1 - e), 4, 'Z') @ Matrix.Scale(g * s.U, 4); [setattr(o, 'hide_render', u < 0) for o in b.children]
        cam([(0, V(-17, -44, 27), V(-.8, 0, 3.6), 42), (d, V(-5, -47, 29), V(0, 0, 3.4), 42)], t, focus=V(-3, -3, 2), fstop=4.5, sh=.02)
def shot(n): return next(s for s in SHOTS if s[0] == n)
def S(n): return shot(n)[1]
def main():
    O, WD, SMP, job, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5].split() or ([s[0] for s in SHOTS] if not EN else 's01 s02 s05 s06 s10 s12 s15 s16 s17 s18 s00'.split()); still = len(sys.argv) > 6; os.makedirs(O, exist_ok=True); k, n = map(int, job.split('/')); LIM = float(os.environ.get('LIMIT', 999)); STEP = int(os.environ.get('STEP', 1)); todo = []
    for nm in names:
        nm, *rg = nm.split(':'); nm, *a_ = nm.split('@'); s = shot(nm); f0, f1 = round(s[1] * FPS), round(min(s[2], LIM) * FPS)
        if rg: a, b = map(int, rg[0].split('-')); f0, f1 = max(f0, a), min(f1, b + 1)
        if still: u = float(a_[0]) if a_ else STILL[nm]; todo.append((nm, f0 + round((f1 - f0 - 1) * u), f'{nm}{"_" + a_[0] if a_ else ""}.png'))
        else: todo += [(nm, f, f'f{f:04d}.png') for f in range(f0, f1) if f % STEP == 0]
    if still: todo = todo[k::n]
    else: cw = np.cumsum([COST.get(x[0], 30) for x in todo]); todo = [x for x, w in zip(todo, cw) if min(n - 1, int((w - .5) / cw[-1] * n)) == k]
    cur = None
    for nm, f, fn in todo:
        if os.path.exists(f'{O}/{fn}') and os.environ.get('SKIP'): continue
        if nm != cur: SH = begin(ALL[nm], WD, SMP); cur = nm
        s = shot(nm); t0 = time.time(); r = look.S.render; r.use_motion_blur = False; SH.frame(f / FPS - s[1], s[2] - s[1])
        if not EN: look.render(f'{O}/{fn}'); print(nm, f, f'{time.time() - t0:.1f}s', flush=True); continue
        w, h = r.resolution_x, r.resolution_y; r.use_border = r.use_crop_to_border = True
        for x0, y0, x1, y1 in patches(nm, SH, w, h): r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / w, x1 / w, 1 - y1 / h, 1 - y0 / h; t0 = time.time(); look.render(f'{O}/{fn[:-4]}_{x0}_{y0}.png'); print(nm, f, (x0, y0, x1, y1), f'{time.time() - t0:.1f}s', flush=True)
def patches(nm, SH, w, h):
    """the rectangles of the picture that hold words, in pixels from the top left"""
    from bpy_extras.object_utils import world_to_camera_view as wc; bpy.context.view_layer.update(); cam_ = look.S.camera
    def rect(P, m):
        q = np.array([wc(look.S, cam_, Vector(p)) for p in P])
        if (q[:, 2] <= 0).any(): return (0, 0, w, h)
        x0, x1, y0, y1 = q[:, 0].min() * w - m, q[:, 0].max() * w + m, (1 - q[:, 1].max()) * h - m, (1 - q[:, 1].min()) * h + m; x0, y0, x1, y1 = (int(max(0, x0)) // 8 * 8, int(max(0, y0)) // 8 * 8, min(w, (int(max(0, x1)) // 8 + 1) * 8), min(h, (int(max(0, y1)) // 8 + 1) * 8)); return (x0, y0, x1, y1) if x1 - x0 > 16 and y1 - y0 > 16 else None
    kids = lambda o: [o] + [q for c in o.children for q in kids(c)]; box = lambda *O: [o.matrix_world @ Vector(c) for q in O for o in kids(q) if o.type == 'MESH' for c in o.bound_box]; flat = lambda x, y, z0, z1: [(s * x, y, z) for s in (-1, 1) for z in (z0, z1)]; R = []; k = w / 1080
    if nm in ('s05', 's06', 's10'): return [(0, 0, w, h)]
    if nm in ('s01', 's02', 's15', 's16', 's17'): R.append(rect(box(SH.ph), 14 * k))
    if nm in ('s16', 's18', 's00'): R += [rect(flat(9.2, -.1, 21.2, 25.4), 16 * k), rect(flat(6.4, -.1, 2.6, 5.4), 16 * k)]
    if nm == 's12': R.append(rect(box(*[o for o in D_.objects if o.type == 'MESH' and o.name.split('.')[0] in SH.words]), 26 * k))
    R = [r for r in R if r]
    for i in range(len(R)):          # patches that touch become one
        for j in range(i):
            if R[i] and R[j] and R[i][0] < R[j][2] and R[j][0] < R[i][2] and R[i][1] < R[j][3] and R[j][1] < R[i][3]: R[j] = tuple(f(a, b) for f, a, b in zip((min, min, max, max), R[i], R[j])); R[i] = None
    return [r for r in R if r]
import scenes2
ALL = {n: globals().get(n) or getattr(scenes2, n) for n, *_ in SHOTS}
if __name__ == '__main__': print(' '.join(f'{n}:{a:.2f}' for n, a, b in SHOTS), f'end {END:.2f}'); main()
