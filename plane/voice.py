# one take; only the middle of long real pauses is removed, one speed for everything
import os, sys, json, subprocess, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../common'); import narration as NR
K, GAP = 1.12, 1.3                                # 31.12: everything 12% slower, and a silent beat after 'the tail' so every slice is seen
TEMPO = 1.24                                     # the film's own clock; what is heard is slower by K
x = NR.load(D + '/voice_v1.mp3'); y, W = NR.tighten(x, json.load(open(D + '/words_raw.json')), keep=.18, inner=.12)
g0 = next(b for a, b, w in W if w.startswith('הזנב')); g1 = next(a for a, b, w in W if w.startswith('באף')); c = int((g0 + g1) / 2 * NR.SR)
y = np.r_[y[:c], np.zeros(int(GAP * TEMPO / K * NR.SR), y.dtype), y[c:]]
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(NR.SR), '-ac', '1', '-i', '-', '-af', f'atempo={TEMPO / K}', '-ar', '44100', D + '/voice_fast.wav'], input=y.astype(np.float32).tobytes(), check=True)
W = [[round(a / TEMPO, 3), round(b / TEMPO, 3), w] for a, b, w in W]; json.dump(W, open(D + '/words.json', 'w'), ensure_ascii=False)
at = lambda s: next(a for a, b, w in W if w.startswith(s))
e3 = next(b for a, b, w in W if w.startswith('סערות'))
json.dump({'K': K, 'GAP': GAP, 'cut2': round(at('בואו') - .08, 3), 'cut3': round(at('באף') - .08, 3), 'cut4': round(e3 + .25, 3), 'end': round(W[-1][1] + .5, 3)}, open(D + '/times.json', 'w'))
print(len(x) / NR.SR, '->', len(y) / NR.SR / TEMPO, open(D + '/times.json').read())
