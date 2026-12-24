# 10 s dandruff sample: frames -> 1080x1920/30, round microscope inserts, labels, one-word captions, foley, -14 LUFS.
# python3 compose.py FRAMES OUT.mp4   (FRAMES holds head_0000.png ... ; lens_*.png)
import sys, os, json, math, subprocess, re, glob, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); sys.path.insert(0, D); import plan; from vo import N
FR, OUT = sys.argv[1], sys.argv[2]; W, H, FPS = 1080, 1920, 30; DUR = plan.END; TMP = "/tmp/dcomp"; os.makedirs(TMP, exist_ok=True); SR = 48000
FHE = f"{R}/popcorn/rubik-he.ttf"; YEL = (255, 217, 61, 255); WH = (255, 255, 255, 255); ST = {s[0]: (s[1], s[2]) for s in plan.SHOTS}
WD = json.load(open(f"{D}/words2.json")); WT = lambda k: WD[k]["s"]
ix = {}
for i, w in enumerate(WD): ix.setdefault(re.sub(r"[.,?!:]", "", w["w"]), []).append(i)
at = lambda word, k=0: WD[ix[word][k]]["s"]
# ------------------------------------------------ sound: every action has its own (numpy foley + CC0 library)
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
ev = []; add = lambda x, t, g: ev.append((x, t, g))                          # g: linear peak level
room = bp(noise(DUR + 1), 60, 420); add(norm(room), 0, 0.010)
S = lambda sh, u: ST[sh][0] + u                                              # seconds after the cut
for k in range(6): add(norm(stroke(0.13, 1500, 7000, k)), 0.02 + 0.135 * k, 0.16 if k % 2 else 0.11)                 # nails scratching hair
add(norm(grains(0.8, 90, 3000, 9000, 160)), 0.05, 0.035)
wh = norm(bp(noise(0.95), 160, 2600) * envl(0.95, 0.55, 0.32)); add(wh, ST["hook"][0] - 0.52, 0.17); add(norm(load("whoosh-short.mp3")), ST["hook"][0] - 0.16, 0.12)       # dive between the hairs
low = np.sin(2 * np.pi * np.cumsum(np.linspace(95, 46, int(.7 * SR))) / SR) * envl(.7, .02, .5); add(low, ST["hook"][0], 0.17)
for k in range(9): add(norm(squish(0.20, k)), ST["hook"][0] + 0.12 + 0.13 * k, 0.045 + 0.05 * (k % 3 == 0))                                                     # the colony is alive: small wet moves
a, b = ST["shirt"]; add(norm(grains(b - a, 60, 4000, 11000, 260)), a, 0.03)                                          # flakes ticking on the cloth
sc = (plan.SHOTS[2][4] - plan.SHOTS[2][3]) / (b - a); tt = lambda src: a + (src - plan.SHOTS[2][3]) / sc
add(norm(stroke(0.34, 260, 2400)), tt(0.42), 0.05)                                                                  # sleeve moves
for t0 in (1.12, 1.68): add(norm(stroke(0.26, 700, 5200, 2)), tt(t0), 0.20); add(norm(bp(noise(.05), 120, 500) * envl(.05, .004, .04)), tt(t0) + 0.01, 0.10); add(norm(grains(0.35, 40, 3500, 9000, 200)), tt(t0) + 0.10, 0.05)
a, b = ST["fabric"]; add(norm(bp(noise(0.42), 500, 2600) * envl(0.42, 0.30, 0.1)), a, 0.05); land = a + 0.42 / 1.01; add(norm(load("cc0/oga/paper_02.mp3", 0, 0.35)), land - 0.02, 0.10); add(norm(bp(noise(.09), 90, 420) * envl(.09, .003, .08)), land, 0.14); add(norm(pop(380, 760)), max(at("התחילה") - 0.03, ST["fabric"][0] + 0.50), 0.12)
a, b = ST["lift"]; hum = np.sin(2 * np.pi * 58 * np.arange(int((b - a) * SR)) / SR) * 0.5 + np.sin(2 * np.pi * 116.5 * np.arange(int((b - a) * SR)) / SR) * 0.25 + 0.5 * bp(noise(b - a), 90, 340); add(norm(hum * envl(b - a, 0.15, 0.2)), a, 0.040)
t = np.arange(int(1.3 * SR)) / SR; ding = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * q) * g for f, q, g in ((1318, 3.4, 1), (2637, 5, .35), (3951, 7, .15), (1046, 3.0, .5))); add(ding, a + 0.02, 0.055)
for k in range(6): add(norm(stroke(0.11, 1500, 6500, k)), a + 0.05 + 0.15 * k, 0.07)
a, b = ST["eat"]
for k in range(16): add(norm(squish(0.18, k + 3)), a + 0.05 + 0.13 * k + rng.uniform(-.03, .03), 0.045)
for k in range(9): add(norm(gulp()), at("אוכלת") - 0.05 + 0.115 * k + rng.uniform(-.02, .02), 0.075 + 0.04 * (k % 3 == 0))
def mix():
    n = int(DUR * SR); m = np.zeros(n); duck = np.zeros(n)
    v = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", f"{D}/vo.wav", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]), np.float32).copy()[:n]
    e = N(11.70); k = int(e * SR); v[k:] = 0; v[k - 960:k] *= np.linspace(1, 0, 960); v = np.pad(v, (0, max(0, n - len(v)))); v = norm(v) * 0.80
    for x, t0, g in ev: i = max(0, int(t0 * SR)); L_ = min(len(x), n - i); m[i:i + L_] += x[:L_] * g if L_ > 0 else 0
    env = np.sqrt(np.convolve(v ** 2, np.ones(4800) / 4800, 'same')); d_ = 1 - 0.38 * np.clip(env / 0.10, 0, 1); y = v + m * d_
    y.astype(np.float32).tofile(f"{TMP}/raw.f32"); m.astype(np.float32).tofile(f"{TMP}/sfx.f32")
mix(); inp = ["-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", f"{TMP}/raw.f32"]
def loud(a): o = subprocess.run(["ffmpeg", "-hide_banner"] + a + ["-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr; return json.loads(o[o.rindex("{"):o.rindex("}") + 1])
g = -14 - float(loud(inp)["input_i"])
for _ in range(5):
    subprocess.check_call(["ffmpeg", "-y", "-v", "error"] + inp + ["-af", f"volume={g:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=3:release=60:level=false,aresample=48000", "-ac", "2", f"{TMP}/mix.wav"]); J = loud(["-i", f"{TMP}/mix.wav"]); e = -14 - float(J["input_i"])
    if abs(e) < 0.12: break
    g += e
print("LUFS", J["input_i"], "TP", J["input_tp"], flush=True)
# ------------------------------------------------ picture
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def back(x): x = max(0, min(1, x)); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
cache = {}; KEY = {"פטרייה", "והקשקשים", "החולצה", "התחילה", "מלוכלכים", "כל", "ראש", "אוכלת"}
def word(raw, size=128):
    if raw in cache: return cache[raw]
    t = re.sub(r"[.,?!:]+$", "", raw); f = ImageFont.truetype(FHE, size); bb = ImageDraw.Draw(Image.new("RGBA", (8, 8))).textbbox((0, 0), t, font=f, stroke_width=11); w, h = bb[2] - bb[0] + 60, bb[3] - bb[1] + 60
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((36 - bb[0], 40 - bb[1]), t, font=f, fill=(0, 0, 0, 160), stroke_width=11, stroke_fill=(0, 0, 0, 160)); sh = sh.filter(ImageFilter.GaussianBlur(9))
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).text((30 - bb[0], 30 - bb[1]), t, font=f, fill=YEL if t in KEY else WH, stroke_width=11, stroke_fill=(12, 12, 12, 255)); sh.alpha_composite(im); cache[raw] = sh; return sh
def pill(t, size=66):
    f = ImageFont.truetype(FHE, size); bb = ImageDraw.Draw(Image.new("RGBA", (8, 8))).textbbox((0, 0), t, font=f); w, h = bb[2] - bb[0] + 64, bb[3] - bb[1] + 44; im = Image.new("RGBA", (w, h + 34), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h), 26, fill=(12, 12, 12, 225), outline=YEL, width=5); d.polygon([(w // 2 - 20, h - 2), (w // 2 + 20, h - 2), (w // 2, h + 30)], fill=YEL); d.text((32 - bb[0], 22 - bb[1]), t, font=f, fill=YEL); return im
def paste(fr, l, cx, cy, sc=1.0, al=1.0):
    if sc != 1: l = l.resize((max(1, int(l.width * sc)), max(1, int(l.height * sc))), Image.LANCZOS)
    if al < 1: l = l.copy(); l.putalpha(l.getchannel("A").point(lambda p: int(p * al)))
    fr.alpha_composite(l, (int(cx - l.width / 2), int(cy - l.height / 2))) if -l.width < cx and cy > -l.height else None
LN = [Image.open(p).convert("RGB") for p in sorted(glob.glob(f"{FR}/lens_*.png"))]; LN = LN + LN[-2:0:-1]; lc = {}
def lens(k, r):
    key = (k % len(LN), r)
    if key not in lc:
        s = 2 * r; im = LN[key[0]]; q = im.width; z = int(q * 0.86); im = im.crop(((q - z) // 2, (q - z) // 2, (q + z) // 2, (q + z) // 2)).resize((s, s), Image.LANCZOS)
        A = np.asarray(im, float); yy, xx = np.mgrid[0:s, 0:s] - r + .5; rr = np.hypot(xx, yy) / r; A = 255 * (A / 255) ** 0.80 * np.clip(1.14 - 0.42 * rr ** 5, 0, 1.2)[..., None]; m = np.clip((1 - rr) * r, 0, 1) * 255
        o = Image.new("RGBA", (s + 44, s + 44), (0, 0, 0, 0)); d = ImageDraw.Draw(o); sh = Image.new("RGBA", o.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((14, 20, s + 32, s + 38), fill=(0, 0, 0, 150)); o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
        o.paste(Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)), (22, 22), Image.fromarray(m.astype(np.uint8))); d = ImageDraw.Draw(o); d.ellipse((13, 13, s + 30, s + 30), outline=(12, 12, 12, 255), width=16); d.ellipse((17, 17, s + 26, s + 26), outline=YEL, width=7); lc[key] = o
    return lc[key]
def link_(fr, x0, y0, x1, y1): d = ImageDraw.Draw(fr); d.line((x0, y0, x1, y1), fill=(12, 12, 12, 255), width=14); d.line((x0, y0, x1, y1), fill=YEL, width=6); d.ellipse((x1 - 11, y1 - 11, x1 + 11, y1 + 11), fill=YEL, outline=(12, 12, 12, 255), width=4)
TR = json.load(open(f"{D}/track_lift.json")); ORD = [("dman", at("כל", 0) - 0.18, 0, -210, 104), ("dred", at("כל", 0) + 0.06, -26, -196, 96), ("dafw", at("ראש", 0), -30, -205, 100), ("dold", at("של", 0) + 0.02, 6, -196, 88), ("dafm", at("מבוגר", 0) + 0.04, 0, -186, 92)]
for _, t0, *_r in ORD: add(0, 0, 0)
def shot(t):
    for s in plan.SHOTS[:-1]:
        if s[1] <= t + 1e-6 < s[2]: return s
    return plan.SHOTS[-2]
def frame(i):
    t = i / FPS; s = shot(t); k = min(plan.nf(s) - 1, int(round((t - s[1]) * FPS))); im = Image.open(f"{FR}/{s[0]}_{k:04d}.png").convert("RGB").resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.0, 60, 2))
    d_ = ST["hook"][0] - t
    if s[0] == "head" and d_ < 5.5 / FPS:                                   # the last hairs melt into the trunks: no dark frame inside the hook
        u = 1 - d_ * FPS / 5.5; im = Image.blend(im, Image.open(f"{FR}/hook_0000.png").convert("RGB").resize((W, H), Image.LANCZOS), 0.10 + 0.80 * u)
    if abs(t - ST["hook"][0]) < 0.115:                                       # the dive: radial speed blur hides the change of scale
        A = np.asarray(im, float); amt = 0.10 * (1 - abs(t - ST["hook"][0]) / 0.12); acc = A.copy()
        for q in range(1, 8): z = 1 + amt * q / 7; w_, h_ = int(W / z), int(H / z); x_, y_ = (W - w_) // 2, int((H - h_) * 0.55); acc += np.asarray(im.crop((x_, y_, x_ + w_, y_ + h_)).resize((W, H), Image.BILINEAR), float)
        im = Image.fromarray((acc / 8).astype(np.uint8))
    A = np.asarray(im, float) / 255; A = np.clip(A, 0, 1); A = A + 0.10 * (A * A * (3 - 2 * A) - A) * 2; l_ = A @ [0.3, 0.59, 0.11]; A = np.clip(l_[..., None] + (A - l_[..., None]) * (0.92 if s[0] in ("head", "shirt", "lift") else 1.08), 0, 1); fr = Image.fromarray((A * 255).astype(np.uint8)).convert("RGBA")
    if s[0] == "hook" and t > at("פטרייה") - 0.02: a = t - at("פטרייה") + 0.02; paste(fr, PILL["פטרייה"], 560, 700 - 26 * (1 - ease(a / .2)), 0.8 + 0.2 * back(a / .22), ease(a / .12))
    if s[0] == "fabric" and t > (tl := max(at("התחילה") - 0.03, ST["fabric"][0] + 0.50)):
        a = (t - tl) / 0.24; link_(fr, 560, 600, 560 + 0, 600 + (930 - 600) * ease(a)); paste(fr, lens(i // 2, 205), 560, 470, max(0.05, back(a)))
    if s[0] == "lift":
        for q, (nm, t0, dx, dy, r) in enumerate(ORD):
            if t < t0: continue
            x, y = TR[nm][k]; a = back((t - t0) / 0.24); X, Y = x + dx, max(300, y + dy); X = max(r + 24, min(W - r - 24, X)); link_(fr, X, Y + r * 0.9 * a, x, y + 14); paste(fr, lens(i // 2 + 11 * q, r), X, Y, max(0.05, a))
    if s[0] == "eat" and at("עושה") <= t: a = t - at("עושה"); paste(fr, PILL["שומן מהעור"], 585, 745 - 26 * (1 - ease(a / .2)), 0.8 + 0.2 * back(a / .22), ease(a / .12))
    for j, w in enumerate(WD):
        e = min(WD[j + 1]["s"] if j + 1 < len(WD) else w["e"] + .4, w["e"] + 0.45)
        if w["s"] >= N(11.70) - 0.05: break
        if w["s"] <= t < e: a = (t - w["s"]) / 0.10; paste(fr, word(w["w"]), 540, 1440, 0.90 + 0.10 * ease(a), min(1, 0.4 + 0.6 * ease(a))); break
    return fr.convert("RGB")
PILL = {k: pill(k) for k in ("פטרייה", "שומן מהעור")}
if __name__ == "__main__":
    if os.environ.get("ONE"): [frame(int(float(x) * FPS)).save(f"{TMP}/one_{x}.png") for x in os.environ["ONE"].split(",")]; sys.exit()
    from multiprocessing import Pool
    n = int(round(DUR * FPS)); pw = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-i", f"{TMP}/mix.wav", "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{DUR:.3f}", OUT], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for f in p.imap(frame, range(n)): pw.stdin.write(f.tobytes())
    pw.stdin.close(); pw.wait(); print("frames", n)
