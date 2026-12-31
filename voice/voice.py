# one take, only the middle of long pauses goes, one speed for everything
import os, sys, json, subprocess, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../common'); import narration as NR
TEMPO = 1.12
x = NR.load(D + '/voice_v1.mp3'); y, W = NR.tighten(x, json.load(open(D + '/words_raw.json')), keep=.24, inner=.14)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(NR.SR), '-ac', '1', '-i', '-', '-af', f'atempo={TEMPO}', '-ar', '44100', D + '/voice_fast.wav'], input=y.astype(np.float32).tobytes(), check=True)
W = [[round(a / TEMPO, 3), round(b / TEMPO, 3), w] for a, b, w in W]; json.dump(W, open(D + '/words.json', 'w'), ensure_ascii=False); print(len(x) / NR.SR, '->', W[-1][1])
for a, b, w in W: print(a, w, end=' | ')
