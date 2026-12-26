# the real code of the film: version 2, level H, plain text only (no address, opens nothing). Which square is what, and the tear
import os, numpy as np, qrcode
from qrcode.constants import ERROR_CORRECT_H
TEXT = 'נתפסת!'; N = 25          # the same code in both languages, so the frames are shared
def matrix(txt=TEXT, mask=2):
    q = qrcode.QRCode(version=2, error_correction=ERROR_CORRECT_H, border=0, mask_pattern=mask); q.add_data(txt.encode('utf8')); q.make(fit=False); return np.array(q.modules, bool)
QM = matrix()
def kinds():
    """0 finder (with its white ring), 1 timing/format/alignment, 2 message, 3 hints (error correction). order = position of the square in the reading order"""
    K = np.full((N, N), -1); O = np.full((N, N), -1); K[:8, :8] = K[:8, -8:] = K[-8:, :8] = 0
    for a in range(9):
        for r, c in ((8, a), (a, 8)): K[r, c] = 1 if K[r, c] < 0 else K[r, c]
    K[8, -8:] = 1; K[-8:, 8] = 1; K[6, 8:-8] = 1; K[8:-8, 6] = 1; K[16:21, 16:21] = 1; i = 0; c = N - 1; up = True
    while c > 0:
        if c == 6: c -= 1
        for r in (range(N - 1, -1, -1) if up else range(N)):
            for k in (c, c - 1):
                if K[r, k] < 0: O[r, k] = i; i += 1
        c -= 2; up = not up
    K[(O >= 0) & (O < 16 * 8)] = 2; K[O >= 16 * 8] = 3; return K, O
KIND, ORDER = kinds()
if __name__ == '__main__': print({k: int((KIND == k).sum()) for k in range(4)}, 'message share of the data squares', 128 / (128 + 224)); print('\n'.join(''.join('F.mh'[k] for k in r) for r in KIND))
