# the hard tag, in cm, as plain vertices and faces: shared by the shop (metres) and the table (cm). lying along x, parting line at z = 0
import numpy as np
L, W, TH, RC = 7.4, 3.3, .16, .78          # after photographs of real hard tags: a flat plate that swells into a thick rounded head, with a hollow for the thumb
LO, HI, HB = .30, 1.42, .78                  # above the parting line: thin end, head; below it: the flat side
def outline(i=0.0, l=L, w=W, r=RC):
    """rounded rectangle, i cm inside the edge; the same point number sits at the same place on every ring"""
    l, w, r = l / 2 - i, w / 2 - i, max(r - i, .0); a = np.linspace(0, np.pi / 2, 12); P = []; q = [(l - r, w - r, 0), (-l + r, w - r, 1), (-l + r, -w + r, 2), (l - r, -w + r, 3)]
    for k, (x, y, c) in enumerate(q):
        P.append(np.stack([x + r * np.cos(a + c * np.pi / 2), y + r * np.sin(a + c * np.pi / 2)], -1)); x1, y1, c1 = q[(k + 1) % 4]; e0 = P[-1][-1]; e1 = np.array([x1 + r * np.cos(c1 * np.pi / 2), y1 + r * np.sin(c1 * np.pi / 2)]); n = 56 if k % 2 == 0 else 20; t = np.linspace(0, 1, n + 2)[1:-1, None]; P.append(e0 + (e1 - e0) * t)
    return np.concatenate(P)
def quads(m, k): i = np.arange(m * k).reshape(m, k); return np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)
def ss(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)
def height(x, y): c = 1 - np.clip(np.abs(y) / (W / 2), 0, 1) ** 2; return LO + (HI - LO) * ss((x - (-.15 + .85 * c)) / 1.55) ** 1.15 - .05 * c * np.exp(-((x - .35) / .8) ** 2)
def surf(p, e, top, r=.30):
    h = height(p[:, 0], p[:, 1]) if top else np.full(len(p), HB); q = np.minimum(r, h); u = np.clip(e / q, 0, 1); z = h - q + np.sqrt(np.clip(q * q - (q * (1 - u)) ** 2, 0, None))
    if not top: d = np.hypot(p[:, 0] - 2.15, p[:, 1]); z = z - .045 * np.exp(-((d - 1.02) / .07) ** 2)          # a ring pressed round the round stud
    return z
def shell(top=True, hollow=True):
    """one half of the case. sign flips for the flat side"""
    E = np.r_[0, .30 * (1 - np.cos(np.linspace(0, np.pi / 2, 9)))[1:], np.arange(.36, W / 2 - .03, .075), W / 2]; R = [np.c_[outline(0), np.zeros(len(outline(0)))]] + [(lambda p: np.c_[p, np.maximum(surf(p, e, top), .05)])(outline(e)) for e in E]
    if hollow: R = [(lambda p: np.c_[p, np.maximum(surf(p, e, top) - TH, 0)])(outline(e + TH)) for e in E[::-1] if e + TH < W / 2] + [np.c_[outline(TH), np.zeros(len(R[0]))]] + R
    k = len(R[0]); v = np.concatenate(R); fc = quads(len(R), k)
    if not top: v = v * np.array([1, 1, -1.0]); fc = fc[:, ::-1]
    return v, fc
def stud(k=40):
    """the round button on the flat side"""
    a = np.linspace(0, 2 * np.pi, k, endpoint=False); pr = [(.80, 0), (.82, .05), (.78, .11), (.62, .19), (.40, .245), (.15, .265), (.001, .27)]; v = np.concatenate([np.stack([2.15 + r * np.cos(a), r * np.sin(a), np.full(k, -HB - z)], -1) for r, z in pr]); return v, quads(len(pr), k)[:, ::-1]
def strip(l=3.9, w=.62, th=.022, bow=.05, n=60):
    """a ribbon of metal: thin, a hair bowed, corners a little round"""
    x = np.linspace(-1, 1, n); hw = w / 2 * np.minimum(1, ((1 - np.abs(x)) * l / 2 / .06 + .35)) ; v = []
    for y, z in ((-1, -1), (1, -1), (1, 1), (-1, 1)): v.append(np.stack([x * l / 2, y * hw, bow * (1 - x * x) + z * th / 2], -1))
    v = np.concatenate(v); i = np.arange(4 * n).reshape(4, n); f = [(i[a][j], i[a][j + 1], i[(a + 1) % 4][j + 1], i[(a + 1) % 4][j]) for a in range(4) for j in range(n - 1)] + [tuple(i[::-1, 0]), tuple(i[:, -1])]; return v, [tuple(int(c) for c in q) for q in f]
