"""after heapsim: how far each cutlet's corners hang above whatever is under them -> a 4x4 droop grid per piece (heap_sim.npz 'D'),
so the cutlet bends down onto the ones below like a soft cutlet does, instead of staying a stiff plate"""
import os, sys, math, numpy as np
FD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [FD + '/../pigeon']
from kit import fb3
from scipy.spatial import ConvexHull
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
src = open(FD + '/shots.py').read(); ns = dict(np=np, fb3=fb3, math=math); exec(src[src.index('_SV = {}'):src.index('def schnitzel(name')], ns)
q = np.load(FD + '/heap_sim.npz'); T, B = q['T'], q['B']
P = []; EX = []
for i in range(6):
    v = ns['schnv'](40 + i)[0]; EX.append((v[:, 0].min(), v[:, 0].max(), v[:, 1].min(), v[:, 1].max(), v[:, 2].min())); w = v[::40]; h = ConvexHull(w); P.append((w, h.simplices))
V = []; F = []; own = []
for j, (m, k) in enumerate(zip(T, B)):
    w, s = P[int(k)]; W = (m[:3, :3] @ w.T).T + m[:3, 3]; F += (s + len(V)).tolist(); own += [j] * len(s); V += W.tolist()
r0, h0 = .855, .58; a = np.linspace(0, 6.2832, 97)[:-1]; uu = np.linspace(0, 1, 33); base = len(V)
V += [(r0 * u * math.cos(t), r0 * u * math.sin(t), -.01 + h0 * (1 - u ** 1.25)) for u in uu for t in a]
for i in range(len(uu) - 1):
    for jj in range(96): F.append((base + i * 96 + jj, base + i * 96 + (jj + 1) % 96, base + (i + 1) * 96 + (jj + 1) % 96)); F.append((base + i * 96 + jj, base + (i + 1) * 96 + (jj + 1) % 96, base + (i + 1) * 96 + jj)); own += [-1, -1]
V += [(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)]; F += [(len(V) - 4, len(V) - 3, len(V) - 2), (len(V) - 4, len(V) - 2, len(V) - 1)]; own += [-1, -1]
bvh = BVHTree.FromPolygons([Vector(x) for x in V], F); own = np.array(own)
G = np.linspace(-1, 1, 4); D = np.zeros((len(T), 4, 4))
for j, (m, k) in enumerate(zip(T, B)):
    x0, x1, y0, y1, zb = EX[int(k)]; M_ = Matrix(m.tolist())
    for iu, gu in enumerate(G):
        for iv, gv in enumerate(G):
            lp = Vector(((x0 + x1) / 2 + gu * (x1 - x0) / 2 * .85, (y0 + y1) / 2 + gv * (y1 - y0) / 2 * .85, zb)); p = M_ @ lp; o = p.copy(); d = 0
            for _ in range(6):                                              # skip the cutlet's own hull
                hit = bvh.ray_cast(o, Vector((0, 0, -1)), .3)
                if hit[0] is None: d = .3; break
                if own[hit[2]] == j: o = hit[0] + Vector((0, 0, -1e-4)); continue
                d = (p - hit[0]).length; break
            D[j, iu, iv] = min(max(d - .002, 0), .05)
print('droop pct', np.percentile(D.max((1, 2)), [10, 50, 90]).round(3), 'pieces >6mm', (D.max((1, 2)) > .006).sum(), 'of', len(T))
np.savez(FD + '/heap_sim.npz', T=T, B=B, top=q['top'], D=D)
