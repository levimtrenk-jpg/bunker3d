# our own look laid over the finished frames, without a new render: colours, a rocky sea floor behind the fish, drifting lights, multi-scale sharpening
import numpy as np, cv2, os
D = os.path.dirname(os.path.abspath(__file__))
CUT = [0, 157, 256, 360, 399, 464, 526, 573, 728, 800, 930, 1071, 1190, 1286, 1353, 1432, 1562]
def ss(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
#        plate, amount per shot (0 = close on the skin, no room for a floor)
PL = [('a', 1), ('b', 1), ('b', 1), ('b', 1), ('a', .8), ('a', 1), ('b', 1), ('a', .8), ('a', .7), ('b', 1), ('a', .7), ('a', .7), ('b', .7), ('a', .7), ('b', 1), ('b', 1), ('a', 1)]
_y, _x = np.mgrid[:1920, :1080].astype(np.float32); POOL = (.12 + .46 * np.exp(-((_x - 560) / 520) ** 2 - ((_y - 1130) / 330) ** 2))[..., None] * np.array([1.05, .86, .78], np.float32)          # a pool of light on the floor under her, dark all around
_p = {}
def plate(n):
    if n not in _p:
        q = cv2.imread(f'{D}/plate_{n}.png', cv2.IMREAD_UNCHANGED).astype(np.float32) / 255; q = cv2.GaussianBlur(q, (0, 0), 5.0); _p[n] = np.dstack([q[..., :3] * q[..., 3:], q[..., 3]])          # out of focus, far behind
    return _p[n]
rg = np.random.default_rng(11); BK = [(rg.uniform(0, 1080), rg.uniform(0, 1920), rg.uniform(5, 26), rg.uniform(-9, 9), rg.uniform(-26, -8), rg.uniform(0, 6), rg.choice(3, p=[.55, .25, .20])) for _ in range(26)]
CB = np.array([[1.0, .55, .16], [.75, .25, 1.0], [.25, .70, 1.0]], np.float32)          # BGR: blue, pink-violet, gold
def bokeh(f, k):
    im = np.zeros((480, 270, 3), np.float32); t = f / 30
    for x, y, r, vx, vy, ph, c in BK:
        X = ((x + k * 377 + vx * t * 3 + 14 * np.sin(.7 * t + ph)) % 1180 - 50) / 4; Y = ((y + k * 611 + vy * t * 2) % 2020 - 50) / 4; a = .16 * (.65 + .35 * np.sin(1.1 * t + ph)) * min(1, 9 / r + .25)
        L = np.zeros((480, 270), np.float32); cv2.circle(L, (int(X * 16), int(Y * 16)), int(r / 4 * 16), 1.0, -1, cv2.LINE_AA, 4); im += L[..., None] * CB[c] * a
    return cv2.resize(cv2.GaussianBlur(im, (0, 0), .8), (1080, 1920), interpolation=cv2.INTER_CUBIC)
def look(bgr, f):
    """bgr float 0..255 of film frame f -> finished BGR uint8"""
    k = max(i for i, c in enumerate(CUT) if c <= f); x = bgr.astype(np.float32) / 255; b, g, r = x[..., 0], x[..., 1], x[..., 2]
    # colours: indigo water, slate hide, golden male, crimson join
    wc = ss(b - r, .004, .05); r1 = r + wc * .36 * (g - r); g1 = g - wc * .56 * (g - r); b1 = b + wc * .02 * (b - r); q = g / (r + 1e-4); warm = ss(r - b, .01, .06)
    skin = warm * ss(q, .34, .56) * ss(r, .34, .58); red = warm * (1 - ss(q, .26, .46)) * ss(r, .12, .3); hide = warm * ss(q, .42, .58) * (1 - ss(r, .36, .56)); L = .35 * r + .5 * g + .15 * b
    lamp = wc * ss(g, .55, .80); r1 = r1 * (1 - .30 * lamp); g1 = g1 * (1 - .06 * lamp)
    g2 = g1 + skin * .40 * (r - g); b2 = b1 - skin * (.10 * (g - b) + .05); r2 = r1 * (1 - red * .06); b2 = b2 + red * .22 * (r - b); g2 = g2 * (1 - red * .10); h = hide * .86
    y = np.dstack([b2 * (1 - h) + h * L * 1.32, g2 * (1 - h) + h * L * .98, r2 * (1 - h) + h * L])
    # floor behind: only where there is open water
    n, am = PL[k]
    s = lambda q_: cv2.GaussianBlur(q_, (0, 0), 2.2); sb, sg, sr = s(b), s(g), s(r); w = ss((sb - sr) / (sb + .003), .45, .66) * ss(sb - sr, .004, .014) * (1 - ss(sg, .30, .42)) * ss(sg / (sb + 1e-3), .46, .58)
    K = lambda n_: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n_, n_)); cl = cv2.morphologyEx(w, cv2.MORPH_CLOSE, K(25)); cool = 1 - ss(cv2.dilate(ss(sr - sb, -.01, .03), K(9)), .1, .5); w = np.maximum(w, cl * cool); w = cv2.GaussianBlur(cv2.erode(w, K(3)), (0, 0), 1.6) * am          # floating specks do not cut holes in the floor
    f0 = CUT[k]; dx = -26 + .22 * (f - f0) * (1 if k % 2 else -1); M = np.float32([[1.10, 0, -54 + dx], [0, 1.10, -100]]); P = cv2.warpAffine(plate(n), M, (1080, 1920), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); a = P[..., 3:] * w[..., None]; y = y * (1 - a * .70) + P[..., :3] * w[..., None] * POOL
    # sharpening of three sizes, lamp glow, drifting lights, vignette
    Y = y @ np.array([.15, .55, .30], np.float32); c = lambda d, t: np.sign(d) * np.maximum(np.abs(d) - t, 0); e = np.clip(1.0 * c(Y - cv2.GaussianBlur(Y, (0, 0), 1.1), .0045) + .50 * c(Y - cv2.GaussianBlur(Y, (0, 0), 3.2), .006), -.12, .12) * (1 - .85 * np.minimum(1, w)) + .12 * (Y - cv2.GaussianBlur(cv2.resize(Y, (270, 480), interpolation=cv2.INTER_AREA), (0, 0), 4).repeat(4, 0).repeat(4, 1)); y = np.clip(y + e[..., None], 0, 1)
    l4 = cv2.resize(lamp * L, (270, 480), interpolation=cv2.INTER_AREA)
    if l4.max() > .05: gl = cv2.resize(cv2.GaussianBlur(l4, (0, 0), 5) * .9 + cv2.GaussianBlur(l4, (0, 0), 20) * 1.8, (1080, 1920)); y = 1 - (1 - y) * (1 - np.clip(gl[..., None] * np.array([1.0, .55, .22], np.float32), 0, .9))
    y = 1 - (1 - y) * (1 - bokeh(f, k)); y = y + (np.random.default_rng(f).random((1920, 1080, 1), np.float32) - .5) * (1.6 / 255); return (np.clip(y, 0, 1) * 255 + .5).astype(np.uint8)

def job(a):
    p, o, f = a
    if os.path.exists(o): return
    import time
    while not os.path.exists(p): time.sleep(2)
    q = None
    while q is None: q = cv2.imread(p); time.sleep(0 if q is not None else .5)
    cv2.imwrite(o + '.tmp.jpg', look(q, f), [cv2.IMWRITE_JPEG_QUALITY, 96, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); os.rename(o + '.tmp.jpg', o)
if __name__ == '__main__':          # python3 regrade.py FRAMES_IN FRAMES_OUT N
    import sys; from multiprocessing import Pool
    I, O, n = sys.argv[1], sys.argv[2], int(sys.argv[3]); os.makedirs(O, exist_ok=True); cv2.setNumThreads(1)
    with Pool(4) as P: P.map(job, [(f'{I}/f{i:04d}.jpg', f'{O}/f{i:04d}.jpg', i) for i in range(n)], chunksize=1)
    print('regrade', n)
