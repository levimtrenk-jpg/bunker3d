# the whole film: frames of plan_full.py -> finished video.  python3 fcompose.py FRAMES OUT.mp4
# env EN=1 English voice, captions, labels and card; TRIAL=1 other 3.5 s opening (Instagram trial); NPROF=65 end line; ONE=t1,t2 stills on the final clock; AUDIO=1 sound only
import sys, os, json, math, subprocess, re, glob, difflib, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); sys.path[:0] = [D, f"{R}/common"]; import plan_full as plan; from plan_full import T, SPL, INS; import follow_card12 as FC
FR, OUT = sys.argv[1], sys.argv[2]; W, H, FPS = 1080, 1920, 30; EN, TRIAL = bool(os.environ.get("EN")), bool(os.environ.get("TRIAL")); NPROF = os.environ.get("NPROF", ""); SR = 48000
SH = {s[0]: s for s in plan.SHOTS}; ST = {k: (s[1], s[2]) for k, s in SH.items()}; TX = [s for s in plan.EXTRA if s[0].startswith("trial")]; OFF = sum(plan.nf(s) for s in TX) / FPS if TRIAL else 0.0; DUR = plan.END + OFF
TMP = f"/tmp/dfull_{int(EN)}{int(TRIAL)}"; os.makedirs(TMP, exist_ok=True); FHE = f"{R}/popcorn/rubik-{'la' if EN else 'he'}.ttf"; YEL = (255, 217, 61, 255); WH = (255, 255, 255, 255)
# ------------------------------------------------ voice: clips (file, from, to, at on the film clock, tempo) and words on the film clock
WD = json.load(open(f"{D}/words2.json")); HE = [(T(w["s"]), T(w["e"]), w["w"]) for w in WD]
def at(word, k=0): return [a for a, b, w in HE if re.sub(r"[.,?!:]", "", w) == word][k]
CIN = SPL + 0.05; CTAP = CIN + FC.TAP; clips = []; WA = []
if not EN:
    clips = [(f"{D}/vo.wav", 0, SPL, 0.0, 1.0), (FC.VOICE, 0, 3, CIN, 1.0), (f"{D}/vo.wav", SPL, 47.95, T(SPL + .001), 1.0)]; WA = list(HE)
else:          # known English text laid over the recogniser's word times; every line sits in its Hebrew slot
    LN_ = [(0.0, "Right now, a fungus is living on your head."), (2.46, "And those flakes falling on your shirt? It started that."), (5.37, "It doesn't mean you're dirty. It lives on almost every adult's head."), (8.75, "So what's it doing up there? Eating."), (10.80, "Next to every hair there's a tiny gland that makes oil, and that's its food."), (15.19, "But after every meal, it leaves acid behind."), (17.66, "For half of us, nothing happens. For the other half, the skin gets stressed."),
           ("F", "We explain something new every day. Follow!"), (22.50, "The skin tries to get rid of it, by renewing itself, fast."), (25.35, "Normally, that takes a month. Now? A week."), (28.80, "So the dead cells don't have time to let go, and they stick together in clumps."), (32.12, "And that's a flake: a clump of thousands of dead cells."), (35.25, "So does washing it every day help, or hurt?"), (37.92, "For oily hair, it actually helps."), (39.95, "Shampoo washes the oil away, and leaves the fungus less to eat."), (43.62, "But getting rid of it for good? You can't."), (45.96, "Because your head is its home."), (47.95, "")]
    nz = lambda w: re.sub(r"[^a-z0-9]", "", w.lower()); W_ = [(float(a), float(b), w) for ln in open(f"{D}/en/stt_A.txt") if ln.startswith("    ") for w, a, b in re.findall(r"(\S+?)@([\d.]+)-([\d.]+)", ln)]
    tk = [(i, w) for i, (_, x) in enumerate(LN_) for w in x.split()]; m = {}
    for a, b, n in difflib.SequenceMatcher(None, [nz(w) for _, w in tk], [nz(w[2]) for w in W_], autojunk=False).get_matching_blocks():
        for q in range(n): m[a + q] = W_[b + q]
    miss = [tk[i][1] for i in range(len(tk)) if i not in m]; print("matched", len(m), "of", len(tk), miss); assert not miss
    raw = f"{D}/en/takeA.mp3"; e = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", "silencedetect=-38dB:0.12", "-f", "null", "-"], capture_output=True, text=True).stderr; SIL = [(float(b) - float(d), float(b)) for b, d in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", e)]
    lines = [[(m[i][0], m[i][1], tk[i][1]) for i in range(len(tk)) if tk[i][0] == j] for j in range(len(LN_) - 1)]
    for j, L in enumerate(lines):
        a0 = next((q for p, q in SIL if p - .1 <= L[0][0] - .02 <= q + .12), L[0][0]) - .03; b0 = next((p for p, q in SIL if p > L[-1][0] + .1), L[-1][1]) + .05; a0 = max(0, a0)
        fz = j == 0 or LN_[j][0] == "F"; gaps = [(p + (.05 if fz else .09), q - (.05 if fz else .09)) for p, q in SIL if p > a0 + .15 and q < b0 - .15 and q - p > (.15 if fz else .26)]; segs = []; p_ = a0
        for p, q in gaps: segs.append((p_, p)); p_ = q
        segs.append((p_, b0)); tot = sum(q - p for p, q in segs); t0 = CIN if LN_[j][0] == "F" else T(LN_[j][0]); slot = 1.95 if LN_[j][0] == "F" else (SPL + .1 if LN_[j + 1][0] == "F" else T(LN_[j + 1][0])) - t0 - .03; sp = max(1.03, tot / slot); print(f"line {j:2} {t0:6.2f} len {tot:.2f} slot {slot:.2f} x{sp:.2f}"); u = t0
        def mp(v, segs=segs, t0=t0, sp=sp): r = 0; [r := r + max(0, min(v, q) - p) for p, q in segs]; return t0 + r / sp
        for p, q in segs: clips.append((raw, p, q, u, sp)); u += (q - p) / sp
        L[:] = [(mp(a), mp(b), w) for a, b, w in L]
        if LN_[j][0] == "F": CTAP = L[-1][0] + .06
        else: WA += L
    FC.english(); aten = lambda word, k=0: [a for a, b, w in WA if nz(w) == word][k]
HOOKT = []          # words of the other opening, on the clock before the film (negative)
if TRIAL and not EN: HOOKT = [(a - .147 + .05 - OFF, b - .147 + .05 - OFF, w) for a, b, w in ((.147, .56, "קשקשים"), (.64, .72, "זה"), (.80, .88, "לא"), (.96, 1.60, "לכלוך."), (1.76, 1.84, "זה"), (1.92, 2.16, "העור"), (2.28, 2.56, "שלכם"), (2.72, 3.28, "בלחץ."))]; clips.append((f"{D}/hook2_v1.mp3", .12, 3.36, .023 - OFF, 1.0)); WA = HOOKT + WA
LT = dict(fungus=at("פטרייה"), started=max(at("התחילה") - .03, ST["fabric"][0] + .50), oil=at("עושה"), gland=at("בלוטה"), acid=at("חומצה") - .05, calm=at("לא", 1), stress=at("העור") + .05, month=at("חודש"), week=at("שבוע"), flake=at("הקשקש"), cells=at("אלפי"), wash=at("שוטף"), eat=at("אוכלת"))
heads = [at("כל", 0) - .18, at("כל", 0) + .06, at("ראש"), at("של") + .02, at("מבוגר") + .04]
if EN: LT.update(fungus=aten("fungus"), started=max(aten("started") - .03, ST["fabric"][0] + .5), oil=aten("doing"), gland=aten("gland"), acid=aten("acid") - .05, calm=aten("nothing"), stress=aten("skin"), month=aten("month"), week=aten("week"), flake=aten("flake"), cells=aten("thousands"), eat=aten("eating")); h = aten("almost"); heads = [h - .1, h + .12, aten("every", 1), aten("every", 1) + .2, aten("adults")]
from scipy.signal import butter, sosfilt, fftconvolve
rng = np.random.default_rng(3)
def load(f, a=0, d=None, sp=1.0):
    c = ["ffmpeg", "-v", "error", "-ss", str(a)] + (["-t", str(d)] if d else []) + ["-i", f"{R}/sfxlib/{f}", "-af", f"asetrate=44100*{sp},aresample={SR}" if sp != 1 else "anull", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]; return np.frombuffer(subprocess.check_output(c), np.float32).copy()
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def noise(d): return rng.normal(0, 0.3, int(d * SR))
def envl(d, a, r): n = int(d * SR); t = np.arange(n) / SR; return np.minimum(1, t / a) * np.minimum(1, np.maximum(0, (d - t) / r))
def norm(x): return x / (np.abs(x).max() + 1e-9)
def grains(d, n, lo, hi, dec): x = np.zeros(int(d * SR) + SR // 10); [np.add.at(x, np.arange(k, k + len(g)), g) for k in rng.integers(0, int(d * SR), n) for g in [bp(noise(0.03), lo, hi) * np.exp(-np.arange(int(0.03 * SR)) / SR * dec) * rng.uniform(.2, 1)]]; return x
def stroke(d, lo, hi, seed=0): x = bp(noise(d), lo, hi) + 0.5 * bp(noise(d), lo * 2.2, min(hi * 1.6, 16000)); t = np.linspace(0, 1, len(x)); return x * np.sin(np.pi * t) ** 1.5 * (0.75 + 0.25 * np.sin(2 * np.pi * 34 * t * d + seed))
def pop(f0=420, f1=980, d=0.09): t = np.arange(int(d * SR)) / SR; f = f0 + (f1 - f0) * (t / d) ** 0.7; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 34) * np.minimum(1, t / 0.002)
def squish(d=0.22, seed=0): x = bp(noise(d), 240, 1700); t = np.arange(len(x)) / SR; return x * (0.35 + 0.65 * np.abs(np.sin(2 * np.pi * (16 + 5 * seed % 9) * t + seed))) * envl(d, 0.02, 0.14) + 0.35 * np.sin(2 * np.pi * np.cumsum(180 + 240 * np.abs(np.sin(9 * t + seed))) / SR) * envl(d, 0.02, 0.16)
def gulp(): d = 0.17; t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(170 + 330 * np.sin(np.pi * t / d) ** 2) / SR) * envl(d, 0.015, 0.09) + 0.25 * bp(noise(d), 300, 1500) * envl(d, 0.02, 0.1)
ev = []; add = lambda x, t, g: ev.append((x, t + OFF, g))                          # t on the film clock; g: linear peak level
room = bp(noise(DUR + 1), 60, 420); add(norm(room), -OFF, 0.010); V = lambda x, t, g: add(norm(x), t, g)
def crackle(d, n, seed=0): return grains(d, n, 1800, 7000, 320)
def creak(d, f0, f1): t = np.arange(int(d * SR)) / SR; f = np.linspace(f0, f1, len(t)) * (1 + .05 * np.sin(2 * np.pi * 9 * t)); x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.abs(np.sin(np.pi * np.cumsum(f) / SR)) ** 8; return bp(x, 300, 3800) * envl(d, .05, .12)
def sizzle(d): return bp(noise(d), 3200, 11000) * envl(d, .05, .35) * (.55 + .45 * np.abs(bp(noise(d), 3, 26)) / .05).clip(0, 1.6)
def bubbles(d, n, lo=500, hi=2400): x = np.zeros(int(d * SR) + SR // 4); [np.add.at(x, np.arange(k, k + len(p)), p * rng.uniform(.15, 1)) for k in rng.integers(0, int(d * SR), n) for f in [rng.uniform(lo, hi)] for p in [pop(f, f * 1.7, .05)]]; return x
S = lambda sh, u: ST[sh][0] + u
ENDT = HE[-1][1] + .04
for k in range(6): add(norm(stroke(0.13, 1500, 7000, k)), 0.02 + 0.135 * k, 0.16 if k % 2 else 0.11)                 # nails scratching hair
add(norm(grains(0.8, 90, 3000, 9000, 160)), 0.05, 0.035)
wh = norm(bp(noise(0.95), 160, 2600) * envl(0.95, 0.55, 0.32)); add(wh, ST["hook"][0] - 0.52, 0.17); add(norm(load("whoosh-short.mp3")), ST["hook"][0] - 0.16, 0.12)       # dive between the hairs
low = np.sin(2 * np.pi * np.cumsum(np.linspace(95, 46, int(.7 * SR))) / SR) * envl(.7, .02, .5); add(low, ST["hook"][0], 0.17)
for k in range(9): add(norm(squish(0.20, k)), ST["hook"][0] + 0.12 + 0.13 * k, 0.045 + 0.05 * (k % 3 == 0))                                                     # the colony is alive: small wet moves
a, b = ST["shirt"]; add(norm(grains(b - a, 60, 4000, 11000, 260)), a, 0.03)                                          # flakes ticking on the cloth
sc = (SH['shirt'][4] - SH['shirt'][3]) / (b - a); tt = lambda src: a + (src - SH['shirt'][3]) / sc
add(norm(stroke(0.34, 260, 2400)), tt(0.42), 0.05)                                                                  # sleeve moves
for t0 in (1.12, 1.68): add(norm(stroke(0.26, 700, 5200, 2)), tt(t0), 0.20); add(norm(bp(noise(.05), 120, 500) * envl(.05, .004, .04)), tt(t0) + 0.01, 0.10); add(norm(grains(0.35, 40, 3500, 9000, 200)), tt(t0) + 0.10, 0.05)
a, b = ST["fabric"]; add(norm(bp(noise(0.42), 500, 2600) * envl(0.42, 0.30, 0.1)), a, 0.05); land = a + 0.42 / 1.01; add(norm(load("cc0/oga/paper_02.mp3", 0, 0.35)), land - 0.02, 0.10); add(norm(bp(noise(.09), 90, 420) * envl(.09, .003, .08)), land, 0.14); add(norm(pop(380, 760)), LT["started"], 0.12)
a, b = ST["lift"]; hum = np.sin(2 * np.pi * 58 * np.arange(int((b - a) * SR)) / SR) * 0.5 + np.sin(2 * np.pi * 116.5 * np.arange(int((b - a) * SR)) / SR) * 0.25 + 0.5 * bp(noise(b - a), 90, 340); add(norm(hum * envl(b - a, 0.15, 0.2)), a, 0.040)
t = np.arange(int(1.3 * SR)) / SR; ding = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * q) * g for f, q, g in ((1318, 3.4, 1), (2637, 5, .35), (3951, 7, .15), (1046, 3.0, .5))); add(ding, a + 0.02, 0.055)
for k in range(6): add(norm(stroke(0.11, 1500, 6500, k)), a + 0.05 + 0.15 * k, 0.07)
a, b = ST["eat"]
for k in range(16): V(squish(0.18, k + 3), a + 0.05 + 0.13 * k + rng.uniform(-.03, .03), 0.045)
for k in range(9): V(gulp(), LT["eat"] - 0.05 + 0.115 * k + rng.uniform(-.02, .02), 0.075 + 0.04 * (k % 3 == 0))
water = load("cc0/oga/sfx100v2_loop_water_01.mp3", 0, 8)
a, b = ST["gland"]; V(bp(noise(.7), 120, 1500) * envl(.7, .4, .28), a - .06, .09); V(np.sin(2 * np.pi * np.cumsum(np.linspace(150, 62, int(1.1 * SR))) / SR) * envl(1.1, .1, .8), a, .10)          # down under the skin
for k in range(8): V(squish(.34, k), a + .35 + .30 * k, .055 + .025 * (k % 2)); V(pop(210, 420, .12), a + .50 + .30 * k, .035)                              # lobes squeeze
a, b = ST["glandc"]
for k in range(9): V(gulp(), a + .05 + .19 * k, .05); V(squish(.2, k + 2), a + .1 + .2 * k, .035)
for k in range(4): V(squish(.16, k + 9), b - .55 + .13 * k, .05)
a, b = ST["acid"]
for k in range(12): V(pop(620 + 60 * (k % 4), 300, .07), a + .12 + .13 * k, .06)
V(sizzle(b - a - .5), a + .45, .085); V(sizzle(.9), LT["acid"], .10)
a, b = ST["split"]; V(bp(noise(b - a), 260, 1500) * envl(b - a, .3, .3), a, .035); [V(squish(.2, k + 5), a + .15 + .28 * k, .035) for k in range(6)]; V(crackle(b - a, 22), a, .035)
a, b = ST["splitr"]; V(bp(noise(.42), 180, 2400) * envl(.42, .26, .14), a - .14, .07); hb = np.sin(2 * np.pi * np.cumsum(np.linspace(72, 44, int(.22 * SR))) / SR) * envl(.22, .005, .18)
for k in range(4): V(hb, LT["stress"] + .04 + .62 * k, .22 if LT["stress"] + .62 * k < SPL else .10); V(hb, LT["stress"] + .22 + .62 * k, .14 if LT["stress"] + .62 * k < SPL else .06)
V(sizzle(2.4), a + .1, .055); V(crackle(1.6, 46), LT["stress"] - .1, .11); V(creak(.5, 60, 95), LT["stress"] + .1, .05); V(crackle(INS, 24), SPL + .1, .03)
for t_, p_, v_ in FC.sfx(CIN, CTAP): add(norm(load(os.path.relpath(p_, f"{R}/sfxlib"))), t_, v_ * .26)
a, b = ST["layersr"]; V(bp(noise(b - a), 140, 900) * envl(b - a, .5, .3) * np.linspace(.6, 1.3, int((b - a) * SR)), a, .05)
for k in range(int((b - a) / .16)): V(pop(260 + 16 * k, 420 + 26 * k, .07), a + .05 + .16 * k, .055)                                                         # rows push up, faster and higher
a, b = ST["layers"]
for k in range(3): V(load("cc0/oga/paper_01.mp3", 0, .4), a + .4 + .95 * k, .075)
for k in range(int((b - LT["week"]) / .11)): V(pop(300 + 20 * k, 520 + 28 * k, .06), LT["week"] + .11 * k, .085)
V(pop(420, 260, .12), LT["month"], .09)
a, b = ST["clump"]
for k in range(13): V(stroke(.12, 900, 6000, k), a + .15 + .19 * k + rng.uniform(-.03, .03), .085 + .045 * (k % 3 == 0)); V(squish(.12, k + 4), a + .22 + .19 * k, .05)          # dry plates rub, tug, and stick
V(crackle(b - a, 60), a, .075)
a, b = ST["flake"]; V(bp(noise(.09), 90, 420) * envl(.09, .003, .08), a + .03, .16); V(load("cc0/oga/paper_02.mp3", 0, .35), a + .02, .10); V(grains(b - a - .4, 90, 3800, 10500, 240), a + .15, .085)
a, b = ST["wash"][0], ST["washc"][1]; L_ = b - a; wl = np.tile(water, 3)[:int(L_ * SR)]; V(bp(wl, 200, 7000) * envl(L_, .12, .15), a, .075); V(bp(noise(L_), 2500, 9000) * envl(L_, .15, .15), a, .022)
for k in range(int(L_ / .27)): V(squish(.24, k) + .6 * stroke(.24, 900, 5200, k)[:len(squish(.24, k))], a + .05 + .27 * k, .085 + .03 * (k % 2))                                           # hands knead the foam
a, b = ST["rinse"]; L_ = b - a; V(bp(noise(.5), 200, 3500) * envl(.5, .22, .25), a - .16, .10); V(bp(wl[:int(L_ * SR)], 120, 5000) * envl(L_, .06, .2), a, .16); V(bubbles(L_, 70), a, .09)
a, b = ST["less"]; V(bubbles(1.0, 9, 900, 2600), a, .03); V(gulp(), a + .75, .07)
for k in range(12): V(pop(700 - 34 * k, 330 - 14 * k, .08), a + .40 + .10 * k, .075 - .003 * k)                                                               # one after the other they go out
a, b = ST["home"]
for k in range(16): V(pop(240 + 24 * k, 460 + 40 * k, .08), a + .18 + .115 * k, .055)                                                                          # and come back
for k in range(8): V(squish(.2, k), a + .5 + .22 * k, .04)
V(bp(noise(1.2), 160, 2600) * envl(1.2, .8, .35), b - 1.05, .15); add(norm(load("whoosh-short.mp3")), b - .16, .10)
a, b = ST["headout"]
for k in range(13): V(stroke(.13, 1500, 7000, k), a + .06 + .15 * k, .14 if k % 2 else .10)
V(grains(b - a - .3, 90, 3000, 9000, 160), a, .03)
if NPROF: V(pop(420, 820, .09), ENDT, .10)
if TRIAL:
    a = -OFF; mid = a + plan.nf(TX[0]) / FPS; V(bp(noise(.09), 90, 420) * envl(.09, .003, .08), a + .04, .2); V(load("cc0/oga/paper_02.mp3", 0, .35), a + .03, .12); V(grains(1.5, 80, 3800, 10500, 240), a + .1, .07); V(bp(noise(.42), 180, 2400) * envl(.42, .26, .14), mid - .14, .09); V(sizzle(1.7), mid + .05, .06); V(crackle(1.4, 50), mid + .2, .12)
    for k in range(3): V(hb, mid + .25 + .6 * k, .22); V(hb, mid + .43 + .6 * k, .14)
def voice():
    v = np.zeros(int((DUR + 1) * SR)); ref = None
    for f, a, b, t0, sp in clips:
        x = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", f, "-af", f"aresample={SR},atrim={a}:{b},asetpts=PTS-STARTPTS" + (f",atempo={sp:.4f}" if abs(sp - 1) > .004 else ""), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]), np.float32).copy()
        e = np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)); ref = ref or e; x *= ref / e if f not in ("%s/vo.wav" % D,) and not EN else 1.0; n = min(480, len(x) // 4); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); i = max(0, int((t0 + OFF) * SR)); x = x[:len(v) - i]; v[i:i + len(x)] += x
    return v
def mix():
    n = int(DUR * SR); m = np.zeros(n); v = norm(voice()[:n]) * 0.80
    for x, t0, g in ev:
        i = max(0, int(t0 * SR)); L_ = min(len(x), n - i)
        if L_ > 0: m[i:i + L_] += x[:L_] * g
    env = np.sqrt(np.convolve(v ** 2, np.ones(4800) / 4800, 'same')); d_ = 1 - 0.38 * np.clip(env / 0.10, 0, 1); y = v + m * d_; fo = int(.12 * SR); y[-fo:] *= np.linspace(1, 0, fo)
    y.astype(np.float32).tofile(f"{TMP}/raw.f32"); m.astype(np.float32).tofile(f"{TMP}/sfx.f32"); v.astype(np.float32).tofile(f"{TMP}/voice.f32")
mix(); inp = ["-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", f"{TMP}/raw.f32"]
def loud(a): o = subprocess.run(["ffmpeg", "-hide_banner"] + a + ["-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr; return json.loads(o[o.rindex("{"):o.rindex("}") + 1])
g = -14 - float(loud(inp)["input_i"])
for _ in range(5):
    subprocess.check_call(["ffmpeg", "-y", "-v", "error"] + inp + ["-af", f"volume={g:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=3:release=60:level=false,aresample=48000", "-ac", "2", f"{TMP}/mix.wav"]); J = loud(["-i", f"{TMP}/mix.wav"]); e = -14 - float(J["input_i"])
    if abs(e) < 0.12: break
    g += e
print("LUFS", J["input_i"], "TP", J["input_tp"], flush=True)
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def back(x): x = max(0, min(1, x)); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
cache = {}; KEY = {"פטרייה", "והקשקשים", "החולצה", "התחילה", "מלוכלכים", "כל", "ראש", "אוכלת", "בלוטה", "שומן", "האוכל", "חומצה", "כלום", "ללחץ", "בלחץ", "קשקשים", "לכלוך", "מהר", "חודש", "שבוע", "ונדבקים", "לגושים", "הקשקש", "אלפי", "עוזר", "מזיק", "השמפו", "השומן", "פחות", "לתמיד", "אפשר", "הבית", "fungus", "flakes", "started", "dirty", "every", "eating", "gland", "oil", "food", "acid", "nothing", "stressed", "fast", "month", "week", "stick", "clumps", "flake", "thousands", "help", "hurt", "helps", "shampoo", "less", "can't", "home"}
def word(raw, size=128):
    if raw in cache: return cache[raw]
    t = re.sub(r"[.,?!:]+$", "", raw); f = ImageFont.truetype(FHE, size); bb = ImageDraw.Draw(Image.new("RGBA", (8, 8))).textbbox((0, 0), t, font=f, stroke_width=11); w, h = bb[2] - bb[0] + 60, bb[3] - bb[1] + 60
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((36 - bb[0], 40 - bb[1]), t, font=f, fill=(0, 0, 0, 160), stroke_width=11, stroke_fill=(0, 0, 0, 160)); sh = sh.filter(ImageFilter.GaussianBlur(9))
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).text((30 - bb[0], 30 - bb[1]), t, font=f, fill=YEL if t.lower() in KEY else WH, stroke_width=11, stroke_fill=(12, 12, 12, 255)); sh.alpha_composite(im); cache[raw] = sh; return sh
def pill(t, size=66):
    f = ImageFont.truetype(FHE, size); bb = ImageDraw.Draw(Image.new("RGBA", (8, 8))).textbbox((0, 0), t, font=f); w, h = bb[2] - bb[0] + 64, bb[3] - bb[1] + 44; im = Image.new("RGBA", (w, h + 34), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h), 26, fill=(12, 12, 12, 225), outline=YEL, width=5); d.polygon([(w // 2 - 20, h - 2), (w // 2 + 20, h - 2), (w // 2, h + 30)], fill=YEL); d.text((32 - bb[0], 22 - bb[1]), t, font=f, fill=YEL); return im
def paste(fr, l, cx, cy, sc=1.0, al=1.0):
    if sc != 1: l = l.resize((max(1, int(l.width * sc)), max(1, int(l.height * sc))), Image.LANCZOS)
    if al < 1: l = l.copy(); l.putalpha(l.getchannel("A").point(lambda p: int(p * al)))
    fr.alpha_composite(l, (int(cx - l.width / 2), int(cy - l.height / 2))) if -l.width < cx and cy > -l.height else None
LN = [Image.open(p).convert("RGB") for p in sorted(glob.glob(f"{FR}/lens_*.*g"))]; LN = LN + LN[-2:0:-1]; lc = {}
def lens(k, r):
    key = (k % len(LN), r)
    if key not in lc:
        s = 2 * r; im = LN[key[0]]; q = im.width; z = int(q * 0.86); im = im.crop(((q - z) // 2, (q - z) // 2, (q + z) // 2, (q + z) // 2)).resize((s, s), Image.LANCZOS)
        A = np.asarray(im, float); yy, xx = np.mgrid[0:s, 0:s] - r + .5; rr = np.hypot(xx, yy) / r; A = 255 * (A / 255) ** 0.80 * np.clip(1.14 - 0.42 * rr ** 5, 0, 1.2)[..., None]; m = np.clip((1 - rr) * r, 0, 1) * 255
        o = Image.new("RGBA", (s + 44, s + 44), (0, 0, 0, 0)); d = ImageDraw.Draw(o); sh = Image.new("RGBA", o.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((14, 20, s + 32, s + 38), fill=(0, 0, 0, 150)); o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
        o.paste(Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)), (22, 22), Image.fromarray(m.astype(np.uint8))); d = ImageDraw.Draw(o); d.ellipse((13, 13, s + 30, s + 30), outline=(12, 12, 12, 255), width=16); d.ellipse((17, 17, s + 26, s + 26), outline=YEL, width=7); lc[key] = o
    return lc[key]
def link_(fr, x0, y0, x1, y1): d = ImageDraw.Draw(fr); d.line((x0, y0, x1, y1), fill=(12, 12, 12, 255), width=14); d.line((x0, y0, x1, y1), fill=YEL, width=6); d.ellipse((x1 - 11, y1 - 11, x1 + 11, y1 + 11), fill=YEL, outline=(12, 12, 12, 255), width=4)
PT = dict(fungus=("Fungus", "פטרייה"), oil=("Skin oil", "שומן מהעור"), gland=("Oil gland", "בלוטת שומן"), acid=("Acid", "חומצה"), calm=("Calm", "רגוע"), stress=("Stressed", "בלחץ"), month=("A month", "חודש"), week=("A week", "שבוע"), flake=("Flake", "קשקש"), cells=("Dead cells", "תאים מתים")); PILL = {k: pill(v[0 if EN else 1]) for k, v in PT.items()}
def flat(t_, size=54):          # the end line: no pointer
    f = ImageFont.truetype(FHE, size); num = ImageFont.truetype(f"{R}/popcorn/rubik-la.ttf", size); d = ImageDraw.Draw(Image.new("RGBA", (8, 8))); parts = t_.split(" "); sp = int(size * .26); bb = [d.textbbox((0, 0), p, font=num if p.isascii() else f, anchor="ls") for p in parts]; ws = [b[2] - b[0] for b in bb]; w = sum(ws) + sp * (len(parts) - 1) + 72; h = int(size * 1.75); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w - 1, h - 1), 26, fill=(12, 12, 12, 225), outline=YEL, width=5); x = w - 36
    for p, b, q in zip(parts, bb, ws): x -= q; d.text((x - b[0], int(h * .67)), p, font=num if p.isascii() else f, fill=YEL if p.isascii() else WH, anchor="ls"); x -= sp
    return im
ENDL = flat(f"עוד {NPROF} סרטונים כאלה בפרופיל") if NPROF and not EN else None
#      pill, shot, from, x0, y0, x1, y1 (where it points, start and end of the shot)
LAB = json.load(open(f"{D}/labels_full.json"))
TR = json.load(open(f"{D}/track_lift.json")); ORD = [("dman", heads[0], 0, -210, 104), ("dred", heads[1], -26, -196, 96), ("dafw", heads[2], -30, -205, 100), ("dold", heads[3], 6, -196, 88), ("dafm", heads[4], 0, -186, 92)]
GR = dict(head=.92, shirt=.92, lift=.92, headout=.92, wash=.86, washc=.86, rinse=1.0)
def shot(t):
    if t < 0: u = t + OFF; n0 = plan.nf(TX[0]) / FPS; return (TX[0], u) if u < n0 - 1e-6 else (TX[1], u - n0)
    s = next((s for s in plan.SHOTS if s[1] <= t + 1e-6 < s[2]), plan.SHOTS[-1]); return s, t - s[1]
def zoomblur(im, amt, cy=.55):
    acc = np.asarray(im, float).copy()
    for q in range(1, 18): z = 1 + amt * q / 17; w_, h_ = int(W / z), int(H / z); x_, y_ = (W - w_) // 2, int((H - h_) * cy); acc += np.asarray(im.crop((x_, y_, x_ + w_, y_ + h_)).resize((W, H), Image.BILINEAR), float)
    return Image.fromarray((acc / 18).astype(np.uint8))
LZ = 1018 / 1080; LY = int((H - H * LZ) * .45)          # lift: crop the right edge, where the man's own hand came back into the picture without its arm
def rd(tag, k):
    if os.environ.get("DRAFT"): k = next(q for q in range(k, -1, -1) if glob.glob(f"{FR}/{tag}_{q:04d}.*g"))
    p = f"{FR}/{tag}_{k:04d}."; im = Image.open(p + ("png" if os.path.exists(p + "png") else "jpg")).convert("RGB"); z = im.width / W
    if tag == "lift": im = im.crop((0, round(LY * z), round(1018 * z), round((LY + H * LZ) * z)))
    return im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS)
def tagp(fr, nm, x, y, t, t0, t1=1e9):
    a = t - t0 + .02
    if a > 0 and t < t1: paste(fr, PILL[nm], min(max(x, PILL[nm].width / 2 + 40), W - 40 - PILL[nm].width / 2), y - 26 * (1 - ease(a / .2)), .8 + .2 * back(a / .22), ease(a / .12) * (1 - ease((t - t1 + .12) / .12)))
def frame(i):
    t = i / FPS - OFF; s, u_ = shot(t); k = min(plan.nf(s) - 1, int(round(u_ * FPS))); im = rd(s[0], k); tg = s[0]
    im = im.filter(ImageFilter.UnsharpMask(1.0, 20, 2))
    d_ = ST["hook"][0] - t
    if tg == "head" and d_ < 5.5 / FPS: im = Image.blend(im, rd("hook", 0), 0.10 + 0.80 * (1 - d_ * FPS / 5.5))          # the last hairs melt into the trunks
    c_ = ST["headout"][0]
    if tg == "home" and c_ - t < 4.5 / FPS: im = Image.blend(im, rd("headout", 0), .08 + .72 * (1 - (c_ - t) * FPS / 4.5))
    for c0 in (ST["hook"][0], c_):
        if abs(t - c0) < .115: im = zoomblur(im, .10 * (1 - abs(t - c0) / .12))
    for c0 in (ST["gland"][0], ST["splitr"][0], ST["rinse"][0]):          # fast pushes: a short directional blur on both sides of the cut
        if abs(t - c0 + .5 / FPS) < 2.2 / FPS: im = zoomblur(im, .045)
    A = np.asarray(im, float) / 255; A = np.clip(A, 0, 1); A = A + 0.10 * (A * A * (3 - 2 * A) - A) * 2; l_ = A @ [0.3, 0.59, 0.11]; A = np.clip(l_[..., None] + (A - l_[..., None]) * GR.get(tg, 1.08), 0, 1); fr = Image.fromarray((A * 255).astype(np.uint8)).convert("RGBA"); q = u_ / (s[2] - s[1])
    for nm, sh_, x0, y0, x1, y1 in LAB:
        if sh_ == tg: tagp(fr, nm, x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, t, LT[nm], CIN - .05 if tg == "splitr" else 1e9)
    if tg == "fabric" and t > (tl := LT["started"]): a = (t - tl) / 0.24; link_(fr, 560, 600, 560, 600 + (930 - 600) * ease(a)); paste(fr, lens(i // 2, 205), 560, 470, max(0.05, back(a)))
    if tg == "lift":
        for z_, (nm, t0, dx, dy, r) in enumerate(ORD):
            if t < t0: continue
            x, y = TR[nm][k]; x, y = x / LZ, (y - LY) / LZ; a = back((t - t0) / 0.24); X, Y = x + dx, max(300, y + dy); X = max(r + 24, min(W - r - 24, X)); link_(fr, X, Y + r * 0.9 * a, x, y + 14); paste(fr, lens(i // 2 + 11 * z_, r), X, Y, max(0.05, a))
    FC.draw(fr, t, CIN, CTAP)
    if FC.visible(t, CIN, CTAP): return fr.convert("RGB")
    for j, (s0, e0, w) in enumerate(WA):
        if s0 <= t < min(WA[j + 1][0] if j + 1 < len(WA) else e0 + .4, e0 + .45): a = (t - s0) / 0.10; paste(fr, word(w), 540, 1440, 0.90 + 0.10 * ease(a), min(1, 0.4 + 0.6 * ease(a))); break
    if ENDL and t >= ENDT: a = t - ENDT; paste(fr, ENDL, 540, 1440, .85 + .15 * back(a / .25), ease(a / .14))
    return fr.convert("RGB")
if __name__ == "__main__":
    if os.environ.get("AUDIO"): sys.exit()
    if os.environ.get("ONE"): [frame(int(round(float(x) * FPS))).save(f"{TMP}/one_{float(x):06.2f}.png") for x in os.environ["ONE"].split(",")]; sys.exit()
    lost = [f"{s[0]}_{k:04d}" for s in plan.SHOTS + (TX if TRIAL else []) for k in range(plan.nf(s)) if not glob.glob(f"{FR}/{s[0]}_{k:04d}.*g")]; print("missing frames", len(lost), lost[:8], flush=True); assert not lost or os.environ.get("DRAFT")
    from multiprocessing import Pool
    n = int(round(DUR * FPS)); pw = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-i", f"{TMP}/mix.wav", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-maxrate", "20M", "-bufsize", "40M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{DUR:.3f}", OUT], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for f in p.imap(frame, range(n), chunksize=6): pw.stdin.write(f.tobytes())
    pw.stdin.close(); pw.wait(); print("frames", n)
