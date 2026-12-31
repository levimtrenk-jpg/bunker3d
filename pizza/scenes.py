# why the pizza box is square: every shot on our table, 1 unit = 1 cm.  python3 scenes.py OUT WIDTH SAMPLES JOB/NJOBS "shots" [still]
import sys, os; D1 = os.path.dirname(os.path.abspath(__file__)); R1 = os.path.dirname(D1); sys.path.insert(0, D1)
from props import *; from times import S as TIMES, rel
import time, re
REG = {}
def shot(c): REG[c.__name__] = c; return c
T4 = Matrix.Translation
Rx = lambda a: Matrix.Rotation(math.radians(a), 4, 'X'); Rz = lambda a: Matrix.Rotation(math.radians(a), 4, 'Z')
def sm(t, a, d): return ease((t - a) / d)
def back(u): u = min(1, max(0, u)); return 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2          # overshoot
def wood():
    """our table planks get a photographed grain, dark walnut"""
    A = R1 + '/pigeon/assets/'; f = lambda k: next((p for p in glob.glob(A + '**/wood_table_worn*', recursive=True) if k in os.path.basename(p)), None); c_, d_ = f('diff') or f('col'), f('disp')
    for i, o in enumerate([o for o in D.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0] and re.match(r'pl\d+', o.data.materials[0].name)]):
        m, n = look.new(f'walnut{i}'); mp = n('ShaderNodeMapping', i={'Location': (3.7 * i, 1.9 * i, 0), 'Rotation': (0, 0, 0), 'Scale': (1 / 26,) * 3}); n.link(n('ShaderNodeNewGeometry').outputs['Position'], mp.inputs[0]); T_ = []
        for p, nc in ((c_, False), (d_, True)): im = D.images.load(p, check_existing=True); im.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'; q = n('ShaderNodeTexImage', image=im, projection='BOX'); q.projection_blend = .2; n.link(mp.outputs[0], q.inputs[0]); T_.append(q.outputs[0])
        v = n('ShaderNodeNewGeometry').outputs['Position']; c = n.mix(1.0, T_[0], (.50, .36, .27), blend='MULTIPLY'); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, .35, 4, .6), .35, .7), .45), c, n.mix(1.0, c, (.45, .40, .38), blend='MULTIPLY')); b = n('ShaderNodeBsdfPrincipled', i={'Specular IOR Level': .30}); n.link(c, b.inputs[0]); n.link(n.m('ADD', .46, n.m('MULTIPLY', n.noise(v, 2.2, 4, .6), .30)), b.inputs['Roughness']); bp = n('ShaderNodeBump', i={'Strength': .9, 'Distance': .05}); n.link(n.m('ADD', T_[1], n.m('MULTIPLY', n.noise(n.sc(v, (.6, 14, 14)), 1.0, 3, .7), .18)), bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); out(n, b.outputs[0]); o.data = o.data.copy(); o.data.materials[0] = m
OPEN = dict(curl=dict(index=(8, 12, 8), middle=(12, 16, 10), ring=(16, 20, 12), pinky=(20, 24, 14), thumb=(6, 8, 8)))
def hands2(**k):
    a = Pinch(side='r', **k)
    for o in a.kids: o.name = 'h1_' + o.name + '_'
    return a, Pinch(side='l', **k)
class Desk:
    def __init__(s): s.build(); bpy.context.view_layer.update()
    def set(s, dy=1.0, key=.9, rim=1.0, c=(0, 0, 2), k=1.7):
        rim = rim * float(os.environ.get('RIM', .62)); world.table(); [D.objects.remove(o) for o in list(D.objects) if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('dust')]; [setattr(o.location, 'y', o.location.y + dy) for o in list(D.objects) if o.type == 'MESH' and o.name != 'Sphere' and o.dimensions.x < 400]; wood(); lights(c=c, key=key, rim=rim, k=k)
def sq_box(open_=-12, flap=8):
    b = Box(); b.fold(90, open_, flap, Matrix()); return b
BZ = .26          # floor of the box
CAM0 = (V(3, -62, 62), V(0, 1, 6), 40)          # the first and last frame
def pull_slice(pz, k, u, lift=9.0, out_=5.0, tilt=14, z0=BZ):
    """slice k leaves the pizza: u 0..1. returns the matrix of the slice"""
    d = pz.mid(k); side = Vector((-d.y, d.x, 0)); piv = d * (R * .6); M_ = T4(Vector((0, 0, z0)) + d * out_ * u + Vector((0, 0, lift * u))) @ T4(piv) @ Matrix.Rotation(math.radians(tilt * u), 4, side) @ T4(-piv); pz.e[k].matrix_basis = M_; return M_
def cheese(pz, strs, k, M_, u, z0=BZ):
    """strings from both neighbours to the lifted slice"""
    for st, da, db in ((strs[0], 0.0, 0.0), (strs[1], math.pi / 4, math.pi / 4)):
        a = pz.A0 + k * math.pi / 4 + da; g = pz.e[(k + (1 if da else -1)) % 8].matrix_basis; p = lambda r: Vector((r * math.cos(a), r * math.sin(a), .75)); q = lambda r: g @ Vector((r * math.cos(a), r * math.sin(a), .75)); st.set(q(5.0), q(RC - .4), M_ @ p(5.0), M_ @ p(RC - .4), 1.0 if u < .85 else max(0, 1 - (u - .85) * 4.5))
@shot
class k01(Desk):
    """the pizza drops into the square box, then one slice is pulled out"""
    def build(s): s.set(key=.82, rim=1.15); s.b = sq_box(); s.p = Pizza(); s.st = Strings(9, 2), Strings(9, 5); s.h = Pinch(side='r'); look.area((-22, -28, 40), (0, 0, 2), 14, 3800, (1.0, .86, .68))
    def frame(s, t, d):
        u = min(1, (t + .08) / .50); z = BZ + 15 * (1 - u * u) if u < 1 else BZ + 1.1 * abs(math.sin((t - .42) * 14)) * math.exp(-(t - .42) * 7); rz = (1 - min(1, (t + .1) / .6)) ** 2 * -1.3
        for k, e in enumerate(s.p.e): e.matrix_basis = T4((0, 0, z)) @ Matrix.Rotation(rz, 4, 'Z')
        g = sm(t, rel('k01', 'ואוכלים') - .05, .30) * .5
        for k, e in enumerate(s.p.e):
            if k != 5 and g: q = s.p.mid(k) * g; e.matrix_basis = T4((q.x, q.y, BZ))
        w = sm(t, rel('k01', 'ואוכלים') + .25, .75); grab = rel('k01', 'ואוכלים') - .15
        if t > grab:
            M_ = pull_slice(s.p, 5, w, 15, 3.0, 34); cheese(s.p, s.st, 5, M_, w)
        else: M_ = Matrix.Translation((0, 0, BZ))
        a = 1 - sm(t, grab - .55, .5); tip = M_ @ Vector((4.4, -R + 2.0, 1.5)); s.h.pose(tip + Vector((16, -7, 8)) * a, (-.95, .10, -.30), (.05, -.25, .96))
        cam([(0, *CAM0), (rel('k01', 'קופסה'), V(1, -60, 66), V(0, 0, 4), 41), (d, V(-16, -62, 40), V(0, -6, 8), 45)], t, focus=V(0, -10, 6), fstop=9)
@shot
class k02(Desk):
    """a ball of dough is pressed, thrown, spins and grows into a circle"""
    def build(s):
        s.set(key=.72, rim=1.3); s.d = Dough(); Flour(1500, 8, 21); s.bu = Burst(); s.a, s.b = hands2(**OPEN); look.area((-18, -22, 34), (0, 0, 6), 14, 3000, (1.0, .86, .68))
    def frame(s, t, d):
        t1 = rel('k02', 'מסובבים') - .10; t2 = rel('k02', 'הצדדים') + .25; e = sm(t, 0, t1)
        if t < t1:
            press = max(0, math.sin(min(t / t1, 1) * math.pi * 3)); r = 5.5 + 3.8 * e + .5 * press; th = 6.0 - 3.6 * e - .6 * press; s.d.state(r, th, 1.0 - .5 * e, 0, 0, .15 * e, (0, 0, .05)); zt = th + .4
            for H_, sg in ((s.a, 1), (s.b, -1)): H_.pose(V(sg * (3.0 + 2.2 * e), -.5 - 1.0 * press, zt + 1.6 * (1 - press)), (-sg * .88, .28, -.38), (sg * .30, -.15, .95))
        else:
            u = (t - t1) / (t2 - t1); air = min(1, max(0, u)); z = .05 + 15 * math.sin(math.pi * min(1, air * .93 + .0)) ** .8 if u < 1 else .05; g = sm(t, t1, t2 - t1 - .1); r = 9.3 + 6.9 * g; th = 2.4 - 1.5 * g; amp = 1.5 * math.sin(math.pi * air) if u < 1 else 0; z = .05 + 15 * math.sin(math.pi * air) ** .7 if u < 1 else .05
            sq = 1 + .05 * math.exp(-max(0, t - t2) * 8) * math.sin(max(0, t - t2) * 30); s.d.state(r * sq, th, .3 * (1 - g), amp, 11 * (t - t1), .15 + .75 * g, (0, 0, z), 7.5 * min(t - t1, t2 - t1), .10 * math.sin(math.pi * air) * math.sin(5 * t)); s.bu.set(t - t1, (0, 0, z), r * .9) if .0 < u < 1.0 else s.bu.set(-1, (0, 0, 0), 1)
            for H_, sg in ((s.a, 1), (s.b, -1)):
                hz = max(1.0, z - 3.2) if u < .12 else (3.0 + 6.0 * math.sin(math.pi * air) if u < .88 else max(1.6, z - 2.0)); rr = 7.0 + 2.5 * g
                if u >= 1: hz, rr = 1.2 + 5 * sm(t, t2, .5), 18 + 8 * sm(t, t2, .5)
                H_.pose(V(sg * rr, -4.5 - 2 * g, hz), (-sg * .62, .72, .22), (sg * .12, -.05, -1))
        cam([(0, V(3, -62, 46), V(0, 0, 3), 44), (t1, V(0, -66, 42), V(0, 0, 4), 41), (t1 + .7, V(-6, -70, 36), V(0, 0, 13), 38), (d, V(5, -58, 62), V(0, -1, 3), 40)], t, fstop=9)
@shot
class k03(Desk):
    """two hands tug one pizza"""
    def build(s): s.set(key=.95, rim=1.15); s.p = Pizza(z=.05); Flour(260, 3, 24, hole=16.6); s.a, s.b = hands2()
    def frame(s, t, d):
        come = sm(t, -.1, .35); x = 1.8 * math.sin(t * 12.5) * sm(t, .3, .3) * (1 - .3 * sm(t, d - .5, .4)); s.p.place(x, 0, 0, .06 * math.sin(t * 12.5 + 1) * sm(t, .3, .3))
        for H_, sg in ((s.a, 1), (s.b, -1)): H_.pose(V(x + sg * (R - 2.6 + 11 * (1 - come)), -2.0, 1.5 + 3 * (1 - come)), (-sg * .93, .12, -.34), (sg * .25, -.05, 1))
        cam([(0, V(0, -54, 80), V(0, -.5, 1), 40), (d, V(0, -40, 74), V(0, -.5, 1), 41)], t, fstop=9)
@shot
class k04(Desk):
    """the wheel cuts through the middle, four times: eight equal slices"""
    LINES = (112.5, 157.5, 202.5, 247.5)
    def build(s): s.set(key=.95, rim=1.0); s.p = Pizza(z=.05); Flour(220, 4, 24, hole=16.6); s.c = cutter(); s.h = Pinch(side='r', curl=dict(index=(46, 52, 30), middle=(58, 66, 42), ring=(64, 72, 46), pinky=(66, 74, 46), thumb=(20, 26, 30)))
    def frame(s, t, d):
        T0, DT, L = .06, .50, .40; off = [Vector((0, 0, 0)) for _ in range(8)]; pos = None
        for i, a in enumerate(s.LINES):
            a_ = math.radians(a); dirv = Vector((math.cos(a_), math.sin(a_), 0)); nv = Vector((-dirv.y, dirv.x, 0)); u = (t - T0 - i * DT) / L
            if u > .55:
                for k in range(8): off[k] += nv * (1 if s.p.mid(k).dot(nv) > 0 else -1) * .14 * sm(u, .55, .5)
            if pos is None and (u < 1.0 or i == 3): pos = (i, dirv, ease(min(1, max(0, u))), u)
        g = sm(t, rel('k04', 'אותה') - .1, .45) * 1.1
        for k, e in enumerate(s.p.e): q = off[k] + s.p.mid(k) * g; e.location = (q.x, q.y, .05)
        i, dirv, w, u = pos; ang = math.degrees(math.atan2(dirv.y, dirv.x)); p = dirv * (-17.5 + 34 * w); lift = 0.0
        if i == 3 and u > 1: lift = sm(u, 1.0, 1.1)
        base = p + Vector((0, 0, .05 + (1 - sm(u, -.2, .2)) * 2.0 * (u < 0))) + Vector((34, -30, 24)) * lift; M_ = T4(base) @ Rz(ang) @ Rx(-24) @ Matrix.Scale(1.3, 4); s.c.matrix_world = M_; R3 = M_.to_3x3()
        s.h.pose(M_ @ Vector((-8.6, .1, 8.6)), Vector((-.96, .06, -.28)), Vector((-.20, -.30, .93)))
        cam([(0, V(-12, -60, 74), V(0, -1.0, 1), 43), (rel('k04', 'אותה'), V(-6, -52, 78), V(0, -1.2, 0), 44), (d, V(2, -38, 68), V(0, -4, 1), 47)], t, fstop=10)
@shot
class k05(Desk):
    """one slice alone, a straight steel ruler against the crust: it is round"""
    def build(s):
        s.set(key=.9, rim=1.0); s.p = Pizza(z=.05)
        for k, e in enumerate(s.p.e):
            if k != 1:
                for o in e.children: o.hide_render = True
        s.r = ruler(); s.h = Pinch(side='r'); Flour(120, 6, 16, hole=10)
    def frame(s, t, d):
        oy = -9.0; come = sm(t, -.1, .5); s.p.e[1].location = (0, oy - 7 * (1 - come), .05)
        t0 = rel('k05', 'תסתכלו') - .05; u = sm(t, t0, .55); top = oy + float(rim_of(math.pi / 2)) + .02; y = top - .22 + 8.5 * (1 - u); s.r.matrix_world = T4((-9.5 + 6 * (1 - u), y, .80)); s.h.pose(V(-9.5 + 6 * (1 - u) + 15.2, y + 2.4, 1.4), (-.86, -.30, -.40), (.2, .15, .96))
        cam([(0, V(0, -24, 52), V(0, -1.5, 1), 52), (t0, V(0, -18, 50), V(0, 1.0, 1), 54), (d, V(0, -10, 44), V(.4, top - 1.4, 1), 68)], t, fstop=10)
@shot
class k06(Desk):
    """the round pizza in the square box: four empty corners"""
    def build(s): s.set(key=.95, rim=1.1); s.b = sq_box(-62, 30); s.p = Pizza(z=BZ)
    def frame(s, t, d):
        cam([(0, V(0, -30, 104), V(0, 2, 0), 45), (.55, V(1, -34, 98), V(0, 1, 0), 45), (d, V(20, -36, 46), V(10.5, -11, 1), 52)], t, fstop=10)
@shot
class k07(Desk):
    """our own round box on a cafeteria tray; the lid opens"""
    def build(s):
        s.set(key=.9, rim=1.2); tray(); s.b = RoundBox(); s.p = Pizza(z=0); c = cup(); c.location = (20.5, 9, .7); n = napkin(); n.location = (-19.5, -13, .75); n.rotation_euler = (0, 0, .35); look.area((-22, -20, 42), (0, 0, 4), 16, 4200, (1.0, .86, .68))
    def frame(s, t, d):
        t0 = rel('k07', 'אפילו') - .35; u = back((t - t0) / .7) if t > t0 else 0.0; base = T4((0, 0, .72)); s.p.place(0, 0, .98, 0, .985); s.b.open_lid(108 * u, base=base)
        cam([(0, V(-14, -72, 52), V(0, 0, 5), 39), (t0 + .7, V(-4, -70, 58), V(0, 3, 8), 36), (d, V(12, -58, 56), V(0, 1, 6), 40)], t, fstop=10)
@shot
class k08(Desk):
    """in the pizzeria: a tall stack of flat boxes, the clock runs, coins pile up"""
    def build(s):
        s.set(key=.95, rim=1.15); boardmats(); g = np.random.default_rng(12); h = 14.0
        printmat('pr_st', logoimg())
        for i in range(34):
            o = panel('flat', -h, h, -h, h, .52); M_ = T4((-7 + g.uniform(-.5, .5), 6 + g.uniform(-.5, .5), i * .56)) @ Rz(12 + g.uniform(-3, 3)); o.matrix_world = M_
        p = decal('dst', 'pr_st', 16, 13.5); p.matrix_world = M_ @ T4((0, 0, .54)); s.c = Clock(); s.co = coins(16); [setattr(o, 'scale', (1.55, 1.55, 1.55)) for o in s.co]
    def frame(s, t, d):
        s.c.set(t * 1.0, T4((13.5, -9, 6.3)) @ Rz(-12) @ Rx(90))
        for i, o in enumerate(s.co):
            n = i % 2; k = i // 2; t0 = .12 + i * .12; u = min(1, max(0, (t - t0) / .22)); o.hide_render = t < t0; o.location = (1.5 + n * 6.6 + .15 * math.sin(i * 7), -13.5 - n * 1.6 + .15 * math.cos(i * 5), k * .48 + 7 * (1 - u * u)); o.rotation_euler = (0, 0, i)
        cam([(0, V(-10, -82, 46), V(-2, -2, 9), 43), (d, V(8, -68, 40), V(1, -6, 8), 47)], t, fstop=9)
@shot
class k09(Desk):
    """one flat sheet of board folds into a square box"""
    def build(s): s.set(key=.95, rim=1.1); s.b = Box(); s.a, s.c = hands2(); look.area((-25, -30, 45), (0, 0, 0), 18, 4200, (1.0, .86, .68))
    def frame(s, t, d):
        t0 = rel('k09', 'מקפלים') - .10; a = 90 * back((t - t0) / .42) if t > t0 else 0; a2 = 90 * back((t - t0 - .22) / .42) if t > t0 + .22 else 0; b = 90 * back((t - t0 - .62) / .55) if t > t0 + .62 else 0; c = 90 * ease((t - t0 - 1.10) / .35)
        u = sm(t, t0 + .2, 1.2); M_ = T4((0, -10.4 * (1 - u), .05)) @ Rz(-8 * u) @ Matrix.Scale(.55 + .25 * u, 4); s.b.fold((a2, a2, a, a), b, c, M_)
        h = s.b.S / 2; H = s.b.H; q = math.radians(min(90, a)); gone = sm(t, t0 + .45, .5); come = sm(t, t0 - .5, .45)
        for H_, sg in ((s.a, 1), (s.c, -1)): p = M_ @ Vector((sg * (h + H * math.cos(q) - .6), -7, H * math.sin(q) + 1.2)); H_.pose(p + Vector((sg * (14 * gone + 14 * (1 - come)), -5 * gone, 9 * gone)), (-sg * .88, .30, -.36), (sg * .30, -.10, .95))
        cam([(0, V(0, -36, 82), V(0, .5, 0), 45), (t0 + .3, V(3, -40, 78), V(0, 0, 0), 45), (d, V(17, -58, 56), V(0, 0, 3), 45)], t, fstop=11)
@shot
class k10(Desk):
    """the round box comes apart into its pieces"""
    def build(s): s.set(key=.9, rim=1.2); s.b = RoundBox(); look.area((-22, -26, 48), (0, 0, 12), 16, 4600, (1.0, .86, .68))
    def frame(s, t, d):
        u = back((t - .15) / .75) if t > .15 else 0.0; w = sm(t, .9, 1.0); base = T4((0, 2 * u, .05)) @ Rz(8 * t)
        s.b.set(base, wall=base @ T4((0, -1.5 * u, 11.5 * u)), bend=1.0 - .34 * w, lid=base @ T4((0, 0, 4.4 + 24 * u)) @ Rz(-20 * u), lbend=1.0); s.b.skirt.set(1.0 - .30 * w, base @ T4((0, 0, 3.1 + 17.5 * u)) @ Rz(30 * u))
        cam([(0, V(0, -80, 52), V(0, 0, 8), 40), (d, V(10, -98, 62), V(0, 0, 14), 40)], t, fstop=11)
@shot
class k11(Desk):
    """a slice is pulled from the square: 'triangle'. then everything goes back to the first frame"""
    def build(s): s.set(key=.82, rim=1.15); s.b = sq_box(); s.p = Pizza(); s.st = Strings(9, 2), Strings(9, 5); s.h = Pinch(side='r'); look.area((-22, -28, 40), (0, 0, 2), 14, 3800, (1.0, .86, .68))
    def frame(s, t, d):
        grab = rel('k11', 'שולפים'); w = sm(t, grab + .15, 1.5); ret = sm(t, d - 2.0, .9); w2 = w * (1 - ret); rise = sm(t, d - .9, .9)
        for k, e in enumerate(s.p.e):
            q = s.p.mid(k) * .5 * (1 - ret) * sm(t, .1, .3)
            if k != 5: e.matrix_basis = T4((q.x, q.y, BZ + 14.5 * rise * rise)) @ Matrix.Rotation(-1.3 * rise ** 2 * 0, 4, 'Z')
        if w2 > .001:
            M_ = pull_slice(s.p, 5, w2, 17, 5.0, 36); hold = sm(t, grab + 1.3, .5) * (1 - ret); piv = M_ @ (s.p.mid(5) * R * .7); M_ = T4(piv + Vector((0, 0, .7 * math.sin(2.4 * t) * hold))) @ Matrix.Rotation(.16 * math.sin(1.7 * t) * hold, 4, 'Z') @ Matrix.Rotation(.07 * math.sin(2.9 * t) * hold, 4, 'Y') @ T4(-piv) @ M_; s.p.e[5].matrix_basis = M_; cheese(s.p, s.st, 5, M_, w2 if ret == 0 else .99)
        else: M_ = T4((0, 0, BZ + 14.5 * rise * rise)); s.p.e[5].matrix_basis = M_; [st.set((0, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0)) for st in s.st]
        a = max(1 - sm(t, grab - .55, .5), ret); tip = M_ @ Vector((4.4, -R + 2.0, 1.5)); s.h.pose(tip + Vector((22, -9, 10)) * a, (-.95, .10, -.30), (.05, -.25, .96))
        t3 = rel('k11', 'משולש'); cam([(0, V(-6, -56, 54), V(0, -6, 6), 44), (t3, V(0, -74, 40), V(0, -10, 14), 44), (d - 2.0, V(1, -72, 42), V(0, -9, 14), 44), (d - .05, *CAM0)], t, focus=V(0, -14, 12), fstop=9)
def main():
    O, WD, SMP, job, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5].split(); names = names or [q[0] for q in TIMES if q[0] in REG]; still = len(sys.argv) > 6; os.makedirs(O, exist_ok=True); k, n = map(int, job.split('/')); LIM = float(os.environ.get('LIMIT', 999)); todo = []
    for nm in names:
        nm, *u = nm.split('@'); q = next(x for x in TIMES if x[0] == nm)
        if nm not in REG: continue
        f0, f1 = round(q[1] * FPS), round(min(q[2], LIM) * FPS)
        if still: u_ = float(u[0]) if u else q[3]; todo.append((nm, f0 + round((f1 - f0 - 1) * u_), f'{nm}{"_" + u[0] if u else ""}.png'))
        else: a, b = map(int, os.environ.get('FRM', '0-99999').split('-')); todo += [(nm, f, f'f{f:04d}.png') for f in range(f0, f1) if f % int(os.environ.get('STEP', 1)) == 0 and a <= f <= b]
    if still: todo = todo[k::n]
    else: todo = todo[k::n]
    cur = None; SH = None
    for nm, f, fn in todo:
        t0 = time.time()
        if not still and os.path.exists(f'{O}/{fn}'): continue
        if nm != cur: SH = begin(REG[nm], WD, SMP); cur = nm; print(nm, 'built', f'{time.time() - t0:.1f}s', flush=True); t0 = time.time()
        if os.environ.get('CROP'): b_ = [float(q_) for q_ in os.environ['CROP'].split(',')]; rr = look.S.render; rr.use_border = True; rr.use_crop_to_border = True; rr.border_min_x, rr.border_max_x, rr.border_min_y, rr.border_max_y = b_
        q = next(x for x in TIMES if x[0] == nm); look.S.render.use_motion_blur = False; SH.frame(f / FPS - q[1], q[2] - q[1]); look.render(f'{O}/{fn}'); print(nm, f, f'{time.time() - t0:.1f}s', 'mem', round(__import__('resource').getrusage(0).ru_maxrss / 1e6, 1), flush=True)
if __name__ == '__main__': main()
