# English narration -> en/voice_fast.wav (without the follow line), en/follow.wav, en/trial.wav, word times, and keys.json: the Hebrew key words of the shots at the English times
import re, json, subprocess, os, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); SRC = D + '/en_b.mp3'; OFFS = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', D + '/en_a.mp3'])); TEMPO, KEEP, SR = 1.10, .15, 44100
W = [[float(a) - OFFS, float(b) - OFFS, w] for l in open(D + '/en/stt.txt') if l.startswith('    ') for w, a, b in re.findall(r'(\S+)@([\d.]+)-([\d.]+)', l) if float(a) >= OFFS - .05]
fix = {'1,': 'one,', '0,': 'zero,'}; W = [[max(0, a), b, fix.get(w, w)] for a, b, w in W]
x = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', SRC, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-']), np.int16).astype(np.float32) / 32768
o = subprocess.run(['ffmpeg', '-hide_banner', '-i', SRC, '-af', 'silencedetect=n=-38dB:d=0.12', '-f', 'null', '-'], capture_output=True, text=True).stderr; s = [float(v) for v in re.findall(r'silence_start: ([\d.\-]+)', o)]; e = [float(v) for v in re.findall(r'silence_end: ([\d.\-]+)', o)] + [len(x) / SR]
def seg(i, j, name):
    """words i..j-1 as one trimmed, slightly faster file; gives the new word times"""
    lo, hi = max(0, W[i][0] - .10), min(len(x) / SR, W[j - 1][1] + .25)
    if j < len(W): hi = min(hi, (W[j - 1][1] + W[j][0]) / 2 + .05)
    if i > 0: lo = max(lo, (W[i - 1][1] + W[i][0]) / 2)
    keep, p = [], lo
    for a, b in zip(s, e):
        if b <= lo or a >= hi: continue
        a, b = max(a, lo), min(b, hi); lead = a <= lo + .02
        if b - a > KEEP: c, d = (a if lead else a + KEEP * .6), b - (.03 if lead else KEEP * .4); (keep.append((p, c)) if c > p else 0); p = d
    if hi > p: keep.append((p, hi))
    def mp(t): return sum(min(max(t - a, 0), b - a) for a, b in keep) / TEMPO
    a_ = []
    for a, b in keep: q = x[int(a * SR):int(b * SR)].copy(); n = min(180, len(q) // 2); q[:n] *= np.linspace(0, 1, n); q[-n:] *= np.linspace(1, 0, n); a_.append(q)
    q = np.concatenate(a_); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 's16le', '-ac', '1', '-ar', str(SR), '-i', '-', '-af', f'atempo={TEMPO}', f'{D}/en/{name}.wav'], input=(q * 32767).astype(np.int16).tobytes(), check=True); return [[round(mp(a), 3), round(mp(b), 3), w] for a, b, w in W[i:j]], len(q) / SR / TEMPO
c = lambda w: re.sub(r'[^a-z\']', '', w.lower()); ws = [c(w[2]) for w in W]; F0 = ws.index('we'); F0 = next(i for i in range(len(ws)) if ws[i:i + 2] == ['we', 'explain']); F1 = ws.index('follow') + 1; T0 = next(i for i in range(len(ws)) if ws[i:i + 3] == ['this', 'code', 'steals'])
a, la = seg(0, F0, 'a'); b, lb = seg(F1, T0, 'b'); f, lf = seg(F0, F1, 'follow'); t, lt = seg(T0, len(W), 'trial')
subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', D + '/en/a.wav', '-i', D + '/en/b.wav', '-filter_complex', '[0:a][1:a]concat=n=2:v=0:a=1', D + '/en/voice_fast.wav']); os.remove(D + '/en/a.wav'); os.remove(D + '/en/b.wav')
E = a + [[p + la, q + la, w] for p, q, w in b]; json.dump(E, open(D + '/en/words_en.json', 'w')); json.dump(t, open(D + '/en/trial.json', 'w')); json.dump(dict(follow=lf, tap=f[-1][0]), open(D + '/en/follow.json', 'w'))
# Hebrew sentence -> English words, in order; '-' = in between
P = [('תולשים מהקוד הזה פינה שלמה, והוא עדיין נסרק.', 'rip whole - corner code it still scans'), ('אבל מסתירים לו פינה אחרת, והטלפון לא רואה כלום. למה?', 'but cover - different corner phone sees - nothing why'), ('כי בפינות יושבים שלושה ריבועים, שבכלל לא שייכים להודעה.', "because corners hold three squares aren't part - message"), ('הם הסימן שהטלפון מחפש.', "they're mark phone looking"),
     ('הממציא עבר על עיתונים וקרטונים,', 'the went through newspapers cardboard'), ('וחיפש צורה שכמעט לא מופיעה בשום מקום.', 'hunting shape almost never shows - anywhere'), ('ולמה רק שלושה?', 'and only three'), ('לפי הפינה הריקה, הטלפון יודע איפה למעלה, ואיפה למטה.', 'the - corner phone - which up and down'), ('וכל השאר? שחור זה אחת, לבן זה אפס,', 'and rest black is one white is zero'), ('וביחד הם כותבים הודעה.', 'and they spell message'),
     ('אבל תלשנו ממנה חתיכה. אז איך הוא יודע מה היה כתוב?', 'but ripped - piece so how - know what was there'), ('תקראו את זה. השלמתם לבד, נכון?', 'read - this filled yourself right'), ('גם הטלפון משלים.', 'your phone fills'), ('כי רק שליש מהריבועים הם ההודעה, וכל השאר רמזים, למקרה שמשהו ייקרע.', 'because only third squares are message all rest clues case something torn'), ('אז לתלוש לו פינה לא עובד. אבל מדבקה? עובדת מצוין.', "so ripping - - doesn't work but sticker works perfectly"),
     ('נוכלים מדביקים קוד שלהם מעל הקוד האמיתי, והטלפון לא מרגיש כלום.', "scammers stick code - top - one phone won't notice thing"), ('אז קוד קרוע? בסדר גמור.', 'so torn code totally fine'), ('קוד שמודבק על קוד? קודם תקלפו.', 'a stuck on code peel first')]
K, i = [], 0; cw = [c(w[2]) for w in E]
for he, en in P:
    h, g = he.split(), en.split(); assert len(h) == len(g), (he, en); L = []
    for w in g:
        if w == '-': L.append(None); continue
        k0 = i
        while i < len(cw) and cw[i] != w: i += 1
        assert i < len(cw), (w, cw[k0:k0 + 9])
        L.append(E[i][:2]); i += 1
    for j, w in enumerate(h):
        if L[j] is None: p = L[j - 1]; q = next(v for v in L[j + 1:] if v); m = (p[1] + q[0]) / 2; L[j] = [round(min(m, q[0] - .01), 3), round(q[0], 3)]
        K.append(L[j] + [w])
json.dump(K, open(D + '/en/keys.json', 'w'), ensure_ascii=False); print(la, la + lb, 'follow', lf, f, 'trial', t)
