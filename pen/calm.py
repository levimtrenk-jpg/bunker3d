# quiet frames: python3 calm.py IN OUT   every frame borrows from the two before and the two after it, moved along the motion; only where they agree, never across a cut
import sys, os, glob, numpy as np, cv2
from multiprocessing import get_context
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
IN, OUT = sys.argv[1:3]; cv2.setNumThreads(1)
idx = {int(os.path.basename(f)[1:].split('.')[0]): f for e in ('png', 'jpg') for f in glob.glob(f'{IN}/f*.{e}')}
def cuts():
    import film; return sorted({round(s[1] * 30) for s in film.SHOTS} | {90000, 90069, *(b for a, b in film.DROPS)})
CUT = cuts(); seg = lambda j: sum(c <= j for c in CUT)
def rd(j): return cv2.imread(idx[j])
def flow(g0, g1):
    """motion worked out at half size: 50 dB from the full-size one, 1.7 times faster"""
    d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); s = [cv2.resize(g, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA) for g in (g0, g1)]; return cv2.resize(d.calc(s[0], s[1], None), g0.shape[::-1], interpolation=cv2.INTER_LINEAR) * 2
def warp(a, b):
    """picture b moved onto picture a, and where the motion there and back agrees"""
    h, w = a.shape[:2]; g = [cv2.cvtColor(x, cv2.COLOR_BGR2GRAY) for x in (a, b)]; f = flow(g[0], g[1]); r = flow(g[1], g[0])
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); mx, my = x + f[..., 0], y + f[..., 1]; rr = cv2.remap(r, mx, my, cv2.INTER_LINEAR); e = np.hypot(f[..., 0] + rr[..., 0], f[..., 1] + rr[..., 1])
    m = np.clip(1.4 - e, 0, 1) * (mx >= 0) * (my >= 0) * (mx < w) * (my < h) * np.clip(1.6 - np.hypot(f[..., 0], f[..., 1]) / 60, 0, 1); return cv2.remap(b, mx, my, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE).astype(np.float32), m.astype(np.float32)
def one(j):
    a = rd(j); A = a.astype(np.float32); s, w = A.copy(), np.ones(a.shape[:2], np.float32); lo = cv2.GaussianBlur(A, (0, 0), 1.6)
    for k, g in ((-1, 1.0), (1, 1.0), (-2, .7), (2, .7)):
        if j + k not in idx or seg(j + k) != seg(j): continue
        b, m = warp(a, rd(j + k))
        if m.any(): df = np.abs(cv2.GaussianBlur(b, (0, 0), 1.6) - lo).max(2); q = g * m * np.exp(-(df / 7.0) ** 2); s += b * q[..., None]; w += q
    cv2.imwrite(f'{OUT}/f{j:04d}.jpg', np.clip(s / w[..., None] + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 98, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111]); return j
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); todo = sorted(j for j in idx if not os.path.exists(f'{OUT}/f{j:04d}.jpg'))
    with get_context('fork').Pool(4) as p:
        for n, j in enumerate(p.imap(one, todo)): (n % 100 == 99) and print(n + 1, len(todo), flush=True)
