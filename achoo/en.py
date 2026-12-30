# English sneeze: one English take, 1.08x, every line starts with its Hebrew picture (only the pauses between lines change)
import os, sys, json, subprocess, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(D) + '/common'); import narration as NR
from times import T
Q = 1.08
#        first word index in the take -> Hebrew narration second where the line starts
LINES = [('Why', 0, 0.0), ('Usually', 0, 2.2), ('A', 0, 5.72), ('But', 0, 8.63), ('Then', 0, 16.35), ('And', 0, 20.56), ("That's", 0, 26.62), ('A', 1, 29.02), ('And', 1, 32.80)]
_f = None
def fit(cin):
    global _f
    if _f is None:
        subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', D + '/voice_en.mp3', '-af', f'atempo={Q}', '/tmp/achoo_en.wav']); x = NR.load('/tmp/achoo_en.wav')
        W = [[a / Q, b / Q, w] for a, b, w in json.load(open(D + '/words_en_raw.json'))]; idx = []
        for w, k, _ in LINES: idx.append([i for i, q in enumerate(W) if q[2] == w and (i == 0 or q and W[i - 1][2][-1] in '.?')][k])
        P, O = [], []
        for n, (i, (_, _, he)) in enumerate(zip(idx, LINES)):
            j = idx[n + 1] if n + 1 < len(idx) else None; a = max(0, W[i][0] - .05); b = W[j][0] - .05 if j else len(x) / NR.SR; d = T(he) - W[i][0]
            y = x[int(a * NR.SR):int(b * NR.SR)].copy(); f = int(.012 * NR.SR); y[-f:] *= np.linspace(1, 0, f); P.append((y, a + d)); O += [[q[0] + d, q[1] + d, q[2]] for q in W[i:j]]
        for p, q in zip(O, O[1:]): p[1] = min(p[1], q[0]); 
        for n in range(1, len(idx)): print(LINES[n][0], 'line starts', round(O[idx[n]][0], 2), 'previous ends', round(O[idx[n] - 1][1], 2))
        _f = (P, O)
    return _f
