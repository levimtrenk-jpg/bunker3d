# 1.1: the last part was recorded again in one take (Levi: the wrinkles are for grip). One joint, in the real pause between two sentences.
import os, sys, json, re, subprocess, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../common'); import narration as NR
SR = 44100
def ff(a, x=None): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', *a, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], input=x, capture_output=True, check=True).stdout, np.float32).copy()
def rms(x): e = np.sqrt((x[:len(x) // 2205 * 2205].reshape(-1, 2205) ** 2).mean(1)); return np.sqrt((e[e > .25 * np.percentile(e, 95)] ** 2).mean())
for wav, words, tail, raw, first, k, keep, inner, tempo in (('voice_fast.wav', 'words.json', 'tail_v1.mp3', 'tail_raw.json', 'הקמטים', -1, .24, .14, 1.12), ('voice_fast_en.wav', 'words_en.json', 'tail_en.mp3', 'tail_en_raw.json', 'The', -1, .30, .20, 1.06)):
    W = json.load(open(D + '/' + words)); i = [n for n, w in enumerate(W) if w[2] == first][-1]; assert W[i + 1][2] in ('עוזרים', 'wrinkles'), W[i:i + 3]
    x = ff(['-i', D + '/' + wav]); S = NR.silences(NR.load(D + '/' + wav), .03); c = min(S, key=lambda s: abs(s[1] - W[i][0])); print(wav, 'pause', c, 'words', W[i - 1][1], W[i][0])
    y, T = NR.tighten(NR.load(D + '/' + tail), json.load(open(D + '/' + raw)), keep=keep, inner=inner); y = ff(['-f', 'f32le', '-ar', str(NR.SR), '-ac', '1', '-i', '-', '-af', f'atempo={tempo}'], y.astype(np.float32).tobytes()); T = [[a / tempo, b / tempo, re.sub(r'[\u0591-\u05c7]', '', w)] for a, b, w in T]
    g = rms(x[:int(c[0] * SR)]) / rms(y); e = np.abs(y); on = int(np.argmax(e > .06 * e.max())) ; lead = max(0, on - int(.05 * SR)); y = y[lead:] * g; n0 = int((c[1] - .05) * SR); f = int(.012 * SR); h = x[:n0].copy(); h[-f:] *= np.linspace(1, 0, f); y[:f] *= np.linspace(0, 1, f); z = np.r_[h, y]; off = n0 / SR - lead / SR
    W2 = W[:i] + [[round(a + off, 3), round(b + off, 3), w] for a, b, w in T]; subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', D + '/' + wav], input=z.astype(np.float32).tobytes(), check=True); json.dump(W2, open(D + '/' + words, 'w'), ensure_ascii=False); print('gain', round(float(g), 2), 'end', W2[-1], len(z) / SR); print(' '.join(f'{w[2]}:{w[0]:.2f}' for w in W2[i - 1:]))
