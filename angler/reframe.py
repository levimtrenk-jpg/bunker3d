# calms texture that changes from frame to frame: every frame is averaged with its neighbours along the real motion (optical flow), only where they truly match
# python3 steady.py FRAMES_IN FRAMES_OUT "cut,cut,..." (first frame of every shot)
import cv2, numpy as np, sys, os, re
from multiprocessing import Pool
R = 2
GR = np.mgrid[:1920, :1080].astype(np.float32)
CUT = [0,157,256,360,399,464,526,573,728,800,930,1071,1190,1286,1353,1432,1562]
TR = [(-4,1.04,-.022,0),(4,1.10,0,.02),(-4,1.06,0,0),(5,1.05,0,0),(-5,1.14,0,0),(5,1.0,.0,0),(-5,1.0,0,.02),(5,1.14,0,0),(-4,1.10,0,0),(3,1.07,-.022,0),(-6,1.17,0,0),(4,1.11,0,0),(-5,1.13,0,0),(5,1.13,0,0),(-5,1.0,0,0),(4,1.06,-.02,0),(-4,1.04,-.022,0)]
def M(i):
    a, z, dx, dy = TR[max(k for k, c in enumerate(CUT) if c <= i)]; m = cv2.getRotationMatrix2D((360, 640), a, z * 1.5); m[0, 2] += 180 + dx * 1080; m[1, 2] += 320 + dy * 1920; return m
from functools import lru_cache
@lru_cache(maxsize=6)
def rd(p):
    i = int(re.search(r'f(\d+)\.jpg$', p)[1]); return cv2.warpAffine(cv2.imread(p), M(i), (1080, 1920), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
def warp(b, ga, gb, dis):
    f = dis.calc(ga, gb, None); f = cv2.GaussianBlur(f, (0, 0), .8); f = cv2.resize(f, (b.shape[1], b.shape[0]), interpolation=cv2.INTER_LINEAR) * 2; y, x = GR; return cv2.remap(b, x + f[..., 0], y + f[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def g8(x): return cv2.resize(cv2.cvtColor(x.clip(0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY), (540, 960), interpolation=cv2.INTER_AREA)
def calm(I, k, tol=9.0):
    """I: list of float frames, k: the one to clean"""
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setFinestScale(1); a = I[k]; ga = g8(a); acc = a.copy(); w = np.ones(a.shape[:2], np.float32)
    S_ = lambda q: cv2.GaussianBlur(cv2.resize(q, (540, 960), interpolation=cv2.INTER_AREA), (0, 0), .9); lo = S_(a)
    for j, b in enumerate(I):
        if j == k: continue
        v = warp(b, ga, g8(b), dis); d = np.abs(S_(v) - lo).max(-1); m = np.exp(-(d / tol) ** 2) * (1.0 if abs(j - k) == 1 else .75); m = cv2.resize(m, (1080, 1920)); cv2.accumulateProduct(v, cv2.merge([m, m, m]), acc); w += m          # a neighbour counts only where the local picture agrees: no ghosts
    return acc / w[..., None]
def job(a):
    D, O, i, lo, hi = a
    if os.path.exists(f'{O}/f{i:04d}.jpg'): return
    ids = [j for j in range(i - R, i + R + 1) if lo <= j < hi]; F = [rd(D[j]) for j in ids]; q = calm(F, ids.index(i)); os.path.exists(f'{O}/f{i:04d}.jpg') or cv2.imwrite(f'{O}/f{i:04d}.jpg', q.clip(0, 255).round().astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 97, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
if __name__ == '__main__':
    D, O, cuts = sys.argv[1], sys.argv[2], sorted(map(int, sys.argv[3].split(','))); os.makedirs(O, exist_ok=True); fs = {int(m[1]): f'{D}/{f}' for f in os.listdir(D) if (m := re.match(r'f(\d+)\.(jpg|png)$', f))}; cv2.setNumThreads(1)
    J = []
    if len(sys.argv) > 4: a_, b_ = map(int, sys.argv[4].split('-')); fs = {k: v for k, v in fs.items() if a_ <= k < b_}
    for i in sorted(fs): lo = max([c for c in cuts if c <= i], default=0); hi = min([c for c in cuts if c > i], default=10 ** 9); J.append((fs, O, i, max(lo, min(fs)), min(hi, max(fs) + 1)))
    with Pool(4) as P: P.map(job, J, chunksize=8)
    print('steady', len(J))
