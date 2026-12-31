# frames (fNNNN.png/jpg, 30 fps) -> video.  python3 -I compose.py FRAMES OUT.mp4 ig|tt|yt   (ig: comment end card, tt: nothing, yt: follow card)
import json, os, sys, re, glob, subprocess, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D)
FR, OUTF = sys.argv[1], sys.argv[2]; VAR = sys.argv[3] if len(sys.argv) > 3 else 'tt'; W, H = 1080, 1920; EN = bool(os.environ.get('EN')); TMP = '/tmp/plc'; os.makedirs(TMP, exist_ok=True)
WW = json.load(open(D + '/words.json')); END = WW[-1][1] + .35; NF = int(round(END * 30)); TMP = '/tmp/mrc_' + VAR + ('_en' if os.environ.get('EN') else ''); os.makedirs(TMP, exist_ok=True)
sys.path[:0] = [D, R + '/common']; import sound; import follow_card12 as FC
HEND = END; exec(open(D + '/retime.py').read()) if EN else None; E_ = to_en if EN else (lambda t: t); H_ = to_he if EN else (lambda t: t)
CIN = END - (.0 if EN else .15); CTAP = CIN + 1.75; DUR = CIN + 2.45 if VAR == 'yt' else END; NT = int(round(DUR * 30)); FC.english() if EN else None
SHOTS = [('m1', 0, 2.47, .7), ('m2', 2.47, 5.95, .5), ('m3', 5.95, 7.85, .6), ('m4', 7.85, 9.97, .5), ('m5', 9.97, 11.44, .6), ('m6', 11.44, 12.98, .7), ('m7', 12.98, 14.38, .5), ('m8', 14.38, 16.19, .7), ('m9', 16.19, 18.41, .7), ('m10', 18.41, 20.04, .5), ('m11', 20.04, 23.11, .7), ('m12', 23.11, 27.28, .6), ('m13', 27.28, 29.16, .7),
         ('m14', 29.16, 31.42, .5), ('m15', 31.42, 34.02, .5), ('m16', 34.02, 35.32, .5), ('m17', 35.32, 37.92, .6), ('m18', 37.92, 39.62, .5), ('m19', 39.62, 42.33, .5), ('m20', 42.33, 43.52, .6), ('m21', 43.52, 47.23, .6), ('m22', 47.23, 49.86, .6), ('m23', 49.86, END, .6)]
CUTS_T = [q[1] for q in SHOTS if q[0] in ('m4', 'm7', 'm9', 'm13', 'm14', 'm17', 'm21', 'm22')]          # new places only
CUTS_T = [E_(c) for c in CUTS_T]
B = ImageFont.Layout.BASIC; FHE, FLA = R + '/popcorn/rubik-he.ttf', R + '/popcorn/rubik-la.ttf'; YEL, WH = (255, 217, 61, 255), (255, 255, 255, 255)
KEY = set('גולה צבעונית חור סדק הצבע מבקבוקים מאלף ומאתיים דבש לוהט צבע הטריק הלב ריבה סופגנייה כדור מספריים לטיפות גלילים חריצים במקסיקו מיליון לצבע'.split()); clean = lambda w: re.sub(r'[\u0591-\u05c7]|[.,?!:]+$', '', w)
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
T1, T2 = text(['איך', 'הצבע'], 138, 16, set()), text(['נכנס', 'לגולה?'], 160, 17, {'לגולה?'})
if EN: KEY = set('marble colorful hole crack color bottles furnace twelve hundred honey glowing trick heart jam donut ball shears drops rollers Mexico million around'.split()); T1, T2 = text(['How', 'did', 'color'], 124, 16, set()), text(['get', 'in?'], 160, 17, {'in?'})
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
    v = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', D + ('/voice_fast_en.wav' if EN else '/voice_fast.wav'), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32)[:n]
    out = np.zeros(n); out[:len(v)] += v
    def low(x, k): c = np.cumsum(np.r_[0, x]); y = (c[k:] - c[:-k]) / k; return np.r_[y, np.zeros(len(x) - len(y))]
    def put(t0, x, amp):
        t0 = E_(t0) if t0 < HEND else t0; i = max(0, int(t0 * SR)); j = min(n, i + len(x))
        if j > i: out[i:j] += amp * x[:j - i]
    m_ = sound.build(DUR, SHOTS, E_)[:n]; out[:len(m_)] += .62 * m_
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
    fr = Image.fromarray(get(int(3.6 * 30)).astype(np.uint8)).convert('RGBA'); fr.alpha_composite(Image.new('RGBA', fr.size, (0, 0, 0, 30)))
    for words, y, size, key in (((['How', 'did', 'color'], 1330, 124, set()), (['get', 'in?'], 1510, 160, {'in?'})) if EN else ((['איך', 'הצבע'], 1330, 150, set()), (['נכנס', 'לגולה?'], 1520, 160, {'לגולה?'}))): paste(fr, text(words, size, 18, key), 540, y)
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
