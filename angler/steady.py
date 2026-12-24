# calms texture that changes from frame to frame: every frame is averaged with its neighbours along the real motion (optical flow), only where they truly match
# python3 steady.py FRAMES_IN FRAMES_OUT "cut,cut,..." (first frame of every shot)
import cv2, numpy as np, sys, os, re
from multiprocessing import Pool
R = 2
def rd(p): return cv2.imread(p).astype(np.float32)
def warp(b, ga, gb, dis):
    f = dis.calc(ga, gb, None); f = cv2.GaussianBlur(f, (0, 0), 1.2); y, x = np.mgrid[:ga.shape[0], :ga.shape[1]].astype(np.float32); return cv2.remap(b, x + f[..., 0], y + f[..., 1], cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
def g8(x): return cv2.cvtColor(x.clip(0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY)
def calm(I, k, tol=9.0):
    """I: list of float frames, k: the one to clean"""
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setFinestScale(0); a = I[k]; ga = g8(a); acc = a.copy(); w = np.ones(a.shape[:2], np.float32)
    lo = cv2.GaussianBlur(a, (0, 0), 1.6)
    for j, b in enumerate(I):
        if j == k: continue
        v = warp(b, ga, g8(b), dis); d = np.abs(cv2.GaussianBlur(v, (0, 0), 1.6) - lo).max(-1); m = np.exp(-(d / tol) ** 2) * (1.0 if abs(j - k) == 1 else .75); acc += v * m[..., None]; w += m          # a neighbour counts only where the local picture agrees: no ghosts
    return acc / w[..., None]
def job(a):
    D, O, i, lo, hi = a; ids = [j for j in range(i - R, i + R + 1) if lo <= j < hi]; F = [rd(D[j]) for j in ids]; q = calm(F, ids.index(i)); cv2.imwrite(f'{O}/f{i:04d}.jpg', q.clip(0, 255).round().astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 97, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
if __name__ == '__main__':
    D, O, cuts = sys.argv[1], sys.argv[2], sorted(map(int, sys.argv[3].split(','))); os.makedirs(O, exist_ok=True); fs = {int(m[1]): f'{D}/{f}' for f in os.listdir(D) if (m := re.match(r'f(\d+)\.(jpg|png)$', f))}; cv2.setNumThreads(1)
    J = []
    for i in sorted(fs): lo = max([c for c in cuts if c <= i], default=0); hi = min([c for c in cuts if c > i], default=10 ** 9); J.append((fs, O, i, max(lo, min(fs)), min(hi, max(fs) + 1)))
    with Pool(4) as P: P.map(job, J, chunksize=8)
    print('steady', len(J))
