# frames (fNNNN.png, 30 fps) -> finished video: narration, one-to-three-word captions, hook title, action sound design (no music), -14 LUFS / -1 dBTP
# python3 compose.py FRAMES OUT.mp4 [DUR]
import json, subprocess, os, sys, re, math, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); sys.path[:0] = [D, os.path.join(R, 'common')]
FR, OUTF = sys.argv[1], sys.argv[2]; W, H, FPS = 1080, 1920, 30; TMP = '/tmp/angc'; os.makedirs(TMP, exist_ok=True)
WD = json.load(open(f'{D}/words.json')); HEAD, INS, SPL = .10, 3.95, 28.55; T = lambda v: v + HEAD + (INS if v > SPL else 0); DUR = float(sys.argv[3]) if len(sys.argv) > 3 else T(51.6)
FHE = os.path.join(R, 'popcorn', 'rubik-he.ttf'); CAPY = 1430          # below the hanging male, still above the platform buttons
# ---------------- voice ----------------
FULL = DUR > T(29); FOL = os.path.join(R, 'common', 'follow3s_v4.mp3'); CIN = SPL + HEAD + .10; CTAP = CIN + 2.36
if FULL: fc = f'[0:a]asplit=2[x][y];[x]atrim=0:{SPL},asetpts=PTS-STARTPTS[a];[y]atrim={SPL},asetpts=PTS-STARTPTS[b];[1:a]aformat=channel_layouts=mono,aresample=44100,apad,atrim=0:{INS - .10}[f];anullsrc=r=44100:cl=mono,atrim=0:{HEAD}[h];anullsrc=r=44100:cl=mono,atrim=0:0.10[g];[h][a][g][f][b]concat=n=5:v=0:a=1,apad,atrim=0:{DUR}[v]'
else: fc = f'[0:a]adelay={int(HEAD * 1000)},apad,atrim=0:{DUR},afade=t=out:st={DUR - .06}:d=0.06[v]'
subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', f'{D}/voice_fast.wav', '-i', FOL, '-filter_complex', fc, '-map', '[v]', '-ar', '44100', '-ac', '1', f'{TMP}/voice.wav'])
# ---------------- sound: everything lives under water, so highs are damped and hits are soft and deep ----------------
N = lambda c, d: f'anoisesrc=c={c}:d={d}:a=0.5:r=44100'; SX = os.path.join(R, 'sfxlib'); ev = []
def add(t, src, vol, flt=''): ev.append((t, src, vol, flt))
def swish(t, d=.30, f=420, v=.10): add(t, N('pink', d) + f",bandpass=f={f}:w={f * .9},afade=t=in:d={d * .35},afade=t=out:st={d * .4}:d={d * .6}", v)
def bubble(t, f=520, v=.05): add(t, f"aevalsrc='0.5*sin(2*PI*({f}+{f * 2.2}*t)*t)*exp(-16*t)':d=0.22:s=44100", v)
def thump(t, f=48, v=.35, d=.5): add(t, f"aevalsrc='0.9*sin(2*PI*({f}+40*exp(-18*t))*t)*exp(-{4 / d}*t)':d={d * 1.6}:s=44100", v)
def heart(t, v=.20): thump(t, 46, v, .28); thump(t + .20, 40, v * .7, .24)
W1 = f'{SX}/cc0/oga/sfx100v2_loop_water_01.mp3'
add(0, N('brown', DUR) + f",lowpass=f=170,volume='0.75+0.25*sin(2*PI*0.11*t)':eval=frame", .16)                                # weight of the deep
add(0, W1, .10, f'aloop=-1:size=2e9,atrim=0:{DUR},lowpass=f=620,highpass=f=90')                                                  # water moving past the ears
add(.04, f'{SX}/whoosh-cinematic.mp3', .34, 'asetrate=44100*0.80,aresample=44100,lowpass=f=2600'); thump(.60, 42, .42, .9)                       # the whip back and the reveal
add(.75, N('brown', 1.7) + ",bandpass=f=130:w=110,volume='0.45+0.55*sin(2*PI*17*t)*sin(2*PI*17*t)':eval=frame,afade=t=in:d=0.35,afade=t=out:st=1.0:d=0.7", .42)   # she breathes: a low throaty rattle
add(1.0, "aevalsrc='0.10*sin(2*PI*1180*t)*(0.6+0.4*sin(2*PI*5*t))+0.07*sin(2*PI*1772*t)*(0.6+0.4*sin(2*PI*6.3*t))':d=1.3:s=44100,afade=t=in:d=0.4,afade=t=out:st=0.7:d=0.6", .07)  # shimmer of the lamp
add(2.18, f'{SX}/whoosh.mp3', .16, 'asetrate=44100*0.72,aresample=44100,lowpass=f=1500')                                                                      # dive to the belly
for t in (3.35, 4.15, 4.95): heart(t, .20)
add(3.5, N('pink', .5) + ",bandpass=f=900:w=700,volume='0.5+0.5*sin(2*PI*31*t)':eval=frame,afade=t=in:d=0.1,afade=t=out:st=0.2:d=0.3", .035)                   # wet skin
a3 = T(5.12)
add(a3 - .10, f'{SX}/whoosh-short.mp3', .07, 'lowpass=f=1300')
for k in range(9): swish(a3 + .02 + k * .37 * (1 if k < 3 else 1.12), .34, 380 if k % 2 else 460, .13 if k < 3 else .07)                                        # every tail stroke pushes water
for t, f in ((a3 + .5, 620), (a3 + .62, 800), (a3 + 1.7, 540), (a3 + 2.4, 700), (a3 + 2.5, 930)): bubble(t, f, .045)
a4 = T(8.45)
add(a4 - .08, f'{SX}/whoosh-short.mp3', .06, 'lowpass=f=1100'); add(a4 + .1, "aevalsrc='0.30*sin(2*PI*(92+14*sin(2*PI*0.23*t))*t)*(0.7+0.3*sin(2*PI*0.7*t))':d=3.4:s=44100,afade=t=in:d=0.9,afade=t=out:st=2.3:d=1.1,aecho=0.8:0.7:180|390:0.45|0.3", .10)   # something huge, far away
add(a4 + .55, f'{SX}/chime.mp3', .06, 'asetrate=44100*0.62,aresample=44100,lowpass=f=1900,aecho=0.8:0.8:260|520:0.5|0.35')                                         # the lamp appears
for k in range(5): swish(a4 + .25 + k * .62, .45, 340, .055)
ev = [e for e in ev if e[0] < DUR - .05]
inp = ['-i', f'{TMP}/voice.wav']; fc = ''; lab = '[0:a]'
for j, (t0, src, g, flt) in enumerate(ev):
    inp += ['-i', src] if os.path.exists(src) else ['-f', 'lavfi', '-i', src]; ms = max(0, int(t0 * 1000)); fc += f"[{j + 1}:a]aformat=channel_layouts=mono,aresample=44100,{flt + ',' if flt else ''}volume={g},adelay={ms}[e{j}];"; lab += f'[e{j}]'
fc += f'{lab}amix=inputs={len(ev) + 1}:duration=first:normalize=0,atrim=0:{DUR:.3f}[au]'; open(f'{TMP}/fc.txt', 'w').write(fc)
subprocess.check_call(['ffmpeg', '-y', '-v', 'error'] + inp + ['-filter_complex_script', f'{TMP}/fc.txt', '-map', '[au]', '-ar', '48000', f'{TMP}/raw.wav'])
def loud(f): o = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; return json.loads(o[o.rindex('{'):o.rindex('}') + 1])
g = -14 - float(loud(f'{TMP}/raw.wav')['input_i'])
for it in range(4):
    subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', f'{TMP}/raw.wav', '-af', f'volume={g:.2f}dB,alimiter=limit=0.84:level=false', '-ar', '48000', f'{TMP}/mix.wav']); q = loud(f'{TMP}/mix.wav'); print('LUFS', q['input_i'], 'TP', q['input_tp'])
    if abs(float(q['input_i']) + 14) < .15: break
    g += -14 - float(q['input_i'])
# ---------------- captions ----------------
YEL, WH = (255, 217, 61, 255), (255, 255, 255, 255); KEY = set('הגוש הבטן דג חכאי בחושך מוחלט אחת החיים נושך לעולם שישים להימס העור לעזוב הדם אוכלת אוכל העיניים ונעלמות המעיים זרע דופק תוקף דוחה להיכנס שמונה דביקים גרוע לובשים'.split())
clean = lambda w: re.sub(r'[.,?!:]+$', '', w)
pages, cur = [], []
for a, b, w in WD:
    if cur and (len(' '.join(clean(x[2]) for x in cur)) + 1 + len(clean(w)) > 13 or len(cur) == 3 or re.search(r'[.,?!]$', cur[-1][2]) or a - cur[-1][1] > .30): pages.append(cur); cur = []
    cur.append((a, b, w))
pages.append(cur); caps = [[T(p[0][0]), T(p[-1][1]), [clean(x[2]) for x in p]] for p in pages]
for i, c_ in enumerate(caps): nx = caps[i + 1][0] if i + 1 < len(caps) else c_[1] + .4; c_[1] = min(nx, c_[1] + .40)
_c = {}
def text(words, size=112, stroke=12, key=KEY):
    k = (tuple(words), size)
    if k in _c: return _c[k]
    f = ImageFont.truetype(FHE, size); d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); bb = [d.textbbox((0, 0), w, font=f) for w in words]; sp = int(size * .27); ws = [b[2] - b[0] for b in bb]; top = min(b[1] for b in bb); bot = max(b[3] for b in bb); w_ = sum(ws) + sp * (len(words) - 1) + 90; h_ = bot - top + 90
    def layer(fill, st, sc): 
        im = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); x = w_ - 45
        for w, b, ww in zip(words, bb, ws): x -= ww; dd.text((x - b[0], 45 - top), w, font=f, fill=fill or (YEL if w in key else WH), stroke_width=st, stroke_fill=sc); x -= sp
        return im
    sh = layer((0, 0, 0, 170), stroke, (0, 0, 0, 170)).filter(ImageFilter.GaussianBlur(9)); im = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); im.alpha_composite(sh, (0, 6) if h_ > 6 else (0, 0)); im.alpha_composite(layer(None, stroke, (10, 10, 12, 255))); _c[k] = im; return im
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def paste(fr, l, cx, cy, sc=1.0, al=1.0):
    if sc != 1.0: l = l.resize((max(1, int(l.width * sc)), max(1, int(l.height * sc))), Image.LANCZOS)
    if al < 1: l = l.copy(); l.putalpha(l.getchannel('A').point(lambda p: int(p * al)))
    fr.alpha_composite(l, (int(cx - l.width / 2), int(cy - l.height / 2)))
T1, T2 = text(['היא', 'לובשת'], 138, 14, set()), text(['את', 'החבר', 'שלה'], 138, 14, {'את', 'החבר', 'שלה'}); HOOK = 1.55
if FULL: import follow_card11 as FC
def overlay(fr, t):
    if t < HOOK:
        o = 1 - ease((t - HOOK + .16) / .16)
        for l, y, t0 in ((T1, 290, .10), (T2, 435, .48)):
            if t >= t0: k = ease((t - t0) / .16); paste(fr, l, 540, y, .82 + .18 * k, min(1, k * 1.3) * o)
        return fr
    if FULL: FC.draw(fr, t, CIN, CTAP)
    if FULL and FC.visible(t, CIN, CTAP): return fr
    for a, b, w in caps:
        if a <= t < b: k = ease((t - a) / .09); paste(fr, text(w), 540, CAPY, .90 + .10 * k, min(1, .4 + .6 * k)); break
    return fr
fs = sorted(glob.glob(f'{FR}/f[0-9]*.png')); idx = {int(re.findall(r'f(\d+)', os.path.basename(f))[0]): f for f in fs}; NF = round(DUR * FPS); miss = [i for i in range(NF) if i not in idx]; print('missing frames', len(miss), miss[:10])
pw = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', f'{TMP}/mix.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{DUR:.3f}', OUTF], stdin=subprocess.PIPE)
last = None
for i in range(NF):
    k = i if i in idx else max((q for q in idx if q <= i), default=min(idx))
    im = Image.open(idx[k]).convert('RGB').resize((W, H), Image.LANCZOS)
    if im.size and os.environ.get('SHARP', '1') == '1': im = im.filter(ImageFilter.UnsharpMask(2.2, 55, 2))
    a = np.asarray(im.resize((W // 4, H // 4), Image.BILINEAR), np.float32) / 255; lum = a.max(2); teal = np.clip((np.minimum(a[..., 1], a[..., 2]) - .62) / .3, 0, 1) * (a[..., 1] >= a[..., 0] - .02)          # soft halo in the water around the glowing lamp
    if teal.max() > .1: b = Image.fromarray((np.clip(a * teal[..., None], 0, 1) * 255).astype(np.uint8)); h1, h2 = [np.asarray(b.filter(ImageFilter.GaussianBlur(r)).resize((W, H), Image.BILINEAR), np.float32) for r in (5, 18)]; x = np.asarray(im, np.float32); im = Image.fromarray(np.clip(255 - (255 - x) * (1 - np.clip(h1 * np.array([.35, .60, .55]) + h2 * np.array([.5, 1.3, 1.2]), 0, 255) / 255), 0, 255).astype(np.uint8))
    pw.stdin.write(overlay(im.convert('RGBA'), i / FPS).convert('RGB').tobytes())
pw.stdin.close(); pw.wait(); print('done', OUTF)
