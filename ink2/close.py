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
    m, n = look.new('tagx'); lw = n('ShaderNodeLayerWeight', i={'Blend': .3}); t = n('ShaderNodeBsdfTransparent'); g = n('ShaderNodeBsdfGlossy', i={'Roughness': .25, 'Color': (.75, .85, 1.0, 1)}); e = n('ShaderNodeEmission', i={'Color': (.55, .78, 1.0, 1), 'Strength': 1.5})
    a = n('ShaderNodeAddShader'); n.link(g.outputs[0], a.inputs[0]); n.link(e.outputs[0], a.inputs[1]); x = n('ShaderNodeMixShader'); n.link(n.m('ADD', .04, n.m('MULTIPLY', n.m('POWER', lw.outputs['Facing'], 1.8), .85)), x.inputs[0]); n.link(t.outputs[0], x.inputs[1]); n.link(a.outputs[0], x.inputs[2]); out(n, x.outputs[0]); return m
def inkparts():
    look.metal('steel', (.62, .62, .63), .22); look.metal('pinm', (.56, .55, .53), .30); look.metal('brass', (.62, .46, .20), .32)
    m, n = look.new('glass'); b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (.95, .97, 1.0), 'Roughness': .04, 'Transmission Weight': 1.0, 'IOR': 1.5}); out(n, b.outputs[0])
    m, n = look.new('inkl'); b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (.02, .06, .42), 'Roughness': .08, 'Transmission Weight': .15, 'Specular IOR Level': .6}); out(n, b.outputs[0])
    plastic = look.plastic; plastic('handle', (.55, .09, .03), (.40, .05, .02), (.75, .30, .18), .45, 40, 1.0, False, 1.0, .32, .6); xmat()

# ---- round 2 detail (Levi 28.12: "חסר מלא פרטים", the shirt read as a loose sheet) ----
_ts = IK.tshirt; IK.tshirt = lambda w=40, h=54, res=.3: _ts(w, h, res)          # finer cloth: no stair-step edges
LAF2 = R2 + '/popcorn/rubik-la.ttf'
def textimg(txt, name):
    from PIL import Image, ImageDraw, ImageFont; f = ImageFont.truetype(LAF2, 160); bb = f.getbbox(txt); im = Image.new('L', (bb[2] - bb[0] + 40, bb[3] - bb[1] + 40), 0); ImageDraw.Draw(im).text((20 - bb[0], 20 - bb[1]), txt, font=f, fill=255)
    A = np.asarray(im, np.float32) / 255; hh, ww = A.shape; q = np.ones((hh, ww, 4), np.float32); q[..., :3] = A[..., None]; i = D.images.new(name, ww, hh); i.colorspace_settings.name = 'Non-Color'; i.pixels.foreach_set(q[::-1].ravel()); i.update(); return i, ww / hh
def decal(base, name, txt, x0, x1, y0, depth=.6, dark=.55, axis=0):
    """moulded lettering in the plastic: object coords, raised a hair, a shade darker in the recess round it"""
    m = M[base].copy(); m.name = name; M[name] = m; n = NT(m); b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); im, ar = textimg(txt, name + 'i')
    tc = n('ShaderNodeTexCoord'); x = n('ShaderNodeSeparateXYZ'); n.link(tc.outputs['Object'], x.inputs[0]); w = x1 - x0; h = w / ar
    u = n.m('DIVIDE', n.m('SUBTRACT', x.outputs[axis], x0), w); v = n.m('DIVIDE', n.m('SUBTRACT', x.outputs[1 - axis], y0 - h / 2), h); cb = n('ShaderNodeCombineXYZ'); n.link(u, cb.inputs[0]); n.link(v, cb.inputs[1])
    t = n('ShaderNodeTexImage', image=im, extension='CLIP', interpolation='Cubic'); n.link(cb.outputs[0], t.inputs[0]); a = t.outputs[0]
    lk = b.inputs['Base Color'].links; src = lk[0].from_socket if lk else b.inputs['Base Color'].default_value
    c = n.mix(n.m('MULTIPLY', a, 1.0 - dark), src, (0, 0, 0), blend='MULTIPLY') if False else n.mix(n.m('MULTIPLY', a, .55), src, n.mix(1.0, src, (dark, dark, dark), blend='MULTIPLY')); n.link(c, b.inputs['Base Color'])
    bp = n('ShaderNodeBump', i={'Strength': depth, 'Distance': .006}); n.link(a, bp.inputs['Height']); nl = b.inputs['Normal'].links
    if nl: n.link(nl[0].from_socket, bp.inputs['Normal'])
    n.link(bp.outputs[0], b.inputs['Normal']); return m
def ribmat():
    m, n = look.new('rib'); v = n('ShaderNodeTexCoord').outputs['Object']; x = n('ShaderNodeSeparateXYZ'); n.link(v, x.inputs[0]); an = n.m('ARCTAN2', x.outputs[0], n.m('SUBTRACT', x.outputs[1], 27.0))
    st = n.ramp(n.m('ABSOLUTE', n.m('SUBTRACT', n.m('FRACT', n.m('MULTIPLY', an, 70.0)), .5)), .08, .45); fz = n.noise(v, 6.0, 5, .65); c = n.mix(n.m('MULTIPLY', st, .5), (.46, .46, .465), (.33, .33, .34)); c = n.mix(n.m('MULTIPLY', fz, .25), c, (.30, .30, .31))
    b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .92, 'Sheen Weight': .6, 'Specular IOR Level': .2}); n.link(c, b.inputs[0]); bp = n('ShaderNodeBump', i={'Strength': .7, 'Distance': .05}); n.link(st, bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); out(n, b.outputs[0])
def collar(sh):
    """a ribbed neck band round the front of the neck hole, sewn on with a dark stitch line: the cloth reads as a shirt"""
    ribmat(); look.plastic('stitch', (.20, .20, .21), (.14, .14, .15), (.30, .30, .31), .8, 90, .6, False, .4, .2, .2); v0 = sh.v0; P, F = [], []; A = np.linspace(math.pi * 1.04, math.pi * 1.96, 90)
    def z(x, y): return v0[int(np.argmin(np.hypot(v0[:, 0] - x, v0[:, 1] - y))), 2]
    for a in A:
        for r, dz in ((1.0, .02), (1.0, .36), (1.26, .42), (1.29, .16)): x, y = 9.5 * r * math.cos(a), 27 + 6.5 * r * math.sin(a); P.append((x, y, z(x, y) + dz))
    for i in range(len(A) - 1):
        for j in range(3): F.append((i * 4 + j, i * 4 + j + 1, (i + 1) * 4 + j + 1, (i + 1) * 4 + j))
    o = mesh('collar', np.array(P), F, 'rib'); o.matrix_world = sh.o.matrix_world.copy(); P2, F2 = [], []
    for k, a in enumerate(A[::2]):
        x, y = 9.5 * 1.33 * math.cos(a), 27 + 6.5 * 1.33 * math.sin(a); zz = z(x, y) + .06; dx, dy = -math.sin(a) * .18, math.cos(a) * .12; P2 += [(x - dx, y - dy, zz), (x + dx, y + dy, zz), (x + dx, y + dy, zz + .03), (x - dx, y - dy, zz + .03)]; F2.append((4 * k, 4 * k + 1, 4 * k + 2, 4 * k + 3))
    st = mesh('stitch', np.array(P2), F2, 'stitch', smooth=False); st.matrix_world = sh.o.matrix_world.copy()
    me = sh.o.data; cnt = np.zeros(len(me.vertices), int)
    for pg in me.polygons:
        for i in pg.vertices: cnt[i] += 1
    bd = [int(i) for i in np.nonzero((cnt > 0) & (cnt < 4))[0]]; F_ = [tuple(pg.vertices) for pg in me.polygons]
    bk = mesh('shback', sh.v0 + np.array([0, 0, -.32]), F_, 'shirt', rest=sh.v0); bk.matrix_world = sh.o.matrix_world.copy()
    for o in (sh.o, bk):
        vg = o.vertex_groups.new(name='edge'); vg.add(bd, 1.0, 'REPLACE'); sm = o.modifiers.new('sm', 'SMOOTH'); sm.factor = 1.0; sm.iterations = 14; sm.vertex_group = 'edge'
        so = o.modifiers.new('th', 'SOLIDIFY'); so.thickness = .14; so.offset = -1
def counter():
    """the shop's oak counter under the shirt, and the shop lights far behind it, out of focus"""
    m, n = look.new('oak'); v = n('ShaderNodeTexCoord').outputs['Object']; w = n('ShaderNodeTexWave', i={'Scale': .09, 'Distortion': 6, 'Detail': 6, 'Detail Scale': 1.2}); n.link(n.sc(v, (1, 9, 1)) if hasattr(n, 'sc') else v, w.inputs[0])
    c = n.mix(w.outputs[1], (.30, .19, .10), (.16, .09, .045)); c = n.mix(n.m('MULTIPLY', n.noise(v, .05, 4, .6), .5), c, (.22, .14, .08)); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .58, 'Specular IOR Level': .3}); n.link(c, b.inputs[0])
    bp = n('ShaderNodeBump', i={'Strength': .35, 'Distance': .05}); n.link(w.outputs[1], bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); out(n, b.outputs[0])
    world.box('counter', (0, 50, -1.2), (700, 200, 2.0), 'oak', .2); g = np.random.default_rng(7)
    look.plastic('wallp', (.30, .25, .20), (.22, .18, .14), (.40, .34, .28), .8, 8, .6, False, 3, .2, .3); world.box('wall', (0, 150, 80), (700, 4, 260), 'wallp', .5)
    cols = [(.55, .10, .08), (.10, .18, .40), (.60, .55, .45), (.12, .30, .18), (.70, .62, .20), (.25, .25, .27), (.80, .78, .74)]
    for k_, c_ in enumerate(cols): look.plastic('cl%d' % k_, c_, tuple(x * .7 for x in c_), tuple(min(1, x * 1.3) for x in c_), .9, 20, .5, False, 2, .2, .2)
    for z in (18, 52, 86):
        world.box('shelf', (0, 140, z), (700, 18, 2.4), 'oak', .3); x = -330.0
        while x < 330: w_ = g.uniform(14, 26); h_ = g.uniform(6, 13); world.box('fold', (x + w_ / 2, 138, z + 1.2 + h_ / 2), (w_ - 1.5, 15, h_), 'cl%d' % g.integers(len(cols)), 1.2); x += w_ + g.uniform(0, 4)
    for i in range(14):
        e = D.materials.new('bk%d' % i); e.use_nodes = True; nt = e.node_tree; nt.nodes.clear(); em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (1, .80, .55, 1); em.inputs[1].default_value = 6; o_ = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], o_.inputs[0])
        bm = mesh('bk', *sphere(2.2), 'tagw'); bm.data.materials[0] = e; bm.location = (-300 + 46 * i, 146, 112); bm.visible_shadow = False
def helix(r=.40, z0=.56, z1=1.08, turns=5, w=.045, k=12):
    t = np.linspace(0, 1, 40 * turns); P = []; F = []
    for i, u in enumerate(t):
        a = 2 * math.pi * turns * u; c = np.array([r * math.cos(a), r * math.sin(a), z0 + (z1 - z0) * u]); nr = np.array([math.cos(a), math.sin(a), 0]); up = np.array([0, 0, 1.0])
        for j in range(k): b = 2 * math.pi * j / k; P.append(c + w * (math.cos(b) * nr + math.sin(b) * up))
    for i in range(len(t) - 1):
        for j in range(k): F.append((i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j))
    return np.array(P), F
def shards2(n=34, seed=5):
    """thin curved slivers of the vial wall, not confetti"""
    g = np.random.default_rng(seed); O = []
    for _ in range(n):
        L_ = .12 + .3 * g.random(); a = g.uniform(.4, 1.0); pts = np.array([[0, 0], [L_, g.uniform(-.05, .05)], [L_ * g.uniform(.3, .7), L_ * a * .5]]); th = .018
        v = np.r_[np.c_[pts, np.zeros(3)], np.c_[pts, np.full(3, th)]]; v[:, 2] += .04 * np.sin(v[:, 0] * 6); o = mesh('sh2', v, [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], 'glass', smooth=False); o.rotation_euler = tuple(g.uniform(0, 6.28, 3)); O.append(o)
    return O, g.normal(size=(n, 3))
SX = 2.15          # the round stud on the flat side: the pin comes up through the shirt into the clutch right above it
class RTag:
    """the real hard tag (same mould as the long video): flat side down on the shirt, the stud over the pin.
    inside: a brass cone, four steel balls round the pin, two glass vials of ink in the swollen head. xray(k) fades the case clear"""
    def __init__(s):
        inkparts(); v, f = TM.shell(True, hollow=False); s.top = mesh('top', v, f.tolist(), 'tagw'); v, f = TM.shell(False, hollow=False); s.bot = mesh('bot', v, f.tolist(), 'tagw'); s.std = mesh('std', *(lambda v, f: (v, f.tolist()))(*TM.stud()), 'tagw')
        s.case = [s.top, s.bot, s.std]; s.cone = lathe('cone', [(.40, -.62), (.62, -.62), (.66, -.50), (.30, .55), (.13, .55), (.38, -.50)], 'brass', 48, -30, 210, cutmat='steel'); s.cone.location = (SX, 0, 0)
        s.balls = [mesh('ball', *sphere(.17), 'steel') for _ in range(4)]; s.pin = lathe('pin', [(0, -2.4), (.10, -2.4), (.10, .70), (.06, .80), (0, .82)], 'pinm', 24); s.pin.location = (SX, 0, 0)
        s.vials, s.inks = [], []
        for x, L in ((1.05, 2.3), (3.25, 1.9)):
            g = lathe('vial', [(0, 0), (.27, 0), (.30, .08), (.30, L - .12), (.25, L - .02), (.08, L), (0, L)], 'glass', 40); g.rotation_euler = (math.radians(-90), 0, 0); g.location = (x, -L / 2, .18); q = lathe('ink', [(0, .05), (.25, .05), (.25, L - .18), (0, L - .18)], 'inkl', 40); q.rotation_euler = g.rotation_euler; q.location = g.location; s.vials.append(g); s.inks.append(q)
        decal('tagw', 'tagtop', 'the.dan.studio', -3.35, -.55, 0.0, .9, .62); s.top.data.materials[0] = M['tagtop']; s.topm = 'tagtop'
        o_ = TM.outline(-.012); sv = np.r_[np.c_[o_, np.full(len(o_), -.035)], np.c_[o_, np.full(len(o_), .035)]]; nn = len(o_); s.seam = mesh('seam', sv, [(i, (i + 1) % nn, nn + (i + 1) % nn, nn + i) for i in range(nn)], 'stitch'); s.case.append(s.seam)
        s.spring = mesh('spring', *helix(), 'steel'); s.spring.location = (SX, 0, 0); s.wash = lathe('wash', [(.2, -.70), (.78, -.70), (.80, -.64), (.2, -.64)], 'steel', 48); s.wash.location = (SX, 0, 0)
        s.house = lathe('house', [(.69, -.66), (.75, -.66), (.75, 1.10), (.69, 1.10)], 'tagin', 64, -30, 210, cutmat='tagin'); s.house.location = (SX, 0, 0)
        s.ribs = []
        for q, g in zip(s.inks, s.vials): q.scale = (1, 1, .68); q.location = g.location
        s.bub = [mesh('bub', *sphere(.07), 'glass') for _ in s.vials]
        for b_, g in zip(s.bub, s.vials): b_.location = Vector(tuple(g.location)) + Vector((0, 1.6, .16))
        s.inner = [s.cone, s.pin, s.spring, s.wash, s.house] + s.ribs + s.balls + s.vials + s.inks + s.bub; s.root = empty('rtag', s.case + s.inner); s.grip(0); s.xray(0)
    def xray(s, k, vials=False):
        """k 0 = closed grey plastic, 1 = clear case; the vials show only when asked"""
        for o in s.case: o.data.materials[0] = M['tagx' if k > .5 else ('tagtop' if o is s.top else ('stitch' if o is s.seam else 'tagw'))]
        s.seam.hide_render = k > .5
        for o in s.inner: o.hide_render = k <= .5
        for o in s.vials + s.inks + s.bub: o.hide_render = not (vials and k > .5)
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
        collar(s.sh); counter(); bg = look.S.world.node_tree.nodes.get('Background')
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
        cam([(0, V(-10, -25, 36), V(1, 5, 1.5), 42), (d, V(-7, -17, 24), V(1.5, 4.5, 2.6), 50)], t, focus=p + V(0, 0, 1.2), fstop=7)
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
    def build(s): s.xlay(True); s.sd_, s.dv = shards2(34)
    def frame(s, t, d):
        tb = rel('k10', 'זכוכית') + .9; b = ease((t - tb) / .4); p = s.tag(.3, 0); s.t.root.matrix_world = Matrix.Translation((0, 0, 2.4)) @ s.t.root.matrix_world; s.t.top.rotation_euler = (0, math.radians(-19), 0); s.t.top.location = (0, 0, .6); s.t.xray(1, True); s.t.grip(1)
        for g, q in zip(s.t.vials, s.t.inks): g.hide_render = b > .02; q.scale = (1, 1, .68 * (1 - .85 * b))
        for i, (o, dv) in enumerate(zip(s.sd_, s.dv)): v = s.t.vials[i % 2].matrix_world @ Vector((0, 0, .9)); o.location = v + Vector(dv) * .6 * b + Vector((0, 0, -1.2 * b * b)); o.hide_render = b < .02
        c = s.t.root.matrix_world @ Vector((2.15, 0, .3)); cam([(0, V(c[0] - 3, c[1] - 13, c[2] + 7), c, 52), (d, V(c[0] - 2, c[1] - 10.5, c[2] + 5), c, 58)], t, focus=c, fstop=6)
@shot
class k11(Bench):
    """the ink bursts out and sinks deep into the cotton, the stain keeps growing"""
    def build(s): s.lay(key=.85); s.t = RTag(); look.area((-8, -12, 14), (0, 0, 2), 3, 520, WARM)
    def frame(s, t, d):
        p = s.tag(.2, 0); s.t.root.matrix_world = Matrix.Translation((0, 0, 1.6)) @ s.t.root.matrix_world; s.t.top.rotation_euler = (0, math.radians(-19), 0); s.t.top.location = (0, 0, .6); stain((C[0], C[1], 0), .8 + 7.5 * ease(t / (d * .95)) ** .7)
        cam([(0, V(-3, -16, 26), p, 48), (d, V(-5, -50, 78), V(1, 7, 0), 42)], t, focus=p + V(0, 0, 1), fstop=14)
if __name__ == '__main__': MC.main()
