"""assemble per-sentence English clips (from blender/entts.py) into one voice.wav + words_en.json. usage: en_voice.py SPEC VODIR OUT_WAV OUT_WORDS DUR"""
import json, os, subprocess, sys, wave
import numpy as np
spec = json.load(open(sys.argv[1])); vd = sys.argv[2]; SR = 48000; D = float(sys.argv[5])
buf = np.zeros(int(SR * D)); words = []
for c in spec:
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(vd, "v%s.mp3" % c["id"]), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True)
    x = np.frombuffer(r.stdout, dtype=np.float32); i0 = int(c["start"] * SR); x = x[: max(0, len(buf) - i0)]; buf[i0:i0 + len(x)] += x
    for w, a, b, k in json.load(open(os.path.join(vd, "w%s.json" % c["id"]))): words.append([w, round(c["start"] + a, 3), round(c["start"] + b, 3), k])
words.sort(key=lambda z: z[1]); json.dump(words, open(sys.argv[4], "w"), ensure_ascii=False)
with wave.open(sys.argv[3], "w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(buf, -1, 1) * 32767).astype("<i2").tobytes())
print("voice", len(buf) / SR, "words", len(words))
