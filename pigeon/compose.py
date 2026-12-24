# frames (fNNNN.png, 30 fps) -> video: narration, captions of 1-3 words, hook title, place labels, fire glow, action sound (no music), -14 LUFS / -1 dBTP
# python3 compose.py FRAMES OUT.mp4 DUR
import json, subprocess, os, sys, re, math, glob, numpy as np, wave
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); sys.path[:0] = [D, R + '/common']; import sound
FR, OUTF, DUR = sys.argv[1], sys.argv[2], float(sys.argv[3]); W, H, FPS = 1080, 1920, 30; TMP = '/tmp/pgc'; os.makedirs(TMP, exist_ok=True); INS, SPL = 3.95, 35.95; T = lambda v: v + (INS if v > SPL else 0)
WD = [(T(a), T(b), w) for a, b, w in json.load(open(D + '/words.json'))]; FNT = R + '/popcorn/rubik-he.ttf'; CAPY = 1190; YEL, WH = (255, 217, 61, 255), (255, 255, 255, 255)
def rd(p): x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(float); return x
if not os.environ.get('NOAUDIO'):
    v = rd(D + '/voice_fast.wav'); n = int(DUR * 48000); vo = np.zeros(n); s = int(SPL * 48000); a = v[:s]; vo[:min(n, len(a))] += a[:n]
    if DUR > T(SPL + .1): b = v[s:]; o = int((SPL + INS) * 48000); vo[o:o + len(b)] += b[:n - o]
    vo = vo * .9 / np.abs(vo).max(); fx = sound.track(DUR, T); e = np.sqrt(np.convolve(vo ** 2, np.ones(4800) / 4800, 'same')); duck = 1 - .45 * np.clip(e / .08, 0, 1); k = int(.12 * 48000); duck = np.convolve(duck, np.ones(k) / k, 'same'); mix = vo + fx * duck * float(os.environ.get('FX', .78)); print('voice rms', np.sqrt((vo ** 2).mean()), 'fx rms', np.sqrt((fx ** 2).mean()))
    def wr(p, x): w = wave.open(p, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    wr(TMP + '/raw.wav', mix * .7); wr(TMP + '/fx.wav', fx)
    def loud(f): o = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'loudnorm=I=-14:TP=-1.5:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; return json.loads(o[o.rindex('{'):o.rindex('}') + 1])
    g = -14 - float(loud(TMP + '/raw.wav')['input_i'])
    for _ in range(8):
        subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', TMP + '/raw.wav', '-af', f'volume={g:.2f}dB,alimiter=limit=0.80:level=false', '-ar', '48000', TMP + '/mix.wav']); q = loud(TMP + '/mix.wav'); print('LUFS', q['input_i'], 'TP', q['input_tp'])
        if abs(float(q['input_i']) + 14) < .15: break
        g += -14 - float(q['input_i'])
if os.environ.get('AUDIO'): sys.exit()
KEY = set('בסכנה חיפה ירושלים אש קופצת בבל סתם האמינו מילים ליונה הביתה בכלוב נץ נמחקה חשמל זרם קוד קצר ארוך קול לקיר שלח אור הבזקים שערה רחוק משנייה ענה להדליק'.split()); clean = lambda w: re.sub(r'[.,?!:]+$', '', w); iskey = lambda w: w in KEY or w[1:] in KEY
HOOK_END = 2.32; pages, cur = [], []
for a, b, w in WD:
    if a < HOOK_END - .02: continue
    if cur and (len(' '.join(clean(x[2]) for x in cur)) + 1 + len(clean(w)) > 13 or len(cur) == 3 or re.search(r'[.,?!:]$', cur[-1][2]) or a - cur[-1][1] > .30): pages.append(cur); cur = []
    cur.append((a, b, w))
pages.append(cur); LINK = set('על עד לא רק של את אם זה אין יש כל אבל אז'.split())
for i in range(len(pages) - 1):          # a page never ends on a small linking word, and no lonely word after a full page
    a, b = pages[i], pages[i + 1]
    if len(a) > 1 and not re.search(r'[.,?!:]$', a[-1][2]) and (a[-1][2] in LINK or (len(b) == 1 and len(a) == 3)) and len(' '.join(clean(x[2]) for x in [a[-1]] + b)) <= 14: b.insert(0, a.pop())
caps = [[p[0][0], p[-1][1], [clean(x[2]) for x in p]] for p in pages]
for i, c in enumerate(caps): nx = caps[i + 1][0] if i + 1 < len(caps) else c[1] + .4; c[1] = min(nx, c[1] + .40)
_c = {}
def text(words, size=112, stroke=12, allk=None, wide=745):
    k = (tuple(words), size, allk)
    if k in _c: return _c[k]
    f = ImageFont.truetype(FNT, size); d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); bb = [d.textbbox((0, 0), w, font=f) for w in words]; sp = int(size * .27); ws = [b[2] - b[0] for b in bb]; tw = sum(ws) + sp * (len(words) - 1)
    if tw > wide: return text(words, int(size * (wide - 5) / tw), stroke, allk, wide)
    top = min(b[1] for b in bb); bot = max(b[3] for b in bb); w_, h_ = tw + 90, bot - top + 90
    def layer(fill, sc):
        im = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); x = w_ - 45
        for w, b, ww in zip(words, bb, ws): x -= ww; dd.text((x - b[0], 45 - top), w, font=f, fill=fill or (YEL if (allk if allk is not None else iskey(w)) else WH), stroke_width=stroke, stroke_fill=sc); x -= sp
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
T1, T2 = text(['החבר', 'שלכם', 'בסכנה'], 128, 14, False, 850), text(['ואין', 'לכם', 'טלפון'], 128, 14, True, 850)
def overlay(fr, t):
    if t < HOOK_END:
        o = 1 - ease((t - HOOK_END + .14) / .14)
        for l, y, t0 in ((T1, 330, -.2), (T2, 480, 1.24)):
            if t >= t0: k = ease((t - t0) / .16); paste(fr, l, 505, y, .84 + .16 * k, min(1, k * 1.3) * o)
        return fr
    for tx, a, b, P, *off in LAB:          # off = [dx, dy]: the plate stands aside so two names never touch
        if not a <= t < b: continue
        P = np.array(P); x, y = np.interp(t, P[:, 0], P[:, 1]), np.interp(t, P[:, 0], P[:, 2]); k = ease((t - a) / .18); al = k * (1 - ease((t - b + .12) / .12))
        if off: dx, dy = off[0]; o = Image.new('RGBA', fr.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o); d.line((x + dx, y + dy, x, y), fill=YEL, width=6); d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=YEL); paste(fr, o, fr.width / 2, fr.height / 2, 1.0, al); paste(fr, tag(tx, pin=0), x + dx, y + dy, 1.0, al)
        else: l = tag(tx); paste(fr, l, x, y - l.height / 2 - 14 * (1 - k), 1.0, al)
    for a, b, w in caps:
        if a <= t < b: k = ease((t - a) / .09); paste(fr, text(w), 540, CAPY, .90 + .10 * k, min(1, .4 + .6 * k)); break
    return fr
fs = sorted(glob.glob(FR + '/f[0-9]*.png')); idx = {int(re.findall(r'f(\d+)', os.path.basename(f))[0]): f for f in fs}; NF = round(DUR * FPS); print('missing frames', [i for i in range(NF) if i not in idx][:20])
def glow(im, gk=1.0):
    """halo of the fires in the evening air: only bright warm light spreads"""
    a = np.asarray(im.resize((W // 4, H // 4), Image.BILINEAR), np.float32) / 255; m = np.clip((a[..., 0] - .80) / .2, 0, 1) * np.clip((a[..., 0] - a[..., 2] - .22) / .3, 0, 1); b = Image.fromarray((np.clip(a * m[..., None], 0, 1) * 255).astype(np.uint8)); h1, h2, h3 = [np.asarray(b.filter(ImageFilter.GaussianBlur(r)).resize((W, H), Image.BILINEAR), np.float32) for r in (3, 10, 34)]; x = np.asarray(im, np.float32); add = h1 * np.array([.18, .10, .03]) + h2 * np.array([.42, .20, .05]) + h3 * np.array([.55, .22, .05]); x = 255 - (255 - x) * (1 - np.clip(add * gk, 0, 235) / 255); l = x.mean(-1, keepdims=True); x = l + (x - l) * 1.06; return Image.fromarray(np.clip(x, 0, 255).astype(np.uint8))
def one(i):
    k = i if i in idx else max((q for q in idx if q <= i), default=min(idx)); im = Image.open(idx[k]).convert('RGB').resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 45, 2)); return overlay(glow(im, .30 if 70 <= i < 92 else 1.0).convert('RGBA')          # no fire in that shot: the sunset alone must not veil the city
                   , i / FPS).convert('RGB').tobytes()
from multiprocessing import get_context
if os.environ.get('PV'):
    q = list(range(0, NF, int(os.environ['PV']))); c = 10; q += [NF - 1] * (-len(q) % c)
    with get_context('fork').Pool(4) as p: t = [np.asarray(Image.frombytes('RGB', (W, H), x).resize((216, 384))) for x in p.imap(one, q)]
    Image.fromarray(np.concatenate([np.concatenate(t[k:k + c], 1) for k in range(0, len(q), c)])).save(OUTF + '.jpg'); sys.exit()
pw = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', TMP + '/mix.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{DUR:.3f}', OUTF], stdin=subprocess.PIPE)
with get_context('fork').Pool(4) as p:
    for b in p.imap(one, range(NF), chunksize=4): pw.stdin.write(b)
pw.stdin.close(); pw.wait(); print('done', OUTF)
