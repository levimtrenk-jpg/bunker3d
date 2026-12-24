# "the bell on the shirt": every shot on our table, 1 unit = 1 cm.  python3 macro.py OUT WIDTH SAMPLES JOB/NJOBS "shots" [still]
import sys, os; D1 = os.path.dirname(os.path.abspath(__file__)); R1 = os.path.dirname(D1); sys.path[:0] = [D1, R1 + '/qr', R1 + '/common', R1 + '/humans']
import types, numpy as np; _q = types.ModuleType("qcode"); _q.QM = np.zeros((25, 25), int); _q.N = 25; _q.matrix = lambda *a, **k: _q.QM; sys.modules["qcode"] = _q          # the QR film's own code maker is not needed here
from base import *; import tagmesh as TM; from times import S as TIMES, rel
import time, glob, re; from parts import lathe
UP = Vector((0, 0, 1)); REG = {}
def shot(c): REG[c.__name__] = c; return c
def ribbon(name, col, rough, along=None):
    """rolled metal tape: fine lines along its length, a few straight scratches, one or two finger smears"""
    m, n = look.new(name); v = n.attr('rest', True); ln = n.noise(n.sc(v, (.5, 55, 55) if along is None else (40, 40, 40)), 1.0, 3, .7); l2 = n.noise(n.sc(v, (2.5, 160, 160) if along is None else (110, 110, 110)), 1.0, 2, .6); sm = n.ramp(n.noise(v, 1.5, 3, .6, .6), .55, .72); s1 = look.scratches(n, v, .8, .4); c = n.mix(n.ramp(ln, .32, .68), tuple(.82 * x for x in col), col); c = n.mix(n.m('MULTIPLY', s1, .5), c, (.95, .94, .92)); b = n('ShaderNodeBsdfPrincipled', i={'Metallic': 1.0}); bp = n('ShaderNodeBump', i={'Strength': .35, 'Distance': .003}); n.link(n.m('ADD', ln, n.m('MULTIPLY', l2, .5)), bp.inputs['Height']); n.link(c, b.inputs[0]); n.link(n.m('ADD', rough, n.m('ADD', n.m('MULTIPLY', sm, .025), n.m('MULTIPLY', l2, .05))), b.inputs['Roughness']); n.link(bp.outputs[0], b.inputs['Normal']); gl = n('ShaderNodeValue'); gl.name = 'glow'; gl.outputs[0].default_value = 0; b.inputs['Emission Color'].default_value = (1.0, .62, .22, 1); n.link(gl.outputs[0], b.inputs['Emission Strength']); out(n, b.outputs[0]); return m
def band(name):
    """the red stripe moulded round the middle of our tag"""
    m = M[name]; n = look.NT(m); b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); x = n('ShaderNodeSeparateXYZ'); n.link(n.attr('rest', True), x.inputs[0]); src = b.inputs['Base Color'].links[0].from_socket; g = n.ramp(n.m('ABSOLUTE', x.outputs[0]), .47, .44); n.link(n.mix(g, src, n.mix(1.0, n.mix(.55, src, (.24, .24, .24)), (2.3, .19, .11), blend='MULTIPLY')), b.inputs['Base Color'])
def paints():
    P = look.plastic; P('tagw', (.32, .302, .265), (.24, .224, .195), (.52, .50, .455), .50, 42, 1.4, False, .55, .34, 1.2, var=.45); P('tagin', (.34, .335, .32), (.22, .215, .205), (.60, .58, .54), .62, 60, 1.0, False, .7, .26, .5, var=.35); P('pcb', (.012, .085, .040), (.006, .045, .022), (.05, .20, .10), .55, 60, .8, False, .8, .3, .5); P('ic', (.014, .014, .016), (.006, .006, .007), (.12, .12, .12), .60, 90, 1.0, False, .6, .3, .5)
    ribbon('strip', (.78, .77, .75), .24); ribbon('strip2', (.50, .47, .43), .33); ribbon('cell', (.66, .655, .64), .30, 1.0)
def kit_tube(P, r, k=12, ref=(0, 0, 1)):
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; u = np.cross(T, ref); u /= np.linalg.norm(u, axis=1)[:, None] + 1e-9; w = np.cross(T, u); a = np.linspace(0, 2 * np.pi, k, endpoint=False); r = np.broadcast_to(np.asarray(r, float), (len(P),)); v = P[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * w[:, None]); n = len(P); i = np.arange(n * k).reshape(n, k); f = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4).tolist(); return v.reshape(-1, 3), f + [tuple(i[0][::-1]), tuple(i[-1])]
class Tag:
    """the case in two halves with a tray and the two ribbons. root = the lying tag"""
    def __init__(s, ribbons=True):
        v, f = TM.shell(True); s.top = empty('topg', [mesh('top', v, f.tolist(), 'tagw')]); v, f = TM.shell(False); s.bot = mesh('bot', v, f.tolist(), 'tagw'); T = [mesh('std', *(lambda v, f: (v, f.tolist()))(*TM.stud()), 'tagw')]; X = -.98
        for c, z in (((X, .46, -.33), (4.4, .09, .56)), ((X, -.46, -.33), (4.4, .09, .56)), ((X - 2.2, 0, -.33), (.09, 1.0, .56)), ((X + 2.2, 0, -.33), (.09, 1.0, .56)), ((X, 0, -.57), (4.4, .95, .07))): T.append(world.box('tr', c, z, 'tagin', .025))
        T += [world.box('rib', (x, y, -.38), (.07, .62, .44), 'tagin', .02) for x in (-2.6, -1.0, .6) for y in (-1.0, 1.0)] + [world.box('rib', (2.4, y, -.38), (1.5, .07, .44), 'tagin', .02) for y in (-.7, 0, .7)]
        s.tray = empty('tray', T); s.r1 = mesh('rib1', *TM.strip(3.9, .60, .022, .07), 'strip'); s.r2 = mesh('rib2', *TM.strip(3.75, .60, .030, .015), 'strip2'); s.base = empty('base', [s.bot, s.tray]); s.all = empty('tag', [s.top, s.base, s.r1, s.r2]); s.state()
    def state(s, lift=0, tilt=0, a=(0, 0), b=(0, 0), ra=0, rb=0):
        """lift = the lid above the case; a, b = (height, forward) of the two ribbons"""
        s.top.location = (0, .9 * lift, 2.6 * lift + .002); s.top.rotation_euler = (math.radians(tilt), 0, 0); s.r1.location = (-.98 * (1 - ease(a[0] / 2)), a[1], -.36 + a[0]); s.r2.location = (-.98 * (1 - ease(b[0] / 1.4)), b[1], -.47 + b[0]); s.r1.rotation_euler = (math.radians(ra), 0, 0); s.r2.rotation_euler = (math.radians(rb), 0, 0)
    def place(s, p, rx=0, rz=0): s.all.matrix_world = Matrix.Translation(Vector(p)) @ Euler((math.radians(rx), 0, math.radians(rz))).to_matrix().to_4x4()
def coin():
    """button cell, no maker's mark: can, seal ring, a plain plus"""
    a = lathe('cell', [(0, 0), (.86, 0), (.90, .03), (.90, .06), (1.0, .07), (1.0, .27), (.97, .30), (.10, .30), (0, .30)], 'cell', 90); b = [world.box('pl', (0, 0, .302), s_, 'ic', .004) for s_ in ((.46, .085, .012), (.085, .46, .012))]; return empty('coin', [a] + b)
def chip():
    q = [world.box('pcb', (0, 0, .06), (2.3, 1.7, .12), 'pcb', .03), world.box('ic', (0, 0, .21), (1.25, 1.0, .19), 'ic', .03)]
    for i in range(8):
        for sy in (-1, 1): x = -.52 + i * .149; q.append(mesh('leg', *leg(x, sy), 'cell'))
    for x, y in ((-.9, .55), (.9, .55), (.9, -.55)): q.append(world.box('sm', (x, y, .16), (.22, .13, .09), ('tagin', 'strip2')[x > 0], .015))
    return empty('chip', q)
def leg(x, sy, w=.05):
    P = [(.50, .25), (.60, .25), (.66, .14), (.78, .13), (.78, .11), (.64, .11), (.58, .22), (.50, .22)]; v = [(x + k * w, sy * y, z) for k in (-1, 1) for y, z in P]; n = len(P); f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]; return np.array(v), f
def rename(h):
    for o in h.kids: o.name = 'h1_' + o.name + '_'
def wood():
    """the planks of our table get a photographed grain: colour, pores and dents, darkened to the old walnut tone"""
    A = R1 + '/pigeon/assets/'; f = lambda k: next((p for p in glob.glob(A + '**/wood_table_worn*', recursive=True) if k in os.path.basename(p)), None); c_, d_ = f('diff') or f('col'), f('disp')
    for i, o in enumerate([o for o in D.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0] and re.match(r'pl\d+', o.data.materials[0].name)]):
        m, n = look.new(f'walnut{i}'); mp = n('ShaderNodeMapping', i={'Location': (3.7 * i, 1.9 * i, 0), 'Rotation': (0, 0, 0), 'Scale': (1 / 26,) * 3}); n.link(n('ShaderNodeNewGeometry').outputs['Position'], mp.inputs[0]); T_ = []
        for p, nc in ((c_, False), (d_, True)): im = D.images.load(p, check_existing=True); im.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'; q = n('ShaderNodeTexImage', image=im, projection='BOX'); q.projection_blend = .2; n.link(mp.outputs[0], q.inputs[0]); T_.append(q.outputs[0])
        v = n('ShaderNodeNewGeometry').outputs['Position']; c = n.mix(1.0, T_[0], (.50, .36, .27), blend='MULTIPLY'); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, .35, 4, .6), .35, .7), .45), c, n.mix(1.0, c, (.45, .40, .38), blend='MULTIPLY')); b = n('ShaderNodeBsdfPrincipled', i={'Specular IOR Level': .30}); n.link(c, b.inputs[0]); n.link(n.m('ADD', .46, n.m('MULTIPLY', n.noise(v, 2.2, 4, .6), .30)), b.inputs['Roughness']); bp = n('ShaderNodeBump', i={'Strength': .9, 'Distance': .05}); n.link(n.m('ADD', T_[1], n.m('MULTIPLY', n.noise(n.sc(v, (.6, 14, 14)), 1.0, 3, .7), .18)), bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); out(n, b.outputs[0]); o.data = o.data.copy(); o.data.materials[0] = m
class Desk:
    def __init__(s): s.build(); bpy.context.view_layer.update()
    def set(s, dy=-9, key=.9, rim=1.0, c=(0, 0, 2)): world.table(); [setattr(o.location, 'y', o.location.y + dy) for o in list(D.objects) if o.type == 'MESH' and o.name != 'Sphere' and o.dimensions.x < 400]; wood(); paints(); lights(c=c, key=key, rim=rim)
@shot
class s06(Desk):
    """the lid is up; a finger flicks the battery away, another flicks the chip away"""
    def build(s):
        s.set(); s.t = Tag(); s.t.place((0, 1.7, 1.05), 0, 6); s.c = coin(); s.k = chip(); s.a = Point((-.74, .42, -.52), (.45, -.25, .85), (-1, 0, -.25)); rename(s.a); s.b = Point((.74, .42, -.52), (-.45, -.25, .85), (1, 0, -.25), side='l'); look.area((-7, -10, 10), (0, 0, 1), 2.4, 520, WARM)
    def frame(s, t, d):
        o = ease((t + .25) / .5); s.t.state(o * 1.0 + .012 * math.sin(3 * t), 16 * o)
        for H_, O, x0, sg, t0 in ((s.a, s.c, -1.55, -1, rel('s06', 'סוללה') + .10), (s.b, s.k, 1.65, 1, rel('s06', 'מחשב') + .06)):
            u = t - t0; e = max(0, u); sl = (17 * e - 9 * e * e) if e < .9 else 8.0; r = 1.0 if sg < 0 else 1.15; edge = x0 - sg * r; app = 1 - ease((u + .34) / .32); back = ease((u - .20) / .40); fx = edge + sg * (min(sl, 1.6) if u > 0 else 0) - sg * (4.2 * app); O.location = (x0 + sg * sl, -1.7 + .10 * sl, .012 + (.9 * math.sin(min(1, e / .5) * math.pi) if sg < 0 and 0 < e < .5 else 0)); O.rotation_euler = (0, sg * (9 * e if e < .5 and sg < 0 else 0), -sg * 1.5 * sl); H_.put((fx - sg * 7 * back, -1.7 - 1.8 * app - 2.5 * back, .26 + 1.8 * app + 3.6 * back))
        cam([(0, V(-1.2, -17.5, 12.2), V(0, .2, 1.5), 45), (d, V(.8, -15.8, 11.1), V(0, .35, 1.6), 47)], t, focus=V(0, -.6, .8), fstop=8)
@shot
class s07(Desk):
    """two thin ribbons rise out of the case and catch the light"""
    def build(s): s.set(key=.75, rim=1.25); s.t = Tag(); s.t.place((0, 1.0, 1.05), 0, 6); look.area((-6, 7, 11), (0, 0, 3), 2.0, 700, COLD); look.area((0, -13, 16), (0, -.5, 3.4), 9, 620, (1.0, .84, .64), y=2.6); look.area((-7, -10, 10), (0, 0, 1), 2.4, 420, WARM)
    def frame(s, t, d):
        f = lambda t0: (lambda u: ease(u) + .05 * math.sin(min(1, max(0, u - .8)) * 9) * math.exp(-4 * max(0, u - .8)))((t - t0) / .55); a, b = f(.10), f(.34); q = .5 + .5 * math.sin(2.2 * t); s.t.state(1.0 + .012 * math.sin(3 * t) + .9 * a, 16, (3.1 * a + .05 * math.sin(2.6 * t), -1.6 * a), (1.75 * b + .05 * math.sin(2.4 * t + 1), -1.75 * b), 58 * a + 5 * math.sin(2.1 * t), 52 * b + 5 * math.sin(1.9 * t + 1.4)); cam([(0, V(1.4, -18.0, 11.2), V(0, .3, 2.0), 42), (d, V(-.7, -16.4, 9.2), V(0, .0, 3.0), 42)], t, focus=V(0, -.5, 1.05 + 2.4 * a), fstop=7)
def bell():
    """a small brass hand bell on its bracket: hammered mouth ring, wooden handle, clapper"""
    ribbon('bras', (.80, .50, .17), .27, 1.0); P = look.plastic; P('hw', (.20, .075, .028), (.10, .034, .012), (.42, .22, .10), .55, 24, 1.4, False, 1.5, .3, .5)
    out_ = [(1.78, 0), (1.80, .06), (1.76, .16), (1.62, .34), (1.42, .70), (1.24, 1.2), (1.12, 1.8), (1.02, 2.3), (.84, 2.62), (.50, 2.82), (.22, 2.90)]; in_ = [(.20, 2.76), (.46, 2.70), (.76, 2.50), (.92, 2.2), (1.03, 1.75), (1.15, 1.18), (1.33, .68), (1.53, .32), (1.68, .06)]; b = lathe('bell', out_ + in_, 'bras', 120); c = lathe('neck', [(0, 2.80), (.30, 2.86), (.30, 3.0), (.18, 3.1), (.18, 3.3), (.32, 3.42), (.36, 3.7), (.30, 4.3), (.36, 4.9), (.30, 5.3), (0, 5.42)], 'hw', 60); k = lathe('clap', [(0, 0), (.20, .03), (.30, .16), (.26, .32), (.10, .42), (.045, .5), (.045, 2.2), (0, 2.2)], 'bras', 40); q = empty('clapp', [k]); k.location.z = -2.2; q.location.z = 2.62; r = empty('bellr', [b, c, q]); return r, q
class Ringer:
    """a ribbon that shivers: same ribbon in several places at once is what the eye sees. set(amp)"""
    def __init__(s, l=5.6, w=.86, mat='strip'):
        s.v, f = TM.strip(l, w, .030, .06, 90); s.l = l; s.o = [mesh('rg', s.v, f, mat, rest=s.v)]; s.o += [mesh('gh', s.v, f, 'ghost', rest=s.v) for _ in range(4)]; s.root = empty('rgr', s.o)
    def set(s, amp, t):
        """amp in cm. the solid ribbon swings slowly enough for the camera, pale copies fill the span of the swing"""
        x = s.v[:, 0] / (s.l / 2); sh = np.cos(np.pi * x * .5) - .55
        for i, o in enumerate(s.o): u = math.sin(2 * math.pi * 11.3 * t) if i == 0 else (-1, -.55, .55, 1)[i - 1]; v = s.v.copy(); v[:, 2] += amp * u * sh; o.data.vertices.foreach_set('co', v.astype(np.float32).ravel()); o.data.update(); o.hide_render = i > 0 and amp < .015
def ghostmat():
    m, n = look.new('ghost'); a = n('ShaderNodeBsdfTransparent'); e = n('ShaderNodeEmission', i={'Color': (1.0, .74, .38), 'Strength': .55}); x = n('ShaderNodeMixShader', i={0: .06}); n.link(a.outputs[0], x.inputs[1]); n.link(e.outputs[0], x.inputs[2]); out(n, x.outputs[0])
def wavemat(name, col, e):
    """a clear shell of light, brighter at its rim, that fades with 'k'"""
    m, n = look.new(name); a = n('ShaderNodeBsdfTransparent'); q = n('ShaderNodeEmission', i={'Color': col, 'Strength': e * .45}); lw = n('ShaderNodeLayerWeight', i={'Blend': .30}); g = n('ShaderNodeValue'); g.name = 'k'; g.outputs[0].default_value = 1; x = n('ShaderNodeMixShader'); n.link(n.m('MULTIPLY', n.m('SUBTRACT', 1.0, n.m('MULTIPLY', n.m('POWER', lw.outputs['Facing'], 1.5), .7)), g.outputs[0], clamp=True), x.inputs[0]); n.link(a.outputs[0], x.inputs[1]); n.link(q.outputs[0], x.inputs[2]); out(n, x.outputs[0]); return m
class Waves:
    """rings of air pressure as thin bright arcs that travel from a to b"""
    def __init__(s, n, col, e=2.2, r=.035): s.n = n; s.r = r; s.m = [wavemat(f'wv{id(s)}{i}', col, e) for i in range(n)]; s.o = []; s.names = [f'wv{id(s)}{i}' for i in range(n)]
    def set(s, src, d, L):
        """L: list of (radius, strength); d = unit direction"""
        [D.objects.remove(o) for o in s.o]; s.o = []; d = Vector(d).normalized(); sd = d.cross(UP).normalized(); up = sd.cross(d)
        for i, (R, k) in enumerate(L[:s.n]):
            if k <= .01 or R <= .05: continue
            a = np.linspace(-.62, .62, 44); P = np.array([Vector(src) + (d * math.cos(x) + up * math.sin(x)) * R for x in a]); v, f = kit_tube(P, s.r * (1.0 + .05 * R) * (1 - np.abs(a / .62) ** 4 * .85), ref=tuple(sd)); M[s.names[i]].node_tree.nodes['k'].outputs[0].default_value = k * 1.6; s.o.append(mesh('w', v, f, s.names[i]))
@shot
class s08(Desk):
    """the ribbon and a brass bell ring together"""
    def build(s): s.set(key=.85, rim=1.1); ghostmat(); s.b, s.k = bell(); s.r = Ringer(); s.r.root.location = (.1, 0, 5.2); world.box('st', (-3.35, 0, 1.3), (.5, .5, 2.6), 'hw', .06) if 0 else None; look.area((0, -13, 15), (0, -.5, 3.4), 8, 520, (1.0, .84, .64), y=2.4)
    def frame(s, t, d):
        t0 = rel('s08', 'לצלצל'); u = max(0, t - t0); e = math.exp(-1.0 * u) if u else 0; pre = ease((t - t0 + .47) / .30) * (1 - ease((t - t0 + .15) / .15)); s.b.matrix_world = Matrix.Translation((0, 1.0, .35)) @ Matrix.Rotation(math.radians(-13 * pre + 11 * e * math.cos(9.5 * u) * (u > 0)), 4, 'Y'); s.k.rotation_euler = (0, math.radians(24 * pre - 27 * e * math.cos(9.5 * u + .5) * (u > 0)), 0); s.r.set(.42 * e, t); s.r.root.location = (.1, -.3, 7.6 + .04 * math.sin(2.5 * t)); s.r.root.rotation_euler = (math.radians(46), 0, math.radians(4)); cam([(0, V(-1.6, -21, 9.5), V(0, .4, 4.4), 50), (d, V(1.4, -18.4, 8.4), V(0, .3, 4.6), 52)], t, focus=V(0, 0, 4.6), fstop=8)
@shot
class s10(Desk):
    """close on the shivering ribbon, the counter runs up"""
    def build(s): s.set(key=.7, rim=1.2); ghostmat(); s.r = Ringer(4.7, .74); s.t = Tag(); s.t.place((0, 2.6, 1.05), 0, 4); s.t.r1.hide_render = True; look.area((0, -13, 15), (0, -.5, 4), 8, 620, (1.0, .84, .64), y=2.4)
    def frame(s, t, d):
        e = ease((t - rel('s10', 'לרעוד') + .1) / .6); s.r.set(.04 + .60 * e, t); s.t.state(1.9, 16, (0, 0), (0, 0)); s.r.root.location = (0, .2, 4.3); s.r.root.rotation_euler = (math.radians(50), 0, math.radians(3)); cam([(0, V(1.6, -15.5, 8.2), V(0, .3, 3.6), 43), (d, V(-1.0, -11.6, 6.8), V(0, .1, 3.9), 44)], t, focus=V(0, 0, 4.3), fstop=7)
@shot
class s12(Desk):
    """everything is quiet, only the ribbon still rings and sends rings of its own"""
    def build(s): s.set(key=.42, rim=.9); ghostmat(); s.r = Ringer(4.7, .74); s.w = Waves(5, (1.0, .60, .20), 4.0, .075); s.w2 = Waves(5, (1.0, .60, .20), 4.0, .075); s.t = Tag(); s.t.place((0, 2.6, 1.05), 0, 4); s.t.r1.hide_render = True; look.area((0, -13, 15), (0, -.5, 4), 8, 420, (1.0, .84, .64), y=2.4)
    def frame(s, t, d):
        e = .62 * math.exp(-.28 * t); s.r.set(e, t); s.t.state(1.9, 16, (0, 0), (0, 0)); s.r.root.location = (0, .2, 4.3); s.r.root.rotation_euler = (math.radians(50), 0, math.radians(3)); look.val('strip', .05); L = [(((t * 1.25 + i / 5) % 1.0), ) for i in range(5)]; [w.set((0, .2, 4.3), (sg, -.10, .06), [(2.5 + 4.0 * u, (1 - u) ** .8 * min(1, u * 6)) for u, in L]) for w, sg in ((s.w, 1), (s.w2, -1))]; cam([(0, V(-1.0, -13.6, 7.4), V(0, .1, 3.7), 42), (d, V(.8, -17.5, 8.6), V(.0, .1, 3.7), 46)], t, focus=V(0, 0, 4.3), fstop=7)
@shot
class s15(Desk):
    """a price ticket with the hidden ribbon under its sticker slides over the pad on the counter; the ringing dies"""
    def build(s):
        s.set(key=.85); ghostmat(); look.rubber('pad', (.030, .034, .040), (.10, .105, .11)); P = look.plastic; P('padf', (.10, .105, .115), (.06, .062, .07), (.34, .34, .33), .5, 40, 1.4, False, 1.5, .36, 1.0); P('card', (.62, .55, .43), (.50, .43, .32), (.80, .75, .64), .82, 60, 1.6, False, .8, .16, .25); P('stk', (.70, .69, .66), (.58, .57, .53), (.84, .83, .80), .62, 70, .7, False, .5, .26, .4); look.glowmat('led', (.12, 1.0, .35), 2.0); world.box('p0', (0, .6, .32), (10.5, 9.0, .64), 'padf', .22); world.box('p1', (0, .6, .67), (9.0, 7.4, .10), 'pad', .10); world.box('ld', (4.72, -3.3, .66), (.30, .16, .05), 'led', .02)
        s.c = empty('tk', [world.box('cd', (0, 0, .03), (4.2, 6.6, .055), 'card', .012), world.box('sk', (0, -.6, .072), (4.0, 1.25, .030), 'stk', .01)]); s.r = Ringer(3.5, .56); s.w = Waves(4, (1.0, .60, .20), 4.0, .06); s.h = Pinch(side='r')
    def frame(s, t, d):
        x = 9.0 - 6.2 * ease((t - .05) / .8) - 4.8 * ease((t - rel('s15', 'משטח') - .05) / .75); q = V(x, -.2, 1.02 + .10 * math.sin(3 * t)); s.c.matrix_world = Matrix.Translation(Vector(q)) @ Matrix.Rotation(math.radians(6), 4, 'Z'); k = 1 - ease((t - rel('s15', 'משתיק')) / .45); s.r.set(.30 * k, t); s.r.root.location = q + V(.07, -.6, .55); s.r.root.rotation_euler = (math.radians(30), 0, math.radians(6)); L = [((t * 1.6 + i / 4) % 1.0) for i in range(4)]; s.w.set(tuple(q + V(0, -.6, .6)), (-.6, -.2, 1), [(.8 + 3.5 * u, k * (1 - u) ** 1.3 * min(1, u * 6)) for u in L]); s.h.pose(q + V(1.75, 2.75, .02), (-.62, -.60, -.42), (.30, -.10, .95)); cam([(0, V(1.0, -18, 13), V(.4, 0, 1.0), 48), (d, V(-.6, -16, 11.5), V(-.4, 0, .9), 50)], t, focus=V(0, -.5, 1.0), fstop=8)
def main():
    O, WD, SMP, job, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5].split(); names = names or [q[0] for q in TIMES if q[0] in REG]; still = len(sys.argv) > 6; os.makedirs(O, exist_ok=True); k, n = map(int, job.split('/')); LIM = float(os.environ.get('LIMIT', 999)); todo = []
    for nm in names:
        nm, *u = nm.split('@'); q = next(x for x in TIMES if x[0] == nm)
        if nm not in REG: continue
        f0, f1 = round(q[1] * FPS), round(min(q[2], LIM) * FPS)
        if still: u_ = float(u[0]) if u else q[3]; todo.append((nm, f0 + round((f1 - f0 - 1) * u_), f'{nm}{"_" + u[0] if u else ""}.png'))
        else: a, b = map(int, os.environ.get('FRM', '0-99999').split('-')); todo += [(nm, f, f'f{f:04d}.png') for f in range(f0, f1) if f % int(os.environ.get('STEP', 1)) == 0 and a <= f <= b]
    if still: todo = todo[k::n]
    else: q = -(-len(todo) // n); todo = todo[k * q:(k + 1) * q]
    cur = None
    for nm, f, fn in todo:
        t0 = time.time()
        if nm != cur: SH = begin(REG[nm], WD, SMP); cur = nm; print(nm, 'built', f'{time.time() - t0:.1f}s', flush=True); t0 = time.time()
        if os.environ.get('CROP'): b_ = [float(q_) for q_ in os.environ['CROP'].split(',')]; rr = look.S.render; rr.use_border = True; rr.use_crop_to_border = True; rr.border_min_x, rr.border_max_x, rr.border_min_y, rr.border_max_y = b_
        q = next(x for x in TIMES if x[0] == nm); look.S.render.use_motion_blur = False; SH.frame(f / FPS - q[1], q[2] - q[1]); look.render(f'{O}/{fn}'); print(nm, f, f'{time.time() - t0:.1f}s', 'mem', round(__import__('resource').getrusage(0).ru_maxrss / 1e6, 1), flush=True)
if __name__ == '__main__': main()
