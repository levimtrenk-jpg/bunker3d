# frames -> film.  python3 compose.py FRAMES OUT.mp4 tt|yt [WIDTH]   motion blur from optical flow, grade, hits, numbers, captions, sound
import sys, os, re, json, glob, subprocess, math, numpy as np, cv2
from multiprocessing import Pool
from PIL import Image, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); sys.path[:0] = [D, R + '/common']; import gfx, gfx2, sound
FR, OUTF = sys.argv[1], sys.argv[2]; VAR = sys.argv[3] if len(sys.argv) > 3 else 'tt'; OW = int(sys.argv[4]) if len(sys.argv) > 4 else 1080; W, H = 1080, 1920
SH = [tuple(q) for q in json.load(open(D + '/shots.json'))]; S = {q[0]: (q[1], q[2]) for q in SH}; END = SH[-1][2]; NF = round(END * 30); WW = json.load(open(D + '/words.json'))
idx = {int(re.findall(r'f(\d+)', os.path.basename(f))[0]): f for f in glob.glob(f'{FR}/f[0-9]*.*')}; EDGE = sorted(round(q[1] * 30) for q in SH); shot_of = lambda i: sum(i >= e for e in EDGE)
KEY = set('נדלקים טילים מאיראן 1,600 ב-12 11,000 שלושה רובה הבזק ענק וההדף ברזל שלא נבנתה חץ 3 100 לחלל ומתנגש בברזל מחיר 7 מיליון אחת רקטות ושברים 100,000 אור איתן לייזר ב-2014 לצה"ל שורפת שקלים חינם בממ"ד'.split()); clean = lambda w: re.sub(r'[.,?!:]+$', '', w); caps = []; cur = []
for a, b, w in WW:
    if cur and (len(' '.join(clean(x[2]) for x in cur)) + 1 + len(clean(w)) > 13 or len(cur) == 3 or re.search(r'[.,?!]$', cur[-1][2])): caps.append(cur); cur = []
    cur.append((a, b, w))
caps.append(cur); CP = [[c[0][0], c[-1][1], [clean(x[2]) for x in c]] for c in caps]
for i, c in enumerate(CP): c[1] = min(CP[i + 1][0] if i + 1 < len(CP) else END, c[1] + .35)
def cap(ws):
    k = ('cap', tuple(ws))
    if k in gfx._c: return gfx._c[k]
    L = [gfx.label(w, 108, gfx.YEL if w in KEY else gfx.WH, 12) for w in ws]; p = 60; sp = 30; w_ = sum(l.width - 2 * p for l in L) + sp * (len(L) - 1) + 2 * p; im = Image.new('RGBA', (w_, L[0].height), (0, 0, 0, 0)); x = w_ - p
    for l in L: x -= l.width - 2 * p; im.alpha_composite(l, (max(0, x - p), 0)) if x >= p else im.alpha_composite(l, (0, 0)); x -= sp
    gfx._c[k] = im; return im
HITS = [(S['a1'][0] + .95, .6), (S['a2'][0] + .45, .5), (S['a2'][0] + 1.05, .6), (S['d1'][0] + .42, 1.6), (S['d2'][0] + .38, 1.1), (S['e2'][0] + .55, .4), (S['f1'][0] + .22, .9), (S['f3'][0] + .92, 1.5), (S['g1'][0] + 1.72, .5), (S['h2'][0] + .95, 1.3), (S['i1'][0] + 1.72, .6), (S['i3'][0] + 1.28, .8), (S['j2'][0] + .72, 1.1)] + [(S['h1'][0] + .15 + .4 * i, .45) for i in range(5)]
SX, SY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); r2 = ((SX / W - .5) * 1.0) ** 2 + ((SY / H - .5) * .95) ** 2; VIG = (1 - .62 * np.clip(r2 * 1.9, 0, 1) ** 1.3)[..., None].astype(np.float32); SXn, SYn = SX - W / 2, SY - H / 2
def RM(i, a, b, *k, **q): return cv2.remap(i, a.astype(np.float32), b.astype(np.float32), *k, **q)
def load(i): return cv2.imread(idx[min(max(i, 0), NF - 1)])
def frame(i):
    t = i / 30; a = load(i); h, w = a.shape[:2]; s = shot_of(i); j = i + 1 if i + 1 < NF and shot_of(i + 1) == s else i - 1; g = lambda q: cv2.resize(cv2.cvtColor(q, cv2.COLOR_BGR2GRAY), (216, 384)); fl = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST).calc(g(a), g(load(j)), None) * (1 if j > i else -1); fl = cv2.resize(cv2.GaussianBlur(fl, (0, 0), 3), (W, H)) * (W / 216); m = np.linalg.norm(fl, axis=-1, keepdims=True); fl *= np.minimum(1, 150 / (m + 1e-3)) * .55
    im = cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC if w < W else cv2.INTER_AREA); im = cv2.addWeighted(im, 1.35, cv2.GaussianBlur(im, (0, 0), 2.2), -.35, 0); acc = np.zeros((H, W, 3), np.float32); hit = max((k * math.exp(-7.5 * (t - q)) for q, k in HITS if t >= q), default=0.); cut = min((abs(t - q[1]) for q in SH[1:]), default=9); z = .05 * hit + (.055 * (1 - cut / .10) if cut < .10 else 0); z = float(z); n = 7 if float(m.mean()) > 4 or z > .004 else 4
    for q in np.linspace(-.5, .5, n): k = 1 - z * (q + .5); acc += RM(im, W / 2 + SXn * k + fl[..., 0] * q, H / 2 + SYn * k + fl[..., 1] * q, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    x = (acc / n).astype(np.float32)
    if hit > .06: c = .010 * hit; x[..., 2] = RM(np.ascontiguousarray(x[..., 2]), W / 2 + SXn * (1 - c), H / 2 + SYn * (1 - c), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); x[..., 0] = RM(np.ascontiguousarray(x[..., 0]), W / 2 + SXn * (1 + c), H / 2 + SYn * (1 + c), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    x = x / 255; l = x.max(-1, keepdims=True); hi = cv2.resize(x * np.clip((l - .62) / .38, 0, 1), (W // 6, H // 6), interpolation=cv2.INTER_AREA); st = cv2.GaussianBlur(hi, (0, 0), sigmaX=46, sigmaY=1.1) * np.array([1.25, .95, .7], np.float32); gl = cv2.GaussianBlur(hi, (0, 0), 14); x = 1 - (1 - x) * (1 - np.clip(cv2.resize((gl * .55 + st * .85).astype(np.float32), (W, H)), 0, 1)); y = x.mean(-1, keepdims=True); x = y + (x - y) * 1.16; x = np.clip(x, 0, 1); x = x * .62 + .38 * x * x * (3 - 2 * x); x = x + (1 - y) ** 3 * np.array([.020, .006, -.004], np.float32); x = x * VIG; x = x + .10 * hit * (t - max(q for q, _ in HITS if q <= t) < .07) if hit > .5 else x
    f = Image.fromarray((np.clip(x[..., ::-1], 0, 1) * 255).astype(np.uint8)).convert('RGBA'); gfx2.draw(f, t, S)
    for a_, b_, ws in CP:
        if a_ <= t < b_: k = gfx.ease((t - a_) / .09); L = cap(ws); gfx.put(f, L, 540, 1330, (.88 + .12 * k) * min(1, 980 / L.width), min(1, .4 + .6 * k)); break
    f = f.convert('RGB'); return (f if OW == W else f.resize((OW, OW * 16 // 9), Image.LANCZOS)).tobytes()
if __name__ == '__main__':
    miss = [i for i in range(NF) if i not in idx]; print('frames', len(idx), 'missing', len(miss), miss[:8]); assert not miss; SR = sound.SR
    v = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', D + '/voice_fast.wav', '-af', 'highpass=f=75,equalizer=f=160:t=q:w=1:g=2.5,equalizer=f=3400:t=q:w=1.2:g=2.5,acompressor=threshold=-20dB:ratio=3:attack=6:release=90:makeup=3', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(float); n = int(END * SR); v = np.pad(v, (0, max(0, n - len(v))))[:n]; v /= np.abs(v).max(); m = sound.build(END, SH); e = np.sqrt(np.convolve(v * v, np.ones(4800) / 4800, 'same')); e = np.clip(e / .12, 0, 1); k = np.ones(7200) / 7200; duck = 1 - .58 * np.convolve(e, k, 'same'); mx = np.stack([v, v]) * .92 + m * duck * .46; mx = np.tanh(mx * 1.05); tmp = OUTF + '.wav'; import wave; w_ = wave.open(tmp, 'wb'); w_.setnchannels(2); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes((np.clip(mx.T, -1, 1) * 32000).astype(np.int16).tobytes()); w_.close()
    pw = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OW * 16 // 9}', '-r', '30', '-i', '-', '-i', tmp, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9', '-ar', '48000', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUTF], stdin=subprocess.PIPE)
    with Pool(2, initializer=cv2.setNumThreads, initargs=(1,)) as P: [pw.stdin.write(b) for b in P.imap(frame, range(NF), chunksize=6)]
    pw.stdin.close(); assert pw.wait() == 0; os.remove(tmp); print('done', OUTF)
