# English narration: every line of the take is moved to the start of the same Hebrew line; one even speed; writes voice_en.wav (whole film clock, follow line included) + words_en.json
import json, subprocess, os, re, sys, wave, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); INS, SPL = 2.20, 35.95; SR = 48000
#  (Hebrew start on the film clock, English line);  start None = trial line, 'F' = follow line
L = [(None, "A carrier pigeon can't actually find your friend."), (0.0, "Your friend is in danger, and you have no phone."), (2.34, "He's in Haifa. You're in Jerusalem. How do you warn him?"), (5.01, "Light a fire on the hill."), (6.30, "Whoever sees it lights one too."), (7.86, "And the warning jumps from hill to hill."), (9.885, "People really did this, from Jerusalem all the way to Babylon."), (12.60, "Until someone lit one for fun, and everyone believed it."), (14.83, "So you need words. You write a note,"), (16.68, "and tie it to a pigeon."), (17.78, "But a carrier pigeon can't go looking for your friend."), (20.33, "It only knows the way home."), (21.77, "So first he has to raise it, and bring it to you in a cage."), (24.90, "Four days on foot."), (26.22, "And if a hawk gets it? Message deleted."), (28.27, "So instead of wings, you stretch a wire, and send electricity."), (31.08, "But a wire only knows two things: on, and off."), (33.52, "So they made up a code: short, long, short."), ('F', "We explain something new every day. Follow!"), (36.01, "Then they taught the wire to carry a voice."), (37.74, "But if your friend isn't home, the phone rings at a wall."), (40.44, "And today? You type, and you hit send."), (42.76, "Your message turns back into on and off. Only this time it isn't electricity. It's light."), (46.80, "Billions of flashes a second, in a glass thread as thin as a hair."), (50.27, "After thousands of years, we're back to the start:"), (52.20, "a light in the distance."), (53.45, "And your friend? He got the warning in under a second. He read it. And he didn't answer."), (56.82, "So maybe just light a fire.")]
ends = [2.30, 4.95, 6.26, 7.82, 9.86, 12.56, 14.80, 16.66, 17.76, 20.30, 21.74, 24.88, 26.20, 28.24, 31.05, 33.50, 35.95, None, 37.72, 40.42, 42.74, 46.78, 50.25, 52.16, 53.43, 56.80, 58.6]
W = json.load(open(D + '/words_en_raw.json')); rd = lambda f: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', D + '/' + f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(float); a_, b_ = rd('voice_en.mp3'), rd('voice_en2.mp3'); x = np.concatenate([a_, np.zeros(80 * SR - len(a_)), b_ * np.abs(a_).max() / np.abs(b_).max(), np.zeros(SR)])          # two shorter lines were recorded again: they start at 80 s
e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, 'same')); quiet = lambda a, b, first: next((t for t in (np.arange(a, b, .005) if first else np.arange(b, a, -.005)) if e[int(min(t, len(x) / SR - .001) * SR)] > .012), a)
def gap(p, b, nx):
    """real end of a line: start of the longest quiet stretch between its last word and the first sound of the next line (without it the start of the next word was left in: "He, he's in Haifa")"""
    q = e[int(p * SR):int((max(b, nx) + .10) * SR)] < .012; best = (0, None); s0 = None
    for k in range(0, len(q), 48):
        if q[k] and s0 is None: s0 = k
        if (not q[k] or k + 48 >= len(q)) and s0 is not None: best = max(best, (k - s0, s0), key=lambda v: v[0]); s0 = None
    return min(b, p + best[1] / SR + .05) if best[1] is not None and best[0] > .03 * SR else b
i = 0; R = []
for st, tx in L:
    n = len(tx.split()); ws = W[i:i + n]; assert [q[2] for q in ws] == tx.split(), (tx, ws); i += n; a = quiet(max(0, ws[0][0] - .10), ws[0][1], True) - .02; nx = W[i][0] if i < len(W) and W[i][0] > ws[-1][0] and W[i][0] - ws[-1][1] < 3 else ws[-1][1] + .25; b = quiet(ws[-1][0], min(len(x) / SR, max(ws[-1][1], nx) + .05), False) + .05; R.append((st, tx, max(0, a), b, ws, gap(ws[-1][0] + .08, b, nx)))
def tempo(y, k): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={k}', '-f', 'f32le', '-'], input=y.astype(np.float32).tobytes(), capture_output=True).stdout, np.float32).astype(float)
def squeeze(a, b, keep=.10):
    """pauses inside a line longer than `keep` are shortened"""; q = e[int(a * SR):int(b * SR)] < .010; cut = []; s0 = None
    for k in range(0, len(q), 240):
        if q[k] and s0 is None: s0 = k
        if (not q[k] or k + 240 >= len(q)) and s0 is not None:
            if k - s0 > (keep + .03) * SR and s0 > 0 and k + 240 < len(q): cut.append((a + s0 / SR + keep * .55, a + k / SR - keep * .45))
            s0 = None
    return cut
out, words, rep = np.zeros(int(63.2 * SR)), [], []; TR = None; T = lambda v: v + (INS if v > SPL else 0); ends.insert(0, None); cur = 0          # a line that runs a little over pushes the next one, which catches up
for (st, tx, a, b, ws, g_), en in zip(R, ends):
    cut = squeeze(a, b); mp = lambda t: t - a - sum(max(0, min(t, q) - p) for p, q in cut); y = np.concatenate([x[int(p * SR):int(q * SR)] for p, q in zip([a] + [c[1] for c in cut], [c[0] for c in cut] + [b])]); st = max(st, cur + .03) if isinstance(st, float) and cur < st + .6 else st; slot = (en - st) if en and not isinstance(st, str) and st is not None else 2.6 if st is None else 2.7; k = max(1.12, min(1.30, len(y) / SR / slot)); len_ = len(y); y = y[:int(mp(g_) * SR)]; print('cut', round(b - g_, 3), tx[-24:]); z = tempo(y, k); f = int(.006 * SR); z[:f] *= np.linspace(0, 1, f); z[-f:] *= np.linspace(1, 0, f); full = len_ / k; rep.append((round(k, 2), round(full / SR - slot, 2), tx[:34]))
    if st is None: TR = (z, [[round(mp(p) / k, 3), round(mp(q) / k, 3), w] for p, q, w in ws]); continue
    t0 = SPL + .05 if st == 'F' else T(st); cur = 0 if st == 'F' else st + full / SR; o = int(t0 * SR); out[o:o + len(z)] += z[:len(out) - o]; words += [[round(t0 + mp(p) / k, 3), round(t0 + mp(q) / k, 3), w, st == 'F'] for p, q, w in ws]
def wr(p, y): w = wave.open(p, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y / np.abs(y).max() * .92, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
wr(D + '/voice_en.wav', out); wr(D + '/voice_en_trial.wav', TR[0]); json.dump(dict(words=words, trial=TR[1]), open(D + '/words_en.json', 'w'))
for r in rep: print(*r, '' if r[1] < .06 else '  <- LATE')
