# frames (fNNNN.png, 30 fps) -> finished video.  python3 compose.py FRAMES OUT.mp4 [DUR]     PV=30: one tile a second instead of the video
import json, subprocess, os, sys, re, glob, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); sys.path[:0] = [D, R + '/common']
import sound; from sound import T, CIN, CTAP, SPL, EN, TRIAL, OPEN, CUT0          # EN=1 English, TRIAL=1 the other opening, NPROF=66 last-second profile line
FR, OUTF = sys.argv[1], sys.argv[2]; W, H, FPS = 1080, 1920, 30; END = T(44.41) + .5; DUR = float(sys.argv[3]) if len(sys.argv) > 3 else END; FULL = DUR > T(25); X = sound.X if FULL else 0.0; SHF = (OPEN - CUT0) if TRIAL else 0.0; DUR += SHF - X; NPROF = os.environ.get('NPROF', ''); TMP = '/tmp/pnc' + '_en' * EN + '_tr' * TRIAL; os.makedirs(TMP, exist_ok=True)
from follow12 import FC
if EN: FC.english()
if not os.environ.get('PV') and not os.environ.get('LIST'): sound.master(DUR, TMP + '/mix.wav', FULL)
if os.environ.get('AUDIO'): sys.exit()
B = ImageFont.Layout.BASIC; FHE, FLA = R + '/popcorn/rubik-he.ttf', R + '/popcorn/rubik-la.ttf'; YEL, WH = (255, 217, 61, 255), (255, 255, 255, 255); CAPS = {**{n: 1330 for n, _, _ in sound.SHOTS}, 's01': 1400, 's03': 1410, 's04': 1410, 's05': 1440, 's06': 1420, 's07': 1480, 's08': 1480, 's09': 1480, 's10': 380, 's11': 380 if EN else 1500, 's13': 380, 's14': 1470, 's16': 1010, 's17': 420}; SH = sound.SHOTS; FORCE = {'קליק', 'והעט', 'זאת', 'אז', 'יודע', 'בואו', 'ומעליו', 'וננעל', 'העט', 'פתוח', 'שמונה', 'סיבוב', 'שיניים', 'הכול'}          # caption height per shot: never on the action
HOOK = 1.60; KEY = set('קליק נפתח נסגר לחיצה יודע פנימה קפיץ גלגל כנפיים מהמסילות אלכסוניות מגלשה מסתובב וננעל פתוח סוגרת המסילות למעלה זוכר שמינית שלם בכיתה שמונה'.split()); clean = lambda w: re.sub(r'[.,?!:]+$', '', w)
if EN: KEY = set('click opens closes know inside spring ink wheel wings button rails teeth slide locks open close press exactly eighth turn nothing up class clicking eight full'.split()); FORCE = {'Click', 'So', 'the', 'and'}
MAXC = 15 if EN else 13; iskey = lambda w, key: (clean(w).lower() if EN else w) in key
def paginate(WA):
  pages, cur = [], []
  for a, b, w in WA:
    if cur and ((clean(w) in FORCE and not (EN and len(cur) < 2)) or len(' '.join(clean(x[2]) for x in cur)) + 1 + len(clean(w)) > MAXC or len(cur) == 3 or re.search(r'[.,?!]$', cur[-1][2]) or (a - cur[-1][1] > .30)): pages.append(cur); cur = []
    cur.append((a, b, w))
  pages.append(cur)
  if EN:          # clause by clause: even pages of up to 16 letters, none ends on a small word
    pages, cl = [], [[]]
    for q in WA: cl[-1].append(tuple(q)); re.search(r'[.,?!]$', q[2]) and cl.append([])
    for c in cl:
        n = len(c); best = [(0, [])] + [None] * n; L_ = lambda i, j: len(' '.join(clean(x[2]) for x in c[i:j]))
        for j in range(1, n + 1):
            for i in range(max(0, j - 4), j):
                if best[i] and (L_(i, j) <= 16 or j - i == 1): k = best[i][0] + (17 - L_(i, j)) ** 2 + (200 if j < n and clean(c[j - 1][2]).lower() in LINK else 0); best[j] = min(best[j] or (1e9, []), (k, best[i][1] + [i]))
        cuts = best[n][1] + [n]; pages += [c[x:y] for x, y in zip(cuts, cuts[1:])]
  return pages
LINK = set("a an the to of in on and as but if so it with that who their he's like".split()); _en = json.load(open(D + '/words_en.json')) if EN else None
pages = paginate([[a, b, w] for a, b, w, f in _en['words'] if not f and not (FULL and sound.gone(a))] if EN else [[T(a), T(b), w] for a, b, w in sound.W_ if not (FULL and sound.gone(T(a)))]); TPG = paginate(sound.trial_words()) if TRIAL else []
def timed(pages, t0): return [[p[0][0], p[-1][1], [clean(x[2]) for x in p]] for p in pages if p[0][0] > t0]
caps = [[p[0][0], p[-1][1], [clean(x[2]) for x in p]] for p in pages if p[0][0] > HOOK - .1]
tcaps = timed(TPG, HOOK - .1)
for C_ in (caps, tcaps):
    for i, c in enumerate(C_): n = C_[i + 1][0] if i + 1 < len(C_) else c[1] + .5; c[1] = min(n, c[1] + .40)
for c in caps:
    if c[0] < CIN < c[1]: c[1] = CIN          # the last word before the follow card ends with it
if os.environ.get('LIST'): print(' | '.join(' '.join(c[2]) for c in tcaps + caps)); sys.exit()
_c = {}
def text(words, size=112, stroke=12, key=KEY):          # never wider than the safe zone (870 px)
    im = _text(words, size, stroke, key)
    while im.width - 100 > 860 and size > 60: size -= 4; im = _text(words, size, stroke, key)
    return im
def _text(words, size, stroke, key):
    k = (tuple(words), size)
    if k in _c: return _c[k]
    f = ImageFont.truetype(FHE, size, layout_engine=B); fl = ImageFont.truetype(FLA, size, layout_engine=B); he = lambda c: '\u0590' <= c <= '\u05ff'; sp = int(size * .27); f = fl if EN else f; words = list(words)[::-1] if EN else words; ws = [sum((f if he(c) else fl).getlength(c) for c in w) for w in words]; bb = f.getbbox('Hg' if EN else 'םק'); w_ = int(sum(ws) + sp * (len(words) - 1) + 100); h_ = bb[3] - bb[1] + 130
    def layer(fill, st, sc):
        im = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for ps in ((st, 0) if st else (0,)):          # outline of the whole word first, then the letters on top
            x = w_ - 50
            for w, ww in zip(words, ws):
                if EN: x -= fl.getlength(w); [d.text((x, 55 - bb[1]), w, font=fl, fill=fill or (YEL if iskey(w, key) else WH), **({'stroke_width': ps, 'stroke_fill': sc} if ps or not st else {}))]
                else:
                 for c in w: q = f if he(c) else fl; x -= q.getlength(c); d.text((x, 55 - bb[1]), c, font=q, fill=fill or (YEL if w in key else WH), stroke_width=ps, stroke_fill=sc) if ps or not st else d.text((x, 55 - bb[1]), c, font=q, fill=fill or (YEL if w in key else WH))
                x -= sp
        return im
    sh = layer((0, 0, 0, 170), stroke, (0, 0, 0, 170)).filter(ImageFilter.GaussianBlur(9)); im = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); im.alpha_composite(sh, (0, 6)); im.alpha_composite(layer(None, stroke, (10, 10, 12, 255))); _c[k] = im; return im
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def paste(fr, l, cx, cy, sc=1.0, al=1.0):
    if sc != 1.0: l = l.resize((max(1, int(l.width * sc)), max(1, int(l.height * sc))), Image.LANCZOS)
    if al < 1: l = l.copy(); l.putalpha(l.getchannel('A').point(lambda p: int(p * al)))
    fr.alpha_composite(l, (int(cx - l.width / 2), int(cy - l.height / 2)))
T1, T2 = (text(['How', 'does', 'a', 'pen'], 118, 14, set()), text(['know?'], 168, 17, {'know'})) if EN else (text(['איך', 'העט'], 138, 15, set()), text(['יודע?'], 168, 17, {'יודע?'}))
U1, U2 = (text(['That', 'friend', 'who'], 100, 12, set()), text(['keeps', 'clicking'], 118, 14, {'clicking', 'keeps'})) if EN else (text(['החבר', 'שלא', 'מפסיק'], 124, 14, set()), text(['ללחוץ'], 160, 16, {'ללחוץ'}))
ENDL = (text([NPROF, 'more', 'like', 'this'], 74, 9, {NPROF}) if EN else text(['עוד', NPROF, 'סרטונים', 'כאלה', 'בפרופיל'], 70, 9, {NPROF})) if NPROF else None
ENW = {'קפיץ': 'Spring', 'דיו': 'Ink', 'גלגל': 'Wheel', '4 כנפיים': '4 wings'}
def pill(word):
    """part label: black pill, yellow border, yellow letters"""
    word = ENW[word] if EN else word; k = ('pill', word)
    if k not in _c:
        f = ImageFont.truetype(FHE, 66, layout_engine=B); g = ImageFont.truetype(FLA, 66, layout_engine=B); q = lambda c: f if '\u0590' <= c <= '\u05ff' or c == ' ' else g; w = int(g.getlength(word) if EN else sum(q(c).getlength(c) for c in word)); im = Image.new('RGBA', (w + 84, 112), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((3, 3, w + 80, 108), 52, fill=(14, 14, 16, 240), outline=YEL, width=6); x = w + 42; bb = (g if EN else f).getbbox('Hg' if EN else 'םק')
        if EN: d.text((x - g.getlength(word), 56 - (bb[1] + bb[3]) / 2), word, font=g, fill=YEL)
        for c in '' if EN else word: x -= q(c).getlength(c); d.text((x, 56 - (bb[1] + bb[3]) / 2), c, font=q(c), fill=YEL)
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
def overlay_open(fr, t):
    """the trial's own first seconds"""
    if t < HOOK:
        o = 1 - ease((t - HOOK + .14) / .14)
        for l, y in ((U1, 1290), (U2, 1430)): paste(fr, l, 505, y, 1.0, o)
        return fr
    for a, b, w in tcaps:
        if a <= t < b: k = ease((t - a) / .09); paste(fr, text(w), 505, 1430, .90 + .10 * k, min(1, .4 + .6 * k)); break
    return fr
def overlay(fr, t):
    if not FULL or not FC.visible(t, CIN, CTAP): labels(fr, t)
    if t < HOOK:
        o = 1 - ease((t - HOOK + .14) / .14)
        for l, y, t0 in ((T1, 330, -.2), (T2, 480, -.2)):
            if t >= t0: k = ease((t - t0) / .16); u = min(1, max(0, (t - .34) / .34)); u = u * u * (3 - 2 * u); paste(fr, l, 540, y + 960 * (1 - u), .82 + .18 * k, min(1, k * 1.3) * o)
        return fr
    if FULL: FC.draw(fr, t, CIN, CTAP)
    if FULL and FC.visible(t, CIN, CTAP): return fr
    q = [i for i in range(8) if t >= T(41.1) + .22 + .34 * i + .06]          # last scene: count the eight clicks
    if ENDL and t > END - 1.0: k = ease((t - END + 1.0) / .18); paste(fr, ENDL, 505, 330 - 16 * (1 - k), .92 + .08 * k, k)
    elif q and t < T(44.41) + .05: k = ease((t - T(41.1) - .28 - .34 * q[-1]) / .12); paste(fr, text([str(q[-1] + 1)], 190, 18, {str(q[-1] + 1)}), 540, 330, .80 + .20 * k, min(1, .5 + .5 * k))
    for a, b, w in caps:
        if a <= t < b: k = ease((t - a) / .09); paste(fr, text(w), 540, next(CAPS[n] for n, s0, s1 in SH if (a + b) / 2 < s1 or n == 's18'), .90 + .10 * k, min(1, .4 + .6 * k)); break
    return fr
idx = {int(re.findall(r'f(\d+)', os.path.basename(f))[0]): f for f in glob.glob(f'{FR}/f[0-9]*.*')}; NF = round(DUR * FPS)
def filmf(j):
    for a, b in sound.DROPS if FULL else (): j += (b - a) * (j >= a)
    return j
FI = lambda i: 90000 + i if TRIAL and i < round(OPEN * FPS) else filmf(i - round(SHF * FPS)); miss = [i for i in range(NF) if FI(i) not in idx]; print('missing frames', len(miss), miss[:10])
def one(i):
    j = FI(i); k = j if j in idx else max((q for q in idx if q <= j), default=min(idx)); im = Image.open(idx[k]).convert('RGB'); up = im.width < W; im = im.resize((W, H), Image.LANCZOS) if im.width != W else im; t = j / FPS
    if os.environ.get('SHARP', '1') == '1': im = im.filter(ImageFilter.UnsharpMask(2.0, 50, 2) if up else ImageFilter.UnsharpMask(1.2, 30, 2))
    if j >= 90000: return overlay_open(im.convert('RGBA'), i / FPS).convert('RGB').tobytes()
    if FULL and CIN <= t < CTAP + FC.HOLD: a = ease((t - CIN) / .12) * (1 - ease((t - CTAP - FC.HOLD + .12) / .12)); im = im.filter(ImageFilter.GaussianBlur(7 * a)) if a > .02 else im
    return overlay(im.convert('RGBA'), t).convert('RGB').tobytes()
from multiprocessing import get_context
step = int(os.environ.get('PV', 0))
if step:
    n = int(os.environ.get('COLS', 11)); q = list(range(0, NF, step)); q += [NF - 1] * (-len(q) % n)
    with get_context('fork').Pool(3) as p: t = [np.asarray(Image.frombytes('RGB', (W, H), x).resize((180, 320))) for x in p.imap(one, q)]
    Image.fromarray(np.concatenate([np.concatenate(t[k:k + n], 1) for k in range(0, len(q), n)])).save(OUTF + '.jpg', quality=88); sys.exit()
pw = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', TMP + '/mix.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{DUR:.3f}', OUTF], stdin=subprocess.PIPE)
with get_context('fork').Pool(4) as p:
    for b in p.imap(one, range(NF), chunksize=6): pw.stdin.write(b)
pw.stdin.close(); pw.wait(); print('done', OUTF)
