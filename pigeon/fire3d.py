# 3D bonfire solver (numba): advection (MacCormack-lite), buoyancy, vorticity confinement, combustion, Poisson by DCT.
# The volume is ray-marched to camera-facing pictures: heat (what glows) and smoke, so Cycles only draws cards: fast and noise free.
# python3 fire3d.py OUT.npz [frames] [seed] [n]      -> heat uint8 [frames, H, W], smoke uint8 [frames, H, W]
import numpy as np, sys, math
from numba import njit, prange
from scipy.fft import dctn, idctn
from scipy.ndimage import gaussian_filter, zoom
F = np.float32; import os; SRC, COOL, BUO = (float(os.environ.get(k, d)) for k, d in (("SRC", .33), ("COOL", .024), ("BUO", .52)))
@njit(parallel=True, fastmath=True, cache=True)
def adv(q, u, v, w, dec):
    X, Y, Z = q.shape; o = np.empty_like(q)
    for i in prange(X):
        for j in range(Y):
            for k in range(Z):
                x = i - u[i, j, k]; y = j - v[i, j, k]; z = k - w[i, j, k]
                x = min(max(x, 0.), X - 1.001); y = min(max(y, 0.), Y - 1.001); z = min(max(z, 0.), Z - 1.001)
                a = int(x); b = int(y); c = int(z); fx = x - a; fy = y - b; fz = z - c
                o[i, j, k] = dec * ((((q[a, b, c] * (1 - fx) + q[a + 1, b, c] * fx) * (1 - fy) + (q[a, b + 1, c] * (1 - fx) + q[a + 1, b + 1, c] * fx) * fy) * (1 - fz)) + (((q[a, b, c + 1] * (1 - fx) + q[a + 1, b, c + 1] * fx) * (1 - fy) + (q[a, b + 1, c + 1] * (1 - fx) + q[a + 1, b + 1, c + 1] * fx) * fy) * fz))
    return o
def mac(q, u, v, w):                                              # second order: keeps the thin sheets sharp
    f = adv(q, u, v, w, 1.0); b = adv(f, -u, -v, -w, 1.0); r = f + .5 * (q - b); return np.clip(r, np.minimum(f, f * .8), f * 1.06 + .01).astype(F)
def grad(a): return np.gradient(a)
def run(n=72, N=120, seed=1, warm=55, sub=2, lean=0.0, ramp=0):
    g = np.random.default_rng(seed); X, Y, Z = n, n, int(n * 1.9); u, v, w, T, S = (np.zeros((X, Y, Z), F) for _ in range(5))
    k = [2 - 2 * np.cos(np.pi * np.arange(m) / m) for m in (X, Y, Z)]; K = (k[0][:, None, None] + k[1][None, :, None] + k[2][None, None]).astype(F); K[0, 0, 0] = 1
    x, y, z = np.meshgrid(np.arange(X, dtype=F), np.arange(Y, dtype=F), np.arange(Z, dtype=F), indexing='ij'); H, K2 = [], []
    sp = [(X / 2 + n * .21 * math.sqrt(i / 14) * math.cos(i * 2.4), Y / 2 + n * .21 * math.sqrt(i / 14) * math.sin(i * 2.4), n * g.uniform(.05, .13), n * g.uniform(.026, .046), g.uniform(0, 6.3), g.uniform(4, 9)) for i in range(14)]
    B = [np.exp(-((x - a) ** 2 + (y - b) ** 2 + ((z - c) * .8) ** 2) / r ** 2).astype(F) for a, b, c, r, _, _ in sp]
    for f in range((N + warm) * sub):
        t = f / sub / 30; src = sum(B[i] * max(.12, .62 + .38 * math.sin(q[5] * t + q[4]) + .22 * math.sin(2.3 * q[5] * t)) for i, q in enumerate(sp))
        if ramp: src = src * min(1.25, max(0, (t * 30 - 2) / ramp)) ** 1.3
        T = np.minimum(T + src * SRC, 1.3).astype(F); S = np.minimum(S + src * .10 + .012 * (T > .05) * (T < .4), 1.0).astype(F)
        w += T * (BUO * n / 72); u += lean * T * .03
        dux, duy, duz = grad(u); dvx, dvy, dvz = grad(v); dwx, dwy, dwz = grad(w); cx, cy, cz = dwy - dvz, duz - dwx, dvx - duy; m = np.sqrt(cx * cx + cy * cy + cz * cz); nx, ny, nz = grad(m); l = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-5; nx /= l; ny /= l; nz /= l; e = .34
        u += e * (ny * cz - nz * cy); v += e * (nz * cx - nx * cz); w += e * (nx * cy - ny * cx)
        s = [zoom(g.normal(size=(7, 7, 13)), (X / 7, Y / 7, Z / 13), order=1).astype(F)[:X, :Y, :Z] for _ in range(2)]; u += s[0] * .10 * (T > .02); v += s[1] * .10 * (T > .02)
        w[:, :, 0] = np.maximum(0, w[:, :, 0]); u[:, :, 0] *= .5; v[:, :, 0] *= .5
        d = grad(u)[0] + grad(v)[1] + grad(w)[2] - T * .035        # hot gas expands
        p = idctn(dctn(-d, norm='ortho', workers=4) / K, norm='ortho', workers=4).astype(F); gx, gy, gz = grad(p); u -= gx; v -= gy; w -= gz
        lim = 5.5 * n / 72; u, v, w = (np.clip(q, -lim, lim) for q in (u, v, w)); a, b, c = u.copy(), v.copy(), w.copy(); u, v, w = adv(a, a, b, c, .985), adv(b, a, b, c, .985), adv(c, a, b, c, .985); T = mac(T, a, b, c); S = adv(S, a, b, c, .992)
        T = np.maximum(0, T - COOL * (.6 + .8 * z / Z) - .035 * T ** 2).astype(F); T[:, :, -3:] = 0
        if f % sub == 0 and f >= warm * sub:
            # march along y: emission grows steeply with heat, a little self absorption keeps the depth
            e_ = np.clip(T, 0, 1.2) ** 1.5 * (.10 + np.exp(-(T / .55) ** 3)) * 2.2; tr = np.exp(-np.cumsum(e_, 1) * .30 * 72 / n); h = (e_ * tr).sum(1) * 72 / n; H.append(h.T[::-1].astype(F)); K2.append((S * np.exp(-np.cumsum(S, 1) * .05)).sum(1).T[::-1].astype(F) * 72 / n)
    return np.array(H), np.array(K2)
if __name__ == '__main__':
    import time; t = time.time(); N = int(sys.argv[2]) if len(sys.argv) > 2 else 24; IG = int(os.environ.get('IGNITE', 0)); h, s = run(int(sys.argv[4]) if len(sys.argv) > 4 else 56, N, int(sys.argv[3]) if len(sys.argv) > 3 else 1, warm=0 if IG else 55, ramp=IG); print(h.shape, h.max(), np.percentile(h, 99), s.max(), f'{time.time() - t:.0f}s')
    np.savez_compressed(sys.argv[1], heat=(np.clip(h / 3.4, 0, 1) ** .5 * 255).astype(np.uint8), smoke=(np.clip(s / 14, 0, 1) * 255).astype(np.uint8))
