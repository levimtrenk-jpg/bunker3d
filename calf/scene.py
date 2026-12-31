# calf cramp at night, hero stills.  python3 calf/scene.py OUT.png WIDTH SAMPLES VARIANT   (hook | leg)
import sys, os, math
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H)
sys.path[:0] = [R + '/pigeon', R + '/angler', R + '/humans', R + '/dandruff', R + '/crust']
import numpy as np, bpy, bmesh
from mathutils import Vector, Matrix, Quaternion
import look
look.reset()
from kit import *
import hload, hmotion, hface
OUT, WD, SMP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); V = sys.argv[4] if len(sys.argv) > 4 else 'hook'
LIB = os.environ.get('HLIB', '/tmp/hlib'); MOC = R + '/humans/mocap/'
r = begin(WD, SMP, .02, expo=float(os.environ.get('EXPO', 0)))
S = bpy.context.scene
def upd(): bpy.context.view_layer.update()

# ---------- materials ----------
scan('floor', 'WoodFloor051', 1.6, 'world', tint=(.55, .38, .26), haze=False)
scan('wall', 'Plaster001', 1.6, 'world', tint=(.30, .42, .52), sat=.6, haze=False)
scan('wood', 'wood_table_worn', 1.1, 'rest', tint=(.50, .30, .18), haze=False)
scan('sheet', 'Fabric085', .35, 'rest', tint=(2.2, 2.2, 2.3), sat=.1, bump=.7, dist=.003, haze=False, sheen=.3)
scan('pillow', 'Fabric085', .30, 'rest', tint=(2.5, 2.4, 2.2), sat=.1, bump=.7, dist=.003, haze=False, sheen=.3)
scan('duvet', 'Fabric086', .45, 'rest', tint=(.35, .75, 1.3), sat=.9, bump=.9, dist=.006, haze=False, sheen=.4)
scan('rug', 'Fabric087', .5, 'world', tint=(1.5, .5, .3), bump=1, dist=.01, haze=False)
plain('brass', (.45, .30, .10), .4, metal=1, haze=False); plain('clockb', (.03, .03, .035), .55, haze=False)
emit('shade', (1.0, .55, .22), 3.2); emit('moon', (.85, .90, 1.0), 5.0); emit('night', (.012, .03, .10), 1.0); emit('digit', (1.0, .12, .05), 4.0)

def bx(name, c, s, mat, bev=.03, smooth=False):
    v, f = box(c, s, bev=bev); o = poly(name, v, f, mat, smooth); md = o.modifiers.new('b', 'BEVEL'); md.width = min(bev, min(s) * .3); md.segments = 3; return o
def soft(name, c, s, mat, p=4.0, puff_=1.0, wr=.0, seed=1):
    """pillow / mattress: rounded super-ellipsoid with creases"""
    nu, nv = 160, 90; u = np.linspace(-np.pi, np.pi, nu); v = np.linspace(-np.pi / 2, np.pi / 2, nv); U, W = np.meshgrid(u, v); f_ = lambda a: np.sign(a) * np.abs(a) ** (2 / p)
    X = f_(np.cos(W)) * f_(np.cos(U)) * s[0] / 2; Y = f_(np.cos(W)) * f_(np.sin(U)) * s[1] / 2; Z = f_(np.sin(W)) * s[2] / 2 * puff_
    P = np.stack([X, Y, Z], -1).reshape(-1, 3)
    if wr: P[:, 2] += wr * (fb3(P * 7 + seed, 4) - .5) * np.sign(P[:, 2])
    return poly(name, P + np.array(c), grid(nu, nv), mat)

# ---------- room ----------
# bed runs along X: head at -X, foot at +X.  mattress top z = .55
bx('fl', (0, 0, -.05), (9, 9, .1), 'floor')
bx('wb', (0, 1.55, 1.5), (9, .1, 3.0), 'wall'); bx('wl', (-2.6, 0, 1.5), (.1, 9, 3.0), 'wall')
bx('frame', (0, 0, .24), (2.30, 1.34, .22), 'wood', .03)
for x in (-1.10, 1.10):
    for y in (-.62, .62): bx('leg', (x, y, .065), (.09, .09, .13), 'wood', .015)
bx('head', (-1.20, 0, .66), (.11, 1.42, .95), 'wood', .04)
for y in np.linspace(-.52, .52, 7): bx('slat', (-1.135, y, .78), (.03, .09, .52), 'wood', .012)
bx('foot', (1.19, 0, .36), (.09, 1.40, .36), 'wood', .03)
MZ = .56
soft('matt', (0, 0, .45), (2.22, 1.28, .22), 'sheet', p=9, wr=.012)
soft('pil', (-.86, .02, MZ + .065), (.40, .66, .17), 'pillow', p=3.0, wr=.03, seed=3)
soft('pil2', (-.90, .46, MZ + .05), (.34, .44, .13), 'pillow', p=3.0, wr=.03, seed=9)
# window with moon
bx('sky_', (-.24, 1.49, 1.66), (.82, .02, .96), 'night', .005)
o = sphere(48, 32); poly('moonb', o[0] * np.array((.075, .0015, .075)) + np.array((-.035, 1.4785, 1.47)), o[1], 'moon')
for x in (-.65, -.24, .17): bx('wv', (x, 1.45, 1.66), (.04, .05, 1.02), 'wood', .008)
for z in (1.16, 1.66, 2.16): bx('wh', (-.24, 1.45, z), (.88, .05, .04), 'wood', .008)
bx('sill', (-.24, 1.40, 1.12), (.98, .18, .05), 'wood', .012)
for x, s_ in ((-.84, 1), (.37, -1)):
    n_, m_ = 90, 40; u = np.linspace(-1, 1, n_); t = np.linspace(0, 1, m_); U, T = np.meshgrid(u, t)
    X = x + U * .17 * (1 - .25 * np.sin(T * math.pi)); Y = 1.38 + .045 * np.sin(U * 17) * (.4 + .6 * T); Z = 2.30 - T * 1.55
    poly('curt', np.stack([X, Y, Z], -1).reshape(-1, 3), grid(n_, m_), 'duvet')
bx('rod', (-.24, 1.38, 2.31), (1.75, .025, .025), 'brass', .008)
# nightstand, lamp, clock at 02:00
bx('ns', (-.86, 1.02, .30), (.46, .40, .60), 'wood', .025); bx('drw', (-.86, .815, .42), (.38, .02, .16), 'wood', .008); bx('knob', (-.86, .798, .42), (.04, .025, .03), 'brass', .01)
poly('lbase', *tube(np.array([(-.98, 1.10, .60), (-.98, 1.10, .66), (-.98, 1.10, .90)]), [.075, .018, .014], 24)[:2], 'brass')
poly('lsh', *tube(np.array([(-.98, 1.10, .86), (-.98, 1.10, 1.06)]), [.15, .09], 48, cap=False)[:2], 'shade')
bx('clk', (-.72, .93, .665), (.19, .07, .11), 'clockb', .014)
def seg(x, z, d):
    SEG = {'0': 'abcdef', '2': 'abged'}; w, h = .016, .030; P = {'a': (0, h, 1), 'g': (0, 0, 1), 'd': (0, -h, 1), 'b': (w / 2, h / 2, 0), 'c': (w / 2, -h / 2, 0), 'f': (-w / 2, h / 2, 0), 'e': (-w / 2, -h / 2, 0)}
    for k in SEG[d]: dx, dz, hz = P[k]; bx('sg', (x + dx, .8935, z + dz), (w if hz else .004, .003, .004 if hz else h), 'digit', .001)
for i, d in enumerate('0200'): seg(-.787 + i * .036 + (.010 if i > 1 else 0), .667, d)
for dz in (.010, -.010): bx('col', (-.716, .8935, .667 + dz), (.004, .003, .004), 'digit', .001)
bx('rg', (.3, -1.05, .006), (1.5, .75, .012), 'rug', .004)

# ---------- the man ----------
rig = hload.load_character(os.environ.get('WHO', 'pal'), LIB, location=(0, 0, 0), yaw=0)
hmotion.apply_bvh(rig, MOC + '82_08.bvh', frame_start=1, src_start=30, src_end=30, in_place=True); S.frame_set(1); upd(); rig.animation_data_clear(); upd()
for o in rig.children_recursive:
    if o.name.endswith('_hair') or 'strands' in o.name: o.hide_render = False
def aim(bone, d):
    """swing a bone so that it points along world direction d"""
    pb = rig.pose.bones[bone]; upd(); Mw = rig.matrix_world; h = Mw @ pb.head; t = Mw @ pb.tail; q = (t - h).normalized().rotation_difference(Vector(d).normalized())
    M_ = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ (Mw @ pb.matrix); pb.matrix = Mw.inverted() @ M_; upd()
# he has just shot up from the pillow: sitting, leaning to the sore leg.  He faces +X (toward the foot of the bed)
rig.rotation_euler = (0, 0, math.radians(90)); upd()
hip = rig.matrix_world @ rig.pose.bones['pelvis'].head
rig.location = rig.location + Vector((-.42, -.05, MZ + .10)) - hip; upd()
# trunk
aim('spine_01', (.10, 0, 1)); aim('spine_02', (.22, -.02, 1)); aim('spine_03', (.36, -.03, 1)); aim('neck_01', (.20, -.10, 1)); aim('head', (.04, -.14, 1))
# which side is the near leg (-Y)
NEAR = 'l' if (rig.matrix_world @ rig.pose.bones['thigh_l'].head).y < (rig.matrix_world @ rig.pose.bones['thigh_r'].head).y else 'r'; FAR = 'r' if NEAR == 'l' else 'l'
# sore leg: knee drawn up; other leg stretched
aim('thigh_' + NEAR, (.78, -.10, .50)); aim('calf_' + NEAR, (.70, -.05, -.56)); aim('foot_' + NEAR, (.72, -.04, -.62))
aim('thigh_' + FAR, (1, .12, -.02)); aim('calf_' + FAR, (1, .05, -.06)); aim('foot_' + FAR, (.35, .05, .90))
PULL = V in ('pull', 'relax')
if PULL:
    aim('spine_01', (.35, 0, 1)); aim('spine_02', (.62, -.02, 1)); aim('spine_03', (.9, -.03, 1)); aim('neck_01', (.6, -.1, 1)); aim('head', (.35, -.14, 1))
    aim('thigh_' + NEAR, (1, -.10, .04)); aim('calf_' + NEAR, (1, -.06, -.04)); aim('foot_' + NEAR, (-.15, -.02, 1))
# hands grab the calf
def P_(b, tail=False): upd(); pb = rig.pose.bones[b]; return rig.matrix_world @ (pb.tail if tail else pb.head)
knee = P_('calf_' + NEAR); ankle = P_('foot_' + NEAR); mid = knee.lerp(ankle, .34)
def reach(side, target, elbow_dir):
    sh = P_('upperarm_' + side); a = (P_('lowerarm_' + side) - sh).length; b = (P_('hand_' + side) - P_('lowerarm_' + side)).length
    d = target - sh; L = min(d.length, (a + b) * .998); u = d.normalized(); x = (a * a - b * b + L * L) / (2 * L); hh = math.sqrt(max(a * a - x * x, 0))
    n = Vector(elbow_dir); n = (n - u * n.dot(u)).normalized(); el = sh + u * x + n * hh
    aim('upperarm_' + side, el - sh); aim('lowerarm_' + side, target - P_('lowerarm_' + side)); aim('hand_' + side, Vector((.25, 1.0, -.55)) if side == NEAR else Vector((.55, -.5, .15)))
ns = 1 if NEAR == 'l' else -1
reach(NEAR, mid + Vector((-.045, -.095, .035)), (-.2, -1, -.2))
reach(FAR, mid + Vector((.04, .02, -.075)), (-.2, .6, -.5))
upd()
PAIN = dict(eyeSquintLeft=1, eyeSquintRight=1, eyeBlinkLeft=.55, eyeBlinkRight=.55, browInnerUp=.9, browDownLeft=.8, browDownRight=.8, noseSneerLeft=.8, noseSneerRight=.8, jawOpen=.32, mouthStretchLeft=.7, mouthStretchRight=.7, mouthUpperUpLeft=.5, mouthUpperUpRight=.5, cheekSquintLeft=.8, cheekSquintRight=.8, mouthFrownLeft=.6, mouthFrownRight=.6)
if PULL:
    toe = P_('foot_' + NEAR, True)
    reach(NEAR, toe + Vector((-.02, -.05, .0)), (0, -1, -.3)); reach(FAR, toe + Vector((-.02, .05, .0)), (0, .6, -.5))
hface.ensure_targets(rig)
for o in hface.meshes(rig):
    for kb in o.data.shape_keys.key_blocks: kb.slider_max = 2.0
PAIN.update(eyeSquintLeft=1.4, eyeSquintRight=1.4, eyeBlinkLeft=.8, eyeBlinkRight=.8, browDownLeft=1.3, browDownRight=1.3, jawOpen=.5, mouthStretchLeft=1.2, mouthStretchRight=1.2, noseSneerLeft=1.3, noseSneerRight=1.3)
hface.key(rig, 1, PAIN); S.frame_set(1); upd()
WHO = os.environ.get('WHO', 'pal')
# the cramped muscle: red glow on the trouser leg + a hard knot that bulges under the cloth
def verts(o):
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); a = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', a); ev.to_mesh_clear(); Mw = np.array(ev.matrix_world); return a.reshape(-1, 3) @ Mw[:3, :3].T + Mw[:3, 3]
suit = next(o for o in rig.children_recursive if 'casualsuit' in o.name)
CEN = knee.lerp(ankle, .30) + Vector((0, 0, -.055))
ax = np.array((ankle - knee).normalized())
def cramp_mat(m):
    for b in [q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED']:
        n = NT(m); Pn = n('ShaderNodeNewGeometry').outputs['Position']; ds = n('ShaderNodeVectorMath', operation='DISTANCE', i={1: tuple(CEN)}); n.link(Pn, ds.inputs[0]); w = n.ramp(ds.outputs['Value'], .23, .04)
        rl = n('ShaderNodeVectorMath', operation='SUBTRACT', i={1: tuple(CEN)}); n.link(Pn, rl.inputs[0]); al_ = n('ShaderNodeVectorMath', operation='DOT_PRODUCT', i={1: tuple(float(q_) for q_ in ax)}); n.link(rl.outputs[0], al_.inputs[0])
        cp = n('ShaderNodeVectorMath', operation='CROSS_PRODUCT', i={1: tuple(float(q_) for q_ in ax)}); n.link(rl.outputs[0], cp.inputs[0]); cl_ = n('ShaderNodeSeparateXYZ'); n.link(cp.outputs[0], cl_.inputs[0])
        fib = n.ramp(n.m('SINE', n.m('ADD', n.m('MULTIPLY', n.m('ADD', cl_.outputs[1], cl_.outputs[2]), 310), n.m('MULTIPLY', n.noise(Pn, 24, 3), 5.0))), .2, .95)
        veins = n.m('MULTIPLY', w, fib)
        b.inputs['Emission Color'].default_value = ((.02, 1.0, .25, 1) if V == 'relax' else (1.0, .025, .005, 1)); n.link(n.m('ADD', n.m('MULTIPLY', w, .7), n.m('MULTIPLY', veins, 1.5)), b.inputs['Emission Strength'])
scan('pyj', 'Fabric086', .16, 'obj', tint=(.22, .36, .62), sat=.5, bump=.8, dist=.0015, haze=False, sheen=.35)
cr=D.textures.new('crease','CLOUDS'); cr.noise_scale=.075; cr.noise_depth=2; dm=suit.modifiers.new('crease','DISPLACE'); dm.texture=cr; dm.strength=.011; dm.mid_level=.5
suit.data.materials.clear(); suit.data.materials.append(M['pyj']); cramp_mat(M['pyj'])
# bare feet: nobody sleeps in shoes
for o in rig.children_recursive:
    if 'shoes' in o.name: o.hide_render = True; o.hide_viewport = True
body = next(o for o in rig.children_recursive if o.name.endswith('.body'))
for md_ in list(body.modifiers):
    if md_.type == 'MASK' and 'shoes' in md_.name: body.modifiers.remove(md_)
    elif md_.type == 'MASK' and 'covered' in md_.name.lower():
        gi = body.vertex_groups['covered'].index; low = [v.index for v in body.data.vertices if v.co.z < .14]; body.vertex_groups['covered'].remove(low)
upd()

# the knot itself: the muscle stands out hard under the cloth
S.frame_set(1); upd(); me_=bpy.data.meshes.new_from_object(suit.evaluated_get(bpy.context.evaluated_depsgraph_get()))
Mw_=suit.matrix_world.copy(); suit.modifiers.clear(); suit.data=me_
co=np.array([v.co for v in me_.vertices]); no=np.array([v.normal for v in me_.vertices]); Mn=np.array(Mw_); wc=co@Mn[:3,:3].T+Mn[:3,3]
rel=wc-np.array(CEN); along=rel@ax; side=rel-along[:,None]*ax; d2=(along/.075)**2+(np.linalg.norm(side,axis=1)/.085)**2
co+=no*(np.exp(-d2*1.3)*(.0 if V=='relax' else .03 if V=='pull' else .05)/np.linalg.norm(Mn[:3,:3],axis=0)[0])[:,None]; me_.vertices.foreach_set('co',co.ravel()); me_.update()
for q_ in me_.polygons: q_.use_smooth=True
# duvet thrown back, lying in folds over the far leg and the floor side (cloth simulation)
n_ = 74; U, W = np.meshgrid(np.linspace(0, 1, n_), np.linspace(0, 1, n_))
X = .46 + U * .80; Y = -.66 + W * 1.06; Z = MZ + .34 + .08 * U
cl = poly('duv', np.stack([X, Y, Z], -1).reshape(-1, 3), grid(n_, n_), 'duvet')
matt = D.objects['matt']
for o in (matt, D.objects['pil'], D.objects['frame'], D.objects['foot'], D.objects['fl'], suit):
    o.modifiers.new('col', 'COLLISION'); o.collision.thickness_outer = .012; o.collision.cloth_friction = 12
md = cl.modifiers.new('cloth', 'CLOTH'); c = md.settings; c.quality = 8; c.mass = .5; c.tension_stiffness = 12; c.compression_stiffness = 12; c.bending_stiffness = .9; c.air_damping = 2
md.collision_settings.use_self_collision = True; md.collision_settings.self_distance_min = .008; md.collision_settings.distance_min = .012
S.frame_start = 1; S.frame_end = 50; md.point_cache.frame_start = 1; md.point_cache.frame_end = 50
# the pose is static: simulate, then bake the result into a mesh
for f in range(1, 51): S.frame_set(f)
dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(cl.evaluated_get(dg)); cl.modifiers.clear(); cl.data = me
_c = np.array([v.co for v in me.vertices]); print('duvet', _c.min(0).round(2), _c.max(0).round(2))
so = cl.modifiers.new('th', 'SOLIDIFY'); so.thickness = .022; so.offset = 0; sb = cl.modifiers.new('ss', 'SUBSURF'); sb.levels = 1; sb.render_levels = 2
for p in me.polygons: p.use_smooth = True
S.frame_set(1); upd()

# ---------- light: cold moonlight from the window, warm bedside lamp ----------
w = D.worlds.new('w'); S.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.010, .018, .045, 1); bg.inputs[1].default_value = 1.0
def al(loc, tgt, watts, size, col):
    l = D.lights.new('a', 'AREA'); l.energy = watts; l.size = size; l.color = col; o = link(D.objects.new('a', l)); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o
al((1.3, 1.1, 2.2), (0, 0, .7), 42, .7, (.45, .62, 1.0))
al((-.86, .86, 1.20), (-.3, 0, .8), 16, .25, (1.0, .62, .30))
al((.4, -2.2, 1.9), (-.1, 0, .8), 20, 1.6, (.75, .82, 1.0))
al((CEN.x + .1, CEN.y - .35, CEN.z - .05), tuple(CEN), 1.6, .12, (1.0, .22, .08))
head = P_('head'); al((head.x + .55, head.y - .75, head.z + .15), tuple(head), 4.5, .5, (1.0, .80, .62))

if V in ('hook', 'pull', 'relax'):
    T = Vector((.03, -.08, .98)); cam(T + Vector((1.02, -2.20, .66)), T, 46, head.lerp(knee, .5), 3.2)
else:
    T = knee.lerp(ankle, .35); C_ = T + Vector((.34, -.86, .30)); cam(C_, T, 55, T, 2.8)
if V == 'relax': hface.key(rig, 1, {k: 0 for k in PAIN})
print('near', NEAR, 'knee', [round(x, 2) for x in knee], 'ankle', [round(x, 2) for x in ankle], 'head', [round(x, 2) for x in head])
S.render.filepath = os.path.abspath(OUT); bpy.ops.render.render(write_still=True); print('DONE')
