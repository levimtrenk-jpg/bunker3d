# the hard tag, in cm, as plain vertices and faces: shared by the shop (metres) and the table (cm). lying along x, parting line at z = 0
import numpy as np
L, W, H, TH = 6.8, 2.7, 1.0, .17
def outline(k=120, l=L, w=W, n=3.0): a = np.linspace(0, 2 * np.pi, k, endpoint=False); c, s = np.cos(a), np.sin(a); return np.stack([l / 2 * np.sign(c) * np.abs(c) ** (2 / n), w / 2 * np.sign(s) * np.abs(s) ** (2 / n)], -1)
def quads(m, k): i = np.arange(m * k).reshape(m, k); return np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)
def shell(top=True, k=120, hollow=True):
    """one half of the case: outer dome with a shallow waist line, rounded rim, inner wall. sign flips for the bottom half"""
    f = np.linspace(0, np.pi / 2, 22) if False else np.sort(np.r_[np.linspace(0, np.pi / 2, 22), np.linspace(.36, .62, 12)]); P = [(1 - .0, .0), (1.0, .06)] + [(np.cos(x) ** .42 if x < 1.5707 else 0, .06 + (H - .06) * np.sin(x) ** .80) for x in f[1:-1]] + [(.0004, H)]; prof = [(r, z, 0) for r, z in P]
    if hollow: prof = [(r * 1.0, max(z - TH, 0.0) if i > 1 else z, TH) for i, (r, z, _) in reversed(list(enumerate(prof)))] + [(1.0, -.0, TH * .5)] + prof
    R = []
    for r, z, inset in prof: o = outline(k, (L - 2 * inset), (W - 2 * inset)); R.append(np.c_[o * r, np.full(k, z)])
    v = np.concatenate(R); fc = quads(len(prof), k); n0 = (len(prof) - len(P)) * k if hollow else 0; g = np.zeros(len(v)); g[n0:] = 1.0; step = g * (.022 * np.exp(-((v[:, 2] - .56) / .035) ** 2)); v[:, :2] *= (1 - step)[:, None]          # a groove runs round the case
    if not top: v = v * np.array([1, 1, -1.0]); fc = fc[:, ::-1]
    return v, fc
def strip(l=3.9, w=.62, th=.022, bow=.05, n=60):
    """a ribbon of metal: thin, a hair bowed, corners a little round"""
    x = np.linspace(-1, 1, n); hw = w / 2 * np.minimum(1, ((1 - np.abs(x)) * l / 2 / .06 + .35)) ; v = []
    for y, z in ((-1, -1), (1, -1), (1, 1), (-1, 1)): v.append(np.stack([x * l / 2, y * hw, bow * (1 - x * x) + z * th / 2], -1))
    v = np.concatenate(v); i = np.arange(4 * n).reshape(4, n); f = [(i[a][j], i[a][j + 1], i[(a + 1) % 4][j + 1], i[(a + 1) % 4][j]) for a in range(4) for j in range(n - 1)] + [tuple(i[::-1, 0]), tuple(i[:, -1])]; return v, [tuple(int(c) for c in q) for q in f]
def dome(x, y): r = np.clip((np.abs(x / (L / 2)) ** 3 + np.abs(y / (W / 2)) ** 3) ** (1 / 3), 0, 1); c = r ** (1 / .42); return .06 + (H - .06) * np.sqrt(np.clip(1 - c * c, 0, 1)) ** .80
def ribs(sign=1):
    """raised grip bars across both ends of the case. list of (points, radius)"""
    R = []
    for s in (-1, 1):
        for x in (1.72, 2.02, 2.32): hw = .78 - .10 * (x - 1.72); y = np.linspace(-hw, hw, 26); e = np.sqrt(np.clip(1 - np.abs(y / hw) ** 6, 0, 1)); R.append((np.stack([0 * y + s * x, y, sign * (dome(s * x, y) - .02 + .035 * e)], -1), .050 * (.35 + .65 * e)))
    return R
