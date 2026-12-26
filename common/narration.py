# The narration has to sound like ONE recording (Levi, 26.12: "it repeats words and breaks off, like a bug").
# What went wrong: lines were cut out of the take at the recogniser's word times. Those are 0.1-0.2 s off, so the start of a sentence stayed on the end of the one before it ("So, so can a triangle") or lost its first letter.
# Rules in code:
#   1. a cut is only made inside real silence, measured in the sound itself, and one cut point serves both sides: nothing can repeat, nothing can be clipped. No silence -> no cut, the lines stay together.
#   2. one speed for the whole take (at most MAXSP). It does not fit -> error: shorten the text and record ONE new take. Never squeeze single lines.
#   3. a script that gets shorter is recorded again in one take; sentences are not cut out of an old one.
#   4. gate() runs on every film before it is sent; any repeat, clipped or missing word stops it.
# python3 common/narration.py gate VOICE_OR_VIDEO SCRIPT.txt TRANSCRIPT.json [JOINTS.json]     exit code 1 = do not send
#   TRANSCRIPT.json: words of a transcription of the FINISHED sound (ElevenLabs scribe) as [[from, to, word]] or its own {"words": [...]}
import sys, re, json, subprocess, difflib, numpy as np
from numpy.lib.stride_tricks import sliding_window_view
SR = 48000; HOP = 240; MAXSP = 1.12; nz = lambda w: re.sub(r'[^0-9a-zא-ת]', '', re.sub(r'[\u0591-\u05c7]', '', w.lower()))
def _ff(a, x=None): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', *a, '-f', 'f32le', '-ac', '1', '-'], input=x, capture_output=True, check=True).stdout, np.float32).copy()
def load(f, sr=SR): return _ff(['-i', f, '-ar', str(sr)])
def level(x): n = len(x) // HOP; return 20 * np.log10(np.sqrt((x[:n * HOP].reshape(n, HOP).astype(float) ** 2).mean(1)) + 1e-7)
def silences(x, least=.06, below=34):
    """[(from, to)] of the real pauses in the sound"""
    e = level(x); q = np.r_[False, e < np.percentile(e, 95) - below, False]; d = np.flatnonzero(np.diff(q.astype(int))); return [(a * HOP / SR, b * HOP / SR) for a, b in zip(d[::2], d[1::2]) if (b - a) * HOP / SR >= least]
def words_of(p): w = json.load(open(p)) if isinstance(p, str) else p; w = w.get('words', w) if isinstance(w, dict) else w; return [(q['start'], q['end'], q['text']) if isinstance(q, dict) else tuple(q[:3]) if not isinstance(q[0], str) else (q[1], q[2], q[0]) for q in w]
def pause_at(x, t, reach=.30, S=None):
    """the pause that belongs to a sentence end near t; None = she speaks straight on"""
    c = [(b - a - .6 * max(0, a - t, t - b), a, b) for a, b in (S or silences(x)) if b > t - reach and a < t + reach]; return max(c)[1:] if c else None
def fit(x, W, LN, gap=.16, late=.45, maxsp=MAXSP, head=.04, tail=.06, busy=()):
    """one take, its rough word times [(from, to, word)], lines [(from, until, text)] on the film clock -> [(sound, at)], words on the film clock, joints
    lines of the take that are not in LN are left out as whole sentences; busy: moments [t] where another voice comes in (the follow line), every line before it is over by then"""
    W = words_of(W); S = silences(x); tk = [(j, w) for j, l in enumerate(LN) for w in l[2].split()]; m = {}
    for a, b, n in difflib.SequenceMatcher(None, [nz(w) for _, w in tk], [nz(w[2]) for w in W], autojunk=False).get_matching_blocks():
        for q in range(n): m[a + q] = b + q
    P = []; i = 0
    for j, l in enumerate(LN): n = len(l[2].split()); h = [m[k] for k in range(i, i + n) if k in m]; assert h, f'line not in the take: {l[2]}'; P.append([min(h), max(h), [j]]); i += n
    def edge(k): return (S[0] if S and S[0][0] < .02 else (0.0, 0.0)) if k < 0 else (S[-1] if S and S[-1][1] > len(x) / SR - .05 else (len(x) / SR,) * 2) if k + 1 >= len(W) else pause_at(x, (W[k][1] + W[k + 1][0]) / 2, S=S)          # the pause after word k
    G = []
    for p in P:          # no pause between two lines: they stay one piece
        if G and p[0] == G[-1][1] + 1 and (e := edge(G[-1][1])) is None or G and p[0] == G[-1][1] + 1 and e[1] - e[0] < .07: G[-1][1] = p[1]; G[-1][2] += p[2]
        else: G.append(p)
    Q = []; J = []
    for a, b, js in G:
        e0, e1 = edge(a - 1), edge(b)
        for e, k in ((e0, a - 1), (e1, b)):
            if e is None: raise SystemExit(f'no pause to cut at after "{W[k][2]}": record this line again, do not cut here')
        c0, c1 = max(e0[1] - head, (e0[0] + e0[1]) / 2 if e0[0] else e0[1] - head, 0), min(e1[0] + tail, (e1[0] + e1[1]) / 2 if b + 1 < len(W) else e1[0] + .12); Q.append((c0, c1, js, a, b)); J += [c0, c1]
    for sp in np.arange(1, maxsp + .001, .01):          # one speed for everything; a line may start a little after its slot, never before it
        t = -9.; T = []; ok = True
        for c0, c1, js, a, b in Q: s = max(LN[js[0]][0], t + gap - head - tail); T.append(s); t = s + (c1 - c0) / sp; ok &= s - LN[js[0]][0] <= late and not any(s < h < t - tail + .02 for h in busy)
        if ok and t <= LN[-1][1] + .35: break
    else: raise SystemExit('does not fit at x%.2f: %s\nshorten the text and record one new take' % (maxsp, [(LN[q[2][0]][2][:28], round(s - LN[q[2][0]][0], 2)) for q, s in zip(Q, T) if s - LN[q[2][0]][0] > late] or 'the end, or a line before the follow card, runs over'))
    parts = []; out = []; e = level(x); lim = np.percentile(e, 95) - 28
    for c in J: assert e[max(0, int(c * SR / HOP) - 1):int(c * SR / HOP) + 2].max() < lim, f'cut at {c:.2f} is not in silence'
    y = x if sp == 1 else _ff(['-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={sp:.3f}', '-ar', str(SR)], x.astype(np.float32).tobytes())          # the whole take at once, then the cuts
    for (c0, c1, js, a, b), s in zip(Q, T):
        z = y[int(c0 / sp * SR):int(c1 / sp * SR)].copy(); n = int(.012 * SR); z[:n] *= np.linspace(0, 1, n); z[-n:] *= np.linspace(1, 0, n); parts.append((z, s)); out += [(s + (max(w[0], c0) - c0) / sp, s + (min(w[1], c1) - c0) / sp, w[2]) for w in W[a:b + 1]]
    print(f'one take, speed x{sp:.2f}, {len(LN)} lines in {len(parts)} pieces, latest start +{max(s - LN[q[2][0]][0] for q, s in zip(Q, T)):.2f} s'); return parts, out, J
def cut_points(x, *ts):
    """move wished cut times into the middle of the nearest real pause"""
    o = []
    for t in ts:
        p = pause_at(x, t)
        if p is None: raise SystemExit(f'no pause near {t:.2f}')
        o.append((p[0] + p[1]) / 2)
    return o
def tighten(x, W, keep=.30, inner=.20):
    """a slow take gets shorter pauses, and nothing else: only the middle of a real pause goes, every breath keeps at least `inner` seconds"""
    S = [(a, b) for a, b in silences(x) if b - a > .34 and a > .05 and b < len(x) / SR - .05]; ends = [w[1] for w in words_of(W) if w[2][-1] in '.?!:']; C = []
    for a, b in S: k = keep if any(a - .25 < t < b + .1 for t in ends) else inner; C.append(((a + k / 2), (b - k / 2)))
    p = 0; y = []
    for a, b in C + [(len(x) / SR, 0)]: y.append(x[int(p * SR):int(a * SR)]); p = b
    mp = lambda t: t - sum(max(0, min(t, b) - a) for a, b in C); return np.concatenate(y), [(mp(a), mp(b), w) for a, b, w in words_of(W)]
def no_overlap(parts, least=.05):
    """[(sound, at)]: two pieces may meet in their silence, but never speak at the same time"""
    T = sorted(((t, x) for x, t in parts), key=lambda q: q[0]); n = int(max(t + len(x) / SR for t, x in T) * SR / HOP) + 2; busy = np.zeros(n, int)
    for t, x in T: e = level(x); on = e > np.percentile(e, 95) - 26; i = int(round(t * SR / HOP)); busy[i:i + len(on)] += on[:n - i]
    d = np.flatnonzero(np.diff(np.r_[0, busy > 1, 0].astype(int))); bad = [round(a * HOP / SR, 2) for a, b in zip(d[::2], d[1::2]) if (b - a) * HOP / SR >= least]
    if bad: raise SystemExit(f'two pieces of narration speak at once at {bad}')
    return parts
def short_clock(cuts):
    """film clock <-> clock of the film without the ranges `cuts`: (to short, back to film)"""
    def un(t):
        for a, b in sorted(cuts): t += (b - a) * (t >= a - 1e-6)
        return t
    return (lambda t: t - sum(min(b, t) - a for a, b in cuts if t > a)), un
# ---------------- the gate ----------------
def repeats(x8, win=.09, lo=.10, hi=1.3, th=.93, sr=8000):
    """the same bit of recording twice, close together: a voice never says a thing twice exactly alike, an editing fault does"""
    n = int(win * sr); V = sliding_window_view(x8, n); E = np.sqrt((V ** 2).sum(1) + 1e-9); ref = np.percentile(E, 95); G = []
    for s in range(0, len(V) - int(lo * sr) - 1, 80):
        if E[s] < ref * .12: continue
        a, b = s + int(lo * sr), min(len(V), s + int(hi * sr)); c = V[a:b] @ x8[s:s + n] / (E[a:b] * E[s]); i = int(np.argmax(c))
        if c[i] > th:
            h = (s / sr, (a + i) / sr)
            if G and h[0] - G[-1][-1][0] < .05 and abs(h[1] - h[0] - G[-1][-1][1] + G[-1][-1][0]) < .004: G[-1].append(h)
            else: G.append([h])
    return [(round(g[0][0], 2), round(g[0][1], 2)) for g in G if len(g) >= 2]
def script_diff(script, W, allow=()):
    """transcript of the finished sound against the script, word by word"""
    A = [w for w in re.split(r'[\s\-–]+', script) if nz(w)]; B = [(a, b, w) for a, b, t in W for w in re.split(r'[\s\-–]+', t) if nz(w)]; bad = []
    for op, i, j, k, l in difflib.SequenceMatcher(None, [nz(w) for w in A], [nz(w[2]) for w in B], autojunk=False).get_opcodes():
        if op == 'equal': continue
        s, h = ' '.join(A[i:j]), ' '.join(w[2] for w in B[k:l]); t = B[min(k, len(B) - 1)][0]
        if op == 'replace' and j - i <= 2 and l - k <= 2 and difflib.SequenceMatcher(None, nz(s), nz(h)).ratio() > .74 and nz(s)[:1] == nz(h)[:1] or (nz(s), nz(h)) in allow: continue          # spelling only (הכל / הכול); a changed first letter is a clipped word
        bad.append((round(t, 2), {'insert': 'extra word', 'delete': 'missing', 'replace': 'heard differently'}[op], s, h))
    return bad
def gate(f, script=None, tr=None, joints=None, allow=()):
    x = _ff(['-i', f, '-af', 'highpass=f=180', '-ar', '8000']).astype(float); bad = [('%.2f' % a, 'the same sound again at %.2f' % b) for a, b in repeats(x)]
    if tr and script: bad += script_diff(open(script).read() if script.endswith(('.txt', '.md')) else script, words_of(tr), allow)
    elif script is not None: bad.append(('-', 'no transcript of the finished sound: the check is not complete'))
    print('NARRATION', 'OK' if not bad else 'FAILED, do not send', f); [print('  ', *b) for b in bad]; return not bad
if __name__ == '__main__' and sys.argv[1:2] == ['gate']: sys.exit(0 if gate(*sys.argv[2:5]) else 1)
