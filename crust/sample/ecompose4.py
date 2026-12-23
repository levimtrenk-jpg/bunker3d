# Eye-crust FULL video compose (Levi 23.12 13:37): plan3 shots -> 30 fps (people: frame blend, never motion warp;
# macro/sections: motion interpolation), follow card v11 spliced into the narration, one-word captions, black/yellow labels,
# overlays, action sound design (no music), -14 LUFS / -1 dBTP.   usage: POSJSON=pos.json python3 ecompose4.py FRAMES OUT.mp4
import json, subprocess, os, sys, re, glob, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(D)); sys.path.insert(0, D)
import plan3
FR, OUTF = sys.argv[1], sys.argv[2]; DUR = plan3.END; FPS = 30; W, H = 1080, 1920
TMP = "/tmp/ecomp4"; os.makedirs(TMP, exist_ok=True)
FHE = os.path.join(R, "popcorn", "rubik-he.ttf")
SHOTS = [(s[0], s[1], s[2], s[3], s[5]) for s in plan3.SHOTS]
PEOPLE = ("yawn", "rub", "openeye", "drycheek", "glance", "day", "sleepW", "sleepC", "whyday", "cry", "sleepend", "15b")
POS = json.load(open(os.environ["POSJSON"])) if os.environ.get("POSJSON") else {}
def P(k, d): return tuple(POS.get(k, d))
CR = P("crust", (700, 760))
TRK = {int(k): v for k, v in json.load(open(POS.get("trk", "/tmp/trk_dry.json"))).items()} if os.path.exists(POS.get("trk", "/tmp/trk_dry.json")) else {}
def DRT(t):
    f = int(max(1, min(99, round((t - 5.3) * 30 + 1)))); return tuple(TRK.get(f, (540, 1000)))
def lab_json(sh, i):
    for p in (f"{FR}/{sh}_{i:03d}.png.labels.json", f"{FR}/{sh}_%03d.png.labels.json"):
        if os.path.exists(p): return json.load(open(p))
    return {}
# ---------------- voice: narration with the follow line spliced in after "the inner corner" ----------------
VO = os.path.join(D, "voice_v1.mp3"); FOL = os.path.join(R, "common", "follow3s_v4.mp3"); HEAD = 0.12; SPL = 29.90; GAP0, GAP1 = 0.25, 0.15
FOLD = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", FOL]))
INS = GAP0 + FOLD + GAP1
CIN = HEAD + SPL + GAP0; CTAP = CIN + 2.36           # the narrator says 'תעקבו' at 2.36 s into the line
def vt(w): return w + HEAD + (INS if w >= SPL else 0.0)
EN = os.environ.get("LANG_UI") == "en"
HS_ = [0.0, 3.16, 5.36, 7.36, 8.80, 10.32, 13.84, 15.68, 17.36, 22.64, 26.24, 30.16, 33.28, 37.20, 39.44, 42.56, 46.24, 50.16, 53.44, 56.64]
if EN:       # English: one Marcus take, each line placed where its Hebrew line starts; Hebrew-timed cues map proportionally into the English line
    ENL = json.load(open(os.path.join(D, "en_lines.json"))); ENFOL = ENL.pop(11); TAKE = os.path.join(D, "..", "en", "takeA.mp3")
    _WD0 = json.load(open(os.path.join(D, "words.json")))
    HE_ = [max(b for a, b, w in _WD0 if HS_[i] <= a < (HS_[i + 1] if i + 1 < len(HS_) else 99)) for i in range(len(HS_))]
    PL_ = [vt(h) for h in HS_]
    _vt0 = vt
    def vt(w):
        i = max(k for k in range(len(HS_)) if HS_[k] <= w + 1e-6)
        fr = max(0.0, min(1.0, (w - HS_[i]) / max(0.05, HE_[i] - HS_[i]))); return PL_[i] + fr * (ENL[i]["b"] - ENL[i]["a"])
fc = (f"[0:a]aformat=channel_layouts=mono,aresample=44100,asplit=2[x][y];[x]atrim=0:{SPL},asetpts=PTS-STARTPTS[a1];[y]atrim={SPL},asetpts=PTS-STARTPTS[a2];"
      f"[1:a]aformat=channel_layouts=mono,aresample=44100[f];anullsrc=r=44100:cl=mono,atrim=0:{HEAD}[h];anullsrc=r=44100:cl=mono,atrim=0:{GAP0}[g0];anullsrc=r=44100:cl=mono,atrim=0:{GAP1}[g1];"
      f"[h][a1][g0][f][g1][a2]concat=n=6:v=0:a=1,apad,atrim=0:{DUR:.3f}[v]")
if EN:
    CTAP = CIN + (ENFOL["words"][-1][0] - ENFOL["a"])
    segs = [(PL_[i], L["a"] - 0.04, L["b"] + 0.10) for i, L in enumerate(ENL)] + [(CIN, ENFOL["a"] - 0.04, ENFOL["b"] + 0.10)]
    fc = ""; lab_ = ""
    for j, (p0, a0, b0) in enumerate(segs):
        ms = int(p0 * 1000); fc += f"[0:a]aformat=channel_layouts=mono,aresample=44100,atrim={a0:.3f}:{b0:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,areverse,afade=t=in:d=0.04,areverse,adelay={ms}|{ms}[s{j}];"; lab_ += f"[s{j}]"
    fc += f"anullsrc=r=44100:cl=mono,atrim=0:{DUR:.3f}[z];[z]{lab_}amix=inputs={len(segs) + 1}:duration=first:normalize=0,atrim=0:{DUR:.3f}[v]"
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", TAKE, "-filter_complex", fc, "-map", "[v]", "-ar", "44100", f"{TMP}/voice.wav"])
else: subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", VO, "-i", FOL, "-filter_complex", fc, "-map", "[v]", "-ar", "44100", f"{TMP}/voice.wav"])
# ---------------- picture ----------------
GRADE = {"openeye": "eq=gamma=1.16:saturation=0.88,colorbalance=rs=-0.03:bs=0.03:rm=-0.02",
         "glance": "eq=gamma=1.16:saturation=0.88,colorbalance=rs=-0.03:bs=0.03:rm=-0.02",
         "drycheek": "eq=gamma=1.10:saturation=0.92",
         "1a": "colorbalance=rh=0.05:gh=0.02:bh=-0.09",
         "11": "eq=gamma=1.10:saturation=0.9,colorbalance=rh=0.05:gh=0.02:bh=-0.08",
         **{k: "eq=gamma=1.12:saturation=0.86,colorbalance=rm=0.03:bm=0.015" for k in ("8d", "blink", "13t", "14t", "15t")},
         "sleepW": "eq=gamma=0.92:saturation=0.85,colorbalance=bs=0.06:bm=0.04", "sleepC": "eq=gamma=0.92:saturation=0.85,colorbalance=bs=0.06:bm=0.04",
         "sleepend": "eq=gamma=0.95:saturation=0.85,colorbalance=bs=0.05:bm=0.03"}
SRC = {"yawn": os.environ.get("REUSE", "/tmp/fr4"), "rub": os.environ.get("REUSE", "/tmp/fr4"), "glance": os.environ.get("REUSE", "/tmp/fr4")}
parts = []
for sh, a, b, kind, fps in ([] if os.environ.get("REUSEPIC") else SHOTS):
    o = f"{TMP}/{sh}.mp4"; src = SRC.get(sh, FR); n = len(glob.glob(f"{src}/{sh}_[0-9][0-9][0-9].png"))
    if n == 0: raise SystemExit("no frames for " + sh)
    if fps == 30 or kind == "reuse": mot = ""
    elif sh in PEOPLE: mot = "framerate=fps=30:interp_start=0:interp_end=255:scene=100,"          # blend, never warp a face
    else: mot = "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,"
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-framerate", f"{n / (b - a):.4f}", "-i", f"{src}/{sh}_%03d.png",
        "-vf", f"scale={W}:{H}:flags=lanczos,{GRADE.get(sh, 'null')},{mot}setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=2,fps=30",
        "-frames:v", str(int(round((b - a) * 30))), "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", o]); parts.append(o)
if not os.environ.get("REUSEPIC"): open(f"{TMP}/list.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
if not os.environ.get("REUSEPIC"): subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{TMP}/list.txt", "-c", "copy", f"{TMP}/pic.mp4"])
ST = {s[0]: (s[1], s[2]) for s in SHOTS}
def at(sh, u): a, b = ST[sh]; return a + (b - a) * u
# ---------------- sound design (no music): every sound sits on something you see ----------------
NOISE = lambda col, d: f"anoisesrc=c={col}:d={d}:a=0.5:r=44100"
SX = os.path.join(R, "sfxlib")
TICK = "aevalsrc='0.5*sin(2*PI*3200*t)*exp(-90*t)':d=0.05:s=44100"
WET = NOISE("pink", 0.16) + ",bandpass=f=1800:w=1400,afade=t=in:d=0.02,afade=t=out:st=0.06:d=0.1"
ev = [(NOISE("brown", DUR) + ",lowpass=f=500,highpass=f=60", 0.0, 0.03)]                                   # room tone under everything
ev += [("aevalsrc='0.35*sin(2*PI*1900*t)*(0.55+0.45*sin(2*PI*28*t))*lt(mod(t\\,0.26)\\,0.18)':d=1.22:s=44100", 0.0, 0.10),   # alarm clock
       (NOISE("pink", 0.7) + ",bandpass=f=1400:w=1200,afade=t=in:d=0.2,afade=t=out:st=0.4:d=0.3", 1.28, 0.06),                 # sweater rustle
       (NOISE("brown", 0.9) + ",bandpass=f=420:w=300,afade=t=in:d=0.25,afade=t=out:st=0.5:d=0.4", 1.55, 0.10),                 # yawn breath
       (NOISE("brown", 0.9) + ",bandpass=f=900:w=700,volume='0.6+0.4*sin(2*PI*3*t)':eval=frame,afade=t=in:d=0.12,afade=t=out:st=0.6:d=0.3", 2.55, 0.22),  # rubbing
       (NOISE("pink", 0.35) + ",bandpass=f=2500:w=1800,afade=t=in:d=0.05,afade=t=out:st=0.12:d=0.2", 3.75, 0.10),              # lids unstick
       (NOISE("white", 0.45) + ",highpass=f=2200,volume='if(lt(mod(t\\,0.045)\\,0.007)\\,1\\,0.08)':eval=frame,afade=t=out:st=0.25:d=0.2", 4.12, 0.16),  # crust cracks
       (WET, at("drycheek", 0.05), 0.12),                                                                                   # the tear wells up
       (NOISE("pink", 1.3) + ",bandpass=f=3000:w=2000,volume=0.5,afade=t=in:d=0.2,afade=t=out:st=0.9:d=0.4", at("drycheek", 0.10), 0.05),   # it trickles down
       ("aevalsrc='0.4*sgn(sin(2*PI*150*t))':d=0.32:s=44100,lowpass=f=1400,afade=t=out:st=0.22:d=0.1", vt(7.36), 0.06),  # 'not exactly' buzzer
       ("aevalsrc='0.25*sin(2*PI*660*t)*sin(2*PI*5*t)':d=1.4:s=44100,afade=t=in:d=0.3,afade=t=out:st=1.0:d=0.4", 8.8, 0.05),
       ("aevalsrc='0.3*sin(2*PI*(500+900*t)*t)':d=0.18:s=44100,afade=t=out:st=0.1:d=0.08", 9.15, 0.05)]
t_ = at("day", 0.0)
while t_ < at("day", 1.0) - 0.05: ev.append((TICK, t_, 0.05)); t_ += 0.11                                            # time-lapse: the clock ticks fast
ev.append((NOISE("pink", 1.6) + ",bandpass=f=500:w=300,volume='0.4+0.6*sin(2*PI*0.6*t)':eval=frame,afade=t=in:d=0.4,afade=t=out:st=1.0:d=0.6", at("dive", 0.0), 0.08))  # dive in
for k in range(6): ev.append(("aevalsrc='0.2*sin(2*PI*(1400-300*t)*t)*exp(-12*t)':d=0.35:s=44100", at("dust", 0.12 + 0.13 * k), 0.04))   # specks land
ev.append((NOISE("brown", 1.2) + ",bandpass=f=300:w=200,afade=t=in:d=0.3,afade=t=out:st=0.6:d=0.6", at("dust", 0.55), 0.09))           # they sink and stick
for c in (0.16, 0.42, 0.68, 0.90): ev.append((WET, at("blink", c) - 0.04, 0.10))                                     # every blink: a soft wet swipe
ev.append((NOISE("brown", 7.2) + ",lowpass=f=300,volume='0.5+0.5*sin(2*PI*t/1.8)':eval=frame,afade=t=in:d=0.8,afade=t=out:st=6.4:d=0.8", at("sleepW", 0.0), 0.10))  # slow sleeping breath
for k in range(10): ev.append(("aevalsrc='0.15*sin(2*PI*4200*t)*lt(mod(t\\,0.05)\\,0.02)':d=0.25:s=44100", at("sleepW", 0.05) + 0.7 * k, 0.012))  # night crickets
for k, u in enumerate((0.15, 0.40, 0.65)): ev.append((NOISE("white", 0.3) + ",highpass=f=1800,volume='if(lt(mod(t\\,0.05)\\,0.008)\\,1\\,0.1)':eval=frame,afade=t=out:st=0.15:d=0.15", at("11", u), 0.08))  # piles, dries, crackles
ev.append(("aevalsrc='0.3*sin(2*PI*(700+500*t)*t)':d=0.2:s=44100,afade=t=out:st=0.12:d=0.08", at("whyday", 0.35), 0.05))   # puzzled blip
for u in (0.62, 0.70): ev.append(("aevalsrc='0.4*sin(2*PI*1200*t)*exp(-30*t)':d=0.2:s=44100", at("13t", u), 0.06))  # two holes: two pops
ev.append((NOISE("pink", 0.6) + ",bandpass=f=700:w=500,afade=t=in:d=0.1,afade=t=out:st=0.3:d=0.3", at("14t", 0.28), 0.10))   # finger drags the skin
ev.append((NOISE("pink", 0.8) + ",bandpass=f=1200:w=900,volume='0.3+0.7*t':eval=frame,afade=t=out:st=0.5:d=0.3", at("15t", 0.45), 0.10))   # gurgle: sucked in
ev.append((WET, at("15t", 0.53), 0.10))
ev.append((NOISE("pink", 3.0) + ",bandpass=f=900:w=600,volume='0.5+0.5*sin(2*PI*1.2*t)':eval=frame,afade=t=in:d=0.4,afade=t=out:st=2.4:d=0.6", at("15b", 0.05), 0.08))   # flowing down the tube
for k in range(5): ev.append((NOISE("brown", 0.35) + ",bandpass=f=550:w=400,afade=t=in:d=0.05,afade=t=out:st=0.15:d=0.2", at("cry", 0.03) + 0.6 * k, 0.12))  # sobs
ev.append(("aevalsrc='0.3*sin(2*PI*(900-500*t)*t)*exp(-6*t)':d=0.4:s=44100", at("cry", 0.8), 0.05))   # drip
ev.append((NOISE("brown", 4.4) + ",lowpass=f=300,volume='0.5+0.5*sin(2*PI*t/1.8)':eval=frame,afade=t=in:d=0.8,afade=t=out:st=3.6:d=0.8", at("sleepend", 0.0), 0.08))
ev.append(("aevalsrc='0.22*sin(2*PI*880*t)*sin(2*PI*4*t)':d=1.2:s=44100,afade=t=in:d=0.3,afade=t=out:st=0.8:d=0.4", at("sleepend", 0.30), 0.05))   # glow on the crust
for sh, a, b, *_ in SHOTS[1:]: ev.append((os.path.join(SX, "whoosh-short.mp3"), a - 0.10, 0.045))
sys.path.insert(0, os.path.join(R, "common")); import follow_card11 as FC
if EN: FC.english()
ev += [(p_, t__, v_ * 0.12) for t__, p_, v_ in FC.sfx(CIN, CTAP)]
ev = [e for e in ev if e[1] < DUR - 0.1]
inp = ["-i", f"{TMP}/voice.wav"]; fc = ""; labs = "[0:a]"
for j, (src, t0, g) in enumerate(ev):
    inp += (["-f", "lavfi", "-i", src] if not os.path.exists(src) else ["-i", src])
    ms = max(0, int(t0 * 1000)); fc += f"[{j + 1}:a]aformat=channel_layouts=mono,aresample=44100,volume={g},adelay={ms}|{ms}[e{j}];"; labs += f"[e{j}]"
fc += f"{labs}amix=inputs={len(ev) + 1}:duration=first:normalize=0,atrim=0:{DUR:.3f}[au]"
open(f"{TMP}/fc.txt", "w").write(fc)
subprocess.check_call(["ffmpeg", "-y", "-v", "error"] + inp + ["-filter_complex_script", f"{TMP}/fc.txt", "-map", "[au]", "-ar", "48000", f"{TMP}/raw.wav"])
def loud(f):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    return json.loads(o[o.rindex("{"):o.rindex("}") + 1])
J = loud(f"{TMP}/raw.wav"); gain = 0.0
for it in range(3):          # two-pass loudnorm, then trim the gain until the result reads -14.0
    lf = f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={J['input_i']}:measured_TP={J['input_tp']}:measured_LRA={J['input_lra']}:measured_thresh={J['input_thresh']}:offset={J['target_offset']}:linear=true"
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", f"{TMP}/raw.wav", "-af", lf + f",volume={2.6 + gain:.2f}dB,alimiter=limit=0.84:level=false", "-ar", "48000", f"{TMP}/mix.wav"])
    got = float(loud(f"{TMP}/mix.wav")["input_i"]); print("loudness", got)
    if abs(got + 14) < 0.15: break
    gain += (-14 - got)
# ---------------- captions, labels, overlays ----------------
WD = json.load(open(os.path.join(D, "words.json")))
caps = [[vt(a), vt(b), w] for a, b, w in WD if vt(a) < DUR]
if EN: caps = [[PL_[i] + (a - L["a"]), PL_[i] + (b - L["a"]), w] for i, L in enumerate(ENL) for a, b, w in L["words"]]
for i in range(len(caps)):
    nx = caps[i + 1][0] if i + 1 < len(caps) else caps[i][1] + 0.5; caps[i][1] = min(nx, caps[i][1] + 0.45)
KEY = ("לכלוך", "בפינה", "הפנימית?", "שהתייבשו.", "המוזר:", "היום.", "שכבות", "דמעות,", "שמן,", "וריר.", "אבק", "עור", "מצמוץ", "ישנים,", "למצמץ.",
       "נערם,", "מתייבש,", "לגוש.", "ביום?", "חורים", "מראה,", "שואב", "צינור", "האף.", "כשבוכים,", "לנזול.", "לאף.")
if EN: KEY = ("crust", "eyes?", "corner?", "dried", "tears.", "weird", "day", "three", "layers.", "Tears,", "oil,", "mucus.", "dust", "dead", "skin.", "blink", "sleep,", "blinking.",
              "piles", "dries", "hardens", "crust.", "day?", "two", "tiny", "holes.", "mirror,", "pumps", "tube,", "nose.", "crying", "runny", "never")
FLA = os.path.join(R, "popcorn", "rubik-la.ttf"); FNT = FLA if EN else FHE
ENLAB = {"הפינה הפנימית": "INNER CORNER", "דמעות שהתייבשו": "DRIED TEARS", "כל היום": "ALL DAY", "דמעות": "TEARS", "שמן": "OIL", "ריר": "MUCUS", "שלוש שכבות": "3 LAYERS",
         "אבק": "DUST", "עור מת": "DEAD SKIN", "אפס מצמוצים": "ZERO BLINKS", "נערם": "PILES UP", "מתייבש": "DRIES OUT", "מתקשה לגוש": "HARDENS", "שני חורים קטנטנים": "TWO TINY HOLES",
         "החור התחתון": "LOWER HOLE", "צינור הדמעות": "TEAR DUCT", "לא הגיע לאף": "NEVER MADE IT"}
YEL = (255, 217, 61, 255); WH = (255, 255, 255, 255); cache = {}
def word_layer(raw, size=124):
    t = re.sub(r"[.,?!:]+$", "", raw)
    if raw in cache: return cache[raw]
    f = ImageFont.truetype(FNT, size); bb = ImageDraw.Draw(Image.new("RGBA", (8, 8))).textbbox((0, 0), t, font=f, stroke_width=11)
    w_, h_ = bb[2] - bb[0] + 60, bb[3] - bb[1] + 60; col = YEL if raw in KEY else WH
    sh = Image.new("RGBA", (w_, h_), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((36 - bb[0], 40 - bb[1]), t, font=f, fill=(0, 0, 0, 150), stroke_width=11, stroke_fill=(0, 0, 0, 150)); sh = sh.filter(ImageFilter.GaussianBlur(9))
    im = Image.new("RGBA", (w_, h_), (0, 0, 0, 0)); ImageDraw.Draw(im).text((30 - bb[0], 30 - bb[1]), t, font=f, fill=col, stroke_width=11, stroke_fill=(12, 12, 12, 255))
    sh.alpha_composite(im); cache[raw] = sh; return sh
def label(t, ptr=True, size=70):
    if EN: t = ENLAB.get(t, t)
    if not EN and re.search(r"\d", t): return label_mixed(t, ptr, size)
    f = ImageFont.truetype(FNT, size); bb = ImageDraw.Draw(Image.new("RGBA", (8, 8))).textbbox((0, 0), t, font=f)
    w_, h_ = bb[2] - bb[0] + 64, bb[3] - bb[1] + 44; im = Image.new("RGBA", (w_, h_ + 34), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w_ - 1, h_), 26, fill=(12, 12, 12, 215), outline=YEL, width=5)
    if ptr: d.polygon([(w_ // 2 - 20, h_ - 2), (w_ // 2 + 20, h_ - 2), (w_ // 2, h_ + 30)], fill=YEL)
    d.text((32 - bb[0], 22 - bb[1]), t, font=f, fill=YEL); return im
def label_mixed(t, ptr, size):
    """Hebrew label with numbers: the Hebrew font has no digits, so each word gets its own font, laid out right to left"""
    fh, fl = ImageFont.truetype(FHE, size), ImageFont.truetype(FLA, size); dd = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    toks = [(w, fl if re.match(r"^[\d.,]+$", w) else fh) for w in t.split()]; sp = int(size * 0.28)
    bbs = [dd.textbbox((0, 0), w, font=f) for w, f in toks]; ws = [b[2] - b[0] for b in bbs]
    top = min(b[1] for b in bbs); bot = max(b[3] for b in bbs)
    w_ = sum(ws) + sp * (len(toks) - 1) + 64; h_ = bot - top + 44
    im = Image.new("RGBA", (w_, h_ + 34), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w_ - 1, h_), 26, fill=(12, 12, 12, 215), outline=YEL, width=5)
    if ptr: d.polygon([(w_ // 2 - 20, h_ - 2), (w_ // 2 + 20, h_ - 2), (w_ // 2, h_ + 30)], fill=YEL)
    x = w_ - 32
    for (w, f), b, ww in zip(toks, bbs, ws):
        x -= ww; d.text((x - b[0], 22 - top), w, font=f, fill=YEL); x -= sp
    return im
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def paste(fr, l, cx, cy, sc=1.0, al=1.0):
    if sc != 1.0: l = l.resize((max(1, int(l.width * sc)), max(1, int(l.height * sc))), Image.LANCZOS)
    if al < 1: l = l.copy(); l.putalpha(l.getchannel("A").point(lambda p: int(p * al)))
    fr.alpha_composite(l, (int(cx - l.width / 2), int(cy - l.height / 2)))
GRN = (64, 220, 120, 255); RED = (235, 50, 45, 255)
def qmark(size=150):
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size); im = Image.new("RGBA", (size, size + 40), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((size * 0.2, 0), "?", font=f, fill=GRN, stroke_width=8, stroke_fill=(10, 10, 10, 255)); return im
QM = qmark()
# labels: (text, t0, t1, position function of t)  positions come from the renders' own projection files or POS
def lay_pos(nm, sh):
    j = lab_json(sh, 0); ks = [k for k in j if k.startswith(nm + "_")]
    if not ks: return (540, 900)
    x, y = j[sorted(ks)[len(ks) // 2]]; return (x * W, y * H)
DUSTJ = {}
for _p in sorted(glob.glob("/tmp/full/dust_*.labels.json")): DUSTJ = json.load(open(_p))
def deb_pos(kind):
    def f(t):
        j = DUSTJ; ks = [k for k in j if k.startswith("deb") and k.endswith(kind)]
        if not ks: return (540, 900)
        x, y = j[ks[0]]; return (x * W, y * H - 90)
    return f
LABELS = [("הפינה הפנימית", 4.45, 5.3, lambda t: (CR[0], CR[1] - 190)),
          ("דמעות שהתייבשו", vt(5.96), vt(7.2), lambda t: (min(780, max(300, DRT(t)[0])), DRT(t)[1] - 150)),
          ("כל היום", vt(12.8), ST["day"][1], lambda t: P("clock", (700, 560))),
          ("דמעות", vt(20.0), ST["layB"][1], lambda t: P("lab_water", (402, 600))),
          ("שמן", vt(20.96), ST["layB"][1], lambda t: P("lab_oil", (256, 900))),
          ("ריר", vt(21.72), ST["layB"][1], lambda t: P("lab_mucus", (600, 1180))),
          ("שלוש שכבות", vt(18.4), min(ST["layA"][1], vt(20.0) - 0.05), lambda t: (540, 520)),
          ("אבק", vt(24.24), ST["dust"][1], deb_pos("dust")),
          ("עור מת", vt(24.76), ST["dust"][1], deb_pos("skin")),
          ("אפס מצמוצים", vt(31.72), ST["sleepC"][1], lambda t: (540, 560)),
          ("נערם", vt(33.92), vt(34.76), lambda t: P("crust11", (640, 700))),
          ("מתייבש", vt(34.76), vt(35.6), lambda t: P("crust11", (640, 700))),
          ("מתקשה לגוש", vt(35.6), ST["11"][1], lambda t: P("crust11", (640, 700))),
          ("שני חורים קטנטנים", vt(40.96), ST["13t"][1], lambda t: P("holes_lab", (540, 520))),
          ("החור התחתון", vt(45.12), ST["14t"][1], lambda t: P("lowhole_lab", (540, 1000))),
          ("צינור הדמעות", vt(50.48), ST["15b"][1], lambda t: P("duct", (700, 900))),
          ("לא הגיע לאף", vt(59.08), DUR - 1.0, lambda t: P("crustend_lab", (440, 820)))]
LAB = {t: label(t) for t, *_ in LABELS}
NPROF = os.environ.get("NPROF", ""); ENDL = (label(f"{NPROF} more videos like this on the profile" if EN else f"עוד {NPROF} סרטונים כאלה בפרופיל", ptr=False, size=64)) if NPROF else None
def chevrons(fr, t, a, b, p0, p1):
    """yellow arrows sliding from p0 to p1 (the blink wipes toward the inner corner)"""
    if not (a <= t < b): return
    d = ImageDraw.Draw(fr); dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; nx, ny = -uy, ux
    for k in range(3):
        u = ((t - a) * 0.9 + k / 3) % 1.0; x = p0[0] + dx * u; y = p0[1] + dy * u; al = int(255 * math.sin(math.pi * u))
        tip = (x + ux * 34, y + uy * 34)
        d.line([(x - ux * 10 + nx * 34, y - uy * 10 + ny * 34), tip, (x - ux * 10 - nx * 34, y - uy * 10 - ny * 34)], fill=YEL[:3] + (al,), width=16, joint="curve")
def ring(fr, t, t0, x, y, r=90):
    d = ImageDraw.Draw(fr); k = ease((t - t0) / 0.4); pul = 0.5 + 0.5 * math.sin((t - t0) * 6)
    d.arc((x - r, y - r, x + r, y + r), -90, -90 + 360 * k, fill=GRN[:3] + (int(200 + 55 * pul),), width=11)
def fx(fr, t):
    d = ImageDraw.Draw(fr)
    if 3.90 <= t < 5.30:
        k = ease((t - 3.90) / 0.45); r = 95
        d.arc((CR[0] - r, CR[1] - r, CR[0] + r, CR[1] + r), -90, -90 + 360 * k, fill=GRN, width=12)
        if t > 4.25: paste(fr, QM, CR[0] + r + 40, CR[1] - r - 20, 0.6 + 0.4 * ease((t - 4.25) / 0.18))
    if vt(7.36) <= t < 8.60:           # 'but not exactly': a red X stamps on the dried line
        k = ease((t - vt(7.36)) / 0.15); r = int(70 + 40 * (1 - k)); x, y = DRT(min(t, 8.5))
        for a_, b_ in (((x - r, y - r), (x + r, y + r)), ((x - r, y + r), (x + r, y - r))): d.line((a_, b_), fill=RED[:3] + (int(235 * k),), width=16)
    if 8.80 <= t < 10.4 and "pupil" in POS:
        n_ = POS["pupil"]; i_ = min(len(n_) - 1, int((t - 8.6) / 1.8 * len(n_))); px, py = n_[i_]
        g = Image.new("RGBA", (420, 420), (0, 0, 0, 0)); gd = ImageDraw.Draw(g); pul = 0.5 + 0.5 * math.sin((t - 8.80) * 7)
        for rr_ in range(200, 60, -10): gd.ellipse((210 - rr_, 210 - rr_, 210 + rr_, 210 + rr_), fill=(120, 255, 170, int(6 + 10 * pul)))
        g = g.filter(ImageFilter.GaussianBlur(14)); fr.alpha_composite(g, (int(px - 210), int(py - 210)))
        d.ellipse((px - 150, py - 150, px + 150, py + 150), outline=GRN[:3] + (int(140 + 100 * pul),), width=8)
    if vt(16.0) <= t < ST["dive"][1]: paste(fr, QM, 820, 420, 0.8 + 0.2 * ease((t - vt(16.0)) / 0.2))
    chevrons(fr, t, vt(27.3), ST["blink"][1], P("blink_from", (300, 820)), P("blink_to", (880, 860)))
    if vt(37.84) <= t < ST["whyday"][1]: paste(fr, QM, 840, 460, 0.7 + 0.3 * ease((t - vt(37.84)) / 0.2))
    for i, (x, y) in enumerate(POS.get("holes", [])):
        t0 = vt(40.96) + 0.25 * i
        if t0 <= t < ST["13t"][1]: ring(fr, t, t0, x, y, 70)
    if "lowhole" in POS and vt(45.12) <= t < ST["14t"][1]: ring(fr, t, vt(45.12), *POS["lowhole"], r=70)
    if "crustend" in POS and vt(58.32) <= t:
        for k, (x, y) in enumerate(POS["crustend"]): ring(fr, t, vt(58.32) + 0.2 * k, x, y, 75)
    return fr
def overlay(fr, t):
    fx(fr, t)
    for txt, a, b, pf in LABELS:
        if a <= t < b:
            x, y = pf(t); al = ease((t - a) / 0.15) * (1 - ease((t - (b - 0.15)) / 0.15))
            paste(fr, LAB[txt], x, y - 30 * (1 - ease((t - a) / 0.25)), 0.85 + 0.15 * ease((t - a) / 0.25), al)
    FC.draw(fr, t, CIN, CTAP)
    if ENDL and t >= DUR - 1.0: paste(fr, ENDL, 540, 1640, 0.9 + 0.1 * ease((t - DUR + 1.0) / 0.2), ease((t - DUR + 1.0) / 0.15))
    if FC.visible(t, CIN, CTAP): return fr
    for a, b, w in caps:
        if a <= t < b:
            k = (t - a) / 0.10; paste(fr, word_layer(w), 540, 1440, 0.90 + 0.10 * ease(k), min(1, 0.4 + 0.6 * ease(k))); break
    return fr
pr = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f"{TMP}/pic.mp4", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
pw = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-i", f"{TMP}/mix.wav",
    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{DUR:.3f}", OUTF], stdin=subprocess.PIPE)
n = 0; last = None
while True:
    buf = pr.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    last = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    pw.stdin.write(overlay(Image.fromarray(last).convert("RGBA"), n / FPS).convert("RGB").tobytes()); n += 1
while n < int(round(DUR * FPS)) and last is not None:
    pw.stdin.write(overlay(Image.fromarray(last).convert("RGBA"), n / FPS).convert("RGB").tobytes()); n += 1
pw.stdin.close(); pw.wait(); print("frames", n)
