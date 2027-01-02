# real fluid simulation of fire and smoke, then pictures with transparency.  python3 pyro.py blast|launch OUTDIR [N] [frames] [seed]
import sys, os, numpy as np, time; from numba import njit, prange; from scipy import fft as F; from scipy.ndimage import gaussian_filter as GF, zoom
from PIL import Image
@njit(parallel=True, fastmath=True, cache=True)
def adv(q, u, v, w, dt):
    nx, ny, nz = q.shape; o = np.empty_like(q)
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                x = min(max(i - dt * u[i, j, k], 0.), nx - 1.001); y = min(max(j - dt * v[i, j, k], 0.), ny - 1.001); z = min(max(k - dt * w[i, j, k], 0.), nz - 1.001); a, b, c = int(x), int(y), int(z); fx, fy, fz = x - a, y - b, z - c
                o[i, j, k] = (((q[a, b, c] * (1 - fx) + q[a + 1, b, c] * fx) * (1 - fy) + (q[a, b + 1, c] * (1 - fx) + q[a + 1, b + 1, c] * fx) * fy) * (1 - fz) + ((q[a, b, c + 1] * (1 - fx) + q[a + 1, b, c + 1] * fx) * (1 - fy) + (q[a, b + 1, c + 1] * (1 - fx) + q[a + 1, b + 1, c + 1] * fx) * fy) * fz)
    return o
def mac(q, u, v, w, dt):          # sharper: back and forth error correction
    a = adv(q, u, v, w, dt); b = adv(a, u, v, w, -dt); o = a + .5 * (q - b); lo, hi = a * .86 - 1e-3, a * 1.14 + 1e-3; return np.clip(o, np.minimum(lo, hi), np.maximum(lo, hi))
@njit(parallel=True, fastmath=True, cache=True)
def confine(u, v, w, e):
    nx, ny, nz = u.shape; X, Y, Z, M = np.zeros_like(u), np.zeros_like(u), np.zeros_like(u), np.zeros_like(u)
    for i in prange(1, nx - 1):
        for j in range(1, ny - 1):
            for k in range(1, nz - 1): X[i, j, k] = .5 * (w[i, j + 1, k] - w[i, j - 1, k] - v[i, j, k + 1] + v[i, j, k - 1]); Y[i, j, k] = .5 * (u[i, j, k + 1] - u[i, j, k - 1] - w[i + 1, j, k] + w[i - 1, j, k]); Z[i, j, k] = .5 * (v[i + 1, j, k] - v[i - 1, j, k] - u[i, j + 1, k] + u[i, j - 1, k]); M[i, j, k] = np.sqrt(X[i, j, k] ** 2 + Y[i, j, k] ** 2 + Z[i, j, k] ** 2)
    for i in prange(2, nx - 2):
        for j in range(2, ny - 2):
            for k in range(2, nz - 2): a, b, c = M[i + 1, j, k] - M[i - 1, j, k], M[i, j + 1, k] - M[i, j - 1, k], M[i, j, k + 1] - M[i, j, k - 1]; L = np.sqrt(a * a + b * b + c * c) + 1e-4; a, b, c = a / L, b / L, c / L; u[i, j, k] += e * (b * Z[i, j, k] - c * Y[i, j, k]); v[i, j, k] += e * (c * X[i, j, k] - a * Z[i, j, k]); w[i, j, k] += e * (a * Y[i, j, k] - b * X[i, j, k])
def noise(sh, s, g): n = GF(g.normal(size=sh).astype(np.float32), s, mode='wrap'); return n / n.std()
class Sim:
    def __init__(s, sh): s.sh = sh; s.u, s.v, s.w, s.d, s.T = (np.zeros(sh, np.float32) for _ in range(5)); k = [2 * np.pi * F.fftfreq(n).astype(np.float32) for n in sh[:2]] + [2 * np.pi * F.rfftfreq(sh[2]).astype(np.float32)]; s.K = np.meshgrid(*k, indexing='ij', sparse=True); s.K = [np.sin(q).astype(np.float32) for q in s.K]; s.k2 = sum(q * q for q in s.K); s.k2[s.k2 < 1e-6] = 1
    def project(s, src=None):
        U = [F.rfftn(q, workers=2) for q in (s.u, s.v, s.w)]; dv = sum(1j * k * q for k, q in zip(s.K, U)); dv = dv - F.rfftn(src, workers=2) if src is not None else dv; p = -dv / s.k2; p[0, 0, 0] = 0
        s.u, s.v, s.w = (F.irfftn(q - 1j * k * p, s.sh, workers=2).astype(np.float32) for k, q in zip(s.K, U))
    def step(s, dt, buoy, cool, diss, conf, src=None):
        confine(s.u, s.v, s.w, np.float32(conf)); s.w += dt * buoy * s.T - dt * .10 * buoy * np.minimum(s.d, 2); s.project(src); u, v, w = s.u, s.v, s.w; s.d, s.T = mac(s.d, u, v, w, dt), mac(s.T, u, v, w, dt); s.u, s.v, s.w = (adv(q, u, v, w, dt) for q in (u, v, w)); s.T = np.maximum(0, s.T * (1 - cool * dt) - .5 * cool * dt * s.T ** 2); s.d = np.maximum(0, s.d * (1 - diss * dt))
def bb(T):          # glow colour of burning gas
    x = np.clip(T, 0, 2.5)[..., None]; return np.concatenate([1.0 * x ** 1.9, .30 * x ** 2.9, .045 * x ** 4.3], -1)
def picture(d, T, k=.22, size=3, warm=(1.35, 1.0, .74), cool=(.20, .27, .42), fire=7.):
    """look along y. light: warm from the left, cold sky from above, fire from inside"""
    d = np.maximum(0, d); sl = np.exp(-.55 * k * np.cumsum(d, 0)); st = np.exp(-.42 * k * np.cumsum(d[:, :, ::-1], 2)[:, :, ::-1]); gl = GF(bb(T)[..., 0], 7) ; a = 1 - np.exp(-k * d); tr = np.concatenate([np.ones_like(a[:, :1]), np.cumprod(1 - a, 1)[:, :-1]], 1); W = tr * a; al = W.sum(1); alb = np.array([.50, .47, .44])
    L = (sl[..., None] * np.array(warm) * 1.0 + st[..., None] * np.array(cool) * 1.3 + .045 + np.minimum(gl, 1.5)[..., None] * np.array([1.5, .55, .15])) * alb; S = (W[..., None] * L).sum(1); E = (tr[..., None] * bb(T)).sum(1) * fire * .034
    out = [zoom(np.flip(np.swapaxes(q, 0, 1), 0), (size, size, 1), order=3) for q in (S, E, al[..., None])]; return [np.maximum(0, q) for q in out]
def save(f, S, E, A): A = np.clip(A, 0, 1); C = np.where(A > .004, S / np.maximum(A, .004), 0); Image.fromarray((np.concatenate([np.clip(C, 0, 1) ** (1 / 2.2), A], -1) * 255).astype(np.uint8)).save(f + '.png'); Image.fromarray((np.clip(E / 8, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(f + 'e.jpg', quality=93)
if __name__ == '__main__':
    kind, O = sys.argv[1], sys.argv[2]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 160; NF = int(sys.argv[4]) if len(sys.argv) > 4 else 90; g = np.random.default_rng(int(sys.argv[5]) if len(sys.argv) > 5 else 3); os.makedirs(O, exist_ok=True); t0 = time.time()
    if kind == 'blast':
        s = Sim((n, n, n)); X, Y, Z = np.meshgrid(*[np.arange(n, dtype=np.float32) - n / 2 + .5] * 3, indexing='ij', sparse=True); R = n * .075; r = np.sqrt(X * X + Y * Y + (Z + n * .02) ** 2); nn = noise(s.sh, n / 26, g); n2 = noise(s.sh, n / 60, g); m = np.clip((R * (1 + .30 * nn + .18 * n2) - r) / (R * .16), 0, 1); s.d = (m * 2.6).astype(np.float32); s.T = (m * 2.3 * np.clip(1 + .25 * n2, .5, 1.5)).astype(np.float32); sp = n * .062; [setattr(s, a, (q / (r + 2) * np.exp(-(r / (2.3 * R)) ** 2) * sp * np.clip(1 + .5 * nn, .1, 2)).astype(np.float32)) for a, q in zip('uvw', (X, Y, Z))]
        for f in range(NF):
            for _ in range(2 if f < 14 else 1): src = (.46 * np.exp(-f / 3.6) * np.clip(s.T, 0, 1.5) * (1 + .5 * n2)).astype(np.float32); s.step(1. if f >= 14 else .5, n * .0026, .0165, .003, .36, src)
            hv = np.minimum(1, np.minimum(np.minimum(np.arange(n), np.arange(n)[::-1]) / (n * .05), 1)); e = hv[:, None, None] * hv[None, :, None] * hv[None, None, :]; s.d *= e; s.T *= e; save(f'{O}/b{f:03d}', *picture(s.d, s.T, 24. / n)); f % 10 == 0 and print(f, round(time.time() - t0), 's', flush=True)
    else:          # a rocket leaves: hot jet hits the ground, spreads, and a column grows under it
        nx, nz = n, int(n * 1.75); s = Sim((nx, nx, nz)); X, Y, Z = np.meshgrid(np.arange(nx, dtype=np.float32) - nx / 2 + .5, np.arange(nx, dtype=np.float32) - nx / 2 + .5, np.arange(nz, dtype=np.float32), indexing='ij', sparse=True); r2 = X * X + Y * Y; gz = 5; m = nx / 20.          # voxels per metre
        for f in range(NF):
            t = f / 30; h = (1.4 + 3 * t + 15 * t * t); z0 = gz + h * m; n2 = noise(s.sh, 1.6, g)
            for q in range(2):
                zz = z0 - (.5 - q * .5) * (3 + 30 * t) / 30 * m; lo = z0 - (3 + 30 * t) / 30 * m * 1.2 - 2.2 * m; col = np.exp(-r2 / (.42 * m) ** 2) * (Z < zz) * (Z > lo); s.d += (col * .9 * np.clip(1 + .8 * n2, 0, 3)).astype(np.float32); s.T += (col * .9).astype(np.float32); s.T = np.minimum(s.T, 2.2); s.w -= (col * 2.6 * m).astype(np.float32) * (.95 if t < .7 else .22); s.u += (col * n2 * .9).astype(np.float32); s.v += (col * np.roll(n2, 7, 0) * .9).astype(np.float32); s.w[:, :, :gz] = 0; s.step(.5, .25, .085, .0035, .30, None); s.w[:, :, :gz] = np.maximum(0, s.w[:, :, :gz]); s.d[:, :, :gz - 1] = 0; s.T[:, :, :gz - 1] = 0
            hv = np.minimum(1, np.minimum(np.arange(nx), np.arange(nx)[::-1]) / (nx * .05)); s.d *= hv[:, None, None] * hv[None, :, None]; save(f'{O}/l{f:03d}', *picture(s.d, s.T, 30. / nx)); f % 10 == 0 and print(f, round(time.time() - t0), 's', flush=True)
    print('done', round(time.time() - t0))
