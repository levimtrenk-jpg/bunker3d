# frames (fNNNN.png, 30 fps) -> finished video.  python3 compose.py FRAMES OUT.mp4 [DUR]     PV=30: one tile a second instead of the video
import json, subprocess, os, sys, re, glob, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); sys.path[:0] = [D, R + '/common']
import sound, tim; from tim import T, CIN, CTAP, SPL, EN, LT, TRW, HEAD, END; TRIAL = sound.TRIAL; S1 = sound.S1; N0 = round(LT * 30)
FR, OUTF = sys.argv[1], sys.argv[2]; W, H, FPS = 1080, 1920, 30; DUR = float(sys.argv[3]) if len(sys.argv) > 3 else END; FULL = DUR > T(16); TMP = '/tmp/shc_' + os.environ.get('VLANG', 'he') + ('_t' if os.environ.get('TRIAL') else ''); os.makedirs(TMP, exist_ok=True)
import follow_card12 as FC
if EN: FC.english()
if not os.environ.get('PV') and not os.environ.get('LIST'): sound.master(DUR, TMP + '/mix.wav', FULL)
if os.environ.get('AUDIO'): sys.exit()
B = ImageFont.Layout.BASIC; FHE, FLA = R + '/popcorn/rubik-he.ttf', R + '/popcorn/rubik-la.ttf'; YEL, WH = (255, 217, 61, 255), (255, 255, 255, 255); CAPS = dict(s01=1430, s02=1430, s03=1410, s04=1205, s05=1500, s06=1335, s07=1430, s08=1480, s09=1330, s10=1400, s11=1140, s12=1055, s13=1490); SH = sound.SHOTS; FORCE = {'חמישים', 'מה', 'לא', 'פשוט', 'השלום', 'בעברית', 'את', 'לו', 'בכרטיס', 'הקלדתם'}          # caption height per shot: never on the action
KEY = set('בכרטיס חור הקלדתם לא רוצים לחצתם ולחצתם הפוך נגעתם שנה שלום השפה למד שלנו אומרים בחזרה בעברית'.split()); KEY |= set('card hello how hole punched typed no idea clicked waited letter touched years language learned ours says back holes HELLO'.split()) if EN else {'חורים', 'שלום'}; FORCE |= {'you', 'letter', 'hole', 'but', 'today', 'no'} if EN else set(); CAPS['s00'] = 1450; clean = lambda w: re.sub(r'[.,?!:]+$', '', w)
WA = [[T(a), T(b), w] for a, b, w in tim.CAPW]
if TRIAL: WA = [x for x in WA if x[0] > S1 - .05]; WA = [[HEAD + a - LT + S1, HEAD + b - LT + S1, w] for a, b, w in TRW] + WA          # times stay those of the full film: the trial shot lies before s02
pages, cur = [], []
for a, b, w in WA:
    if cur and ((clean(w) in FORCE and not (clean(w) == 'את' and clean(cur[-1][2]) == 'לו') and not (clean(w) == 'לו' and clean(cur[-1][2]) == 'הקלדתם')) or len(' '.join(clean(x[2]) for x in cur)) + 1 + len(clean(w)) > 13 or len(cur) == 3 or re.search(r'[.,?!]$', cur[-1][2]) or (a - cur[-1][1] > .30 and clean(w) != 'לו')): pages.append(cur); cur = []
    cur.append((a, b, w))
pages.append(cur); caps = [[p[0][0], p[-1][1], [clean(x[2]) for x in p]] for p in pages if TRIAL or p[0][0] > S1 - .1]
if EN:          # hand-made pages: words of the take shown together, years as numbers
    PG = 'Once|to say hello|to a computer|you had to|punch holes|In 1956:3|you punched it|into a card|Hole|after hole|after hole|In 1977:2|you typed it|But the|computer had|no idea what|you wanted|In 1984:2|you clicked it|And clicked|And clicked|And on the|early web|you waited|for it|Letter|by letter|by letter|In 2007:4|you just|touched it|Seventy years|Same hello|And every|single time|we had to|learn its|language|Until|it learned|ours|So today|You just|say hello|And this time|it says|hello back'.split('|')[0 if TRIAL else 5:]; caps, k = [], 0; WC = WA if TRIAL else [x for x in WA if x[0] > S1 - .1]
    for p in PG: tx, _, n = p.partition(':'); n = int(n or len(tx.split())); caps.append([WC[k][0], WC[k + n - 1][1], tx.split()]); k += n
    assert k == len(WC), (k, len(WC))
for i, c in enumerate(caps): n = caps[i + 1][0] if i + 1 < len(caps) else c[1] + .5; c[1] = min(n, c[1] + .40)
if os.environ.get('LIST'): print(' | '.join(' '.join(c[2]) for c in caps)); sys.exit()
_c = {}
def text(words, size=112, stroke=12, key=KEY):
    k = (tuple(words), size)
    if k in _c: return _c[k]
    f = ImageFont.truetype(FHE, size, layout_engine=B); fl = ImageFont.truetype(FLA, size, layout_engine=B); he = lambda c: '\u0590' <= c <= '\u05ff'; sp = int(size * .27); ws = [sum((f if he(c) else fl).getlength(c) for c in w) for w in words]; bb = f.getbbox('םק'); w_ = int(sum(ws) + sp * (len(words) - 1) + 100); h_ = bb[3] - bb[1] + 130
    if w_ - 100 > 860 and size > 60: _c[k] = text(words, int(size * 860 / (w_ - 100)), stroke, key); return _c[k]
    def layer(fill, st, sc):
        im = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for ps in ((st, 0) if st else (0,)):          # outline of the whole word first, then the letters on top
            x = w_ - 50
            for w, ww in (list(zip(words, ws))[::-1] if EN else zip(words, ws)):
                for c in (w[::-1] if EN or w.isdigit() else w): q = f if he(c) else fl; x -= q.getlength(c); d.text((x, 55 - bb[1]), c, font=q, fill=fill or (YEL if w.lower() in key or w in key else WH), stroke_width=ps, stroke_fill=sc) if ps or not st else d.text((x, 55 - bb[1]), c, font=q, fill=fill or (YEL if w.lower() in key or w in key else WH))
                x -= sp
        return im
    sh = layer((0, 0, 0, 170), stroke, (0, 0, 0, 170)).filter(ImageFilter.GaussianBlur(9)); im = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); im.alpha_composite(sh, (0, 6)); im.alpha_composite(layer(None, stroke, (10, 10, 12, 255))); _c[k] = im; return im
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def paste(fr, l, cx, cy, sc=1.0, al=1.0):
    if sc != 1.0: l = l.resize((max(1, int(l.width * sc)), max(1, int(l.height * sc))), Image.LANCZOS)
    if al < 1: l = l.copy(); l.putalpha(l.getchannel('A').point(lambda p: int(p * al)))
    fr.alpha_composite(l, (int(cx - l.width / 2), int(cy - l.height / 2)))
if EN: TITLE = [(['This', 'is', 'HELLO'], ['in', '1956'], {'hello'}), (['How do you say'], ['HELLO', 'to a', 'computer?'], {'hello'})][not TRIAL]; TT = (0, .62)
else: TITLE = [(['ככה', 'נראה', 'שלום'], ['בשנת', '1956'], {'שלום'}), (['איך', 'אומרים'], ['שלום', 'למחשב?'], {'שלום', 'למחשב?'})][not TRIAL]; TT = (0, .44)
T1, T2 = text(TITLE[0], 126, 14, TITLE[2]), text(TITLE[1], 126, 14, TITLE[2]); HOOK = LT if TRIAL else (S1 + .02 if EN else 1.72)
def overlay(fr, t):
    tv = t + LT - S1 if TRIAL else t          # time in the finished video
    if tv < HOOK:
        o = 1 - ease((tv - HOOK + .14) / .14)
        for l, y, t0 in ((T1, 268, -.2), (T2, 396, -.2 if TRIAL else TT[1])):
            if tv >= t0: k = ease((tv - t0) / .16); paste(fr, l, 540, y, .82 + .18 * k, min(1, k * 1.3) * o)
        if not TRIAL: return fr
    if FULL: FC.draw(fr, t, CIN, CTAP)
    if FULL and FC.visible(t, CIN, CTAP): return fr
    for a, b, w in caps:
        if a <= t < b: k = ease((t - a) / .09); paste(fr, text(w), 540, CAPS['s00'] if t < S1 else next(CAPS[n] for n, s0, s1, *_ in SH if (a + b) / 2 < s1 or n == 's13'), .90 + .10 * k, min(1, .4 + .6 * k)); break
    return fr
idx = {int(re.findall(r'f(\d+)', os.path.basename(f))[0]): f for f in glob.glob(f'{FR}/f[0-9]*.*')}; F0 = round(S1 * FPS); NF = round(DUR * FPS); miss = [i for i in range(NF) if i not in idx]; print('missing frames', len(miss), miss[:10])
def one(i):
    if TRIAL and i < N0: im = Image.open(glob.glob(f"{os.environ['TRIAL']}/f{i:04d}.*")[0]).convert('RGB'); tt = i / FPS - LT + S1
    else: i = i - N0 + F0 if TRIAL else i; tt = i / FPS; im = None
    k = i if i in idx else max((q for q in idx if q <= i), default=min(idx)); im = im or Image.open(idx[k]).convert('RGB'); up = im.size != (W, H)
    if up: im = im.resize((W, H), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(2.0, 50, 2) if up else ImageFilter.UnsharpMask(1.0, 25, 2))
    if FULL and CIN <= tt < CTAP + FC.HOLD: a = ease((tt - CIN) / .12) * (1 - ease((tt - CTAP - FC.HOLD + .12) / .12)); im = im.filter(ImageFilter.GaussianBlur(6 * a)) if a > .02 else im
    return overlay(im.convert('RGBA'), tt).convert('RGB').tobytes()
from multiprocessing import get_context
if TRIAL: NF += N0 - F0; DUR = NF / FPS
step = int(os.environ.get('PV', 0))
if step:
    n = int(os.environ.get('COLS', 11)); q = list(range(0, NF, step)); q += [NF - 1] * (-len(q) % n)
    with get_context('fork').Pool(3) as p: t = [np.asarray(Image.frombytes('RGB', (W, H), x).resize((180, 320))) for x in p.imap(one, q)]
    Image.fromarray(np.concatenate([np.concatenate(t[k:k + n], 1) for k in range(0, len(q), n)])).save(OUTF + '.jpg', quality=88); sys.exit()
pw = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', TMP + '/mix.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{DUR:.3f}', OUTF], stdin=subprocess.PIPE)
with get_context('fork').Pool(4) as p:
    for b in p.imap(one, range(NF), chunksize=6): pw.stdin.write(b)
pw.stdin.close(); pw.wait(); print('done', OUTF)
