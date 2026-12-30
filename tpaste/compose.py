# frames (fNNNN.png/jpg, 30 fps) -> finished video.  python3 compose.py FRAMES OUT.mp4 [DUR]     PV=30: one tile a second instead of the video
import json, subprocess, os, sys, re, glob, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); sys.path[:0] = [D, R + '/common']
import sound; from sound import CIN, CTAP; from times import T, S as SHT, W as WORDS, END
FR, OUTF = sys.argv[1], sys.argv[2]; W, H, FPS = 1080, 1920, 30; DUR = float(sys.argv[3]) if len(sys.argv) > 3 else END; FULL = DUR > T(22); TMP = '/tmp/tpc'; os.makedirs(TMP, exist_ok=True)
import follow_card12 as FC
EN = bool(os.environ.get('EN')); TRIAL = bool(os.environ.get('TRIAL'))          # TRIAL: another first three seconds (the ruler and the slice)
if EN: import retime as RT; FC.english(); CIN, CTAP, END = RT.CIN, RT.CTAP, RT.END; DUR = END
TMP += 'en' if EN else ''; os.makedirs(TMP, exist_ok=True)
if not os.environ.get('PV') and not os.environ.get('LIST'): sound.master(DUR, TMP + '/mix.wav')
B = ImageFont.Layout.BASIC; FHE, FLA = R + '/popcorn/rubik-he.ttf', R + '/popcorn/rubik-la.ttf'; YEL, WH = (255, 217, 61, 255), (255, 255, 255, 255); CAPS = {'b02': 1500, 'b03': 1500, 'b04': 1420, 'b05': 1500, 'b06': 1420, 'b07': 1420, 'b08': 1430, 'b10': 1500}; SH = [(q[0], q[1], q[2]) for q in SHT]; FORCE = {'אבל', 'אין', 'אז', 'בוא', 'אתה', 'במשחה', 'ולמעלה', 'כשאתה', 'קודם', 'ואחריה', 'שמגיע', 'עכשיו', 'ממש', 'והיא', 'וכל', 'איש', 'תספור', 'ותדע', 'מתחבאים', 'ביקש'}
HOOK = T(2.45) - .06; KEY = set('פסים פס מאיפה לבנה אדומה האדומה צינור עמוק תקועה חורים החורים נדחסת פטנט הפסים'.split()); clean = lambda w: re.sub(r'[.,?!:]+$', '', w)
WA = [[T(a), T(b), w] for a, b, w in (RT.W if EN else WORDS)]; pages, cur = [], []
if EN: FORCE = {'But', 'there', 'So', 'Let\'s', 'You', 'and', 'on', 'when', 'first', 'only', 'in', 'deep', 'Now', 'stays', 'small', 'right', 'the', 'And', 'In', 'a', 'filed', 'count', 'how'}; HOOK = RT.en('but') - .06; KEY = set('stripe stripes white red pipe deep stuck holes forced patent single where'.split()); SH = [(n, RT.to_en(a), RT.to_en(b)) for n, a, b in SH]
for a, b, w in WA:
    if cur and ((clean(w) in FORCE) or len(' '.join(clean(x[2]) for x in cur)) + 1 + len(clean(w)) > (16 if EN else 13) or len(cur) == 3 or re.search(r'[.,?!]$', cur[-1][2]) or (a - cur[-1][1] > .30)): pages.append(cur); cur = []
    cur.append((a, b, w))
pages.append(cur); caps = [[p[0][0], p[-1][1], [clean(x[2]) for x in p]] for p in pages if p[0][0] > HOOK - .1]
for i, c in enumerate(caps): n = caps[i + 1][0] if i + 1 < len(caps) else c[1] + .5; c[1] = min(n, c[1] + .40)
if os.environ.get('LIST'): print(' | '.join(' '.join(c[2]) for c in caps)); sys.exit()
_c = {}
def text(words, size=112, stroke=12, key=KEY):
    k = (tuple(words), size)
    if k in _c: return _c[k]
    f = ImageFont.truetype(FHE, size, layout_engine=B); fl = ImageFont.truetype(FLA, size, layout_engine=B); he = lambda c: '\u0590' <= c <= '\u05ff'; sp = int(size * .27); ws = [sum((f if he(c) else fl).getlength(c) for c in w) for w in words]; bb = f.getbbox('םק'); w_ = int(sum(ws) + sp * (len(words) - 1) + 100); h_ = bb[3] - bb[1] + 130
    def layer(fill, st, sc):
        im = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for ps in ((st, 0) if st else (0,)):          # outline of the whole word first, then the letters on top
            if EN:          # English runs left to right
                x = 50
                for w, ww in zip(words, ws):
                    q = dict(font=fl, fill=fill or (YEL if w in key else WH)); d.text((x, 55 - bb[1]), w, stroke_width=ps, stroke_fill=sc, **q) if ps else d.text((x, 55 - bb[1]), w, **q); x += ww + sp
                continue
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
T1, T2 = (text(['Where', 'do', 'the'], 124, 15, set()), text(['stripes', 'come', 'from?'], 112, 16, {'stripes'})) if EN else (text(['מאיפה', 'מגיעים'], 132, 16, set()), text(['הפסים', 'במשחה?'], 140, 16, {'הפסים'}))
TCUT = next(q[1] for q in SHT if q[0] == 'b02'); TCUT = RT.to_en(TCUT) if EN else TCUT
TSRC = next(q[1] for q in SHT if q[0] == 'b09') + .10
if TRIAL: HOOK = TCUT - .05; T1, T2 = (text(['This', 'slice', 'is'], 122, 15, set()), text(['not', 'a', 'triangle'], 128, 16, {'triangle'})) if EN else (text(['זה', 'בכלל'], 150, 16, set()), text(['לא', 'משולש'], 176, 18, {'משולש'}))
def overlay(fr, t):
    if t < HOOK:
        o = 1 - ease((t - HOOK + .14) / .14)
        for l, y, t0 in ((T1, 330, .04), (T2, 510, .30)):
            if t >= t0: k = ease((t - t0) / .16); paste(fr, l, 540, y, .82 + .18 * k, min(1, k * 1.3) * o)
        return fr
    if FULL: FC.draw(fr, t, CIN, CTAP)
    if FULL and FC.visible(t, CIN, CTAP): return fr
    for a, b, w in caps:
        if a <= t < b: k = ease((t - a) / .09); paste(fr, text(w), 540, next((CAPS.get(n, 1360) for n, s0, s1 in SH if (a + b) / 2 < s1), 1360), .90 + .10 * k, min(1, .4 + .6 * k)); break
    return fr
def cover(im):
    """the very first frame: one big title in the middle, over a clean picture"""
    fr = im.convert('RGBA'); fr.alpha_composite(Image.new('RGBA', fr.size, (0, 0, 0, 40)))
    if TRIAL:
        for l, y in ((T1, 840), (T2, 1060)): paste(fr, l, 540, y)
        return fr.convert('RGB')
    for words, y, size, key in (((['Where', 'do', 'the'], 960, 140, set()), (['stripes'], 1120, 200, {'stripes'}), (['come', 'from?'], 1290, 150, set())) if EN else ((['מאיפה', 'מגיעים'], 1000, 170, set()), (['הפסים?'], 1210, 220, {'הפסים?'}))): paste(fr, text(words, size, 18, key), 540, y)
    return fr.convert('RGB')
idx = {int(re.findall(r'f(\d+)', os.path.basename(f))[0]): f for f in glob.glob(f'{FR}/f[0-9]*.*')}; NF = round(DUR * FPS); miss = [i for i in range(NF) if i not in idx]; print('missing frames', len(miss), miss[:10])
def frame_(i):
    k = i if i in idx else max((q for q in idx if q <= i), default=min(idx)); return Image.open(idx[k]).convert('RGB').resize((W, H), Image.LANCZOS)
def one(i):
    if TRIAL and i / FPS < TCUT: im = frame_(min(max(idx), round(TSRC * FPS) + round(i * min(1.0, 3.1 / TCUT))))
    elif EN:
        x = min(max(idx), RT.to_he(i / FPS) * FPS); a, f = int(x), x - int(x);
        im = frame_(int(round(x)))
    else: im = frame_(i)
    if i == 0: return cover(im).tobytes()
    if os.environ.get('SHARP', '1') == '1': im = im.filter(ImageFilter.UnsharpMask(2.0, 40, 2))
    if FULL and CIN <= i / FPS < CTAP + FC.HOLD: a = ease((i / FPS - CIN) / FC.IN) * (1 - ease((i / FPS - CTAP - FC.HOLD + FC.OUT) / FC.OUT)); im = im.filter(ImageFilter.GaussianBlur(7 * a)) if a > .02 else im
    return overlay(im.convert('RGBA'), i / FPS).convert('RGB').tobytes()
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
