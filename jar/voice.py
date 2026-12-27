# Hebrew narration (rules of 26.12): voice_v2.mp3 is ONE take of the whole short script (27.12). only real pauses get shorter (at least .30 s between sentences, .20 inside after the tempo), one speed, no line is ever cut out
import sys, os, json, subprocess, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../common'); import narration as N
SP = 1.12; x = N.load(D + '/voice_v2.mp3'); W = N.words_of(D + '/words_raw_v2.json')
y, V = N.tighten(x, W, .34, .225); s0 = N.silences(y); lead = s0[0][1] - .03 if s0 and s0[0][0] < .02 else 0.0; y = y[int(lead * N.SR):]; V = [(max(0, a - lead), b - lead, w) for a, b, w in V]
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(N.SR), '-ac', '1', '-i', '-', '-af', f'atempo={SP}', '-ar', '44100', D + '/voice_fast.wav'], input=y.astype(np.float32).tobytes(), check=True)
json.dump([[round(a / SP, 3), round(b / SP, 3), w] for a, b, w in V], open(D + '/words.json', 'w'), ensure_ascii=False); print(len(x) / N.SR, '->', len(y) / N.SR / SP, [round((b - a) / SP, 2) for a, b in N.silences(y) if b - a > .15])
