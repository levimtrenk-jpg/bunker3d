# "the ink tag": a short, every shot on our table (1 unit = 1 cm).  python3 scenes.py OUT WIDTH SAMPLES JOB/NJOBS "shots" [still]
# never shows how a tag comes off: the pull always fails, the glass breaks, the shirt is ruined
import sys, os; D2 = os.path.dirname(os.path.abspath(__file__)); R2 = os.path.dirname(D2); sys.path[:0] = [D2, R2 + '/shoptag']
from times import S as TIMES, rel          # ours, loaded before macro so that it is the 'times' module everyone sees
import macro as MC; from macro import *          # table, wood, tag plastics, hands, camera
MC.TIMES = TIMES; REG = MC.REG; REG.clear(); shot = MC.shot
INK = (.004, .008, .07)
def shirtmat():
    """light grey jersey: knit rows, soft fuzz; the stain grows from 'P' with radius 'k' (cm), darker at its rim"""
    m, n = look.new('shirt'); v = n.attr('rest', True); x = n('ShaderNodeSeparateXYZ'); n.link(v, x.inputs[0])
    knit = n.ramp(n.m('ABSOLUTE', n.m('SUBTRACT', n.m('FRACT', n.m('MULTIPLY', x.outputs[0], 6.0)), .5)), .1, .5); fz = n.noise(v, 6.0, 5, .65); big = n.noise(v, .12, 3, .6)
    base = n.mix(n.m('MULTIPLY', fz, .55), (.30, .31, .33), (.22, .23, .25)); base = n.mix(n.m('MULTIPLY', knit, .35), base, (.16, .17, .19)); base = n.mix(n.m('MULTIPLY', big, .3), base, (.36, .36, .37))
    P = n('ShaderNodeCombineXYZ'); P.name = 'P'; k = n('ShaderNodeValue'); k.name = 'k'; k.outputs[0].default_value = 0
    d = n('ShaderNodeVectorMath', operation='DISTANCE'); n.link(v, d.inputs[0]); n.link(P.outputs[0], d.inputs[1]); wob = n.m('MULTIPLY', n.m('SUBTRACT', n.noise(v, .55, 4, .7), .5), n.m('MULTIPLY', k.outputs[0], .55))
    r = n.m('ADD', d.outputs['Value'], wob); inside = n.ramp(n.m('SUBTRACT', r, k.outputs[0]), .6, -.4); rim = n.m('MULTIPLY', n.ramp(n.m('ABSOLUTE', n.m('SUBTRACT', r, n.m('MULTIPLY', k.outputs[0], .96))), .45, 0), inside)
    st = n.mix(n.m('MULTIPLY', n.noise(v, 2.2, 4, .6), .4), INK, (.02, .04, .26)); st = n.mix(n.m('MULTIPLY', rim, .7), st, (.004, .008, .07))
    c = n.mix(inside, base, st); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .9, 'Sheen Weight': .6, 'Sheen Roughness': .4, 'Specular IOR Level': .2}); n.link(c, b.inputs[0])
    n.link(n.m('SUBTRACT', .9, n.m('MULTIPLY', inside, .35)), b.inputs['Roughness']); bp = n('ShaderNodeBump', i={'Strength': .9, 'Distance': .05}); n.link(n.m('ADD', n.m('MULTIPLY', knit, .6), n.m('MULTIPLY', fz, .4)), bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); out(n, b.outputs[0]); return m
def stain(P, k):
    nd = M['shirt'].node_tree.nodes; nd['k'].outputs[0].default_value = k
    for i, a in enumerate('XYZ'): nd['P'].inputs[i].default_value = P[i]
def tshirt(w=40, h=54, res=.5):
    """a flat-laid t-shirt cut from a grid: body, two short sleeves, a round neck; soft folds"""
    xs = np.arange(-w / 2 - 15, w / 2 + 15 + res, res); ys = np.arange(-h / 2, h / 2 + res, res); X, Y = np.meshgrid(xs, ys); nx, ny = len(xs), len(ys)
    def inside(x, y):
        body = (abs(x) < w / 2) & (y < h / 2 - 2); sl = (abs(x) >= w / 2) & (abs(x) < w / 2 + 15) & (y > h / 2 - 20 - (abs(x) - w / 2) * .3) & (y < h / 2 - 3 - (abs(x) - w / 2) * .55); neck = (x ** 2 / 9.5 ** 2 + (y - h / 2) ** 2 / 6.5 ** 2) < 1; shoulder = (abs(x) < w / 2) & (y >= h / 2 - 2) & (y < h / 2 + 1 - abs(x) * .1)
        return (body | sl | shoulder) & ~neck
    Z = 1.3 * np.sin(X * .21 + 1.3) * np.sin(Y * .13) + .8 * np.sin(X * .07 - Y * .11 + 2) + .5 * np.sin(X * .45 + Y * .3 + .8 * np.sin(Y * .2)) * np.exp(-((X + 8) ** 2) / 160) + 1.6; v = np.stack([X, Y, Z], -1).reshape(-1, 3); ok = inside(X, Y); f = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            if ok[j, i] and ok[j, i + 1] and ok[j + 1, i] and ok[j + 1, i + 1]: a = j * nx + i; f.append((a, a + 1, a + nx + 1, a + nx))
    return v, f
class Shirt:
    def __init__(s, at=(0, 0, 1.0), rz=0):
        shirtmat(); s.v0, f = tshirt(); s.o = mesh('shirt', s.v0, f, 'shirt', rest=s.v0); s.o.location = at; s.o.rotation_euler = (0, 0, math.radians(rz)); s.at = Vector(at); s.rz = rz
    def top(s, c, lift=0.0):
        """world point on the cloth surface at local c, after a tent of 'lift'"""
        d = np.hypot(s.v0[:, 0] - c[0], s.v0[:, 1] - c[1]); i = int(np.argmin(d)); return np.array(s.o.matrix_world @ Vector((c[0], c[1], s.v0[i, 2] + lift)))
    def tent(s, c, lift, r=3.2):
        """the cloth is pulled up into a cone at local point c"""
        v = s.v0.copy(); d = np.hypot(v[:, 0] - c[0], v[:, 1] - c[1]); v[:, 2] += lift * np.exp(-(d / r) ** 2 * 1.6) * (1 + .06 * np.sin(d * 3)); s.o.data.vertices.foreach_set('co', v.astype(np.float32).ravel()); s.o.data.update()
def inkparts():
    look.plastic('itag', (.30, .30, .31), (.20, .20, .21), (.55, .55, .56), .45, 46, 1.3, False, .6, .38, 1.0, var=.4); look.plastic('icut', (.40, .40, .40), (.30, .30, .30), (.62, .62, .62), .7, 70, .8, False, .5, .3, .5)
    look.metal('steel', (.62, .62, .63), .22); look.metal('pinm', (.56, .55, .53), .30)
    m, n = look.new('glass'); b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (.95, .97, 1.0), 'Roughness': .03, 'Transmission Weight': 1.0, 'IOR': 1.5}); out(n, b.outputs[0])
    m, n = look.new('inkl'); b = n('ShaderNodeBsdfPrincipled', i={'Base Color': INK, 'Roughness': .06, 'Transmission Weight': .35, 'Specular IOR Level': .6, 'Coat Weight': .5}); out(n, b.outputs[0])
class InkTag:
    """pear-shaped grey tag on its pin; cut=True opens the front quarter: cone, steel balls, two glass vials of ink"""
    def __init__(s, cut=False, broken=0):
        inkparts(); a0, a1 = (0, 270) if cut else (0, 360); po = [(2.5, 0), (2.75, .25), (2.8, .7), (2.6, 1.25), (2.0, 1.62), (1.0, 1.8), (0, 1.84)]; pr = [(0, 0)] + po + [(0, 1.62), (.9, 1.58), (1.8, 1.42), (2.38, 1.12), (2.56, .7), (2.5, .3), (2.3, .16), (0, .16)] if cut else [(0, 0)] + po          # cut: a hollow shell
        s.body = lathe('ibody', pr, 'itag', 120, a0, a1, cutmat='icut'); s.body.scale = (1.0, 1.32, 1.0); band = lathe('iband', [(2.79, .62), (2.84, .66), (2.84, .86), (2.79, .9)], 'red', 120, a0, a1); band.scale = s.body.scale
        s.cone = lathe('cone', [(0, .05), (.62, .05), (.26, 1.05), (0, 1.05)], 'steel', 48, a0, a1, cutmat='pinm'); s.balls = [mesh('ball', *sphere(.17), 'steel') for _ in range(3)]
        s.vials = []; s.inks = []
        for x, y, rz in ((1.75, -.55, 20), (.55, -1.75, 70)):          # both in the quarter that the cut opens
            g = lathe('vial', [(0, 0), (.36, 0), (.40, .1), (.40, 1.7), (.34, 1.85), (0, 1.88)], 'glass', 40); g.rotation_euler = (math.radians(90), 0, math.radians(rz)); g.location = (x, y, .55); q = lathe('ink', [(0, .06), (.33, .06), (.33, 1.6), (0, 1.6)], 'inkl', 40); q.rotation_euler = g.rotation_euler; q.location = g.location; s.vials.append(g); s.inks.append(q)
        s.pin = lathe('pin', [(0, -1.2), (.12, -1.2), (.12, .9), (.07, 1.0), (0, 1.02)], 'pinm', 24); s.head = lathe('phead', [(0, -1.45), (1.05, -1.45), (1.12, -1.3), (1.0, -1.18), (0, -1.15)], 'itag', 64)
        s.inner = [s.cone, s.pin] + s.balls + s.vials + s.inks; s.root = empty('itag', [s.body, band, s.cone, s.pin, s.head] + s.balls + s.vials + s.inks)
        for o in s.inner: o.hide_render = not cut
        s.head.hide_render = False; s.pin.hide_render = False
    def grip(s, k):
        """k 0..1: the balls slide down the cone and bite the pin harder"""
        for i, b in enumerate(s.balls): a = math.radians(120 * i + 30); r = .32 - .14 * k; b.location = (r * math.cos(a), r * math.sin(a), .55 - .30 * k)
    def place(s, p, tilt=0, rz=0): s.root.matrix_world = Matrix.Translation(Vector(p)) @ Euler((math.radians(tilt), 0, math.radians(rz))).to_matrix().to_4x4()
def shards(n=26, seed=3):
    g = np.random.default_rng(seed); out_ = []
    for _ in range(n): v = (g.random((4, 3)) - .5) * (.16 + .2 * g.random()); out_.append(mesh('sh', v, [(0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3)], 'glass', smooth=False))
    return out_, g.normal(size=(n, 3))
def pull_hands():
    a = Pinch(side='r'); b = Pinch(side='l'); return a, b
class Bench(Desk):
    def lay(s, key=.9, rim=1.0): s.set(key=key * .45, rim=rim * .7); s.sh = Shirt((0, -4, 1.0), 8); look.S.view_settings.exposure -= .5
@shot
class i01(Bench):
    """hook: a hand pinches the tag and pulls; the other holds the shirt down; the cloth tents up"""
    def build(s): s.lay(); s.t = InkTag(); s.a, s.b = pull_hands(); look.area((-8, -12, 14), (0, 0, 2), 3, 560, WARM)
    def frame(s, t, d):
        k = ease(t / 1.2) * (1 + .08 * math.sin(14 * t) * ease((t - 1.0) / .4)); lift = 2.6 * k; c = (2.0, 8.0); s.sh.tent(c, lift); p = s.sh.top(c, lift); s.t.place(p + V(0, 0, .05), 4 * k, 20); s.t.grip(k)
        s.a.pose(Vector(tuple(p + V(1.2, 0, 1.5))), (-.25, .1, -1), (.6, .2, .7)); s.b.pose(s.sh.o.matrix_world @ Vector((-7, 3, 1.3)), (.3, .5, -.6), (0, -.3, 1))
        cam([(0, V(-14, -34, 30), V(0, 2, 2.5), 40), (d, V(-9, -28, 22), V(1, 3.5, 3.4), 46)], t, focus=V(1.2, 3.8, 3.5), fstop=8)
@shot
class i02(Bench):
    """low side view: the cloth stretches, the pin does not move"""
    def build(s): s.lay(rim=1.25); s.t = InkTag(); s.a, s.b = pull_hands(); look.area((10, 8, 9), (0, 0, 2), 2, 520, COLD)
    def frame(s, t, d):
        k = 1 + .10 * math.sin(16 * t) * math.exp(-.6 * t); lift = 2.9 * k; c = (2.0, 8.0); s.sh.tent(c, lift); p = s.sh.top(c, lift); s.t.place(p + V(0, 0, .05), 5, 20); s.t.grip(1)
        s.a.pose(Vector(tuple(p + V(1.2, 0, 1.5))), (-.25, .1, -1), (.6, .2, .7)); s.b.pose(s.sh.o.matrix_world @ Vector((-7, 3, 1.3)), (.3, .5, -.6), (0, -.3, 1))
        cam([(0, V(24, -14, 4.5), V(1.2, 3.8, 3.2), 70), (d, V(21, -12, 4.0), V(1.2, 3.8, 3.0), 74)], t, focus=V(1.2, 3.8, 3), fstop=7)
@shot
class i03(Bench):
    """cut open: the steel balls ride down the cone and bite the pin; the harder the pull, the tighter"""
    def build(s): s.lay(key=.8, rim=1.3); s.t = InkTag(cut=True); [setattr(o, 'hide_render', True) for o in s.t.vials + s.t.inks]; look.area((-6, -10, 12), (0, 0, 2), 2.4, 480, WARM)
    def frame(s, t, d):
        u = rel('i03', 'וככל') if 'וככל' else 3; k = .35 + .65 * ease((t - u) / 1.4); s.sh.tent((0, 2), .6); s.t.place(s.sh.top((0, 2), .6), 0, -60); s.t.grip(k); s.t.pin.location = (0, 0, .25 * ease((t - u) / 1.4) * .2)
        cam([(0, V(-9, -30, 15), V(.2, -1.6, 1.8), 62), (d, V(-6, -24, 11), V(.2, -1.6, 1.9), 66)], t, focus=V(.2, -1.6, 1.8), fstop=8)
@shot
class i04(Bench):
    """both hands pull harder; on 'נשבר' the tag jolts and a crack of light runs through it"""
    def build(s): s.lay(); s.t = InkTag(); s.a, s.b = pull_hands(); s.f = look.area((2, 8, 3.5), (2, 8, 3), .6, 0, (1, .95, .85))
    def frame(s, t, d):
        tb = rel('i04', 'נשבר'); k = 1 + .35 * ease(t / 1.0) + .05 * math.sin(22 * t); j = math.exp(-12 * max(0, t - tb)) * (t > tb); lift = 3.0 * k; c = (2.0, 8.0); s.sh.tent(c, lift); p = s.sh.top(c, lift); s.t.place(p + V(0, 0, .05 - .4 * j), 6 + 10 * j, 20); s.f.data.energy = 900 * j
        s.a.pose(Vector(tuple(p + V(1.2, 0, 1.5 - .4 * j))), (-.25, .1, -1), (.6, .2, .7)); s.b.pose(s.sh.o.matrix_world @ Vector((-7, 3, 1.3)), (.3, .5, -.6), (0, -.3, 1))
        cam([(0, V(12, -30, 20), V(1.2, 3.8, 3.4), 48), (d, V(9, -25, 16), V(1.2, 3.8, 3.8), 54)], t, focus=V(1.2, 3.8, 4), fstop=8, sh=.02 + .2 * j)
@shot
class i05(Bench):
    """cut open, close on the pin: it is still whole, the balls still hold it"""
    def build(s): s.lay(key=.8, rim=1.4); s.t = InkTag(cut=True); [setattr(o, 'hide_render', True) for o in s.t.vials + s.t.inks]; look.area((-6, -10, 12), (0, 0, 2), 2.4, 480, WARM)
    def frame(s, t, d):
        s.sh.tent((0, 2), .6); s.t.place(s.sh.top((0, 2), .6), 0, -60); s.t.grip(1)
        q = s.sh.top((0, 2), .6); cam([(0, V(q[0] + 6, q[1] - 12, q[2] + 9), V(q[0], q[1], q[2] + .8), 85), (d, V(q[0] + 4.5, q[1] - 9.5, q[2] + 7.5), V(q[0], q[1], q[2] + .8), 90)], t, focus=V(q[0], q[1], q[2] + .8), fstop=6)
@shot
class i06(Bench):
    """cut open again: two glass vials of ink; they crack and the ink runs out"""
    def build(s): s.lay(key=.8, rim=1.3); s.t = InkTag(cut=True); s.sd, s.dv = shards(); look.area((-6, -10, 12), (0, 0, 2), 2.4, 480, WARM); s.drop = mesh('drop', *sphere(.5), 'inkl')
    def frame(s, t, d):
        tb = rel('i06', 'אמפולות') + .45; b = ease((t - tb) / .35); s.sh.tent((0, 2), .6); s.t.place(s.sh.top((0, 2), .6), 0, -60); s.t.grip(1)
        for g, q in zip(s.t.vials, s.t.inks): g.hide_render = b > .02; q.scale = (1, 1, 1 - .8 * b)
        for i, (o, dv) in enumerate(zip(s.sd, s.dv)): v = s.t.vials[i % 2].matrix_world.translation; o.location = v + Vector(dv) * .5 * b + Vector((0, 0, -.9 * b * b)); o.hide_render = b < .02
        s.drop.location = V(.2, -1.6, .9); s.drop.scale = (2.4 * b, 3.0 * b, .25 * b + .001)
        cam([(0, V(-9, -30, 15), V(.2, -1.6, 1.8), 62), (d, V(-5, -22, 10), V(.2, -1.8, 1.6), 70)], t, focus=V(.2, -1.6, 1.8), fstop=8)
@shot
class i07(Bench):
    """the ink spreads into the shirt and does not stop"""
    def build(s): s.lay(key=.85); s.t = InkTag(); look.area((-8, -12, 14), (0, 0, 2), 3, 520, WARM)
    def frame(s, t, d):
        s.sh.tent((2, 8), .4); p = s.sh.top((2.0, 8.0), .4); s.t.place(p, 3, 20); stain((2.0, 8.0, 0), 1.0 + 6.5 * ease(t / (d * .9)) ** .7)
        cam([(0, V(-4, -20, 34), V(1.2, 3.8, 1), 50), (d, V(-3, -14, 30), V(1.2, 3.8, 1), 50)], t, focus=V(1.2, 3.8, 1.5), fstop=10)
@shot
class i08(Bench):
    """the whole shirt from above, a big blue stain under the tag"""
    def build(s): s.lay(); s.t = InkTag(); look.area((0, -20, 40), (0, 0, 0), 12, 900, WARM)
    def frame(s, t, d):
        s.sh.tent((2, 8), .4); p = s.sh.top((2.0, 8.0), .4); s.t.place(p, 3, 20); stain((2.0, 8.0, 0), 7.5 + .4 * t)
        cam([(0, V(-2, -24, 62), V(1, 2.5, 0), 40), (d, V(-1.5, -22, 68), V(1, 2.5, 0), 40)], t, focus=V(1, 3, 1), fstop=14)
def sphere(r, n=16):
    u, w = np.meshgrid(np.linspace(0, np.pi, n), np.linspace(0, 2 * np.pi, 2 * n, endpoint=False)); v = np.stack([r * np.sin(u) * np.cos(w), r * np.sin(u) * np.sin(w), r * np.cos(u)], -1).reshape(-1, 3); f = []
    for i in range(2 * n):
        for j in range(n - 1): a = i * n + j; b = ((i + 1) % (2 * n)) * n + j; f.append((a, b, b + 1, a + 1))
    return v, f
if __name__ == '__main__': MC.main()
