# against flicker: every frame is averaged with its two neighbours after they are moved onto it (optical flow). where they do not agree the frame stays as it is
import cv2, numpy as np
_d = None
def _flow(a, b):
    global _d
    if _d is None: cv2.setNumThreads(1); _d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    h, w = a.shape; f = _d.calc(cv2.resize(a, (w // 2, h // 2), interpolation=cv2.INTER_AREA), cv2.resize(b, (w // 2, h // 2), interpolation=cv2.INTER_AREA), None); return cv2.resize(f, (w, h)) * 2
def warp(cur, nb):
    g, k = cv2.cvtColor(cur, cv2.COLOR_RGB2GRAY), cv2.cvtColor(nb, cv2.COLOR_RGB2GRAY); f = _flow(g, k); h, w = g.shape; y, x = np.mgrid[0:h, 0:w].astype(np.float32); return cv2.remap(nb, x + f[..., 0], y + f[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def steady(cur, nbs, sig=7.0):
    """cur, nbs: uint8 RGB arrays, neighbours of the same shot only"""
    c = cur.astype(np.float32); s, W = c.copy(), np.ones(c.shape[:2], np.float32)
    for n in nbs: q = warp(cur, n).astype(np.float32); d = cv2.GaussianBlur(np.abs(q - c).max(2), (0, 0), 1.2); w = np.exp(-(d / sig) ** 2); s += q * w[..., None]; W += w
    return np.clip(s / W[..., None] + .5, 0, 255).astype(np.uint8)
def boil(F):
    """how much the fine texture changes between neighbours once the motion is taken out (grey levels, 0-255)"""
    r = []
    for a, b in zip(F, F[1:]): q = warp(a, b).astype(np.float32) - a.astype(np.float32); q = q.mean(2); q -= cv2.GaussianBlur(q, (0, 0), 6); m = np.abs(q) < 25; r.append(float(np.sqrt((q[m] ** 2).mean())))
    return np.mean(r)
