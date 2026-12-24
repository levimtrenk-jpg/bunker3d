# English take laid over a finished Hebrew film: every line is cut out of the one take and fitted into its own slot, so the picture stays as it is.
# fit(load(mp3), words [(from, to, word)], lines [(from, until, text)]) -> parts [(sound, at)], words on the film clock
import re, subprocess, difflib, numpy as np
SR = 48000; nz = lambda w: re.sub(r'[^a-z0-9]', '', w.lower())
def load(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32).copy()
def tempo(x, sp):
    if abs(sp - 1) < .005: return x
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={sp:.4f}', '-f', 'f32le', '-'], input=x.astype(np.float32).tobytes(), capture_output=True).stdout, np.float32).copy()
def fit(x, W, LN, pace=1.0, gap=.10):
    tk = [(i, w) for i, l in enumerate(LN) for w in l[2].split()]; m = {}
    for a, b, n in difflib.SequenceMatcher(None, [nz(w) for _, w in tk], [nz(w[2]) for w in W], autojunk=False).get_matching_blocks():
        for q in range(n): m[a + q] = W[b + q]
    miss = [tk[i][1] for i in range(len(tk)) if i not in m]; print('matched', len(m), 'of', len(tk), miss); L_ = [[] for _ in LN]
    for i, (j, w) in enumerate(tk):          # a word the recogniser wrote differently sits between its neighbours
        if i not in m: p = next((m[k][1] for k in range(i - 1, -1, -1) if k in m), 0); q = next((m[k][0] for k in range(i + 1, len(tk)) if k in m), p + .3); m[i] = (p, max(q, p + .05), w)
        L_[j].append((m[i][0], m[i][1], w))
    hop = 480; e = 20 * np.log10(np.sqrt((x[:len(x) // hop * hop].reshape(-1, hop) ** 2).mean(1)) + 1e-9); q_ = e < np.percentile(e, 95) - 30; parts = []; out = []
    def edge(t, d, lim):          # walk from a word's edge to the nearest silence
        k = int(t * 100); 
        for n in range(int(lim * 100)):
            if 0 <= k + d * n < len(q_) and q_[k + d * n]: return (k + d * n) / 100
        return t
    for j, L in enumerate(L_):
        prev = L_[j - 1][-1][1] if j else 0; nxt = L_[j + 1][0][0] if j + 1 < len(L_) else len(x) / SR; a0 = max(edge(L[0][0] + .02, -1, .25) - .02, prev - .02 if j else 0); b0 = min(edge(L[-1][1] - .04, 1, .35) + .04, nxt + .02); segs = []; p = a0
        for u, v in zip(L, L[1:]):          # breaths inside a line are shortened
            if v[0] - u[1] > gap + .12: k0, k1 = u[1] + gap / 2 + .02, v[0] - gap / 2 - .02; segs.append((p, k0)); p = k1
        segs.append((p, b0)); y = []
        for a, b in segs: s = x[int(a * SR):int(b * SR)].copy(); n = min(240, len(s) // 3); s[:n] *= np.linspace(0, 1, n); s[-n:] *= np.linspace(1, 0, n); y.append(s)
        tot = sum(b - a for a, b in segs); t0, t1 = LN[j][:2]; sp = max(pace, tot / (t1 - t0 - .04)); print(f'line {j:2} at {t0:6.2f} len {tot:.2f} slot {t1 - t0:.2f} x{sp:.2f}' + ('  <<<' if sp > 1.22 else '')); parts.append((tempo(np.concatenate(y), sp), t0))
        def mp(v): r = 0; [r := r + max(0, min(v, b) - a) for a, b in segs]; return t0 + r / sp
        out += [(mp(a), mp(b), w) for a, b, w in L]
    return parts, out
