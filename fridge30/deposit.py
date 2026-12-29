"""a pile of cutlets built the way a real pile is: one cutlet at a time is laid on top of what is already there.
each one tilts to the surface under it, bends (4x4 lattice) to follow it and is lifted until it touches without sinking in,
then the pile surface is raised by its top. cutlets on too steep a spot slide down until they rest. no gaps, nothing floats.
writes heap_sim.npz: T (4x4 pose, relative to the pile centre), B (which of the 6 base cutlets), D (4x4 lattice droop, + = down), top"""
import os, sys, math, numpy as np
from scipy.ndimage import grey_dilation
FD = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [FD + '/../pigeon']
from kit import fb3
src = open(FD + '/shots.py').read(); ns = dict(np=np, fb3=fb3, math=math); exec(src[src.index('_SV = {}'):src.index('def schnitzel(name')], ns)
g = np.random.default_rng(int(os.environ.get('SEED', 7))); N = int(os.environ.get('N', 520)); R0, H0 = .85, .50
E = 1.1; n = 221; X = np.linspace(-E, E, n); dx = X[1] - X[0]; XX, YY = np.meshgrid(X, X, indexing='ij'); RR = np.hypot(XX, YY)
H = np.where(RR < R0, -.01 + H0 * (1 - np.clip(RR / R0, 0, 1) ** 1.6), 0.0)                                   # hidden core under the cutlets
def samp(F, x, y):                                                   # bilinear sample of a grid field
    i = np.clip((x + E) / dx, 0, n - 1.001); j = np.clip((y + E) / dx, 0, n - 1.001); i0, j0 = i.astype(int), j.astype(int); fi, fj = i - i0, j - j0
    return F[i0, j0] * (1 - fi) * (1 - fj) + F[i0 + 1, j0] * fi * (1 - fj) + F[i0, j0 + 1] * (1 - fi) * fj + F[i0 + 1, j0 + 1] * fi * fj
BS = []                                                              # per base cutlet: sample points (local x, y), bottom z, top z, lattice point grid
for i in range(6):
    v = ns['schnv'](40 + i)[0]; lo, hi = v.min(0), v.max(0); gx = np.linspace(lo[0], hi[0], 26); gy = np.linspace(lo[1], hi[1], 22); bot = np.full((26, 22), np.nan); top = np.full((26, 22), np.nan)
    ii = np.clip(np.searchsorted(gx, v[:, 0]) - 1, 0, 25); jj = np.clip(np.searchsorted(gy, v[:, 1]) - 1, 0, 21)
    for a, b, z in zip(ii, jj, v[:, 2]):
        bot[a, b] = z if np.isnan(bot[a, b]) else min(bot[a, b], z); top[a, b] = z if np.isnan(top[a, b]) else max(top[a, b], z)
    m = ~np.isnan(bot); A, Bb = np.meshgrid(gx, gy, indexing='ij'); ce = (hi + lo) / 2; sz = (hi - lo) * 1.18
    LP = np.array([[ce[0] + (u / 3 - .5) * sz[0], ce[1] + (w / 3 - .5) * sz[1]] for u in range(4) for w in range(4)])
    BS.append((A[m], Bb[m], bot[m], top[m], LP))
def lat_w(P, LP):                                                    # weights of each sample point on the 4x4 lattice (bilinear in lattice cells; close to the cardinal lattice)
    lx, ly = LP[:, 0].reshape(4, 4)[:, 0], LP[:, 1].reshape(4, 4)[0]; u = np.clip((P[:, 0] - lx[0]) / (lx[1] - lx[0]), 0, 2.999); w = np.clip((P[:, 1] - ly[0]) / (ly[1] - ly[0]), 0, 2.999)
    u0, w0 = u.astype(int), w.astype(int); fu, fw = u - u0, w - w0; W = np.zeros((len(P), 16))
    for du, dw, ww in ((0, 0, (1 - fu) * (1 - fw)), (1, 0, fu * (1 - fw)), (0, 1, (1 - fu) * fw), (1, 1, fu * fw)): W[np.arange(len(P)), (u0 + du) * 4 + (w0 + dw)] += ww
    return W
WS = [lat_w(np.c_[b[0], b[1]], b[4]) for b in BS]
T, Bk, D = [], [], []
def rot(nrm, yaw):
    z = nrm / np.linalg.norm(nrm); x = np.array([math.cos(yaw), math.sin(yaw), 0]); x = x - z * (x @ z); x /= np.linalg.norm(x); return np.c_[x, np.cross(z, x), z]
tries = 0
while len(T) < N and tries < N * 6:
    tries += 1; r = .9 * math.sqrt(g.uniform()) ; a = g.uniform(0, 6.283)
    x0, y0 = r * math.cos(a), r * math.sin(a); k = len(T) % 6; px, py, pb, pt, LP = BS[k]; yaw = g.uniform(0, 6.283)
    for slide in range(40):
        h = .012; gxh = (samp(H, x0 + h, y0) - samp(H, x0 - h, y0)) / (2 * h); gyh = (samp(H, x0, y0 + h) - samp(H, x0, y0 - h)) / (2 * h)
        Rm = rot(np.array([-gxh, -gyh, 1.0]), yaw); P = np.c_[px, py, pb]; Wp = (Rm @ P.T).T + [x0, y0, 0]
        sup = samp(H, Wp[:, 0], Wp[:, 1]); A_ = np.c_[Wp[:, 0], Wp[:, 1], np.ones(len(Wp))]; cf = np.linalg.lstsq(A_, sup, rcond=None)[0]
        sl = math.degrees(math.atan(math.hypot(cf[0], cf[1])))
        if sl < 26: break
        d = np.array([cf[0], cf[1]]); d /= np.linalg.norm(d) + 1e-9; x0 -= .025 * d[0]; y0 -= .025 * d[1]         # too steep: slide downhill
    if math.hypot(x0, y0) > 1.02 or sl > 40: continue
    Rm = rot(np.array([-cf[0], -cf[1], 1.0]), yaw); Wp = (Rm @ np.c_[px, py, pb].T).T + [x0, y0, 0]; sup = samp(H, Wp[:, 0], Wp[:, 1])
    gap = sup - (Wp[:, 2])                                           # how far each bottom point is from the surface (+ = must go up)
    Wl = WS[k]; lift = np.linalg.lstsq(np.r_[Wl, .3 * np.eye(16)], np.r_[gap, np.zeros(16)], rcond=None)[0]   # smooth bend that follows the surface
    lift = np.clip(lift - lift.mean(), -.045, .045); res = gap - Wl @ lift; z0 = res.max() + .0008                  # then lift the whole cutlet until it just touches
    Mz = Rm.copy(); pos = np.array([x0, y0, z0]); m4 = np.eye(4); m4[:3, :3] = Rm; m4[:3, 3] = pos
    Wt = (Rm @ np.c_[px, py, pt].T).T + pos + (Wl @ lift)[:, None] * Rm[:, 2]
    ii = np.clip(np.round((Wt[:, 0] + E) / dx).astype(int), 0, n - 1); jj = np.clip(np.round((Wt[:, 1] + E) / dx).astype(int), 0, n - 1)
    S = np.full_like(H, -9.0); np.maximum.at(S, (ii, jj), Wt[:, 2]); S = grey_dilation(S, size=(3, 3)); H = np.maximum(H, S)
    T.append(m4); Bk.append(k); D.append((-lift).reshape(4, 4))
    if len(T) <= 6 or len(T) % 150 == 0: print(len(T), "xy", round(x0, 2), round(y0, 2), "sup", round(float(sup.max()), 3), "z0", round(float(z0), 3), "Hmax", round(float(H.max()), 3), "sl", round(sl, 1), flush=True)
T = np.array(T); Bk = np.array(Bk); D = np.array(D); p = T[:, :3, 3]; d = np.hypot(p[:, 0], p[:, 1] - .03)
top = float(samp(H, np.array([0.0]), np.array([.03]))[0]); print('pieces', len(T), 'tries', tries, 'pile top', round(float(H.max()), 3), 'seat', round(top, 3), 'droop', np.percentile(np.abs(D), [50, 95]).round(3))
np.savez(FD + '/heap_sim.npz', T=T, B=Bk, D=D, top=np.array(top + .01), core=np.array([R0, H0, 1.6]))
