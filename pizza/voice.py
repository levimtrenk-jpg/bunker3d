# narration: trim long pauses, mild tempo; the word times go through the same map
import subprocess, json, re, os, numpy as np, wave
D = os.path.dirname(os.path.abspath(__file__)); import sys
EN = 'en' in sys.argv[1:]; SRC = f'{D}/voice_en.mp3' if EN else f'{D}/voice_v1.mp3'; KEEP, TEMPO = .32, 1.10 if EN else 1.12; SFX = '_en' if EN else ''
o = subprocess.run(['ffmpeg', '-hide_banner', '-i', SRC, '-af', 'silencedetect=n=-38dB:d=0.12', '-f', 'null', '-'], capture_output=True, text=True).stderr
s = [float(x) for x in re.findall(r'silence_start: ([\d.\-]+)', o)]; e = [float(x) for x in re.findall(r'silence_end: ([\d.\-]+)', o)]
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', SRC]))
cut = []
for a, b in zip(s, e + [dur]):
    a = max(a, 0); L = b - a
    if a < .05: cut.append((0, max(0, b - .04)))
    elif L > KEEP: cut.append((a + KEEP * .6, b - KEEP * .4))
keep, p = [], 0.0
for a, b in cut:
    if a > p: keep.append((p, a))
    p = b
if p < dur - .02: keep.append((p, dur))
def mp(t):
    r = 0.0
    for a, b in keep:
        if t >= b: r += b - a
        elif t > a: r += t - a; break
        else: break
    return r / TEMPO
fc = ''.join(f'[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.004,afade=t=out:st={b - a - .004:.4f}:d=0.004[a{i}];' for i, (a, b) in enumerate(keep)) + ''.join(f'[a{i}]' for i in range(len(keep))) + f'concat=n={len(keep)}:v=0:a=1,atempo={TEMPO}[o]'
subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', SRC, '-filter_complex', fc, '-map', '[o]', '-ac', '1', '-ar', '44100', f'{D}/voice_fast{SFX}.wav'])
W = [[round(mp(a), 3), round(mp(b), 3), w] for a, b, w in json.load(open(f'{D}/words{SFX}_raw.json'))]; json.dump(W, open(f'{D}/words{SFX}.json', 'w'), ensure_ascii=False)
print(dur, '->', sum(b - a for a, b in keep) / TEMPO); print(' '.join(f'{w}@{a:.2f}' for a, b, w in W))
