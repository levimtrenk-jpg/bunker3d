# "can a flamingo turn blue?": all shots.   python3 film.py OUTDIR WIDTH SAMPLES JOB/NJOBS "shots" [still]      env STEP FRM LIMIT THR FAST
import os, sys, time
FD = os.path.dirname(os.path.abspath(__file__)); R1 = os.path.dirname(FD); sys.path[:0] = [R1 + '/pigeon']
import film as PF; from film import *; REG.clear(); PF.SHOTS.clear(); sys.path.insert(0, FD)
from models import *; import models as MD
from times import S as TIMES, rel
A_ = lambda d: math.radians(d)
EIL = dict(sun=(math.cos(A_(70)), math.sin(A_(70)), .25), far=5200, near=60, warm=(.86, .62, .50), cool=(.60, .66, .78), max=.55)
def gd(x, y):
    """salt flats of Eilat: wet sand shore in front (y < ~1.6), shallow brine beyond, low dykes far off"""
    x, y = np.asarray(x, float), np.asarray(y, float); sh = 1.6 + .5 * pn(x / 3.0, 7.0) + .25 * pn(x / .8, 3.0); z = .05 - .17 * ss(y, sh - .4, sh + .6) + .012 * fb(x / .6, y / .6, 3) + .004 * fb(x / .07, y / .07, 2)
    dk = np.exp(-((y - 260 - 20 * pn(x / 200, 1.0)) / 4) ** 2) * .9; return z + dk
def mountains():
    """the red granite mountains of Eilat behind the ponds"""
    scan('redrock', 'aerial_rocks_02', 60, 'world', tint=(1.75, .78, .50), sat=1.3, val=.85, bump=1.0, dist=1.5, haze=True); n = 420; x = np.linspace(-3500, 3500, n); y = np.linspace(1300, 4200, 140); X, Y = np.meshgrid(x, y); t = (Y - 1300) / 2900
    Z = (90 + 520 * ss(t, 0, .55)) * (.55 + .45 * fb(X / 900, Y / 900, 4)) + 110 * np.abs(fb(X / 420 + 3, Y / 420, 3)) * ss(t, .05, .4) + 28 * fb(X / 90, Y / 90, 3) - 40; Z = Z * (1 - .6 * ss(np.abs(X + 300), 2400, 3500)); return poly('mtn', np.stack([X.ravel(), Y.ravel(), Z.ravel()], -1), grid(n, 140), 'redrock')
def pondworld(s, az=58, el=26, near=(-6, 6, -4, 10), step=.04, water=True):
    sky(hdr='kloofendal_48d_partly_cloudy_puresky_2k', topk=.4, top=(.45, .62, .95), light=.65, view=1.0, sat=1.15, tint=(1.03, 1.0, .96), sun_az=az + 180, src_az=0, hi=.6, gam=1.0); s.sun = sun(az + 180, el, 5.0, (1.0, .87, .70), .6)
    plain('saltsand', (.50, .40, .30), .92, (.36, .28, .20), 14, 1.6, .008, kind='world', dirt=(.90, .88, .84), dk=.22, dsc=2.2); x0, x1, y0, y1 = near; X, Y = np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step)); g = poly('gnear', np.stack([X.ravel(), Y.ravel(), gd(X, Y).ravel()], -1), grid(X.shape[1], X.shape[0]), 'saltsand')
    X, Y = np.meshgrid(np.linspace(-900, 900, 300), np.linspace(-60, 1500, 300)); Z = gd(X, Y); Z[(np.abs(X) < -x0 - .5) & (Y > y0 + .5) & (Y < y1 - .5)] -= .3; poly('gfar', np.stack([X.ravel(), Y.ravel(), Z.ravel()], -1), grid(300, 300), 'saltsand'); mountains()
    if water:
        m, n = look.new('brine'); v = n('ShaderNodeNewGeometry').outputs['Position']; b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (.14, .11, .13, 1), 'Roughness': .025, 'IOR': 1.34, 'Specular IOR Level': .55}); q = n('ShaderNodeBump', i={'Strength': .25, 'Distance': .004}); n.link(n.m('ADD', n.noise(vmul(n, v, (1, 1.6, 1)), 3.0, 4, .5), n.m('MULTIPLY', n.noise(v, 14, 3), .4)), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal'])
        vo = n('ShaderNodeVolumeAbsorption', i={'Color': (.95, .72, .74, 1), 'Density': 1.2}); o = n('ShaderNodeOutputMaterial'); hz = look.M['saltsand'].node_tree.nodes.get('hz'); n.link(b.outputs[0], o.inputs[0])
        v_, f_ = box((0, 600, -.25), (1800, 1300, .32)); poly('water', v_, f_, 'brine', smooth=False)
def flock(s, n=16, box_=(-9, 9, 6, 40), seed=5, avoid=()):
    """far flamingos: three low-detail birds, copied many times (feeding, upright, looking)"""
    g = np.random.default_rng(seed); src = []
    for k, (p, sd) in enumerate((('feed', 11), ('up', 12), ('look', 13))): f = Flamingo(f'far{k}', .35, sd, sfx='far'); f.neck(p); f.root.location = (0, -999 - k * 5, 0); src.append(f)
    s.far = []
    for i in range(n):
        x, y = g.uniform(*box_[:2]), g.uniform(*box_[2:])
        if any(math.hypot(x - a, y - b) < r for a, b, r in avoid): continue
        f = src[g.choice(3, p=(.55, .3, .15))]; e = link(D.objects.new('flk', None)); e.location = (x, y, gd(x, y) + Flamingo.H * .98); e.rotation_euler = (0, 0, g.uniform(0, 6.28)); sc_ = g.uniform(.92, 1.06); e.scale = (sc_,) * 3
        for o in [*f.objs, *f.legsob, *f.dyn]: q = D.objects.new('flkp', o.data); q.matrix_world = Matrix.Translation((0, 0, 0)); q.parent = e; q.matrix_parent_inverse = Matrix(); q.matrix_basis = o.matrix_basis.copy(); link(q)
        s.far.append(e)
class Pond(Shot):
    haze = EIL; expo = -.25
@shot
class f01(Pond):
    """hook: a flamingo at the edge of the salt pond looks down at a bowl heaped with blueberries; for a moment it is all blue"""
    def build(s):
        pondworld(s); s.fl = Flamingo('hero', 1.0, 1); s.fl.put((-.35, .9, gd(-.35, .9)), -12); s.bw, s.B = bowl((.20, .78, float(gd(.20, .78)) - .005)); flock(s, 9, (-10, 10, 9, 45), 7)
        area((-1.8, -1.5, 2.2), (0, .6, .9), 1.5, 55, (1.0, .9, .8)); area((2.5, 2.0, 1.5), (0, .8, 1.0), 1.0, 60, (.8, .85, 1.0))
    def frame(s, t, d):
        s.set(t); k = rel('f01', 'לכחול'); u = ease((t - .2) / 1.3); s.fl.neck('up', 'look', u, (0, .02 * math.sin(t * 1.3), 0)); bl = float(ss(t, k - .05, k + .12)); setpk(1.0, bl)
        kcam([(0, V(.42, -1.00, .62), V(-.05, .85, 1.06), 30), (k - .1, V(.34, -.86, .60), V(-.05, .85, 1.10), 30), (d, V(.38, -.94, .62), V(-.05, .85, 1.12), 30)], t, focus=(-.1, .85, .9), fstop=6, shake=.004)
@shot
class f02(Pond):
    """a grey chick on its mud nest; the camera rises past the pink parent standing over it"""
    def build(s):
        pondworld(s, near=(-5, 5, -4, 8)); s.ne, z = nest((0, .9, float(gd(0, .9)) - .03)); s.ch = chick(); s.ch.location = (0, .9, z - .01); s.ch.rotation_euler = (0, 0, A_(160)); s.fl = Flamingo('par', 1.0, 3); s.fl.put((.45, 1.25, gd(.45, 1.25)), -150); s.fl.neck('look')
        nest((-1.6, 2.6, float(gd(-1.6, 2.6)) - .03)); nest((1.9, 3.4, float(gd(1.9, 3.4)) - .03)); flock(s, 10, (-8, 8, 4, 30), 9, [(0, .9, 1.5), (.45, 1.25, 1)]); area((-1.2, -.8, 1.4), (0, .9, .4), 1.0, 60, (1.0, .9, .8))
    def frame(s, t, d):
        s.set(t); k = rel('f02', 'ורוד'); s.fl.neck('look', 'rest', ease((t - .5) / 2.5), (0, 0, 0)); s.ch.rotation_euler = (0, 0, A_(160 + 8 * math.sin(t * 2.1)))
        kcam([(0, V(.05, .30, .32), V(0, .90, .22), 45), (k - .55, V(.08, .27, .34), V(.0, .90, .23), 45), (k + .4, V(.45, -.55, .80), V(.38, 1.2, 1.08), 32), (d, V(.48, -.65, .86), V(.38, 1.2, 1.14), 32)], t, focus=(0, .9, .26) if t < k - .2 else (.4, 1.2, 1.1), fstop=5, shake=.004)
@shot
class f03(Pond):
    """wide: the salt ponds of Eilat, red mountains behind, a flock wading; one in front sweeps its upside-down head through the water"""
    def build(s):
        pondworld(s, near=(-8, 8, -3, 14), step=.05); s.fl = Flamingo('hero', 1.0, 1); s.fl.put((.35, 2.1, gd(.35, 2.1)), -70); flock(s, 40, (-12, 14, 3.2, 70), 3, [(.35, 2.1, 1.6), (-.6, -1, 2.5)])
    def frame(s, t, d):
        s.set(t); sw = .06 * math.sin(t * 3.2); s.fl.neck('look', 'feed', ease((t - .3) / 1.4), (0, sw * ease((t - 1.4) / .5), 0))
        kcam([(0, V(-.9, -1.0, .45), V(.6, 6, .95), 28), (d, V(-.55, -.45, .38), V(.5, 5, .70), 30)], t, focus=(.35, 2.1, .6), fstop=8, shake=.004)
class Under(Shot):
    haze = None; expo = 0.0
@shot
class f04(Under):
    """under the brine, 10x: orange brine shrimp beat their legs through pink-lit water"""
    def build(s):
        shrimpmat(); plain('pupil', (.004, .004, .005), .05, spec=.6, coat=1.0, bump=0); w = D.worlds.new('w'); look.S.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.16, .07, .09, 1); bg.inputs[1].default_value = 1.0
        g = np.random.default_rng(2); s.S = [Shrimp(V(g.uniform(-.25, .35), g.uniform(-.1, .9), g.uniform(-.15, .2)), V(g.uniform(-1, 1), g.uniform(-.3, .3), g.uniform(-.2, .3)), i, g.uniform(.8, 1.2)) for i in range(22)]; s.S[0] = Shrimp(V(.06, .05, .0), V(-1, .25, .1), 99, 1.0)
        m, n = look.new('vol'); sc_ = n('ShaderNodeVolumePrincipled', i={'Color': (.95, .55, .45, 1), 'Density': .22, 'Anisotropy': .45}); o = n('ShaderNodeOutputMaterial'); n.link(sc_.outputs[0], o.inputs[1]); v_, f_ = box((0, .4, 0), (3, 3, 2)); poly('vol', v_, f_, 'vol', smooth=False)
        emit('mote', (1.0, .85, .75), 1.5); mv, mf = sphere(8, 5); P = np.c_[g.uniform(-.6, .6, 300), g.uniform(-.3, 1.2, 300), g.uniform(-.4, .4, 300)]; poly('motes', np.concatenate([mv * g.uniform(.0006, .0016) + p for p in P]), np.concatenate([mf + i * len(mv) for i in range(len(P))]), 'mote')
        l = area((.2, .3, 1.4), (0, .2, 0), .5, 140, (1.0, .82, .66)); area((-1.0, -.6, .3), (0, .1, 0), .8, 25, (.6, .7, 1.0))
    def frame(s, t, d):
        s.set(t); [q.frame(t) for q in s.S]; kcam([(0, V(.16, -.22, .06), V(.10, .04, -.005), 60), (d, V(.11, -.20, .05), V(.08, .04, -.005), 60)], t, focus=(.10, .04, 0), fstop=4, shake=.002)
class Studio(Shot):
    haze = None; expo = 0.0
def studio(col=(.12, .05, .05), k=1.0):
    w = D.worlds.new('w'); look.S.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (*col, 1); bg.inputs[1].default_value = k
@shot
class f05(Studio):
    """macro: a white feather; glowing orange specks run up the shaft and the pink spreads behind them to the tip"""
    def build(s):
        studio((.10, .045, .05)); v, f, fu = feather(); feathermat2('fea', (.86, .84, .80), (.92, .26, .33)); s.F = poly('feather', v, f, 'fea', tags=dict(fu=fu)); s.F.rotation_euler = (A_(-60), A_(-25), A_(-10))
        emit('glow', (1.0, .45, .08), 30); s.g = np.random.default_rng(3); sv, sf = sphere(8, 5); s.sp = [poly('sp', sv * s.g.uniform(.0012, .0025), sf, 'glow') for _ in range(40)]; s.off = s.g.uniform(0, 1, 40); s.side = s.g.uniform(-1, 1, 40)
        area((.1, -.3, .5), (.1, 0, 0), .5, 25, (1, .9, .85)); area((-.4, .3, -.1), (.1, 0, 0), .6, 12, (1, .55, .5))
    def frame(s, t, d):
        s.set(t); fr = -.05 + 1.15 * ease(t / (d * .95)); fval('fea', 'fr', fr); m = s.F.matrix_world
        for o, q, sd in zip(s.sp, s.off, s.side): u = fr + .04 - .25 * q; o.location = m @ Vector((u * .30, sd * .05 * max(0, min(1, (fr - u) * 3)), 0)); o.hide_render = not (0 < u < 1.0)
        c = np.array(m @ Vector((.15, 0, 0))); kcam([(0, c + V(-.05, -.38, .05), c + V(-.01, 0, 0), 50), (d, c + V(.03, -.35, .04), c + V(.02, 0, 0), 50)], t, focus=tuple(c), fstop=5, shake=.002)
@shot
class f06(Pond):
    """at the zoo: a flamingo by its pool, food tray of orange pellets; without the colour it pales almost to white"""
    haze = None
    def build(s):
        sky(hdr='kloofendal_48d_partly_cloudy_puresky_2k', topk=.4, top=(.45, .62, .95), light=.7, view=1.0, sat=1.1, sun_az=220, hi=.6, gam=1.0); sun(220, 35, 4.5, (1.0, .90, .76), .8); scan('grass', 'forrest_ground_01', 1.2, 'world', tint=(.75, .95, .55), sat=1.1, bump=1, dist=.01)
        X, Y = np.meshgrid(np.arange(-6, 6, .06), np.arange(-3, 9, .06)); Z = .01 * fb(X / .5, Y / .5, 3); poly('lawn', np.stack([X.ravel(), Y.ravel(), Z.ravel()], -1), grid(X.shape[1], X.shape[0]), 'grass')
        scan('conc', 'coast_sand_rocks_02', .6, 'world', tint=(1.1, 1.05, 1.0), sat=.2, val=1.2, bump=.4); v_, f_ = box((1.4, 2.3, .03), (2.4, 1.6, .08), bev=.03); poly('rim', v_, f_, 'conc'); m, n = look.new('pool'); b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (.4, .7, .75, 1), 'Roughness': .03, 'Transmission Weight': .9, 'IOR': 1.33}); out(n, b.outputs[0], False); v_, f_ = box((1.4, 2.3, .075), (2.2, 1.4, .01)); poly('poolw', v_, f_, 'pool')
        scan('planks', 'weathered_brown_planks', .9, 'world', tint=(1.0, .9, .8), bump=1, dist=.01); [poly('post', *box((x, 4.2, .6), (.09, .09, 1.2), bev=.01), 'planks') for x in np.arange(-5, 5.1, 1.4)]; [poly('rail', *box((0, 4.2, z), (10.2, .05, .14), bev=.01), 'planks') for z in (.45, 1.05)]
        s.fl = Flamingo('zoo', 1.0, 6); s.fl.put((-.35, 1.3, 0), -15); plain('tray', (.55, .56, .58), .35, sc=40, metal=.9); plain('pellet', (.90, .40, .08), .6, (.7, .25, .05), 300, .8, .0008); poly('tray', *tube([(.32, 1.1, .0), (.32, 1.1, .06)], .16, 32), 'tray'); g = np.random.default_rng(1); sv, sf = sphere(8, 6)
        P = np.c_[.32 + g.normal(0, .06, 160), 1.1 + g.normal(0, .06, 160), .062 + g.uniform(0, .02, 160)]; poly('pellets', np.concatenate([sv * (.007, .007, .005) + p for p in P]), np.concatenate([sf + i * len(sv) for i in range(len(P))]), 'pellet')
        f2 = Flamingo('zoo2', .5, 8, 'flf'); f2.put((2.1, 3.0, 0), -150); f2.neck('feed'); area((-1.5, -1.0, 2.0), (0, 1.2, .8), 1.5, 90, (1, .92, .85))
    def frame(s, t, d):
        s.set(t); k = rel('f06', 'דוהה'); setpk(1.0 - .88 * float(ss(t, k - .5, k + 1.0)), 0); s.fl.neck('rest', 'look', ease((t - .3) / 1.5), (0, .02 * math.sin(t * 1.1), 0))
        kcam([(0, V(.55, -.80, .75), V(-.15, 1.3, .80), 30), (d, V(.40, -.62, .80), V(-.15, 1.3, .90), 30)], t, focus=(-.2, 1.3, .9), fstop=5.6, shake=.004)
@shot
class f07(Pond):
    """the flamingo dips its bill into the bowl and gulps blueberries"""
    def build(s):
        pondworld(s); s.fl = Flamingo('hero', 1.0, 1); s.fl.put((-.35, .55, gd(-.35, .55)), -10); s.bw, s.B = bowl((.14, .42, float(gd(.14, .42)) - .005)); flock(s, 9, (-10, 10, 9, 45), 7); area((-1.8, -1.5, 2.2), (0, .6, .9), 1.5, 55, (1.0, .9, .8))
    def frame(s, t, d):
        s.set(t); u = ease(t / .7) if t < 1.2 else 1 - .25 * ease((t - 1.2) / .3) + .25 * ease((t - 1.6) / .3); s.fl.neck('look', 'bowl', u, (0, 0, .01 * math.sin(t * 12) * (t > .7))); n = int(14 * max(0, t - .6) / (d - .6))
        for i, b in enumerate(s.B): b.hide_render = i < n
        kcam([(0, V(.85, -.60, .35), V(.05, .45, .28), 36), (d, V(.70, -.50, .30), V(.08, .45, .22), 38)], t, focus=(.14, .42, .12), fstop=5, shake=.004)
@shot
class f08(Studio):
    """inside: a blueberry sinks into the gut, its purple bleeds out in clouds that fade to nothing before the white feathers"""
    def build(s):
        studio((.20, .09, .05), .8); berrymat(); g = np.random.default_rng(4); s.b = poly('berry', *berry(V(0, 0, 0), .05, g), 'berry')
        m, n = look.new('ink'); s.ink = m; vv = n('ShaderNodeValue'); vv.name = 'k'; vv.outputs[0].default_value = 1; c = n.mix(n.ramp(vv.outputs[0], .2, .9), (.55, .52, .48), (.22, .015, .55)); vo = n('ShaderNodeVolumePrincipled', i={'Anisotropy': .2}); n.link(c, vo.inputs['Color']); n.link(n.m('MULTIPLY', n.m('MULTIPLY', vv.outputs[0], 30.0), n.ramp(n.noise(n('ShaderNodeNewGeometry').outputs['Position'], 60, 4, .6), .45, .75)), vo.inputs['Density']); tr = n('ShaderNodeBsdfTransparent'); o = n('ShaderNodeOutputMaterial'); n.link(tr.outputs[0], o.inputs[0]); n.link(vo.outputs[0], o.inputs[1])
        sv, sf = sphere(10, 7); s.P0 = g.normal(0, .015, (90, 3)); s.Vv = g.normal(0, 1, (90, 3)) * (.04, .015, .03) + V(.11, 0, .01); s.R = g.uniform(.008, .016, 90); s.blobs = []; s.sv, s.sf = sv, sf
        v, f, fu = feather(.40, .10, 80); feathermat2('wfea', (.86, .84, .80), (.86, .84, .80)); fo = poly('wf', v, f, 'wfea', tags=dict(fu=fu)); fo.location = (.42, .10, -.12); fo.rotation_euler = (A_(70), A_(-10), A_(100))
        area((-.2, -.5, .5), (0, 0, 0), .6, 40, (1, .85, .7)); area((.6, .4, .3), (.3, 0, 0), .6, 15, (1, .7, .5))
    def frame(s, t, d):
        s.set(t); s.b.location = (0, 0, -.02 * t); k = ease((t - .25) / 1.0); s.b.scale = (1 - .35 * k,) * 3
        for o in s.blobs: D.objects.remove(o)
        s.blobs = []; age = max(0, t - .3); P = s.P0 + s.Vv * age * (1 + .5 * age); R = s.R * (1 + .8 * age); fade = float(np.clip(1.25 - .55 * age, 0, 1)); s.ink.node_tree.nodes['k'].outputs[0].default_value = fade
        if age > 0 and fade > .02: s.blobs.append(poly('ink', np.concatenate([s.sv * r + p for p, r in zip(P, R)]), np.concatenate([s.sf + i * len(s.sv) for i in range(len(P))]), 'ink'))
        kcam([(0, V(.04, -.55, .08), V(.05, 0, -.01), 45), (d, V(.12, -.60, .09), V(.14, 0, -.02), 45)], t, focus=(.04, 0, 0), fstop=8, shake=.002)
class River(Shot):
    haze = None; expo = -.1
def riverworld(s):
    sky(hdr='kloofendal_48d_partly_cloudy_puresky_2k', topk=.3, light=.6, view=1.0, sat=1.1, sun_az=200, hi=.6, gam=1.0); sun(200, 30, 4.0, (1.0, .9, .78), 1.0); m, n = look.new('river'); v = n('ShaderNodeNewGeometry').outputs['Position']; b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (.12, .25, .22, 1), 'Roughness': .05, 'Specular IOR Level': .6}); q = n('ShaderNodeBump', i={'Strength': .3, 'Distance': .01}); n.link(n.noise(vmul(n, v, (1, 3, 1)), 2.5, 4), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); out(n, b.outputs[0], False); poly('riv', [(-60, -10, 0), (60, -10, 0), (60, 80, 0), (-60, 80, 0)], [(0, 1, 2, 3)], 'river')
    scan('bark2', 'weathered_brown_planks', .25, 'world', tint=(.8, .7, .6), bump=1.5, dist=.006); P = sdf.catmull([(-1.2, .3, .55), (-.4, .2, .62), (.05, .15, .60), (.6, .05, .70)], 40); poly('branch', *tube(P, np.linspace(.035, .015, 40) * (1 + .1 * np.sin(np.linspace(0, 30, 40))), 14), 'bark2')
    plain('reed', (.30, .42, .12), .6, (.45, .45, .20), 30, .5); g = np.random.default_rng(5); R = []
    for i in range(160): x, y = g.uniform(-6, 6), g.uniform(1.5, 7); h = g.uniform(1.0, 2.2); R.append(tube([(x, y, 0), (x + g.normal(0, .05), y, h * .5), (x + g.normal(0, .15), y + g.normal(0, .1), h)], np.linspace(.008, .002, 3), 5))
    poly('reeds', *merge(R), 'reed')
@shot
class f09(River):
    """a kingfisher perched on a branch over a green stream, electric blue in the sun"""
    def build(s):
        riverworld(s); s.k = kingfisher(); s.k.put((.05, .15, .60 + .065), (-.6, -1, 0)); area((.6, -1.0, 1.2), (0, .15, .65), .6, 30, (1, .95, .88))
    def frame(s, t, d):
        s.set(t); s.k.root.rotation_mode = 'QUATERNION'; kcam([(0, V(.55, -.75, .78), V(.04, .15, .68), 55), (d, V(.42, -.62, .74), V(.04, .15, .68), 60)], t, focus=(.05, .15, .67), fstop=4, shake=.003)
@shot
class f10(River):
    """close on the kingfisher's back: as the camera swings, the blue flares and dies with the angle of the light"""
    def build(s):
        riverworld(s); s.k = kingfisher(); s.k.put((.05, .15, .60 + .065), (-.6, -1, 0)); s.l = area((.6, -1.0, 1.2), (0, .15, .65), .3, 60, (1, .95, .88))
    def frame(s, t, d):
        s.set(t); a = A_(-60 + 80 * ease(t / d)); s.l.location = (.05 + .9 * math.cos(a), .15 + .9 * math.sin(a), 1.1); s.l.rotation_euler = (Vector((.05, .15, .66)) - s.l.location).to_track_quat('-Z', 'Y').to_euler()
        kcam([(0, V(.34, .40, .84), V(.04, .15, .68), 70), (d, V(.20, .50, .86), V(.04, .15, .68), 70)], t, focus=(.04, .15, .69), fstop=4.5, shake=.002)
@shot
class f11(Studio):
    """macro of a kingfisher feather: the feather itself is brown; white light goes in, only blue comes back out"""
    def build(s):
        studio((.03, .035, .045), .6); v, f, fu = feather(); feathermat2('kfea', (.12, .06, .025), (.12, .06, .025), blue=(.0, .10, .80)); s.F = poly('kf', v, f, 'kfea', tags=dict(fu=fu)); s.F.rotation_euler = (A_(-25), 0, A_(-20))
        emit('beamw', (1, 1, 1), 4); emit('beamb', (.0, .18, 1.0), 6); s.inb = [poly('bw', *tube([(-.02 + .03 * i, -.30, .22), (.10 + .03 * i, 0, .005)], .0012, 8), 'beamw') for i in range(3)]; s.outb = [poly('bb', *tube([(.10 + .03 * i, 0, .005), (.25 + .03 * i, -.28, .20)], .0012, 8), 'beamb') for i in range(3)]
        area((.1, -.4, .4), (.1, 0, 0), .4, 9, (1, 1, 1)); area((.3, .3, .3), (.1, 0, 0), .6, 4, (1, .8, .6))
    def frame(s, t, d):
        s.set(t); a = ease((t - .15) / .5); b = ease((t - .65) / .5); fval('kfea', 'bl', .9 * b)
        for i, o in enumerate(s.inb): o.scale = (1, 1, 1); o.hide_render = a < .05
        for o in s.outb: o.hide_render = b < .05
        kcam([(0, V(.13, -.30, .17), V(.14, 0, -.01), 40), (d, V(.15, -.33, .19), V(.15, 0, -.01), 40)], t, focus=(.14, 0, 0), fstop=6, shake=.002)
@shot
class f12(Pond):
    """the payoff: bowl licked clean, the flamingo has faded almost to white, standing in the pink pond"""
    def build(s):
        pondworld(s); s.fl = Flamingo('hero', 1.0, 1); s.fl.put((0, .9, gd(0, .9)), -95); s.bw, s.B = bowl((.05, .30, float(gd(.05, .30)) - .005), 6); flock(s, 9, (-10, 10, 9, 45), 7); area((-1.8, -1.5, 2.2), (0, .6, .9), 1.5, 55, (1.0, .9, .8)); area((2.5, 2.0, 1.5), (0, .8, 1.0), 1.0, 60, (.8, .85, 1.0))
    def frame(s, t, d):
        s.set(t); k = rel('f12', 'לבן'); kb = rel('f12', 'כחול'); setpk(.55 - .47 * float(ss(t, k - 1.2, k + .2)), .0); s.fl.neck('look', 'up', ease((t - .3) / 1.5), (0, .015 * math.sin(t), 0))
        kcam([(0, V(.80, -1.05, .60), V(-.05, .55, .82), 30), (d, V(1.10, -1.55, .70), V(-.05, .6, .88), 30)], t, focus=(0, .8, .95), fstop=6, shake=.004)
if __name__ == '__main__':
    O, WD, SMP, job, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5].split() or [s[0] for s in TIMES]; still = len(sys.argv) > 6; os.makedirs(O, exist_ok=True); k, n = map(int, job.split('/')); Shot.WD, Shot.SMP = WD, SMP; LIM = float(os.environ.get('LIMIT', 999)); todo = []
    for nm in names:
        nm, *at_ = nm.split('@'); q = next(x for x in TIMES if x[0] == nm); f0, f1 = round(q[1] * FPS), round(min(q[2], LIM) * FPS)
        if still: u = float(at_[0]) if at_ else q[3]; todo.append((nm, f0 + round((f1 - f0 - 1) * u), f'{nm}{"_" + at_[0] if at_ else ""}.png'))
        else: R_ = [int(x) for x in os.environ.get('FRM', '0-99999').split('-')]; todo += [(nm, f, f'f{f:04d}.png') for f in range(f0, f1) if f % int(os.environ.get('STEP', 1)) == 0 and R_[0] <= f <= R_[1]]
    if still: todo = todo[k::n]
    else: q = -(-len(todo) // n); todo = todo[k * q:(k + 1) * q]
    cur = None
    def quick():
        c = look.S.cycles; c.use_light_tree = os.environ.get('LT', '0') == '1'; c.max_bounces = 6; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 6; c.volume_bounces = 1; look.S.render.use_persistent_data = True
    for nm, f, fn in todo:
        if os.path.exists(f'{O}/{fn}') and os.environ.get('SKIP'): continue
        t0 = time.time()
        if nm != cur: MD.PKMATS.clear(); SH = REG[nm](); cur = nm; quick() if os.environ.get('FAST') else 0; print(nm, 'built', f'{time.time() - t0:.1f}s', flush=True); t0 = time.time()
        q = next(x for x in TIMES if x[0] == nm); look.S.render.use_motion_blur = False; SH.frame(f / FPS - q[1], q[2] - q[1]); render(f'{O}/{fn}'); print(nm, f, f'{time.time() - t0:.1f}s', flush=True)
