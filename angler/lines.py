# narration plan of every version: which piece of which recording plays when, and the caption words in film time
import json, os, re, subprocess, difflib, numpy as np, wave
SR = 44100
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
#        start on the Hebrew clock, end of the slot, line
EN = [(.06, 1.50, "This fish is wearing her boyfriend."), (1.53, 5.12, "He's this lump on her belly, and once, he was a whole fish of his own."),
      (5.20, 8.47, "Some anglerfish live so deep that it's completely dark,"), (8.50, 11.90, "and down there, a male may only ever meet one female."),
      (11.95, 13.22, "So the moment he finds her,"), (13.25, 15.42, "he bites down, and never lets go."), (15.45, 17.52, "She can be sixty times longer than he is,"), (17.55, 19.05, "so she hardly feels it."),
      (19.09, 24.15, "But slowly, his mouth dissolves into her skin, and now he couldn't leave even if he wanted to."), (24.24, 26.55, "Then, her blood starts flowing through him too."), (26.58, 28.50, "When she eats, he gets fed."),
      ('F', None, "We explain something new every day. Follow!"),
      (28.63, 33.33, "Now there's no one left to search for, so his eyes shrink, and disappear."), (33.38, 37.32, "His gut goes next, until all that's left is a sperm bank with a pulse."),
      (37.36, 40.48, "Your body would attack him, like a rejected transplant."), (40.52, 42.70, "But hers just lets him in."), (42.79, 45.35, "And one female was found carrying eight."),
      (45.39, 49.70, "So if your partner is a little clingy, remember, it can always get worse."), (49.74, 51.55, "At least you're not wearing them.")]
TR_HE = [[0, .40, 'העין'], [.48, .80, 'הזאת'], [.88, 1.28, 'עומדת'], [1.36, 2.0, 'להיעלם.'], [2.32, 3.16, 'לתמיד.'], [3.36, 3.52, 'כי'], [3.60, 3.84, 'הדג'], [3.92, 4.16, 'הזה'], [4.28, 4.64, 'נדבק'], [4.76, 5.12, 'לחברה'], [5.20, 5.52, 'שלו.']]
TR_EN = [[.162, .322, 'This'], [.402, .642, 'eye'], [.722, .802, 'is'], [.962, 1.122, 'about'], [1.202, 1.282, 'to'], [1.362, 2.402, 'disappear.'], [2.642, 3.282, 'Forever.'], [3.442, 3.602, 'Because'], [3.682, 3.842, 'this'], [3.922, 4.162, 'fish'], [4.242, 4.402, 'got'], [4.442, 4.642, 'stuck'], [4.682, 4.722, 'to'], [4.802, 4.882, 'his'], [4.962, 5.842, 'girlfriend.']]
def en_words(D):
    """the known text laid over the recogniser's word times"""
    W = [[float(a), float(b), w] for ln in open(f'{D}/en/stt_A.txt') if ln.startswith('    ') for w, a, b in re.findall(r'(\S+?)@([\d.]+)-([\d.]+)', ln)]
    toks = [(k, w) for k, (_, _, t) in enumerate(EN) for w in t.split()]; A = [norm(w) for _, w in toks]; B = [norm(w[2]) for w in W]; m = {}
    for a, b, n in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
        for i in range(n): m[a + i] = W[b + i]
    out = []
    m = {i: ([33.12, 33.66, x[2]] if toks[i][1] == 'Follow!' else x) for i, x in m.items()}          # the recogniser cuts this word short
    for i, (k, w) in enumerate(toks):
        if i in m: a, b = m[i][:2]
        else:
            p = next((m[j][1] for j in range(i - 1, -1, -1) if j in m), 0); n = next((m[j][0] for j in range(i, len(toks)) if j in m), p + .3); g = [j for j in range(len(toks)) if j not in m and max([q for q in m if q < j], default=-1) == max([q for q in m if q < i], default=-1)]; u = g.index(i); a, b = p + (n - p) * u / len(g), p + (n - p) * (u + 1) / len(g)
        out.append((k, a, b, w))
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{D}/en/takeA.mp3', '-af', 'silencedetect=n=-38dB:d=0.12', '-f', 'null', '-'], capture_output=True, text=True).stderr; S = list(zip([float(x) for x in re.findall(r'silence_start: ([\d.]+)', e)], [float(x) for x in re.findall(r'silence_end: ([\d.]+)', e)]))          # line edges snap to the real pauses
    for i, (k, a, b, w) in enumerate(out):
        if i and out[i - 1][0] != k: a = next((q for p, q in S if p - .15 <= a < q), a)
        if i + 1 == len(out) or out[i + 1][0] != k: b = next((p for p, q in S if p - .45 < b < q and p > a + .1), b)
        out[i] = (k, a, max(b, a + .05), w)
    print('matched', len(m), 'of', len(toks)); return out
def plan(D, en, trial, T, DUR, FOL, SPL):
    fast, clips, words = f'{D}/voice_fast.wav', [], []; O = T(0) - .10; LS = dict(hook=T(1.45), title=1.55, t1=.10, t2=.48)
    if trial:
        f, tr = (f'{D}/en/trial.mp3', TR_EN) if en else (f'{D}/trial_he.mp3', TR_HE); a0 = tr[0][0]; sp = (tr[-1][1] - a0) / 4.88; clips.append((f, max(0, a0 - .02), tr[-1][1] + .12, .06, sp)); w = [[.08 + (a - a0) / sp, .08 + (b - a0) / sp, x] for a, b, x in tr]
        k = next(i for i, x in enumerate(w) if x[2] in ('כי', 'Because')); words += w[k - 1:]; LS.update(hook=w[k - 1][0], title=w[k][0] - .06, t1=w[0][0], t2=w[2][0] if not en else w[5][0])
    if not en:
        W = json.load(open(f'{D}/words.json')); c0 = 1.45 if trial else 0; clips += [(fast, c0, SPL, T(c0), 1), (FOL, 0, 2.2, T(SPL) + .06, 1), (fast, SPL, 99, T(SPL) + 2.30, 1)]; words += [[T(a), T(b), w] for a, b, w in W if a >= c0]; return clips, words, LS
    w = en_words(D); f = f'{D}/en/takeA.mp3'; end = 0
    for k, (s0, s1, t) in enumerate(EN):
        if trial and k == 0: continue
        q = [x for x in w if x[0] == k]; a, b = q[0][1], q[-1][2]; nxt = [x[1] for x in w if x[0] == k + 1]; prv = [x[2] for x in w if x[0] == k - 1]; at = T(SPL) + .10 if s0 == 'F' else T(s0) + .02; slot = 1.98 if s0 == 'F' else s1 - s0; at = max(at, end + .05)
        sp = min(1.40 if s0 == 'F' else 1.32, max(1.0, (b - a) / max(.4, (at + slot - at)))); pa = min(.06, (a - prv[0]) / 2) if prv else min(.05, a); pb = min(.10, (nxt[0] - b) / 2) if nxt else .15; pa, pb = max(0, pa), max(0, pb); clips.append((f, a - pa, b + pb, at - pa / sp, sp)); end = at + (b - a) / sp
        ws = [[at + (x[1] - a) / sp, at + (x[2] - a) / sp, x[3]] for x in q]; print(f'{at:6.2f} {end:6.2f} slot {slot:4.2f} x{sp:.2f} {t}')
        if s0 == 'F': LS['tap'] = ws[-1][0] + .12
        else: words += ws
    if not trial: LS['t2'] = next(x[0] for x in words if x[2] == 'her') - .04; LS['title'] = LS['hook'] = next(x[0] for x in words if x[2] == "He's") - .04
    return clips, words, LS
def build(clips, DUR, out):
    mix = np.zeros(int(DUR * SR) + SR, np.float32)
    for f, a, b, at, sp in clips:
        b = min(b, float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))); x = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f, '-af', f'atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS' + (f',atempo={sp:.4f}' if abs(sp - 1) > .004 else ''), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']), np.float32).copy()
        n = min(int(.006 * SR), len(x) // 2); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); i = max(0, int(at * SR)); x = x[:len(mix) - i]; mix[i:i + len(x)] += x
    # even loudness from the first line to the last (the raw take fades by 8 dB): slow gain that follows the spoken parts only
    from scipy.ndimage import uniform_filter1d, gaussian_filter1d; hop = SR // 50; nb = len(mix) // hop; e = (mix[:nb * hop].reshape(nb, hop) ** 2).mean(1); e4 = uniform_filter1d(e, 20); on = e > 10 ** (-3.8); w = gaussian_filter1d(on.astype(float), 45); lv = gaussian_filter1d(np.where(on, 10 * np.log10(e4 + 1e-9), 0), 45) / np.maximum(w, 1e-3); lv = np.where(w > 1e-3, lv, lv[on].mean()); tgt = -18.5; gain = np.clip(tgt - lv, -7, 9); print('voice level before', np.percentile(lv[on], [5, 50, 95]).round(1)); mix = mix * 10 ** (np.interp(np.arange(len(mix)) / hop, np.arange(nb), gain) / 20)
    mix = mix[:int(DUR * SR)]; mix[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR)); w = wave.open(out, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
