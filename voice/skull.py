# sculpts the skull once (signed distances, millimetres, same coordinates as the glass head) -> skull.npz
import numpy as np; from skimage.measure import marching_cubes
h = 1.15; lo = np.array([-82, -114, -180.]); hi = np.array([82, 100, 74.]); ax = [np.arange(a, b, h, np.float32) for a, b in zip(lo, hi)]; X, Y, Z = np.meshgrid(*ax, indexing='ij'); A = np.abs(X)
def ell(c, r): q = np.sqrt(((A - c[0]) / r[0]) ** 2 + ((Y - c[1]) / r[1]) ** 2 + ((Z - c[2]) / r[2]) ** 2); return (q - 1) * min(r) * (.5 + .5 * np.minimum(q, 1.5))
def cap(a, b, ra, rb, sx=1): a, b = np.array(a, float), np.array(b, float); d = b - a; t = np.clip(((A - a[0]) * d[0] + (Y - a[1]) * d[1] + (Z - a[2]) * d[2]) / (d @ d), 0, 1); return np.sqrt(((A - a[0] - t * d[0]) / sx) ** 2 + (Y - a[1] - t * d[1]) ** 2 + (Z - a[2] - t * d[2]) ** 2) - (ra + (rb - ra) * t)
def un(a, b, k): q = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - q) + a * q - k * q * (1 - q)
def sub(a, b, k): return -un(-a, b, k)
def chain(P, R, k=5, sx=1):
    d = None
    for i in range(len(P) - 1): c = cap(P[i], P[i + 1], R[i], R[i + 1], sx); d = c if d is None else un(d, c, k)
    return d
D = ell((0, 2, -2), (68, 88, 65)); D = un(D, ell((0, -48, -14), (54, 44, 42)), 22); D = un(D, ell((0, 16, -52), (50, 58, 24)), 18); D = un(D, cap((54, 20, -58), (52, 16, -84), 10, 6), 9)
D = sub(D, ell((82, -44, -34), (24, 32, 34)), 14)                                          # temples
D = un(D, chain([(9, -90, -36), (26, -93, -31), (43, -84, -36), (50, -72, -48)], [6, 6, 5.5, 5]), 9)  # brow
F = un(ell((0, -56, -80), (33, 34, 34)), chain([(0, -84, -101), (15, -79, -101), (26, -60, -101), (29, -38, -101)], [9, 9, 9, 8], 8), 12); D = un(D, F, 12)
D = un(D, chain([(50, -72, -50), (49, -70, -68), (34, -80, -76), (20, -84, -72)], [5, 9, 8, 6], 8), 9)   # cheek bone
D = un(D, chain([(49, -66, -70), (60, -44, -68), (65, -20, -64), (62, 0, -61)], [6.5, 4.6, 4.2, 5]), 6)    # arch
D = un(D, chain([(0, -91, -40), (0, -97, -52), (0, -103, -62)], [6, 5.4, 4]), 7)
D = sub(D, ell((31, -92, -53), (18.5, 34, 16)), 4.5); D = sub(D, ell((22, -60, -56), (7, 18, 7)), 4)       # orbits
D = sub(D, un(ell((4.5, -98, -83), (8, 24, 10)), ell((0, -98, -72), (5, 22, 9)), 5), 3)                 # nose opening
D = np.minimum(D, np.maximum(cap((0, -60, -66), (0, -90, -92), 5, 4, .22), -99 - Y))                      # septum
D = sub(D, ell((0, -34, -122), (22, 46, 17)), 6); D = sub(D, ell((52, -44, -98), (17, 22, 18)), 7)        # palate, hollow cheeks
J = chain([(0, -91, -160), (16, -87, -160), (31, -64, -156), (42, -36, -150), (48, -12, -140)], [9, 9, 8.5, 8.5, 9], 8); J = un(J, chain([(0, -86, -150), (17, -81, -150), (28, -58, -148), (34, -36, -146)], [7, 7, 7, 6], 6), 7); J = un(J, cap((0, -93, -164), (9, -91, -165), 8, 6), 7)
J = un(J, chain([(49, -8, -140), (51, 0, -110), (54, 4, -76)], [10, 9, 6], 6, .55), 8); J = un(J, chain([(49, -14, -112), (51, -24, -86)], [9, 4], 6, .5), 8)
def fb(s, k): g = np.random.default_rng(s); q = 0; [q := q + np.sin(X * a * k + Y * b * k + Z * c * k + p) for a, b, c, p in g.normal(size=(7, 4)) * (1, 1, 1, 3)]; return q / 7
D = np.minimum(D, J) + .9 * fb(1, .06) + .45 * fb(2, .16)
v, f, n, _ = marching_cubes(D.astype(np.float32), 0, spacing=(h,) * 3); v = v + lo; np.savez_compressed('skull.npz', v=(v / 1000).astype(np.float32), f=f.astype(np.int32)); print(len(v), len(f))
