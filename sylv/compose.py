# frames (fNNNN.png/jpg, 30 fps) -> video.  python3 -I compose.py FRAMES OUT.mp4 ig|tt|yt   (ig: comment end card, tt: nothing, yt: follow card)
import json, os, sys, re, glob, subprocess, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D)
FR, OUTF = sys.argv[1], sys.argv[2]; VAR = sys.argv[3] if len(sys.argv) > 3 else 'tt'; W, H = 1080, 1920; EN = bool(os.environ.get('EN')); TMP = '/tmp/plc'; os.makedirs(TMP, exist_ok=True)
END = 46.7; NF = int(round(END * 30)); TMP = '/tmp/syc_' + VAR + ('_en' if os.environ.get('EN') else ''); os.makedirs(TMP, exist_ok=True)
sys.path.insert(0, R + '/common'); import follow_card12 as FC
HEND = END; exec(open(D + '/retime.py').read()) if EN else None; E_ = to_en if EN else (lambda t: t); H_ = to_he if EN else (lambda t: t)
CIN = END - (.0 if EN else .15); CTAP = CIN + 1.75; DUR = CIN + 2.45 if VAR == 'yt' else END; NT = int(round(DUR * 30)); FC.english() if EN else None
CUTS_T = [2.15, 3.52, 8.15, 10.55, 12.30, 14.9, 18.45, 22.75, 27.0, 29.35, 33.35, 35.95, 38.0, 41.4, 44.6]
CUTS_T = [E_(c) for c in CUTS_T]
B = ImageFont.Layout.BASIC; FHE, FLA = R + '/popcorn/rubik-he.ttf', R + '/popcorn/rubik-la.ttf'; YEL, WH = (255, 217, 61, 255), (255, 255, 255, 255)
KEY = set('סילבסטר אפיפיור ברומא דרקון לעיר שמו מת בדצמבר מוזר עשר בלטינית העשירי במרץ מרד המנהיגים לינואר מגרמניה שמח'.split()); clean = lambda w: re.sub(r'[\u0591-\u05c7]|[.,?!:]+$', '', w)
_c = {}
def text(words, size=112, stroke=12, key=None):
    key = KEY if key is None else key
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
WA = [(a, b, w) for a, b, w in json.load(open(D + '/words.json'))]; pages, cur = [], []
if EN: WA = [(a, b, w) for a, b, w in json.load(open(D + '/words_en.json'))]
for a, b, w in WA:
    if cur and (len(' '.join(clean(x[2]) for x in cur)) + 1 + len(clean(w)) > (16 if EN else 13) or len(cur) == 3 or re.search(r'[.,?!]$', cur[-1][2]) or a - cur[-1][1] > .30): pages.append(cur); cur = []
    cur.append((a, b, w))
pages.append(cur); HOOK = 1.6; caps = [[p[0][0], p[-1][1], [clean(x[2]) for x in p]] for p in pages]
for i, c in enumerate(caps): c[1] = min(caps[i + 1][0] if i + 1 < len(caps) else END, c[1] + .4)
T1, T2 = text(['מי', 'זה', 'בכלל'], 138, 16, set()), text(['סילבסטר?'], 170, 17, {'סילבסטר?'})
if EN: KEY = set('Sylvester pope Rome dragon city died December ten tenth March revolt January Germany happy strangest'.split()); T1, T2 = text(['Who', 'was'], 150, 16, set()), text(['Sylvester?'], 148, 17, {'Sylvester?'})
def overlay(fr, t):
    if t < HOOK:
        o = 1 - ease((t - HOOK + .14) / .14)
        for l, y, t0 in ((T1, 330, .04), (T2, 510, .30)):
            if t >= t0: k = ease((t - t0) / .16); paste(fr, l, 540, y, .82 + .18 * k, min(1, k * 1.3) * o)
    for a, b, w in caps:
        if a <= t < b: k = ease((t - a) / .09); paste(fr, text(w), 540, 1500 if any(E_(p) <= t < E_(q) for p, q in ((14.9, 27.0), (33.35, 35.95), (38.0, 41.4))) else 1360, .90 + .10 * k, min(1, .4 + .6 * k)); break
    return fr
def mix():
    SR = 44100; n = int(DUR * SR); g = np.random.default_rng(3)
    v = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', D + ('/voice_fast_en.wav' if EN else '/voice_fast.wav'), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32)[:n]
    out = np.zeros(n); out[:len(v)] += v
    def low(x, k): c = np.cumsum(np.r_[0, x]); y = (c[k:] - c[:-k]) / k; return np.r_[y, np.zeros(len(x) - len(y))]
    def put(t0, x, amp):
        t0 = E_(t0) if t0 < HEND else t0; i = max(0, int(t0 * SR)); j = min(n, i + len(x))
        if j > i: out[i:j] += amp * x[:j - i]
    T = lambda d: np.arange(int(d * SR)) / SR
    def noise(d, k): x = low(g.standard_normal(int(d * SR)), k); return x / np.abs(x).max()
    def whoosh(t0, d, amp, k=14): x = noise(d, k); put(t0, x * np.sin(np.pi * np.arange(len(x)) / len(x)) ** 2, amp)
    def boom(t0, amp): q = T(.7); put(t0, np.sin(2 * np.pi * np.cumsum(90 * np.exp(-q * 4) + 34) / SR) * np.exp(-q * 6), amp)
    def shing(t0, amp): q = T(.22); h = g.standard_normal(len(q)); h = h - low(h, 6); put(t0, (h / np.abs(h).max() * .7 + .5 * np.sin(2 * np.pi * np.cumsum(5200 - 9000 * q) / SR)) * np.exp(-q * 18), amp)
    def bed(a, b, x, amp): x = x[:int((b - a) * SR)]; f = int(.25 * SR); e = np.ones(len(x)); e[:f] = np.linspace(0, 1, f); e[-f:] = np.linspace(1, 0, f); put(a, x * e, amp)
    def tone(t0, fr, d, amp, dec=6.): q = T(d); put(t0, sum(np.sin(2 * np.pi * fr * k_ * q) / k_ ** 1.6 for k_ in (1, 2, 3, 4.2)) * np.exp(-q * dec), amp)
    def crackle(a, b, amp):
        for t_ in np.sort(g.uniform(a, b, int((b - a) * 16))): x = noise(.03, 3); put(t_, x * np.exp(-np.arange(len(x)) / SR * 160), amp * g.uniform(.3, 1))
    def stone(t0, amp): boom(t0, amp); x = noise(.25, 18); put(t0, x * np.exp(-np.arange(len(x)) / SR * 22), amp * .8)
    def clink(t0, amp): [tone(t0 + o, f_, .5, amp * a_, 11) for o, f_, a_ in ((0, 2637, 1), (.012, 3951, .7), (.02, 5274, .4))]
    def firework(t0, amp): x = noise(.9, 26); put(t0, x * np.exp(-np.arange(len(x)) / SR * 6), amp); crackle(t0 + .15, t0 + 1.0, amp * .35)
    air = noise(DUR, 60); crowd = noise(DUR, 34); crowd = crowd * (.7 + .3 * np.sin(2 * np.pi * .8 * np.arange(len(crowd)) / SR))
    for a, b in ((0, 3.52), (41.4, 46.7)): bed(a, b, crowd, .030); [firework(a + t_, .05) for t_ in np.arange(.1, b - a - .5, .85)]
    clink(.42, .035); clink(1.28, .030); whoosh(2.12, .5, .07, 24); clink(42.0, .035); clink(44.0, .03)
    bed(3.52, 8.15, air, .030); crackle(3.52, 8.15, .012); [stone(t_, .018) for t_ in np.arange(6.1, 8.1, .42)]; stone(4.6, .03)
    bed(8.15, 12.30, noise(5, 160), .045); crackle(8.15, 12.3, .018); q = T(1.25); rr = low(g.standard_normal(len(q)), 30); rr /= np.abs(rr).max(); put(9.05, (rr * .9 + .5 * np.sign(np.sin(2 * np.pi * np.cumsum(62 + 16 * np.sin(2 * np.pi * 9 * q)) / SR))) * np.sin(np.pi * np.minimum(1, q / 1.25)) ** .7, .085); boom(11.45, .13); q = T(.8); rr = low(g.standard_normal(len(q)), 40); put(11.6, rr / np.abs(rr).max() * np.sin(np.pi * q / .8) ** 2, .06)
    bed(12.30, 18.45, noise(7, 120), .022); stone(12.98, .09); tone(13.35, 880, .9, .022); x = noise(1.4, 34); put(15.05, x * np.sin(np.pi * np.arange(len(x)) / len(x)) ** .6 * (.8 + .2 * np.sin(np.arange(len(x)) / SR * 90)), .10); stone(16.45, .14); tone(16.5, 98, 2.2, .06, 1.8)
    bed(18.45, 27.0, air, .025); tone(20.55, 660, .7, .028); tone(21.25, 990, .9, .032)
    for i_ in range(10): u_ = (i_ + .5) / 10; tone(22.9 + 2.55 * (u_ + .08 * np.sin(2 * np.pi * u_)), 880 - 45 * i_, .22, .020, 16)
    tone(25.7, 1320, 1.0, .032)
    bed(27.0, 29.35, noise(3, 90), .045); [stone(27.0 + t_, .045) for t_ in np.arange(.12, 2.2, .507)]; crackle(27.0, 29.35, .02); [whoosh(27.0 + t_, .22, .035, 6) for t_ in (.2, .55, .9, 1.3, 1.7)]
    bed(29.35, 33.35, air, .025); tone(30.45, 1568, .8, .024); tone(30.52, 1976, .8, .018)
    bed(33.35, 35.95, air, .022); whoosh(33.5, .8, .06, 30); stone(34.62, .10); whoosh(33.95, .8, .06, 30); stone(35.02, .11)
    w_ = noise(5.45, 50); bed(35.95, 41.4, w_ * (.6 + .4 * np.sin(2 * np.pi * .35 * np.arange(len(w_)) / SR)), .045)
    q = T(1.3); put(36.05, (np.sin(2 * np.pi * 116 * q) + .8 * np.sin(2 * np.pi * 146 * q) + .4 * np.sin(2 * np.pi * 232 * q)) * np.minimum(1, q / .15) * np.minimum(1, (1.3 - q) / .4), .022); stone(36.70, .10); clink(38.3, .014); whoosh(38.35, .5, .05, 20); tone(38.75, 1047, .6, .026); tone(38.85, 1568, .8, .024)
    whoosh(44.75, .35, .03, 20); tone(45.75, 2093, .5, .02)
    if VAR == 'yt':
        fv = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', FC.VOICE, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32); k0 = int((CIN + .08) * SR); fv = fv[:n - k0]; out[k0:k0 + len(fv)] += .95 * fv
    w = wave.open(TMP + '/raw.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', TMP + '/raw.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=8,volume=2.4dB,alimiter=limit=0.84:level=0', '-ar', '48000', TMP + '/mix.wav'], check=True)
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
            k = 1 - abs(d) / (.10 if d < 0 else .14); z = 1 + .05 * k
            base = np.asarray(zoom(im, z), np.float32)
            for j in (1, 2, 3): base += np.asarray(zoom(im, z + .012 * k * j), np.float32)
            im = Image.fromarray((base / 4).astype(np.uint8))
    return im
def cover():
    fr = Image.fromarray(get(int(2.95 * 30)).astype(np.uint8)).convert('RGBA'); fr.alpha_composite(Image.new('RGBA', fr.size, (0, 0, 0, 30)))
    for words, y, size, key in ((['Who', 'was'], 1330, 150, set()), (['Sylvester?'], 1520, 150, {'Sylvester?'})) if EN else ((['מי', 'זה', 'בכלל'], 1330, 150, set()), (['סילבסטר?'], 1520, 190, {'סילבסטר?'})): paste(fr, text(words, size, 18, key), 540, y)
    return fr.convert('RGB')
for i in range(NT):
    t = i / 30
    ih = min(NF - 1, int(round(H_(t) * 30))) if EN else i
    if i == 0: pw.stdin.write(cover().tobytes()); continue
    im = Image.fromarray(get(ih).astype(np.uint8)).filter(ImageFilter.UnsharpMask(2.0, 45, 2)); im = fx(im, t)
    if VAR == 'yt' and t >= CIN:
        a = ease((t - CIN) / .15); fr = zoom(im, 1 + .02 * (t - CIN)).filter(ImageFilter.GaussianBlur(9 * a)).convert('RGBA'); FC.draw(fr, t, CIN, CTAP)
    else: fr = overlay(im.convert('RGBA'), t)
    pw.stdin.write(fr.convert('RGB').tobytes())
pw.stdin.close(); assert pw.wait() == 0
if VAR == 'ig': subprocess.run([sys.executable, R + '/ascent/endcard.py', TMP + '/body.mp4', 'smart', 'comment', OUTF, '1'], check=True)
print('done', OUTF)
