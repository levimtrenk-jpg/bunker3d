# the rest of the story: a square and a triangle fall in, gas cylinders, a coin, a wheel
from film import *; import film as F, vend
from PIL import Image as _I, ImageDraw as _D
AP = .205                                                                           # apothem of the triangular lid
def tri(a, p=22): q = np.stack([np.clip(np.cos(a - k), 1e-4, None) for k in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6)]); return 1 / (q ** p).sum(0) ** (1 / p)          # radius (in apothems) of a triangle with small rounded corners
def lid_tri():
    x, y, r, a = cast.polar(); u = r * 2.05 / tri(a); h = np.full((cast.N, cast.N), .95); p = .16; fx, fy = (x + 10 * p) % p / p, (y + 10 * p) % p / p; h[(abs(fx - .5) < .27) & (abs(fy - .5) < .27) & (u < .84)] = .28; h[u > .955] = .82
    im = _I.fromarray((h * 255).astype(np.uint8)); d = _D.Draw(im); c = cast.N / 2; d.rounded_rectangle((c - 400, c - 200, c + 400, c + 190), 40, fill=242); d.rounded_rectangle((c - 360, c - 160, c + 360, c + 150), 30, fill=115); d.text((c, c - 5), 'ביוב', font=cast.font(280), fill=242, anchor='mm'); return cast.finish(np.asarray(im, float) / 255)
def frame_map_tri():
    x, y, r, a = cast.polar(); k = 1.30 * cast.R / AP; u = r * k / tri(a); h = np.full((cast.N, cast.N), .50); bar = np.mod((x - y) / .085, 1) < .56; h[bar & (u > 1.13) & (np.maximum(abs(x), abs(y)) < .95)] = .95; h[u < 1.075] = .95; h[np.maximum(abs(x), abs(y)) > .97] = .95; return cast.finish(h, 1.8)
def lidT():
    nr, na = 260, 1200; rr = np.r_[np.linspace(.001, .985, nr), .993, .998, 1.0]; a = np.linspace(0, 2 * np.pi, na, endpoint=False); T = tri(a) * AP; X, Y = rr[:, None] * np.cos(a) * T, rr[:, None] * np.sin(a) * T; sc = 2.05 * AP; H, C = cast.sample(cast.hmap(lid_tri), X / sc, Y / sc), cast.sample(cast.cav(lid_tri), X / sc, Y / sc); Z = (H - 1) * cast.RELIEF; Z[-2] -= .0012; Z[-1] -= .004; low = [(1.0, -.02), (.985, -TH), (.9, -TH), (.001, -TH)]
    Vx = np.vstack([np.stack([X, Y, Z], -1).reshape(-1, 3)] + [np.stack([np.cos(a) * T * q, np.sin(a) * T * q, np.full(na, z)], -1) for q, z in low]); n0 = X.size; pad = len(Vx) - n0; return L.mesh('lidt', Vx, L.grid_faces(len(rr) + len(low), na, True), cast.iron('ironQ', polish=.62), {'h': np.r_[H.ravel(), np.full(pad, .4)], 'cav': np.r_[C.ravel(), np.full(pad, .05)], 'side': np.r_[np.zeros(n0), np.ones(pad)], 'rad': np.zeros(len(Vx))})
def frameT():
    na = 1440; a = np.linspace(0, 2 * np.pi, na, endpoint=False) + math.pi / 4; c, s = np.cos(a), np.sin(a); T = tri(a) * AP / R; inn, clr = T * 1.022, T * .95; out = 1 / np.maximum(abs(c), abs(s)) * 1.30; u = np.linspace(0, 1, 90); rad_ = inn + (out - inn) * u[:, None]; X, Y = rad_ * c, rad_ * s; H, C = cast.sample(cast.hmap(frame_map_tri), X / 1.30, Y / 1.30), cast.sample(cast.cav(frame_map_tri), X / 1.30, Y / 1.30); Z = (H - 1) * .0055; ring = lambda k, zz: np.stack([k * c * R, k * s * R, np.full(na, zz)], -1)
    Vx = [ring(clr, -.40), ring(clr, -TH - .022), ring(clr * 1.004, -TH - .002), ring(inn * .995, -TH - .0005), ring(inn, -TH + .002)]; pre = len(Vx) * na; Vx = np.vstack(Vx + [np.stack([X * R, Y * R, Z], -1).reshape(-1, 3), ring(out, -.10)]); return L.mesh('frame', Vx, L.grid_faces(len(Vx) // na, na, True)[:, ::-1], cast.iron('ironF', polish=.8), {'h': np.r_[np.full(pre, .55), H.ravel(), np.full(na, .3)], 'cav': np.r_[np.full(pre, .10), C.ravel(), np.full(na, .2)], 'side': np.zeros(len(Vx))})
class FallSq(Rig):
    """held edge-on along the diagonal, the square lid slips straight into the hole"""
    kind = 'square'; sun_ = (30, 250, 15.0); T0, REL = 11.26, 13.52; ZT = .325; Q0 = RZ(rad(45)) @ RX(rad(90))
    def build(s): s.lid = cast.lid('square'); s.mv.append(s.lid); s.hk = street.hook(); s.mv.append(s.hk); s.puff = street.Puff(18, 3); s.puff2 = street.Puff(18, 8)
    def pose(s, t):
        d = t - s.T0; z = .60 - .24 * ss(.3, 2.2, d); tw = rad(-70) * (1 - ss(.2, 1.7, d)) + rad(1.5) * math.sin(3 * d); q = t - s.REL
        if q > 0: z -= 4.9 * q * q; tw = 0
        s.put(s.lid, X4(0, 0, max(z, -2.6)) @ RZ(tw) @ s.Q0 @ (RZ(.10 * q) if q > 0 else M.Identity(4)) @ X4(0, 0, TH / 2)); P = V((0, 0, (.36 if q > 0 else z) + s.ZT - .02 + (1.8 * q ** 1.5 if q > 0 else 0))); s.hookat(P, tw + rad(45), .4 * math.sin(9 * q) * math.exp(-2 * q) if q > 0 else 0)
        s.cam([(s.T0, (.72, -1.62, .74, 0, 0, .42, 32)), (s.REL, (.52, -1.20, 1.02, 0, 0, .16, 33)), (s.REL + .7, (.30, -.92, 1.30, 0, 0, -.12, 33))], t, 4.5, (0, 0, .2))
    def extra(s, t): s.chain_to(s.top); s.puff.pose(t - s.REL - .32, k=.7); s.puff2.pose(-1)
class FallTri(FallSq):
    """the triangle turned on its side does the same"""
    T0, REL = 14.10, 15.05; ZT = .34; Q0 = M(((0, 1, 0, 0), (0, 0, -1, -AP * .95 + .030), (1, 0, 0, 0), (0, 0, 0, 1)))
    def __init__(s, *a): f = cast.frame; cast.frame = lambda k: frameT(); super().__init__(*a); cast.frame = f
    def build(s): super().build(); s.mv = [o for o in s.mv if o != s.lid]; bpy.data.objects.remove(s.lid); s.lid = lidT(); s.mv.append(s.lid)
    def pose(s, t):
        d = t - s.T0; z = .52 - .14 * ss(0, .9, d); q = t - s.REL
        if q > 0: z -= 4.9 * q * q
        s.put(s.lid, X4(0, 0, max(z, -2.6)) @ RZ(rad(1.2) * math.sin(5 * d) * (q < 0)) @ s.Q0); P = V((.10, -AP * .95 + .03, (.38 if q > 0 else z) + s.ZT - .02 + (1.8 * q ** 1.5 if q > 0 else 0))); s.hookat(P, 0, .4 * math.sin(9 * q) * math.exp(-2 * q) if q > 0 else 0)
        s.cam([(s.T0, (-.70, -1.36, .92, 0, 0, .30, 33)), (s.REL, (-.52, -1.12, 1.08, 0, 0, .10, 34)), (s.REL + 1, (-.20, -.86, 1.32, 0, 0, -.1, 34))], t, 4.5, (0, 0, .15))
class Gas(Shot):
    """three steel gas cylinders by a house wall: pressure is kept in round things, no corners"""
    bl = False; sun_ = (34, 236, 15.0); hd = .8
    def __init__(s, W, SMP):
        L.reset(); L.setup(W, SMP, .05, .1); L.camera(); L.hdri(street.A + '/hdri/aarfontein_dusk_1k.hdr', .8, 200); s.sun = L.sun(*s.sun_, (1, .77, .50)); s.mv = [L.S.camera]; s.tmp = []; T = street.A + '/textures/'
        def tex(name, k, sc, tint=(1, 1, 1), b=.5):
            m, n = L.new(name + 'M'); o = n('ShaderNodeMapping', i={'Vector': n.obj(), 'Scale': (sc,) * 3}).outputs[0]; f = lambda q: next(os.path.join(T, name, x) for x in sorted(os.listdir(T + name)) if q in x.lower()); d = n.img(f('diff'), o, proj='BOX'); big = n.noise(n.obj(), .9, 6, .65); c = n.mix(1.0, d, tint, 'MULTIPLY'); c = n.mix(n.m('MULTIPLY', n.ramp(big, .5, .72), .45), c, (.16, .12, .085)); z = n('ShaderNodeSeparateXYZ', i={0: n('ShaderNodeNewGeometry').outputs['Position']}).outputs[2]; c = n.mix(n.m('MULTIPLY', n.ramp(n.m('ADD', z, n.m('MULTIPLY', big, .5)), .75, .25), .5), c, (.10, .075, .05)); L.bsdf(n, col=c, rough=n.m('SUBTRACT', .92, n.m('MULTIPLY', big, .15)), n=n.bump(n('ShaderNodeRGBToBW', i={0: d}).outputs[0], b, .010, n('ShaderNodeNormalMap', i={'Color': n.img(f('nor'), o, True, 'BOX'), 'Strength': .8}).outputs[0])); return m
        L.box('wall', (0, .42, 1.5), (6, .2, 3.4), tex('clay_plaster', 0, .8, (1.0, .82, .62), .8)); L.box('floor', (0, -2, -.05), (8, 5, .1), tex('brick_pavement_03', 0, .9, (.9, .85, .8), .8)); L.box('plinth', (0, .10, .05), (2.6, .62, .10), L.simple('conc', (.30, .285, .26), .9, 0, .9, 130), .012)
        def paint(nm, col):
            m, n = L.new(nm); o = n.obj(); g = n.noise(o, 5, 7, .68); f = n.noise(o, 90, 5, .7); ch = n.ramp(n.m('ADD', g, n.m('MULTIPLY', n.m('SUBTRACT', f, .5), .35)), .60, .645); c = n.mix(n.ramp(n.noise(o, 2.2, 5), .3, .7), tuple(q * .72 for q in col), col); ru = n.mix(n.ramp(f, .35, .65), (.075, .022, .008), (.22, .080, .028)); st = n.ramp(n.noise(n('ShaderNodeMapping', i={'Vector': o, 'Scale': (16, 16, .9)}).outputs[0], 1.0, 5, .6), .56, .72); c = n.mix(n.m('MULTIPLY', st, .4), c, (.13, .075, .04)); L.bsdf(n, col=n.mix(ch, c, ru), rough=n.m('ADD', n.m('MULTIPLY', ch, .40), n.ramp(f, .3, .7, .38, .56)), n=n.bump(n.m('ADD', n.m('MULTIPLY', ch, -.8), n.m('MULTIPLY', f, .35)), .45, .002), coat=.12); return m
        br = L.simple('brass', (.55, .33, .10), .34, 1.0, .5, 500); st = L.simple('steelG', (.42, .42, .41), .36, 1.0, .4, 400); s.hose = L.simple('hose', (.42, .045, .02), .55, 0, .4, 300); prof = [(.001, .02), (.12, .02), (.150, .035), (.165, .065), (.168, .10), (.168, .56), (.1705, .563), (.1705, .575), (.168, .578), (.168, 1.02), (.162, 1.075), (.142, 1.125), (.105, 1.165), (.060, 1.188), (.045, 1.195), (.045, 1.23), (.001, 1.23)]
        for i, (x, c) in enumerate(((-.42, (.50, .50, .47)), (.0, (.42, .44, .43)), (.42, (.36, .39, .40)))):
            b = L.revolve('cyl', prof, paint('pg%d' % i, c), 160, (x, .06, .10)); b.rotation_euler = (0, 0, 1.7 * i); L.revolve('foot', [(.150, 0), (.156, 0), (.156, .05), (.150, .05)], st, 120, (x, .06, .10)); L.torus((x, .06, .665), .1695, .003, st, seg=120, rs=8)
            for k in range(2): L.torus((x, .06, 1.31), .098, .009, b.data.materials[0], (0, 0, .4 + k * math.pi), 40, 10, .36)
            for a in (.4, 1.6, 3.5, 4.7): L.cyl((x + .098 * math.cos(a), .06 + .098 * math.sin(a), 1.265), .008, .11, b.data.materials[0], seg=12)
            z = 1.33; L.cyl((x, .06, z + .02), .020, .07, br, seg=6, bev=.002); L.cyl((x, .06, z + .075), .012, .05, br, seg=20); L.revolve('wh', [(.012, 0), (.034, .002), (.040, .008), (.034, .016), (.012, .014)], L.simple('knob', (.020, .085, .03), .5, 0, .3, 200), 40, (x, .06, z + .095)); L.cyl((x, .02, z + .02), .011, .07, br, (math.pi / 2, 0, 0), 6, .001); P = [V((x, -.015, z + .02)), V((x, -.07, z + .03)), V((x + .02, -.05, z + .16)), V((x + .03, .10, z + .24)), V((x + .03, .24, z + .24))]; Q = [V(keys([(k, tuple(p)) for k, p in enumerate(P)], u)) for u in np.linspace(0, 4, 50)]; L.tube('h', Q, .0085, s.hose, 14); L.cyl((x + .03, .27, z + .24), .013, .05, br, (math.pi / 2, 0, 0), 6, .001)
        L.cyl((0, .28, 1.60 - .03), .014, 2.1, st, (0, math.pi / 2, 0), 32); L.tube('up', [(1.04, .28, 1.57), (1.09, .28, 1.60), (1.10, .28, 1.70), (1.10, .28, 3.2)], .014, st, 20); [L.box('cl', (x, .30, 1.57), (.022, .05, .05), st, .004) for x in (-.8, .25, .9)]
        G = V((.18, .19, 1.70)); L.cyl(G - V((0, 0, .06)), .010, .10, br, seg=6); L.cyl(G, .055, .036, L.simple('gk', (.05, .05, .052), .4, .6, .2, 300), (math.pi / 2, 0, 0), 64, .004); L.cyl(G - V((0, .0185, 0)), .048, .002, L.simple('gw', (.78, .77, .72), .6), (math.pi / 2, 0, 0), 64); blk = L.simple('gb', (.02, .02, .02), .6); [L.box('tk', G + V((.040 * math.cos(a), -.0205, .040 * math.sin(a))), (.010, .001, .0016), blk, rot=(0, -a, 0)) for a in np.linspace(-.7, math.pi + .7, 13)]; s.nd = L.box('needle', G - V((0, .022, 0)), (.066, .0014, .0026), L.simple('gr', (.6, .02, .01), .5)); L.torus(G - V((0, .018, 0)), .050, .004, st, (math.pi / 2, 0, 0), 64, 10); s.mv.append(s.nd)
        s.leaves = street.litter(); s.dust = street.dust(200, ((-1.2, 1.2), (-1.6, .2), (.2, 2))); s.gob = dict(n=300, gap=.55); s.g = street.gobo(s.sun, **s.gob); s.g0 = s.g.matrix_world.copy(); s.mv += [s.dust, s.g]; bpy.context.view_layer.update()
    def pose(s, t): d = t - 28.26; s.nd.rotation_euler = (0, -2.6 + 1.5 * ss(.2, 1.6, d) + .05 * math.sin(14 * d), 0); s.cam([(0, (-1.0, -2.35, 1.15, -.05, 0, 1.0, 32)), (2.4, (.10, -1.75, 1.55, .08, 0, 1.28, 36)), (4.8, (.62, -1.35, 1.72, .12, 0, 1.40, 40))], d, 4.0, (0, 0, 1.3))
class Coin(Shot):
    """a coin rolls down to the slot, tips in and drops; the return flap shivers"""
    def __init__(s, W, SMP):
        L.reset(); L.setup(W, SMP, .04, 0.0); L.camera(); L.hdri(street.A + '/hdri/aarfontein_dusk_1k.hdr', .28, 40); vend.build(); s.c = vend.shekel(); s.mv = [L.S.camera, s.c]; s.tmp = []; s.gob = None; s.dust = street.dust(60, ((-.1, .1), (-.2, -.02), (-.15, .15)), size=.00012); L.area((-.42, -.34, .30), (0, 0, 0), .16, 4.6, (1, .80, .58)); L.area((.40, -.30, .10), (0, 0, -.02), .10, .9, (.55, .72, 1), .5); L.area((-.30, -.36, -.16), (0, 0, -.09), .22, 1.7, (1, .84, .64)); L.area((0, -.30, .55), (0, 0, .02), .35, .8, (1, .93, .84)); L.area((.16, -.16, -.03), (0, -.01, -.062), .05, .22, (1, .92, .8))
    def pose(s, t):
        d = t - 33.2; a = ease(d / 1.3); y = -.075 * (1 - a) - .0048 + .014 * ss(1.35, 1.7, d); z = -.0650 + .010 * (1 - a) - .0075 * ss(1.35, 1.6, d) - .05 * ss(1.65, 1.95, d) ** 2; s.put(s.c, X4(.004 * (1 - a), y, z) @ RZ(math.pi / 2 + .5 * (1 - a)) @ RY(.35 + 5 * a)); v = keys([(0, (.105, -.240, .005, 0, -.01, -.045, 52)), (1.4, (.060, -.150, -.030, 0, 0, -.064, 55)), (4, (.118, -.300, .010, 0, 0, -.020, 47))], d); L.look(V(v[:3]) + hand(t, .0006), V(v[3:6]), v[6], (0, y - .006, z), 11)
    def common(s, t): pass
class Wheel(Shot):
    """low beside the road: a car rolls past, the wheel turns smoothly over the asphalt and past the round cover"""
    sun_ = (22, 232, 15.0); shut = .16
    def build(s): s.lid = cast.lid(); s.put(s.lid, RZ(rad(20))); s.car, o = street.car(0, 1.55, 0, (.020, .085, .24)); s.mv.append(s.car); s.ax = street.axles(s.car, o); rb = L.simple('tyreB', (.0095, .0093, .009), .86, 0, .7, 90, .5); [setattr(sl, 'link', 'OBJECT') or setattr(sl, 'material', rb) for q in o if q.name.startswith('tyre') for sl in q.material_slots]; s.mv += s.ax; import wheel; wheel.dress(s.car, o, s.ax)
    def pose(s, t):
        d = t - 39.6; x = -3.2 + 1.55 * d; s.car.location.x = x; w = x + 1.328
        for a in s.ax: a.rotation_euler.y = x / .327
        k = ss(0, 3.2, d); s.cam([(0, (-2.6, -.75, .24, -1.75, 1.0, .33, 34)), (1.5, (.15, -.62, .30, .45, 1.0, .33, 33)), (3.3, (3.1, -.95, .52, 3.05, 1.0, .30, 32))], d, 4.0, (w, .72, .32))
F.CLS.update(fallsq=FallSq, falltri=FallTri, gas=Gas, coin=Coin, wheel=Wheel)
