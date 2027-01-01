# calf cramp at night.  python3 film.py OUT WIDTH SAMPLES JOB/N "shots" [still]
import os, sys, math, json, importlib.util; D9 = os.path.dirname(os.path.abspath(__file__)); R9 = os.path.dirname(D9)
_s = importlib.util.spec_from_file_location('frz', R9 + '/freeze/film.py'); FZ = importlib.util.module_from_spec(_s); sys.modules['frz'] = FZ; _s.loader.exec_module(FZ)
_Q = D9; globals().update({k: v for k, v in vars(FZ).items() if not k.startswith('__')}); D9 = _Q; R9 = os.path.dirname(D9); REG.clear()
import hload, hmotion, hface; from mathutils import Quaternion
WW = json.load(open(D9 + '/words.json')); END = WW[-1][1] + .40
SHOTS = [(a, b, c, d) for a, b, c, d in json.load(open(D9 + '/shots.json'))]
SRC = open(D9 + '/scene.py').read(); MATS = SRC[SRC.index("scan('floor'"):SRC.index("def bx(name")]; ROOM = SRC[SRC.index("def bx(name"):SRC.index("# ---------- the man")]
def setmat(name, node, v): M[name].node_tree.nodes[node].outputs[0].default_value = float(v)
# ---------- the bedroom, metres
class Room9(Shot):
    haze = None; expo = .25
    def room9(s, lamp=1.0):
        ns = dict(globals()); ns['S'] = look.S; exec(MATS + ROOM, ns); mats9(); xskin(); dark((.010, .018, .045), 1.0)
        for L, T, W_, z, c in (((1.3, 1.1, 2.2), (0, 0, .7), 46, .7, (.45, .62, 1.0)), ((-.86, .86, 1.20), (-.3, 0, .8), 18 * lamp, .25, (1.0, .62, .30)), ((.4, -2.2, 1.9), (-.1, 0, .8), 24, 1.6, (.75, .82, 1.0))): o = area(L, T, z, W_, c); (setattr(o, 'visible_camera', False) if o else None)
        s.bl = None
class Man:
    """the man in pyjamas; pose = {bone: direction}, hands by targets"""
    def __init__(s, who='pal', loc=(-.42, -.05, .66), yaw=90, pyj=(.22, .36, .62)):
        old = who not in ('pal', 'man', 'boy', 'woman')
        if old: import cast; rig = cast.load(who, (0, 0, 0), 0)[0]; look.S.frame_set(1); bpy.context.view_layer.update(); rig.animation_data_clear(); [pb_.constraints.remove(c_) for pb_ in rig.pose.bones for c_ in list(pb_.constraints)]
        else: rig = hload.load_character(who, os.environ.get('HLIB', '/tmp/hlib')); hmotion.apply_bvh(rig, R9 + '/humans/mocap/82_08.bvh', frame_start=1, src_start=30, src_end=30, in_place=True); look.S.frame_set(1); s.upd(); rig.animation_data_clear()
        s.rig = rig; s.upd(); rig.rotation_euler = (0, 0, math.radians(yaw)); s.upd(); s.base = {b.name: b.matrix_basis.copy() for b in rig.pose.bones}; s.loc0 = rig.location.copy(); s.move(loc); a, b = s.P('thigh_l'), s.P('thigh_r'); d = V(math.cos(math.radians(yaw - 90)), math.sin(math.radians(yaw - 90)), 0); s.N, s.F = ('l', 'r') if (yaw == 90 and a.y < b.y) or (yaw != 90) else ('r', 'l')
        nm = f'pyj{len([m for m in D.materials if m.name.startswith("pyj")])}'; scan(nm, 'Fabric086', .16, 'obj', tint=pyj, sat=.5, bump=.8, dist=.0015, haze=False, sheen=.35); s.suit = next(o for o in rig.children_recursive if 'suit' in o.name or 'overall' in o.name or 'cloth' in o.name or 'shirt' in o.name); (s.suit.data.materials.clear(), s.suit.data.materials.append(M[nm])) if not old else 0; s.body = next(o for o in rig.children_recursive if o.name.endswith('.body'))
        for o in rig.children_recursive:
            if 'shoes' in o.name: o.hide_render = o.hide_viewport = True
        for md in list(s.body.modifiers):
            if md.type == 'MASK' and 'shoes' in md.name: s.body.modifiers.remove(md)
            elif md.type == 'MASK' and 'covered' in md.name.lower(): gi = s.body.vertex_groups['covered']; gi.remove([v.index for v in s.body.data.vertices if v.co.z < .14])
        hface.ensure_targets(rig)
        for o in hface.meshes(rig):
            for kb in o.data.shape_keys.key_blocks: kb.slider_max = 2.0
        s.upd()
    def upd(s): bpy.context.view_layer.update()
    def P(s, b, tail=False): pb = s.rig.pose.bones[b]; return s.rig.matrix_world @ (pb.tail if tail else pb.head)
    def move(s, loc): s.rig.location = s.rig.location + Vector(loc) - s.P('pelvis'); s.upd()
    def aim(s, bone, d):
        pb = s.rig.pose.bones[bone]; s.upd(); Mw = s.rig.matrix_world; h = Mw @ pb.head; t = Mw @ pb.tail; q = (t - h).normalized().rotation_difference(Vector(d).normalized()); pb.matrix = Mw.inverted() @ (Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ (Mw @ pb.matrix)); s.upd()
    def reach(s, sd, target, elbow, hand=None):
        sh = s.P('upperarm_' + sd); a = (s.P('lowerarm_' + sd) - sh).length; b = (s.P('hand_' + sd) - s.P('lowerarm_' + sd)).length; d = Vector(target) - sh; L = min(d.length, (a + b) * .998); u = d.normalized(); x = (a * a - b * b + L * L) / (2 * L); hh = math.sqrt(max(a * a - x * x, 0)); n = Vector(elbow); n = (n - u * n.dot(u)).normalized(); el = sh + u * x + n * hh; s.aim('upperarm_' + sd, el - sh); s.aim('lowerarm_' + sd, sh + u * L - s.P('lowerarm_' + sd)); s.aim('hand_' + sd, hand or d)
    def pose(s, p):
        """p: dict with loc, bones in order, reach list, face"""
        for b in s.rig.pose.bones: b.matrix_basis = s.base[b.name]
        s.upd(); s.move(p['loc']); [s.aim(b.replace('NEAR', s.N).replace('FAR', s.F), d) for b, d in p['b'].items()]; s.move(p['loc'])
        for sd, t, e, h in p.get('r', []): sd = s.N if sd == 'N' else s.F; t = t(s) if callable(t) else t; s.reach(sd, t, e, h)
        for fn in ('index', 'middle', 'ring', 'pinky', 'thumb'):
            for sd in 'lr':
                for k in range(1, 4): b = s.rig.pose.bones[f'{fn}_0{k}_{sd}']; b.rotation_mode = 'XYZ'; b.rotation_euler = (math.radians(p.get('curl', 18) * (.6 if fn == 'thumb' else 1)), 0, 0)
        for o in hface.meshes(s.rig):
            for kb in o.data.shape_keys.key_blocks[1:]:
                if kb.name in s.fk: kb.value = p.get('f', {}).get(kb.name, 0)
        s.upd()
    fk = {k for d_ in (hface.SCARED, hface.SURPRISE, hface.SMILE, PAIN, SHOCK, OPEN) for k in d_} | {'mouthFrownLeft', 'mouthFrownRight', 'mouthUpperUpLeft', 'mouthUpperUpRight'}
    def verts(s, o): ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); a = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', a); ev.to_mesh_clear(); m = np.array(ev.matrix_world); return a.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
def mixp(a, b, u):
    """between two poses"""
    u = cl(u); q = lambda x, y: tuple(np.asarray(x, float) * (1 - u) + np.asarray(y, float) * u); fa, fb = a.get('f', {}), b.get('f', {}); r = b if u > .35 else a
    return dict(loc=q(a['loc'], b['loc']), b={k: q(np.array(a['b'][k], float) / np.linalg.norm(a['b'][k]), np.array(b['b'][k], float) / np.linalg.norm(b['b'][k])) for k in a['b']}, r=r.get('r', []), f={k: fa.get(k, 0) * (1 - u) + fb.get(k, 0) * u for k in set(fa) | set(fb)}, curl=a.get('curl', 18) * (1 - u) + b.get('curl', 18) * u)
def wob9(p, t, k=1.0): return {**p, 'loc': tuple(np.array(p['loc']) + np.array([.004 * math.sin(9 * t), .006 * math.sin(7 * t + 1), 0]) * k), 'b': {b: tuple(np.array(d, float) + k * .035 * np.array([math.sin(8 * t + i), math.sin(6.5 * t + 2 * i), 0]) * (b.startswith(('spine', 'neck', 'head')))) for i, (b, d) in enumerate(p['b'].items())}}
CLOSED = {'eyeBlinkLeft': 1, 'eyeBlinkRight': 1}; BADP = {**PAIN, 'eyeSquintLeft': 1.3, 'eyeSquintRight': 1.3, 'jawOpen': .45, 'mouthStretchLeft': 1.1, 'mouthStretchRight': 1.1, 'browInnerUp': .8, 'mouthFrownLeft': .6, 'mouthFrownRight': .6}
SLEEP = dict(loc=(-.30, -.05, .645), b={'pelvis': (-1, 0, .02), 'spine_01': (-1, 0, .03), 'spine_02': (-1, 0, .05), 'spine_03': (-1, 0, .07), 'neck_01': (-1, 0, .22), 'head': (-1, -.02, .30), 'thigh_NEAR': (1, -.07, .03), 'calf_NEAR': (1, -.03, -.03), 'foot_NEAR': (.45, -.15, .85), 'thigh_FAR': (1, .08, .03), 'calf_FAR': (1, .04, -.03), 'foot_FAR': (.45, .15, .85)}, r=[('N', (-.42, -.20, .80), (0, -1, 0), (.3, .8, -.05)), ('F', (-.30, .30, .70), (0, 1, 0), (1, .1, -.1))], f=CLOSED)
SIT = dict(loc=(-.42, -.05, .66), b={'pelvis': (0, 0, 1), 'spine_01': (.10, 0, 1), 'spine_02': (.22, -.02, 1), 'spine_03': (.36, -.03, 1), 'neck_01': (.20, -.10, 1), 'head': (.04, -.14, 1), 'thigh_NEAR': (.78, -.10, .50), 'calf_NEAR': (.70, -.05, -.56), 'foot_NEAR': (.72, -.04, -.62), 'thigh_FAR': (1, .12, -.02), 'calf_FAR': (1, .05, -.06), 'foot_FAR': (.35, .05, .90)}, r=[('N', lambda m: m.P('calf_' + m.N).lerp(m.P('foot_' + m.N), .34) + Vector((-.045, -.095, .035)), (-.2, -1, -.2), (.25, 1.0, -.55)), ('F', lambda m: m.P('calf_' + m.N).lerp(m.P('foot_' + m.N), .34) + Vector((.04, .02, -.075)), (-.2, .6, -.5), (.55, -.5, .15))], f=BADP, curl=42)
FOLD = {**SIT, 'b': {**SIT['b'], 'thigh_NEAR': (.62, -.10, .80), 'calf_NEAR': (.10, -.05, -1), 'foot_NEAR': (.9, -.04, -.5)}}
PULLP = dict(loc=(-.42, -.05, .66), b={'pelvis': (.12, 0, 1), 'spine_01': (.45, 0, 1), 'spine_02': (.78, -.02, 1), 'spine_03': (1.05, -.03, 1), 'neck_01': (.6, -.1, 1), 'head': (.30, -.14, 1), 'thigh_NEAR': (1, -.10, .10), 'calf_NEAR': (1, -.06, -.08), 'foot_NEAR': (-.05, -.02, 1), 'thigh_FAR': (1, .22, -.02), 'calf_FAR': (1, .12, -.06), 'foot_FAR': (.35, .05, .90)}, r=[('N', lambda m: m.P('foot_' + m.N, True) + Vector((-.055, -.05, .015)), (0, -1, -.3), (1, .35, .1)), ('F', lambda m: m.P('foot_' + m.N, True) + Vector((-.055, .05, .015)), (0, .6, -.5), (1, -.35, .1))], f=BADP, curl=38)
RELAX = {**PULLP, 'f': {**CALM, 'mouthSmileLeft': .5, 'mouthSmileRight': .5, 'browInnerUp': .3}}
class Bed(Room9):
    def bed(s, **k): s.room9(**k); s.m = Man()
    def blanket(s, x0=-.25, x1=1.12, crump=0.0):
        """a duvet that lies on whatever is under it"""
        from scipy.ndimage import maximum_filter, gaussian_filter
        if s.bl: D.objects.remove(s.bl)
        n, m = 120, 100; X, Y = np.meshgrid(np.linspace(x0, x1, n), np.linspace(-.80, .70, m)); H = np.full((m, n), .565); P = np.vstack([s.m.verts(s.m.suit), s.m.verts(s.m.body)]); i = np.round((P[:, 0] - x0) / (x1 - x0) * (n - 1)).astype(int); j = np.round((P[:, 1] + .80) / 1.50 * (m - 1)).astype(int); ok = (i >= 0) & (i < n) & (j >= 0) & (j < m) & (P[:, 2] < 1.15); np.maximum.at(H, (j[ok], i[ok]), P[ok, 2]); H = gaussian_filter(maximum_filter(H, 5), 3.0) + .035; ov = np.clip((np.abs(Y + .03) - .63) / .10, 0, 1); H = H - ov * (.26 * np.clip((-.63 - Y) / .16, 0, 1) + .10); H += .022 * fb(X * 5, Y * 5, 4) + .012 * np.abs(np.sin(9 * X + 6 * Y + 3 * fb(X * 2, Y * 2, 2))) + crump * .16 * np.abs(fb(X * 6 + 3, Y * 6, 3)); H += .025 * np.exp(-((X - x0) / .035) ** 2); s.bl = poly('blk', np.stack([X, np.where(Y < -.70, -.70 - .02 * np.sin(20 * X), Y), H], -1).reshape(-1, 3), grid(n, m), 'duvet'); o = s.bl.modifiers.new('t', 'SOLIDIFY'); o.thickness = .03; o.offset = 1; smooth(s.bl, 1)
@shot
class k2(Bed):
    """two in the morning, fast asleep"""
    def build(s): s.bed(lamp=.25)
    def frame(s, t, d):
        b = .5 + .5 * math.sin(2.2 * t); p = {**SLEEP, 'b': {**SLEEP['b'], 'spine_03': (-1, 0, .07 + .03 * b), 'head': (-1, -.02 - .10 * ease((t - .4) / 1.2), .30)}}; s.m.pose(p); s.blanket(); h = V(*s.m.P('head')); take([(0, (V(-.70, .40, 1.02), V(-.72, .93, .68), 44), (V(-.62, .26, 1.08), V(-.72, .93, .68), 42)), (.75, (V(1.0, -1.9, 1.75), V(-.35, 0, .70), 32), (V(.45, -1.55, 1.45), V(-.55, 0, .72), 33))], t, d, 5, .004)
@shot
class k4(Bed):
    """he shoots up, both hands on the calf"""
    def build(s): s.bed()
    def frame(s, t, d):
        u = outq((t - .06) / .34); s.m.pose(wob9(mixp({**SLEEP, 'f': SHOCK}, SIT, u), t, u)); s.blanket(-.25 + .72 * u, 1.12, u); h = V(*s.m.P('head')); k = math.exp(-abs(t - .36) * 6); take([(0, (V(.62, -1.95, 1.50), V(-.2, -.05, .95), 36), (V(.35, -1.55, 1.25), h + V(.12, 0, -.05), 38)), (.92, (h + V(.62, -.60, .05), h + V(.02, 0, .04), 42), (h + V(.45, -.50, .02), h + V(.02, 0, .04), 46))], t, d, 5, .006 + .02 * k)
@shot
class k12(Bed):
    """stuck: what now"""
    def build(s): s.bed()
    def frame(s, t, d):
        lk = .5 + .5 * math.sin(3.4 * t); p = {**SIT, 'f': {**BADP, 'jawOpen': .25 + .3 * lk}, 'b': {**SIT['b'], 'head': (.04, -.14 - .30 * math.sin(2.6 * t), 1), 'calf_NEAR': (.70, -.05, -.56 - .08 * lk)}}; s.m.pose(wob9(p, t, .8)); s.blanket(.47, 1.12, 1); h = V(*s.m.P('head')); k = V(*s.m.P('calf_' + s.m.N)); take([(0, (V(1.35, -1.55, 1.75), V(-.05, 0, .85), 34), (V(.95, -1.35, 1.25), V(-.05, 0, .92), 36)), (1.5, (k + V(.30, -.75, .25), k + V(.10, 0, -.10), 42), (k + V(.05, -.62, .18), k + V(.08, 0, -.08), 44)), (2.6, (h + V(.58, -.42, .02), h + V(.02, 0, .04), 42), (h + V(.44, -.36, .02), h + V(.02, 0, .04), 46))], t, d, 5, .005)
@shot
class k13(Bed):
    """not folded: the opposite"""
    def build(s): s.bed()
    def frame(s, t, d):
        a = 1.38; u = ease((t - a) / .45); v = ease((t - .10) / .35); p = mixp(mixp(SIT, FOLD, v), {**PULLP, 'r': SIT['r']}, u); s.m.pose(wob9(p, t, .7)); s.blanket(.62, 1.12, 1); take([(0, (V(.10, -1.75, 1.10), V(-.05, 0, .85), 38), (V(.20, -1.45, 1.0), V(-.02, 0, .85), 40)), (a, (V(.75, -1.70, 1.35), V(.15, 0, .75), 36), (V(.50, -1.45, 1.15), V(.18, 0, .75), 37))], t, d, 5, .005)
@shot
class k14(Bed):
    """toes in both hands, pulled towards the knee"""
    def build(s): s.bed()
    def frame(s, t, d):
        u = ease((t - .55) / .9); f_ = np.array((.55, -.02, .85)) * (1 - u) + np.array((-.30, -.02, 1)) * u; p = {**PULLP, 'b': {**PULLP['b'], 'foot_NEAR': tuple(f_), 'spine_03': (1.05 - .25 * u, -.03, 1), 'spine_02': (.78 - .15 * u, -.02, 1)}}; s.m.pose(wob9(p, t, .5)); s.blanket(.80, 1.12, 1); f = V(*s.m.P('foot_' + s.m.N)); take([(0, (f + V(.75, -.85, .45), f + V(-.10, 0, .06), 40), (f + V(.35, -.75, .28), f + V(-.08, 0, .08), 42)), (1.45, (f + V(-.05, -.95, .22), f + V(-.18, 0, .06), 38), (f + V(-.25, -.80, .16), f + V(-.18, 0, .08), 40))], t, d, 5, .004)
@shot
class k16(Bed):
    """before bed: lean on the wall, back heel down"""
    who = 'pal'; tint_ = (.22, .36, .62)
    def build(s): s.room9(); s.m = Man(s.who, (1.80, 1.0, .95), 180, s.tint_); area((3.2, -.6, 1.2), (1.8, .6, .5), .8, 22, (1, .80, .58))
    def frame(s, t, d):
        b = .5 - .5 * math.cos(2.4 * t); y = .98 + .05 * b; p = dict(loc=(1.80, y - .10, .90 - .02 * b), b={'pelvis': (0, .10, 1), 'spine_01': (0, .16, 1), 'spine_02': (0, .20, 1), 'spine_03': (0, .22, 1), 'neck_01': (0, .15, 1), 'head': (-.10 * math.sin(1.3 * t), .02, 1), 'thigh_NEAR': (0, .62 + .12 * b, -1), 'calf_NEAR': (0, -.12 - .10 * b, -1), 'foot_NEAR': (0, 1, -.42), 'thigh_FAR': (0, -.46, -1), 'calf_FAR': (0, -.62, -1), 'foot_FAR': (0, 1, -.42)}, r=[('N', (1.98, 1.42, 1.38), (.4, -.3, -1), (0, .5, 1)), ('F', (1.62, 1.42, 1.38), (-.4, -.3, -1), (0, .5, 1))], f={**CALM, 'mouthSmileLeft': .4, 'mouthSmileRight': .4}, curl=4); s.m.pose(p); z = min(s.m.P('foot_l', True).z, s.m.P('foot_r', True).z); s.m.rig.location.z -= z + .005; s.m.upd(); take([(0, (V(3.95, -.70, 1.10), V(1.80, .72, .86), 32), (V(3.65, -.25, 1.0), V(1.80, .72, .86), 32)), (1.5, (V(3.1, -.55, .42), V(1.80, .42, .40), 34), (V(3.0, -.15, .48), V(1.80, .48, .42), 36))], t, d, 5, .004)
@shot
class k17(k16):
    who = 'dold'; tint_ = (.55, .20, .16)
@shot
class k19(Bed):
    """asleep again; a foot looks out from under the duvet and the toes pull back"""
    def build(s): s.bed(lamp=.35)
    def frame(s, t, d):
        u = .5 - .5 * math.cos(5 * t); p = {**SLEEP, 'f': {**CLOSED, 'mouthSmileLeft': .8, 'mouthSmileRight': .8}, 'b': {**SLEEP['b'], 'foot_NEAR': (.55 - .75 * u, -.12, .85)}}; s.m.pose(p); s.blanket(-.25, .52); f = V(*s.m.P('foot_' + s.m.N)); take([(0, (V(.75, -1.7, 1.50), V(-.45, 0, .70), 33), (V(.55, -1.45, 1.30), V(-.45, 0, .70), 34)), (1.45, (f + V(.70, -.62, .30), f + V(-.02, 0, .06), 42), (f + V(.45, -.50, .18), f + V(-.01, 0, .07), 46))], t, d, 5, .004)
# ---------- the leg, centimetres, standing on z = 0, toes to -y; laid on the bed by LAY
class Leg(Shot):
    haze = None; expo = .15
    def leg(s, x=False, set_=True):
        mats9(); matsf(); xskin()
        if set_: dark((.020, .030, .060), 1.0); scan('sheet9', 'Fabric085', 30, 'world', tint=(1.5, 1.55, 1.7), sat=.1, bump=.8, dist=.25, sheen=.3); X, Y = np.meshgrid(np.linspace(-70, 70, 160), np.linspace(-60, 60, 140)); poly('sh', np.stack([X, Y, -6.6 + 1.6 * fb(X * .05, Y * .05, 4) + .9 * np.abs(np.sin(.16 * X + .2 * Y + 3 * fb(X * .03, Y * .03, 3))) - 1.5 * np.exp(-(Y / 7) ** 2)], -1).reshape(-1, 3), grid(160, 140), 'sheet9'); area((-30, -45, 45), (0, 0, 0), 18, 26000, (1.0, .70, .42)); area((40, 35, 40), (0, 0, 0), 22, 40000, (.42, .60, 1.0)); area((0, -60, 15), (0, 0, 0), 20, 5000, (.8, .85, 1.0))
        else: dark((.012, .016, .026), 1.0); area((-35, -45, 50), (0, 0, 5), 20, 30000, (1, .86, .74)); area((40, 30, 30), (0, 0, 0), 20, 36000, (.5, .72, 1.0))
        s.f = Foot9('r', 'pal'); v = s.f.v; s.zk = v[:, 2].max(); bk = np.clip(s.f.no[:, 1] * 1.4 + .1, 0, 1); s.zc = s.zk * .70; s.w = np.exp(-((v[:, 2] - s.zc) / 5.2) ** 2) * bk; s.w2 = np.exp(-((v[:, 2] - s.zc - 1) / 2.6) ** 2 - ((v[:, 0] - v[:, 0].mean()) / 2.4) ** 2) * bk; cs = v[np.abs(v[:, 2] - s.zc) < 1.2]; s.cx = cs.mean(0); s.LAY = Matrix.Translation((0, 0, 0)) @ RY(math.pi / 2) @ RZ(math.pi) @ T_(-s.cx[0], -s.cx[1], -s.zc); s.o = []; s.f.wrinkle(0, wet=.15)
        q_ = v[np.abs(v[:, 2] - 8) < 1]; s.ank = (float(q_[:, 1].mean()), 7.0); emit('ouch', (1.0, .02, .008), 1.3); plain('tend', (.80, .70, .55), .4, (.66, .52, .38), 3, .4, .01, .5, sss=.3, ssc=.1)
        if x: s.f.o.data.materials[0] = M['xs']; s.inner()
        m = s.f.mat
    def inner(s):
        c = s.cx; plain('mus9', (.52, .075, .055), .42, (.36, .03, .03), 1.2, .5, .03, .5, sss=.35, ssc=.2); poly('bn', *tube(path([(c[0] - .4, c[1] - 1.6, 4), (c[0] - .3, c[1] - 1.9, 14), (c[0], c[1] - 1.7, 28), (c[0], c[1] - 1.2, s.zk + 4)]), [1.5 if i > 48 else .95 + .5 * (i < 6) for i in range(60)], 24)[:2], 'bone9').matrix_world = s.LAY; s.nP = path([(c[0], c[1] + 1.4, s.zk + 8), (c[0] + .2, c[1] + 1.9, s.zk - 1), (c[0] + .3, c[1] + 3.0, s.zc + 7), (c[0] + .1, c[1] + 3.4, s.zc + 3)]); s.o9 = poly('nv', *tube(s.nP, np.linspace(.42, .20, 60), 14)[:2], 'nerve'); s.o9.matrix_world = s.LAY
        for k in range(7): e = s.nP[-1] + V(1.4 * math.cos(k * .9), .5 * math.sin(2 * k), -1.5 - .8 * (k % 3)); poly('nb', *tube(path([s.nP[-8], s.nP[-1], e]), np.linspace(.18, .05, 60), 8)[:2], 'nerve').matrix_world = s.LAY
    def muscle(s, k, stretch=0.0, cool=0.0, t=0):
        """two heads of the calf; k 0 long and soft .. 1 yanked up towards the knee, short, fat and burning red"""
        b, f = sphere(110, 80); L = []; L_ = 10.2 * (1 - .40 * k + .10 * stretch); W_ = 2.15 * (1 + .58 * k - .10 * stretch); z0 = s.zc - 1.4 + 4.4 * k
        for sg in (-1, 1):
            zz = b[:, 2]; an = np.arctan2(b[:, 1], b[:, 0]); fib = .040 * np.sin(an * 26 + 1.5 * np.sin(5 * zz)); r = (1 + fib) * (1 + .12 * k * np.exp(-(zz / .35) ** 2)); L.append((np.stack([b[:, 0] * W_ * r * .80 + sg * 1.72, b[:, 1] * W_ * r * .85, zz * L_], -1) + V(s.cx[0], s.cx[1] + 2.1 + 1.0 * k, z0 - .8 * (sg > 0)), f))
        v, f = merge(L); o = poly('mu', v, f, 'mus9', rest=(v - V(0, 0, z0)) * V(1.2, 1.2, .25)); o.matrix_world = s.LAY; s.o.append(o)
        lo = z0 - .78 * L_; P = path([(s.cx[0], s.cx[1] + 1.3, lo + 1.5), (s.cx[0], s.cx[1] + 1.7, lo - 2), (s.cx[0], s.cx[1] + 2.5 - .5 * k, 9), (s.cx[0], s.cx[1] + 3.0, 3 + 2.2 * k)]); o = poly('ten', *tube(P, np.interp(np.linspace(0, 1, 60), [0, .25, .6, 1], [1.7 - .3 * k, .85 - .25 * k, .55 - .12 * k, .7]), 20)[:2], 'tend'); o.matrix_world = s.LAY; s.o.append(o)
        for n_ in M['mus9'].node_tree.nodes:
            if n_.type == 'BSDF_PRINCIPLED': n_.inputs['Emission Color'].default_value = (1.0, .006, .002, 1); n_.inputs['Emission Strength'].default_value = (.30 + .16 * math.sin(17 * t)) * k ** 2 * (1 - cool)
    def pain(s, t, n=3, sp=1.25, k=1.0):
        """red waves of pain that leave the knot, around the leg"""
        a = np.linspace(0, 2 * np.pi, 70); L = []
        for i in range(n):
            u = (sp * t + i / n) % 1; R_ = 7.5 + 8.5 * u; L.append(tube(np.stack([s.cx[0] + R_ * np.cos(a), s.cx[1] + 1.6 + R_ * np.sin(a), 0 * a + s.zc + 3.0], -1), .20 * k * (1 - u) ** .8 + .002, 8)[:2])
        v, f = merge(L); o = poly('pn', v, f, 'ouch'); o.matrix_world = s.LAY; o.visible_shadow = False; s.o.append(o)
    def glow(s, e, col=(1.0, .06, .02)):
        c = np.array(s.LAY @ Vector((s.cx[0], s.cx[1] + 7.5, s.zc + 2)))
        if not hasattr(s, 'gl'): s.gl = point(tuple(c), 1.0, 0, col)
        s.gl.data.energy = e; s.gl.data.color = col
    def shape(s, k, t=0, tr=0.0):
        """the knot jumps up under the skin and the foot is dragged down by the tendon"""
        n = s.f.no; v = s.f.v; z0 = s.zc - 1.4 + 4.4 * k; bk = np.clip(n[:, 1] * 1.4 + .1, 0, 1); w = np.exp(-((v[:, 2] - z0) / 5.0) ** 2) * bk; w2 = np.exp(-((v[:, 2] - z0 - 1) / 2.6) ** 2 - ((v[:, 0] - v[:, 0].mean()) / 2.6) ** 2) * bk; q = pn(v[:, 0] * .9, v[:, 2] * .55 + 3); hol = np.exp(-((v[:, 2] - z0 + 11) / 4.0) ** 2) * bk
        d = 1.6 * w * k + .8 * w2 * k * (1 + .5 * q) - .7 * hol * k + tr * .06 * w * np.sin(3 * v[:, 2] + 40 * t); X = n * d[:, None]
        an = math.radians(36) * k; wz = np.clip((13.5 - v[:, 2]) / 10.0, 0, 1); wz = wz * wz * (3 - 2 * wz); th = an * wz; y0, zA = s.ank; yy, zz = v[:, 1] - y0, v[:, 2] - zA; X[:, 1] += yy * np.cos(th) - zz * np.sin(th) - yy; X[:, 2] += yy * np.sin(th) + zz * np.cos(th) - zz
        s.f.wrinkle(0, extra=X); s.f.put(s.LAY)
    def clr(s): [D.objects.remove(o) for o in s.o]; s.o = []
@shot
class k1(Leg):
    """a calf on the sheet, and it locks"""
    def build(s): s.leg()
    def frame(s, t, d): a = .62; k = outq((t - a) / .14) * (1 + .10 * math.sin(38 * t) * math.exp(-max(0, t - a) * 3)); s.shape(k, t, 1.0 * (t > a)); s.glow(22000 * k * (.75 + .25 * math.sin(16 * t))); q = math.exp(-abs(t - a - .06) * 9); take([(0, (V(-66, -44, 38), V(-14, 0, 0), 34), (V(-50, -42, 28), V(-10, 0, 0), 35)), (a + .42, (V(-22, -44, 20), V(-2, 0, 1), 36), (V(-12, -36, 13), V(0, 0, 1.5), 38))], t, d, 9, .03 + .5 * q)
@shot
class k3(Leg):
    """the whole leg, standing: the calf muscle is suddenly yanked up, red and burning"""
    expo = .05
    def build(s):
        s.leg(True, False); T = T_(0, 0, 0) @ RY(-math.radians(74)); L0 = s.LAY.copy(); s.LAY = T @ L0
        for o in D.objects:
            if o.type == 'MESH' and o.name.split('.')[0] in ('bn', 'nv', 'nb'): o.matrix_world = s.LAY
    def frame(s, t, d):
        s.clr(); a = 1.62; u = t - a; k = 0 if u < 0 else 1 - math.exp(-u * 26) * math.cos(u * 30) * 1.0; k = k * (1 + .025 * math.sin(40 * t) * (u > .2)); pre = .10 * math.sin(30 * t) * (.7 < t < 1.62) * (.3 + t / 1.6); s.shape(k + max(0, pre), t, 1.0 * (u > 0)); s.muscle(k + max(0, pre), 0, 0, t); s.glow(3600 * min(1, k) * (.65 + .35 * math.sin(17 * t)) if u > 0 else 0)
        if u > .05: s.pain(u)
        q = math.exp(-abs(u - .05) * 8); take([(0, (V(-34, -46, 1), V(-1.5, 0, -10.5), 38), (V(-29, -43, 0), V(-1.5, 0, -10.5), 38)), (a + .66, (V(-26, -32, 3), V(.5, 0, -.5), 38), (V(-19, -27, 3), V(.8, 0, .3), 40))], t, d, 9, .03 + .9 * q)
@shot
class k9(Leg):
    """who locked it: a padlock snaps shut on the calf"""
    def build(s):
        s.leg(); c = s.cx; s.ch = []; R_ = np.percentile(np.linalg.norm((s.f.v[np.abs(s.f.v[:, 2] - s.zc) < 1.5] - s.cx)[:, :2], axis=1), 97) + 1.1; n = 18; a = np.linspace(0, 2 * np.pi, 40); L = []
        for i in range(n): th = 2 * math.pi * i / n; ov = np.stack([1.45 * np.cos(a), .85 * np.sin(a), 0 * a], -1); m = np.array(RZ(th + math.pi / 2).to_3x3()) @ np.array(RX(math.pi / 2 * (i % 2) + .5).to_3x3()); p = V(math.cos(th) * R_ * 1.0, math.sin(th) * R_ * 1.05, 0); L.append(tube(ov @ m.T + p, .30, 12)[:2])
        v, f = merge(L); s.chain = poly('ch', v, f, 'steel'); s.R_ = R_; s.lk = link(D.objects.new('lk', None)); b = bx((0, 0, 0), (6.2, 2.6, 5.2), 'brass9', .5); kh = lat([(0, 0), (.62, 0), (.62, .12), (0, .12)], 'black', 32); kh.rotation_euler = (math.pi / 2, 0, 0); kh.location = (0, -1.28, .3); k2_ = bx((0, -1.34, -.6), (.42, .12, 1.5), 'black', .03); P = np.array([(-1.9, 0, 0), (-1.9, 0, 3.0)] + [(-1.9 * math.cos(q), 0, 3.0 + 1.9 * math.sin(q)) for q in np.linspace(.2, math.pi - .2, 14)] + [(1.9, 0, 3.0), (1.9, 0, 0)]); s.sh = poly('sk', *tube(P, .52, 20)[:2], 'steel'); [setattr(o, 'parent', s.lk) for o in (b, kh, k2_)]
    def frame(s, t, d):
        a = .85; s.shape(.85, t, .6); u = outq(t / .5); s.chain.matrix_world = T_(0, 0, 0) @ RY(math.pi / 2) @ RX(.0) @ RZ(3 * (1 - u)) @ Matrix.Scale(1 + 1.2 * (1 - u), 4); cl_ = ease((t - a + .10) / .10); j = .5 * math.sin(50 * t) * math.exp(-max(0, t - a) * 7) * (t > a); m = T_(0, -s.R_ * 1.10 - 1.2, -.5 - 16 * (1 - outq((t - .15) / .5)) * 0 + 12 * (1 - outq((t - .15) / .5)) + j) @ RY(.10 * j); s.lk.matrix_world = m; s.sh.matrix_world = m @ T_(0, 0, 2.6 + 1.7 * (1 - cl_)); s.glow(3000); take([(0, (V(-22, -44, 16), V(0, -3, 2), 36), (V(-6, -34, 9), V(0, -4, 1), 38))], t, d, 9, .03 + .35 * math.exp(-abs(t - a) * 10))
@shot
class k10(Leg):
    """not the muscle: the nerve above it"""
    def build(s): s.leg(True, False); s.q = None
    def frame(s, t, d):
        s.clr(); s.shape(.6, t, .5); s.muscle(.9 + .06 * math.sin(20 * t), 0, 0, t); s.glow(2200 * max(.2, 1 - .6 * t)); L = []
        for k in range(5): u = (t * .9 + k / 5) % 1; b, f = sphere(16, 11); L.append((b * V(.62, .62, 1.0) + s.nP[int(u * 59)], f))
        v, f = merge(L); o = poly('pp', v, f, 'puls'); o.matrix_world = s.LAY; s.o.append(o); n = np.array(s.LAY @ Vector(s.nP[25])); e = np.array(s.LAY @ Vector(s.nP[-1])); take([(0, (V(-12, -46, 18), V(-4, 0, 0), 36), (V(-2, -36, 14), V(-1, 0, 1), 38)), (1.65, (e + V(-6, -20, 11), e + V(-1, 0, 0), 36), (e + V(-9, -13, 8), e + V(-1, 0, 0), 38))], t, d, 9, .03)
@shot
class k11(Inside):
    """squeeze! squeeze! the nerve fires into the fibres and they jerk"""
    def build(s): s.tissue(5.2, 36, 9); plain('fibr', (.60, .10, .075), .36, (.42, .045, .04), 1.0, .5, .03, .5, sss=.35, ssc=.2); s.o = []; g = np.random.default_rng(4); s.F = [(2.9 * math.cos(a), -.6 + 2.3 * math.sin(a) - .5, g.uniform(.55, .85), g.uniform(0, 6)) for a in np.linspace(math.pi * 1.02, math.pi * 1.98, 6)] + [(x, -1.7, .7, x) for x in (-1.2, .1, 1.3)]; s.pl = point((0, 6, 1.0), .3, 300, (1, .62, .2)); area((0, -4, 3.2), (0, 9, -1), 2.5, 900, (1, .88, .8)); area((0, 14, 3.6), (0, 8, 0), 2, 900, (.6, .75, 1.0))
    def frame(s, t, d):
        s.clr = [D.objects.remove(o) for o in s.o]; s.o = []; y = np.linspace(-6, 32, 160); ph = (t * 2.6) % 1; k = math.exp(-ph * 4) * (t > .15); L = []
        for x, z, r, q in s.F: P = np.stack([x + .1 * np.sin(.4 * y + q), y, z + .1 * np.cos(.5 * y + q) + .35 * k * np.exp(-((y - 6) / 4) ** 2)], -1); L.append(tube(P, r * (1 + .30 * k * np.exp(-((y - 6) / 4) ** 2)) * (1 + .045 * np.sin(y * 9 * (1 + .25 * k))), 26)[:2])
        v, f = merge(L); s.o.append(poly('fb', v, f, 'fibr')); T9 = path([(1.6, -5, 3.0), (1.2, 1, 2.4), (.6, 4, 1.7), (.2, 6.2, .6)]); s.o.append(poly('nv', *tube(T9, np.linspace(.42, .26, 60), 16)[:2], 'nerve')); L = []
        for j in range(7): a = j * .9; e = V(.2 + 2.2 * math.cos(a), 6.2 + 1.5 * math.sin(a), -.9); L.append(tube(path([T9[-6], T9[-1], e]), np.linspace(.20, .10, 60), 9)[:2]); b, f = sphere(14, 10); L.append((b * V(.30, .30, .16) + e, f))
        v, f = merge(L); s.o.append(poly('nt', v, f, 'nerve')); L = [(lambda b, f: (b * V(.45, .8, .45) + T9[int(cl(ph * 1.0 + .0) * 59)], f))(*sphere(18, 12))]
        if k > .12: L += [bolt(T9[-1], V(.2 + 2.6 * math.cos(a), 6.2 + 2.4 * math.sin(a), -1.4), int(t * 24) * 9 + j, .05, .3) for j, a in enumerate(np.random.default_rng(int(t * 24)).uniform(0, 6.3, 7))]
        v, f = merge(L); s.o.append(poly('sg', v, f, 'puls')); s.pl.data.energy = 200 + 1500 * k; take([(0, (V(-1.4, -4.2, 2.6), V(.2, 6, -.1), 24), (V(-.5, -1.4, 2.0), V(.2, 6.5, -.2), 24)), (max(1.2, d - 1.0), (V(1.8, 1.0, .9), V(0, 7, -.9), 22), (V(.6, 1.6, 1.4), V(.1, 7, -.8), 22))], t, d, 8, .03 + .10 * k)
@shot
class k15(Leg):
    """the muscle is drawn long and lets go"""
    def build(s): s.leg(True)
    def frame(s, t, d): s.clr(); u = ease((t - .15) / 1.0); r = ease((t - 1.05) / .5); s.shape(.75 * (1 - u), t, .6 * (1 - u)); s.muscle(1 - u, u * (1 - .4 * r), r, t); s.glow(3000 * (1 - r) + 2600 * r, (1.0, .06 + .9 * r, .02 + .28 * r) if r < .5 else (.10, 1.0, .35)); take([(0, (V(-4, -36, 15), V(1, 0, 1), 36), (V(-20, -42, 19), V(-5, 0, 0), 36)), (1.25, (V(-44, -44, 24), V(-9, 0, 0), 36), (V(-34, -50, 24), V(-8, 0, 0), 36))], t, d, 9, .03)
# ---------- night houses, pills
@shot
class k5(Shot):
    """ten windows; six of them light up"""
    haze = None; expo = .1
    def build(s):
        mats9(); matsf(); xskin(); dark((.012, .020, .050), 1.0); s.W = []; bx((0, 6, 9), (26, 8, 26), 'brick', .05); emit('dkw', (.010, .016, .034), 1.0); plain('frm', (.40, .36, .30), .7); g = np.random.default_rng(2)
        for i in range(10):
            x, z = -8.8 + 4.4 * (i % 5), 13.2 if i < 5 else 6.4; bx((x, 1.90, z), (2.9, .3, 3.9), 'frm', .06); m, n = look.new(f'wn{i}'); e = n('ShaderNodeEmission', i={'Color': (1.0, .50, .16, 1), 'Strength': 0}); e.name = 'e'; b = n('ShaderNodeBsdfGlossy', i={'Color': (.10, .13, .20, 1), 'Roughness': .15}); a = n('ShaderNodeAddShader'); n.link(e.outputs[0], a.inputs[0]); n.link(b.outputs[0], a.inputs[1]); kit.out(n, a.outputs[0], False); bx((x, 1.76, z), (2.5, .1, 3.5), f'wn{i}', .02); [bx((x + a_, 1.66, z + b_), sz, 'frm', .02) for a_, b_, sz in ((0, 0, (.12, .14, 3.5)), (0, .5, (2.5, .14, .12)))]; bx((x, 1.45, z - 2.05), (3.2, .8, .22), 'conc', .04); l = point((x, .9, z), .4, 0, (1.0, .52, .20)); hd, f = sphere(24, 16); sil = [poly('sl', hd * V(.42, .06, .52) + V(x - .3, 1.70, z + .15), f, 'black'), poly('sl', hd * V(.85, .06, .8) + V(x - .3, 1.70, z - 1.2), f, 'black')]; [setattr(o, 'hide_render', True) for o in sil]; s.W.append((l, sil, z))
        area((-22, -26, 34), (0, 2, 9), 14, 5200, (.45, .60, 1.0)); X, Y = np.meshgrid(np.linspace(-60, 60, 40), np.linspace(-50, 10, 40)); poly('gr', np.stack([X, Y, 0 * X], -1).reshape(-1, 3), grid(40, 40), 'conc'); b, f = sphere(40, 28); poly('mo', b * 1.7 + V(-9, 30, 33), f, 'lamp')
    def frame(s, t, d):
        for k, i in enumerate((2, 6, 4, 0, 8, 5)):
            u = t - (.25 + .20 * k); l, sil, z = s.W[i]; on = 0 if u < 0 else (1 if u > .12 else (.3 if int(u * 50) % 2 else 1)); M[f'wn{i}'].node_tree.nodes['e'].inputs[1].default_value = 3.0 * on; l.data.energy = 260 * on; jump = .5 * abs(math.sin(13 * u)) * math.exp(-u * 2.5) if u > 0 else 0; [(setattr(o, 'hide_render', u < .08), setattr(o, 'location', (.12 * math.sin(20 * u) * math.exp(-u * 1.5) if u > 0 else 0, 0, jump * .5))) for o in sil]
        take([(0, (V(-9, -34, 7), V(0, 2, 9.8), 26), (V(3, -31, 10), V(0, 2, 9.8), 26))], t, d, 11, .05)
class Pills(Set):
    def bottle_(s):
        s.table(); matsf(); [bx((0, i * 1.9, -.15), (40, 1.865, .3), 'tbl', .04) for i in range(-16, -5)]; area((-22, -34, 34), (0, -3, 4), 14, 13000, (1.0, .84, .68)); area((28, -8, 28), (0, -3, 4), 14, 13000, (.68, .86, 1.0)); m, n = look.new('amb'); lw = n('ShaderNodeLayerWeight', i={'Blend': .35}); tr = n('ShaderNodeBsdfTransparent', i={'Color': (.95, .50, .14, 1)}); g = n('ShaderNodeBsdfGlossy', i={'Roughness': .06}); df = n('ShaderNodeBsdfDiffuse', i={'Color': (.55, .18, .02, 1)}); a = n('ShaderNodeMixShader', i={0: .22}); n.link(tr.outputs[0], a.inputs[1]); n.link(df.outputs[0], a.inputs[2]); x = n('ShaderNodeMixShader'); n.link(n.m('MULTIPLY', lw.outputs['Fresnel'], .8), x.inputs[0]); n.link(a.outputs[0], x.inputs[1]); n.link(g.outputs[0], x.inputs[2]); kit.out(n, x.outputs[0], False); plain('pill', (.80, .78, .72), .55, (.72, .70, .64), 30, .3, .01, sss=.2, ssc=.1); s.k = link(D.objects.new('bt', None)); L = [lat([(2.55, .2), (2.7, 0), (2.7, .3), (2.7, 6.6), (2.2, 7.3), (2.2, 8.0), (2.05, 8.0), (2.05, 7.2), (2.55, 6.5)], 'amb', 90), lat([(2.74, 1.1), (2.76, 1.12), (2.76, 5.7), (2.74, 5.72)], 'enam', 90)]; lab = decal(words([('Mg', 330)], 700, 420, fill=255) if False else words([('Mg', 330)], 700, 420), (0, -2.80, 3.4), 3.6, 2.2, (.06, .20, .42), depth=.01); L.append(lab[0]); [setattr(o, 'parent', s.k) for o in L if o]; s.P = [poly('pl', *(lambda b, f: (b * V(.42, .42, .20), f))(*sphere(20, 12)), 'pill')]; s.P += [inst(s.P[0], (0, 0, -20)) for _ in range(139)]
@shot
class k7(Pills):
    """the usual suspect tips over and spills"""
    def build(s): s.bottle_(); g = np.random.default_rng(3); s.v = [(g.uniform(.30, 1.25), V(g.uniform(2, 11), g.normal() * 3.0 - 1.0, 0), g.uniform(-9, 9, 3), g.uniform(-1.6, 1.6), g.uniform(-1.4, 1.4)) for _ in s.P]
    def frame(s, t, d):
        u = ease((t - .22) / .30); j = .10 * math.sin(26 * (t - .5)) * math.exp(-max(0, t - .5) * 6) * (t > .5); m = T_(-2.7 + 0, 0, bounce(t + .05, 5, .14) if t < .22 else 0) @ T_(2.7, 0, 0) @ RY(math.pi / 2 * u * (1 - .02) + j) @ T_(-2.7, 0, 0) if False else T_(-3, 0, 0) @ T_(2.7, 0, 0) @ RY(math.pi / 2 * u + j) @ T_(-2.7, 0, 0); s.k.matrix_world = m; mo = np.array(m @ Vector((0, 0, 8.2)))
        for o, (t0, vv, w, a, b) in zip(s.P, s.v):
            q = t - t0
            if q < 0: o.matrix_world = m @ T_(a * .9, b * .9, 1.0 + 3.6 * ((t0 * 7) % 1)) @ Euler(w).to_matrix().to_4x4()
            else: e = 1 - math.exp(-2.2 * q); p = mo + V(vv[0] * e, b + vv[1] * e, 0); z = max(.22, mo[2] - 40 * q * q) + .5 * abs(math.sin(14 * q)) * math.exp(-5 * q); o.matrix_world = T_(p[0], p[1], z) @ Euler([x * min(q, .5) for x in w[:2]] + [w[2] * e]).to_matrix().to_4x4() if q < .5 else T_(p[0], p[1], z) @ RZ(w[2] * e)
        take([(0, (V(-9, -22, 8), V(0, 0, 3.4), 40), (V(4, -21, 7), V(3, 0, 2.2), 38))], t, d, 9, .03 + .3 * math.exp(-abs(t - .5) * 9))
@shot
class k6(k7):
    """every finger points at it"""
    def build(s): s.bottle_(); s.H = [(Hand9(curl=dict(index=(2, 4, 3), middle=(70, 82, 44), ring=(74, 84, 44), pinky=(76, 84, 44), thumb=(30, 26, 30)), d=d_, n=n_, side=sd, lv=2), V(*d_)) for d_, n_, sd in (((1, .15, -.12), (0, 0, 1), 'r'), ((-1, .15, -.12), (0, 0, 1), 'l'), ((.34, .30, -.90), (0, -1, -.3), 'r'))]; [h.wrinkle(0, wet=.2) for h, _ in s.H]
    def frame(s, t, d):
        s.k.matrix_world = T_(0, 0, 0) @ RZ(.05 * math.sin(9 * t)); [setattr(o, 'matrix_world', T_(1.5 * math.cos(i * 2.4) * ((i * .37) % 1) ** .5, 1.5 * math.sin(i * 2.4) * ((i * .37) % 1) ** .5, .5 + .04 * i) @ RX(i)) for i, o in enumerate(s.P)]
        for i, (h, d_) in enumerate(s.H): u = outq((t - .10 - .28 * i) / .28); g = 1 - u; pk = .5 * max(0, math.sin(9 * t + 2 * i)) * u; tp = h.J['index'][3]; h.put(T_(*(V(0, 0, 4.6) - d_ / np.linalg.norm(d_) * ((3.9 if i < 2 else 5.2) + pk + 22 * g) - tp)))
        take([(0, (V(-6, -34, 21), V(0, 0, 4), 36), (V(5, -30, 16), V(0, 0, 4), 37))], t, d, 11, .03)
@shot
class k8(Pills):
    """the test: nothing is missing, the glass is full to the line"""
    def build(s):
        s.bottle_(); s.k.location = (-9, 6, 0); lat([(0, .3), (3.0, .3), (3.2, 9.6), (3.35, 9.7), (3.45, 9.6), (3.25, 0), (0, 0)], 'pane', 90); emit('grn', (.10, 1.0, .30), 3.0); s.rg = poly('rg', *tube(np.array([(3.55 * math.cos(a), 3.55 * math.sin(a), 7.2) for a in np.linspace(0, 2 * np.pi, 80)]), .09, 10)[:2], 'grn'); g = np.random.default_rng(4); s.q = [(r := 2.6 * g.uniform(0, 1) ** .5, a := g.uniform(0, 6.3), V(r * math.cos(a), r * math.sin(a), .5 + 6.6 * i / len(s.P)), .05 + 1.25 * i / len(s.P), g.uniform(0, 6, 3)) for i in range(len(s.P))]
    def frame(s, t, d):
        for o, (_, _, p, t0, w) in zip(s.P, s.q): q = t - t0; z = p[2] + max(0, 14 - 60 * q * q - 20 * q) if q < .5 else p[2]; o.hide_render = q < 0; o.location = (p[0], p[1], z + .25 * abs(math.sin(16 * q)) * math.exp(-6 * max(0, q - .3)) * (q > .3)); o.rotation_euler = w
        next(q for q in M['grn'].node_tree.nodes if q.type == 'EMISSION').inputs['Strength'].default_value = 1.0 + 7 * ease((t - 1.3) / .2) * (.7 + .3 * math.sin(14 * t)); take([(0, (V(-10, -22, 13), V(0, 0, 5), 38), (V(5, -20, 9), V(0, 0, 5.4), 40))], t, d, 9, .02)
@shot
class k18(Shop):
    """the doctor has a look"""
    def build(s):
        matsz(); tiles('stile', (.42, .46, .42), (.55, .55, .5), 1.0); dark((.05, .05, .05), 1.0); X, Z = np.meshgrid(np.linspace(-4, 4, 40), np.linspace(0, 3.4, 30)); poly('wl', np.stack([X, 0 * X + 1.6, Z], -1).reshape(-1, 3), grid(40, 30), 'stile', rest=np.stack([X / .2, Z / .2, 0 * X], -1).reshape(-1, 3)); bx((.9, 1.2, .45), (1.3, .7, .9), 'enam', .02); bx((.9, 1.15, 1.35), (.5, .05, .6), 'woodh', .01); bx((.9, 1.12, 1.35), (.42, .02, .52), 'enam', .005); area((-1.3, -1.5, 2.5), (0, 0, 1.5), .9, 70, (1.0, .92, .82)); area((1.6, .4, 2.4), (0, 0, 1.4), .8, 60, (.7, .85, 1.0)); s.G = []
        for i, (nm, x, yw) in enumerate((('dafm', -.34, 52), ('dman', .36, -52))):
            g = Guy(nm, (x, .15, 0), yw); h = g.h / 1.75; s.G.append(g); o = 'r' if i == 0 else 'l'; k = -1 if o == 'r' else 1; rest_arm(g, 'l' if o == 'r' else 'r'); g.arm(o, [(q * .45, g.w((k * (.24 + .06 * (q % 2)), -.34, (1.10 + .16 * ((q + i) % 2)) * h)), g.d((k * .1, -.8, .5)), g.d((-k * .6, .1, .8)), g.w((k * .55, .1, .95 * h))) for q in range(9)]); g.grip(o, 14, 8); tk = {**CALM, 'mouthSmileLeft': .4, 'mouthSmileRight': .4}; g.face(fkeys([(q * .13, {**tk, 'jawOpen': (.30 if q % 2 else .06) if i == 0 else 0, 'browInnerUp': .5 * (q // 5 % 2)}) for q in range(24)])); g.pose([(q * .5, {'neck_01': (4 * (i == 0), 0, 18 * (i == 0)), 'head': (6 if i == 1 and q % 2 else 10 * (i == 0), 0, 3 * (-1) ** q + 22 * (i == 0)), 'spine_03': (2 * (q % 2), 0, 0)}, (0, 0, 0)) for q in range(8)])
        g = s.G[0]; g.recolor('casualsuit', .56, top=(.72, .73, .70), k=.95); plain('tubk', (.03, .05, .09), .5); P = [g.w(q) for q in ((-.085, -.02, 1.50), (-.075, -.115, 1.40), (-.02, -.165, 1.25), (.02, -.165, 1.25), (.075, -.115, 1.40), (.085, -.02, 1.50))]; poly('ste', *tube(path([tuple(p) for p in P]), .0055, 12)[:2], 'tubk'); b, f = sphere(24, 14); poly('std', b * V(.024, .012, .024) + V(*g.w((0, -.175, 1.235))), f, 'steelm')
    def frame(s, t, d): s.set(t); take([(0, (V(-.75, -1.95, 1.42), V(0, .1, 1.42), 38), (V(.45, -1.60, 1.48), V(0, .1, 1.48), 40))], t, d, 5, .005)
SY.SHOTS[:] = SHOTS
if __name__ == '__main__':
    src = open(R9 + '/sylv/film.py').read(); exec(compile(src[src.index("    O, WD, SMP, job"):].replace('\n    ', '\n')[4:], 'main', 'exec'))
