# frames (fNNNN.png, 30 fps) -> finished video.  python3 compose.py FRAMES OUT.mp4 [DUR]     PV=30: one tile a second instead of the video
import math, json, subprocess, os, sys, re, glob, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); sys.path[:0] = [D, R + '/common']
import sound; from sound import CIN, CTAP; from times import T, SPL, at, S as SHT, W as WORDS, END as END_
EN = bool(os.environ.get('EN')); FR, OUTF = sys.argv[1], sys.argv[2]; W, H, FPS = 1080, 1920, 30; END = END_; DUR = float(sys.argv[3]) if len(sys.argv) > 3 else END; FULL = DUR > T(22); TMP = '/tmp/achc' + ('_en' if EN else ''); os.makedirs(TMP, exist_ok=True)
import follow_card12 as FC
if EN: FC.english()
if not os.environ.get('PV') and not os.environ.get('LIST'): sound.master(DUR, TMP + '/mix.wav', False)
if os.environ.get('AUDIO'): sys.exit()
B = ImageFont.Layout.BASIC; FHE, FLA = R + '/popcorn/rubik-he.ttf', R + '/popcorn/rubik-la.ttf'; YEL, WH = (255, 217, 61, 255), (255, 255, 255, 255); CAPS = {'b01': 1430, 'b02': 1300, 'b05': 1330, 'b07': 1330, 'b08': 1440, 'b09': 1440, 'b10': 1420, 'b11': 1420, 'b12': 1400, 'b13': 1450, 'b14': 1440, 'b15': 1400}; SH = [(q[0], q[1], q[2]) for q in SHT]; FORCE = {'למה', 'אבל', 'כנראה', 'והמוח', 'ואז', 'ונורות', 'לכן', 'וקרע', 'ולתופעה', 'במהירות', "אצ'ו", 'ברצינות', 'סתם', 'הגרון', 'והלחץ', 'כמו', 'גבר'}          # caption height per shot: never on the action
HOOK = T(0) - .06; KEY = set("השמש באבק פלפל פרחים אזעקה אחד חמישה מתבלבלים שהשמש גירוד מתמלאות ננעל והלחץ ארבעים אלף שישים מסוכן וקרע הגרון אצ'ו ברצינות".split()); clean = lambda w: re.sub(r'[.,?!:]+$', '', w)
if EN:
    import en; WA = [[a, b, w] for a, b, w in en.fit(CIN)[1]]; FORCE = {'Why', 'But', 'Then', 'And', 'blocked', 'like', 'Achoo', 'Seriously'}; KEY = set('sun sunlight dust pepper pollen alarm brain one five crossed itch lungs locks pressure forty thousand miles dangerous tore throat Achoo Seriously'.split())
else: WA = [[T(a), T(b), w] for a, b, w in WORDS]
LIM = 15 if EN else 13; pages, cur = [], []
for a, b, w in WA:
    if cur and ((clean(w) in FORCE) or len(' '.join(clean(x[2]) for x in cur)) + 1 + len(clean(w)) > LIM or len(cur) == 3 or re.search(r'[.,?!]$', cur[-1][2]) or (a - cur[-1][1] > .30)): pages.append(cur); cur = []
    cur.append((a, b, w))
pages.append(cur); caps = [[p[0][0], p[-1][1], [clean(x[2]) for x in p]] for p in pages if p[0][0] > HOOK - .1]
for i, c in enumerate(caps): n = caps[i + 1][0] if i + 1 < len(caps) else c[1] + .5; c[1] = min(n, c[1] + .40, CIN - .02 if c[0] < CIN else 999)          # gone before the camera drops to the phone
if os.environ.get('LIST'): print(' | '.join(' '.join(c[2]) for c in caps)); sys.exit()
_c = {}
def text(words, size=112, stroke=12, key=KEY):
    if EN: key = {q[::-1] for q in key}; words = [q[::-1] for q in reversed(words)]          # the drawing runs right to left: English goes in mirrored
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
T1, T2 = (text(['DOES', 'THE', 'SUN'], 116, 16, {'SUN'}), text(['MAKE', 'YOU', 'SNEEZE?'], 88, 16, set())) if EN else (text(['השמש', 'גורמת'], 128, 16, {'השמש'}), text(['לכם', 'להתעטש?'], 128, 16, set()))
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
            paste(fr, pill({'משאבה': 'PUMP', 'קצף': 'FOAM', 'חיישן': 'SENSOR'}.get(w, w) if EN else w), x, y, .7 + .3 * k, min(1, k * 1.4))
_big = ImageFont.truetype(FLA, 190, layout_engine=B); _un = ImageFont.truetype(FHE, 92, layout_engine=B); _une = ImageFont.truetype(FLA, 84, layout_engine=B)
def num(txt, unit):
    k = ('num', txt, unit)
    if k not in _c:
        w1 = _big.getlength(txt); un = unit if EN else unit[::-1]; uf = _une if EN else _un; w2 = uf.getlength(un); w = int(max(w1, w2)) + 120; im = Image.new('RGBA', (w, 380), (0, 0, 0, 0)); sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        for q, st in ((ImageDraw.Draw(sh), 18), (ImageDraw.Draw(im), 16), (ImageDraw.Draw(im), 0)): q.text((w / 2 - w1 / 2, 20), txt, font=_big, fill=YEL, stroke_width=st, stroke_fill=(10, 10, 12, 255)); q.text((w / 2 - w2 / 2, 235), un, font=uf, fill=WH, stroke_width=max(0, st - 5), stroke_fill=(10, 10, 12, 255))
        o = Image.new('RGBA', im.size, (0, 0, 0, 0)); o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)), (0, 6)); o.alpha_composite(im); _c[k] = o
    return _c[k]
if EN: ew = lambda w, n=0: [a for a, b, q in WA if clean(q) == w][n]
def counters(fr, t):
    for a, b, e, top, unit, f in ((ew('up', 1) - .05, ew('thousand') + .1, ew('at') - .08, 40000, 'droplets', 100), (ew('around') - .1, ew('forty', 1) + .12, ew("That's") - .15, 40, 'mph', 1)) if EN else ((at('עד') - .05, at('אלף') + .1, at('במהירות') - .08, 40000, 'טיפות', 100), (at('בערך', 1) - .1, at('שישים') + .12, at('לכן') - .15, 60, 'קמ״ש', 1)):
        if a <= t < e: u = min(1, (t - a) / (b - a)); v = int(top * (1 - (1 - u) ** 2.2) / f) * f; k = ease((t - a) / .15) * (1 - ease((t - e + .12) / .12)); pu = 1 + .12 * math.exp(-9 * max(0, t - b)) * (t > b); paste(fr, num(f'{v:,}', unit), 540, 420, (.7 + .3 * k) * pu, min(1, 1.4 * k))
def overlay(fr, t):
    labels(fr, t); counters(fr, t); FC.draw(fr, t, CIN, CTAP)
    if t < HOOK:
        o = 1 - ease((t - HOOK + .14) / .14)
        for l, y, t0 in ((T1, 268, -.2), (T2, 408, -.2)):
            if t >= t0: k = ease((t - t0) / .16); paste(fr, l, 540, y, .82 + .18 * k, min(1, k * 1.3) * o)
        return fr
    for a, b, w in caps:
        if a <= t < b: k = ease((t - a) / .09); paste(fr, text(w, key=KEY), 540, next(CAPS.get(n, 1190) for n, s0, s1 in SH if (a + b) / 2 < s1), .90 + .10 * k, min(1, .4 + .6 * k)); break
    return fr
idx = {int(re.findall(r'f(\d+)', os.path.basename(f))[0]): f for f in glob.glob(f'{FR}/f[0-9]*.*')}; NF = round(DUR * FPS); miss = [i for i in range(NF) if i not in idx]; print('missing frames', len(miss), miss[:10])
def one0(i, tt=None):
    if i not in idx and (i - 1) in idx and (i + 1) in idx: im = Image.blend(Image.open(idx[i - 1]).convert('RGB'), Image.open(idx[i + 1]).convert('RGB'), .5).resize((W, H), Image.LANCZOS)          # rendered at 15 fps: the frame between is the mix of its two neighbours
    else: k = i if i in idx else max((q for q in idx if q <= i), default=min(idx)); im = Image.open(idx[k]).convert('RGB').resize((W, H), Image.LANCZOS)
    if os.environ.get('SHARP', '1') == '1': im = im.filter(ImageFilter.UnsharpMask(2.0, 50, 2))
    if CIN <= i / FPS < CTAP + FC.HOLD: a = ease((i / FPS - CIN) / FC.IN) * (1 - ease((i / FPS - CTAP - FC.HOLD + FC.OUT) / FC.OUT)); im = im.filter(ImageFilter.GaussianBlur(7 * a)) if a > .02 else im
    return (overlay(im.convert('RGBA'), i / FPS) if tt is None else tt(im.convert('RGBA'))).convert('RGB').tobytes()
TR = bool(os.environ.get('TRIAL')); MIX = TMP + '/mix.wav'
if TR:          # trial: another opening. the rotting eggplants (shot 3, a little slower) under the trial line, then the film goes on from shot 4
    S3, S4 = (next(q[1] for q in SH if q[0] == n) for n in ('f02', 'f03')); L = 4.6 if EN else 4.2; NF = round((END - S4 + L) * FPS)
    TT1, TT2 = (text(['ONE', 'DAY'], 138, 16, set()), text(['IN', 'THE', 'HEAT'], 130, 16, {'HEAT'})) if EN else (text(['יום', 'אחד'], 138, 16, set()), text(['בחום'], 160, 16, {'בחום'}))
    def ttl(fr, t):
        o = 1 - ease((t - L + .2) / .2)
        for l, y, t0 in ((TT1, 330, -.2), (TT2, 490, .45)):
            if t >= t0: k = ease((t - t0) / .16); paste(fr, l, 540, y, .82 + .18 * k, min(1, k * 1.3) * o)
        return fr
    def one(i):
        t = i / FPS
        if t < L: return one0(round((S3 + t * (S4 - S3) / L) * FPS), lambda fr: ttl(fr, t))
        return one0(round((t - L + S4) * FPS))
    MIX = TMP + '/trial.wav'; tv = D + ('/en/trial_en.mp3' if EN else '/trial_he.mp3')
    subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', TMP + '/mix.wav', '-i', tv, '-filter_complex', f'[0:a]atrim=start={S4:.3f},asetpts=PTS-STARTPTS,adelay={int(L * 1000)}:all=1[m];[1:a]silenceremove=start_periods=1:start_threshold=-45dB,adelay=120:all=1,loudnorm=I=-15:TP=-1.5,aresample=48000[v];anoisesrc=c=brown:a=.004:d={L:.2f}:r=48000[n];[m][v][n]amix=inputs=3:normalize=0', '-ar', '48000', MIX])
else: one = one0
from multiprocessing import get_context
step = int(os.environ.get('PV', 0))
if step:
    n = int(os.environ.get('COLS', 11)); q = list(range(0, NF, step)); q += [NF - 1] * (-len(q) % n)
    with get_context('fork').Pool(4) as p: t = [np.asarray(Image.frombytes('RGB', (W, H), x).resize((180, 320))) for x in p.imap(one, q)]
    Image.fromarray(np.concatenate([np.concatenate(t[k:k + n], 1) for k in range(0, len(q), n)])).save(OUTF + '.jpg', quality=88); sys.exit()
pw = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', MIX, '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{NF / FPS:.3f}', OUTF], stdin=subprocess.PIPE)
with get_context('fork').Pool(4) as p:
    for b in p.imap(one, range(NF), chunksize=6): pw.stdin.write(b)
pw.stdin.close(); pw.wait(); print('done', OUTF)
