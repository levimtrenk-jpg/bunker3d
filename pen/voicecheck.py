# is it really this film's narration, in the right order and on its time?  python3 voicecheck.py he|he-trial|en|en-trial FILE    exits 1 if not
import sys, os, subprocess, numpy as np
K, F = sys.argv[1:3]; D = os.path.dirname(os.path.abspath(__file__)); os.environ.update({'EN': '1'} if K.startswith('en') else {}); os.environ.update({'TRIAL': '1'} if K.endswith('trial') else {}); sys.path[:0] = [D, D + '/../common']
import sound; SR = 8000
ld = lambda f: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-af', 'highpass=f=250', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
def words():          # every spoken word: file, its time in the file, its time in the video
    en, tr = sound.EN, sound.TRIAL; cut = lambda t: t - sum((b - a) / 30 for a, b in sound.DROPS if t >= b / 30 - .06); W = []
    if en: import json; w = [(a, b, a, x) for a, b, x, f in json.load(open(D + '/words_en.json'))['words']]; src = D + '/voice_en.wav'
    else: w = [(a, b, sound.T(a), x) for a, b, x in sound.W_]; src = D + '/voice_fast.wav'
    for a, b, t, x in w:
        if not sound.gone(t) and not (tr and t < sound.CUT0): W.append((src, a, b, cut(t) + sound.OFF, x))
    if tr: s = D + ('/voice_en_trial.wav' if en else '/voice_trial.wav'); o = 0 if en else .02; W += [(s, a - o, b - o, a, x) for a, b, x in sound.trial_words()]
    return sorted(W, key=lambda q: q[3])
v = ld(F); S = {}; bad = 0; n = 0; W = words()
for i in range(0, len(W)):
    s, a, b, t, x = W[i]; S.setdefault(s, ld(s)); b = max(b, a + .30); g = S[s][int(a * SR):int(b * SR)]
    if len(g) < 1500: continue
    i0 = max(0, int((t - .12) * SR)); w = v[i0:i0 + len(g) + int(.24 * SR)]
    if len(w) <= len(g): continue
    c = np.correlate(w, g, 'valid'); e = np.sqrt(np.convolve(w ** 2, np.ones(len(g)), 'valid') * np.sum(g ** 2)) + 1e-9; q = c / e; k = int(np.argmax(q)); off = (i0 + k) / SR - t; n += 1
    if q[k] < .5 or abs(off) > .06: bad += 1; print(f'  BAD {x!r} at {t:.2f}s match {q[k]:.2f} off {off:+.2f}s')
print(K, F.split('/')[-1], 'words checked', n, 'bad', bad); sys.exit(bad > n * .06)
