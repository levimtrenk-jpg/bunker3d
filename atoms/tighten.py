# shorter narration without a new recording: long silences are trimmed, then a light tempo lift; word times move with the same map.
# python3 tighten.py [tempo]  ->  full-tight.mp3, words-tight.json
import json, os, subprocess, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; TP = float(sys.argv[1]) if len(sys.argv) > 1 else 1.06
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{H}/full-take1.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
W = [w[:3] for w in json.load(open(f'{H}/words.json'))]; hop = 480; n = len(x) // hop; db = 20 * np.log10(np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9); quiet = db < db.max() - 38
runs = []; i = 0
while i < n:
    if quiet[i]:
        j = i
        while j < n and quiet[j]: j += 1
        runs.append((i * hop / SR, j * hop / SR)); i = j
    i += 1
def cap(a, b):
    """how much of this silence stays: a breath between sentences, less inside one, the beat before the sneeze is kept"""
    w = [q for q in W if q[1] <= (a + b) / 2]; p = w[-1][0] if w else ''; return .55 if p.startswith('ואז...') else .24 if p[-1:] in '.?:' else .15 if p[-1:] == ',' else .10
cuts = [(a + cap(a, b) / 2, b - cap(a, b) / 2) for a, b in runs if b - a > cap(a, b) + .03]
out = []; pos = 0.0; f = int(.008 * SR); up = np.linspace(0, 1, f)
for a, b in cuts + [(len(x) / SR, None)]:
    s = x[int(pos * SR):int(a * SR)].copy()
    if len(out): s[:f] *= up
    if b is not None: s[-f:] *= up[::-1]
    out.append(s); pos = b if b is not None else pos
y = np.concatenate(out); m = lambda t: (t - sum(max(0, min(t, b) - a) for a, b in cuts)) / TP
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={TP}', '-b:a', '192k', f'{H}/full-tight.mp3'], input=y.astype(np.float32).tobytes(), check=True)
json.dump([[w, round(m(a), 3), round(m(b), 3)] for w, a, b in W], open(f'{H}/words-tight.json', 'w'), ensure_ascii=False)
print('silence cuts', len(cuts), 'removed %.2f s' % sum(b - a for a, b in cuts), 'before %.1f after %.1f' % (len(x) / SR, len(y) / SR / TP))
