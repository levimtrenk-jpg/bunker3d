# frames (every 2nd fNNNN, 30 fps clock) -> finished video.  python3 compose.py FRAMES OUT.mp4 [DUR]     PV=30: one tile a second instead of the video
import json, subprocess, os, sys, re, glob, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); sys.path[:0] = [D, R + '/common']
import sound; from times import T, at, S as SHT, W as WORDS, END as END_
import follow_pop as FP
FR, OUTF = sys.argv[1], sys.argv[2]; W, H, FPS = 1080, 1920, 30; END = END_; DUR = float(sys.argv[3]) if len(sys.argv) > 3 else END; TMP = '/tmp/erc'; os.makedirs(TMP, exist_ok=True)
FPOP = END - FP.DUR - .02
if not os.environ.get('PV') and not os.environ.get('LIST'): sound.master(DUR, TMP + '/mix.wav')
if os.environ.get('AUDIO'): sys.exit()
B = ImageFont.Layout.BASIC; FHE, FLA = R + '/popcorn/rubik-he.ttf', R + '/popcorn/rubik-la.ttf'; YEL, WH = (255, 217, 61, 255), (255, 255, 255, 255); CAPS = {'s8': 1440}; SH = [(q[0], q[1], q[2]) for q in SHT]; FORCE = {'והטעות', 'כי', 'שמהם', 'אבל', 'ושם', 'הוא', 'ולפעמים', 'החום', 'במקפיא', 'אז'}
HOOK = 1.55; KEY = set('בעט הטעות עיפרון אבק שחור הגומי דיו נוזל הכחול חור נמחק החום הקור במקפיא סודות'.split()); clean = lambda w: re.sub(r'[.,?!:]+$', '', w)
WA = [[T(a), T(b), w] for a, b, w in WORDS]; pages, cur = [], []
for a, b, w in WA:
    if cur and ((clean(w) in FORCE) or len(' '.join(clean(x[2]) for x in cur)) + 1 + len(clean(w)) > 13 or len(cur) == 3 or re.search(r'[.,?!:]$', cur[-1][2]) or (a - cur[-1][1] > .30)): pages.append(cur); cur = []
    cur.append((a, b, w))
pages.append(cur); caps = [[p[0][0], p[-1][1], [clean(x[2]) for x in p]] for p in pages if p[0][0] > HOOK - .1]
for i, c in enumerate(caps): n = caps[i + 1][0] if i + 1 < len(caps) else c[1] + .5; c[1] = min(n, c[1] + .40)          # gone before the camera drops to the phone
if os.environ.get('LIST'): print(' | '.join(' '.join(c[2]) for c in caps)); sys.exit()
_c = {}
def text(words, size=112, stroke=12, key=KEY):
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
T1, T2 = text(['טעיתם'], 150, 16, set()), text(['בעט?'], 150, 16, {'בעט?'})
def pill(word):
    """part label: black pill, yellow border, yellow letters"""
    k = ('pill', word)
    if k not in _c:
        f = ImageFont.truetype(FHE, 66, layout_engine=B); g = ImageFont.truetype(FLA, 66, layout_engine=B); q = lambda c: f if '\u0590' <= c <= '\u05ff' or c == ' ' else g; w = int(sum(q(c).getlength(c) for c in word)); im = Image.new('RGBA', (w + 84, 112), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((3, 3, w + 80, 108), 52, fill=(14, 14, 16, 240), outline=YEL, width=6); x = w + 42; bb = f.getbbox('םק')
        for c in word: x -= q(c).getlength(c); d.text((x, 56 - (bb[1] + bb[3]) / 2), c, font=q(c), fill=YEL)
        _c[k] = im
    return _c[k]
def overlay(fr, t):
    if t < HOOK:
        o = 1 - ease((t - HOOK + .14) / .14)
        for l, y, t0 in ((T1, 330, -.2), (T2, 500, -.2)):
            if t >= t0: k = ease((t - t0) / .16); paste(fr, l, 540, y, .82 + .18 * k, min(1, k * 1.3) * o)
        return fr
    for a, b, w in caps:
        if a <= t < b: k = ease((t - a) / .09); paste(fr, text(w), 540, next(CAPS.get(n, 1290) for n, s0, s1 in SH if (a + b) / 2 < s1), .90 + .10 * k, min(1, .4 + .6 * k)); break
    if t >= FPOP: FP.draw_pop(fr, t - FPOP, cy=1450)
    return fr
idx = {int(re.findall(r'f(\d+)', os.path.basename(f))[0]): f for f in glob.glob(f'{FR}/f[0-9]*.*')}; NF = round(DUR * FPS); miss = [i for i in range(NF) if i not in idx]; print('missing frames', len(miss), miss[:10])
def one(i):
    k = i if i in idx else max((q for q in idx if q <= i), default=min(idx)); im = Image.open(idx[k]).convert('RGB').resize((W, H), Image.LANCZOS)
    if k < i and i + 1 in idx and not any(round(a * FPS) == i + 1 for _, a, _b in SH): im = Image.blend(im, Image.open(idx[i + 1]).convert('RGB').resize((W, H), Image.LANCZOS), .5)          # rendered at 15: blend the in-between, never across a cut
    if os.environ.get('SHARP', '1') == '1': im = im.filter(ImageFilter.UnsharpMask(2.0, 50, 2))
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
