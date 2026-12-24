# motion-compensated averaging: every frame borrows from its neighbours along the optical flow, only where they really match
import cv2, numpy as np
D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); D.setFinestScale(0) if hasattr(D,'setFinestScale') else None
def warp(src, gs, gd, XY):
    F = D.calc(gd, gs, None); return cv2.remap(src, XY[0] + F[..., 0], XY[1] + F[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), F
def stab(I, k, r=2, sig=9.0, w0=1.0):
    c = I[k].astype(np.float32); g = cv2.GaussianBlur(cv2.cvtColor(I[k], cv2.COLOR_BGR2GRAY), (0, 0), .8); h, w = g.shape; XY = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); A = c * w0; W = np.full((h, w, 1), w0, np.float32); cb = cv2.GaussianBlur(c, (0, 0), 1.6)
    for j in range(max(0, k - r), min(len(I), k + r + 1)):
        if j == k: continue
        n = I[j]; gn = cv2.GaussianBlur(cv2.cvtColor(n, cv2.COLOR_BGR2GRAY), (0, 0), .8); q, F = warp(n.astype(np.float32), gn, g, XY); e = np.abs(cv2.GaussianBlur(q, (0, 0), 1.6) - cb).max(-1); e = cv2.GaussianBlur(cv2.dilate(e, np.ones((3, 3), np.uint8)), (0, 0), 1.2); u = np.exp(-(e / sig) ** 2)[..., None]; A += q * u; W += u
    return np.clip(A / W, 0, 255).astype(np.uint8)
if __name__ == '__main__':
    import sys, glob, os; d, o = sys.argv[1:3]; I = [cv2.imread(x) for x in sorted(glob.glob(d + '/*.*'))]; os.makedirs(o, exist_ok=True); r = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    for k in range(len(I)): cv2.imwrite(f'{o}/{k}.png', stab(I, k, r))
