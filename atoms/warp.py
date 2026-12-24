# the tightened narration and the picture: every frame of the short film looks up which moment of the original choreography belongs to it,
# so each action stays on its own word without retiming a single key.
import json, os, math, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); A = json.load(open(f'{H}/words.json')); B = json.load(open(f'{H}/words-tight.json'))
def _table():
    to = np.array([0.0] + [w[1] for w in A[1:]] + [A[-1][2] + .35]); tt = np.array([0.0] + [w[1] for w in B[1:]] + [B[-1][2] + .35 / 1.12]); keep = np.r_[True, np.diff(tt) > .12]; to, tt = to[keep], tt[keep]
    g = np.arange(0, tt[-1] + 1e-6, 1 / 120); v = np.interp(g, (tt[1:] + tt[:-1]) / 2, np.diff(to) / np.diff(tt)); k = np.hanning(49); k /= k.sum(); v = np.convolve(np.pad(v, 24, 'edge'), k, 'valid'); o = np.r_[0, np.cumsum((v[1:] + v[:-1]) / 2) / 120]
    return g, o + np.interp(g, g, np.convolve(np.pad(np.interp(g, tt, to) - o, 60, 'edge'), np.ones(121) / 121, 'valid'))          # smooth speed, no drift from the words
G, O = _table(); DUR = float(G[-1])
INS = 2.10; SP = math.ceil(float(np.interp(json.load(open(f'{H}/times.json'))['calm'][1], O, G)) * 30 - 1e-6) / 30          # the follow card sits between 'they barely move' and 'but the air'
def orig(t): return float(np.interp(t, G, O))
def tight(o): return float(np.interp(o, O, G))
if __name__ == '__main__':
    e = [orig(b[1]) - a[1] for a, b in zip(A, B)]; sp = np.diff(O) * 120; print('film %.2f s, %d frames' % (DUR, round(DUR * 30)), 'word error max %.3f mean %.3f s' % (max(map(abs, e)), np.mean(np.abs(e))), 'speed %.2f-%.2f' % (sp.min(), sp.max()))
