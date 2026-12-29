# desalination, 10 s sample (lines 1-3).  python3 compose.py FRAMES OUT.mp4      frames fNNNN at 15 fps (every second number of 30)
import os, sys, json, glob, re, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); sys.path[:0] = [D]
AU = os.environ.get('AUDIO_DIR', '/mnt/project-files/desalination/audio'); FR, OUT = sys.argv[1], sys.argv[2]; W, H, FPS = 1080, 1920, 30; SPEED = 1.08; CUT = 12.54; END = 11.9; SR = 48000; TMP = '/tmp/desal_c'; os.makedirs(TMP, exist_ok=True)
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
    fx('drips', 4.75, -18, 2.45, .05, .3)          # the water pouring back out of him
    fx('pour', 7.31, -17, 4.55, .05, .35)          # into the sand, out into the bowl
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
def overlay(fr, t):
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
