# s17: the one in class who never stops clicking.  python3 kid.py OUTDIR WIDTH SAMPLES JOB/NJOBS [still | STEP]
# built with the people kit of the pigeon film (metres); the pen itself is exported from parts.py
import sys, os, subprocess, math, time
P0 = os.path.dirname(os.path.abspath(__file__)); R0 = os.path.dirname(P0); PB = os.environ.get('PENB', '/tmp/pen_small.blend')
if len(sys.argv) > 1 and sys.argv[1] == 'export':
    sys.path.insert(0, P0); import look, parts, world, mech, bpy; look.reset(); look.materials(); world.extra(); p = parts.Pen(); world.logo().parent = p.root; p.state(45, .227, .227); p.root.name = 'PEN'; p.bt.name = 'BTN'; bpy.ops.wm.save_as_mainfile(filepath=PB); sys.exit()
if not os.path.exists(PB): subprocess.run([sys.executable, __file__, 'export'], check=True)
sys.path.insert(0, R0 + '/pigeon')
try: import numba
except ImportError:          # only speeds up terrain noise, not used here
    import types; q = types.ModuleType('numba'); q.njit = lambda *a, **k: (a[0] if a and callable(a[0]) else (lambda f: f)); q.prange = range; sys.modules['numba'] = q
import kit; kit.AS = os.environ.get('PAS', R0 + '/pigeon/assets')
from kit import *; import cast; cast.LIB = os.environ.get('HLIB', '/tmp/people'); from people import *
cast.HAIR['boy'] = dict(top=.046, side=.018, melanin=.86, mess=.5)
SC = .86; DS = .935; FPS = 30; TRIAL = bool(os.environ.get('TRIAL')); DUR = 4.5 if TRIAL else 2.02; CL = [.04, .34, .62, .94, 1.20, 1.50, 1.78] + ([2.10, 2.38, 2.74, 3.02, 3.30, 3.62, 3.90, 4.24] if TRIAL else [])          # TRIAL=1: the other opening for the Instagram trial, two shots
def desk(x, y, r=0, sc=SC):
    """school desk: worn laminate on a plywood board with an edge band, steel tube frame, a groove for pencils"""
    L = [poly('dt', *box((0, 0, .735), (.70, .50, .024), bev=.004), 'desk'), poly('de', *box((0, 0, .7205), (.694, .494, .006), bev=.001), 'edge'), poly('tr', *box((0, .02, .63), (.56, .36, .012), bev=.002), 'tubem'), poly('tb', *box((0, .20, .675), (.56, .010, .09), bev=.002), 'tubem')]
    for sx in (-1, 1):
        for sy in (-1, 1): L.append(poly('lg', *tube([(sx * .30, sy * .20, .72), (sx * .30, sy * .20, .40), (sx * .315, sy * .215, .012)], .0125, 14), 'tubem')); L.append(poly('ft', *box((sx * .315, sy * .215, .010), (.034, .034, .02), bev=.004), 'rub'))
        L.append(poly('cr', *tube([(sx * .30, -.20, .12), (sx * .30, .20, .12)], .010, 12), 'tubem'))
    e = link(D.objects.new('desk', None)); [setattr(o, 'parent', e) for o in L]; return place(e, (x, y, 0), r, sc)
def chair(x, y, r=0):
    L = []; g = np.linspace(-1, 1, 17); v = []; f = []
    for i, t in enumerate(np.linspace(0, 1, 15)):
        a = min(1, t / .5); b = max(0, (t - .5) / .5)
        for u in g: v.append((u * (.20 - .03 * b), -.20 + .40 * a + .06 * b, .445 + .012 * (u * u) + .40 * b ** 1.1 - .02 * math.sin(math.pi * a) - .0 * u))
    for i in range(14):
        for j in range(16): a = i * 17 + j; f.append((a, a + 1, a + 18, a + 17))
    o = poly('ch', np.array(v), f, 'chp'); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = .008; L.append(o)
    for sx in (-1, 1): L.append(poly('l', *tube([(sx * .17, -.17, .44), (sx * .20, -.20, .01)], .011, 12), 'tubem')); L.append(poly('l', *tube([(sx * .17, .17, .44), (sx * .20, .24, .01)], .011, 12), 'tubem'))
    e = link(D.objects.new('chair', None)); [setattr(o, 'parent', e) for o in L]; return place(e, (x, y, 0), r, SC)
def room():
    rg = np.random.default_rng(4)
    scan('flr', 'WoodFloor051', 1.6, tint=(.52, .40, .30), bump=.4, haze=False); scan('wal', 'Plaster001', 1.3, tint=(.66, .60, .46), sat=.4, bump=.6, dist=.006, dirt=(.25, .20, .13), dk=.35, dsc=1.2, haze=False); plain('dado', (.05, .20, .15), .55, (.035, .14, .11), 9, .3, .002, haze=False); scan('desk', 'wood_table_001', .9, 'rest', tint=(.95, .72, .46), bump=.3, dist=.001, rough=(.42, .72), haze=False); plain('edge', (.16, .09, .045), .7, (.10, .05, .025), 40, haze=False); plain('tubem', (.10, .115, .13), .42, (.06, .07, .08), 60, .2, .0006, haze=False); plain('rub', (.02, .02, .02), .8, haze=False); plain('chp', (.42, .10, .035), .55, (.32, .07, .025), 25, .25, .0006, haze=False)
    plain('cork', (.40, .24, .12), .92, (.24, .13, .06), 130, .8, .002, haze=False); plain('fram', (.30, .17, .08), .6, (.20, .11, .05), 30, haze=False); [plain(f'pp{i}', c, .85, tuple(x * .85 for x in c), 6, .3, .001, haze=False) for i, c in enumerate(((.74, .70, .60), (.70, .42, .12), (.22, .40, .52), (.60, .16, .12), (.45, .55, .25)))]; plain('drk', (.05, .05, .055), .7, haze=False); emit('win', (.75, .88, 1.0), 2.2); plain('wfr', (.55, .52, .46), .6, (.45, .42, .36), 20, haze=False)
    B = lambda c, s, m, bev=0: poly('b', *box(c, s, bev=bev), m); B((0, 1, -.05), (9, 9, .1), 'flr'); B((0, 4.05, 1.5), (9, .1, 3.2), 'wal'); B((0, 3.99, .55), (9, .02, 1.1), 'dado'); B((0, 3.985, 1.115), (9, .035, .045), 'fram', .006); B((-3.2, 1, 1.5), (.1, 9, 3.2), 'wal')
    for y in (-.6, 1.3, 3.0): B((-3.135, y, 1.72), (.02, 1.15, 1.35), 'win'); [B((-3.11, y + d, 1.72), (.05, .05, 1.42), 'wfr', .006) for d in (-.6, 0, .6)]; [B((-3.11, y, 1.72 + d), (.05, 1.24, .05), 'wfr', .006) for d in (-.69, .69)]
    B((.75, 3.97, 1.75), (1.9, .03, 1.05), 'cork'); [B((.75 + d, 3.955, 1.75), (.05, .05, 1.13), 'fram', .008) for d in (-.96, .96)]; [B((.75, 3.955, 1.75 + d), (1.97, .05, .05), 'fram', .008) for d in (-.54, .54)]
    for i in range(13): x, z = -.05 + .27 * (i % 6) + rg.uniform(-.03, .03), 2.02 - .30 * (i // 6) + rg.uniform(-.03, .03); w, h = rg.uniform(.16, .23), rg.uniform(.2, .27); o = poly('pg', *box((0, 0, 0), (w, .003, h)), f'pp{rg.integers(0, 5) if i % 2 else 0}'); place(o, (x, 3.94, z), 0, ry=rg.uniform(-6, 6))
    B((-1.55, 3.80, .62), (1.3, .36, 1.24), 'fram', .01); [B((-1.55, 3.615, .33 + .40 * k), (1.18, .012, .34), 'drk') for k in range(3)]
    for k in range(3):
        x = -2.10
        while x < -1.04: w, h = rg.uniform(.022, .05), rg.uniform(.20, .30); B((x + w / 2, 3.64, .17 + .40 * k + h / 2), (w - .003, .15, h), f'pp{rg.integers(1, 5)}', .003); x += w
    area((-2.9, .4, 2.2), (0, .1, .9), 1.7, 190, (1.0, .82, .62)); area((1.9, 1.7, 2.6), (.1, .1, 1.2), .9, 60, (.55, .78, 1.0)); area((1.2, -2.4, 1.9), (0, 0, 1), 1.8, 14, (.85, .92, 1.0)); area((-1.6, 2.4, 2.8), (.6, 3.8, 1.4), 1.2, 60, (1.0, .82, .62)); area((-.2, -1.9, 2.3), (.75, 1.2, 1.1), .8, 16, (1, .86, .70))
def dress(g, part, folds=.014, seed=0, kind='tee+jeans'):
    """a knitted cotton shirt: stitches, heather fibres, hems with a double seam (dandruff/cloth.py), and real folds in the mesh"""
    import importlib.util as iu; q = iu.spec_from_file_location('cloth_', R0 + '/dandruff/cloth.py'); cl = iu.module_from_spec(q); q.loader.exec_module(cl); cl.KIND = {part: kind}
    for o in g.rig.children_recursive: o.name = o.name.replace('basic_tucked', 'knit')          # that name would be dyed mustard there
    cl.fabric(g.rig, thread=1.7)
    for o in g.rig.children_recursive:
        if o.type != 'MESH' or part not in o.name: continue
        zz = np.array([(o.matrix_world @ v.co).z for v in o.data.vertices]); zz = (zz - zz.min()) / (zz.max() - zz.min()); vg = o.vertex_groups.new(name='folds')
        for i, z_ in enumerate(zz): vg.add([i], float(np.clip((.97 - z_) / .12, 0, 1) * np.clip((z_ - (.48 if '+' in kind else -1)) / .06, 0, 1)), 'REPLACE')
        if not any(m.type == 'SUBSURF' for m in o.modifiers): m = o.modifiers.new('sb', 'SUBSURF')
        for m in o.modifiers:
            if m.type == 'SUBSURF': m.levels = m.render_levels = 3
        for nm, st, ns, sc, rot in (('f1', folds, .085, (1.0, 1.0, .34), (.0, .62, .2)), ('f2', folds * .8, .070, (1.0, 1.0, .30), (.1, -.70, 1.1)), ('f3', folds * .35, .030, (1, 1, .5), (.4, .2, .5))):
            t = D.textures.new(nm, 'CLOUDS'); t.noise_scale = ns; t.noise_depth = 1; t.contrast = 1.7; e = link(D.objects.new(nm, None)); e.parent = g.rig; e.scale = sc; e.rotation_euler = rot; e.location = (seed * .7, 0, 0); m = o.modifiers.new(nm, 'DISPLACE'); m.texture = t; m.texture_coords = 'OBJECT'; m.texture_coords_object = e; m.strength = st; m.mid_level = .5; m.vertex_group = 'folds'
def sit(g, z, t=(0,), lean=0, head=(0, 0, 0), neck=(0, 0, 0), sway=0):
    for sd, s in (('l', 1), ('r', -1)): g.step(sd, [(0, .03 * s, -.36, 0)])
    g.pose([(q, dict(pelvis=(-4, 0, 0), spine_01=(lean * .5, 0, 0), spine_02=(lean * .35, 0, 0), spine_03=(lean * .25, 0, 0), neck_01=neck, head=tuple(np.array(head) + sway * np.array([math.sin(5.2 * q), 0, .6 * math.sin(3.1 * q + 1)]))), (0, 0, z)) for q in t])
def build(w, smp):
    r = begin(w, smp, float(os.environ.get('THR', .06)), 0, None); W = D.worlds.new('w'); W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.30, .34, .40, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .22; r.world = W; room(); desk(0, -.44, 0, DS); chair(0, .12); desk(.62, .82, 3); chair(.62, 1.38, 3); desk(-1.0, .95, -4); chair(-1.02, 1.52, 8)
    for (c, sz, m, r_) in (((.10, -.47, .652), (.20, .27, .010), 'pp0', -12), ((.10, -.47, .6455), (.207, .277, .004), 'pp3', -12), ((-.17, -.55, .664), (.20, .075, .04), 'pp2', 16), ((.255, -.50, .6485), (.012, .16, .010), 'pp1', 25)): o = poly('it', *box((0, 0, 0), sz, bev=min(sz) * .3), m); place(o, (c[0], c[1], c[2] + .747 * (DS - SC)), r_)
    # lined page with a bored scribble, a zip on the pencil case
    plain('inkl', (.10, .20, .50), .8, haze=False); plain('inkd', (.03, .05, .22), .7, haze=False); up = .747 * (DS - SC); pg = lambda x, y, z=.6573: Matrix.Translation((.10, -.47, z + up)) @ Matrix.Rotation(math.radians(-12), 4, 'Z') @ Vector((x, y, 0))
    for k in range(17): y = .112 - .0135 * k; poly('ln', *tube([tuple(pg(-.096, y)), tuple(pg(.096, y))], .00035, 6), 'inkl')
    th = np.linspace(0, 1, 260); [poly('sc', *tube([tuple(pg(x0 + w * a + .006 * math.cos(n * 6.283 * a), y0 + h * math.sin(n * 6.283 * a), .6576)) for a in th], .0006, 6), 'inkd') for x0, y0, w, h, n in ((-.07, .062, .075, .010, 9), (-.02, .012, .060, .016, 12))]
    bx = lambda x, y: Matrix.Translation((-.17, -.55, .6845 + up)) @ Matrix.Rotation(math.radians(16), 4, 'Z') @ Vector((x, y, 0)); poly('zp', *tube([tuple(bx(-.09, 0)), tuple(bx(.09, 0))], .0022, 10), 'tubem'); [poly('zt', *tube([tuple(bx(-.088 + .0044 * k, -.004)), tuple(bx(-.088 + .0044 * k, .004))], .0009, 6), 'tubem') for k in range(41)]; poly('zq', *tube([tuple(bx(.055, 0)), tuple(bx(.066, -.016))], .0024, 8), 'pp3')
    TT = [i / 6 for i in range(int(DUR * 6) + 2)]; b = Guy('boy', (0, .08, 0), 0); print('boy', b.h); [setattr(o, 'hide_render', True) for o in b.rig.children_recursive if 'hair_strands' in o.name]; b.recolor('casualsuit', .56, top=(.52, .21, .018)); dress(b, 'casualsuit', .0085); dz = .455 * SC - (b.mw @ b.pb['pelvis'].head).z + .05; sit(b, dz, TT, 15, (8, 13, 6), (6, 5, 0), .5)
    look.S.frame_set(1); sh = {q: Vector([float(x) for x in b.pt('upperarm_' + q)]) for q in 'lr'}; hd = Vector([float(x) for x in b.pt('head')]); print('head', hd, 'shoulder', sh, 'dz', dz)
    # right hand: a loose fist around the pen, forearm on the desk. left arm: elbow on the desk, cheek on the knuckles
    dk = .747 * DS; wr = (sh['r'].x + .055, -.40, dk + .135); dr = lambda t: .003 * max(0, 1 - min(abs(t - c) for c in CL) / .07); b.stick('r', [(t, (wr[0], wr[1], wr[2] - dr(t)), (wr[0] + .05, wr[1] - .16, wr[2] + 1), (wr[0] - .15, -.20, dk + .02)) for t in [i / 15 for i in range(int(DUR * 15) + 2)]])
    for i in range(int(DUR * 15) + 2): t = i / 15; p = max(0, 1 - min(abs(t - c) for c in CL) / .07); b.fingers('r', dict(index=(52, 62, 40), middle=(60, 72, 45), ring=(66, 76, 46), pinky=(70, 78, 46), thumb=(6 + 10 * p, 14 + 22 * p, 10 + 22 * p)), t)
    look.S.frame_set(1); hd = Vector([float(x) for x in b.pt('head')]); FX = [float(x) for x in os.environ.get('FX', '.078,-.030,-.105').split(',')]
    b.arm('l', [(0, (hd.x + FX[0], hd.y + FX[1], hd.z + FX[2]), (-.10, .05, 1), (-.35, 1, 0), (sh['l'].x + .055, -.30, dk + .02))]); b.fingers('l', dict(index=(72, 84, 50), middle=(76, 86, 50), ring=(80, 86, 50), pinky=(82, 86, 50), thumb=(20, 30, 30)), 0)
    b.face([(0, dict(eyeBlinkLeft=.32, eyeBlinkRight=.32, browOuterUpLeft=.2, mouthPucker=.12, eyeLookUpLeft=.35, eyeLookUpRight=.35, eyeLookOutLeft=.5, eyeLookInRight=.5, mouthLeft=.25)), (1.1, dict(eyeBlinkLeft=.32, eyeBlinkRight=.32, browOuterUpLeft=.35, mouthPucker=.25, eyeLookUpLeft=.45, eyeLookUpRight=.45, eyeLookOutLeft=.2, eyeLookInRight=.2, mouthLeft=.4))])
    with D.libraries.load(PB) as (a, c): c.objects = [n for n in a.objects]
    pen = [link(o) for o in c.objects if o]; pr = next(o for o in pen if o.name.startswith('PEN')); s = .0106; pr.matrix_basis = Matrix.Scale(s, 4) @ Matrix.Translation((0, 0, -9.6)); bpy.context.view_layer.update(); b.hold('r', [pr], 0, off=(.080, .024)); bt = next(o for o in pen if o.name.startswith('BTN'))
    for i in range(int(DUR * 30) + 2): t = i / 30; p = max(0, 1 - min(abs(t - c) for c in CL) / .06); k = sum(t > c for c in CL) % 2; bt.location.z = 9.20 + (.84 - .5 * k) * (1 - p) - .2 * p; bt.keyframe_insert('location', frame=1 + i)
    g = Guy('girl', (.62, 1.34, 0), 3, seed=2); print('girl', g.h); dress(g, 't-shirt', .006, 1, 'tee'); dg = .455 * SC - (g.mw @ g.pb['pelvis'].head).z + .05; sit(g, dg, TT, 9, (9, 5, 0), (5, 0, 0), .7); look.S.frame_set(1); hg = Vector([float(x) for x in g.pt('head')])
    for sd, q in (('l', 1), ('r', -1)): g.arm(sd, [(0, tuple(hg + g.d((q * .118, -.02, -.045))), g.d((-q * .22, .35, 1)), g.d((-q, 0, 0)), tuple(hg + g.d((q * .36, -.22, -.30)))), (1, tuple(hg + g.d((q * .112, -.02, -.040))), g.d((-q * .22, .35, 1)), g.d((-q, 0, 0)), tuple(hg + g.d((q * .40, -.22, -.24))))]); g.fingers(sd, dict(index=(10, 14, 8), middle=(10, 14, 8), ring=(14, 16, 10), pinky=(18, 18, 12), thumb=(0, 6, 6)), 0)
    g.face([(0, dict(eyeBlinkLeft=.95, eyeBlinkRight=.95, browDownLeft=.6, browDownRight=.6, eyeSquintLeft=.4, eyeSquintRight=.4, mouthFrownLeft=.45, mouthFrownRight=.45, mouthPressLeft=.4, mouthPressRight=.4)), (1.4, dict(eyeBlinkLeft=.95, eyeBlinkRight=.95, browDownLeft=.75, browDownRight=.75, eyeSquintLeft=.5, eyeSquintRight=.5, mouthFrownLeft=.5, mouthFrownRight=.5, mouthPressLeft=.5, mouthPressRight=.5))])
    global PEN; PEN = V(*wr); return b, g, hd
def frame(t, hd):
    look.S.frame_set(int(1 + t * 30)); u = ease(t / DUR)
    if os.environ.get('ZOOM') == 'girl': return cam(V(.30, -.75, 1.22), V(.62, 1.26, 1.02), 80, focus=(.62, 1.26, 1.02), fstop=22)
    if os.environ.get('ZOOM') == 'boy': return cam(V(-.05, -1.7, hd.z + .1), V(.06, 0, hd.z - .10), 62, focus=(hd.x, hd.y - .10, hd.z), fstop=16)
    if TRIAL and t < 2.3: u = ease(t / 2.3); return cam(PEN + V(-.17, -.56, .07) * (1 - .22 * u), PEN + V(.05, 0, .012), 50, focus=PEN + V(.02, -.10, .02), fstop=4.0)
    if TRIAL: u = ease((t - 2.3) / 2.2); return cam(V(-.12, -1.30, hd.z + .13) * (1 - u) + V(.02, -1.08, hd.z + .10) * u, V(.21, .20, hd.z - .055), 44, focus=(hd.x, hd.y - .10, hd.z), fstop=6.5)
    a = V(-.34, -1.42, hd.z + .12) * (1 - u) + V(-.20, -1.18, hd.z + .09) * u; cam(a, V(.10, 0, hd.z - .055) * (1 - u) + V(.09, 0, hd.z - .045) * u, 44, focus=(hd.x, hd.y - .10, hd.z), fstop=4.5)
if __name__ == '__main__':
    O, W_, SMP, job = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; md = sys.argv[5] if len(sys.argv) > 5 else ''; os.makedirs(O, exist_ok=True); k, n = map(int, job.split('/')); t0 = time.time(); b, g, hd = build(W_, SMP); print('built', round(time.time() - t0)); F0 = round((39.08 + .10 + 3.95) * FPS)
    todo = ([(.95, 'tr0.png'), (3.3, 'tr1.png')] if TRIAL else [(1.22, 's17.png')]) if md == 'still' else [(i / FPS, f'f{90000 + i if TRIAL else F0 + i:04d}.png') for i in range(round(DUR * FPS)) if (F0 + i) % int(md or 1) == 0][k::n]
    if os.environ.get('KR'): a_, b_ = map(int, os.environ['KR'].split('-')); todo = [(i / FPS, f'f{(90000 if TRIAL else F0) + i:04d}.png') for i in range(a_, b_ + 1)][k::n]
    if md == 'still' and k: todo = []          # two machines must never write the same file name
    for t, fn in todo: t0 = time.time(); bpy.context.scene.cycles.seed = int(t * FPS + .5) + 7; frame(t, hd); render(f'{O}/{fn}'); print('s17', fn, f'{time.time() - t0:.1f}s', flush=True)
