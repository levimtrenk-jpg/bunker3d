# desalination, 10 s sample (lines 1-3).  python3 compose.py FRAMES OUT.mp4      frames fNNNN at 15 fps (every second number of 30)
import os, sys, json, glob, re, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); sys.path[:0] = [D]
AU = os.environ.get('AUDIO_DIR', D + '/audio'); FR, OUT = sys.argv[1], sys.argv[2]; W, H, FPS = 1080, 1920, 30; SPEED = 1.08; CUT = 13.08; END = 12.1; SR = 48000; TMP = '/tmp/desal_c'; os.makedirs(TMP, exist_ok=True)
from dtimes import S as SHOTS
def ff(args, x=None): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', *args, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], input=x, capture_output=True, check=True).stdout, np.float32).copy()
# ---- sound: one narration take at one speed, effects only on what is seen
def sound():
    N = int(END * SR); mix = np.zeros(N)
    v = ff(['-i', AU + '/narration-he-full.mp3', '-af', f'atrim=0:{CUT},atempo={SPEED}']); n = int(.02 * SR); v[-n:] *= np.linspace(1, 0, n); mix[:len(v)] += v[:N]
    def fx(name, at, peak, dur=None, fin=.02, fout=.12, skip=0.0):
        x = ff(['-ss', str(skip), '-i', f'{AU}/sfx/{name}.mp3', '-af', 'highpass=f=90']); x = x[:int((dur or 99) * SR)]; x *= 10 ** (peak / 20) / (np.abs(x).max() + 1e-9)
        a, b = int(fin * SR), int(fout * SR); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b); i = int(at * SR); k = min(len(x), N - i); mix[i:i + k] += x[:k]
    fx('pool', 0.0, -23, END, .15, .3)          # the yard: lapping water
    fx('gulp', 3.55, -13, None, .01, .08)          # the sip
    fx('pour', 7.38, -17, 4.60, .05, .35)          # into the sand, out into the bowl
    raw = TMP + '/raw.wav'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-i', '-', raw], input=mix.astype(np.float32).tobytes(), check=True)
    q = subprocess.run(['ffmpeg', '-hide_banner', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; m = json.loads(q[q.rindex('{'):q.rindex('}') + 1])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', f"loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}", '-ar', str(SR), '-ac', '2', TMP + '/mix.wav'], check=True)
# ---- captions: 1-3 words, at the voice's own word times
B = ImageFont.Layout.BASIC; FHE = R + '/popcorn/rubik-he.ttf'; YEL, WH = (255, 217, 61, 255), (255, 255, 255, 255)
PAGES = ['אתם צמאים', 'ויש רק', 'בריכה של', 'מי ים', 'אם תשתו', 'אותם', 'המלח', 'יוציא מהגוף', 'יותר מים', 'ממה ששתיתם', 'ואז מסננים', 'אותם בחול', 'אבל המלח', 'נמס במים', 'ועובר']
KEY = {'צמאים', 'מי', 'ים', 'המלח', 'מהגוף', 'בחול', 'נמס', 'ועובר'}
words = json.load(open(D + '/words.json')); caps = []; i = 0
for p in PAGES:
    w = p.split(); got = words[i:i + len(w)]; assert [re.sub(r'[^א-ת]', '', g[0]) for g in got] == w, (p, got); caps.append([got[0][1] / SPEED, got[-1][2] / SPEED, w]); i += len(w)
for k, c in enumerate(caps): n = caps[k + 1][0] if k + 1 < len(caps) else END; c[1] = min(n, c[1] + .40)
_c = {}
def text(ws, size=104, stroke=12):
    k = (tuple(ws), size)
    if k in _c: return _c[k]
    f = ImageFont.truetype(FHE, size, layout_engine=B); sp = int(size * .28); wd = [sum(f.getlength(ch) for ch in w) for w in ws]; w_, h_ = int(sum(wd) + sp * (len(ws) - 1)) + 100, int(size * 1.7); bb = f.getbbox('אבגדהול')
    def layer(st, col=None):
        im = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for ps in ((st, 0) if col is None else (st,)):
            x = w_ - 50
            for w, ww in zip(ws, wd):
                for ch in w: x -= f.getlength(ch); d.text((x, 30 - bb[1] + size * .1), ch, font=f, fill=col or (YEL if w in KEY else WH), stroke_width=ps, stroke_fill=col or (10, 10, 12, 255))
                x -= sp
        return im
    sh = layer(stroke, (0, 0, 0, 170)).filter(ImageFilter.GaussianBlur(9)); im = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); im.alpha_composite(sh, (0, 6)); im.alpha_composite(layer(stroke)); _c[k] = im; return im
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def _word(w): return next(g[1] / SPEED for g in json.load(open(D + '/words.json')) if re.sub(r'[^א-ת]', '', g[0]) == w)
def gauge(fr, t):
    # water in the body: up a little when he drinks, then well below where it started (it leaves through the kidneys, not as sweat)
    a, b = SHOTS[1][1] + .35, SHOTS[1][2]
    if not a <= t < b: return
    k = ease((t - a) / .25); drop = max(0, min(1, (t - _word('יוציא')) / (_word('ששתיתם') + .45 - _word('יוציא')))); drop = drop * drop * (3 - 2 * drop)
    base = .62; lvl = base + .14 * ease((t - a - .15) / .45) - .46 * drop
    S = 2; im = Image.new('RGBA', (300 * S, 640 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x0, x1, y0, y1 = 75 * S, 225 * S, 120 * S, 600 * S
    d.rounded_rectangle((x0, y0, x1, y1), 60 * S, fill=(12, 16, 24, 170))
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((x0 + 14 * S, y0 + 14 * S, x1 - 14 * S, y1 - 14 * S), 48 * S, fill=255)
    top = y1 - 14 * S - (y1 - y0 - 28 * S) * lvl; col = (70, 170, 255, 255) if lvl >= base - .005 else (255, 90, 70, 255)
    w = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(w).rectangle((x0, top, x1, y1), fill=col); im.paste(w, (0, 0), Image.composite(w, Image.new('RGBA', im.size), m))
    d = ImageDraw.Draw(im); d.rounded_rectangle((x0, y0, x1, y1), 60 * S, outline=(255, 255, 255, 255), width=8 * S)
    yb = y1 - 14 * S - (y1 - y0 - 28 * S) * base
    for x in range(x0 - 20 * S, x1 + 20 * S, 34 * S): d.line((x, yb, x + 20 * S, yb), fill=(255, 217, 61, 255), width=8 * S)
    im = im.resize((300, 640), Image.LANCZOS); l = text(['מים', 'בגוף'], 58, 9); l = l.resize((min(l.width, 300), int(l.height * min(l.width, 300) / l.width)), Image.LANCZOS); im.alpha_composite(l, ((300 - l.width) // 2, 10))
    if k < 1: im.putalpha(im.getchannel('A').point(lambda v: int(v * k)))
    im = im.resize((216, 461), Image.LANCZOS); fr.alpha_composite(im, (800, 330))
def overlay(fr, t):
    gauge(fr, t)
    for a, b, w in caps:
        if a - .03 <= t < b:
            k = ease((t - a + .03) / .09); l = text(w); s = .9 + .1 * k
            if s < 1: l = l.resize((int(l.width * s), int(l.height * s)), Image.LANCZOS)
            y = 1420 if t >= SHOTS[2][1] else 1210          # the filter shot: under the bowl, never over the salt
            fr.alpha_composite(l, (540 - l.width // 2, y - l.height // 2)); break
    return fr
# ---- picture
idx = {int(re.findall(r'f(\d+)', os.path.basename(f))[0]): f for f in glob.glob(f'{FR}/f[0-9]*.*')}; NF = round(END * FPS); STARTS = [round(s[1] * FPS) for s in SHOTS[:3]]
def shot(i): return max(k for k, s in enumerate(STARTS) if i >= s)
def load(i): return Image.open(idx[i]).convert('RGB').resize((W, H), Image.LANCZOS)
def frame(i):
    if i in idx: return load(i)
    near = [q for q in (i - 1, i + 1) if q in idx and shot(q) == shot(i)]
    if len(near) == 2: return Image.blend(load(near[0]), load(near[1]), .5)
    if near: return load(near[0])
    raise SystemExit(f'missing frame {i}')
if __name__ == '__main__':
    miss = [i for i in range(0, NF, 2) if i not in idx and not any(q in idx and shot(q) == shot(i) for q in (i - 1, i + 1))]
    if miss: raise SystemExit(f'missing frames: {miss[:12]} ({len(miss)})')
    sound()
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', TMP + '/mix.wav', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', OUT], stdin=subprocess.PIPE)
    for i in range(NF):
        im = frame(i).filter(ImageFilter.UnsharpMask(1.6, 45, 2)); enc.stdin.write(overlay(im.convert('RGBA'), i / FPS).convert('RGB').tobytes())
    enc.stdin.close(); assert enc.wait() == 0; print('ok', OUT, NF)
