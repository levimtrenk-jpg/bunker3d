# English take: only real pauses get shorter, then one speed for the whole take so it ends before the follow card. writes en/take.mp3 + en/take.json
import sys, os, json, subprocess, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../../common'); import narration as N
SP = float(sys.argv[1]) if len(sys.argv) > 1 else 1.04; x = N.load(D + '/raw.mp3'); W = N.words_of(D + '/raw.json'); y, V = N.tighten(x, W, .30, .20); s0 = N.silences(y); lead = s0[0][1] - .03 if s0 and s0[0][0] < .02 else 0.0; y = y[int(lead * N.SR):]; V = [(max(0, a - lead), b - lead, w) for a, b, w in V]
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(N.SR), '-ac', '1', '-i', '-', '-af', f'atempo={SP}', '-ar', '44100', '-b:a', '192k', D + '/take.mp3'], input=y.astype(np.float32).tobytes(), check=True)
json.dump([{'text': w, 'start': round(a / SP, 3), 'end': round(b / SP, 3), 'type': 'word'} for a, b, w in V], open(D + '/take.json', 'w'), ensure_ascii=False); print(len(x) / N.SR, '->', len(y) / N.SR / SP)
