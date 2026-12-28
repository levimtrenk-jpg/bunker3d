# frames (fNNNN.jpg, 30 fps) -> video: narration, captions of 1-3 words, hook title, action sound (no music), -14 LUFS / -1 dBTP
# python3 compose.py FRAMES OUT.mp4 DUR      (11.86 = sample)      env: PV=8 contact sheet, NOAUDIO=1, AUDIO=1 only sound
import json, subprocess, os, sys, re, math, glob, numpy as np, wave
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); sys.path[:0] = [D, R + '/common']; import sound
FR, OUTF, DUR = sys.argv[1], sys.argv[2], float(sys.argv[3]); W, H, FPS = 1080, 1920, 30; TMP = '/tmp/hsc' + ('_en' if os.environ.get('EN') else '') + ('_tr' if os.environ.get('TRIAL') else ''); os.makedirs(TMP, exist_ok=True); INS, SPL = 0.0, 999.0; T = lambda v: v + (INS if v > SPL else 0); EN, TRIAL, NPROF = bool(os.environ.get('EN')), bool(os.environ.get('TRIAL')), os.environ.get('NPROF', '')
import follow_card12 as FC; EN and FC.english(); CIN = float(os.environ.get('CIN', 46.0));          # voice v3: the follow card comes after the last word (card test: this video has it at the end)
CTAP = CIN + FC.TAP; OPEN, CUT0 = (3.0, 2.98) if TRIAL else (0.0, 0.0); SH = OPEN - CUT0          # film clock -> video clock: +SH
TW = [[0, .1, '']] * 4
if EN: _w = json.load(open(D + '/words_en.json')); WD = [(a, b, w) for a, b, w, f in _w['words'] if not f]; CTAP = next(a for a, b, w, f in _w['words'] if w == 'Follow!') + .06; TW = _w['trial']
else: WD = [(T(a), T(b), w) for w, a, b in json.load(open(D + '/words_v3.json'))]
FNT = R + ('/popcorn/rubik-la.ttf' if EN else '/popcorn/rubik-he.ttf'); CAPY = 1190; YEL, WH = (255, 217, 61, 255), (255, 255, 255, 255)
def rd(p): x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(float); return x
if not os.environ.get('NOAUDIO'):
    n = int(DUR * 48000); vo = np.zeros(n); s = int(SPL * 48000)
    if EN: a = rd(D + '/voice_en.wav')[:n]; vo[:len(a)] += a
    else:
        v = rd(D + '/voice_v3.mp3'); vo[:min(n, len(v))] += v[:n]; rms = lambda q: np.sqrt((q[np.abs(q) > .02] ** 2).mean())          # ONE take, never cut
        if DUR > CIN + .1: f_ = rd(FC.VOICE); f_ = f_ * rms(v) / rms(f_); o = int(CIN * 48000); m_ = min(len(f_), n - o); vo[o:o + m_] += f_[:m_]
    vo = vo * .9 / np.abs(vo).max(); fx = sound.track(DUR, T)
    if DUR > CTAP:
        for t_, p_, v_ in FC.sfx(CIN, CTAP): x_ = rd(p_); x_ = x_ / np.abs(x_).max() * v_ * .20; o = int(t_ * 48000); fx[o:o + len(x_)] += x_[:n - o]
    if TRIAL:
        tv = rd(D + ('/voice_en_trial.wav' if EN else '/voice_trial.mp3')); tv = tv * .9 / np.abs(tv).max(); c0 = int(CUT0 * 48000); o_ = np.zeros(int(OPEN * 48000)); o_[:len(tv)] += tv[:len(o_)]; vo = np.concatenate([o_, vo[c0:]]); fx = np.concatenate([sound.opening(OPEN), fx[c0:]]); n = len(vo)
    e = np.sqrt(np.convolve(vo ** 2, np.ones(4800) / 4800, 'same')); duck = 1 - .45 * np.clip(e / .08, 0, 1); k = int(.12 * 48000); duck = np.convolve(duck, np.ones(k) / k, 'same'); mix = vo + fx * duck * float(os.environ.get('FX', .78)); print('voice rms', np.sqrt((vo ** 2).mean()), 'fx rms', np.sqrt((fx ** 2).mean()))
    def wr(p, x): w = wave.open(p, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    wr(TMP + '/raw.wav', mix * .7); wr(TMP + '/fx.wav', fx)
    def loud(f): o = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'loudnorm=I=-14:TP=-1.5:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; return json.loads(o[o.rindex('{'):o.rindex('}') + 1])
    g = -14 - float(loud(TMP + '/raw.wav')['input_i'])
    for _ in range(8):
        subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', TMP + '/raw.wav', '-af', f'volume={g:.2f}dB,alimiter=limit=0.80:level=false', '-ar', '48000', TMP + '/mix.wav']); q = loud(TMP + '/mix.wav'); print('LUFS', q['input_i'], 'TP', q['input_tp'])
        if abs(float(q['input_i']) + 14) < .15: break
        g += -14 - float(q['input_i'])
if os.environ.get('AUDIO'): sys.exit()
NEW = set('על מילגרם נתן לאנשים באמצע'.split()); KEY = set('vanished 1967 crazy milgram america man city directly friend six steps hundred thousand everyone earth strangers ישר צעדים כולם בעולם חברים זרים נעלם 1967 מטורף כולנו סטנלי מילגרם מכתבים אמריקה איש רחוקה כתובת אסור לחבר קרוב חבר שישה מאה אלפים מיליון העולם פייסבוק שלושה וחצי לכוכב מפורסם רחוקים'.split()); clean = lambda w: re.sub(r'[.,?!:]+$', '', w); iskey = lambda w: w.lower().strip('.,?!:') in KEY if EN else w in KEY or w[1:] in KEY
HOOK_END = 2.94 if not EN else 2.50; pages, cur = [], []
for a, b, w in WD:
    if a < HOOK_END - .02: continue
    if cur and (len(' '.join(clean(x[2]) for x in cur)) + 1 + len(clean(w)) > (15 if EN else 13) or len(cur) == 3 or re.search(r'[.,?!:]$', cur[-1][2]) or a - cur[-1][1] > .30 or (w in NEW and a < 12)): pages.append(cur); cur = []
    cur.append((a, b, w))
pages.append(cur); LINK = set(("a an the to of in on and as but if so it he you we we're he's it's your" if EN else 'על עד לא רק של את אם זה אין יש כל אבל אז').split())
for i in range(len(pages) - 1):          # a page never ends on a small linking word, and no lonely word after a full page
    a, b = pages[i], pages[i + 1]
    if a[0][0] > 12 and len(a) > 1 and not re.search(r'[.,?!:]$', a[-1][2]) and ((a[-1][2].lower() if EN else a[-1][2]) in LINK or (len(b) == 1 and len(a) == 3)) and len(' '.join(clean(x[2]) for x in [a[-1]] + b)) <= 14: b.insert(0, a.pop())
caps = [[p[0][0], p[-1][1], [clean(x[2]) for x in p]] for p in pages]
for i, c in enumerate(caps): nx = caps[i + 1][0] if i + 1 < len(caps) else c[1] + .4; c[1] = min(nx, c[1] + .40)
_c = {}
def text(words, size=112, stroke=12, allk=None, wide=745):
    k = (tuple(words), size, allk)
    if k in _c: return _c[k]
    f = ImageFont.truetype(FNT, size); fl = ImageFont.truetype(R + '/popcorn/rubik-la.ttf', size); d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); sg = lambda w: re.findall(r'\d+|[^\d]+', w); an = 'ls'
    def box(w):          # digits come from the latin font: the hebrew one has none
        x = 0; t_, b_ = 0, 0
        for q in sg(w): g_ = fl if q[0].isdigit() else f; z = d.textbbox((0, 0), q, font=g_, anchor=an); x += z[2] - z[0] + (0 if x == 0 else size * .03); t_, b_ = min(t_, z[1]), max(b_, z[3])
        return (0, t_, int(x), b_)
    def put(dd, x, y, w, **k_):          # right to left
        x += box(w)[2]
        for q in sg(w): g_ = fl if q[0].isdigit() else f; z = d.textbbox((0, 0), q, font=g_, anchor=an); x -= z[2] - z[0]; dd.text((x - z[0], y), q, font=g_, anchor=an, **k_); x -= size * .03
    bb = [box(w) for w in words]; sp = int(size * .27); ws = [b[2] - b[0] for b in bb]; tw = sum(ws) + sp * (len(words) - 1)
    if tw > wide: return text(words, int(size * (wide - 5) / tw), stroke, allk, wide)
    top = min(b[1] for b in bb); bot = max(b[3] for b in bb); w_, h_ = tw + 90, bot - top + 90
    def layer(fill, sc):
        im = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); x = w_ - 45
        for w, b, ww in (zip(words[::-1], bb[::-1], ws[::-1]) if EN else zip(words, bb, ws)): x -= ww; put(dd, x - b[0], 45 - top, w, fill=fill or (YEL if (allk if allk is not None else iskey(w)) else WH), stroke_width=stroke, stroke_fill=sc); x -= sp
        return im
    im = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); im.alpha_composite(layer((0, 0, 0, 170), (0, 0, 0, 170)).filter(ImageFilter.GaussianBlur(9)), (0, 6)); im.alpha_composite(layer(None, (10, 10, 12, 255))); _c[k] = im; return im
ease = lambda x: 1 - (1 - max(0, min(1, x))) ** 3
def paste(fr, l, cx, cy, sc=1.0, al=1.0):
    if sc != 1.0: l = l.resize((max(1, int(l.width * sc)), max(1, int(l.height * sc))), Image.LANCZOS)
    if al < 1: l = l.copy(); l.putalpha(l.getchannel('A').point(lambda p: int(p * al)))
    x, y = int(cx - l.width / 2), int(cy - l.height / 2); fr.alpha_composite(l, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
def tag(t, size=64, pin=70):
    """pin 0 = the plate alone: the leader line to a place at its side is drawn on the frame"""
    f = ImageFont.truetype(FNT, size); bb = ImageDraw.Draw(Image.new('RGBA', (8, 8))).textbbox((0, 0), t, font=f); w_, h_ = bb[2] - bb[0] + 64, bb[3] - bb[1] + 44; im = Image.new('RGBA', (w_, h_ + pin), (0, 0, 0, 0)); d = ImageDraw.Draw(im); (d.line((w_ / 2, h_ - 4, w_ / 2, h_ + pin - 12), fill=YEL, width=6), d.ellipse((w_ / 2 - 10, h_ + pin - 20, w_ / 2 + 10, h_ + pin), fill=YEL)) if pin else 0; d.rounded_rectangle((0, 0, w_ - 1, h_ - 1), 24, fill=(12, 12, 12, 225), outline=YEL, width=5); d.text((32 - bb[0], 22 - bb[1]), t, font=f, fill=YEL); return im
LAB = json.load(open(D + '/labels.json')) if os.path.exists(D + '/labels.json') else []          # [text, from, to, [[t, x, y] ...]]: the pin point follows the place on screen
LEN = {'חיפה': 'Haifa', 'ירושלים': 'Jerusalem', 'בבל': 'Babylon'}; HT = ([(('6', 'strangers'), -.2), (('1', 'letter'), .9)] if TRIAL else [(('A', 'letter', 'vanished'), -.2), (('in', '1967'), .92)]) if EN else [(('שישה', 'זרים'), -.2), (('ומכתב', 'אחד'), .9)] if TRIAL else [(('מכתב', 'נעלם'), -.2), (('ב-1967',), .92)]
T1, T2 = text(list(HT[0][0]), 128, 14, False, 850), text(list(HT[1][0]), 128, 14, True, 850); HE_ = OPEN if TRIAL else HOOK_END
def flat(t_, size=50):
    """last-second line, no pointer"""
    he, la = ImageFont.truetype(R + '/popcorn/rubik-he.ttf', size), ImageFont.truetype(R + '/popcorn/rubik-la.ttf', size); d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); ps = t_.split(' ')[::-1] if EN else t_.split(' '); sp = int(size * .26); bb = [d.textbbox((0, 0), p, font=la if p.isascii() else he, anchor='ls') for p in ps]; w = sum(b[2] - b[0] for b in bb) + sp * (len(ps) - 1) + 64; h = int(size * 1.8); im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w - 1, h - 1), 26, fill=(12, 12, 12, 225), outline=YEL, width=5); x = w - 32
    for p, b in zip(ps, bb): q = b[2] - b[0]; x -= q; d.text((x - b[0], int(h * .67)), p, font=la if p.isascii() else he, fill=YEL if p.isdigit() else WH, anchor='ls'); x -= sp
    return im
ENDL = flat(f'{NPROF} more like this on the profile' if EN else f'עוד {NPROF} סרטונים כאלה בפרופיל') if NPROF else None
def overlay(fr, t):
    """t = video clock"""
    if t < HE_:
        o = 1 - ease((t - HE_ + .14) / .14)
        for l, y, t0 in ((T1, 330, HT[0][1]), (T2, 480, HT[1][1])):
            if t >= t0: k = ease((t - t0) / .16); paste(fr, l, 505, y, .84 + .16 * k, min(1, k * 1.3) * o)
        return fr
    t -= SH
    if DUR > CTAP: FC.draw(fr, t, CIN, CTAP)
    if DUR > CTAP and FC.visible(t, CIN, CTAP): return fr
    if ENDL and t > DUR - 1.0: k = ease((t - DUR + 1.0) / .18); paste(fr, ENDL, 505, 400 - 16 * (1 - k), .92 + .08 * k, k)
    for tx, a, b, P, *off in LAB:
        tx = LEN.get(tx, tx) if EN else tx          # off = [dx, dy]: the plate stands aside so two names never touch
        if not a <= t < b: continue
        P = np.array(P); x, y = np.interp(t, P[:, 0], P[:, 1]), np.interp(t, P[:, 0], P[:, 2]); k = ease((t - a) / .18); al = k * (1 - ease((t - b + .12) / .12))
        if off: dx, dy = off[0]; o = Image.new('RGBA', fr.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o); d.line((x + dx, y + dy, x, y), fill=YEL, width=6); d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=YEL); paste(fr, o, fr.width / 2, fr.height / 2, 1.0, al); paste(fr, tag(tx, pin=0), x + dx, y + dy, 1.0, al)
        else: l = tag(tx); paste(fr, l, x, y - l.height / 2 - 14 * (1 - k), 1.0, al)
    for a, b, w in caps:
        if a <= t < b: k = ease((t - a) / .09); paste(fr, text(w), 540, CAPY, .90 + .10 * k, min(1, .4 + .6 * k)); break
    return fr
fs = sorted(glob.glob(FR + '/f[0-9]*.*g')); idx = {int(re.findall(r'f(\d+)', os.path.basename(f))[0]): f for f in fs}; NF = round((DUR + SH) * FPS); FI = lambda i: (89910 + i) if TRIAL and i < round(OPEN * FPS) else i - round(SH * FPS); miss = [i for i in range(NF) if FI(i) not in idx]; print('missing frames', len(miss), miss[:20])
def glow(im, gk=1.0):
    """halo of the fires in the evening air: only bright warm light spreads"""
    a = np.asarray(im.resize((W // 4, H // 4), Image.BILINEAR), np.float32) / 255; m = np.clip((a[..., 0] - .80) / .2, 0, 1) * np.clip((a[..., 0] - a[..., 2] - .22) / .3, 0, 1); b = Image.fromarray((np.clip(a * m[..., None], 0, 1) * 255).astype(np.uint8)); h1, h2, h3 = [np.asarray(b.filter(ImageFilter.GaussianBlur(r)).resize((W, H), Image.BILINEAR), np.float32) for r in (3, 10, 34)]; x = np.asarray(im, np.float32); add = h1 * np.array([.18, .10, .03]) + h2 * np.array([.42, .20, .05]) + h3 * np.array([.55, .22, .05]); x = 255 - (255 - x) * (1 - np.clip(add * gk, 0, 235) / 255); l = x.mean(-1, keepdims=True); x = l + (x - l) * 1.06; return Image.fromarray(np.clip(x, 0, 255).astype(np.uint8))
sys.path.insert(0, R + '/qr')
try: from steady import steady
except ImportError: steady = lambda im, nb: im          # no cv2 here: frames go in as they are
_f = open(D + '/film67.py').read(); CUTS = {round(q[1] * FPS) for q in eval(re.search(r'SHOTS = (\[.*?\)\])', _f, re.S).group(1))}
def pic(k): return np.asarray(Image.open(idx[k]).convert('RGB').resize((W, H), Image.LANCZOS))
def calm(k):
    """the frame averaged with its neighbours of the same shot, moved onto it: no crawling texture"""
    nb = [q for q, ok in ((k - 1, k not in CUTS), (k + 1, k + 1 not in CUTS)) if ok and q in idx]; return steady(pic(k), [pic(q) for q in nb]) if nb and not os.environ.get('PV') else pic(k)
def one(i):
    j = FI(i); k = j if j in idx else max((q for q in idx if q <= j), default=min(idx)); im = Image.fromarray(calm(k)).filter(ImageFilter.UnsharpMask(1.1, 30, 2)); t = j / FPS
    if DUR > CTAP and CIN <= t < CTAP + FC.HOLD: a = ease((t - CIN) / FC.IN) * (1 - ease((t - CTAP - FC.HOLD + FC.OUT) / FC.OUT)); im = im.filter(ImageFilter.GaussianBlur(4 * a)) if a > .02 else im
    gk = .5 if 4.48 <= t < 5.66 or t > 28.1 else 0
    return overlay((glow(im, gk) if gk else im).convert('RGBA')          # no fire in that shot: the sunset alone must not veil the city
                   , i / FPS).convert('RGB').tobytes()
from multiprocessing import get_context
if os.environ.get('PV'):
    q = list(range(0, NF, int(os.environ['PV']))); c = 10; q += [NF - 1] * (-len(q) % c)
    with get_context('fork').Pool(4) as p: t = [np.asarray(Image.frombytes('RGB', (W, H), x).resize((216, 384))) for x in p.imap(one, q)]
    Image.fromarray(np.concatenate([np.concatenate(t[k:k + c], 1) for k in range(0, len(q), c)])).save(OUTF + '.jpg'); sys.exit()
pw = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', TMP + '/mix.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{DUR + SH:.3f}', OUTF], stdin=subprocess.PIPE)
with get_context('fork').Pool(4) as p:
    for b in p.imap(one, range(NF), chunksize=4): pw.stdin.write(b)
pw.stdin.close(); pw.wait(); print('done', OUTF)
