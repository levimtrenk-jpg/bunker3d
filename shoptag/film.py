# "the bell on the shirt": every shot that happens in the shop.  python3 film.py OUT WIDTH SAMPLES JOB/NJOBS "shots" [still]
from store import *
from act import Arm; REG.clear()
from times import S as TIMES, rel
def walkmo(g, d, f0=12):
    import hmotion; hmotion.apply_bvh(g.rig, R1 + '/humans/mocap/16_15.bvh', frame_start=1, fps=30, src_start=f0, src_end=f0 + int(120 * (d + .3)), in_place=True, yaw=0); hmotion.relax_fingers(g.rig, 1, int(d * 30) + 9)
FACE = lambda *k: {**{q: 0 for d_ in (hface.SCARED, hface.SURPRISE, hface.FOCUS, hface.SMILE, hface.BLINK) for q in d_}, **{a: b for d_ in k for a, b in d_.items()}}
CALM = FACE(dict(eyeBlinkLeft=0, eyeBlinkRight=0, mouthSmileLeft=.25, mouthSmileRight=.25)); BLINK = lambda f: {**f, 'eyeBlinkLeft': 1, 'eyeBlinkRight': 1}
CRINGE = {**FACE(dict(browInnerUp=.85, browDownLeft=.25, browDownRight=.25, mouthStretchLeft=.65, mouthStretchRight=.65, mouthPressLeft=.3, mouthPressRight=.3, mouthFrownLeft=.3, mouthFrownRight=.3, cheekSquintLeft=.4, cheekSquintRight=.4, eyeSquintLeft=.25, eyeSquintRight=.25))}
UP, DN = Vector((0, 0, 1)), Vector((0, 0, -1))
import groom as _GR
def _hl(p, recede=0.0, nz=0.0035): az = np.degrees(np.arctan2(np.abs(p[:, 0]), p[:, 1])); return p[:, 2] - np.interp(az, [0, 25, 40, 50, 58, 66, 74, 84, 92, 180], [.043, .045, .044, .034, .014, -.010, -.034, -.046, -.050, -.060]) - recede * .03 * np.clip(1 - az / 75, 0, 1) - nz * _GR.noise3(p[:, 0] * 170, p[:, 1] * 170, p[:, 2] * 170 + 3)
_GR.hairline = _hl          # hair reaches the temples and grows down in front of the ear
_G = Guy
class Guy(_G):
    def __init__(s, name, *a, **k):
        super().__init__(name, *a, **k)
        if name in ('dafw', 'dred'): tuck(s, name == 'dafw')
        if name == 'dred': knit(s, 't-shirt', 'tee', .009, 1, 2)
        if name == 'dafm': knit(s, 'casualsuit', 'shirt+jeans', .008, 2, 2)
def tuck(g, over):
    """sweater over the trousers: the waistband shrinks under it. tucked shirt: it reaches deeper into the trousers. no skin at the waist when the body bends"""
    top, bot = (next(o for o in g.rig.children_recursive if k in o.name) for k in (('sweater', 'pants') if over else ('t-shirt', 'pants')))
    def pts(o): return np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
    def put_(o, W, ix):
        iv = o.matrix_world.inverted(); me = o.data
        for i in np.nonzero(ix)[0]:
            p = iv @ Vector(W[i]); d = p - me.vertices[int(i)].co; me.vertices[int(i)].co = p
            for kb in (me.shape_keys.key_blocks if me.shape_keys else ()): kb.data[int(i)].co = kb.data[int(i)].co + d
    T, B_ = pts(top), pts(bot); h = g.h; z0 = T[:, 2].min(); w = T[T[:, 2] < z0 + .03 * h]; c = (w[:, :2].min(0) + w[:, :2].max(0)) / 2
    if over: ix = B_[:, 2] > z0 - .012 * h; k = np.clip((B_[:, 2] - z0 + .012 * h) / (.03 * h), 0, 1); B_[:, :2] = c + (B_[:, :2] - c) * (1 - .20 * k)[:, None]; put_(bot, B_, ix); dz, gr = .024, .05
    else:          # worn loose over the waistband: longer, and always a finger outside the trousers
        z1 = .665 * h; r_ = np.hypot(*(T[:, :2] - c).T); ix = (T[:, 2] < z1) & (r_ < .24); T[ix, 2] = z1 - (z1 - T[ix, 2]) * (z1 - z0 + .050 * h) / (z1 - z0); bp, bz = B_[:, :2] - c, B_[:, 2]; ba, br = np.arctan2(bp[:, 1], bp[:, 0]), np.hypot(*bp.T)
        for i in np.nonzero(ix)[0]:
            p = T[i, :2] - c; an = math.atan2(p[1], p[0]); near = (np.abs(bz - T[i, 2]) < .022 * h) & (np.abs((ba - an + np.pi) % (2 * np.pi) - np.pi) < .22); R_ = br[near].max() + .011 if near.any() else 0; r0 = np.hypot(*p)
            if R_ > r0: T[i, :2] = c + p / r0 * R_
        put_(top, T, ix); k = np.clip((bz - (z0 - .035 * h)) / (.03 * h), 0, 1); B_[:, :2] = c + (B_[:, :2] - c) * (1 - .10 * k)[:, None]; put_(bot, B_, k > 0); return
    ix = (T[:, 2] < z0 + .06 * h) & (np.hypot(*(T[:, :2] - c).T) < .26); q = np.clip((z0 + .06 * h - T[:, 2]) / (.06 * h), 0, 1); T[:, 2] -= dz * h * q * ix; T[:, :2] = c + (T[:, :2] - c) * (1 + gr * q * ix)[:, None]; put_(top, T, ix)
def knit(g, part, kind, folds=.010, seed=0, lv=3):
    """knitted cotton with stitches, seams and real folds in the mesh (from pen/kid.py, dandruff/cloth.py)"""
    import importlib.util as iu; q = iu.spec_from_file_location('cloth_', R1 + '/dandruff/cloth.py'); cl = iu.module_from_spec(q); q.loader.exec_module(cl); cl.KIND = {part: kind}
    for o in g.rig.children_recursive: o.name = o.name.replace('basic_tucked', 'knit')
    cl.fabric(g.rig, thread=1.7)
    for o in g.rig.children_recursive:
        if o.type != 'MESH' or part not in o.name: continue
        zz = np.array([(o.matrix_world @ v.co).z for v in o.data.vertices]); zz = (zz - zz.min()) / (zz.max() - zz.min()); vg = o.vertex_groups.new(name='folds')
        for i, z_ in enumerate(zz): vg.add([i], float(np.clip((.97 - z_) / .12, 0, 1) * np.clip((z_ - (.48 if '+' in kind else -1)) / .06, 0, 1)), 'REPLACE')
        if not any(m.type == 'SUBSURF' for m in o.modifiers): o.modifiers.new('sb', 'SUBSURF')
        for m in o.modifiers:
            if m.type == 'SUBSURF': m.levels = m.render_levels = lv
        for nm, st, ns, sc, rot_ in (('f1', folds, .16, (1.0, 1.0, .30), (.0, .95, .2)), ('f2', folds * .8, .13, (1.0, 1.0, .26), (.1, -1.0, 1.1)), ('f3', folds * .22, .040, (1, 1, .4), (.4, .8, .5))):
            t = D.textures.new(nm, 'CLOUDS'); t.noise_scale = ns; t.noise_depth = 1; t.contrast = 1.7; e = link(D.objects.new(nm, None)); e.parent = g.rig; e.scale = sc; e.rotation_euler = rot_; e.location = (seed * .7, 0, 0); m = o.modifiers.new(nm, 'DISPLACE'); m.texture = t; m.texture_coords = 'OBJECT'; m.texture_coords_object = e; m.strength = st; m.mid_level = .5; m.vertex_group = 'folds'
def you(s, loc, yaw=0, hands=False, **k):
    g = Guy('dman', loc, yaw, **k); g.recolor('casualsuit', .56, top=(.030, .115, .20), k=.92, cre=.26); knit(g, 'casualsuit', 'tee+jeans', .0075); skin(g)
    if hands: g.realskin()
    return g
def skin(g, k=1.0):
    """faces near the camera: open pores, fine lines, uneven red, a shadow of beard"""
    for o in g.rig.children_recursive:
        if o.type != 'MESH' or '.body' not in o.name: continue
        me = o.data; dg = bpy.context.evaluated_depsgraph_get(); hd = g.mw @ g.pb['head'].matrix; hc, ht = np.array(g.mw @ g.pb['head'].head), np.array(g.mw @ g.pb['head'].tail); P = np.array([tuple(q.co) for q in me.vertices]); kb = me.shape_keys.key_blocks[0].data if me.shape_keys else me.vertices; print('body', len(P), [m.name for m in me.materials])
        for m in {q.material for q in o.material_slots if q.material and not q.material.get('sk')}:
            if m.name.startswith('hand_'): continue
            m['sk'] = 1; b = next((q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'), None)
            if b is None: continue
            n = NT(m); v = n('ShaderNodeTexCoord').outputs['Object']; vo = n('ShaderNodeTexVoronoi', i={'Scale': 620.0}); n.link(v, vo.inputs['Vector']); po = n.ramp(vo.outputs['Distance'], .05, .42); fi = n.noise(v, 260, 4, .65); h = n.m('ADD', n.m('MULTIPLY', po, .7), n.m('MULTIPLY', fi, .8)); q = n('ShaderNodeBump', i={'Strength': .42 * k, 'Distance': .0007}); n.link(h, q.inputs['Height'])
            if b.inputs['Normal'].links: n.link(b.inputs['Normal'].links[0].from_socket, q.inputs['Normal'])
            n.link(q.outputs[0], b.inputs['Normal']); src = b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].links else None
            if src: bl = n.ramp(n.noise(v, 34, 4, .65, .5), .38, .66); c = n.mix(n.m('MULTIPLY', bl, .34), src, n.mix(1.0, src, (1.06, .74, .68), blend='MULTIPLY')); c = n.mix(n.m('MULTIPLY', n.m('SUBTRACT', 1.0, po), .22), c, n.mix(1.0, c, (.62, .50, .46), blend='MULTIPLY')); n.link(c, b.inputs['Base Color'])
def blink(g, f, ts):
    for t in ts: g.face([(t - .05, f), (t, BLINK(f)), (t + .09, f)])
def relax(g, sd, t=0, sw=.0):
    """an arm that just hangs"""
    k = 1 if sd == 'l' else -1; w = g.w; g.arm(sd, [(t, w((.255 * k, -.03 + sw, .455 * g.h)), DN + g.d((0, -.18, 0)), g.d((-k, 0, 0)), w((.55 * k, .35, .62 * g.h)))]); g.fingers(sd, dict(thumb=16, index=20, middle=26, ring=30, pinky=32))
def put(O, p, R=None):
    m = Matrix.Translation(Vector(p)) @ (R or Matrix()).to_4x4()
    for o in O:
        if 'b0' not in o: o['b0'] = [x for r in o.matrix_basis for x in r]
        b = o['b0']; o.matrix_world = m @ Matrix([b[i * 4:i * 4 + 4] for i in range(4)])
def palm(g, sd, k=.0):
    """middle of the closed fist"""
    q = g.rig.evaluated_get(bpy.context.evaluated_depsgraph_get()); mw = q.matrix_world; a, b = (mw @ q.pose.bones[n + sd].head for n in ('middle_01_', 'middle_02_')); return V(*(a * .45 + b * .55))
class Walk:
    """motion-captured walk carrying the bag; forward = -y of the root"""
    def __init__(s, g, d, side='r', f0=12, bag=True):
        [q.constraints.remove(c) for q in g.pb for c in list(q.constraints)]; walkmo(g, d, f0); s.g = g; s.root = link(D.objects.new('walk', None)); g.rig.parent = s.root; s.sd = side; s.bag = None
        if bag:
            a = Arm(g.rig, side, 'c'); a.t.parent = a.p.parent = s.root; g.arms[side] = a; k = 1 if side == 'l' else -1
            for i in range(0, int(d * 30) + 12, 6): t = i / 30; a.key(1 + i, Vector((.285 * k, -.04 + .055 * math.sin(t * 5.6), .815 + .012 * math.sin(t * 11))), (0, -.14, -1), (-k, 0, 0), Vector((.55 * k, .45, 1.1)))
            g.fingers(side, dict(thumb=38, index=66, middle=70, ring=72, pinky=74)); s.bag = paperbag(); o2 = 'l' if side == 'r' else 'r'; b = Arm(g.rig, o2, 'c'); b.t.parent = b.p.parent = s.root; g.arms[o2] = b; h = g.h / 1.75
            for i in range(0, int(d * 30) + 12, 4): t = i / 30; q = math.sin(t * 5.6 + .4); b.key(1 + i, Vector((-.262 * k * h, (-.05 - .17 * q) * h, (.80 + .030 * q * q) * h)), (0, -.10 - .45 * q, -1), (k, 0, 0), Vector((-.52 * k, .50, 1.05 * h)))
            g.fingers(o2, dict(thumb=16, index=22, middle=28, ring=32, pinky=34))
    def go(s, t, p, yaw=0):
        s.root.location = p; s.root.rotation_euler = (0, 0, math.radians(yaw)); bpy.context.view_layer.update()
        if s.bag: h = palm(s.g, s.sd); put(s.bag, h + V(0, 0, -.004), Euler((.07 * math.sin(5.6 * t + .8), .035 * math.sin(2.8 * t), math.radians(yaw + 38))).to_matrix())
@shot
class s01(Shop):
    """the alarm goes off in the very first moment, right at his face; then we see the whole shop looking"""
    def build(s):
        s.shop(); g = s.g = you(s, (.02, .42, 0), 0, hands=True); w = g.w; s.t0 = t0 = .20; N0 = {'spine_01': (3, 0, 0), 'spine_03': (0, 0, 4), 'neck_01': (0, 0, 0), 'head': (2, 0, -4)}; J = {'spine_01': (-6, 0, 0), 'spine_02': (-6, 0, 0), 'spine_03': (-4, 0, 10), 'neck_01': (4, 0, 14), 'head': (0, 0, 26), 'clavicle_l': (0, -13, 0), 'clavicle_r': (0, 13, 0)}; L = {'spine_01': (0, 0, 0), 'spine_02': (0, 0, 0), 'spine_03': (2, 0, -4), 'neck_01': (10, 0, -6), 'head': (16, 0, -14), 'clavicle_l': (0, -4, 0), 'clavicle_r': (0, 4, 0)}; K = {'spine_03': (0, 0, -8), 'neck_01': (0, 0, -12), 'head': (0, 5, -28), 'clavicle_l': (0, -8, 0), 'clavicle_r': (0, 8, 0)}
        g.pose([(0, N0, (0, .13, -.02)), (t0, N0, (0, .01, -.012)), (t0 + .15, J, (0, .07, -.06)), (t0 + .62, {**J, 'head': (-2, 4, 30)}, (.01, .08, -.03)), (t0 + 1.0, L, (.02, .07, -.02)), (t0 + 1.35, L, (.02, .07, -.02)), (t0 + 1.75, K, (.0, .06, -.015)), (2.6, K, (.0, .06, -.015))]); g.step('l', [(0, 0, .02, 0), (t0, 0, .02, 0), (t0 + .13, .02, .11, .06), (t0 + .27, .04, .16, 0)]); g.step('r', [(0, 0, .26, .05), (t0 * .8, 0, .02, .02), (t0 + .02, 0, -.04, 0)])
        e = lambda k: w((.62 * k, .30, 1.05)); f = g.d((0, -1, 0)); lf = g.d((1, 0, 0)); g.arm('r', [(0, w((-.29, .02, .83)), DN + f * .15, lf, e(-1)), (t0, w((-.29, -.06, .83)), DN + f * .15, lf, e(-1)), (t0 + .18, w((-.37, -.14, .96)), DN + f * .3, lf, e(-1)), (t0 + .6, w((-.34, -.10, .87)), DN + f * .2, lf, e(-1)), (t0 + 1.05, w((-.30, -.26, 1.02)), DN * .6 + f * .6, lf, e(-1)), (t0 + 1.4, w((-.30, -.26, 1.01)), DN * .6 + f * .6, lf, e(-1)), (2.4, w((-.32, -.12, .88)), DN + f * .2, lf, e(-1))]); g.fingers('r', dict(thumb=38, index=66, middle=70, ring=72, pinky=74))
        g.arm('l', [(0, w((.27, -.10, .85)), DN + f * .3, -lf, e(1)), (t0, w((.27, -.02, .84)), DN + f * .2, -lf, e(1)), (t0 + .17, w((.36, -.28, 1.20)), UP * .7 + f + lf * .2, f, e(1)), (t0 + .6, w((.33, -.28, 1.13)), UP * .7 + f * .8, f, e(1)), (t0 + 1.1, w((.29, -.14, .90)), DN * .7 + f * .5, -lf, e(1)), (2.4, w((.28, -.06, .85)), DN + f * .2, -lf, e(1))]); O_ = dict(thumb=8, index=6, middle=9, ring=12, pinky=10); C_ = dict(thumb=16, index=20, middle=26, ring=30, pinky=32); g.fingers('l', C_, 0); g.fingers('l', C_, t0); g.fingers('l', O_, t0 + .17, 9); g.fingers('l', O_, t0 + .6, 7); g.fingers('l', C_, t0 + 1.1)
        A = FACE(hface.SURPRISE, dict(eyeLookOutLeft=.5, eyeLookInRight=.5)); g.face([(0, CALM), (t0 + .02, CALM), (t0 + .13, A), (t0 + .60, A), (t0 + .72, BLINK(A)), (t0 + .84, FACE(CRINGE, dict(eyeLookDownLeft=.6, eyeLookDownRight=.6))), (t0 + 1.35, FACE(CRINGE, dict(eyeLookDownLeft=.5, eyeLookDownRight=.5))), (t0 + 1.55, BLINK(CRINGE)), (t0 + 1.7, FACE(CRINGE, dict(eyeLookInLeft=.6, eyeLookOutRight=.6))), (2.6, FACE(CRINGE, dict(eyeLookInLeft=.6, eyeLookOutRight=.6)))]); s.b = paperbag(); area((-1.5, -1.7, 2.4), (0, .4, 1.4), .6, 70, WARM); s.c2 = extras(s)
    def frame(s, t, d):
        s.set(t); s.alarm(t, s.t0); u = max(0, t - s.t0); sw = .32 * math.exp(-2.2 * u) * math.sin(8 * u) if u else .03; put(s.b, palm(s.g, 'r') + V(0, 0, -.004), Euler((sw, .5 * sw, math.radians(34))).to_matrix()); kcam([(0, V(-.52, -.30, 1.53), V(.205, .40, 1.575), 31), (.16, V(-.52, -.31, 1.53), V(.18, .40, 1.575), 31), (.36, V(-.53, -.35, 1.53), V(.09, .40, 1.57), 31), (.62, V(-.52, -.40, 1.53), V(.12, .40, 1.565), 31), (1.75, V(-.42, -2.75, 1.30), V(.04, .5, 1.10), 31), (d, V(-.36, -2.95, 1.28), V(.03, .5, 1.08), 31)], t, focus=V(0, .32, 1.55), fstop=5.6, shake=.012)
def extras(s, far=True):
    """other shoppers deeper in the shop, busy with their own things"""
    R = []; a = Guy('dred', (-1.45, 4.0, 0), 70, seed=3); w = a.w; h = a.h
    a.pose([(0, {'head': (10, 0, 6), 'spine_03': (4, 0, 0)}), (1.5, {'head': (14, 0, -4), 'spine_03': (6, 0, -4)}), (3.2, {'head': (8, 0, 8), 'spine_03': (3, 0, 3)})]); a.arm('l', [(0, w((.20, -.36, .66 * h)), a.d((-.3, -1, .1)), a.d((0, .1, -1)), w((.6, .1, .6 * h))), (1.6, w((.10, -.42, .70 * h)), a.d((-.3, -1, .1)), a.d((0, .1, -1)), w((.6, .1, .6 * h))), (3.2, w((.22, -.38, .67 * h)), a.d((-.3, -1, .1)), a.d((0, .1, -1)), w((.6, .1, .6 * h)))]); a.grip('l', 30); relax(a, 'r'); R.append(a); return R
@shot
class s02(Shop):
    """the lamp fills the corner of the frame and keeps going; he looks round: me? and wants to disappear"""
    def build(s):
        s.shop(); g = s.g = you(s, (.12, .34, 0), 16, hands=True); w = g.w; f = g.d((0, -1, 0)); lf = g.d((1, 0, 0)); e = lambda k: w((.62 * k, .30, 1.05)); B = {'clavicle_l': (0, -9, 0), 'clavicle_r': (0, 9, 0), 'spine_01': (2, 0, 0)}
        g.pose([(0, {**B, 'spine_03': (0, 0, -6), 'neck_01': (0, 0, -14), 'head': (2, 4, -26)}), (.22, {**B, 'spine_03': (0, 0, -6), 'neck_01': (0, 0, -14), 'head': (2, 4, -26)}), (.52, {**B, 'spine_03': (0, 0, 4), 'neck_01': (0, 0, 10), 'head': (4, -4, 16)}, (.02, 0, -.01)), (.80, {**B, 'spine_03': (0, 0, 4), 'neck_01': (0, 0, 10), 'head': (4, -4, 16)}, (.02, 0, -.01)), (1.05, {**B, 'clavicle_l': (0, -15, 0), 'clavicle_r': (0, 15, 0), 'neck_01': (8, 0, 0), 'head': (10, 5, 2)}, (.0, .02, -.02)), (1.5, {**B, 'clavicle_l': (0, -15, 0), 'clavicle_r': (0, 15, 0), 'neck_01': (8, 0, 0), 'head': (12, 6, 2)}, (.0, .02, -.02))])
        g.arm('r', [(tm, w((-.31, -.10 + .01 * math.sin(4 * tm), .87)), DN + f * .2, lf, e(-1)) for tm in (0, .5, 1, 1.5)]); g.fingers('r', dict(thumb=38, index=66, middle=70, ring=72, pinky=74)); h = w((.055, -.185, 1.335)); g.arm('l', [(0, w((.28, -.14, .92)), DN + f * .4, -lf, w((.55, .05, .95))), (.12, w((.28, -.14, .92)), DN + f * .4, -lf, w((.55, .05, .95))), (.48, h, -lf + UP * .35, -f, w((.60, -.05, 1.00))), (.68, h + f * .025, -lf + UP * .35, -f, w((.60, -.05, 1.00))), (.84, h, -lf + UP * .35, -f, w((.60, -.05, 1.00))), (1.5, h, -lf + UP * .35, -f, w((.60, -.05, 1.00)))]); g.fingers('l', dict(thumb=14, index=14, middle=18, ring=22, pinky=24), 0, 3)
        a = lambda **k: FACE(CRINGE, k); g.face([(0, a(eyeLookInLeft=.6, eyeLookOutRight=.6)), (.26, a(eyeLookInLeft=.6, eyeLookOutRight=.6)), (.36, BLINK(CRINGE)), (.46, a(eyeLookOutLeft=.6, eyeLookInRight=.6, jawOpen=.12)), (.80, a(eyeLookOutLeft=.6, eyeLookInRight=.6, jawOpen=.16)), (1.0, {**a(mouthSmileLeft=.35, mouthSmileRight=.2), 'eyeBlinkLeft': .5, 'eyeBlinkRight': .5}), (1.5, {**a(mouthSmileLeft=.4, mouthSmileRight=.2), 'eyeBlinkLeft': .35, 'eyeBlinkRight': .35})]); s.b = paperbag(); area((-.6, -1.9, 2.3), (.1, .3, 1.4), .6, 60, WARM); s.c2 = extras(s)
    def frame(s, t, d):
        s.set(t); s.alarm(t + 5.8 / 3.4, 0); put(s.b, palm(s.g, 'r') + V(0, 0, -.004), Euler((.05 * math.sin(5 * t), 0, math.radians(50))).to_matrix()); kcam([(0, V(.42, -1.22, 1.40), V(.47, .45, 1.46), 28), (d, V(.37, -1.08, 1.43), V(.44, .45, 1.48), 28)], t, focus=V(.1, .2, 1.5), fstop=5.6, shake=.008)
def holdup(g, kind, col, t=0):
    """a shirt on its hanger held up in front to look at it; it stays with the right hand"""
    O = hang((0, 0, .105), 0, kind, col); return O
@shot
class s03(Shop):
    """every head in the shop turns to him"""
    def build(s):
        s.shop(); area((.2, .2, 2.7), (-.2, 3.4, 1.4), .9, 70, WARM); area((-1.2, 5.0, 2.95), (0, 3.4, 1.4), .8, 60, COLD); s.P = []
        a = Guy('dafm', (-.20, 3.55, 0), -40, seed=2); w, h = a.w, a.h; T0 = .10
        A0 = {'pelvis': (0, 0, -14), 'spine_01': (3, 0, -8), 'spine_02': (3, 0, -8), 'spine_03': (4, 0, -10), 'neck_01': (4, 0, -6), 'head': (14, 0, -8)}; a.pose([(0, A0), (T0, A0), (T0 + .20, {**A0, 'neck_01': (0, 0, 6), 'head': (2, 0, 22)}), (T0 + .48, {'pelvis': (0, 0, 16), 'spine_01': (0, 0, 8), 'spine_02': (-2, 0, 8), 'spine_03': (-3, 0, 8), 'neck_01': (0, 0, 2), 'head': (2, 0, 4)}, (.02, -.03, -.012)), (.82, {'pelvis': (0, 0, 18), 'spine_01': (2, 0, 9), 'spine_02': (2, 0, 8), 'spine_03': (3, 0, 7), 'neck_01': (4, 0, 0), 'head': (6, -9, 2)}, (.03, -.05, -.014)), (1.8, {'pelvis': (0, 0, 18), 'spine_01': (3, 0, 9), 'spine_02': (3, 0, 8), 'spine_03': (4, 0, 7), 'neck_01': (6, 0, 0), 'head': (8, -12, 0)}, (.03, -.06, -.014))]); a.step('r', [(0, 0, 0, 0), (T0 + .16, 0, 0, 0), (T0 + .32, .02, -.12, .06), (T0 + .46, .04, -.20, 0)]); a.arm('r', [(0, w((-.12, -.44, .74 * h)), a.d((.1, -1, .35)), a.d((1, 0, 0)), w((-.6, .1, .55 * h))), (T0, w((-.12, -.44, .74 * h)), a.d((.1, -1, .35)), a.d((1, 0, 0)), w((-.6, .1, .55 * h))), (.7, w((-.06, -.40, .68 * h)), a.d((.1, -1, .35)), a.d((1, 0, 0)), w((-.6, .1, .55 * h))), (1.8, w((-.05, -.40, .665 * h)), a.d((.1, -1, .35)), a.d((1, 0, 0)), w((-.6, .1, .55 * h)))]); a.grip('r', 66); relax(a, 'l'); a.face([(0, CALM), (T0 + .1, CALM), (T0 + .4, FACE(dict(browInnerUp=.7, browOuterUpLeft=.6, browOuterUpRight=.6, eyeWideLeft=.4, eyeWideRight=.4)))]); s.sh = hang((0, 0, .02), 0, 'long0', PAL[4])
        b = Guy('dred', (.50, 3.10, 0), 84, seed=3); w, h = b.w, b.h
        b.pose([(0, {'head': (16, 0, 0), 'spine_03': (8, 0, 0)}), (T0 + .10, {'head': (16, 0, 0), 'spine_03': (8, 0, 0)}), (T0 + .46, {'pelvis': (0, 0, -12), 'spine_01': (0, 0, -10), 'spine_02': (0, 0, -11), 'spine_03': (0, 0, -13), 'neck_01': (0, 0, -14), 'head': (2, 0, -18)}, (0, -.03, -.01)), (1.8, {'pelvis': (0, 0, -14), 'spine_01': (0, 0, -11), 'spine_02': (0, 0, -12), 'spine_03': (2, 0, -14), 'neck_01': (4, 0, -14), 'head': (4, 8, -18)}, (0, -.05, -.012))]); [b.arm(sd, [(0, w((k * .14, -.36, .66 * h)), b.d((-.25 * k, -1, .1)), b.d((-.2 * k, 0, -1)), w((k * .6, .1, .55 * h))), (.5, w((k * .17, -.30, .64 * h)), b.d((-.25 * k, -1, .1)), b.d((-.2 * k, 0, -1)), w((k * .6, .1, .55 * h)))]) for sd, k in (('l', 1), ('r', -1))]; [b.fingers(sd, dict(thumb=6, index=10, middle=12, ring=14, pinky=16)) for sd in 'lr']; b.face([(0, CALM), (T0 + .2, CALM), (T0 + .5, FACE(hface.SURPRISE, dict(jawOpen=.18)))]); s.fd = folded((0, 0, 0), 0, PAL[6], False, 2)
        c = Guy('dafw', (.98, 7.22, 0), 4, seed=4); w, h = c.w, c.h; c.pose([(0, {'head': (18, 0, 0), 'spine_03': (6, 0, 0)}), (T0 + .2, {'head': (18, 0, 0), 'spine_03': (6, 0, 0)}), (T0 + .55, {'spine_03': (0, 0, -4), 'head': (-4, 0, -4)}), (1.8, {'spine_01': (4, 0, 0), 'spine_03': (4, 0, -4), 'head': (-4, 4, -4)})]); [c.arm(sd, [(0, w((k * .22, -.30, 1.09)), c.d((-.2 * k, -1, -.05)), DN, w((k * .6, .2, .8)))]) for sd, k in (('l', 1), ('r', -1))]; [c.grip(sd, 20) for sd in 'lr']; c.face([(0, CALM), (.5, FACE(dict(browInnerUp=.8, eyeWideLeft=.4, eyeWideRight=.4)))]); s.P = [a, b, c]; s.red = [area((sx * .9, .75, 1.7), (0, 3.6, 1.3), .25, 0, (1.0, .06, .02)) for sx in (-1, 1)]
    def frame(s, t, d):
        s.set(t); q = s.alarm(t + 1.0, 0); [setattr(o.data, 'energy', 75 * q) for o in s.red]; a, b, c = s.P; put(s.sh, palm(a, 'r'), Euler((0, .05 * math.sin(4 * t), math.radians(-58 + 40 * ease((t - .2) / .4)))).to_matrix()); p = (palm(b, 'l') + palm(b, 'r')) / 2; dg = b.rig.evaluated_get(bpy.context.evaluated_depsgraph_get()); s.fd.location = p + V(-.055, .02, .016); s.fd.rotation_euler = (0, 0, math.radians(84 - 26 * ease((t - .2) / .36))); kcam([(0, V(.06, .45, 1.60), V(.0, 3.4, 1.40), 36), (d, V(.06, .95, 1.62), V(.01, 3.4, 1.42), 36)], t, focus=V(-.2, 3.3, 1.5), fstop=5, shake=.010)
@shot
class s04(Shop):
    """the gate towers over him; he pulls out the receipt: but I paid!"""
    def build(s):
        s.shop(); mall(); g = s.g = you(s, (.22, -.25, 0), 196); w = g.w; f = g.d((0, -1, 0)); lf = g.d((1, 0, 0)); e = lambda k: w((.62 * k, .30, 1.05)); A = {'spine_03': (0, 0, 6), 'neck_01': (-4, 0, 6), 'head': (-8, 0, 10)}; B = {'spine_01': (4, 0, 0), 'spine_03': (4, 0, -4), 'neck_01': (-5, 0, 4), 'head': (-10, 8, 2)}
        g.pose([(0, A), (.55, B, (0, -.05, -.01)), (1.05, {**B, 'head': (-6, -6, 14)}, (0, -.03, 0)), (1.8, {**B, 'head': (-10, 6, 0)}, (0, -.05, -.01))]); g.arm('r', [(0, w((-.20, -.30, .98)), f + UP * .2, lf + DN * .3, e(-1)), (.45, w((-.25, -.44, 1.36)), f * .5 + UP, lf * .6 - f * .8, e(-1)), (.8, w((-.24, -.48, 1.40)), f * .6 + UP, lf * .6 - f * .8, e(-1)), (1.1, w((-.28, -.45, 1.36)), f * .5 + UP, lf * .6 - f * .8, e(-1)), (1.8, w((-.23, -.49, 1.41)), f * .6 + UP, lf * .6 - f * .8, e(-1))]); g.fingers('r', dict(thumb=(26, 26, 14), index=(46, 40, 20), middle=54, ring=62, pinky=66)); g.arm('l', [(0, w((.29, -.06, .84)), DN + f * .15, -lf, e(1)), (.6, w((.33, -.12, .89)), DN + f * .2, -lf, e(1)), (1.8, w((.31, -.08, .86)), DN + f * .15, -lf, e(1))]); g.fingers('l', dict(thumb=38, index=66, middle=70, ring=72, pinky=74)); Q = FACE(hface.SCARED, dict(jawOpen=.05)); O_ = FACE(hface.SCARED, dict(jawOpen=.42, mouthFunnel=.2)); g.face([(0, Q), (.2, O_), (.4, Q), (.6, O_), (.85, Q), (1.05, O_), (1.3, Q)]); s.b = paperbag(); s.rc = receipt(); area((1.3, 1.9, 2.75), (.2, -.25, 1.3), .8, 95, WARM); area((-1.6, -2.3, 2.9), (.2, -.2, 1.4), .9, 110, COLD)
    def frame(s, t, d):
        s.set(t); s.alarm(t + 1.3, 0); g = s.g; put(s.b, palm(g, 'l'), Euler((.05 * math.sin(5 * t), 0, math.radians(160))).to_matrix()); a, b = (V(*g.pt(n + '_03_r', True)) for n in ('thumb', 'index')); s.rc.location = (a + b) / 2; s.rc.rotation_euler = (math.radians(-12 + 7 * math.sin(7 * t)), 0, math.radians(196 + 8)); kcam([(0, V(-.36, 1.80, .62), V(-.10, .1, 1.28), 27), (d, V(-.28, 1.52, .74), V(-.05, .1, 1.32), 27)], t, focus=V(.2, -.15, 1.5), fstop=5.6, shake=.008)
def shopmats2():
    m, n = look.new('tagp'); v = n('ShaderNodeVectorMath', operation='MULTIPLY', i={0: n.attr('rest', True), 1: (100, 100, 100)}).outputs[0]; bx_ = n('ShaderNodeSeparateXYZ'); n.link(v, bx_.inputs[0]); band = n.ramp(n.m('ABSOLUTE', bx_.outputs[0]), .47, .44); pt = n('ShaderNodeNewGeometry').outputs['Pointiness']; gr = n.noise(v, 42, 2, .6); c = n.mix(n.ramp(n.noise(v, 1.9, 4, .6, .6), .32, .70), (.255, .240, .210), (.315, .298, .262)); s1 = None          # moulded plastic that has been on a thousand shirts: grain, straight scratches, rubbed rim, grey thumb marks
    for i, (r_, k) in enumerate(((.4, .58), (1.3, .60), (2.4, .57), (.95, .61))): mp = n('ShaderNodeMapping', i={'Rotation': (.2 * i, .1, r_), 'Scale': (26, .55, 26)}); n.link(v, mp.inputs[0]); q = n.m('MULTIPLY', n.ramp(n.noise(mp.outputs[0], 1.0, 0), k + .12, k + .17), n.ramp(n.noise(v, .9 + .4 * i, 1), .46, .56)); s1 = q if s1 is None else n.m('MAXIMUM', s1, q)
    c = n.mix(n.m('MULTIPLY', s1, .45), c, (.42, .42, .41)); c = n.mix(n.m('MULTIPLY', n.ramp(n.noise(v, 3.4, 5, .7, .8), .56, .72), .25), c, (.060, .056, .050)); c = n.mix(n.m('MULTIPLY', n.ramp(gr, .4, .7), .22), c, (.07, .07, .075)); b = n('ShaderNodeBsdfPrincipled', i={'Specular IOR Level': .38}); n.link(c, b.inputs['Base Color']); n.link(n.m('ADD', .40, n.m('MULTIPLY', gr, .25)), b.inputs['Roughness']); q = n('ShaderNodeBump', i={'Strength': .7, 'Distance': .0002}); n.link(n.m('SUBTRACT', gr, n.m('MULTIPLY', s1, 1.4)), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); out(n, b.outputs[0], False)
def tag_m(p, R=None, sc=.01):
    """the hard tag closed, in metres"""
    import tagmesh as TM; O = [poly('tg', *(lambda v, f: (v * sc, f))(*TM.shell(b, hollow=False)), 'tagp') for b in (True, False)]; O.append(poly('tg', *(lambda v, f: (v * sc, f))(*TM.stud()), 'tagp')); P_ = TM.outline(-.004); O.append(poly('tg', *tube(np.c_[P_, np.zeros(len(P_))] * sc, .00035, 6, False), 'foot')); [setattr(o, 'matrix_world', Matrix.Translation(Vector(p)) @ (R or Matrix()).to_4x4()) for o in O]; return O
def lump(w, d, col, seed=1, amp=.016, n=170, press=None, rub=.0):
    """a shirt stuffed in a bag seen from above: long soft folds, a collar roll, pressed in under the tag"""
    X, Y = np.meshgrid(np.linspace(-w / 2, w / 2, n), np.linspace(-d / 2, d / 2, int(n * d / w))); q = lambda a, b, s_: fb(a * s_ + seed, b * s_ + seed * 3.1); wx = X + .03 * q(X, Y, 9); wy = Y + .03 * q(Y, X, 9); r = lambda a: 1 - np.abs(np.sin(a)); Z = amp * (1.1 * r(wx * 26 + wy * 13 + seed) ** 1.6 + .8 * r(wy * 34 - wx * 11) ** 2 + .6 * q(X, Y, 14) + .10 * pn(X * 160, Y * 60)); e = np.minimum(w / 2 - np.abs(X), d / 2 - np.abs(Y)); Z -= .05 * np.exp(-e / .02)
    if press is not None: x0, y0, a, b, ang = press; c_, s_ = math.cos(ang), math.sin(ang); u, v = (X - x0) * c_ + (Y - y0) * s_, -(X - x0) * s_ + (Y - y0) * c_; g = np.exp(-((u / a) ** 2 + (v / b) ** 2) ** 1.3); h0 = float((Z * g).sum() / g.sum()); Z = Z * (1 - g) + g * (h0 - .003)
    else: h0 = 0
    P = np.stack([X, Y, Z], -1).reshape(-1, 3); o = poly('lump', P, grid(X.shape[1], X.shape[0]), 'clothf', rest=np.stack([X, Y, 0 * X], -1).reshape(-1, 3), tags=dict(hem=np.full(len(P), 1.0))); o.color = (*col, 1); return o, h0
@shot
class s05(Shop):
    """down into the open bag: on the folded shirt lies the tag"""
    def build(s):
        s.shop(); shopmats2(); z = s.z = .62; O = paperbag(w=.32, h=.36, d=.20, crush=.95, res=2); [setattr(o, 'location', V(0, 0, z + .135)) for o in O]; a = math.radians(24); s.sh, h0 = lump(.284, .160, PAL[2], 4, .017, press=(.012, -.004, .052, .027, a)); s.sh.location = (0, 0, z - .115); s.tg = tag_m((.012, -.004, z - .115 + h0 + .0092), Euler((math.radians(5), math.radians(-4), a)).to_matrix()); s.c = V(.012, -.004, z - .105 + h0); poly('floorb', [(-.6, -.6, z - .36), (.6, -.6, z - .36), (.6, .6, z - .36), (-.6, .6, z - .36)], np.array([[0, 1, 2, 3]]), 'floor', False); area((-.55, -.35, z + .75), (0, 0, z - .1), .22, 5.5, WARM); area((.5, .45, z + .55), (0, 0, z - .1), .30, 5, COLD); s.r = area((.75, -.2, z + .60), (0, 0, z - .08), .10, 0, (1.0, .05, .02)); s.f = Fingers = None
    def frame(s, t, d):
        s.set(t); q = s.alarm(t + 2.2, 0); s.r.data.energy = 1.6 * q; [setattr(g.li.data, 'energy', 26 * q) for g in s.G]; c = s.c; cam_ = [(0, V(-.10, -.46, s.z + .60), V(0, .0, s.z - .02), 34), (.95, V(-.02, -.13, s.z + .13), c, 40), (d, V(.012, -.085, s.z + .055), c, 44)]; kcam(cam_, t, focus=c + V(0, 0, .008) if t > .3 else V(0, 0, s.z - .02), fstop=11, shake=.0015); look.S.camera.data.clip_start = .005
def receipt(L=.20, w=.075):
    """till receipt: thermal paper that wants to roll up again, printed lines. origin = the pinched corner at the bottom"""
    if 'rcp' not in M:
        m, n = look.new('rcp'); v = n.attr('rest', True); x = n('ShaderNodeSeparateXYZ'); n.link(v, x.inputs[0]); u, z = x.outputs[0], x.outputs[2]; row = n.m('ABSOLUTE', n.m('SUBTRACT', n.m('FRACT', n.m('MULTIPLY', z, 105.0)), .5)); bl = n.ramp(n.noise(n('ShaderNodeVectorMath', operation='MULTIPLY', i={0: v, 1: (330, 1, 105)}).outputs[0], 1.0, 0), .44, .50); mk = n.m('MULTIPLY', n.ramp(row, .30, .22), bl); ed = n.m('MULTIPLY', n.ramp(n.m('ABSOLUTE', u), .031, .029), n.ramp(n.m('ABSOLUTE', n.m('SUBTRACT', z, L * .5)), L * .44, L * .42)); c = n.mix(n.m('MULTIPLY', n.m('MULTIPLY', mk, ed), .85), (.74, .72, .67), (.05, .05, .07)); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .6, 'Specular IOR Level': .3}); n.link(c, b.inputs['Base Color']); q = n('ShaderNodeBump', i={'Strength': .4, 'Distance': .001}); n.link(n.noise(v, 90, 3), q.inputs['Height']); n.link(q.outputs[0], b.inputs['Normal']); tl = n('ShaderNodeBsdfTranslucent'); n.link(c, tl.inputs[0]); mx = n('ShaderNodeMixShader', i={0: .25}); n.link(b.outputs[0], mx.inputs[1]); n.link(tl.outputs[0], mx.inputs[2]); out(n, mx.outputs[0], False)
    nx, nz = 9, 40; X, Z = np.meshgrid(np.linspace(-w / 2, w / 2, nx), np.linspace(0, L, nz)); a = np.clip((Z - .55 * L) / (.45 * L), 0, 1) * 1.9; r = .45 * L / 1.9; y = -np.where(Z > .55 * L, r * (1 - np.cos(a)), 0) - .004 * np.sin(Z * 30); z = np.where(Z > .55 * L, .55 * L + r * np.sin(a), Z); return poly('rcp', np.stack([X + .012, y, z - .02], -1).reshape(-1, 3), grid(nx, nz), 'rcp', rest=np.stack([X, 0 * X, Z], -1).reshape(-1, 3))
class Waves:
    """arcs of light that travel from the gate to the bag (or back)"""
    def __init__(s, n, col, e=3.0, r=.004):
        s.n, s.r, s.o, s.nm = n, r, [], []
        for i in range(n): nm = f'wv{id(s)}{i}'; m, q = look.new(nm); a = q('ShaderNodeBsdfTransparent'); em = q('ShaderNodeEmission', i={'Color': (*col, 1), 'Strength': e}); g = q('ShaderNodeValue'); g.name = 'k'; x = q('ShaderNodeMixShader'); q.link(g.outputs[0], x.inputs[0]); q.link(a.outputs[0], x.inputs[1]); q.link(em.outputs[0], x.inputs[2]); out(q, x.outputs[0], False); s.nm.append(nm)
    def set(s, src, d, L, w=.75, flat=False):
        [D.objects.remove(o) for o in s.o]; s.o = []; d = Vector(d).normalized(); sd = d.cross(UP).normalized(); up = sd if flat else sd.cross(d)
        for i, (R, k) in enumerate(L[:s.n]):
            if k <= .01 or R <= .01: continue
            a = np.linspace(-w, w, 40); P = np.array([Vector(src) + (d * math.cos(x) + up * math.sin(x)) * R for x in a]); M[s.nm[i]].node_tree.nodes['k'].outputs[0].default_value = min(1, k); o = poly('wv', *tube(P, s.r * (1 - np.abs(a / w) ** 4 * .9), 8, False), s.nm[i]); o.visible_shadow = False; s.o.append(o)
def hold_still(g, sd='r', x=.365):
    """stands and carries the bag"""
    k = 1 if sd == 'l' else -1; w = g.w; f = g.d((0, -1, 0)); g.arm(sd, [(t, w((x * k, -.06 + .01 * math.sin(2 * t), .84)), DN + f * .15, g.d((-k, 0, 0)), w((.62 * k, .30, 1.05))) for t in (0, 1, 2, 3)]); g.fingers(sd, dict(thumb=38, index=66, middle=70, ring=72, pinky=74))
@shot
class s09(Shop):
    """at the height of the bag: the gate sends a wave through the paper to the tag"""
    def build(s):
        s.shop(); shopmats2(); g = s.g = you(s, (-.05, .50, 0), 0); hold_still(g); relax(g, 'l'); g.pose([(0, {'head': (0, 0, -20)}), (1, {'spine_03': (0, 0, -4), 'head': (4, 0, -30)}), (2.4, {'spine_03': (0, 0, 2), 'head': (2, 0, -24)})]); s.b = paperbag(); s.w = Waves(7, (.35, .75, 1.0)); s.w2 = Waves(4, (1.0, .62, .22), 3, .0025); s.tg = tag_m((0, 0, 0)); area((-1.5, -1.5, 1.9), (-.3, .5, .6), .7, 42, WARM); area((1.5, 2.2, 2.6), (0, .4, .6), .8, 60, COLD); emit('tglow', (1.0, .60, .20), .9)
    def frame(s, t, d):
        s.set(t); s.alarm(0, 9); h = palm(s.g, 'r'); R = Euler((.03 * math.sin(3 * t), 0, math.radians(30))).to_matrix(); put(s.b, h + V(0, 0, -.004), R); p = h + V(0, 0, -.33); [setattr(o, 'hide_render', True) for o in s.tg]; src = V(-GX + .03, GY, .74); D_ = p - src; L = float(np.linalg.norm(D_)); s.w.set(src, D_, [(L * 1.02 * u, .9 * min(1, u * 8) * (1 - max(0, u - .8) * 4)) for u in (((t * 1.35 + i / 7) % 1.0) for i in range(7))], .62); kcam([(0, V(-.62, -1.60, .92), V(-.46, .5, .70), 34), (d, V(-.52, -1.34, .86), V(-.44, .5, .68), 35)], t, focus=V(-.35, .42, .7), fstop=5.6, shake=.006)
@shot
class s11(Shop):
    """the gate falls silent and leans in to listen"""
    def build(s):
        s.tq, s.tl = rel('s11', 'משתתק') + .05, rel('s11', 'ומקשיב') - .12; s.shop(); g = s.g = you(s, (.02, .50, 0), 0); hold_still(g); relax(g, 'l'); g.pose([(0, {'head': (4, 0, -24)}), (1.2, {'spine_01': (0, 0, -4), 'spine_03': (0, 4, -6), 'neck_01': (0, 0, -8), 'head': (10, 0, -34)}), (2.4, {'spine_01': (0, 0, -4), 'spine_03': (0, 6, -8), 'neck_01': (0, 0, -8), 'head': (12, 0, -36)})]); g.face([(0, CALM), (.6, FACE(dict(browInnerUp=.8, eyeWideLeft=.35, eyeWideRight=.35))), (1.6, FACE(dict(browDownLeft=.7, browInnerUp=.4, eyeSquintLeft=.4, eyeSquintRight=.2)))]); s.b = paperbag(); s.w = Waves(5, (.35, .75, 1.0)); s.pl = V(-GX, GY, 0); s.base = [(o, o.matrix_basis.copy()) for o in s.G[0].L]; area((-1.8, -1.6, 2.4), (-.4, .5, 1.1), .8, 80, WARM); area((1.5, 2.2, 2.75), (0, .4, 1.2), .8, 85, COLD)
    def frame(s, t, d):
        s.set(t); s.alarm(0, 9); a = math.radians(9.5) * (ease((t - s.tl) / .45) + .10 * math.sin(max(0, t - s.tl - .4) * 7) * math.exp(-3 * max(0, t - s.tl - .4))); T_ = Matrix.Translation(Vector(s.pl)); m = T_ @ Matrix.Rotation(a, 4, 'Y') @ T_.inverted(); [setattr(o, 'matrix_basis', m @ b) for o, b in s.base]; h = palm(s.g, 'r'); put(s.b, h + V(0, 0, -.004), Euler((0, 0, math.radians(30))).to_matrix()); f = 1 - ease((t - s.tq) / .30); s.w.set(V(-GX + .03, GY, .74), h + V(0, 0, -.33) - V(-GX + .03, GY, .74), [(.62 * u, .9 * f * min(1, u * 8) * (1 - max(0, u - .8) * 4)) for u in (((t * 1.35 + i / 5) % 1.0) for i in range(5))], .62); kcam([(0, V(-.75, -2.30, 1.10), V(-.42, .5, 1.02), 30), (d, V(-.62, -1.85, 1.16), V(-.40, .5, 1.08), 31)], t, focus=V(-.4, .45, 1.1), fstop=5.6, shake=.006)
@shot
class s13(Shop):
    """a woman who paid too walks out; the gate says nothing"""
    def build(s):
        s.shop(); s.w = Walk(Guy('dred', (0, 0, 0), 0, seed=3), 3.0, f0=30); s.w.g.face([(0, CALM)]); blink(s.w.g, CALM, (.7,)); g = s.g = you(s, (-.58, -.30, 0), 62); w = g.w; fw = g.d((0, -1, 0)); lf = g.d((1, 0, 0)); hold_still(g); st = {'pelvis': (0, 5, 6), 'spine_01': (3, -4, 0)}
        g.pose([(0, {**st, 'neck_01': (0, 0, 14), 'head': (0, 0, 26)}, (-.03, 0, -.015)), (.5, {**st, 'spine_03': (6, 0, 8), 'neck_01': (8, 0, 10), 'head': (-2, 6, 18)}, (-.02, -.03, -.018)), (.95, {**st, 'spine_03': (8, 0, 2), 'neck_01': (10, 0, 2), 'head': (0, -5, 4)}, (.02, -.04, -.018)), (2.2, {**st, 'spine_02': (0, 0, -6), 'spine_03': (4, 0, -12), 'neck_01': (4, 0, -14), 'head': (6, 8, -26)}, (.03, -.02, -.015))]); g.step('l', [(0, .05, -.12, 0)]); g.step('r', [(0, -.03, .06, 0)])
        g.arm('l', [(0, w((.29, -.10, .90)), DN + fw * .4, -lf, w((.6, .25, .95))), (.30, w((.29, -.10, .90)), DN + fw * .4, -lf, w((.6, .25, .95))), (.62, w((.27, -.42, 1.12)), fw + UP * .15, UP - lf * .4, w((.6, .05, .92))), (1.0, w((.33, -.40, 1.10)), fw + lf * .3 + UP * .1, UP - lf * .3, w((.6, .05, .92))), (1.6, w((.36, -.34, 1.06)), fw + lf * .7, UP, w((.6, .1, .92))), (2.2, w((.30, -.14, .90)), DN + fw * .5, -lf, w((.6, .25, .95)))]); g.fingers('l', dict(thumb=6, index=10, middle=15, ring=20, pinky=22), spread=8)
        g.face([(0, FACE(dict(browInnerUp=.8, browDownLeft=.4))), (.5, FACE(dict(browDownLeft=.8, browDownRight=.4, browOuterUpRight=.7, eyeWideRight=.3, jawOpen=.22))), (.95, FACE(dict(browDownLeft=.8, browOuterUpRight=.8, jawOpen=.05))), (1.3, FACE(dict(browInnerUp=.9, mouthFrownLeft=.7, mouthFrownRight=.7, mouthPressLeft=.4)))]); s.w.g.face([(0, CALM), (.4, FACE(dict(mouthSmileLeft=.6, mouthSmileRight=.35, browOuterUpLeft=.6, eyeLookInLeft=.6, eyeLookOutRight=.6))), (1.6, FACE(dict(mouthSmileLeft=.7, mouthSmileRight=.45, browOuterUpLeft=.7, eyeLookInLeft=.6, eyeLookOutRight=.6)))]); s.b = paperbag(); area((-1.7, -2.6, 2.6), (0, .3, 1.2), .8, 135, WARM); area((1.7, 2.4, 2.75), (0, .4, 1.3), .9, 95, COLD)
    def frame(s, t, d): s.set(t); y = 1.45 - 1.15 * t; s.w.go(t, (.44, y, 0)); s.alarm(0, 9); put(s.b, palm(s.g, 'r') + V(0, 0, -.004), Euler((0, 0, math.radians(75))).to_matrix()); kcam([(0, V(.22, -3.5, 1.25), V(-.08, .3, 1.02), 31), (d, V(.30, -3.3, 1.28), V(-.06, .1, 1.04), 31)], t, focus=V(.2, y, 1.2), fstop=6.3, shake=.010)
def till(s):
    """close to the counter, seen by the customer"""
    s.shop(); shopmats2(); scan('boxw', 'wood_table_worn', .5, 'rest', tint=(.9, .72, .52), bump=.8, dist=.002, haze=False); s.cz = 1.0225; area((1.0, 5.2, 2.5), (2.0, 6.5, 1.1), .4, 24, WARM); area((3.4, 7.3, 2.5), (2.0, 6.6, 1.2), .6, 30, COLD)
def tagbox(s, c, n=15):
    """a wooden box half full of tags that already came off"""
    w, d, h = .30, .20, .10; [bx(c + V(0, sy * d / 2, h / 2), (w, .012, h), 'boxw', .002, None, (sy, 2, 0)) for sy in (-1, 1)]; [bx(c + V(sx * w / 2, 0, h / 2), (.012, d + .012, h), 'boxw', .002, None, (sx, 5, 0)) for sx in (-1, 1)]; bx(c + V(0, 0, .006), (w, d, .012), 'boxw'); g = np.random.default_rng(5)
    for i in range(n): tag_m(c + V(g.uniform(-.105, .105), g.uniform(-.065, .065), .022 + .0032 * i), Euler((g.normal() * .28, g.normal() * .28, g.uniform(0, 3.1))).to_matrix())
@shot
class s14(Shop):
    """at the till the tag is already off: it drops into the box with the others"""
    def build(s):
        till(s); s.t0 = rel('s14', 'מורידים') + .12; Z = s.t0 - .36; s.c = V(1.86, 6.47, s.cz); tagbox(s, s.c); c = s.a = Guy('dafw', (1.95, 7.24, 0), 6, seed=4); w = c.w; c.pose([(0, {'spine_01': (8, 0, 0), 'spine_02': (8, 0, 0), 'head': (18, 0, 6)}), (Z + .7, {'spine_01': (9, 0, 0), 'spine_02': (9, 0, 0), 'head': (20, 0, 8)}), (Z + 1.3, {'spine_01': (4, 0, 0), 'spine_02': (4, 0, 0), 'head': (0, 0, 0)}), (Z + 2.2, {'spine_01': (4, 0, 0), 'head': (-2, 5, 0)})]); c.face([(0, CALM), (Z + 1.2, FACE(hface.SMILE))])
        p = Vector(s.c + V(.02, .06, .30)); f = Vector((-.10, -.80, -.55)); n_ = Vector((0, -.4, -1)); e = w((-.62, .1, 1.0)); c.fingers('r', dict(thumb=(20, 24, 16), index=(38, 34, 18), middle=(44, 40, 22), ring=52, pinky=56)); c.fingers('r', dict(thumb=(20, 24, 16), index=(38, 34, 18), middle=(44, 40, 22), ring=52, pinky=56), Z + .28); c.fingers('r', dict(thumb=(2, 6, 4), index=(10, 14, 8), middle=(14, 18, 10), ring=24, pinky=28), Z + .42); c.arm('r', [(Z + .28, p + Vector((0, .12, .02)), f, n_, e)]); p = p + (p - Vector(np.mean([np.array(v_) for v_ in c.tips('r', Z + .28)], 0))); q0 = p + Vector((.06, .16, .14)); c.arm('r', [(0, q0, f, n_, e), (Z + .28, p + Vector((0, .12, .02)), f, n_, e), (Z + .75, p + Vector((0, .13, .04)), f, n_, e), (Z + 1.3, p + Vector((.08, .22, .02)), f, n_, e)]); k = w((.20, -.42, 1.10)); c.arm('l', [(0, k, c.d((-.2, -1, -.1)), DN, w((.62, .2, .9))), (Z + .8, k, c.d((-.2, -1, -.1)), DN, w((.62, .2, .9))), (Z + 1.5, k + Vector((-.05, -.16, .01)), c.d((-.2, -1, -.1)), DN, w((.62, .2, .9)))]); c.grip('l', 18); s.t_ = tag_m((0, 0, 0)); s.f = folded((0, 0, 0), 4, PAL[2], False, 1); s.f2 = folded((0, 0, 0), 2, PAL[7], False, 2)
    def frame(s, t, d):
        s.set(t); c = s.a; tp = np.mean([c.pt(n + '_03_r', True) for n in ('thumb', 'index')], 0); t0 = s.t0; u = t - t0; z1 = s.c[2] + .105
        if u < 0: p, R = tp, Euler((.2, .1, .5))
        else: s.p0 = getattr(s, 'p0', tp); zz = s.p0[2] - 4.9 * u * u; hit = math.sqrt(max(1e-4, (s.p0[2] - z1) / 4.9)); v = max(0, u - hit); p = V(s.p0[0], s.p0[1] - .02 * min(1, u * 3), max(zz, z1 + max(0, .75 * v - 4.9 * v * v))); k = min(1, u / (hit + .16)); R = Euler((.2 + 5.9 * k, .1 * (1 - k), .5 + 1.1 * k))
        put(s.t_, p, R.to_matrix()); x = ease((t - t0 - .5) / .6); s.f.location = (2.24, 6.60 - .16 * x, s.cz + .016); s.f2.location = (2.24, 6.60 - .16 * x, s.cz + .044); kcam([(0, V(1.70, 5.72, 1.58), V(1.95, 6.60, 1.16), 38), (d, V(1.84, 5.62, 1.56), V(2.00, 6.66, 1.20), 36)], t, focus=s.c + V(0, 0, .12), fstop=5.6, shake=.005)
@shot
class s16(Shop):
    """at home: the shirt slides onto the rail of the wardrobe, silent"""
    def build(s):
        GM.clear(); HG.clear(); FD.clear(); mats(); w = D.worlds.new('w'); look.S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = .22; q = lambda a, m: poly('pl', a, np.array([[0, 1, 2, 3]]), m, False); q([(-4, -4, 0), (4, -4, 0), (4, 2, 0), (-4, 2, 0)], 'floor'); q([(-4, .66, 0), (4, .66, 0), (4, .66, 3), (-4, .66, 3)], 'wallp')
        for x in (-.78, .78): bx((x, .30, 1.05), (.035, .62, 2.1), 'oakw', .004, None, (x, 0, 0))
        for z in (.10, .34, 2.08): bx((0, .30, z), (1.55, .60, .032), 'oakw', .004, None, (z, 1, 0))
        bx((0, .60, 1.05), (1.55, .02, 2.1), 'oakw', .002, None, (4, 4, 0)); poly('rl', *tube([(-.77, .28, 1.86), (.77, .28, 1.86)], .013, 14), 'chrome'); s.dr = [bx((0, 0, 0), (.76, .025, 2.04), 'oakw', .004, None, (7, 2, 0)), cyl((0, 0, 0), .012, .05, 'chrome', 16)]
        for i, (x, k, c) in enumerate(((-.62, 'long0', 5), (-.52, 'tee1', 1), (-.41, 'loose0', 10), (-.29, 'tee0', 0), (.40, 'loose0', 3), (.50, 'tee1', 4), (.61, 'loose1', 8))): hang((x, .28, 1.872), 90 - 34 + (i * 37 % 17) - 8, k, PAL[c])
        s.sh = hang((0, 0, 0), 0, 'tee0', PAL[2]); [setattr(o, 'location', V(0, 0, -.105)) for o in s.sh]; [stack((-.5 + i * .33, .28, .356), 3 + i % 3, 0, 80 + i) for i in range(4)]; bx((-.35, .28, .17), (.30, .28, .10), 'kraft', .004); bx((-.02, .27, .165), (.26, .30, .09), 'slat', .004); area((-1.6, -2.0, 2.3), (0, .3, 1.3), .9, 85, WARM); area((1.7, -1.4, 2.2), (0, .3, 1.2), .9, 42, COLD); o = wide((0, .10, 2.05), 1.4, .10, 9, WARM); bx((1.55, .40, .32), (.50, .42, .64), 'oakw', .006, None, (9, 0, 0)); emit('lampw', (1.0, .72, .40), 3.0); v, f = tube([(1.55, .40, .92), (1.55, .40, 1.14)], [.13, .09], 30, False); poly('sd', v, f, 'lampw'); poly('ls', *tube([(1.55, .40, .64), (1.55, .40, .94)], [.05, .012], 20), 'gplas'); look.point((1.55, .40, 1.04), .05, 22, (1.0, .70, .40))
    def frame(s, t, d):
        s.set(t); u = ease(t / .75); a = math.radians(9 * math.sin(max(0, t - .6) * 8) * math.exp(-2.4 * max(0, t - .6)) + 16 * (1 - u) * u * 2); p = V(.06 + .10 * (1 - u), .28 - .95 * (1 - u), 1.872 + .10 * (1 - u) * u * 4); put(s.sh, p, (Matrix.Rotation(math.radians(4 + 26 * u), 4, 'Z') @ Matrix.Rotation(a, 4, 'Y')).to_3x3()); th = math.radians(-112 + 8 * math.sin(t)); h = V(.80, -.02, 1.07); m = Matrix.Translation(Vector(h)) @ Matrix.Rotation(-th, 4, 'Z') @ Matrix.Translation((-.38, 0, 0)); s.dr[0].matrix_world = m; s.dr[1].matrix_world = m @ Matrix.Translation((-.32, -.03, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'X'); kcam([(0, V(-.55, -2.05, 1.52), V(.05, .3, 1.30), 32), (d, V(-.40, -1.75, 1.50), V(.05, .3, 1.36), 33)], t, focus=V(.06, .15, 1.5), fstop=5, shake=.006)
@shot
class s17(Shop):
    """one was missed: the shirt goes into the bag with the tag still on"""
    def build(s):
        till(s); s.b = paperbag(w=.32, h=.36, d=.19, res=2); s.bp = V(1.78, 6.46, s.cz + .496); put(s.b, s.bp, Euler((0, 0, math.radians(-14))).to_matrix()); c = s.a = Guy('dafw', (1.92, 7.22, 0), 4, seed=4); w = c.w; c.pose([(0, {'spine_01': (4, 0, 0), 'head': (14, 0, 0)}), (.8, {'spine_01': (8, 0, 0), 'spine_02': (6, 0, 0), 'neck_01': (0, 0, -14), 'head': (0, 0, -34)}), (2.2, {'spine_01': (8, 0, 0), 'spine_02': (6, 0, 0), 'neck_01': (0, 0, -16), 'head': (-2, 0, -40)})]); c.face([(0, CALM), (.9, FACE(hface.SMILE))]); s.f = [folded((0, 0, 0), 0, PAL[2], False, 1), folded((0, 0, .0), 0, PAL[2], False, 1)]; s.f[1].hide_render = True; s.tg = tag_m((.062, -.052, .0245), Euler((0, 0, .5)).to_matrix()); q = np.linspace(-.15, np.pi + .15, 40); col_ = lambda rx, ry, z0, r_: tube(np.stack([-.012 + rx * np.cos(q), .072 - ry * np.sin(q), z0 + .004 * np.sin(q)], -1), r_, 10, False); s.nk = [poly('nk', *col_(rx, ry, z0, r_), 'cloth', tags=dict(hem=np.full(400, 1.0))) for rx, ry, z0, r_ in ((.050, .046, .0205, .0052), (.043, .038, .0190, .0040))]; [setattr(o, 'color', (*[c_ * .82 for c_ in PAL[2]], 1.0)) for o in s.nk]
        for sd, k in (('l', 1), ('r', -1)): f_ = c.d((-.25 * k, -1, -.05)); c.arm(sd, [(tm, Vector(s.bp + V(-.0 + .165 * k, .20, -.02 + z)), f_, c.d((-.75 * k, 0, -.6)), w((.62 * k, .15, 1.15))) for tm, z in ((0, .22), (.62, .20), (1.40, -.02), (1.75, .10), (2.4, .14))]); c.fingers(sd, dict(thumb=(14, 14, 10), index=(26, 24, 14), middle=(28, 26, 16), ring=(30, 28, 18), pinky=(32, 30, 18)))
    def frame(s, t, d):
        s.set(t); u = ease((t - .62) / .8); p = s.bp + V(0, .01, .155 - .335 * u); R = Euler((math.radians(16 * (1 - u) + 62 * u * 0), 0, math.radians(-14 + 90 * 0))).to_matrix(); s.f[0].location = p; s.f[0].rotation_euler = R.to_euler(); s.f[0].scale = (1.0, .60, .62); [(setattr(o, 'location', p), setattr(o, 'rotation_euler', R.to_euler())) for o in s.nk]; put(s.tg, p, R); kcam([(0, V(1.52, 5.72, 2.12), V(1.82, 6.55, 1.46), 36), (d, V(1.62, 5.68, 2.14), V(1.84, 6.6, 1.42), 36)], t, focus=s.bp + V(0, -.05, .05), fstop=6.3, shake=.005)
@shot
class s18(Shop):
    """at the bottom of a school bag, between keys and a notebook, lies a tag from another shop"""
    def build(s):
        s.shop(); shopmats2(); scan('canvas', 'Fabric085', .10, 'rest', tint=(.12, .26, .52), sat=.6, bump=1.0, dist=.0012, dirt=(.06, .07, .09), dk=.4, dsc=9, haze=False); plain('steelk', (.50, .49, .47), .40, (.40, .39, .37), 900, .05, .00004, metal=1.0, haze=False); plain('brassk', (.60, .42, .17), .38, (.48, .32, .12), 900, .05, .00004, metal=1.0, haze=False); plain('capk', (.62, .09, .05), .6, (.50, .07, .04), 300, .15, .0001, haze=False); scan('lining', 'Fabric086', .06, 'rest', tint=(.30, .42, .62), sat=.5, bump=.8, dist=.0008, dirt=(.10, .09, .08), dk=.5, dsc=10, haze=False); z = .02; n, m = 96, 40; a = np.linspace(0, 2 * np.pi, n, endpoint=False); sq = lambda c, e: np.sign(c) * np.abs(c) ** e
        def wall(off, mat, seed): 
            V_ = []
            for j in range(m): h = j / (m - 1); r = 1 + .05 * h + .035 * fb(np.cos(a) * 2 + seed, np.sin(a) * 2 + h * 4) + .02 * pn(a * 6, np.full(n, h * 9)); V_.append(np.stack([(.165 + off) * sq(np.cos(a), .62) * r, (.105 + off) * sq(np.sin(a), .62) * r, np.full(n, z + .30 * h)], -1))
            i = np.arange(n * m).reshape(m, n); return poly('wl', np.concatenate(V_), np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4), mat), V_[-1]
        _, rim = wall(0, 'lining', 1); _, rim2 = wall(.008, 'canvas', 1); R_ = (rim + rim2) / 2 + V(0, 0, .002); poly('zipt', *tube(np.r_[R_, R_[:1]], .0065, 10, False), 'canvas'); L = []; k = np.linspace(0, n - 1, 190); 
        for q in k: i = int(q); p = R_[i] * (1 - q + i) + R_[(i + 1) % n] * (q - i); d_ = nrm3(R_[(i + 1) % n] - R_[i]); y_ = V(-d_[1], d_[0], 0); v, f = box((0, 0, 0), (.0016, .0052, .0030), None, .0004); L.append((v @ np.stack([d_, y_, V(0, 0, 1)]) + p + V(0, 0, .0075), f))
        poly('teeth', *merge(L), 'chrome'); s.fl, h0 = lump(.36, .24, (.30, .30, .29), 7, .006); s.fl.location = (0, 0, z + .012); s.fl.data.materials[0] = M['lining']; B = bx((-.055, .035, z + .045), (.165, .115, .016), 'kraft', .002, rot(6, -8, 14)); B2 = bx((-.053, .036, z + .046), (.160, .112, .0125), 'white', .001, rot(6, -8, 14)); 
        s.tg = tag_m((.045, -.028, z + .034), Euler((math.radians(6), math.radians(-7), math.radians(-28))).to_matrix()); t = np.linspace(0, 2 * np.pi, 50); poly('kr', *tube(np.stack([-.075 + .014 * np.cos(t), -.055 + .014 * np.sin(t), z + .033 + .002 * np.sin(3 * t)], -1), .0011, 8, False), 'steelk')
        for i, ang in enumerate((-40, 15, 70)): r_ = rot(4 * i - 4, 3, ang); c0 = V(-.075, -.055, z + .032 + .003 * i); [bx(c0 + r_ @ V(*c_), s_, ('steelk', 'brassk', 'steelk')[i] if n_ != 1 else ('capk', 'brassk', 'steelk')[i], .001, r_) for n_, (c_, s_) in enumerate((((.034, 0, 0), (.040, .0075, .002)), ((.017, 0, 0), (.018, .020, .0024)), ((.050, -.005, 0), (.004, .006, .002)), ((.043, -.005, 0), (.004, .005, .002))))]
        cn = [cyl((.10 - .022 * i, .052 + .012 * i, z + .026 + .001 * i), .0115, .002, ('steelk', 'brassk')[i], 40) for i in range(2)]; [poly('cr', *tube(V(.10 - .022 * i, .052 + .012 * i, z + .0281 + .001 * i) + np.stack([r_ * np.cos(t), r_ * np.sin(t), 0 * t], -1), w_, 6, False), ('steelk', 'brassk')[i]) for i in range(2) for r_, w_ in ((.0108, .0005), (.0078, .0003))]; [bx((.10 - .022 * i + x_, .052 + .012 * i + y_, z + .0281 + .001 * i), (a_, b_, .0009), ('steelk', 'brassk')[i], .0003) for i in range(2) for x_, y_, a_, b_ in ((0, 0, .0016, .009), (-.0022, -.0038, .005, .0014), (-.0014, .0036, .003, .0014))]; area((-.45, -.45, .95), (0, 0, z), .16, 24, WARM); area((.10, .30, .85), (0, 0, z), .25, 6, COLD); s.w = Waves(4, (1.0, .62, .22), 3, .0010)
    def frame(s, t, d): s.set(t); s.alarm(0, 9); c = V(.045, -.028, .05); k = ease((t - 1.1) / .3); s.w.set(c + V(0, 0, .012), (.85, .45, .10), [(.034 + .055 * u, k * (1 - u) * min(1, u * 6)) for u in (((t * 1.5 + i / 4) % 1.0) for i in range(4))], .6, True); kcam([(0, V(-.14, -.36, .82), V(0, 0, .16), 34), (1.1, V(.0, -.085, .47), c, 38), (d, V(.045, -.075, .35), c, 40)], t, focus=V(0, 0, .2) if t < .3 else c, fstop=11, shake=.0015); look.S.camera.data.clip_start = .005
def nrm3(a): a = np.asarray(a, float); return a / (np.linalg.norm(a) + 1e-9)
def silhouettes(gs):
    """how the gate sees people: grey shapes without faces"""
    if 'sil' not in M:
        m, n = look.new('sil'); lw = n('ShaderNodeLayerWeight', i={'Blend': .35}); b = n('ShaderNodeBsdfPrincipled', i={'Base Color': (.045, .055, .070, 1), 'Roughness': .8}); e = n('ShaderNodeEmission', i={'Color': (.25, .48, .75, 1), 'Strength': .55}); x = n('ShaderNodeMixShader'); n.link(n.m('MULTIPLY', n.m('POWER', lw.outputs['Facing'], 2.5), .8), x.inputs[0]); n.link(b.outputs[0], x.inputs[1]); n.link(e.outputs[0], x.inputs[2]); out(n, x.outputs[0], False)
    for g in gs:
        for o in g.rig.children_recursive:
            if o.type != 'MESH':
                if hasattr(o.data, 'materials'): [o.data.materials.__setitem__(i, M['sil']) for i in range(len(o.data.materials))]; o.hide_render = True
                continue
            if any(k in o.name.lower() for k in ('brow', 'lash', 'eye', 'teeth', 'tongue', 'beard')): o.hide_render = True; continue
            for i in range(len(o.material_slots)): o.material_slots[i].material = M['sil']
def glowbell(k=.036):
    """the bell the gate hears, hanging from its handle; origin = the top"""
    P = np.array([(0, .02), (.35, .0), (.62, -.25), (.80, -.7), (.92, -1.3), (1.10, -1.9), (1.45, -2.4), (1.75, -2.65), (1.72, -2.75), (1.3, -2.5), (.0, -2.3)]) * k; n = 40; a = np.linspace(0, 2 * np.pi, n, endpoint=False); v = np.concatenate([np.stack([r * np.cos(a), r * np.sin(a), np.full(n, z)], -1) for r, z in P + V(1e-5, 0)]); i = np.arange(len(P) * n).reshape(len(P), n); f = np.stack([i[1:], np.roll(i, -1, 1)[1:], np.roll(i, -1, 1)[:-1], i[:-1]], -1).reshape(-1, 4); O = [poly('gb', v, f, 'tglow'), poly('gc', *(lambda v, f: (v * k * .42 + V(0, 0, -2.85 * k), f))(*sphere(16, 10)), 'tglow'), poly('gh', *tube(np.stack([.34 * k * np.cos(a), 0 * a, .34 * k + .34 * k * np.sin(a)], -1), k * .10, 8, False), 'tglow')]; return O
def dark(s):
    """an empty dark room: only the gate, the floor and shapes"""
    GM.clear(); HG.clear(); FD.clear(); mats(); shopmats2(); w = D.worlds.new('w'); look.S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.05, .09, .15, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .10; poly('pl', [(-12, -12, 0), (12, -12, 0), (12, 14, 0), (-12, 14, 0)], np.array([[0, 1, 2, 3]]), 'tiles', False); s.G = [Gate(-GX, tag='light'), Gate(GX, tag='light')]; area((0, 5.5, 3.2), (0, 0, .8), 2.0, 160, (.35, .60, 1.0)); area((-3, -3.5, 3.0), (0, .5, 1), 1.0, 45, (.55, .70, 1.0)); emit('tglow', (1.0, .52, .12), 2.2)
@shot
class s19(Shop):
    """through the gate's senses: grey shapes walk by, paid or not, all the same"""
    expo = .3
    def build(s):
        dark(s); s.W_ = [Walk(Guy(nm, (0, 0, 0), 0, seed=i), 2.6, side=sd, f0=f) for i, (nm, sd, f) in enumerate((('dred', 'r', 44), ('dman', 'l', 12)))]; silhouettes([w.g for w in s.W_]); s.k = look.point((0, 0, 1), .03, 0, (1.0, .5, .12)); s.wv = Waves(5, (1.0, .55, .15), 5, .004); s.tg = glowbell(); [setattr(o, 'hide_render', True) for w in s.W_ for o in w.bag]
    def frame(s, t, d):
        s.set(t); s.W_[0].go(t, (-.30, 1.9 - 1.0 * t, 0)); s.W_[1].go(t, (.36, 2.9 - 1.1 * t, 0)); p = palm(s.W_[1].g, 'l') + V(0, 0, -.30); put(s.tg, p, Euler((0, .45 * math.sin(16 * t), .2)).to_matrix()); s.k.location = p + V(0, -.05, 0); s.k.data.energy = 4 + 2 * math.sin(20 * t); s.wv.set(p, (1, -.35, .12), [(.10 + .36 * u, (1 - u) * min(1, 6 * u)) for u in (((t * 1.6 + i / 5) % 1.0) for i in range(5))], .8); s.alarm(0, 9); kcam([(0, V(-.15, -3.1, 1.15), V(.0, .5, 1.0), 31), (d, V(.12, -2.8, 1.15), V(.02, .5, 1.0), 31)], t, focus=V(0, 1.0, 1), fstop=8, shake=.008)
@shot
class s20(s19):
    """only the bell nobody silenced: the lamps answer it"""
    def frame(s, t, d):
        s.set(t); s.W_[0].go(t, (-1.6, .2 - 1.0 * t, 0)); s.W_[1].go(t, (.10, 1.35 - .42 * t, 0)); p = palm(s.W_[1].g, 'l') + V(0, 0, -.30); put(s.tg, p, Euler((0, .45 * math.sin(16 * t), .2)).to_matrix()); s.k.location = p + V(0, -.05, 0); s.k.data.energy = 5 + 2 * math.sin(20 * t); s.wv.set(p, (1, -.3, .12), [(.12 + .60 * u, (1 - u) * min(1, 6 * u)) for u in (((t * 1.6 + i / 5) % 1.0) for i in range(5))], .8); s.alarm(t, rel('s20', 'פעמון', 1)); kcam([(0, V(.52, -1.35, .82), V(.40, .9, .74), 34), (d, V(.10, -2.75, 1.10), V(.04, .6, .95), 29)], t, focus=V(*p), fstop=8, shake=.006)
@shot
class s21(Shop):
    """he and the cashier look at each other: well, who?"""
    def build(s):
        s.shop(); g = s.g = you(s, (-.60, .02, 0), 48); c = s.c = Guy('dafw', (.64, .20, 0), -44, seed=4); hold_still(g, 'r'); w = g.w; fw = g.d((0, -1, 0)); lf = g.d((1, 0, 0)); ta, tk = rel('s21', 'אתם'), rel('s21', 'הקופה'); h = w((.06, -.27, 1.28)); st = {'pelvis': (0, 5, 0), 'spine_01': (2, -4, 0)}; g.step('l', [(0, .06, -.14, 0)]); g.step('r', [(0, -.02, .06, 0)])
        g.arm('l', [(0, w((.30, -.12, .92)), DN + fw * .5, -lf, w((.6, .2, .95))), (ta - .30, w((.30, -.12, .92)), DN + fw * .5, -lf, w((.6, .2, .95))), (ta, h, -lf + UP * .35, -fw, w((.60, -.05, 1.0))), (tk - .22, h, -lf + UP * .35, -fw, w((.60, -.05, 1.0))), (tk + .06, w((.20, -.46, 1.15)), fw + UP * .1, UP - lf * .5, w((.6, .0, .92))), (3.2, w((.22, -.44, 1.12)), fw + UP * .05, UP - lf * .5, w((.6, .0, .92)))]); O_ = dict(thumb=8, index=10, middle=15, ring=19, pinky=21); g.fingers('l', O_, 0, 6)
        g.pose([(0, {**st, 'neck_01': (0, 0, 6), 'head': (2, 0, 8)}, (-.03, 0, -.015)), (.6, {**st, 'spine_03': (4, 0, 4), 'neck_01': (6, 0, 4), 'head': (0, 8, 8)}, (-.03, -.02, -.015)), (ta, {**st, 'clavicle_l': (0, -8, 0), 'clavicle_r': (0, 8, 0), 'neck_01': (8, 0, -4), 'head': (4, -4, -14)}, (-.01, 0, -.018)), (tk + .05, {**st, 'spine_03': (5, 0, 8), 'neck_01': (8, 0, 6), 'head': (-2, 6, 10)}, (.02, -.05, -.018)), (tk + .7, {**st, 'spine_03': (3, 0, 2), 'neck_01': (4, 0, -8), 'head': (4, 5, -26)}, (.01, -.03, -.018))]); g.face([(0, FACE(dict(browInnerUp=.7, browDownLeft=.3))), (ta, FACE(hface.SURPRISE, dict(jawOpen=.15))), (tk, FACE(dict(browDownLeft=.7, browOuterUpRight=.8, jawOpen=.22))), (tk + .6, FACE(hface.SMILE, dict(browInnerUp=.6, browOuterUpRight=.6)))]); w = c.w; f2 = c.d((0, -1, 0)); l2 = c.d((1, 0, 0))
        c.step('r', [(0, -.05, -.12, 0)]); c.step('l', [(0, .02, .06, 0)]); s2 = {'pelvis': (0, -5, 0), 'spine_01': (0, 4, 0)}; hp = w((.175, .02, .98)); c.arm('l', [(tm, hp, c.d((-.5, -.8, -.2)), c.d((-.8, .3, -.5)), w((.62, .16, 1.12))) for tm in (0, 1.5, 3.2)]); c.fingers('l', dict(thumb=10, index=30, middle=34, ring=36, pinky=38))          # one hand on the hip, the other says: who, me?
        c.arm('r', [(0, w((-.27, -.10, .88)), DN + f2 * .4, l2, w((-.6, .2, .95))), (tk - .05, w((-.27, -.10, .88)), DN + f2 * .4, l2, w((-.6, .2, .95))), (tk + .30, w((-.34, -.30, 1.16)), f2 * .7 - l2 * .7 + UP * .3, UP - f2 * .3, w((-.58, .1, .85))), (3.2, w((-.33, -.29, 1.13)), f2 * .7 - l2 * .7 + UP * .3, UP - f2 * .3, w((-.58, .1, .85)))]); c.fingers('r', dict(thumb=8, index=8, middle=12, ring=16, pinky=18), spread=7)
        c.pose([(0, {**s2, 'head': (4, 0, -6)}, (.03, 0, -.012)), (ta, {**s2, 'spine_03': (0, 0, 4), 'neck_01': (-4, 0, 0), 'head': (-4, 7, -4)}, (.03, .02, -.012)), (tk, {**s2, 'neck_01': (-2, 0, 0), 'head': (-2, 4, -4)}, (.03, .02, -.012)), (tk + .32, {**s2, 'clavicle_l': (0, -12, 0), 'clavicle_r': (0, 15, 0), 'neck_01': (-4, 0, 6), 'head': (-2, -11, 10)}, (.03, .04, -.012)), (3.2, {**s2, 'clavicle_l': (0, -9, 0), 'clavicle_r': (0, 12, 0), 'neck_01': (0, 0, 10), 'head': (4, -7, 24)}, (.03, .03, -.012))]); c.face([(0, CALM), (ta, FACE(dict(browDownLeft=.5, browOuterUpRight=.7, mouthPressLeft=.5, mouthPressRight=.5))), (tk + .30, FACE(dict(browInnerUp=1, browOuterUpLeft=.8, browOuterUpRight=.8, eyeWideLeft=.5, eyeWideRight=.5, jawOpen=.10, mouthFrownLeft=.4, mouthFrownRight=.4))), (3.0, FACE(hface.SMILE, dict(browInnerUp=.9)))]); s.b = paperbag(); area((-1.7, -2.4, 2.5), (0, .1, 1.3), .8, 115, WARM); area((1.7, 2.4, 2.75), (0, .2, 1.3), .9, 95, COLD)
    def frame(s, t, d): s.set(t); s.alarm(0, 9); put(s.b, palm(s.g, 'r') + V(0, 0, -.004), Euler((.03 * math.sin(3 * t), 0, math.radians(20))).to_matrix()); kcam([(0, V(-.10, -3.0, 1.42), V(.02, .3, 1.20), 29), (d, V(.06, -2.70, 1.44), V(.02, .3, 1.24), 29)], t, focus=V(0, .1, 1.45), fstop=6.3, shake=.008)
def main():
    O, WD, SMP, job, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5].split(); names = names or [s[0] for s in TIMES if s[0] in REG]; still = len(sys.argv) > 6; os.makedirs(O, exist_ok=True); k, n = map(int, job.split('/')); PF.Shot.WD, PF.Shot.SMP = WD, SMP; LIM = float(os.environ.get('LIMIT', 999)); todo = []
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
        if nm != cur: SH = REG[nm](); cur = nm; print(nm, 'built', f'{time.time() - t0:.1f}s', flush=True); t0 = time.time()
        if os.environ.get('CROP'): b_ = [float(q_) for q_ in os.environ['CROP'].split(',')]; rr = look.S.render; rr.use_border = True; rr.use_crop_to_border = True; rr.border_min_x, rr.border_max_x, rr.border_min_y, rr.border_max_y = b_
        q = next(x for x in TIMES if x[0] == nm); look.S.render.use_motion_blur = False; SH.frame(f / FPS - q[1], q[2] - q[1]); render(f'{O}/{fn}'); print(nm, f, f'{time.time() - t0:.1f}s', 'mem', round(__import__('resource').getrusage(0).ru_maxrss / 1e6, 1), flush=True)
if __name__ == '__main__': main()
