# "the.dan.studio" sprayed by hand: single strokes, soft spray edge, overspray dots, drips. writes an RGBA png (light fill over a dark halo)
import numpy as np, math, sys
from scipy.ndimage import gaussian_filter as gf
from PIL import Image
A = lambda cx, cy, rx, ry, a, b, n=26: [(cx + rx * math.cos(math.radians(a + (b - a) * i / n)), cy + ry * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
# x-height 1, ascender 1.75; y up
G = {'t': (.80, [[(.36, 1.62), (.33, .9), (.33, .30)] + A(.58, .30, .25, .30, 180, 300, 12), [(.02, 1.06), (.72, 1.12)]]),
     'h': (.98, [[(.12, 1.78), (.10, .9), (.10, .0)], [(.10, .55)] + A(.45, .62, .35, .40, 170, 0, 20) + [(.80, .3), (.84, .0)]]),
     'e': (.92, [[(.10, .52), (.45, .58), (.80, .62)] + A(.45, .56, .37, .46, 10, 320, 34)]),
     '.': (.40, [[(.16, .06), (.18, .07), (.17, .05)]]),
     'd': (1.02, [A(.46, .47, .37, .47, 40, 330, 34), [(.86, 1.80), (.84, .9), (.86, .0)]]),
     'a': (.98, [A(.44, .47, .36, .47, 40, 330, 34), [(.82, .98), (.80, .4), (.90, .0)]]),
     'n': (.96, [[(.10, 1.0), (.12, .5), (.10, .0)], [(.11, .55)] + A(.45, .60, .34, .40, 170, 0, 20) + [(.79, .3), (.83, .0)]]),
     's': (.80, [A(.40, .73, .27, .26, 30, 250, 20) + A(.36, .25, .30, .27, 75, -150, 24)]),
     'u': (.96, [[(.10, 1.0), (.11, .5)] + A(.44, .38, .33, .40, 180, 350, 20) + [(.79, .6), (.80, 1.0)], [(.80, 1.0), (.80, .5), (.88, .0)]]),
     'i': (.36, [[(.14, .98), (.13, .5), (.16, .0)], [(.15, 1.42), (.16, 1.43)]]),
     'o': (.96, [A(.45, .48, .37, .48, 100, 470, 40)])}
def make(text='the.dan.studio', H=420, seed=3):
    r = np.random.default_rng(seed); u = H / 3.1; W = int((sum(G[c][0] for c in text) + .11 * len(text) + 1.3) * u); fill = np.zeros((H, W), np.float32); x = .6; paths = []
    for c in text:
        w, st = G[c]; dy = r.uniform(-.05, .05); sc = r.uniform(.96, 1.05)
        for s in st: paths.append([(x + p[0] * sc + .16 * p[1], .85 + dy + p[1] * sc) for p in s])
        x += w + .11
    paths.append([(1.0, .50), (5, .40), (9.5, .46), (x - .5, .58)])          # an underline in one sweep
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); core = np.zeros((H, W), np.float32); dots = np.zeros((H, W), np.float32); drip = []
    for k, p in enumerate(paths):
        p = np.array(p, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; n = max(4, int(d[-1] / .025)); q = np.stack([np.interp(np.linspace(0, d[-1], n), d, p[:, i]) for i in (0, 1)], 1); ul = k == len(paths) - 1
        for i, (a, b) in enumerate(q):
            v = i / n; rad = (.080 if not ul else .055 * (1 - .6 * v) + .02) * u * (1 + .12 * math.sin(9 * v + k)); X, Y = a * u, H - b * u; x0, x1, y0, y1 = int(X - 4 * rad), int(X + 4 * rad) + 1, int(Y - 4 * rad), int(Y + 4 * rad) + 1; x0, y0 = max(0, x0), max(0, y0); s = (slice(y0, min(H, y1)), slice(x0, min(W, x1))); D = np.hypot(xx[s] - X, yy[s] - Y) / rad; core[s] = np.maximum(core[s], np.clip(1.35 - D, 0, .35) / .35)
            for _ in range(3): an, rr = r.uniform(0, 6.283), rad * (1 + abs(r.normal(0, .9))); X2, Y2 = int(X + rr * math.cos(an)), int(Y + rr * math.sin(an)); 0 <= X2 < W and 0 <= Y2 < H and dots.__setitem__((Y2, X2), 1)
        if not ul and len(p) > 4 and r.random() < .5: e = q[int(np.argmin(q[:, 1]))]; drip.append((e[0] * u, H - e[1] * u, r.uniform(.18, .62) * u))
    for X, Y, L in drip:
        for j in range(int(L)): w_ = (.026 + .016 * (j > L - .05 * u)) * u; X1 = X + .8 * math.sin(j * .05); core[min(H - 1, int(Y + j)), max(0, int(X1 - w_)):int(X1 + w_) + 1] = 1
    core = gf(core, 1.1); mist = gf(core, .10 * u) * .35; a = np.clip(core * (.88 + .12 * gf(r.random((H, W)), 2) * 2) + gf(dots, .8) * 2.2 * .8 + mist * (gf(r.random((H, W)), .8) > .47), 0, 1); return a
if __name__ == '__main__': a = make(); print(a.shape); Image.fromarray((a * 255).astype('uint8')).save(sys.argv[1])
