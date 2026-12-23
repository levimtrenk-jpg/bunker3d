# numpy signed distance helpers for organic creatures: smooth unions, marching cubes, vectorised gradient noise.
# A creature = one continuous skin (no parts poking into each other); features are tagged per vertex and drive the shader.
import numpy as np
from skimage import measure
F = np.float32

# ---------- gradient noise (Perlin) ----------
_rng = np.random.default_rng(7)
_P = _rng.permutation(256).astype(np.int32); _P = np.concatenate([_P, _P, _P])
_G = _rng.normal(size=(256, 3)).astype(F); _G /= np.linalg.norm(_G, axis=1, keepdims=True)
def noise(p):
    i = np.floor(p).astype(np.int32); f = (p - i).astype(F); i &= 255
    u = f * f * f * (f * (f * 6 - 15) + 10)
    def g(dx, dy, dz):
        h = _P[_P[_P[(i[:, 0] + dx) & 255] + ((i[:, 1] + dy) & 255)] + ((i[:, 2] + dz) & 255)]
        v = _G[h]; return v[:, 0] * (f[:, 0] - dx) + v[:, 1] * (f[:, 1] - dy) + v[:, 2] * (f[:, 2] - dz)
    L = lambda a, b, t: a + (b - a) * t
    x00 = L(g(0, 0, 0), g(1, 0, 0), u[:, 0]); x10 = L(g(0, 1, 0), g(1, 1, 0), u[:, 0])
    x01 = L(g(0, 0, 1), g(1, 0, 1), u[:, 0]); x11 = L(g(0, 1, 1), g(1, 1, 1), u[:, 0])
    return L(L(x00, x10, u[:, 1]), L(x01, x11, u[:, 1]), u[:, 2]) * 1.6
def fbm(p, s=1.0, o=4, off=0.0, gain=0.5):
    a, r, tot = 1.0, 0.0, 0.0
    for k in range(o): r = r + a * noise(p * s + off + 17.3 * k); tot += a; a *= gain; s *= 2.03
    return r / tot
def ridged(p, s=1.0, o=3, off=0.0):
    a, r, tot = 1.0, 0.0, 0.0
    for k in range(o): r = r + a * (1 - np.abs(noise(p * s + off + 9.1 * k)) * 2); tot += a; a *= .5; s *= 2.1
    return r / tot

# ---------- distance primitives; p is (N,3) ----------
def ell(p, c, r, R=None):
    q = p - np.asarray(c, F)
    if R is not None: q = q @ np.asarray(R, F)
    r = np.asarray(r, F); k0 = np.linalg.norm(q / r, axis=1); k1 = np.linalg.norm(q / (r * r), axis=1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
def cap(p, a, b, ra, rb):
    a, b = np.asarray(a, F), np.asarray(b, F); ab = b - a
    t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(p - a - t[:, None] * ab, axis=1) - (ra + (rb - ra) * t)
def tube(p, pts, rad, k=0.0):
    d = np.full(len(p), 9.0, F)
    for i in range(len(pts) - 1): d = np.minimum(d, cap(p, pts[i], pts[i + 1], rad[i], rad[i + 1]))
    return d
def smin(a, b, k): h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def rot(ax, deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a)
    return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax], F)
def sstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def catmull(P, n):
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for u in np.linspace(0, len(P) - 1 - 1e-6, n):
        i = int(u); t = u - i; a, b, c, d = Q[i:i + 4]
        o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o)

def march(fn, lo, hi, h):
    """coarse pass finds the cells near the surface, the fine grid is only evaluated there (40x fewer points)"""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); B = 8
    n = (np.ceil((hi - lo) / h / B).astype(int)) * B + 1
    V = np.full(n, 1.0, F); m = (n - 1) // B
    gc = np.stack(np.meshgrid(*[np.arange(k) for k in m], indexing='ij'), -1).reshape(-1, 3)
    cc = (lo + (gc * B + B / 2) * h).astype(F); dc = fn(cc)
    near = np.abs(dc) < h * B * 1.6; V_s = np.where(dc < 0, -1.0, 1.0)
    r = np.arange(B + 1); off = np.stack(np.meshgrid(r, r, r, indexing='ij'), -1).reshape(-1, 3)
    for g, s in zip(gc[~near], V_s[~near]):
        if s < 0: a = g * B; V[a[0]:a[0] + B + 1, a[1]:a[1] + B + 1, a[2]:a[2] + B + 1] = -1.0
    gn = gc[near]
    for k in range(0, len(gn), 3000):
        idx = (gn[k:k + 3000, None, :] * B + off[None]).reshape(-1, 3)
        V[idx[:, 0], idx[:, 1], idx[:, 2]] = fn((lo + idx * h).astype(F))
    v, f, nn, _ = measure.marching_cubes(V, 0.0, spacing=(h, h, h), gradient_direction='ascent')
    return (v + lo).astype(F), f.astype(np.int32)
def vnormals(v, f):
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; n = np.cross(b - a, c - a); o = np.zeros_like(v)
    for k in range(3): np.add.at(o, f[:, k], n)
    return o / np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9)
