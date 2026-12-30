# story: the flamingo's "knee".  python3 flam.py OUT.png WIDTH SAMPLES
import os, sys, json; D2 = os.path.dirname(os.path.abspath(__file__)); R1 = os.path.dirname(D2); sys.path.insert(0, R1 + '/flamingo'); os.chdir(R1 + '/flamingo')
import importlib.util; sp_ = importlib.util.spec_from_file_location('flfilm', R1 + '/flamingo/film.py'); FF = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(FF); from bpy_extras.object_utils import world_to_camera_view as w2c
g_ = FF.__dict__; globals().update({k: v for k, v in g_.items() if not k.startswith('__')})
class s1(Studio):
    def build(s):
        studio((.50, .52, .70), .38); m = D.materials.new('paperwall'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.060, .028, .36, 1); b.inputs['Roughness'].default_value = .92; b.inputs['Specular IOR Level'].default_value = .1
        r, Y0 = .8, 1.7; P = [(-4, 0), (Y0 - r, 0)] + [(Y0 - r + r * math.sin(a), r - r * math.cos(a)) for a in np.linspace(0, math.pi / 2, 24)[1:]] + [(Y0, 7)]; me = D.meshes.new('wall'); v = [(x, y, z) for y, z in P for x in (-6, 6)]; me.from_pydata(v, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(P) - 1)]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(m); look.S.collection.objects.link(D.objects.new('wall', me))
        s.fl = Flamingo('hero', 1.25, 1); s.fl.put((0, 0, 0), -14); s.fl.neck('look', 'up', .55); setpk(1.0, 0.0)
        area((-1.3, -1.5, 2.3), (0, 0, .8), .9, 105, (1.0, .92, .82)); area((1.8, -1.2, 1.0), (0, 0, .7), 1.6, 26, (.75, .82, 1.0)); area((.9, 1.3, 2.1), (0, 0, .9), .8, 80, (1, .75, .80))
    def frame(s): kcam([(0, V(.09, -3.6, 1.05), V(.21, 0, 1.017), 47), (1, V(.09, -3.6, 1.05), V(.21, 0, 1.017), 47)], 0, focus=(0, 0, .8), fstop=9, shake=0)
O, WD, SMP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); Shot.WD, Shot.SMP = WD, SMP; sh = s1(); sh.frame(); bpy.context.view_layer.update(); cam_ = look.S.camera; P = {n: [round(float(q), 4) for q in w2c(look.S, cam_, Vector(sh.fl.world(p)))[:2]] for n, p in dict(ankL=(-.045, .062, -.47), ankR=(-.045, -.062, -.47), hip=(.02, -.055, -.09), foot=(-.005, -.06, -.86)).items()}; json.dump(P, open(O + '.json', 'w')); print(P); render(O)
