# finishing kit for a street film: synthesised real-world sounds (iron, chain, ram, traffic), captions, -14 LUFS / -1 dBTP master, 30 fps encode
import subprocess, os, re, json, math, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); W, H, FPS = 1080, 1920, 30
rng = np.random.default_rng(11)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [max(20, lo), min(hi, SR / 2 - 100)], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def noise(d): return rng.standard_normal(int(d * SR))
def tt(d): return np.arange(int(d * SR)) / SR
def norm(x): return x / (np.abs(x).max() + 1e-9)
def env(d, a, r): t = tt(d); return np.clip(t / a, 0, 1) * np.clip((d - t) / r, 0, 1)
def smooth(d, rate): n = max(4, int(d * rate) + 3); return np.interp(np.linspace(0, n - 1, int(d * SR)), np.arange(n), rng.random(n))          # slow random curve 0..1
def iron(d=1.1, f0=310, n=26, damp=9.0, bright=1.0, seed=1):
    """struck cast iron: inharmonic plate modes, high ones die first, a short crunch at contact and body weight below"""
    r = np.random.default_rng(seed); t = tt(d); x = 0
    for k in range(n): f = f0 * (1 + .92 * k ** 1.18 * .55) * r.uniform(.96, 1.04); x = x + r.uniform(.4, 1) * (k + 1) ** (-.75 / bright) * np.sin(2 * np.pi * f * t + r.uniform(0, 6)) * np.exp(-t * damp * (1 + .16 * k))
    c = bp(noise(d), 900, 6500) * np.exp(-t * 95) * 1.6; b = np.sin(2 * np.pi * (58 + 55 * np.exp(-t * 26)) * t) * np.exp(-t * 11) * 2.6; return norm(x * .55 + c + b) * np.clip(t / .0008, 0, 1)
def rattle(times, amps, f0=420, seed=5):
    """a disc settling: a run of iron taps getting faster and quieter"""
    out = np.zeros(int((times[-1] + .7) * SR))
    for i, (a, g) in enumerate(zip(times, amps)): k = iron(.5, f0 * (1 + .05 * (i % 3)), 18, 19, .9, seed + i); j = int(a * SR); out[j:j + len(k)] += k[:len(out) - j] * g
    return out
def chain(d, dens=26, seed=2, lo=1700, hi=5200):
    """links clicking on links"""
    r = np.random.default_rng(seed); out = np.zeros(int(d * SR) + SR // 4)
    for _ in range(int(d * dens)):
        a = r.uniform(0, d) if d > .2 else 0; t = tt(.09); k = sum(np.sin(2 * np.pi * r.uniform(lo, hi) * t) * np.exp(-t * r.uniform(45, 110)) for _ in range(4)); j = int(a * SR); out[j:j + len(k)] += k * r.uniform(.15, 1) ** 2
    return norm(bp(out, 700, 9000))
def grind(d, lo=180, hi=1500, rate=60):
    """iron edge rolling or scraping over rough asphalt"""
    x = bp(noise(d), lo, hi) * (.25 + smooth(d, rate) ** 2) + lp(noise(d), 120) * 2.2 * (.4 + .6 * smooth(d, 9)); return norm(x)
def carby(d=3.0):
    """a car going by: tyres and engine swell, a little doppler"""
    t = tt(d); e = np.exp(-((t - d * .5) / (d * .20)) ** 2); return norm((lp(noise(d), 480) * 1.6 + bp(noise(d), 500, 1800) * .35 * e) * e)
def ram(d):
    """hydraulic pump whine and valve hiss"""
    t = tt(d); f = 138 + 26 * t / d; w = sum(np.sin(2 * np.pi * np.cumsum(f * k) / SR) / k for k in (1, 2, 3, 5)); return norm(lp(w, 900) * .5 + bp(noise(d), 2500, 7000) * .22) * env(d, .08, .10)
def thud(d=.8, f=52): t = tt(d); return norm(np.sin(2 * np.pi * (f + 60 * np.exp(-t * 30)) * t) * np.exp(-t * 7) + lp(noise(d), 700) * np.exp(-t * 50) * .8)
def creak(d=.9, f=210, seed=3):
    """metal under load: stick-slip groan"""
    r = np.random.default_rng(seed); t = tt(d); rate = 34 + 30 * t / d; ph = np.cumsum(rate) / SR; p = np.exp(-(ph % 1) * 9); m = sum(np.sin(2 * np.pi * f * q * t * (1 + .03 * t)) * .6 / q for q in (1, 2.31, 3.7, 5.2)); return norm(m * p) * env(d, .15, .4)
def pulse(f=92, d=.55): t = tt(d); return norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 6) + .5 * np.sin(2 * np.pi * f * 2.01 * t) * np.exp(-t * 9) + .10 * np.sin(2 * np.pi * f * 7.1 * t) * np.exp(-t * 16)) * np.clip(t / .006, 0, 1)
def hum(d, f0, f1): t = tt(d); f = f0 + (f1 - f0) * (t / d) ** 1.4; ph = 2 * np.pi * np.cumsum(f) / SR; return norm(np.sin(ph) + .4 * np.sin(2.005 * ph) + .22 * np.sin(3.01 * ph) + .25 * bp(noise(d), 1800, 5200) * (t / d)) * env(d, d * .3, d * .3)
def swish(d=.4, lo=350, hi=1500): return norm(bp(noise(d), lo, hi) * np.sin(np.pi * np.clip(tt(d) / d, 0, 1)) ** 2)
def birds(d, n=9, seed=4):
    r = np.random.default_rng(seed); out = np.zeros(int(d * SR) + SR)
    for _ in range(n):
        a = r.uniform(0, d); f = r.uniform(3300, 4600)
        for q in range(r.integers(2, 5)): t = tt(.07); k = np.sin(2 * np.pi * (f * t + 260 * np.sin(2 * np.pi * 24 * t) / 24)) * np.sin(np.pi * t / .07) ** 2; j = int((a + q * r.uniform(.09, .13)) * SR); out[j:j + len(k)] += k[:max(0, len(out) - j)] * r.uniform(.3, 1)
    return out[:int(d * SR)]
def street(d): return norm(lp(noise(d), 210) * (.7 + .5 * smooth(d, .7)) * 3 + bp(noise(d), 1200, 4200) * .10 * (.3 + smooth(d, 1.2)))
def wet(x, d=.55, mix=.16, lo=250, hi=4200): t = tt(d); ir = bp(noise(d), lo, hi) * np.exp(-t * 9); ir /= np.sqrt((ir ** 2).sum()); return x + mix * fftconvolve(x, ir)[:len(x)]
def load(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32).astype(float)
def splice(x, cuts, fade=.03):
    """take the ranges [(from, to)] in seconds out of a track, each joint a short cross-fade"""
    n = int(fade * SR); keep = []; p = 0
    for a, b in cuts: keep.append((p, int(a * SR))); p = int(b * SR)
    keep.append((p, len(x))); y = x[keep[0][0]:keep[0][1]].copy(); u = np.linspace(0, 1, n)
    for a, b in keep[1:]: z = x[a:b].copy(); tail = x[a - n:a] * u; y[-n:] = y[-n:] * (1 - u) + tail; y = np.concatenate([y, z])
    return y
def master(voice, ev, dur, out, tmp='/tmp/post', target=-14.0, cuts=(), voice_ready=False):
    """voice array + [(time, array, gain)] -> wav at target loudness. cuts: ranges that leave the film. voice_ready: the voice already sits on the clock of the short film (narration.fit), so the cuts never touch it"""
    from scipy.io import wavfile
    os.makedirs(tmp, exist_ok=True); n = int(dur * SR); fx = np.zeros(n)
    for t, x, g in ev: a = int(t * SR); s = max(0, -a); a = max(0, a); x = x[s:s + n - a]; fx[a:a + len(x)] += x * g
    if voice_ready and cuts: fx = splice(fx, cuts); cuts = (); n = len(fx); dur = n / SR
    v = np.zeros(n); v[:min(n, len(voice))] = voice[:n]; v *= .11 / np.sqrt((v[np.abs(v) > .02] ** 2).mean()); e = np.sqrt(lp(v ** 2, 6).clip(0)); fx *= 1 - .38 * np.clip(e / .07, 0, 1)          # effects step back a little while she speaks
    x = v + wet(fx)
    if cuts: x, v, fx = (splice(q, cuts) for q in (x, v, fx)); n = len(x); dur = n / SR
    f = np.clip((dur - np.arange(n) / SR) / .12, 0, 1); wavfile.write(f'{tmp}/raw.wav', SR, (x * f).astype(np.float32)); wavfile.write(f'{tmp}/v.wav', SR, v.astype(np.float32)); wavfile.write(f'{tmp}/fx.wav', SR, fx.astype(np.float32))
    def loud(p): o = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'loudnorm=I=-14:TP=-1.5:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; return json.loads(o[o.rindex('{'):o.rindex('}') + 1])
    print('voice', loud(f'{tmp}/v.wav')['input_i'], 'fx', loud(f'{tmp}/fx.wav')['input_i']); g = target - float(loud(f'{tmp}/raw.wav')['input_i'])
    for _ in range(8):
        subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', f'{tmp}/raw.wav', '-af', f'volume={g:.2f}dB,aresample=192000,alimiter=limit=0.80:level=false,aresample=48000', out]); q = loud(out); d = target - float(q['input_i'])
        if abs(d) < .15: break
        g += d
    print('LUFS', q['input_i'], 'TP', q['input_tp']); return out
def shorten(cuts, nf, src, cap):
    """the same ranges out of the picture and the captions: -> frames, output frame -> source frame, captions, output time -> uncut time"""
    c = [(round(a * FPS), round(b * FPS)) for a, b in cuts]; ks = [k for k in range(nf) if not any(a <= k < b for a, b in c)]; back = lambda t: t - sum(min(b, t) - a for a, b in cuts if t > a)
    cap = [[back(a), back(min([b] + [x for x, _ in cuts if x > a])), w] for a, b, w in cap if not any(x - .02 <= a < y - .02 for x, y in cuts)]; full = lambda t: (ks[min(int(round(t * FPS)), len(ks) - 1)]) / FPS
    return len(ks), (lambda i: src(ks[i])), cap, full
# ---------------- captions ----------------
FHE = f'{ROOT}/popcorn/rubik-he.ttf'; YEL, WH = (255, 217, 61, 255), (255, 255, 255, 255); clean = lambda w: re.sub(r'[.,?!:]+$', '', w); _c = {}; LEAD = {'על', 'דרך', 'את', 'של', 'עד', 'לא', 'עשרות'}
def pages(words, start=0, nmax=3, cmax=13, solo=()):
    p, cur = [], []
    for a, b, w in words:
        if cur and (len(' '.join(clean(x[2]) for x in cur)) + 1 + len(clean(w)) > cmax or len(cur) == nmax or re.search(r'[.,?!:]$', cur[-1][2]) or a - cur[-1][1] > .3 or clean(w) in solo): p.append(cur); cur = []
        cur.append((a, b, w))
    p.append(cur)
    for i in range(len(p) - 1):
        if len(p[i]) > 1 and p[i][-1][2] in LEAD: p[i + 1].insert(0, p[i].pop())
    c = [[q[0][0], q[-1][1], [clean(x[2]) if not x[2].endswith('?') else x[2] for x in q]] for q in p if q[0][0] >= start]
    for i, q in enumerate(c): nx = c[i + 1][0] if i + 1 < len(c) else q[1] + .4; q[1] = min(nx, q[1] + .35)
    return c
def text(words, size=112, stroke=12, key=(), ltr=False):
    k = (tuple(words), size, stroke)
    if k in _c: return _c[k]
    if ltr: words = words[::-1]          # the layout below runs from right to left
    parts = []; RUN = re.compile(r'.+') if ltr else re.compile(r'[\u0590-\u05ff\'"]+|[0-9A-Za-z°]+|[^\u0590-\u05ff\'"0-9A-Za-z°]+')
    for w in words:
        c = clean(w) in key or w in key or (ltr and clean(w).lower() in key)
        for j, r_ in enumerate(RUN.findall(w)): parts.append((r_, c, 0 if not ltr and re.match(r'[\u0590-\u05ff\'"]', r_) else 1, j))          # digits, Latin and signs come from the Latin font; a word may mix both
    f0, f1 = ImageFont.truetype(FHE, size), ImageFont.truetype(FHE.replace('-he', '-la'), size); d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); fs = [f1 if m else f0 for _, _, m, _ in parts]; bb = [d.textbbox((0, 0), w, font=f) for (w, _, _, _), f in zip(parts, fs)]; ws = [b[2] - b[0] for b in bb]; sps = [int(size * (.07 if j else .27)) for _, _, _, j in parts]; top = min(b[1] for b in bb); bot = max(b[3] for b in bb); w_ = sum(ws) + sum(sps[1:]) + 90; h_ = bot - top + 90
    def layer(fill, sc):
        im = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); x = w_ - 45
        for i, ((w, c, m, _), b, ww, f) in enumerate(zip(parts, bb, ws, fs)): x -= ww + (sps[i] if i else 0); dd.text((x - b[0], 45 - top), w, font=f, fill=fill or (YEL if c else WH), stroke_width=stroke, stroke_fill=sc)
        return im
    im = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); im.alpha_composite(layer((0, 0, 0, 170), (0, 0, 0, 170)).filter(ImageFilter.GaussianBlur(9)), (0, 6)); im.alpha_composite(layer(None, (10, 10, 12, 255)))
    if im.width > 860: im = im.resize((860, int(im.height * 860 / im.width)), Image.LANCZOS)
    _c[k] = im; return im
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def paste(fr, l, cx, cy, sc=1.0, al=1.0):
    if sc != 1.0: l = l.resize((max(1, int(l.width * sc)), max(1, int(l.height * sc))), Image.LANCZOS)
    if al < 1: l = l.copy(); l.putalpha(l.getchannel('A').point(lambda p: int(p * al)))
    fr.alpha_composite(l, (int(cx - l.width / 2), int(cy - l.height / 2)))
def tag(t, size=74): f = ImageFont.truetype(FHE, size); bb = ImageDraw.Draw(Image.new('RGBA', (8, 8))).textbbox((0, 0), t, font=f); w_, h_ = bb[2] - bb[0] + 72, bb[3] - bb[1] + 48; im = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w_ - 1, h_ - 1), 26, fill=(12, 12, 12, 215), outline=YEL, width=5); d.text((36 - bb[0], 24 - bb[1]), t, font=f, fill=YEL); return im
_g = {}
def _one(i): im = Image.open(_g['near'](i)).convert('RGB').resize((W, H), Image.LANCZOS); im = im.filter(ImageFilter.UnsharpMask(1.8, 50, 2)); fr = im.convert('RGBA'); _g['ov'](fr, i / FPS); return fr.convert('RGB').tobytes()
def encode(frames, nf, overlay, wav, out, sheet=0, crf=18, src=lambda i: i):
    """frames dir -> mp4; sheet=N writes a contact sheet with one tile every N frames instead"""
    from multiprocessing import get_context
    idx = {int(re.findall(r'f(\d+)', os.path.basename(f))[0]): f for f in glob.glob(f'{frames}/f[0-9]*.*')}; ks = np.array(sorted(idx)); miss = [i for i in range(nf) if src(i) not in idx]; print('frames', nf, 'missing', len(miss), miss[:8]); _g.update(near=lambda i: idx[int(ks[np.abs(ks - src(i)).argmin()])], ov=overlay)
    with get_context('fork').Pool(3) as pool:
        if sheet:
            q = list(range(0, nf, sheet)); c = 8; q += [nf - 1] * (-len(q) % c); t = [np.asarray(Image.frombytes('RGB', (W, H), x).resize((216, 384))) for x in pool.imap(_one, q)]; Image.fromarray(np.concatenate([np.concatenate(t[k:k + c], 1) for k in range(0, len(q), c)])).save(out); return
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{nf / FPS:.3f}', out], stdin=subprocess.PIPE)
        for x in pool.imap(_one, range(nf), 4): p.stdin.write(x)
        p.stdin.close(); p.wait()
