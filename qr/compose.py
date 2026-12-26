# frames (fNNNN.png, 30 fps) -> finished video.  python3 compose.py FRAMES OUT.mp4 [DUR]     PV=30: one tile a second instead of the video
import json, subprocess, os, sys, re, glob, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); sys.path[:0] = [D, R + '/common']
import sound; from sound import T, CIN, CTAP, SPL, S_, at, A0
FR, OUTF = sys.argv[1], sys.argv[2]; W, H, FPS = 1080, 1920, 30; END = T(sound.W_[-1][1]) + .55; DUR = float(sys.argv[3]) if len(sys.argv) > 3 else END; FULL = DUR > T(22); TMP = f"/tmp/qrc{'_en' if os.environ.get('EN') else ''}{'_tr' if os.environ.get('TRIAL') else ''}"; os.makedirs(TMP, exist_ok=True)
import follow_card12 as FC
EN, TRIAL = sound.EN, bool(os.environ.get('TRIAL')); D_ = sound.LD; WT = [(a - sound.HEAD, b - sound.HEAD, w) for a, b, w in sound.en_fit()[1]] if EN else sound.W_          # words for the captions
if EN: FC.english()
if not os.environ.get('PV') and not os.environ.get('LIST'): sound.master(DUR, TMP + '/mix.wav', FULL)
OFF = sound.trial(TMP + '/tr.wav') if TRIAL and not os.environ.get('LIST') else 0.0
if TRIAL and os.path.exists(TMP + '/mix.wav') and not os.environ.get('PV'): subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', TMP + '/tr.wav', '-i', TMP + '/mix.wav', '-filter_complex', f'[0:a]aresample=48000,atrim=0:{round(OFF * 30) / 30:.5f},apad=whole_dur={round(OFF * 30) / 30:.5f}[a];[1:a]aresample=48000[b];[a][b]concat=n=2:v=0:a=1', TMP + '/both.wav'])
if os.environ.get('AUDIO'): sys.exit()
B = ImageFont.Layout.BASIC; FHE, FLA = R + '/popcorn/rubik-he.ttf', R + '/popcorn/rubik-la.ttf'; YEL, WH = (255, 217, 61, 255), (255, 255, 255, 255); CAPS = dict(s01=1480, s02=1480, s03=1470, s04=1480, s16=1500); SH = [(n, a, S_[i + 1][1] if i + 1 < len(S_) else 99) for i, (n, a) in enumerate(S_)]; FORCE = {'פינה', 'מסתירים', 'והוא', 'והטלפון', 'למה', 'כי', 'שבכלל', 'הם'}          # caption height per shot: never on the action
HOOK = 1.22; KEY = set('פינה נסרק הפינה כלום למה שלושה ריבועים להודעה הסימן מחפש קרטונים הריקה למעלה למטה אחת אפס הודעה תלשנו איך לבד משלים שליש רמזים מדבקה נוכלים האמיתי קרוע קודם תקלפו'.split()); clean = lambda w: re.sub(r'[.,?!:]+$', '', w)
WA = [[T(a), T(b), w] for a, b, w in WT]
if EN: FORCE = {'and', 'and your', 'Why', 'Because', "that", "They're", 'But'}; KEY = set('corner scans nothing Why three squares message mark looking inventor shape empty up down one zero ripped yourself fills third clues torn sticker Scammers real Peel'.split())
LIM = 15 if EN else 13; pages, cur = [], []
for a, b, w in WA:
    if cur and ((clean(w) in FORCE) or len(' '.join(clean(x[2]) for x in cur)) + 1 + len(clean(w)) > LIM or len(cur) == 3 or re.search(r'[.,?!]$', cur[-1][2]) or (a - cur[-1][1] > .30)): pages.append(cur); cur = []
    cur.append((a, b, w))
pages.append(cur); caps = [[max(p[0][0], HOOK - .08), p[-1][1], [clean(x[2]) for x in p]] for p in pages if p[-1][1] > HOOK + .2]          # the title leaves before the phone slides in under it
for i, c in enumerate(caps): n = caps[i + 1][0] if i + 1 < len(caps) else c[1] + .5; c[1] = min(n, c[1] + (.04 if c[2][-1] == 'כלום' and c[0] < 8 else .40))          # gone before the camera drops to the phone
if os.environ.get('LIST'): print(' | '.join(' '.join(c[2]) for c in caps)); sys.exit()
_c = {}
def text(words, size=112, stroke=12, key=KEY):
    if EN: words = [w[::-1] for w in words][::-1]; key = {q[::-1] for q in key}          # drawn from the right, so mirrored twice
    k = (tuple(words), size)
    if k in _c: return _c[k]
    f = ImageFont.truetype(FHE, size, layout_engine=B); fl = ImageFont.truetype(FLA, size, layout_engine=B); he = lambda c: '\u0590' <= c <= '\u05ff'; sp = int(size * .27); ws = [sum((f if he(c) else fl).getlength(c) for c in w) for w in words]; bb = f.getbbox('םק'); w_ = int(sum(ws) + sp * (len(words) - 1) + 100); h_ = bb[3] - bb[1] + 130
    def layer(fill, st, sc):
        im = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for ps in ((st, 0) if st else (0,)):          # outline of the whole word first, then the letters on top
            x = w_ - 50
            for w, ww in zip(words, ws):
                for c in w: q = f if he(c) else fl; x -= q.getlength(c); d.text((x, 55 - bb[1]), c, font=q, fill=fill or (YEL if w in key else WH), stroke_width=ps, stroke_fill=sc) if ps or not st else d.text((x, 55 - bb[1]), c, font=q, fill=fill or (YEL if w in key else WH))
                x -= sp
        return im
    sh = layer((0, 0, 0, 170), stroke, (0, 0, 0, 170)).filter(ImageFilter.GaussianBlur(9)); im = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); im.alpha_composite(sh, (0, 6)); im.alpha_composite(layer(None, stroke, (10, 10, 12, 255))); _c[k] = im; return im
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def paste(fr, l, cx, cy, sc=1.0, al=1.0):
    if sc != 1.0: l = l.resize((max(1, int(l.width * sc)), max(1, int(l.height * sc))), Image.LANCZOS)
    if al < 1: l = l.copy(); l.putalpha(l.getchannel('A').point(lambda p: int(p * al)))
    fr.alpha_composite(l, (int(cx - l.width / 2), int(cy - l.height / 2)))
T1, T2 = (text(['Ripped'], 140, 16, set()), text(['still', 'works'], 140, 16, {'works'})) if EN else (text(['קרוע'], 150, 16, set()), text(['ועדיין', 'עובד'], 150, 16, {'עובד'}))
TT = [text(w, 124, 15, k) for w, k in (((['This', 'code'], {'x'}), (['steals', 'money'], {'steals', 'money'}), (['The', 'real', 'one'], {'real'}), (['is', 'underneath'], {'underneath'})) if EN else ((['הקוד', 'הזה'], {'x'}), (['גונב', 'לכם', 'כסף'], {'גונב', 'כסף'}), (['האמיתי'], {'האמיתי'}), (['מסתתר', 'מתחתיו'], {'מתחתיו'})))]
def pill(word):
    """part label: black pill, yellow border, yellow letters"""
    k = ('pill', word)
    if k not in _c:
        f = ImageFont.truetype(FHE, 66, layout_engine=B); g = ImageFont.truetype(FLA, 66, layout_engine=B); q = lambda c: f if '\u0590' <= c <= '\u05ff' or c == ' ' else g; w = int(sum(q(c).getlength(c) for c in word)); im = Image.new('RGBA', (w + 84, 112), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((3, 3, w + 80, 108), 52, fill=(14, 14, 16, 240), outline=YEL, width=6); x = w + 42; bb = f.getbbox('םק')
        for c in word: x -= q(c).getlength(c); d.text((x, 56 - (bb[1] + bb[3]) / 2), c, font=q(c), fill=YEL)
        _c[k] = im
    return _c[k]
#         from   to    word    centre of the pill   the point it names
LAB = json.load(open(D + '/labels.json')) if os.path.exists(D + '/labels.json') else []
def labels(fr, t):
    for a, b, w, P in LAB:
        if a <= t < b:
            k = ease((t - a) / .16) * (1 - ease((t - b + .12) / .12)); q = [[float(np.interp(t, [p[0] for p in P], [p[i] for p in P])) for i in range(1, 5)]][0]; x, y, u, v = q; d = ImageDraw.Draw(fr); e = min(1, k * 1.2); X, Y = x + (u - x) * e, y + (v - y) * e; d.line((x, y, X, Y), fill=(14, 14, 16, 255), width=13); d.line((x, y, X, Y), fill=YEL, width=6)
            if k > .8: d.ellipse((u - 13, v - 13, u + 13, v + 13), fill=YEL, outline=(14, 14, 16, 255), width=4)
            paste(fr, pill(w), x, y, .7 + .3 * k, min(1, k * 1.4))
def opening(fr, t):
    """the trial opening: its own title, two halves"""
    m = json.load(open(D_ + '/trial.json')); h = m[5][0] - .05; q = TT[:2] if t < h else TT[2:]; t0 = -.2 if t < h else h; k = ease((t - t0) / .14); [paste(fr, l, 540, y, .84 + .16 * k, min(1, k * 1.3)) for l, y in zip(q, (1385, 1515))]; return fr
def card(fr, t):
    """test of 27.12: the v11 card for one second, higher up, so the caption under it goes on"""
    V = FC._C; e = CIN + sound.CLEN; a = ease((t - CIN + 1 / 30) / .10) * (1 - ease((t - e + .12) / .12))
    if a <= .01: return
    fr.alpha_composite(Image.new('RGBA', fr.size, (0, 0, 0, int(45 * a)))); im, P = V._panel(0 if t < CTAP else 1 if t < CTAP + .09 else 2)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda p: int(p * a)))
    fr.alpha_composite(im, (V.X0 - P, 930 - P + int(40 * (1 - a))))
def overlay(fr, t):
    labels(fr, t)
    if t < HOOK:
        o = 1 - ease((t - HOOK + .14) / .14)
        for l, y, t0 in ((T1, 1210, -.2), (T2, 1375, -.2)):
            if t >= t0: k = ease((t - t0) / .16); paste(fr, l, 440, y, .82 + .18 * k, min(1, k * 1.3) * o)
        return fr
    if FULL and CIN <= t < CIN + sound.CLEN: card(fr, t)
    for a, b, w in caps:
        if a <= t < b: k = ease((t - a) / .09); paste(fr, text(w), 540, next(CAPS.get(n, 1470) for n, s0, s1 in SH if (a + b) / 2 < s1), .90 + .10 * k, min(1, .4 + .6 * k)); break
    return fr
idx = {int(re.findall(r'f(\d+)', os.path.basename(f))[0]): f for f in glob.glob(f'{FR}/f[0-9]*.*')}; NO = round(OFF * FPS); I0 = 0
if TRIAL: import film_times; I0 = film_times.TR0 * FPS
NF = round(DUR * FPS) + NO; at_ = lambda i: I0 + i if i < NO else i - NO; miss = [i for i in range(NF) if at_(i) not in idx]; print('missing frames', len(miss), miss[:10])
import steady as ST, bisect
CACHE = os.environ.get('CACHE', '/tmp/qr_calm'); os.makedirs(CACHE, exist_ok=True)
step = int(os.environ.get('PV', 0)); CUT = [round(a * FPS) for n, a, b in SH] + [round(END * FPS)]; shot_of = lambda i: bisect.bisect_right(CUT, i)
import patch as PA; PT = PA.index(os.environ['PATCH']) if EN and os.environ.get('PATCH') else {}
def pic(k):
    im = Image.open(idx[k]).convert('RGB'); PA.lay(im, PT.get(f'f{k:04d}', [])); return im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS)
def one(j):
    i = at_(j); k = i if i in idx else max((q for q in idx if q <= i), default=min(idx)); im = pic(k)
    if not step and os.environ.get('STEADY', '1') == '1':
        cf = f"{CACHE}/{'en' if f'f{k:04d}' in PT else 'he'}_{k:04d}.jpg"          # the calm frame is worked out once and shared by all four versions
        if os.path.exists(cf): im = Image.open(cf).convert('RGB')
        else: im = Image.fromarray(ST.steady(np.asarray(im), [np.asarray(pic(q)) for q in (k - 1, k + 1) if q in idx and shot_of(q) == shot_of(k)])); tm = f'{cf}.{os.getpid()}'; im.save(tm, 'JPEG', quality=97, subsampling=0); os.replace(tm, cf)
    if os.environ.get('SHARP', '1') == '1': im = im.filter(ImageFilter.UnsharpMask(1.2, 35, 2))
    return (opening(im.convert('RGBA'), j / FPS) if j < NO else overlay(im.convert('RGBA'), i / FPS)).convert('RGB').tobytes()
from multiprocessing import get_context
step = int(os.environ.get('PV', 0))
if step:
    n = int(os.environ.get('COLS', 11)); q = list(range(0, NF, step)); q += [NF - 1] * (-len(q) % n)
    with get_context('fork').Pool(3) as p: t = [np.asarray(Image.frombytes('RGB', (W, H), x).resize((180, 320))) for x in p.imap(one, q)]
    Image.fromarray(np.concatenate([np.concatenate(t[k:k + n], 1) for k in range(0, len(q), n)])).save(OUTF + '.jpg', quality=88); sys.exit()
pw = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', TMP + ('/both.wav' if TRIAL else '/mix.wav'), '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{NF / FPS:.3f}', OUTF], stdin=subprocess.PIPE)
with get_context('fork').Pool(4) as p:
    for b in p.imap(one, range(NF), chunksize=6): pw.stdin.write(b)
pw.stdin.close(); pw.wait(); print('done', OUTF)
