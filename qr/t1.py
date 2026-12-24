import sys; from base import *; import time
class A:
    def __init__(s):
        world.table(); lights(); parcel(); s.L = Label(); face(s.L.root, (0, -.06, 15.2)); s.L.root.rotation_euler; s.h = Pinch(); 
    def frame(s, f):
        M_ = Matrix.Translation((1.2, -1.6, 3.6)) @ Matrix.Translation((8.5, -8.5, 0)) @ Euler((math.radians(-38), math.radians(-40), math.radians(-6))).to_matrix().to_4x4() @ Matrix.Translation((-8.5, 8.5, 0)); s.L.rip(f, M_, curl=.6)
        p = s.L.root.matrix_world @ (M_ @ Vector((7.6, -7.6, 0))); s.h.pose(p, (-.55, .25, .45), (.55, -.70, .45))
s = begin(A, int(sys.argv[2]), int(sys.argv[3]))
for i, (f, K) in enumerate(((9, (V(10, -34, 15), V(1, 0, 12.5), 50)), (30, (V(-9, -48, 21), V(0, 0, 13), 50)))):
    if len(sys.argv) > 4 and str(i) not in sys.argv[4]: continue
    s.frame(f); cam([(0, *K)], 0); t = time.time(); look.render(f'{sys.argv[1]}_{i}.png'); print(time.time() - t)
