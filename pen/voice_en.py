# English narration: every line of the take is moved to the start of the same Hebrew line; one even speed; writes voice_en.wav (whole film clock, follow line included) + words_en.json
import json, subprocess, os, re, sys, wave, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); INS, SPL = 3.95, 24.65; SR = 48000
#  (Hebrew start on the film clock before the card, English line);  start None = trial line, 'F' = follow line
L = [(None, "We all have that friend who can't stop clicking a pen, with no idea what's spinning inside."), (.12, "Click, the pen opens."), (1.66, "Click, the pen closes."), (3.30, "It's the exact same press. So how does it know?"), (5.69, "Let's go inside."), (6.65, "Inside the pen there's a spring, always trying to push the ink back in."), (10.62, "Above it sits a little wheel, with four wings."), (13.51, "When you press, the button pushes the wheel down,"), (15.90, "until the wings slip out of their rails."), (18.05, "Slanted teeth are waiting there, like a slide."), (20.80, "The wheel slides, turns a bit, and locks."), (23.38, "Click. The pen is open."), ('F', "We explain something new every day. Follow!"), (24.74, "But how does the same press also close it?"), (26.92, "Press again, and the wheel turns a bit more."), (29.45, "Only this time, the wings line up exactly with the rails."), (32.59, "The spring throws everything up, and the pen closes."), (35.06, "So the pen remembers nothing. It just turns, an eighth of a turn with every press."), (39.21, "And that kid in class who won't stop clicking?"), (41.26, "He's just spinning a wheel. Eight clicks, one full turn.")]
ends = [1.62, 3.24, 5.64, 6.60, 10.5, 13.45, 15.86, 18.0, 20.7, 23.32, 24.70, None, 26.86, 29.38, 32.5, 34.98, 39.1, 41.2, 44.75]
W = json.load(open(D + '/words_en_raw.json')); rd = lambda f: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', D + '/' + f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(float); x = np.concatenate([rd('voice_en.mp3'), np.zeros(SR)])
e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, 'same')); quiet = lambda a, b, first: next((t for t in (np.arange(a, b, .005) if first else np.arange(b, a, -.005)) if e[int(min(t, len(x) / SR - .001) * SR)] > .012), a)
def pause(a, b):
    """the longest silence between a and b: (start, end). a line ends where it starts, the next line begins where it ends, so no sound of a neighbour is ever inside"""
    q = e[int(a * SR):int(min(b, len(x) / SR) * SR)] < .012; best = (0, 0); s0 = None
    for k in range(0, len(q) + 48, 48):
        on = k < len(q) and q[k]
        if on and s0 is None: s0 = k
        if not on and s0 is not None: best = max(best, (k - s0, s0)); s0 = None
    assert best[0] > .07 * SR, ('no pause', a, b, best); return a + best[1] / SR, a + (best[0] + best[1]) / SR
i = 0; R = []; beg = quiet(0, W[0][1], True) - .02
for st, tx in L:
    n = len(tx.split()); ws = W[i:i + n]; assert [q[2] for q in ws] == tx.split(), (tx, ws); i += n; p0, p1 = pause((ws[-1][0] + ws[-1][1]) / 2, min(W[i][0] + .16, W[i][1]) if i < len(W) else len(x) / SR); R.append((st, tx, max(0, beg), min(p0 + .06, (p0 + p1) / 2), [[max(q[0], beg), q[1], q[2]] for q in ws])); beg = max(p1 - .03, (p0 + p1) / 2)
def tempo(y, k): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={k}', '-f', 'f32le', '-'], input=y.astype(np.float32).tobytes(), capture_output=True).stdout, np.float32).astype(float)
def squeeze(a, b, keep=.10):
    """pauses inside a line longer than `keep` are shortened"""; q = e[int(a * SR):int(b * SR)] < .010; cut = []; s0 = None
    for k in range(0, len(q), 240):
        if q[k] and s0 is None: s0 = k
        if (not q[k] or k + 240 >= len(q)) and s0 is not None:
            if k - s0 > (keep + .03) * SR and s0 > 0 and k + 240 < len(q): cut.append((a + s0 / SR + keep * .55, a + k / SR - keep * .45))
            s0 = None
    return cut
out, words, rep = np.zeros(int(49.6 * SR)), [], []; TR = None; T = lambda v: v + (INS if v > SPL else 0); ends.insert(0, None); cur = 0          # a line that runs a little over pushes the next one, which catches up
for (st, tx, a, b, ws), en in zip(R, ends):
    cut = squeeze(a, b); mp = lambda t: t - a - sum(max(0, min(t, q) - p) for p, q in cut); y = np.concatenate([x[int(p * SR):int(q * SR)] for p, q in zip([a] + [c[1] for c in cut], [c[0] for c in cut] + [b])]); st = max(st, cur + .03) if isinstance(st, float) and cur < st + .6 else st; slot = (en - st) if en and not isinstance(st, str) and st is not None else 4.2 if st is None else 2.7; k = 1.30 if st == 'F' else max(1.12, min(1.30, len(y) / SR / slot)); z = tempo(y, k); f = int(.006 * SR); z[:f] *= np.linspace(0, 1, f); z[-f:] *= np.linspace(1, 0, f); rep.append((round(k, 2), round(len(z) / SR - slot, 2), tx[:34]))
    if st is None: TR = (z, [[round(mp(p) / k, 3), round(mp(q) / k, 3), w] for p, q, w in ws]); continue
    t0 = SPL + .17 if st == 'F' else T(st); cur = 0 if st == 'F' else st + len(z) / SR; o = int(t0 * SR); out[o:o + len(z)] += z[:len(out) - o]; words += [[round(t0 + mp(p) / k, 3), round(t0 + mp(q) / k, 3), w, st == 'F'] for p, q, w in ws]
def wr(p, y): w = wave.open(p, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y / np.abs(y).max() * .92, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
wr(D + '/voice_en.wav', out); wr(D + '/voice_en_trial.wav', TR[0]); json.dump(dict(words=words, trial=TR[1]), open(D + '/words_en.json', 'w'))
for r in rep: print(*r, '' if r[1] < .06 else '  <- LATE')
