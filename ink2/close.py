# the new ink-tag short, close-ups (1 unit = 1 cm): the real hard tag on the shirt, x-ray inside, the vials break.  python3 macro.py OUT WIDTH SAMPLES JOB/NJOBS "shots" [still]
# never shows how a tag comes off: the pull fails, the forced tag breaks the glass, the shirt is ruined
import sys, os, importlib.util as iu; D2 = os.path.dirname(os.path.abspath(__file__)); R2 = os.path.dirname(D2); sys.path[:0] = [D2, R2 + '/shoptag']
from times import S as TIMES, rel
import macro as MC; from macro import *
q_ = iu.spec_from_file_location('inks', R2 + '/inktag/scenes.py'); IK = iu.module_from_spec(q_); q_.loader.exec_module(IK)
MC.TIMES = TIMES; REG = MC.REG; REG.clear(); shot = MC.shot
Shirt, stain, shards, sphere, pull_hands = IK.Shirt, IK.stain, IK.shards, IK.sphere, IK.pull_hands
import tagmesh as TM
def shirtmat():
    """light grey cotton jersey (the shirt he wants): knit rows, fuzz; the stain grows from 'P' with radius 'k', darker at its rim"""
    m, n = look.new('shirt'); v = n.attr('rest', True); x = n('ShaderNodeSeparateXYZ'); n.link(v, x.inputs[0])
    knit = n.ramp(n.m('ABSOLUTE', n.m('SUBTRACT', n.m('FRACT', n.m('MULTIPLY', x.outputs[0], 14.0)), .5)), .1, .5); fz = n.noise(v, 6.0, 5, .65); big = n.noise(v, .12, 3, .6)
    base = n.mix(n.m('MULTIPLY', fz, .55), (.50, .50, .50), (.40, .40, .41)); base = n.mix(n.m('MULTIPLY', knit, .35), base, (.33, .33, .34)); base = n.mix(n.m('MULTIPLY', big, .3), base, (.56, .55, .53))
    P = n('ShaderNodeCombineXYZ'); P.name = 'P'; k = n('ShaderNodeValue'); k.name = 'k'; k.outputs[0].default_value = 0
    d = n('ShaderNodeVectorMath', operation='DISTANCE'); n.link(v, d.inputs[0]); n.link(P.outputs[0], d.inputs[1]); wob = n.m('MULTIPLY', n.m('SUBTRACT', n.noise(v, .55, 4, .7), .5), n.m('MULTIPLY', k.outputs[0], .55))
    r = n.m('ADD', d.outputs['Value'], wob); inside = n.ramp(n.m('SUBTRACT', r, k.outputs[0]), .6, -.4); rim = n.m('MULTIPLY', n.ramp(n.m('ABSOLUTE', n.m('SUBTRACT', r, n.m('MULTIPLY', k.outputs[0], .96))), .45, 0), inside)
    st = n.mix(n.m('MULTIPLY', n.noise(v, 2.2, 4, .6), .4), (.010, .020, .16), (.02, .05, .30)); st = n.mix(n.m('MULTIPLY', rim, .7), st, (.004, .010, .09))
    c = n.mix(inside, base, st); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .9, 'Sheen Weight': .6, 'Sheen Roughness': .4, 'Specular IOR Level': .2}); n.link(c, b.inputs[0])
    n.link(n.m('SUBTRACT', .9, n.m('MULTIPLY', inside, .35)), b.inputs['Roughness']); bp = n('ShaderNodeBump', i={'Strength': .45, 'Distance': .03}); n.link(n.m('ADD', n.m('MULTIPLY', knit, .6), n.m('MULTIPLY', fz, .4)), bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); out(n, b.outputs[0]); return m
IK.shirtmat = shirtmat
def xmat():
    """x-ray of the case: clear, a cool glow at the grazing edges, the moulded plastic still faintly there"""
    m, n = look.new('tagx'); lw = n('ShaderNodeLayerWeight', i={'Blend': .3}); t = n('ShaderNodeBsdfTransparent'); g = n('ShaderNodeBsdfGlossy', i={'Roughness': .25, 'Color': (.75, .85, 1.0, 1)}); e = n('ShaderNodeEmission', i={'Color': (.55, .78, 1.0, 1), 'Strength': .9})
    a = n('ShaderNodeAddShader'); n.link(g.outputs[0], a.inputs[0]); n.link(e.outputs[0], a.inputs[1]); x = n('ShaderNodeMixShader'); n.link(n.m('ADD', .04, n.m('MULTIPLY', n.m('POWER', lw.outputs['Facing'], 2.2), .55)), x.inputs[0]); n.link(t.outputs[0], x.inputs[1]); n.link(a.outputs[0], x.inputs[2]); out(n, x.outputs[0]); return m
def inkparts():
    look.metal('steel', (.62, .62, .63), .22); look.metal('pinm', (.56, .55, .53), .30); look.metal('brass', (.62, .46, .20), .32)
    m, n = look.new('glass'); b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (.95, .97, 1.0), 'Roughness': .04, 'Transmission Weight': 1.0, 'IOR': 1.5}); out(n, b.outputs[0])
    m, n = look.new('inkl'); b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (.02, .06, .42), 'Roughness': .08, 'Transmission Weight': .15, 'Specular IOR Level': .6}); out(n, b.outputs[0])
    plastic = look.plastic; plastic('handle', (.55, .09, .03), (.40, .05, .02), (.75, .30, .18), .45, 40, 1.0, False, 1.0, .32, .6); xmat()
SX = 2.15          # the round stud on the flat side: the pin comes up through the shirt into the clutch right above it
class RTag:
    """the real hard tag (same mould as the long video): flat side down on the shirt, the stud over the pin.
    inside: a brass cone, four steel balls round the pin, two glass vials of ink in the swollen head. xray(k) fades the case clear"""
    def __init__(s):
        inkparts(); v, f = TM.shell(True, hollow=False); s.top = mesh('top', v, f.tolist(), 'tagw'); v, f = TM.shell(False, hollow=False); s.bot = mesh('bot', v, f.tolist(), 'tagw'); s.std = mesh('std', *(lambda v, f: (v, f.tolist()))(*TM.stud()), 'tagw')
        s.case = [s.top, s.bot, s.std]; s.cone = lathe('cone', [(.40, -.62), (.62, -.62), (.66, -.50), (.30, .55), (.13, .55), (.38, -.50)], 'brass', 48, -30, 210, cutmat='steel'); s.cone.location = (SX, 0, 0)
        s.balls = [mesh('ball', *sphere(.17), 'steel') for _ in range(4)]; s.pin = lathe('pin', [(0, -2.4), (.10, -2.4), (.10, .70), (.06, .80), (0, .82)], 'pinm', 24); s.pin.location = (SX, 0, 0)
        s.vials, s.inks = [], []
        for x, L in ((1.15, 2.3), (3.15, 2.0)):
            g = lathe('vial', [(0, 0), (.27, 0), (.30, .08), (.30, L - .12), (.25, L - .02), (.08, L), (0, L)], 'glass', 40); g.rotation_euler = (math.radians(-90), 0, 0); g.location = (x, -L / 2, .18); q = lathe('ink', [(0, .05), (.25, .05), (.25, L - .18), (0, L - .18)], 'inkl', 40); q.rotation_euler = g.rotation_euler; q.location = g.location; s.vials.append(g); s.inks.append(q)
        s.inner = [s.cone, s.pin] + s.balls + s.vials + s.inks; s.root = empty('rtag', s.case + s.inner); s.grip(0); s.xray(0)
    def xray(s, k, vials=False):
        """k 0 = closed grey plastic, 1 = clear case; the vials show only when asked"""
        for o in s.case: o.data.materials[0] = M['tagx' if k > .5 else 'tagw']
        for o in s.inner: o.hide_render = k <= .5
        for o in s.vials + s.inks: o.hide_render = not (vials and k > .5)
        s.pin.hide_render = False
    def grip(s, k, pull=0.0):
        """k 0..1: the balls ride down the cone and bite the pin; pull lifts the pin (cm)"""
        s.pin.location = (SX, 0, pull)
        for i, b in enumerate(s.balls): a = math.radians(90 * i + 45); r = .10 + .15 + .18 * (1 - k); b.location = (SX + r * math.cos(a), r * math.sin(a), .05 + .30 * (1 - k) - .10 * k + pull * .5)
    def place(s, p, tilt=0, rz=0):
        """p = where the pin leaves the shirt"""
        s.root.matrix_world = Matrix.Translation(Vector(p)) @ Euler((math.radians(tilt), 0, math.radians(rz))).to_matrix().to_4x4() @ Matrix.Translation((-SX, 0, TM.HB + .27))
def screwdriver():
    h = lathe('hd', [(0, 0), (.42, 0), (.50, .4), (.52, 3.4), (.44, 3.9), (.18, 4.1), (0, 4.1)], 'handle', 48); sh = lathe('sh', [(0, 4.0), (.13, 4.0), (.13, 8.6), (0, 8.6)], 'steel', 24); tp = world.box('tp', (0, 0, 9.05), (.36, .06, .9), 'steel', .01); return empty('sd', [h, sh, tp])
C = (2.0, 8.0)          # where the pin goes through the shirt
class Bench(Desk):
    def lay(s, key=.9, rim=1.0):
        s.set(key=key * .45, rim=rim * .7); s.sh = Shirt((0, -4, 1.0), 8); look.S.view_settings.exposure -= .5
        for o in list(D.objects):          # no green studio here: the shirt lies on the shop's oak table, the shop glows warm behind it
            if o.type == 'MESH' and (o.dimensions.z > 25 or o.dimensions.x > 300): o.hide_render = True
        bg = look.S.world.node_tree.nodes.get('Background')
        if bg: bg.inputs[0].default_value = (.42, .34, .26, 1); bg.inputs[1].default_value = .55
    def tag(s, lift, tilt=0, k=1.0):
        s.sh.tent(C, lift); p = s.sh.top(C, lift); s.t.place(p, tilt, 20); return np.array(p, float)
@shot
class k02(Bench):
    """his fingers grip the tag and pull; the other hand holds the shirt down; the cloth tents up and the tag stays"""
    def build(s): s.lay(); s.t = RTag(); s.a, s.b = pull_hands(); look.area((-8, -12, 14), (0, 0, 2), 3, 560, WARM)
    def frame(s, t, d):
        k = ease(t / .9) * (1 + .07 * math.sin(15 * t) * ease((t - .8) / .4)); p = s.tag(2.8 * k, 4 * k); s.t.grip(1)
        s.a.pose(Vector(tuple(p + V(-.2, 0, 2.55))), (-.25, .1, -1), (.6, .2, .7)); s.b.pose(s.sh.o.matrix_world @ Vector((-7, 3, 1.3)), (.3, .5, -.6), (0, -.3, 1))
        cam([(0, V(-9, -20, 30), V(1, 4, 2), 44), (d, V(-7, -17, 24), V(1.5, 4.5, 2.6), 50)], t, focus=p + V(0, 0, 1.2), fstop=7)
@shot
class k03(Bench):
    """low at the cloth: it stretches into a cone under the tag, the tag does not move a millimetre"""
    def build(s): s.lay(rim=1.25); s.t = RTag(); s.a, s.b = pull_hands(); look.area((10, 8, 9), (0, 0, 2), 2, 520, COLD)
    def frame(s, t, d):
        k = 1 + .09 * math.sin(17 * t) * math.exp(-.5 * t); p = s.tag(3.0 * k, 5); s.t.grip(1)
        s.a.pose(Vector(tuple(p + V(-.2, 0, 2.55))), (-.25, .1, -1), (.6, .2, .7)); s.b.pose(s.sh.o.matrix_world @ Vector((-7, 3, 1.3)), (.3, .5, -.6), (0, -.3, 1))
        cam([(0, V(20, -14, 8.0), p + V(0, 0, 1.0), 72), (d, V(18, -12, 7.2), p + V(0, 0, .8), 78)], t, focus=p + V(0, 0, .8), fstop=6)
class XB(Bench):
    def xlay(s, vials=False): s.lay(key=.8, rim=1.3); s.t = RTag(); look.area((-6, -10, 12), (0, 0, 2), 2.4, 480, WARM); look.area((6, 10, 9), (0, 0, 2), 1.4, 260, COLD); s.v = vials
@shot
class k04(XB):
    """the case turns clear: inside, steel balls wait round the pin"""
    def build(s): s.xlay(); s.sh.tent(C, 1.4)
    def frame(s, t, d):
        p = s.tag(1.4, 0); s.t.xray(1 if t > .35 else 0); s.t.grip(.15 + .35 * ease((t - .6) / 1.6))
        cam([(0, V(-5, -17, 19), p + V(0, 0, 1.2), 50), (d, V(-2.2, -9, 9), p + V(-.2, 0, 1.3), 62)], t, focus=p + V(0, 0, 1.3), fstop=7)
@shot
class k04b(XB):
    """close on the clutch: the balls roll in and close on the pin from every side"""
    def build(s): s.xlay(); s.sh.tent(C, 1.4)
    def frame(s, t, d):
        p = s.tag(1.4, 0); s.t.xray(1); s.t.grip(.5 + .5 * ease(t / 1.2)); c = p + V(0, 0, TM.HB + .27)
        cam([(0, V(c[0] + 3.2, c[1] - 6.5, c[2] + 3.2), c, 80), (d, V(c[0] + 1.6, c[1] - 6.8, c[2] + 2.4), c, 86)], t, focus=c, fstop=5)
@shot
class k05(XB):
    """side x-ray: every tug lifts the pin a hair and the balls jam deeper into the cone"""
    def build(s): s.xlay()
    def frame(s, t, d):
        k = .5 + .5 * ease(t / 2.4); tug = .5 + .5 * math.sin(9 * t); lift = 1.4 + 1.1 * k * (1 + .12 * tug); p = s.tag(lift, 0); s.t.xray(1); s.t.grip(.7 + .3 * k, .08 * k * tug); c = p + V(0, 0, TM.HB + .27)
        cam([(0, V(c[0] - 6, c[1] - 15, c[2] + 6), c + V(-1, 0, 0), 60), (d, V(c[0] - 5, c[1] - 13, c[2] + 5), c + V(-1, 0, 0), 64)], t, focus=c, fstop=5)
@shot
class k06(Bench):
    """a screwdriver goes into the seam; the case groans and the lid starts to lift"""
    def build(s): s.lay(); s.t = RTag(); s.sd = screwdriver(); s.b = Pinch(side='l'); look.area((-8, -12, 14), (0, 0, 2), 3, 560, WARM)
    def frame(s, t, d):
        tb = rel('k06', 'ופותח'); o = ease((t - tb) / .5); p = s.tag(.8, 0); s.t.grip(1); s.t.top.rotation_euler = (0, math.radians(-9 * o), 0); s.t.top.location = (0, 0, .10 * o)
        w = s.t.root.matrix_world; tip = w @ Vector((-3.8 + .7 * ease(t / .9), 0, .05)); s.sd.matrix_world = Matrix.Translation(tip) @ Euler((0, math.radians(-78 - 12 * o), math.radians(20))).to_matrix().to_4x4() @ Matrix.Translation((0, 0, -9.4))
        s.b.pose(w @ Vector((2.6, 1.9, 1.6)), (-.4, -.6, -.6), (0, .2, 1)); cam([(0, V(-12, -24, 15), p + V(-1.5, 0, 1), 52), (d, V(-9, -19, 11), p + V(-1.5, 0, 1.2), 58)], t, focus=p + V(-1.5, 0, 1), fstop=7, sh=.02 + .05 * o)
@shot
class k07(Bench):
    """slow motion: the lid pops, the pin slides out of the shirt"""
    def build(s): s.lay(); s.t = RTag(); look.area((-8, -12, 14), (0, 0, 2), 3, 560, WARM)
    def frame(s, t, d):
        u = ease(t / d); p = s.tag(.6 * (1 - u), 0); s.t.grip(1); s.t.top.rotation_euler = (0, math.radians(-9 - 10 * u), 0); s.t.top.location = (0, 0, .10 + .5 * u); s.t.root.matrix_world = Matrix.Translation((0, 0, 2.2 * u)) @ s.t.root.matrix_world
        cam([(0, V(8, -15, 11), p + V(0, 0, 1.4), 62), (d, V(7, -14, 11.5), p + V(0, 0, 2.4), 64)], t, focus=p + V(0, 0, 1.6), fstop=6)
@shot
class k09(Bench):
    """the moment of the win: a dry crack, the case jolts and light flashes inside it"""
    def build(s): s.lay(); s.t = RTag(); s.f = look.area((2, 8, 3.5), (2, 8, 3), .6, 0, (1, .95, .85)); look.area((-8, -12, 14), (0, 0, 2), 3, 520, WARM)
    def frame(s, t, d):
        tb = rel('k09', 'נשבר'); j = math.exp(-10 * max(0, t - tb)) * (t > tb); p = s.tag(.3, 0); s.t.root.matrix_world = Matrix.Translation((0, 0, 2.4)) @ Matrix.Rotation(math.radians(6 * j * math.sin(40 * t)), 4, 'X') @ s.t.root.matrix_world; s.t.top.rotation_euler = (0, math.radians(-19), 0); s.t.top.location = (0, 0, .6); s.f.location = s.t.root.matrix_world @ Vector((.5, 0, .3)); s.f.data.energy = 1400 * j
        cam([(0, V(-6, -16, 13), p + V(0, 0, 2.8), 60), (d, V(-3.5, -11, 10), p + V(0, 0, 3.0), 70)], t, focus=p + V(0, 0, 3), fstop=6, sh=.02 + .25 * j)
@shot
class k10(XB):
    """x-ray again: two little glass bottles of ink were hidden in the head; they crack and the ink runs out"""
    def build(s): s.xlay(True); s.sd_, s.dv = shards(30)
    def frame(s, t, d):
        tb = rel('k10', 'זכוכית') + .9; b = ease((t - tb) / .4); p = s.tag(.3, 0); s.t.root.matrix_world = Matrix.Translation((0, 0, 2.4)) @ s.t.root.matrix_world; s.t.top.rotation_euler = (0, math.radians(-19), 0); s.t.top.location = (0, 0, .6); s.t.xray(1, True); s.t.grip(1)
        for g, q in zip(s.t.vials, s.t.inks): g.hide_render = b > .02; q.scale = (1, 1, 1 - .85 * b)
        for i, (o, dv) in enumerate(zip(s.sd_, s.dv)): v = s.t.vials[i % 2].matrix_world @ Vector((0, 0, .9)); o.location = v + Vector(dv) * .6 * b + Vector((0, 0, -1.2 * b * b)); o.hide_render = b < .02
        c = s.t.root.matrix_world @ Vector((2.15, 0, .3)); cam([(0, V(c[0] - 3, c[1] - 13, c[2] + 7), c, 52), (d, V(c[0] - 2, c[1] - 10.5, c[2] + 5), c, 58)], t, focus=c, fstop=6)
@shot
class k11(Bench):
    """the ink bursts out and sinks deep into the cotton, the stain keeps growing"""
    def build(s): s.lay(key=.85); s.t = RTag(); look.area((-8, -12, 14), (0, 0, 2), 3, 520, WARM)
    def frame(s, t, d):
        p = s.tag(.2, 0); s.t.root.matrix_world = Matrix.Translation((0, 0, 1.6)) @ s.t.root.matrix_world; s.t.top.rotation_euler = (0, math.radians(-19), 0); s.t.top.location = (0, 0, .6); stain((C[0], C[1], 0), .8 + 7.5 * ease(t / (d * .95)) ** .7)
        cam([(0, V(-3, -16, 26), p, 48), (d, V(-2, -21, 36), p, 46)], t, focus=p + V(0, 0, 1), fstop=10)
if __name__ == '__main__': MC.main()
