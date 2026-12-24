# frames (fNNNN.png, 30 fps) -> finished video: narration, one-to-three-word captions, hook title, action sound design (no music), -14 LUFS / -1 dBTP
# python3 compose.py FRAMES OUT.mp4 [DUR]      env EN=1 English version, TRIAL=1 the other opening (the eye that disappears), AUDIO=1 sound only
import json, subprocess, os, sys, re, math, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); sys.path[:0] = [D, os.path.join(R, 'common')]
FR, OUTF = sys.argv[1], sys.argv[2]; W, H, FPS = 1080, 1920, 30; TMP = f'/tmp/angc_{int(bool(os.environ.get("EN")))}{int(bool(os.environ.get("TRIAL")))}'; os.makedirs(TMP, exist_ok=True)
WD = json.load(open(f'{D}/words.json')); HEAD, INS, SPL = .10, 2.30, 28.55; EN, TRIAL = bool(os.environ.get('EN')), bool(os.environ.get('TRIAL')); OFF = 3.5 if TRIAL else 0.0          # the trial opens on the eye (shot s12) for OFF seconds, then the film runs from its first frame
T = lambda v: v + HEAD + (INS if v > SPL else 0) + OFF; DUR = float(sys.argv[3]) if len(sys.argv) > 3 else T(51.6)
import lines
FHE = os.path.join(R, 'popcorn', 'rubik-la.ttf' if EN else 'rubik-he.ttf'); CAPY = 1430          # below the hanging male, still above the platform buttons
# ---------------- voice ----------------
FULL = DUR > T(29); FOL = os.path.join(R, 'common', 'follow3s_v12.mp3'); CIN = T(SPL) + .06; CTAP = CIN + 1.75
clips, WA, LS = lines.plan(D, EN, TRIAL, T, DUR, FOL, SPL)          # (file, from, to, at, speed), words in film time, start of every line
if EN: CTAP = LS['tap']
lines.build(clips, DUR, f'{TMP}/voice.wav')
# ---------------- sound: everything lives under water, so highs are damped and hits are soft and deep ----------------
N = lambda c, d: f'anoisesrc=c={c}:d={d}:a=0.5:r=44100'; SX = os.path.join(R, 'sfxlib'); ev = []
def add(t, src, vol, flt='', o=0): ev.append((t, src, vol * (1.5 if len(ev) < 2 else .50), flt))          # the first two are the constant ambience; hits stay well under the voice
def swish(t, d=.30, f=420, v=.10): add(t, N('pink', d) + f",bandpass=f={f}:w={f * .9},afade=t=in:d={d * .35},afade=t=out:st={d * .4}:d={d * .6}", v)
def bubble(t, f=520, v=.05): add(t, f"aevalsrc='0.5*sin(2*PI*({f}+{f * 2.2}*t)*t)*exp(-16*t)':d=0.22:s=44100", v)
def thump(t, f=48, v=.35, d=.5): add(t, f"aevalsrc='0.9*sin(2*PI*({f}+40*exp(-18*t))*t)*exp(-{4 / d}*t)':d={d * 1.6}:s=44100", v)
def heart(t, v=.20): thump(t, 46, v, .28); thump(t + .20, 40, v * .7, .24)
W1 = f'{SX}/cc0/oga/sfx100v2_loop_water_01.mp3'
add(0, N('brown', DUR) + f",lowpass=f=170,volume='0.75+0.25*sin(2*PI*0.11*t)':eval=frame", .16)                                # weight of the deep
add(0, W1, .10, f'aloop=-1:size=2e9,atrim=0:{DUR},lowpass=f=620,highpass=f=90')                                                  # water moving past the ears
add(OFF + .04, f'{SX}/whoosh-cinematic.mp3', .34, 'asetrate=44100*0.80,aresample=44100,lowpass=f=2600'); thump(OFF + .60, 42, .42, .9)                       # the whip back and the reveal
add(OFF + .75, N('brown', 1.7) + ",bandpass=f=130:w=110,volume='0.45+0.55*sin(2*PI*17*t)*sin(2*PI*17*t)':eval=frame,afade=t=in:d=0.35,afade=t=out:st=1.0:d=0.7", .42)   # she breathes: a low throaty rattle
add(OFF + 1.0, "aevalsrc='0.10*sin(2*PI*1180*t)*(0.6+0.4*sin(2*PI*5*t))+0.07*sin(2*PI*1772*t)*(0.6+0.4*sin(2*PI*6.3*t))':d=1.3:s=44100,afade=t=in:d=0.4,afade=t=out:st=0.7:d=0.6", .07)  # shimmer of the lamp
add(OFF + 2.18, f'{SX}/whoosh.mp3', .16, 'asetrate=44100*0.72,aresample=44100,lowpass=f=1500')                                                                      # dive to the belly
for t in (3.35, 4.15, 4.95): heart(OFF + t, .20)
add(OFF + 3.5, N('pink', .5) + ",bandpass=f=900:w=700,volume='0.5+0.5*sin(2*PI*31*t)':eval=frame,afade=t=in:d=0.1,afade=t=out:st=0.2:d=0.3", .035)                   # wet skin
if TRIAL:          # the eye goes milky and the skin closes on it
    add(.05, N('brown', 3.2) + ",bandpass=f=360:w=260,volume='0.35+0.65*abs(sin(2*PI*2.7*t))':eval=frame,afade=t=in:d=0.3,afade=t=out:st=2.6:d=0.6", .14); add(.9, "aevalsrc='0.22*sin(2*PI*(420-90*t)*t)':d=1.6:s=44100,afade=t=in:d=0.3,afade=t=out:st=0.9:d=0.7", .10); [heart(x, .30) for x in (.15, .95, 1.75, 2.55)]
a3 = T(5.12)
add(a3 - .10, f'{SX}/whoosh-short.mp3', .07, 'lowpass=f=1300')
for k in range(9): swish(a3 + .02 + k * .37 * (1 if k < 3 else 1.12), .34, 380 if k % 2 else 460, .13 if k < 3 else .07)                                        # every tail stroke pushes water
for t, f in ((a3 + .5, 620), (a3 + .62, 800), (a3 + 1.7, 540), (a3 + 2.4, 700), (a3 + 2.5, 930)): bubble(t, f, .045)
a4 = T(8.45)
add(a4 - .08, f'{SX}/whoosh-short.mp3', .06, 'lowpass=f=1100'); add(a4 + .1, "aevalsrc='0.30*sin(2*PI*(92+14*sin(2*PI*0.23*t))*t)*(0.7+0.3*sin(2*PI*0.7*t))':d=3.4:s=44100,afade=t=in:d=0.9,afade=t=out:st=2.3:d=1.1,aecho=0.8:0.7:180|390:0.45|0.3", .10)   # something huge, far away
add(a4 + .55, f'{SX}/chime.mp3', .06, 'asetrate=44100*0.62,aresample=44100,lowpass=f=1900,aecho=0.8:0.8:260|520:0.5|0.35')                                         # the lamp appears
for k in range(5): swish(a4 + .25 + k * .62, .45, 340, .055)
if FULL:
    TEAR = lambda t, v=.10: add(t, N('pink', .35) + ",bandpass=f=1100:w=900,volume='if(lt(mod(t\\,0.05)\\,0.012)\\,1\\,0.25)':eval=frame,afade=t=out:st=0.1:d=0.25", v)
    GOO = lambda t, d=1.6, v=.09: add(t, N('brown', d) + f",bandpass=f=360:w=260,volume='0.35+0.65*abs(sin(2*PI*2.7*t))':eval=frame,afade=t=in:d=0.3,afade=t=out:st={d - .5}:d=0.5", v)
    a = T(11.90); [swish(a + .05 + k * .16, .2, 620, .11) for k in range(6)]; add(a + .5, f'{SX}/whoosh.mp3', .22, 'asetrate=44100*0.85,aresample=44100,lowpass=f=1700')                       # he shoots toward her
    a = T(13.2); thump(a + .02, 60, .40, .4); TEAR(a + .05, .16); TEAR(a + .75, .06); TEAR(a + 1.3, .05)                                                                                     # the bite
    a = T(15.38); add(a - .05, f'{SX}/whoosh-cinematic.mp3', .14, 'asetrate=44100*0.7,aresample=44100,lowpass=f=900'); thump(a + .55, 36, .30, 1.0)                                             # her size
    a = T(17.45); add(a + .1, N('brown', 1.2) + ",bandpass=f=120:w=90,volume='0.45+0.55*sin(2*PI*13*t)*sin(2*PI*13*t)':eval=frame,afade=t=in:d=0.3,afade=t=out:st=0.7:d=0.5", .34)
    a = T(19.0); add(a + .1, f'{SX}/whoosh.mp3', .12, 'asetrate=44100*0.72,aresample=44100,lowpass=f=1300'); GOO(a + .9, 3.6, .12); [bubble(a + t, f, .035) for t, f in ((1.5, 300), (2.2, 260), (3.1, 340), (3.8, 280))]     # melting
    a = T(19.0); [(TEAR(a + x, .11), [swish(a + x + .05 + k * .21, .22, 520, .13) for k in range(4)]) for x in (2.95, 4.05)]; thump(a + 4.75, 52, .30, .5)          # he pulls twice, the skin holds, he gives up
    a = T(24.15); [heart(a + .15 + k * .62, .34) for k in range(4)]; GOO(a + .2, 2.0, .06); add(a, "aevalsrc='0.2*sin(2*PI*(110+60*t)*t)':d=1.6:s=44100,afade=t=in:d=0.5,afade=t=out:st=1.0:d=0.6", .06)              # her blood reaches him
    a = T(26.55); [swish(a + k * .16, .16, 900, .045) for k in range(5)]; thump(a + .92, 70, .50, .35); TEAR(a + .93, .16); [heart(a + 1.15 + k * .5, .30) for k in range(2)]                                        # snap, and the pulse
    a = T(28.6); GOO(a + 1.6, 3.0, .08); add(a + 2.5, "aevalsrc='0.22*sin(2*PI*(420-90*t)*t)':d=1.6:s=44100,afade=t=in:d=0.3,afade=t=out:st=0.9:d=0.7", .05)                                             # the eye goes out
    a = T(33.3); GOO(a + .8, 1.4, .10); bubble(a + 1.75, 240, .07); [heart(a + .1 + k * .588, .20 if k < 4 else .36) for k in range(7)]                                                             # gut withers, the heart goes on
    a = T(37.28); [add(a + .25 + k * .085, "aevalsrc='0.4*sin(2*PI*(700+500*t)*t)*exp(-45*t)':d=0.09:s=44100", .05 + .03 * (k % 3)) for k in range(26)]; add(a + .1, N('pink', 2.8) + ",bandpass=f=1500:w=1200,volume='0.4+0.6*abs(sin(2*PI*9*t))':eval=frame,afade=t=in:d=0.6,afade=t=out:st=2.3:d=0.5", .06)      # the swarm
    a = T(40.45); [heart(a + .3 + k * .8, .16) for k in range(3)]
    a = T(42.70); add(a, "aevalsrc='0.22*sin(2*PI*118*t)+0.14*sin(2*PI*236*t)+0.08*sin(2*PI*354*t+2*sin(2*PI*7*t))':d=2.6:s=44100,lowpass=f=900,afade=t=in:d=0.5,afade=t=out:st=1.8:d=0.8", .16); [add(a + .2 + k * .19, f'{SX}/pop.mp3', .045, 'asetrate=44100*0.75,aresample=44100,lowpass=f=1500') for k in range(8)]   # electric thrusters; eight soft pops
    a = T(45.32); add(a + .2, N('brown', 1.3) + ",bandpass=f=130:w=100,volume='0.45+0.55*sin(2*PI*16*t)*sin(2*PI*16*t)':eval=frame,afade=t=in:d=0.3,afade=t=out:st=0.8:d=0.5", .38); [add(a + t, f'{SX}/whoosh-short.mp3', .10, 'asetrate=44100*0.8,aresample=44100,lowpass=f=1300') for t in (1.35, 2.95)]; TEAR(a + 2.1, .05)
    a = T(49.65); add(a + .1, f'{SX}/whoosh-cinematic.mp3', .16, 'asetrate=44100*0.75,aresample=44100,lowpass=f=1500'); heart(a + 1.1, .24)
    ev += [(t_, p_, v_ * .12, '') for t_, p_, v_ in __import__('follow_card12').sfx(CIN, CTAP)]
    for x in (13.2, 15.38, 17.45, 19.0, 24.15, 26.55, 28.6, 33.3, 37.28, 40.45, 42.7): add(T(x) - .08, f'{SX}/whoosh-short.mp3', .04, 'lowpass=f=1100')
ev = [e for e in ev if e[0] < DUR - .05]
inp = ['-i', f'{TMP}/voice.wav']; fc = ''; lab = '[0:a]'
for j, (t0, src, g, flt) in enumerate(ev):
    inp += ['-i', src] if os.path.exists(src) else ['-f', 'lavfi', '-i', src]; ms = max(0, int(t0 * 1000)); fc += f"[{j + 1}:a]aformat=channel_layouts=mono,aresample=44100,{flt + ',' if flt else ''}volume={g},adelay={ms}[e{j}];"; lab += f'[e{j}]'
fc += f'{lab}amix=inputs={len(ev) + 1}:duration=first:normalize=0,atrim=0:{DUR:.3f}[au]'; open(f'{TMP}/fc.txt', 'w').write(fc)
subprocess.check_call(['ffmpeg', '-y', '-v', 'error'] + inp + ['-filter_complex_script', f'{TMP}/fc.txt', '-map', '[au]', '-ar', '48000', f'{TMP}/raw.wav'])
def loud(f): o = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; return json.loads(o[o.rindex('{'):o.rindex('}') + 1])
g = -14 - float(loud(f'{TMP}/raw.wav')['input_i'])
for it in range(8):
    subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', f'{TMP}/raw.wav', '-af', f'volume={g:.2f}dB,alimiter=limit=0.78:level=false', '-ar', '48000', f'{TMP}/mix.wav']); q = loud(f'{TMP}/mix.wav'); print('LUFS', q['input_i'], 'TP', q['input_tp'])
    if abs(float(q['input_i']) + 14) < .15: break
    g += -14 - float(q['input_i'])
if os.environ.get('AUDIO'): sys.exit()
# ---------------- captions ----------------
YEL, WH = (255, 217, 61, 255), (255, 255, 255, 255); KEY = set('הגוש הבטן דג חכאי בחושך מוחלט אחת החיים נושך לעולם שישים להימס העור לעזוב הדם אוכלת אוכל העיניים ונעלמות המעיים זרע דופק תוקף דוחה להיכנס שמונה דביקים גרוע לובשים'.split()) | set("lump belly whole completely dark one female finds bites never sixty hardly dissolves skin leave blood eats fed eyes shrink disappear gut sperm bank pulse attack transplant lets eight clingy worse wearing girlfriend".split())
clean = lambda w: re.sub(r'[.,?!:]+$', '', w)
HOOK_END = LS['hook']; pages, cur = [], []
for a, b, w in WA:
    if cur and (len(' '.join(clean(x[2]) for x in cur)) + 1 + len(clean(w)) > (15 if EN else 13) or len(cur) == 3 or re.search(r'[.,?!]$', cur[-1][2]) or a - cur[-1][1] > .30): pages.append(cur); cur = []
    cur.append((a, b, w))
pages.append(cur); caps = [[p[0][0], p[-1][1], [clean(x[2]) for x in p]] for p in pages]
caps = [c_ for c_ in caps if c_[0] >= HOOK_END]          # the opening line is the title itself
for i, c_ in enumerate(caps): nx = caps[i + 1][0] if i + 1 < len(caps) else c_[1] + .4; c_[1] = min(nx, c_[1] + .40)
_c = {}
def text(words, size=112, stroke=12, key=KEY):
    k = (tuple(words), size)
    if k in _c: return _c[k]
    f = ImageFont.truetype(FHE, size); d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); bb = [d.textbbox((0, 0), w, font=f) for w in words]; sp = int(size * .27); ws = [b[2] - b[0] for b in bb]; top = min(b[1] for b in bb); bot = max(b[3] for b in bb); w_ = sum(ws) + sp * (len(words) - 1) + 90; h_ = bot - top + 90
    def layer(fill, st, sc): 
        im = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); x = w_ - 45
        for w, b, ww in list(zip(words, bb, ws))[::-1 if EN else 1]: x -= ww; dd.text((x - b[0], 45 - top), w, font=f, fill=fill or (YEL if w in key else WH), stroke_width=st, stroke_fill=sc); x -= sp
        return im
    sh = layer((0, 0, 0, 170), stroke, (0, 0, 0, 170)).filter(ImageFilter.GaussianBlur(9)); im = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); im.alpha_composite(sh, (0, 6) if h_ > 6 else (0, 0)); im.alpha_composite(layer(None, stroke, (10, 10, 12, 255))); _c[k] = im; return im
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def paste(fr, l, cx, cy, sc=1.0, al=1.0):
    if sc != 1.0: l = l.resize((max(1, int(l.width * sc)), max(1, int(l.height * sc))), Image.LANCZOS)
    if al < 1: l = l.copy(); l.putalpha(l.getchannel('A').point(lambda p: int(p * al)))
    fr.alpha_composite(l, (int(cx - l.width / 2), int(cy - l.height / 2)))
def tag(t, size=74):
    f = ImageFont.truetype(FHE, size); bb = ImageDraw.Draw(Image.new('RGBA', (8, 8))).textbbox((0, 0), t, font=f); w_, h_ = bb[2] - bb[0] + 72, bb[3] - bb[1] + 48; im = Image.new('RGBA', (w_, h_), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w_ - 1, h_ - 1), 26, fill=(12, 12, 12, 215), outline=YEL, width=5); d.text((36 - bb[0], 24 - bb[1]), t, font=f, fill=YEL); return im
LABELS = [(tag('Your body' if EN else 'הגוף שלכם'), T(37.36), T(40.40)), (tag('Her body' if EN else 'הגוף שלה'), T(40.62), T(42.62))]
TT = {(0, 0): (['היא', 'לובשת'], ['את', 'החבר', 'שלה']), (0, 1): (['העין', 'הזאת'], ['עומדת', 'להיעלם']), (1, 0): (['This', 'fish', 'is', 'wearing'], ['her', 'boyfriend']), (1, 1): (['This', 'eye', 'is', 'about', 'to'], ['disappear'])}[(int(EN), int(TRIAL))]
SZ = 92 if EN else 118 if TRIAL else 138; T1, T2 = text(TT[0], SZ, 14, set()), text(TT[1], SZ, 14, set(TT[1])); HOOK = LS['title']; A1, A2 = LS['t1'], LS['t2']
if FULL:
    import follow_card12 as FC
    if EN: FC.english()
def overlay(fr, t):
    if t < HOOK:
        o = 1 - ease((t - HOOK + .16) / .16)
        for l, y, t0 in ((T1, 290, A1), (T2, 435, A2)):
            if t >= t0: k = ease((t - t0) / .16); paste(fr, l, 540, y, .82 + .18 * k, min(1, k * 1.3) * o)
        if not TRIAL: return fr
    for l, a, b in LABELS:
        if a <= t < b: k = ease((t - a) / .18); paste(fr, l, 540, 380 - 24 * (1 - k), .85 + .15 * k, k * (1 - ease((t - b + .12) / .12)))
    if FULL: FC.draw(fr, t, CIN, CTAP)
    if FULL and FC.visible(t, CIN, CTAP): return fr
    for a, b, w in caps:
        if a <= t < b: k = ease((t - a) / .09); paste(fr, text(w), 540, CAPY, .90 + .10 * k, min(1, .4 + .6 * k)); break
    return fr
fs = sorted(glob.glob(f'{FR}/f[0-9]*.*')); idx = {int(re.findall(r'f(\d+)', os.path.basename(f))[0]): f for f in fs}; NF = round(DUR * FPS); miss = [i for i in range(round((DUR - OFF) * FPS)) if i not in idx]; print('missing frames', len(miss), miss[:10])
NO = round(OFF * FPS); E0 = round(28.6 * FPS + (HEAD + INS) * FPS) + 1          # first frame of the eye shot
def one(i):
    i0, i = i, (E0 + 10 + int(i * 1.12) if i < NO else i - NO)          # the trial runs the eye shot a little faster, so it closes on its word

    k = i if i in idx else max((q for q in idx if q <= i), default=min(idx))
    im = Image.open(idx[k]).convert('RGB').resize((W, H), Image.LANCZOS)
    x = np.asarray(im, np.float32) / 255; r_, g_, b_ = x[..., 0], x[..., 1], x[..., 2]          # wet rim light must read as wet skin, not as frost: tame bright bluish-white patches
    k_ = np.clip((b_ - g_) / .05, 0, 1) * np.clip((r_ - .22) / .25, 0, 1) * np.clip((b_ - .38) / .25, 0, 1); im = Image.fromarray((np.clip(x * (1 - k_[..., None] * np.array([.58, .50, .42])), 0, 1) * 255).astype(np.uint8))
    if im.size and os.environ.get('SHARP', '1') == '1': im = im.filter(ImageFilter.UnsharpMask(2.2, 55, 2))
    a = np.asarray(im.resize((W // 4, H // 4), Image.BILINEAR), np.float32) / 255; lum = a.max(2); teal = np.clip((np.minimum(a[..., 1], a[..., 2]) - .62) / .3, 0, 1) * (a[..., 1] >= a[..., 0] - .02)          # soft halo in the water around the glowing lamp
    if teal.max() > .1: b = Image.fromarray((np.clip(a * teal[..., None], 0, 1) * 255).astype(np.uint8)); h1, h2 = [np.asarray(b.filter(ImageFilter.GaussianBlur(r)).resize((W, H), Image.BILINEAR), np.float32) for r in (5, 18)]; x = np.asarray(im, np.float32); im = Image.fromarray(np.clip(255 - (255 - x) * (1 - np.clip(h1 * np.array([.35, .60, .55]) + h2 * np.array([.5, 1.3, 1.2]), 0, 255) / 255), 0, 255).astype(np.uint8))
    return (overlay(im.convert('RGBA'), i0 / FPS).convert('RGB').tobytes())
step = int(os.environ.get('PV', 0)); from multiprocessing import get_context
if step:          # PV=30: a contact sheet of the finished picture (one tile a second) instead of the video
    q = list(range(0, NF, step)); q += [NF - 1] * (-len(q) % 11)
    with get_context('fork').Pool(3) as pool: t = [np.asarray(Image.frombytes('RGB', (W, H), x).resize((180, 320))) for x in pool.imap(one, q)]
    Image.fromarray(np.concatenate([np.concatenate(t[k:k + 11], 1) for k in range(0, len(q), 11)])).save(OUTF + '.jpg'); sys.exit()
pw = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', f'{TMP}/mix.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-maxrate', '14M', '-bufsize', '28M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{DUR:.3f}', OUTF], stdin=subprocess.PIPE)
with get_context('fork').Pool(4) as pool:
    for b in pool.imap(one, range(NF), chunksize=6): pw.stdin.write(b)
pw.stdin.close(); pw.wait(); print('done', OUTF)
