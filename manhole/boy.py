# the boy who sits in the sewer (manhole film): black T-shirt, black trousers, black baseball cap, hands clasped between his knees.
# python3 boy.py OUT.blend [W SMP PREVIEW.png]   needs: people library (HLIB), pigeon-assets unpacked into pigeon/
import sys, os, math; H = os.path.dirname(os.path.abspath(__file__)); sys.argv, AR = [sys.argv[0]], sys.argv[1:]; sys.path[:0] = [H + '/../pen', H + '/../pigeon']
import kid as K; from kid import *
SEAT = .43
def cap(g):
    """plain black baseball cap: six panels, seams, eyelets, button and a curved bill (from the school film), carried by the head"""
    rig = g.rig; pb = rig.pose.bones['head']; mw = rig.matrix_world; h = mw @ pb.head; t = mw @ pb.tail; up = (t - h).normalized(); L = (t - h).length; hm = (mw @ pb.matrix).to_3x3().normalized(); fw0 = -hm.col[2].normalized() if hm.col[2].y > 0 else hm.col[2].normalized(); fw0 = (fw0 - up * fw0.dot(up)).normalized(); sd0 = up.cross(fw0).normalized(); new = []
    m, n = look.new('capblack'); o_ = n('ShaderNodeTexCoord').outputs['Object']; f = n.noise(o_, 900, 4, .6); q = n.noise(o_, 24, 4, .6); b = n('ShaderNodeBsdfPrincipled', i={'Roughness': .95, 'Specular IOR Level': .2}); n.link(n.mix(f, (.010, .010, .011), n.mix(q, (.026, .026, .028), (.042, .041, .042))), b.inputs['Base Color']); bp = n('ShaderNodeBump', i={'Strength': .6, 'Distance': .0006}); n.link(f, bp.inputs['Height']); n.link(bp.outputs[0], b.inputs['Normal']); out(n, b.outputs[0], False)
    def lk(o): link(o); new.append(o)
    def sweep(p, r, *a): cu = D.curves.new('sw', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3; s = cu.splines.new('POLY'); s.points.add(len(p) - 1); [setattr(k, 'co', (*x, 1)) for k, x in zip(s.points, p)]; o = D.objects.new('sw', cu); cu.materials.append(m); lk(o)
    def put(o, mt): o.data.materials.append(mt); new.append(o)
    src = open(H + '/cap_src.txt').read(); import textwrap; exec(textwrap.dedent(src), dict(bpy=bpy, bmesh=__import__('bmesh'), math=math, os=os, Vector=Vector, Matrix=Matrix, h=h, up=up, L=L, fw0=fw0, sd0=sd0, link=lk, sweep=sweep, put=put, nmat=lambda *a, **k: m, simple=lambda *a, **k: m))
    e = link(D.objects.new('cap', None)); e.parent = rig; e.parent_type = 'BONE'; e.parent_bone = 'head'; bpy.context.view_layer.update()
    B0 = h + up * (.44 * L) + fw0 * (.05 * L); upc = (up * math.cos(.14) - fw0 * math.sin(.14)).normalized()
    for o in rig.children_recursive:          # no hair through the cloth: strands that start or pass above the rim are cut away
        if o.type == 'CURVES' and not o.hide_render and 'brow' not in o.name:
            a = o.data; n_ = len(a.points); p_ = np.empty(n_ * 3, np.float32); a.attributes['position'].data.foreach_get('vector', p_); W_ = np.array(o.matrix_world); q_ = p_.reshape(-1, 3) @ W_[:3, :3].T + W_[:3, 3]; hi = (q_ - np.array(B0)) @ np.array(upc); st = np.array([c.first_point_index for c in a.curves]); mx = np.maximum.reduceat(hi, st); bad = np.nonzero(mx > .012 * L)[0]; print('hair', o.name, len(st), 'cut', len(bad)); a.remove_curves(indices=[int(k) for k in bad])
    for o in new: w = o.matrix_world.copy(); o.parent = e; o.matrix_parent_inverse = e.matrix_world.inverted(); o.matrix_basis = w
def boy():
    b = Guy('boy', (0, 0, 0), 0); print('h', b.h); [setattr(o, 'hide_render', True) for o in b.rig.children_recursive if 'hair_strands' in o.name]
    bpy.context.view_layer.update(); cap(b); b.recolor('casualsuit', .56, top=(.020, .020, .022), bottom=(.022, .023, .028), k=.97); dress(b, 'casualsuit', .0085)
    TT = [i / 6 for i in range(20)]; dz = SEAT - (b.mw @ b.pb['pelvis'].head).z + .06
    for sd, s in (('l', 1), ('r', -1)): b.step(sd, [(0, .075 * s, -.34, 0)]); b.legs[sd][1].location = b.w((.30 * s, -1.5, .62))
    # still, bowed; at 1.0 s the head comes up and he looks straight at the viewer from under the bill
    up_ = lambda q: ease((q - .95) / .75); b.pose([(q, dict(pelvis=(6, 0, 0), spine_01=(12, 0, 0), spine_02=(10, 0, 0), spine_03=(8 + .7 * math.sin(2.2 * q), 0, 0), neck_01=(10 - 14 * up_(q), 0, 0), head=(16 - 30 * up_(q), 0, 3 * up_(q))), (0, 0, dz)) for q in TT])
    look.S.frame_set(1); kn = {q: Vector([float(x) for x in b.pt('calf_' + q)]) for q in 'lr'}; print('knees', kn, 'pelvis', b.pt('pelvis'))
    c = (kn['l'] + kn['r']) / 2 + Vector((0, .015, -.075))          # the clasped hands hang between the knees
    for sd, s in (('l', 1), ('r', -1)): b.arm(sd, [(0, tuple(c + Vector((.040 * s, .045 + .006 * s, .055))), (-.42 * s, -.62, -.70), (-.80 * s, .25, -.25), tuple(Vector(kn[sd]) + Vector((.16 * s, .20, .10))))]); b.fingers(sd, dict(index=(48, 58, 30), middle=(52, 60, 32), ring=(56, 62, 34), pinky=(58, 64, 34), thumb=(10, 14, 10)), 0)
    b.face([(0, dict(eyeBlinkLeft=.45, eyeBlinkRight=.45, browDownLeft=.15, browDownRight=.15, mouthPressLeft=.2, mouthPressRight=.2)), (1.0, dict(eyeBlinkLeft=.45, eyeBlinkRight=.45, browDownLeft=.15, browDownRight=.15, mouthPressLeft=.2, mouthPressRight=.2)), (1.65, dict(eyeBlinkLeft=.04, eyeBlinkRight=.04, browInnerUp=.12, mouthPressLeft=.15, mouthPressRight=.15))]); return b
if __name__ == '__main__':
    r = begin(int(AR[1]) if len(AR) > 1 else 300, int(AR[2]) if len(AR) > 2 else 8, .1, 0, None); b = boy()
    keep = set(bpy.data.objects); bpy.ops.file.pack_all() if len(AR) < 4 else None
    if len(AR) < 4: bpy.ops.wm.save_as_mainfile(filepath=AR[0], compress=True); print('saved', os.path.getsize(AR[0]) / 1e6)
    else:
        W = D.worlds.new('w'); W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.5, .55, .6, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .5; r.world = W; area((1.2, -1.2, 2.2), (0, 0, .7), .8, 90, (1, .9, .78)); plain('cr', (.05, .05, .055), .7, haze=False); poly('c', *box((0, .10, SEAT / 2 - .01), (.40, .34, SEAT - .02), bev=.01), 'cr')
        for i, (t, a, l) in enumerate(((.2, (.55, -1.9, 1.0), 42), (2.4, (.25, -1.5, .95), 60), (.2, (-.1, -1.2, .85), 60))): look.S.frame_set(int(1 + t * 30)); cam(V(*a), V(0, -.15, .62 if i != 1 else .85), l, focus=(0, -.2, .8), fstop=16); render(AR[3].replace('.png', f'{i}.png'))
