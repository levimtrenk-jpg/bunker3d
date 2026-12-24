# hands and arms check, without rendering: wrists bent past what a real one can do, hands sunk into the body, sudden jumps
#   PIC=dir FR="18 36" renders those frames small, without the landscape
#   python3 handcheck.py "s01 s02 ..."  [every Nth frame]      exit 1 = something failed
import sys, os, math, time
NAMES = (sys.argv[1] if len(sys.argv) > 1 else '').split(); STP = int(sys.argv[2]) if len(sys.argv) > 2 else 3
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); SRC = open(os.path.dirname(os.path.abspath(__file__)) + '/film.py').read().split("if __name__ == '__main__':")[0]
exec(compile(SRC, 'film.py', 'exec')); from mathutils.bvhtree import BVHTree
PIC = os.environ.get('PIC'); FR_ = [int(x) for x in os.environ.get('FR', '').split()]; GUYS = []; _i = Guy.__init__
def _init(s, *a, **k): _i(s, *a, **k); GUYS.append(s)
Guy.__init__ = _init
def dummy(n='dm'): return link(D.objects.new(n, None))
terrain = lambda *a, **k: poly('land', [(-1, -1, -900), (1, -1, -900), (0, 1, -900)], [(0, 1, 2)], 'land'); nature = city = town = haifa = babel = boats = sea = lambda *a, **k: None; scatter = lambda *a, **k: []; cut = lambda *a: None; trees = lambda *a: [dummy()]; pine = lambda s: setattr(s, 'tr', trees())
FING = ('thumb', 'index', 'middle', 'ring', 'pinky')
PC = {}
def part(o, me):
    if (o.name, len(me.vertices)) in PC: return PC[o.name, len(me.vertices)]
    gn = [q.name for q in o.vertex_groups]; bn = o.parent.data.bones; r = PC[o.name, len(me.vertices)] = []
    for v in me.vertices: w = [(e.weight, gn[e.group]) for e in v.groups if gn[e.group] in bn]; r.append(max(w)[1] if w else '')
    return r
def look_at(g, sd, dg, MS):
    q = g.rig.evaluated_get(dg); pb = q.pose.bones; mw = q.matrix_world; P = lambda b, t=False: mw @ (pb[b].tail if t else pb[b].head); e, w, m = P('lowerarm_' + sd), P('hand_' + sd), P('middle_01_' + sd); ix, pk = P('index_01_' + sd), P('pinky_01_' + sd); fa = (w - e).normalized(); hd = (m - w).normalized(); ac = (ix - pk); ac = (ac - hd * ac.dot(hd)).normalized(); n = hd.cross(ac) * (1 if sd == 'l' else -1)          # n: out of the palm
    fl = math.degrees(math.atan2(-fa.dot(n), fa.dot(hd))); fl = -fl; dev = math.degrees(math.asin(max(-1, min(1, -fa.dot(ac))))); sh = P('upperarm_' + sd); el = math.degrees(fa.angle((e - sh).normalized()))
    V_, F_, H_ = [], [], []; k = 0
    for o in MS:
        ev = o.evaluated_get(dg); me = ev.to_mesh(preserve_all_data_layers=True, depsgraph=dg); B = part(o, me); c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', c); c = c.reshape(-1, 3) @ np.array(ev.matrix_world.to_3x3()).T + np.array(ev.matrix_world.translation)
        if len(c):
            bad = np.array([b.endswith('_' + sd) and (b.startswith(FING) or b.startswith(('hand', 'lowerarm', 'upperarm', 'clavicle'))) for b in B]); hn = np.array([b.endswith('_' + sd) and (b.startswith(FING) or b.startswith('hand')) for b in B]); H_ += [c[hn]] if '.body' in o.name else []
            for p in me.polygons:
                if not any(bad[i] for i in p.vertices): F_.append(tuple(i + k for i in p.vertices))
            V_.append(c); k += len(c)
        ev.to_mesh_clear()
    T = BVHTree.FromPolygons([tuple(x) for x in np.vstack(V_)], F_); dp = 0; cnt = 0
    for x in np.vstack(H_)[::2]:
        co, no, _, ds = T.find_nearest(Vector(x), .08)
        if co is not None and (Vector(x) - co).dot(no) < -.002 and T.ray_cast(Vector(x), no, .5)[0] is not None: dp = max(dp, ds); cnt += 1
    return fl, dev, el, dp * 1000, cnt, np.array(mw @ m)
bad_ = 0
for nm in NAMES or [s[0] for s in SHOTS]:
    q = next(x for x in SHOTS if x[0] == nm); GUYS.clear(); t0 = time.time(); Shot.WD, Shot.SMP = (300, 8) if PIC else (64, 1); SH = REG[nm](); f0, f1 = round(q[1] * FPS), round(q[2] * FPS)
    if not GUYS: print(nm, 'no people', flush=True); continue
    MS = {g: [o for o in g.rig.children_recursive if o.type == 'MESH' and not o.hide_render and any(k in o.name for k in ('.body', 'suit', 'shirt', 'pants', 'robe'))] for g in GUYS}; R = {}
    for ms in MS.values():
        for o in ms:
            for z in o.modifiers:
                if z.type in ('SUBSURF', 'SOLIDIFY', 'MULTIRES'): z.show_viewport = False
    for f in [x for x in FR_ if f0 <= x < f1] or range(f0, f1, STP):
        SH.frame(f / FPS - q[1], q[2] - q[1]); dg = bpy.context.evaluated_depsgraph_get()
        if PIC: q_ = look.S.render; q_.use_motion_blur = False; look.S.cycles.samples = 8; q_.resolution_percentage = 100; render(f'{PIC}/{nm}_{f}.png'); continue
        for i, g in enumerate(GUYS):
            for sd in 'lr': R.setdefault((i, sd), []).append((f, *look_at(g, sd, dg, MS[g])))
    for (i, sd), r in R.items():
        fl, dv, el, dp = [np.array([x[k] for x in r]) for k in (1, 2, 3, 4)]; ps = np.array([x[6] for x in r]); j = np.abs(np.diff(fl)).max() / STP if len(r) > 1 else 0; w = [];
        if fl.max() > 75: w.append(f'flexed {fl.max():.0f} at f{r[int(fl.argmax())][0]}')
        if fl.min() < -65: w.append(f'bent back {fl.min():.0f} at f{r[int(fl.argmin())][0]}')
        if np.abs(dv).max() > 38: w.append(f'sideways {dv[np.abs(dv).argmax()]:.0f} at f{r[int(np.abs(dv).argmax())][0]}')
        if dp.max() > 6: w.append(f'inside body {dp.max():.0f} mm at f{r[int(dp.argmax())][0]}')
        if j > 14: w.append(f'jumps {j:.0f} deg a frame')
        bad_ += bool(w); print(nm, GUYS[i].nm, sd, f'flex {fl.min():.0f}..{fl.max():.0f} side {dv.min():.0f}..{dv.max():.0f} elbow {el.min():.0f}..{el.max():.0f} depth {dp.max():.0f}', 'FAIL ' + '; '.join(w) if w else 'ok', flush=True)
    print(nm, f'{time.time() - t0:.0f}s', flush=True)
sys.exit(bool(bad_))
