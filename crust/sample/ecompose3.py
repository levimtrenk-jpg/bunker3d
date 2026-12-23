# Eye-crust compose v3 (real action shots: anim shots are native 30 fps, no interpolation):
# Eye-crust compose: per-shot frame sequences (12 fps) -> motion-interpolated 30 fps, one-word captions,
# black/yellow labels, quiet sound design, -14 LUFS / -1 dBTP.  usage: python3 ecompose.py FRAMES_DIR OUT.mp4 DUR
import json, subprocess, os, sys, re, glob, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(D))
FR, OUTF, DUR = sys.argv[1], sys.argv[2], float(sys.argv[3]); FPS = 30; W, H = 1080, 1920
TMP = "/tmp/ecomp"; os.makedirs(TMP, exist_ok=True)
FHE = os.path.join(R, "popcorn", "rubik-he.ttf")
SHOTS = [("1a", 0.0, 1.2), ("yawn", 1.2, 2.5), ("rub", 2.5, 3.3), ("openeye", 3.3, 5.3), ("drycheek", 5.3, 8.6), ("glance", 8.6, 10.4)]
NATIVE = ("yawn", "openeye", "rub", "drycheek", "glance")      # rendered at 30 fps: never motion-interpolate people (it warps them)
POS = json.load(open(os.environ["POSJSON"])) if os.environ.get("POSJSON") else {}
SHOTS = [s for s in SHOTS if s[1] < DUR]
CR = POS.get("crust", (640, 840)); DR = POS.get("drop", (525, 1020))
D0, D1 = POS.get("drop0", DR), POS.get("drop1", DR)     # the drop drifts across the frame with the camera: track it
def DRT(t):
    k = max(0.0, min(1.0, (t - 5.3 - 5 / 30) / (75 / 30))); return (D0[0] + (D1[0] - D0[0]) * k, D0[1] + (D1[1] - D0[1]) * k)
LABELS = [("הפינה הפנימית", 4.45, 5.3, CR[0], CR[1] - 190), ("דמעות שהתייבשו", 5.9, 7.35, DR[0], DR[1] - 150)]
KEY = ("לכלוך", "בפינה", "הפנימית?", "שהתייבשו.", "המוזר:")
# ---------------- picture: each shot interpolated on its own (no morphing across cuts) ----------------
GRADE = {"openeye": "eq=gamma=1.16:saturation=0.88,colorbalance=rs=-0.03:bs=0.03:rm=-0.02",      # match her skin tone across the face shots
         "glance": "eq=gamma=1.16:saturation=0.88,colorbalance=rs=-0.03:bs=0.03:rm=-0.02",
         "1a": "colorbalance=rh=0.05:gh=0.02:bh=-0.09"}                                             # the crust a touch more yellow, like real dried rheum
parts = []
for sh, a, b in SHOTS:
    o = f"{TMP}/{sh}.mp4"; n = len(glob.glob(f"{FR}/{sh}_*.png"))
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-framerate", f"{n / (b - a):.4f}", "-i", f"{FR}/{sh}_%03d.png",
        "-vf", f"scale={W}:{H}:flags=lanczos,{GRADE.get(sh, 'null')}," + ("" if sh in NATIVE else "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,") + "setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=2,fps=30",
        "-frames:v", str(int(round((b - a) * 30))), "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", o]); parts.append(o)
open(f"{TMP}/list.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{TMP}/list.txt", "-c", "copy", f"{TMP}/pic.mp4"])
# ---------------- sound ----------------
VO = os.path.join(D, "voice_v1.mp3"); HEAD = 0.12
NOISE = lambda col, d: f"anoisesrc=c={col}:d={d}:a=0.5:r=44100"
ev = []
ev.append((NOISE("brown", DUR) + ",lowpass=f=500,highpass=f=60", 0.0, 0.035))                       # quiet bedroom/room tone
ev.append(("aevalsrc='0.35*sin(2*PI*1900*t)*(0.55+0.45*sin(2*PI*28*t))*lt(mod(t\\,0.26)\\,0.18)':d=1.22:s=44100", 0.0, 0.10))   # alarm clock ringing (cut off by the cut)
ev.append((NOISE("pink", 0.7) + ",bandpass=f=1400:w=1200,afade=t=in:d=0.2,afade=t=out:st=0.4:d=0.3", 1.28, 0.06))        # stretch: sweater rustle
ev.append((NOISE("brown", 0.9) + ",bandpass=f=420:w=300,afade=t=in:d=0.25,afade=t=out:st=0.5:d=0.4", 1.55, 0.10))        # breathy yawn
ev.append((NOISE("pink", 0.35) + ",bandpass=f=2500:w=1800,afade=t=in:d=0.05,afade=t=out:st=0.12:d=0.2", 3.75, 0.10))     # sticky lids unstick
ev.append((NOISE("white", 0.45) + ",highpass=f=2200,volume='if(lt(mod(t\\,0.045)\\,0.007)\\,1\\,0.08)':eval=frame,afade=t=out:st=0.25:d=0.2", 4.12, 0.16))   # crust cracks and bits fall
ev.append((NOISE("brown", 0.9) + ",bandpass=f=900:w=700,volume='0.6+0.4*sin(2*PI*3*t)':eval=frame,afade=t=in:d=0.12,afade=t=out:st=0.6:d=0.3", 2.55, 0.22))  # knuckle rubbing skin
ev.append((NOISE("white", 2.0) + ",highpass=f=3500,lowpass=f=9000,afade=t=in:d=0.4,afade=t=out:st=1.4:d=0.6", 5.45, 0.035))   # the drop steams in the sun
ev.append(("aevalsrc='0.3*sin(2*PI*(500+900*t)*t)':d=0.18:s=44100,afade=t=out:st=0.1:d=0.08", 9.15, 0.05))   # eyes go wide: a quick rising blip
ev.append(("aevalsrc='0.4*sgn(sin(2*PI*150*t))':d=0.32:s=44100,lowpass=f=1400,afade=t=out:st=0.22:d=0.1", 7.40, 0.06))     # "not exactly" buzzer
for sh, a, b in SHOTS[1:]: ev.append((os.path.join(R, "sfxlib", "whoosh-short.mp3"), a - 0.10, 0.05))
ev.append(("aevalsrc='0.25*sin(2*PI*660*t)*sin(2*PI*5*t)':d=1.4:s=44100,afade=t=in:d=0.3,afade=t=out:st=1.0:d=0.4", 8.8, 0.05))  # "the weird part" shimmer
inp = ["-i", VO]; fc = f"[0:a]aformat=channel_layouts=mono,aresample=44100,adelay={int(HEAD*1000)}|{int(HEAD*1000)},apad,atrim=0:{DUR:.3f}[v];"; labs = "[v]"
for j, (src, at, g) in enumerate(ev):
    inp += (["-f", "lavfi", "-i", src] if not os.path.exists(src) else ["-i", src])
    ms = max(0, int(at * 1000)); fc += f"[{j + 1}:a]aformat=channel_layouts=mono,aresample=44100,volume={g},adelay={ms}|{ms}[e{j}];"; labs += f"[e{j}]"
fc += f"{labs}amix=inputs={len(ev) + 1}:duration=first:normalize=0,atrim=0:{DUR:.3f}[au]"
subprocess.check_call(["ffmpeg", "-y", "-v", "error"] + inp + ["-filter_complex", fc, "-map", "[au]", "-ar", "48000", f"{TMP}/raw.wav"])
o = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{TMP}/raw.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
J = json.loads(o[o.rindex("{"):o.rindex("}") + 1])
lf = f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={J['input_i']}:measured_TP={J['input_tp']}:measured_LRA={J['input_lra']}:measured_thresh={J['input_thresh']}:offset={J['target_offset']}:linear=true"
subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", f"{TMP}/raw.wav", "-af", lf + ",volume=2.6dB,alimiter=limit=0.84:level=false", "-ar", "48000", f"{TMP}/mix.wav"])
# ---------------- captions + labels ----------------
WD = json.load(open(os.path.join(D, "words.json")))
caps = []
for a, b, w in WD:
    if a + HEAD >= DUR: break
    caps.append([a + HEAD, b + HEAD, w])
for i in range(len(caps)):
    nx = caps[i + 1][0] if i + 1 < len(caps) else caps[i][1] + 0.5; caps[i][1] = min(nx, caps[i][1] + 0.45)
YEL = (255, 217, 61, 255); WH = (255, 255, 255, 255); cache = {}
def word_layer(raw, size=124):
    t = re.sub(r"[.,?!:]+$", "", raw)
    if raw in cache: return cache[raw]
    f = ImageFont.truetype(FHE, size); bb = ImageDraw.Draw(Image.new("RGBA", (8, 8))).textbbox((0, 0), t, font=f, stroke_width=11)
    w_, h_ = bb[2] - bb[0] + 60, bb[3] - bb[1] + 60; col = YEL if raw in KEY else WH
    sh = Image.new("RGBA", (w_, h_), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((36 - bb[0], 40 - bb[1]), t, font=f, fill=(0, 0, 0, 150), stroke_width=11, stroke_fill=(0, 0, 0, 150)); sh = sh.filter(ImageFilter.GaussianBlur(9))
    im = Image.new("RGBA", (w_, h_), (0, 0, 0, 0)); ImageDraw.Draw(im).text((30 - bb[0], 30 - bb[1]), t, font=f, fill=col, stroke_width=11, stroke_fill=(12, 12, 12, 255))
    sh.alpha_composite(im); cache[raw] = sh; return sh
def label(t):
    f = ImageFont.truetype(FHE, 70); bb = ImageDraw.Draw(Image.new("RGBA", (8, 8))).textbbox((0, 0), t, font=f)
    w_, h_ = bb[2] - bb[0] + 64, bb[3] - bb[1] + 44; im = Image.new("RGBA", (w_, h_ + 34), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w_ - 1, h_), 26, fill=(12, 12, 12, 215), outline=YEL, width=5)
    d.polygon([(w_ // 2 - 20, h_ - 2), (w_ // 2 + 20, h_ - 2), (w_ // 2, h_ + 30)], fill=YEL)
    d.text((32 - bb[0], 22 - bb[1]), t, font=f, fill=YEL); return im
LAB = {t: label(t) for t, *_ in LABELS}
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
def fx(fr, t):
    d = ImageDraw.Draw(fr)
    if 3.90 <= t < 5.30:           # green circle draws itself around the crust, then a question mark pops
        k = ease((t - 3.90) / 0.45); r = 95
        d.arc((CR[0] - r, CR[1] - r, CR[0] + r, CR[1] + r), -90, -90 + 360 * k, fill=GRN, width=12)
        if t > 4.25: paste(fr, QM, CR[0] + r + 40, CR[1] - r - 20, 0.6 + 0.4 * ease((t - 3.70) / 0.18))
    if 7.40 <= t < 8.60:           # "but not exactly": a red X stamps over the dried ring
        k = ease((t - 7.40) / 0.15); r = int(70 + 40 * (1 - k)); x, y = DRT(t)
        for a_, b_ in (((x - r, y - r), (x + r, y + r)), ((x - r, y + r), (x + r, y - r))): d.line((a_, b_), fill=RED[:3] + (int(235 * k),), width=16)
    if 8.80 <= t < 10.4 and "pupil" in POS:    # "the weird part": a soft pulsing glow on the pupil
        n_ = POS["pupil"]; i_ = min(len(n_) - 1, int((t - 8.6) / 1.8 * len(n_))); px, py = n_[i_]
        g = Image.new("RGBA", (420, 420), (0, 0, 0, 0)); gd = ImageDraw.Draw(g); pul = 0.5 + 0.5 * math.sin((t - 8.80) * 7)
        for rr_ in range(200, 60, -10): gd.ellipse((210 - rr_, 210 - rr_, 210 + rr_, 210 + rr_), fill=(120, 255, 170, int(6 + 10 * pul)))
        g = g.filter(ImageFilter.GaussianBlur(14)); fr.alpha_composite(g, (int(px - 210), int(py - 210)))
        d.ellipse((px - 150, py - 150, px + 150, py + 150), outline=GRN[:3] + (int(140 + 100 * pul),), width=8)
    return fr
def overlay(fr, t):
    fx(fr, t)
    for txt, a, b, x, y in LABELS:
        if txt == "דמעות שהתייבשו": x, y = DRT(t); y -= 150
        if a <= t < b:
            al = ease((t - a) / 0.15) * (1 - ease((t - (b - 0.15)) / 0.15)); paste(fr, LAB[txt], x, y - 30 * (1 - ease((t - a) / 0.25)), 0.85 + 0.15 * ease((t - a) / 0.25), al)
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
