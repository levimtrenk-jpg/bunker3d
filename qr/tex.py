# printed label as pictures: ink with bleeding edges, creases, dirt, and the tear (signed distance + position along the tear). image rows go DOWN (row 0 = top)
import numpy as np
from scipy.ndimage import gaussian_filter as G, zoom
from qcode import QM, N
B = 4.0                                             # white margin, in squares
S = N + 2 * B                                       # width of the label in squares
def nz(n, sc, seed, oct=3):
    r = np.zeros((n, n), np.float32); g = np.random.default_rng(seed); a = 1.0; t = 0
    for o in range(oct):
        k = max(2, int(sc * 2 ** o)); q = g.normal(0, 1, (k + 3, k + 3)).astype(np.float32); z = zoom(q, (n + 1) / k, order=3)[:n, :n]; r += a * z / (z.std() + 1e-6); t += a * a; a *= .55
    return r / np.sqrt(t)
OFF, ANG = 1.02, np.radians(45); D = np.array([np.cos(ANG), np.sin(ANG)])
def tear_field(n=1024):
    """signed distance to the tear in squares (minus = the part that stays), and the place along it"""
    y, x = np.mgrid[:n, :n].astype(np.float32); x = (x + .5) / n * S - B; y = (y + .5) / n * S - B; w = -x * D[1] + y * D[0]; p = x * D[0] + y * D[1] - OFF * N; wob = .42 * np.sin(w * .55 + .6) + .26 * np.sin(w * 1.31 + 2) + .12 * np.sin(w * 3.1 + 1)
    return p + wob + .10 * nz(n, 60, 5, 3), w
def label(n=2048, m=QM, seed=1, clean=False):
    """RGBA float picture: R ink 0..1, G tear distance, B along the tear, A wear (creases, rubbed ink)"""
    y, x = np.mgrid[:n, :n].astype(np.float32); x = (x + .5) / n * S - B; y = (y + .5) / n * S - B; a = np.zeros((n, n), np.float32); i, j = np.floor(y).astype(int), np.floor(x).astype(int); ok = (i >= 0) & (i < N) & (j >= 0) & (j < N); a[ok] = m[i[ok], j[ok]]; k = n / S
    a = G(a, .045 * k); a = np.clip((a - .5 + .055 * nz(n, 260, seed, 2) + .03 * nz(n, 40, seed + 1, 2)) * 7 + .5, 0, 1); hole = np.clip((nz(n, 420, seed + 2, 1) - 2.75) * 3, 0, 1); a *= 1 - .8 * hole
    c = np.zeros((n, n), np.float32); g = np.random.default_rng(seed + 9)
    for t in range(3 if not clean else 1):
        an, of = g.uniform(0, 3.14), g.uniform(-.25, .25) * S; d = np.abs((x - N / 2) * np.cos(an) + (y - N / 2) * np.sin(an) - of + .5 * np.sin(x * .3 + t) * np.sin(y * .21 + 2 * t)); c = np.maximum(c, np.clip(1 - d / .11, 0, 1) * np.clip(nz(n, 5, seed + 20 + t, 2) * .8 + .1, 0, 1))
    td, tw = tear_field(n if n <= 1024 else 1024); f = n // len(td); td, tw = (zoom(q, f, order=1) if f > 1 else q for q in (td, tw)); return np.stack([a, td, tw, c], -1).astype(np.float32)
def flat(lab, torn=True, bg=.33, n=700):
    """the same label as a flat grey picture, for the decoders and for the phone screen"""
    q = lab[::max(1, len(lab) // n), ::max(1, len(lab) // n)]; g = .86 - .82 * q[..., 0]
    if torn: g = np.where(q[..., 1] > 0, bg, g)
    return g
if __name__ == '__main__':
    import cv2, zxingcpp; from qcode import KIND; L = label(1024); td = L[..., 1]
    y, x = np.mgrid[:1024, :1024]; X = (x + .5) / 1024 * S - B; Y = (y + .5) / 1024 * S - B; ins = (X >= 0) & (X < N) & (Y >= 0) & (Y < N); print('torn share of the code', ((td > 0) & ins).sum() / ins.sum())
    sq = np.array([[(td[(Y.astype(int) == r) & (X.astype(int) == c) & ins] > 0).mean() for c in range(N)] for r in range(N)]); print('torn squares', int((sq > .5).sum()), 'of the message', int(((sq > .3) & (KIND == 2)).sum()), '/ 128')
    for nm, im in (('whole', flat(L, False)), ('torn', flat(L, True)), ('torn light', flat(L, True, .55))): im = np.pad(im, 60, constant_values=.33); im = cv2.GaussianBlur((im * 255).astype(np.uint8), (0, 0), 1.2); cv2.imwrite(f'/tmp/q/{nm}.png', im); print(nm, [r.text for r in zxingcpp.read_barcodes(im)], cv2.QRCodeDetector().detectAndDecode(cv2.cvtColor(im, cv2.COLOR_GRAY2BGR))[0])
