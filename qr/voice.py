# Hebrew narration (rules of 26.12): voice_v2.mp3 is ONE take of the whole script. only real pauses get shorter (at least .30 s between sentences, .20 inside after the tempo), one speed, no line is ever cut out
import sys, os, json, subprocess, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../common'); import narration as N
SP = 1.12; x = N.load(D + '/voice_v2.mp3'); W = N.words_of(D + '/words_raw.json')
MORE = json.load(open(D + '/more.json')) if os.path.exists(D + '/more.json') else {}          # {word index: extra seconds of pause after it}: room for the English line of the same picture
y, V = N.tighten(x, W, .34, .225); s0 = N.silences(y); lead = s0[0][1] - .03 if s0 and s0[0][0] < .02 else 0.0; y = y[int(lead * N.SR):]; V = [(max(0, a - lead), b - lead, w) for a, b, w in V]
for i, q in sorted(((int(k), v) for k, v in MORE.items()), reverse=True):
    c = N.cut_points(y, (V[i][1] + V[i + 1][0]) / 2)[0]; k = int(c * N.SR); y = np.concatenate([y[:k], np.zeros(int(q * SP * N.SR), y.dtype), y[k:]]); V = [(a, b, w) if j <= i else (a + q * SP, b + q * SP, w) for j, (a, b, w) in enumerate(V)]
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(N.SR), '-ac', '1', '-i', '-', '-af', f'atempo={SP}', '-ar', '44100', D + '/voice_fast.wav'], input=y.astype(np.float32).tobytes(), check=True)
json.dump([[round(a / SP, 3), round(b / SP, 3), w] for a, b, w in V], open(D + '/words.json', 'w'), ensure_ascii=False); print(len(x) / N.SR, '->', len(y) / N.SR / SP, [round((b - a) / SP, 2) for a, b in N.silences(y) if b - a > .15])
