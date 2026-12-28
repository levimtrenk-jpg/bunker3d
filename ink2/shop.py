# the new ink-tag short, shots in the shop (metres): he looks round, smiles, sees the stain, walks out with every head turning.  python3 shop.py OUT WIDTH SAMPLES JOB/NJOBS "shots" [still]
import sys, os, math, importlib.util as iu; D2 = os.path.dirname(os.path.abspath(__file__)); R2 = os.path.dirname(D2); sys.path[:0] = [D2, R2 + '/shoptag']
from times import S as TIMES, rel
q_ = iu.spec_from_file_location('stfilm', R2 + '/shoptag/film.py'); SF = iu.module_from_spec(q_); sys.modules['stfilm'] = SF; q_.loader.exec_module(SF)
from stfilm import *
SF.TIMES = TIMES; REG.clear()
SHIRT = (.60, .60, .61); INKC = (.008, .016, .12)
def inkcloth():
    """the same knitted cotton, with a deep blue stain that has soaked out from where the tag sat"""
    if 'clothink' in M: return M['clothink']
    m = cloth_mat('clothink'); n = NT(m); b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); src = b.inputs['Base Color'].links[0].from_socket; tc = n('ShaderNodeTexCoord').outputs['Object']
    P = n('ShaderNodeCombineXYZ'); P.name = 'P'; k = n('ShaderNodeValue'); k.name = 'k'; k.outputs[0].default_value = .13; d = n('ShaderNodeVectorMath', operation='DISTANCE'); n.link(tc, d.inputs[0]); n.link(P.outputs[0], d.inputs[1])
    r = n.m('ADD', d.outputs['Value'], n.m('ADD', n.m('MULTIPLY', n.m('SUBTRACT', n.noise(tc, 3.5, 4, .7), .5), .16), n.m('MULTIPLY', n.m('SUBTRACT', n.noise(tc, 14, 3, .6), .5), .05))); ins = n.ramp(n.m('SUBTRACT', r, k.outputs[0]), .015, -.02); rim = n.m('MULTIPLY', n.ramp(n.m('ABSOLUTE', n.m('SUBTRACT', r, n.m('MULTIPLY', k.outputs[0], .95))), .02, 0), ins)
    st = n.mix(n.m('MULTIPLY', n.noise(tc, 30, 4, .6), .5), INKC, (.02, .04, .22)); st = n.mix(n.m('MULTIPLY', rim, .7), st, (.004, .010, .08)); n.link(n.mix(ins, src, st), b.inputs['Base Color']); m['P'] = 1; return m
def shirt_front(O):
    """local point on the chest of the garment (front = -y of the hanger), for the tag and the stain"""
    g = O[-1]; P = np.array([tuple(v.co) for v in g.data.vertices]); z0, z1 = P[:, 2].min(), P[:, 2].max(); band = P[np.abs(P[:, 2] - (z0 + .58 * (z1 - z0))) < .02]; band = band[np.abs(band[:, 0]) < .05]; return V(0.0, band[:, 1].min() - .002, z0 + .58 * (z1 - z0))
class Held:
    """his shirt on its hanger, held at the palm; a closed hard tag sits on its chest, or the stain instead"""
    def __init__(s, g, stained=False, tag=True):
        shopmats2(); s.g = g; s.O = hang((0, 0, .02), 0, 'tee0', SHIRT); s.loc = shirt_front(s.O); s.tg = tag_m((0, 0, 0)) if tag else []
        if stained:
            m = inkcloth(); o = s.O[-1]; o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = m; nd = m.node_tree.nodes; [setattr(nd['P'].inputs[i], 'default_value', float(s.loc[i])) for i in range(3)]
    def put(s, yaw=0, sway=0.0):
        R = Euler((sway, 0, math.radians(yaw))).to_matrix(); put(s.O, palm(s.g, 'r'), R)
        if s.tg: M_ = s.O[-1].matrix_world; put(s.tg, M_ @ Vector(tuple(s.loc)), (M_.to_3x3().normalized() @ Euler((math.radians(90), 0, math.radians(90))).to_matrix()))
def holdpose(g, ts=(0, 3), z=.74, fwd=.44):
    """right arm forward at chest height holding the hanger; left arm loose"""
    w, h = g.w, g.h; g.arm('r', [(t, w((-.12, -fwd, z * h)), g.d((.1, -1, .35)), g.d((1, 0, 0)), w((-.6, .1, .55 * h))) for t in ts]); g.grip('r', 66); relax(g, 'l')
def front(g, dist, z, side=0.0, lz=None):
    """a point in front of him (dist m along where he faces), side m to his left, height z"""
    f = g.d((0, -1, 0)); l = g.d((1, 0, 0)); b = Vector(g.rig.location); return V(*(b + f * dist + l * side)) + V(0, 0, z)
SLY = FACE(dict(eyeLookOutLeft=.6, eyeLookInRight=.6, browDownLeft=.35, browDownRight=.35, mouthPressLeft=.4, mouthPressRight=.4))
@shot
class k01(Shop):
    """at the back of the shop, a shirt with its tag held up; he looks left, then right: nobody sees"""
    def build(s):
        s.shop(); g = s.g = you(s, (-.45, 3.85, 0), -12, hands=True); holdpose(g); s.h = Held(g)
        g.pose([(0, {'head': (4, 0, 0), 'spine_03': (2, 0, 0)}), (.35, {'head': (4, 0, 28), 'neck_01': (0, 0, 10)}), (1.05, {'head': (4, 0, 28), 'neck_01': (0, 0, 10)}), (1.45, {'head': (4, 0, -26), 'neck_01': (0, 0, -10)}), (2.1, {'head': (8, 0, -24), 'neck_01': (2, 0, -10)}), (2.5, {'head': (10, 0, 0)})])
        g.face([(0, CALM), (.3, SLY), (1.0, SLY), (1.2, BLINK(SLY)), (1.35, FACE(SLY, dict(eyeLookOutLeft=0, eyeLookInRight=0, eyeLookInLeft=.6, eyeLookOutRight=.6))), (2.4, FACE(SLY, dict(eyeLookDownLeft=.5, eyeLookDownRight=.5)))]); area((-2.3, 2.1, 2.3), (-1.25, 3.5, 1.4), .6, 55, WARM); area((-.2, 4.6, 2.6), (-1.25, 3.5, 1.4), .7, 40, COLD); s.x = extras(s)
    def frame(s, t, d): s.set(t); [g.on(0) for g in s.G]; s.h.put(-12 + 4 * math.sin(1.7 * t), .03 * math.sin(2.3 * t)); g = s.g; kcam([(0, front(g, 1.75, 1.45, .35), front(g, .25, 1.30, .05), 30), (d, front(g, 1.55, 1.47, .25), front(g, .25, 1.32, .05), 31)], t, focus=front(g, .3, 1.4), fstop=5, shake=.006)
@shot
class k08(Shop):
    """the tag is off: he grins, a small win"""
    def build(s):
        s.shop(); g = s.g = you(s, (-1.25, 3.55, 0), -24, hands=True); holdpose(g, z=.70, fwd=.40); s.h = Held(g, tag=False)
        g.pose([(0, {'head': (12, 0, 0), 'spine_03': (4, 0, 0)}), (.5, {'head': (2, 4, 4)}), (1.2, {'head': (0, 6, 6)})]); g.face([(0, FACE(dict(eyeLookDownLeft=.6, eyeLookDownRight=.6))), (.3, FACE(hface.SMILE, dict(eyeLookDownLeft=.3, eyeLookDownRight=.3))), (.8, FACE(hface.SMILE, dict(mouthSmileLeft=1, mouthSmileRight=.85, cheekSquintLeft=.7, cheekSquintRight=.6, eyeSquintLeft=.3, eyeSquintRight=.3)))]); area((-2.3, 2.1, 2.3), (-1.25, 3.5, 1.4), .6, 55, WARM); area((-.2, 4.6, 2.6), (-1.25, 3.5, 1.4), .7, 40, COLD)
    def frame(s, t, d): s.set(t); [g.on(0) for g in s.G]; s.h.put(-24, 0); g = s.g; kcam([(0, front(g, 1.05, 1.55, .12), front(g, .0, 1.55), 40), (d, front(g, .95, 1.56, .10), front(g, .0, 1.56), 42)], t, focus=front(g, .05, 1.6), fstop=4, shake=.005)
@shot
class k12(Shop):
    """he holds the shirt up to the mirror: a huge blue stain on the chest; his face falls (seen from the mirror)"""
    def build(s):
        s.shop(); g = s.g = you(s, (-1.25, 3.55, 0), 156, hands=True); holdpose(g, z=.76, fwd=.30); s.h = Held(g, stained=True, tag=False)
        g.pose([(0, {'head': (6, 0, 0)}), (.6, {'head': (14, 0, 0), 'spine_03': (4, 0, 0)}), (1.6, {'head': (16, 0, 6), 'spine_03': (5, 0, 0), 'clavicle_l': (0, 6, 0), 'clavicle_r': (0, -6, 0)})]); g.face([(0, FACE(hface.SMILE)), (.35, FACE(hface.SURPRISE)), (.8, CRINGE), (1.6, BLINK(CRINGE)), (1.75, CRINGE)]); area((-.6, 2.2, 2.2), (-1.25, 3.5, 1.3), .6, 60, WARM); area((-2.2, 5.0, 2.6), (-1.25, 3.5, 1.4), .7, 40, COLD)
        bx((-1.25, 2.38, 1.2), (.9, .02, 1.9), 'blk', .006) if 0 else None
    def frame(s, t, d): s.set(t); [g.on(0) for g in s.G]; s.h.put(156 + 3 * math.sin(1.3 * t), .02 * math.sin(2 * t)); g = s.g; kcam([(0, front(g, 1.45, 1.40, .10), front(g, .2, 1.32), 32), (d, front(g, 1.25, 1.42, .08), front(g, .2, 1.34), 34)], t, focus=front(g, .3, 1.35), fstop=5, shake=.005)
@shot
class k13(Shop):
    """he walks to the door with the ruined shirt hanging from his hand, between the two gates"""
    def build(s):
        s.shop(); g = s.g = you(s, (0, 0, 0), 0, hands=True); s.W = Walk(g, 3.0, 'r'); [setattr(o, 'hide_render', True) for o in s.W.bag]; s.h = Held(g, stained=True, tag=False); s.W.bag = None; g.face([(0, CRINGE)]); s.x = extras(s); area((.9, -1.5, 2.4), (0, 1.5, 1.2), .8, 80, WARM)
    def frame(s, t, d): s.set(t); [q.on(0) for q in s.G]; s.W.go(t, (.05, 3.0 - 1.05 * t, 0), 0); s.h.put(38, .05 * math.sin(5.6 * t)); p = s.W.root.location; kcam([(0, V(.55, -1.10, 1.05), V(.0, 2.6, 1.10), 30), (d, V(.40, -1.30, 1.10), V(.0, 1.2, 1.15), 30)], t, focus=V(*p) + V(0, 0, 1.2), fstop=5, shake=.008)
@shot
class k14(SF.s03):
    """every head in the shop turns to him and his stain"""
    def frame(s, t, d):
        super().frame(t, d); [g.on(0) for g in s.G]; [setattr(o.data, 'energy', 0) for o in s.red]
if __name__ == '__main__': SF.main()
