# 2D fire: semi-Lagrangian smoke solver with buoyancy, vorticity confinement and cooling. Output: fire.npz (heat uint8 [n,H,W]), smoke
# python3 firesim.py OUT.npz seed frames
import numpy as np, sys
from scipy.ndimage import map_coordinates, gaussian_filter
from scipy.fft import dctn, idctn
def sim(seed, n, W=192, H=320, warm=70, sub=3):
    g = np.random.default_rng(seed); u = np.zeros((H, W)); v = np.zeros((H, W)); T = np.zeros((H, W)); S = np.zeros((H, W))           # row 0 = ground, v up
    Y, X = np.mgrid[0:H, 0:W].astype(float); k = 2 - 2 * np.cos(np.pi * np.arange(W) / W); l = 2 - 2 * np.cos(np.pi * np.arange(H) / H); K = k[None] + l[:, None]; K[0, 0] = 1
    ph = g.uniform(0, 6.3, (9, 3)); out, smk = [], []; adv = lambda q, a, b: map_coordinates(q, [Y - b, X - a], order=1, mode='constant')
    for f in range((n + warm) * sub):
        t = f / sub / 30
        src = np.zeros((H, W)); cx = W / 2
        for i in range(9):                                   # flickering tongues along the wood
            x0 = cx + (i - 4) * W * .058 + 3 * np.sin(5 * t + ph[i, 0]); a = .55 + .45 * np.sin((3.1 + i * .7) * t + ph[i, 1]) * np.sin(7.3 * t + ph[i, 2]); w = W * .045
            src += a * (1 - .55 * (abs(i - 4) / 4) ** 2) * np.exp(-((X - x0) / w) ** 2 - ((Y - 9) / 7) ** 2)
        T = np.clip(T + src * .42, 0, 1.25); S = np.clip(S + src * .05, 0, 1)
        v += T * .30 - S * .004; u += .02 * np.sin(1.1 * t) * T
        c = np.gradient(v, axis=1) - np.gradient(u, axis=0); m = np.abs(c); gy, gx = np.gradient(gaussian_filter(m, 1)); L = np.hypot(gx, gy) + 1e-5; e = .32
        u += e * (gy / L) * c; v -= e * (gx / L) * c
        u += g.normal(size=(H // 16 + 1, W // 16 + 1)).repeat(16, 0).repeat(16, 1)[:H, :W] * .05 * T
        d = np.zeros((H, W)); d[:, 1:-1] += (u[:, 2:] - u[:, :-2]) / 2; d[1:-1] += (v[2:] - v[:-2]) / 2
        p = idctn(dctn(-d, norm='ortho') / K, norm='ortho'); p -= p.mean(); gy, gx = np.gradient(p); u -= gx; v -= gy
        u[:, :2] = u[:, -2:] = 0; v[:2] = 0
        a, b = u.copy(), v.copy(); u = adv(u, a, b) * .996; v = adv(v, a, b) * .996; T = adv(T, a, b); S = adv(S, a, b) * .995
        T = np.maximum(0, T - .0085 - .016 * T * (T < .55) - .010 * (Y / H))
        if f % sub == 0 and f >= warm * sub: out.append((np.clip(T, 0, 1) * 255).astype(np.uint8)); smk.append((np.clip(S * 1.4, 0, 1) * 255).astype(np.uint8))
    return np.array(out), np.array(smk)
if __name__ == '__main__':
    o, s = sim(int(sys.argv[2]), int(sys.argv[3])); np.savez_compressed(sys.argv[1], heat=o, smoke=s[:, ::2, ::2]); print(o.shape, o.mean(), o.max())
