"""a pile of cutlets laid like a real heap on a platter: layer on layer over a hidden mound, each cutlet lying on the one under it,
overlapping its neighbours like roof tiles, tilted to the slope it lies on, a small random tilt and turn. nothing stands on edge, no gaps.
writes heap_sim.npz: T (4x4 pose, relative to the pile centre), B (base cutlet), D (4x4 bend, + = down), top, core"""
import os, sys, math, numpy as np
FD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [FD + '/../pigeon']
from kit import fb3
src = open(FD + '/shots.py').read(); ns = dict(np=np, fb3=fb3, math=math); exec(src[src.index('_SV = {}'):src.index('def schnitzel(name')], ns)
g = np.random.default_rng(int(os.environ.get('SEED', 5))); R0, H0, PW = .86, .52, 1.7; LAY, TH, SP = 3, .032, .118
surf = lambda x, y: -.01 + H0 * (1 - np.clip(np.hypot(x, y) / R0, 0, 1) ** PW)
EXB = [ns['schnv'](40 + i)[0].min(0) for i in range(6)]
T, Bk, D = [], [], []
def rot(nrm, yaw):
    z = nrm / np.linalg.norm(nrm); x = np.array([math.cos(yaw), math.sin(yaw), 0]); x = x - z * (x @ z); x /= np.linalg.norm(x); return np.c_[x, np.cross(z, x), z]
for L in range(LAY):
    ox, oy = g.uniform(0, SP, 2); rr = R0 + .10 - .05 * L
    for iy in range(-12, 13):
        for ix in range(-12, 13):
            x = ox + (ix + .5 * (iy % 2)) * SP + g.uniform(-.02, .02); y = oy + iy * SP * .866 + g.uniform(-.02, .02); r = math.hypot(x, y)
            if r > rr: continue
            e = .01; gx = (surf(x + e, y) - surf(x - e, y)) / (2 * e); gy = (surf(x, y + e) - surf(x, y - e)) / (2 * e)
            nrm = np.array([-gx, -gy, 1.0]); nrm /= np.linalg.norm(nrm); jit = np.array([g.normal(0, .12), g.normal(0, .12), 0]); nrm = nrm + jit; nrm /= np.linalg.norm(nrm)
            k = len(T) % 6; Rm = rot(nrm, g.uniform(0, 6.283)); zb = EXB[k][2]
            base = surf(x, y) if r < R0 else surf(R0 * x / r, R0 * y / r) * 0 + max(0, .02 * (rr - r) / .1)
            pos = np.array([x, y, base + L * TH + g.uniform(0, .018)]) - Rm[:, 2] * zb * .85    # bottom just on the layer below (the crumb crust squashes a little)
            m4 = np.eye(4); m4[:3, :3] = Rm; m4[:3, 3] = pos; T.append(m4); Bk.append(k)
            hang = max(0, (r - (R0 - .12)) / .2) * .03                               # cutlets at the rim hang down over the edge
            d = np.zeros((4, 4))
            if hang > 0:
                out = np.array([x, y]) / (r + 1e-9); lx = Rm[:2, 0] @ out; ly = Rm[:2, 1] @ out                # outward direction in the cutlet's own frame
                for u in range(4):
                    for w in range(4): d[u, w] = hang * max(0, ((u / 3 - .5) * lx + (w / 3 - .5) * ly) * 2) ** 1.5
            D.append(d)
T = np.array(T); Bk = np.array(Bk); D = np.array(D); p = T[:, :3, 3]; dd = np.hypot(p[:, 0], p[:, 1] - .03)
top = float(p[dd < .14, 2].max()) + .03; print('pieces', len(T), 'per layer', [int((np.arange(len(T)) < 0).sum())], 'top near seat', round(top, 3))
np.savez(FD + '/heap_sim.npz', T=T, B=Bk, D=D, top=np.array(top), core=np.array([R0, H0, PW]))
