# English take of a film folder: python3 common/voice_en.py DIR [TEMPO]   voice_en.mp3 + words_en_raw.json -> voice_fast_en.wav + words_en.json
import os, sys, json, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import narration as NR
D = os.path.abspath(sys.argv[1]); TEMPO = float(sys.argv[2]) if len(sys.argv) > 2 else 1.08; x = NR.load(D + '/voice_en.mp3'); y, W = NR.tighten(x, json.load(open(D + '/words_en_raw.json')), keep=.30, inner=.20)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(NR.SR), '-ac', '1', '-i', '-', '-af', f'atempo={TEMPO}', '-ar', '44100', D + '/voice_fast_en.wav'], input=y.astype(np.float32).tobytes(), check=True)
json.dump([[round(a / TEMPO, 3), round(b / TEMPO, 3), w] for a, b, w in W], open(D + '/words_en.json', 'w')); print(len(x) / NR.SR, '->', len(y) / NR.SR / TEMPO)
