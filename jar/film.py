# "the jar that sweats": all shots.   python3 film.py OUTDIR WIDTH SAMPLES JOB/NJOBS "shots" [still]      env STEP FRM LIMIT THR EXPO
import os, sys, time
R1 = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); JD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [R1 + '/pigeon']
import film as PF; from film import *; REG.clear(); PF.SHOTS.clear(); sys.path.insert(1, JD)
from desert import *; import desert as DS; from times import S as TIMES, rel
FACE = lambda *k: {**{q: 0 for d_ in (hface.SCARED, hface.SURPRISE, hface.FOCUS, hface.SMILE, hface.BLINK) for q in d_}, **{a: b for d_ in k for a, b in d_.items()}}
SQUINT = FACE(dict(eyeSquintLeft=.7, eyeSquintRight=.7, browDownLeft=.45, browDownRight=.45, mouthStretchLeft=.12, mouthStretchRight=.12)); HAPPY = FACE(hface.SMILE, dict(browInnerUp=.35)); BL = lambda f: {**f, 'eyeBlinkLeft': 1, 'eyeBlinkRight': 1}
UP, DN = Vector((0, 0, 1)), Vector((0, 0, -1))
def dirv(az, el): a, e = math.radians(az), math.radians(el); return (math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))
def put(O, p, R=None):
    m = Matrix.Translation(Vector(p)) @ (R or Matrix()).to_4x4()
    for o in O: o.matrix_world = m
class Heat(Shot):
    """the camp: gravel plain, awning, jar on its stand"""
    haze = HOT; expo = -.42; sa, se = 212, 47; tent = (1.7, 1.7, 0)
    def camp(s, jar=True, tent=True, av=(), man=False, **k):
        s.sd = dirv(s.sa, s.se); s.F, s.sun = desert(s.sa, s.se, avoid=[(0, 0, .45), *av], **k); claymat(); watermat(L=s.sd); woodmats(); clothmat()
        if tent: s.aw = Awning(s.tent, 3.6, 2.7, (2.35, 1.8), 14, zf=h1)
        if jar: s.st = stand(); s.J = Jar(**(jar if isinstance(jar, dict) else {})); s.J.o.location = (0, 0, .43)
        if man: robemats(); sandrobe()
def sandrobe():
    """bleached linen for the desert: cream, with a faint sun-yellow and dusty hem"""
    scan('linen', 'Fabric085', .16, 'rest', tint=(2.5, 2.2, 1.75), sat=.12, bump=1.0, dist=.004, dirt=(.36, .24, .14), dk=.45, dsc=.8, sheen=.1); scan('rope', 'Fabric086', .03, 'rest', tint=(.9, .22, .10), sat=.5, bump=1, dist=.002)
def man(loc, yaw):
    """our man in the pale robe. the arms under the sleeves are not drawn, so no skin ever shows through the cloth"""
    g = Guy('dman', (*loc, h1(*loc)), yaw); robe(g, 'linen')
    if 'under' not in M: scan('under', 'Fabric085', .16, 'obj', tint=(2.2, 1.9, 1.5), sat=.12, bump=1.0, dist=.004, dirt=(.36, .24, .14), dk=.45, dsc=.8)          # a shirt of the same linen: nothing but cloth can show in the neck gap or through a seam
    o = next(q for q in g.rig.children_recursive if q.type == 'MESH' and q.name.endswith('.body')); P, W = [], []; gn = {q.index: q.name for q in o.vertex_groups}; o.data.materials.append(M['under']); k = len(o.data.materials) - 1; b = g.rig.data.bones; hid = np.zeros(len(o.data.vertices), bool); iv = g.rig.matrix_world.inverted() @ o.matrix_world
    for v in o.data.vertices:
        if not v.groups: continue
        q = gn[max(v.groups, key=lambda e: e.weight * (gn[e.group] in b)).group]
        if q.startswith(('upperarm', 'clavicle', 'spine', 'pelvis', 'thigh', 'calf')): hid[v.index] = True
        elif q.startswith('lowerarm'): d = b['lowerarm_' + q[-1]]; u = (iv @ v.co - d.head_local).dot(d.tail_local - d.head_local) / d.length ** 2; hid[v.index] = u < .62
    for f in o.data.polygons:
        if all(hid[i] for i in f.vertices): f.material_index = k
    for m_ in o.modifiers:
        if m_.name == 'Hide covered': m_.show_render = m_.show_viewport = False
    for o in g.rig.children_recursive:
        if o.name.endswith('_hair'): o.hide_render = False
        if 'casualsuit' in o.name: o.hide_render = False; o.data.materials.clear(); o.data.materials.append(M['under'])
    return g
@shot
class s01(Heat):
    """drops are pushed out of dry clay, then the camera shoots back: a jar in the middle of a burning desert"""
    def build(s):
        s.camp(jar=dict(nt=860, nz=760, focus=(-math.pi / 2 + .05, .42, .285, .085))); s.sw = Sweat(s.J, 5200, r=(.0008, .0046), loc=(0, 0, .43), t0=(-3, 1.0), runs=[(-1.62, .335, .30, .16, .0036), (-1.40, .300, .62, .12, .0030), (-1.72, .272, .05, .10, .0028), (-1.50, .245, .85, .13, .0033), (-1.30, .345, 1.0, .10, .003), (-1.95, .33, .2, .11, .003), (-1.1, .30, -.8, .08, .003), (-2.2, .27, -.5, .07, .003), (-.9, .33, .4, .09, .003), (-2.5, .32, .3, .09, .003)])
        l = area((-.30, -.80, 1.20), (0, -.23, .70), .16, 1.6, (1, .95, .88)); l.data.shape = 'DISK'; area((-1.6, -2.2, 1.0), (0, 0, .7), 1.2, 16, (1.0, .74, .50))
    def frame(s, t, d):
        s.set(t); s.sw.frame(t); s.aw.frame(t); k = [(0, V(.075, -.375, .735), V(.0, -.232, .715), 58), (1.42, V(.045, -.40, .715), V(.0, -.232, .700), 58), (2.05, V(-.40, -1.80, .90), V(.14, .5, .82), 32), (d, V(-.78, -1.98, .95), V(.22, .5, .85), 32)]; kcam(k, t, focus=(0, -.234, .705) if t < 1.62 else (0, -.15, .75), fstop=9 if t < 1.5 else 11, shake=.0006 if t < 1.5 else .004, blur=1.42 < t < 2.0)
def bench(nk=90, nm=60):
    """a flat boulder used as a table"""
    v, f = rock(21, nk, nm); v = v * (.62, .44, .36); v[:, 2] = np.where(v[:, 2] > .16, .16 + (v[:, 2] - .16) * .10, v[:, 2]); v = v + .008 * fb3(v * 14, 4)[:, None] * v / .3; return poly('bench', v, f, 'stoneB')
def stoneb(): scan('stoneB', 'coast_sand_rocks_02', .55, 'rest', tint=(1.60, 1.02, .64), sat=.15, val=1.05, bump=1.0, dist=.012, dirt=(.24, .12, .065), dk=.4)
class Crate:
    """crate full of eggplants, everything moves with it"""
    def __init__(s, n=9, seed=1):
        s.O = crate(); g = np.random.default_rng(seed); s.E = []; P = [(-.155, -.055, .055, 82, 20), (-.05, -.06, .054, 86, -14), (.06, -.05, .056, 84, 12), (.16, -.055, .055, 80, -8), (-.10, .065, .058, -84, 10), (.02, .07, .056, -80, -10), (.13, .065, .057, -86, 16), (-.115, .0, .128, 88, 70), (.10, -.005, .130, 87, -62), (-.005, -.015, .150, 78, 35)][:n]
        for i, (x, y, z, rx, rz) in enumerate(P): e = Egg(i + seed, L=.172 + .02 * g.random(), R=.040 + .005 * g.random(), nt=90, nz=100, bend=.008 + .02 * g.random()); R = rot(0, 0, rz) @ rot(rx, 0, 0); e.m0 = Matrix.Translation((x, y, z)) @ Matrix(R.tolist()).to_4x4() @ Matrix.Translation((0, 0, -e.L * .42)); s.E.append(e)
        s.put(V(0, 0, 0))
    def put(s, p, R=None):
        m = Matrix.Translation(Vector(p)) @ (R or Matrix()).to_4x4()
        for o in s.O: o.matrix_world = m
        for e in s.E:
            for o in e.ob: o.matrix_world = m @ e.m0
@shot
class s02(Heat):
    """a man in a pale robe sets a crate of eggplants down on a flat rock, straightens up and wipes his forehead"""
    B = V(-.95, .10, 0)
    def build(s):
        x, y, _ = s.B; s.tent = (2.45, 2.1, 0); s.camp(man=True, av=[(x, y, .8), (x, y + .8, .5)]); stoneb(); s.bn = bench(); s.bn.location = (x, y, .155); s.top = .155 + .165; g = s.g = man((x, y + .62), 0); w = g.w; s.cr = Crate(); lf, fw = g.d((1, 0, 0)), g.d((0, -1, 0)); zc = s.top - .62 * 0
        T0 = rel('s02', 'במדבר') + .05; s.t0 = T0; zt = s.top + .012; a0 = dict(spine_01=(-3, 0, 0), spine_02=(-2, 0, 0)); a1 = dict(spine_01=(26, 0, 0), spine_02=(20, 0, 0), spine_03=(10, 0, 0), neck_01=(6, 0, 0), head=(4, 0, 0)); a2 = dict(spine_01=(-5, 0, 0), spine_02=(-4, 0, 0), spine_03=(0, 0, 6), head=(6, 0, 4)); g.pose([(0, a0, (0, .0, -.02)), (T0, a1, (0, .16, -.22)), (T0 + .22, a1, (0, .16, -.22)), (T0 + .85, a2, (0, .04, 0)), (2.7, a2, (0, .04, 0))]); look.S.frame_set(int(1 + 30 * (T0 + .9))); bpy.context.view_layer.update(); fh = Vector(g.pt('head')) + g.d((0, -.135, .095)); bk = g.d((0, 1, 0)); look.S.frame_set(1)
        s.c0, s.c1 = V(x, y + .22, h1(x, y) + 1.00), V(x, y + .02, zt); H_ = []
        for sd, k in (('l', 1), ('r', -1)):
            hk = lambda c: Vector((c[0] + k * .275, c[1] + .115, c[2] + .085)); el = lambda z, q=.45: Vector((x + k * .62, y + .95, z)); K_ = [(0, hk(s.c0), fw * .9 + DN * .25, -lf * k + UP * .35, el(.95)), (T0, hk(s.c1), fw * .85 + DN * .4, -lf * k + UP * .35, el(.95)), (T0 + .14, hk(s.c1) + Vector((k * .03, .02, .02)), fw * .85 + DN * .4, -lf * k, el(.95))]
            if sd == 'r': K_ += [(T0 + .50, w((-.36, -.22, 1.30)), UP * .8 + lf * .3, bk, w((-.72, .0, 1.20))), (T0 + .84, fh - lf * .075 + g.d((0, -.030, .010)), lf + UP * .05 + bk * .12, bk, w((-.80, .02, 1.52))), (T0 + 1.45, fh - lf * .175 + g.d((0, -.012, .0)), lf + UP * .05 + bk * .25, bk, w((-.84, .06, 1.48))), (2.7, w((-.33, -.20, 1.42)), lf * .5 + UP * .6, bk, w((-.72, .0, 1.25)))]
            else: K_ += [(T0 + .85, w((.27, .0, .88)), DN + fw * .15, -lf, w((.55, .4, 1.0))), (2.7, w((.27, .01, .87)), DN + fw * .15, -lf, w((.55, .4, 1.0)))]
            g.arm(sd, K_); g.fingers(sd, dict(thumb=20, index=26, middle=28, ring=30, pinky=32), 0, 3)
        g.face([(0, SQUINT), (T0 + .7, SQUINT), (T0 + .8, BL(SQUINT)), (T0 + 1.5, BL(SQUINT)), (T0 + 1.62, SQUINT)]); area((x - 1.3, y - 2.2, .9), (x, y + .5, 1.3), 1.3, 34, (1.0, .78, .58)); area((x + 1.8, y + 2.4, 2.6), (x, y + .6, 1.3), .9, 30, (.75, .85, 1.0))
    def frame(s, t, d):
        s.set(t); g = s.g; s.aw.frame(t + 3)
        if t <= s.t0: a, b = (np.array(g.pt('hand_' + q)) for q in 'lr'); c = (a + b) / 2 - V(0, .115, .085); c[0] = s.B[0]; s.cr.put(c)
        else: s.cr.put(s.c1)
        x, y, _ = s.B; kcam([(0, V(x - .62, y - 1.75, 1.30), V(x + .10, y + .5, .94), 34), (1.2, V(x - .45, y - 1.95, 1.18), V(x + .10, y + .5, 1.02), 34), (d, V(x - .30, y - 2.00, 1.10), V(x + .10, y + .5, 1.10), 34)], t, focus=(x, y + .3, 1.2), fstop=8, shake=.006)
@shot
class s03(Heat):
    """three days race over the crate: shadows sweep, nights flash blue, the skins shrivel and brown, a fly lands"""
    def build(s):
        s.camp(jar=False, tent=False, dens=1.2); stoneb(); s.bn = bench(); s.bn.location = (0, .05, .155); s.cr = Crate(10, 11); s.cr.put(V(.10, .17, .332), Matrix.Rotation(math.radians(-16), 3, 'Z')); s.hr = Egg(40, L=.20, R=.047, nt=200, nz=230, bend=.022); s.hr.bd = math.pi / 2; s.hr.rot = None; s.hr.set(0); s.hr.put((-.115, -.115, .365), rot(0, 0, 14) @ rot(0, 90, 0)); s.e2 = Egg(41, L=.17, R=.041, bend=.02); s.e2.put((.115, -.185, .362), rot(0, 0, -38) @ rot(0, 90, 0)); s.fl, _ = fly(1.5); s.ky = area((-.7, -1.0, 1.4), (0, 0, .4), .7, 5, (1.0, .76, .52)); w = D.worlds['sky'] if 'sky' in D.worlds else look.S.world; s.bg = [q for q in w.node_tree.nodes if q.type == 'BACKGROUND']; s.b0 = [q.inputs['Strength'].default_value for q in s.bg]; s.T0, s.T1 = .30, rel('s03', 'רקובים') + .10
    def frame(s, t, d):
        s.set(t); u = np.clip((t - s.T0) / (s.T1 - s.T0), 0, 1); u = float(u * u * (3 - 2 * u) * .5 + u * .5); q = (u * 3 + .42) % 1; ph = q / .70; day = ph < 1; el = 62 * math.sin(math.pi * min(1, ph)); az = 345 - 150 * min(1, ph) if day else 250; k = float(ss(el, 0, 16)) if day else 0; night = 1 - k; L = s.sun.data; L.energy = 5.4 * k + 2.1 * night; w = float(ss(el, 40, 6)); L.color = tuple(np.array((1.0, .86, .66)) * (1 - w) + np.array((1.0, .50, .20)) * w) if day and k > .05 else (.45, .62, 1.0); s.sun.rotation_euler = Vector(dirv(az, max(el, 9) if day else 50)).to_track_quat('Z', 'Y').to_euler()
        for b, v in zip(s.bg, s.b0): b.inputs['Strength'].default_value = v * (.30 + .70 * k)
        s.ky.data.energy = 1.0 + 4.0 * k; [e.set(float(np.clip(u * 1.12 - .04 * (i % 3), 0, 1))) for i, e in enumerate(s.cr.E + [s.e2])]; s.hr.set(float(u))
        e = s.hr; m = e.ob[0].matrix_world; i = int(e.sk.data.vertices.__len__() * .47); 
        P = np.empty(len(e.sk.data.vertices) * 3, np.float32); e.sk.data.vertices.foreach_get('co', P); W_ = (np.c_[P.reshape(-1, 3), np.ones(len(P) // 3)] @ np.array(m).T)[:, :3]; top = W_[np.argmax(W_[:, 2] - 1.5 * np.abs(W_[:, 0] + .055) - .75 * W_[:, 1])]; a = ease((t - s.T1 + .35) / .40); walk = max(0, t - s.T1 - .12) * .012; p = top + V(.10 * (1 - a) + .012 * math.sin(40 * t) * (1 - a), -.14 * (1 - a) - walk * .5, .13 * (1 - a) ** 1.4 + .0002); s.fl.location = p; s.fl.rotation_euler = (.55, 0, 2.6 + .5 * (1 - a) + .25 * math.sin(5 * t)); s.fl.scale = (2.9 if a > .01 else 1e-4,) * 3
        kcam([(0, V(.30, -.98, .92), V(.0, .02, .40), 46), (d, V(.10, -.66, .72), V(-.045, -.04, .395), 47)], t, focus=(-.02, -.13, .38), fstop=9, shake=.002)
def cup(): claymat('clay2', wetk=.7); j = Jar([(0, 0), (.026, 0), (.031, .003), (.046, .022), (.055, .044), (.058, .058), (.0555, .0600), (.0525, .058), (.049, .044), (.040, .022), (.024, .008), (0, .007)], 1.0, 8, 150, 110, 'clay2', wet=.6, salt=.5, band=False, chips=3); a = np.linspace(0, 2 * np.pi, 48, endpoint=False); r = .0495; wv = np.vstack([(0, 0, .046)] + [np.stack([r * q * np.cos(a), r * q * np.sin(a), 0 * a + .046], -1) for q in (.5, 1)]); f = [np.array([[0, 1 + i, 1 + (i + 1) % 48, 1 + (i + 1) % 48] for i in range(48)])]; w = poly('cupw', wv, [(0, 1 + i, 1 + (i + 1) % 48) for i in range(48)] + [(1 + i, 49 + i, 49 + (i + 1) % 48, 1 + (i + 1) % 48) for i in range(48)], 'water'); return [j.o, w]
@shot
class s04(Heat):
    """he drinks from a clay bowl, stops, surprised by the cold, and lays his palm on the wet jar"""
    def build(s):
        s.tent = (2.1, 2.0, 0); s.camp(man=True, jar=dict(nt=700, nz=620)); s.g = g = man((.50, .34), -30); w = g.w; lf, fw, bk = g.d((1, 0, 0)), g.d((0, -1, 0)), g.d((0, 1, 0)); s.sw = Sweat(s.J, 2600, loc=(0, 0, .43), run=46, r=(.0016, .0060), runr=(.0045, .0065), ring=1.5); s.cp = cup(); t1, t2 = rel('s04', 'שבכד'), rel('s04', 'קרירים')
        D0_ = dict(spine_03=(-4, 0, 0), neck_01=(-5, 0, 0), head=(-10, 0, 0)); D1_ = dict(spine_01=(3, 0, 0), spine_03=(4, 0, -4), head=(9, 0, -6)); D2_ = dict(spine_01=(9, 0, 0), spine_02=(7, 0, -4), spine_03=(4, 0, -8), head=(8, 0, -10)); g.pose([(0, D0_, (0, 0, 0)), (.42, D0_, (0, 0, 0)), (.80, D1_, (0, .02, 0)), (t2 - .25, D1_, (0, .02, 0)), (t2 + .15, D2_, (0, .02, -.02)), (2.8, D2_, (0, .02, -.02))])
        look.S.frame_set(1); bpy.context.view_layer.update(); s.m = m = Vector(g.pt('head')) + g.d((0, -.125, .040)); el = w((.55, -.10, 1.16)); dr = -lf * .80 + UP * .30 + fw * .30; pn_ = UP * .55 + bk * .75 - lf * .2; g.arm('l', [(0, m + g.d((.085, -.105, -.085)), dr, pn_, el), (.45, m + g.d((.085, -.105, -.082)), dr, pn_, el), (.88, w((.17, -.36, 1.25)), -lf * .8 + UP * .15 + fw * .4, UP * .8 + bk * .5, el), (2.8, w((.18, -.35, 1.22)), -lf * .8 + UP * .15 + fw * .4, UP * .8 + bk * .5, el)]); g.fingers('l', dict(thumb=26, index=34, middle=36, ring=38, pinky=42), 0, 3)
        a = math.radians(-38); p, n_ = s.J.at([a], [.425]); p, n_ = Vector(p[0]) + Vector((0, 0, .43)), Vector(n_[0]); fd = Vector((-1, -.42, 0)); fd = (fd - n_ * fd.dot(n_)).normalized(); wr = p + n_ * .034 - fd * .088; g.arm('r', [(0, w((-.27, -.02, .90)), DN + fw * .15, lf, w((-.55, .4, 1.05))), (t2 - .60, w((-.27, -.05, .92)), DN + fw * .2, lf, w((-.55, .4, 1.05))), (t2 - .20, wr + n_ * .10 + Vector((0, 0, .06)), fd, -n_, w((-.55, .10, 1.20))), (t2 + .02, wr, fd, -n_, w((-.55, .10, 1.20))), (2.8, wr + Vector((0, 0, -.012)), fd, -n_, w((-.55, .10, 1.20)))]); g.fingers('r', dict(thumb=4, index=4, middle=5, ring=6, pinky=7), 0, 3)
        W0_ = FACE(dict(eyeWideLeft=.8, eyeWideRight=.8, browInnerUp=.9, browOuterUpLeft=.7, browOuterUpRight=.7, jawOpen=.10)); D_ = FACE(dict(eyeSquintLeft=.4, eyeSquintRight=.4, jawOpen=.10)); g.face([(0, BL(D_)), (.50, BL(D_)), (.72, W0_), (t2 - .1, W0_), (t2 + .25, HAPPY), (2.8, HAPPY)]); area((-1.4, -1.7, 1.2), (.4, .3, 1.4), 1.1, 26, (1.0, .78, .58)); area((2.2, 2.4, 2.4), (.4, .4, 1.4), .9, 30, (.75, .85, 1.0))
        look.S.frame_set(1); bpy.context.view_layer.update(); R = Matrix.Rotation(math.radians(-30), 3, 'Z') @ Matrix.Rotation(math.radians(58), 3, 'X'); s.cw = None; put(s.cp, m + g.d((-.004, -.060, -.038)), R); g.fix('l', s.cp, 0)
    def frame(s, t, d):
        s.set(t); s.sw.frame(t); s.aw.frame(t + 6); k = rel('s04', 'קרירים'); s.cp[1].hide_render = t > .5; kcam([(0, V(-.62, -1.02, 1.46), V(.40, .30, 1.47), 40), (.9, V(-.60, -1.10, 1.42), V(.36, .30, 1.38), 38), (k + .05, V(-.42, -1.72, 1.24), V(.22, .20, 1.13), 36), (d, V(-.36, -1.76, 1.22), V(.22, .20, 1.13), 36)], t, focus=(.35, .15, 1.45) if t < k - .3 else (.1, .0, 1.2), fstop=8, shake=.004)
if __name__ == '__main__':
    for q in ('s05.py', 'scenes_b.py', 'scenes_c.py'):
        if os.path.exists(f'{JD}/{q}'): exec(compile(open(f'{JD}/{q}').read(), q, 'exec'))
    O, WD, SMP, job, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5].split() or [s[0] for s in TIMES]; still = len(sys.argv) > 6; os.makedirs(O, exist_ok=True); k, n = map(int, job.split('/')); Shot.WD, Shot.SMP = WD, SMP; LIM = float(os.environ.get('LIMIT', 999)); todo = []; fr = lambda r: int(r[0]) <= f <= int(r[1])
    for nm in names:
        nm, *at_ = nm.split('@'); q = next(x for x in TIMES if x[0] == nm); f0, f1 = round(q[1] * FPS), round(min(q[2], LIM) * FPS)
        if still: u = float(at_[0]) if at_ else q[3]; todo.append((nm, f0 + round((f1 - f0 - 1) * u), f'{nm}{"_" + at_[0] if at_ else ""}.png'))
        else: R_ = [int(x) for x in os.environ.get('FRM', '0-99999').split('-')]; todo += [(nm, f, f'f{f:04d}.png') for f in range(f0, f1) if f % int(os.environ.get('STEP', 1)) == 0 and R_[0] <= f <= R_[1]]
    if still: todo = todo[k::n]
    else: q = -(-len(todo) // n); todo = todo[k * q:(k + 1) * q]
    cur = None
    def quick():          # env FAST=1: cheaper light sampling and short glass paths, same look
        c = look.S.cycles; c.use_light_tree = os.environ.get('LT', '0') == '1'; c.max_bounces = 6; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 5; look.S.render.use_persistent_data = True
    for nm, f, fn in todo:
        if os.path.exists(f'{O}/{fn}') and os.environ.get('SKIP'): continue
        t0 = time.time()
        if nm != cur: SH = REG[nm](); cur = nm; quick() if os.environ.get('FAST') else 0; print(nm, 'built', f'{time.time() - t0:.1f}s', flush=True); t0 = time.time()
        q = next(x for x in TIMES if x[0] == nm); look.S.render.use_motion_blur = False; SH.frame(f / FPS - q[1], q[2] - q[1]); render(f'{O}/{fn}'); print(nm, f, f'{time.time() - t0:.1f}s', flush=True)
