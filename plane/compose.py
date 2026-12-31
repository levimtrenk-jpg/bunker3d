# frames (fNNNN.png/jpg, 30 fps) -> video.  python3 -I compose.py FRAMES OUT.mp4 ig|tt|yt   (ig: comment end card, tt: nothing, yt: follow card)
import json, os, sys, re, glob, subprocess, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D)
FR, OUTF = sys.argv[1], sys.argv[2]; VAR = sys.argv[3] if len(sys.argv) > 3 else 'tt'; W, H = 1080, 1920; EN = False; TMP = '/tmp/plc'; os.makedirs(TMP, exist_ok=True)
TM = json.load(open(D + '/times.json')); END = TM['end']; NF = int(round(END * 30))
sys.path.insert(0, R + '/common'); import follow_card12 as FC
CIN = END - .15; CTAP = CIN + 1.75; DUR = CIN + 2.45 if VAR == 'yt' else END; NT = int(round(DUR * 30))
MORE = [a for a in (8.887, 10.27, 12.79, 13.86, 14.86, 16.07, 17.69, 18.97, 20.84, 22.27, 23.97, 25.33, 26.74, 28.80, 31.32, 32.82, 34.04, 36.21, 38.20)]
T2_, T3_ = TM['cut2'], TM['cut3']; CUT0, STEP, TA = T2_ + .12, .14, 1.15
CUTS_T = [TA, T2_, T3_, T3_ + 1.45] + MORE; SL = [CUT0 + STEP * i for i in range(7)]
B = ImageFont.Layout.BASIC; FHE, FLA = R + '/popcorn/rubik-he.ttf', R + '/popcorn/rubik-la.ttf'; YEL, WH = (255, 217, 61, 255), (255, 255, 255, 255)
KEY = set('ישבתם לחם האף הזנב מנוע מכ"ם סערות הטייסים מחשבים מתחתיכם נעלמות דלק סנטימטר הגלגלים קערה האוויר הנסתר חשמל יושבים'.split()); clean = lambda w: re.sub(r'[\u0591-\u05c7]|[.,?!:]+$', '', w)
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
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def paste(fr, l, cx, cy, sc=1.0, al=1.0):
    if sc != 1.0: l = l.resize((max(1, int(l.width * sc)), max(1, int(l.height * sc))), Image.LANCZOS)
    if al < 1: l = l.copy(); l.putalpha(l.getchannel('A').point(lambda p: int(p * al)))
    fr.alpha_composite(l, (int(cx - l.width / 2), int(cy - l.height / 2)))
WA = [(a, b, w) for a, b, w in json.load(open(D + '/words.json')) if a < END - .1]; pages, cur = [], []
for a, b, w in WA:
    if cur and (len(' '.join(clean(x[2]) for x in cur)) + 1 + len(clean(w)) > 13 or len(cur) == 3 or re.search(r'[.,?!]$', cur[-1][2]) or a - cur[-1][1] > .30): pages.append(cur); cur = []
    cur.append((a, b, w))
pages.append(cur); HOOK = 1.6; caps = [[p[0][0], p[-1][1], [clean(x[2]) for x in p]] for p in pages]
for i, c in enumerate(caps): c[1] = min(caps[i + 1][0] if i + 1 < len(caps) else END, c[1] + .4)
T1, T2 = text(['על', 'מה', 'אתם'], 138, 16, set()), text(['באמת', 'יושבים?'], 150, 17, {'יושבים?'})
def overlay(fr, t):
    if t < HOOK:
        o = 1 - ease((t - HOOK + .14) / .14)
        for l, y, t0 in ((T1, 330, .04), (T2, 510, .30)):
            if t >= t0: k = ease((t - t0) / .16); paste(fr, l, 540, y, .82 + .18 * k, min(1, k * 1.3) * o)
    for a, b, w in caps:
        if a <= t < b: k = ease((t - a) / .09); paste(fr, text(w), 540, 1360, .90 + .10 * k, min(1, .4 + .6 * k)); break
    return fr
def mix():
    SR = 44100; n = int(DUR * SR); g = np.random.default_rng(3)
    v = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', D + '/voice_fast.wav', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32)[:n]
    out = np.zeros(n); out[:len(v)] += v
    def low(x, k): c = np.cumsum(np.r_[0, x]); y = (c[k:] - c[:-k]) / k; return np.r_[y, np.zeros(len(x) - len(y))]
    def put(t0, x, amp):
        i = max(0, int(t0 * SR)); j = min(n, i + len(x))
        if j > i: out[i:j] += amp * x[:j - i]
    T = lambda d: np.arange(int(d * SR)) / SR
    def noise(d, k): x = low(g.standard_normal(int(d * SR)), k); return x / np.abs(x).max()
    def whoosh(t0, d, amp, k=14): x = noise(d, k); put(t0, x * np.sin(np.pi * np.arange(len(x)) / len(x)) ** 2, amp)
    def boom(t0, amp): q = T(.7); put(t0, np.sin(2 * np.pi * np.cumsum(90 * np.exp(-q * 4) + 34) / SR) * np.exp(-q * 6), amp)
    def shing(t0, amp): q = T(.22); h = g.standard_normal(len(q)); h = h - low(h, 6); put(t0, (h / np.abs(h).max() * .7 + .5 * np.sin(2 * np.pi * np.cumsum(5200 - 9000 * q) / SR)) * np.exp(-q * 18), amp)
    air = noise(DUR, 40); out += .05 * air
    q = T(T2_); env = np.minimum(1, q / .08) * np.where(q < .9, 1, np.maximum(.35, 1 - (q - .9) * .6))   # engine roar + turbine whine
    roar = noise(T2_, 90)[:len(q)] + .5 * noise(T2_, 12)[:len(q)]; whine = np.sin(2 * np.pi * np.cumsum(520 + 900 * np.minimum(1, q / 1.1)) / SR) + .5 * np.sin(2 * np.pi * np.cumsum(780 + 1300 * np.minimum(1, q / 1.1)) / SR)
    put(0, roar * env, .20); put(0, whine * env, .022)
    whoosh(.45, .9, .30, 22); boom(0, .22); whoosh(TA - .2, .4, .24, 10); whoosh(TA + .5, .8, .14, 30)
    whoosh(T2_ - .18, .36, .22, 10)
    for c in SL: shing(c, .16); boom(c + .06, .07)
    whoosh(SL[-1] + .1, .7, .16, 26)
    whoosh(T3_ - .2, .45, .28, 12); boom(T3_ + .02, .20); boom(T3_ + .55, .14); shing(T3_ + .18, .07)
    for q_ in (.75, 1.15, 1.55, 1.95, 2.35): q = T(.3); put(T3_ + q_, np.sin(2 * np.pi * 1180 * q) * np.exp(-q / .06), .07)
    whoosh(T3_ + 1.3, .3, .18, 10)
    for j, c in enumerate(MORE): whoosh(c - .16, .32, .17, 9 + j % 3 * 6); boom(c + .01, .07)
    for c in (14.9, 15.08, 15.3): boom(c, .17)                                  # the suitcases jump
    whoosh(17.9, 1.0, .10, 60); whoosh(19.1, 1.6, .16, 70)                      # fuel sloshing
    q = T(1.15); put(35.05, np.sign(np.sin(2 * np.pi * 110 * q)) * (.6 + .4 * np.sin(2 * np.pi * 17 * q)) * np.minimum(1, q / .1) * np.minimum(1, (1.15 - q) / .2), .035)
    for c in (34.2, 35.1): shing(c, .06)
    whoosh(37.3, .5, .24, 14); boom(37.72, .34); whoosh(38.3, 1.5, .22, 24)      # slices slam shut, fly away
    if VAR == 'yt':
        fv = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', FC.VOICE, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32); put(CIN + .08, fv, .95)
    w = wave.open(TMP + '/raw.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', TMP + '/raw.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=8', '-ar', '48000', TMP + '/mix.wav'], check=True)
idx = {int(re.findall(r'f(\d+)', os.path.basename(f))[0]): f for f in glob.glob(f'{FR}/f[0-9]*.*')}; miss = [i for i in range(NF) if i not in idx]; print('frames', len(idx), 'missing', miss[:10])
assert not miss
def get(k): return np.asarray(Image.open(idx[min(k, NF - 1)]).convert('RGB').resize((W, H), Image.LANCZOS), np.float32)
mix()
pw = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', TMP + '/mix.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{DUR:.3f}', OUTF if VAR != 'ig' else TMP + '/body.mp4'], stdin=subprocess.PIPE)
def zoom(im, z):
    w, h = W / z, H / z; return im.resize((W, H), Image.BILINEAR, box=((W - w) / 2, (H - h) / 2, (W + w) / 2, (H + h) / 2))
def fx(im, t):
    for c in CUTS_T:                               # punchy transition: zoom blur into the cut, zoom punch out of it
        d = t - c
        if -.10 <= d < .14:
            k = 1 - abs(d) / (.10 if d < 0 else .14); z = 1 + .16 * k
            base = np.asarray(zoom(im, z), np.float32)
            for j in (1, 2, 3): base += np.asarray(zoom(im, z + .035 * k * j), np.float32)
            im = Image.fromarray((base / 4).astype(np.uint8))
            if 0 <= d < .04 and c in (TA, T2_, T3_, 37.75): im = Image.blend(im, Image.new('RGB', im.size, (255, 255, 255)), .30)
    for c in SL:                                   # a kick on every slice
        d = t - c - .06
        if 0 <= d < .12:
            k = 1 - d / .12; s_ = zoom(im, 1 + .045 * k); im = s_
    return im
def cover():
    fr = Image.fromarray(get(24).astype(np.uint8)).convert('RGBA'); fr.alpha_composite(Image.new('RGBA', fr.size, (0, 0, 0, 40)))
    for words, y, size, key in ((['על', 'מה', 'אתם'], 800, 170, set()), (['באמת', 'יושבים?'], 1010, 180, {'יושבים?'})): paste(fr, text(words, size, 18, key), 540, y)
    return fr.convert('RGB')
for i in range(NT):
    t = i / 30
    if i == 0: pw.stdin.write(cover().tobytes()); continue
    im = Image.fromarray(get(i).astype(np.uint8)).filter(ImageFilter.UnsharpMask(2.0, 45, 2)); im = fx(im, t)
    if VAR == 'yt' and t >= CIN:
        a = ease((t - CIN) / .15); fr = zoom(im, 1 + .02 * (t - CIN)).filter(ImageFilter.GaussianBlur(9 * a)).convert('RGBA'); FC.draw(fr, t, CIN, CTAP)
    else: fr = overlay(im.convert('RGBA'), t)
    pw.stdin.write(fr.convert('RGB').tobytes())
pw.stdin.close(); assert pw.wait() == 0
if VAR == 'ig': subprocess.run([sys.executable, R + '/ascent/endcard.py', TMP + '/body.mp4', 'smart', 'comment', OUTF, '1'], check=True)
print('done', OUTF)
