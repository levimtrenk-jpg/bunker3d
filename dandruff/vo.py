# Tighten the narration (pauses > 0.26 s -> 0.21 s, tempo 1.05) and map the word times. voice_v1.mp3 -> vo.wav + words2.json
import json, subprocess, re, os
D = os.path.dirname(os.path.abspath(__file__)); TEMPO = 1.05; KEEP = 0.21; SRC = f"{D}/voice_v1.mp3"
o = subprocess.run(["ffmpeg", "-hide_banner", "-i", SRC, "-af", "silencedetect=-38dB:0.18", "-f", "null", "-"], capture_output=True, text=True).stderr
S = [(float(e) - float(d), float(e)) for e, d in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", o)]
cuts = [(a + KEEP / 2, b - KEEP / 2) for a, b in S if b - a > 0.26 and b < 51.9]; segs = []; p = 0.0
for a, b in cuts: segs.append((p, a)); p = b
segs.append((p, 52.10))
def N(t):
    r = 0
    for a, b in segs:
        if t <= a: return r / TEMPO
        r += min(t, b) - a
        if t <= b: return r / TEMPO
    return r / TEMPO
if __name__ == "__main__":
    fc = "".join(f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,areverse,afade=t=in:d=0.008,areverse[s{i}];" for i, (a, b) in enumerate(segs)) + "".join(f"[s{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=0:a=1,atempo={TEMPO}[v]"
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", SRC, "-filter_complex", fc, "-map", "[v]", "-ar", "48000", "-ac", "1", f"{D}/vo.wav"])
    W = [dict(w=x["w"], s=round(N(x["s"]), 3), e=round(N(x["e"]), 3)) for x in json.load(open(f"{D}/words.json"))]; json.dump(W, open(f"{D}/words2.json", "w"), ensure_ascii=False); print(len(cuts), "pauses cut, length", round(N(52.1), 2))
