# Eye-crust compose: per-shot frame sequences (12 fps) -> motion-interpolated 30 fps, one-word captions,
# black/yellow labels, quiet sound design, -14 LUFS / -1 dBTP.  usage: python3 ecompose.py FRAMES_DIR OUT.mp4 DUR
import json, subprocess, os, sys, re, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(D))
FR, OUTF, DUR = sys.argv[1], sys.argv[2], float(sys.argv[3]); FPS = 30; W, H = 1080, 1920
TMP = "/tmp/ecomp"; os.makedirs(TMP, exist_ok=True)
FHE = os.path.join(R, "popcorn", "rubik-he.ttf")
SHOTS = [("1a", 0.0, 1.5), ("1b", 1.5, 2.6), ("1c", 2.6, 4.0), ("2", 4.0, 5.3), ("3h", 5.3, 8.5), ("12", 8.5, 10.4)]
SHOTS = [s for s in SHOTS if s[1] < DUR]
LABELS = [("הפינה הפנימית", 4.10, 5.3, 660, 760), ("דמעות שהתייבשו", 6.0, 8.5, 500, 1120)]
KEY = ("לכלוך", "בפינה", "הפנימית?", "שהתייבשו.", "המוזר:")
# ---------------- picture: each shot interpolated on its own (no morphing across cuts) ----------------
GRADE = {"12": "eq=gamma=1.28:saturation=0.92:brightness=0.02,colorbalance=rs=0.04:bs=0.02"}   # the pupil zoom was lit darker: bring its skin to the woman's tone
parts = []
for sh, a, b in SHOTS:
    o = f"{TMP}/{sh}.mp4"; n = len(glob.glob(f"{FR}/{sh}_*.png"))
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-framerate", f"{n / (b - a):.4f}", "-i", f"{FR}/{sh}_%03d.png",
        "-vf", f"scale={W}:{H}:flags=lanczos,{GRADE.get(sh, 'null')},minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=2,fps=30",
        "-frames:v", str(int(round((b - a) * 30))), "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", o]); parts.append(o)
open(f"{TMP}/list.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{TMP}/list.txt", "-c", "copy", f"{TMP}/pic.mp4"])
# ---------------- sound ----------------
VO = os.path.join(D, "voice_v1.mp3"); HEAD = 0.12
NOISE = lambda col, d: f"anoisesrc=c={col}:d={d}:a=0.5:r=44100"
ev = []
ev.append((NOISE("brown", DUR) + ",lowpass=f=500,highpass=f=60", 0.0, 0.035))                       # quiet bedroom/room tone
ev.append((NOISE("pink", 0.35) + ",bandpass=f=2500:w=1800,afade=t=in:d=0.05,afade=t=out:st=0.12:d=0.2", 1.80, 0.10))
ev.append((NOISE("brown", 1.5) + ",bandpass=f=900:w=700,volume='0.6+0.4*sin(2*PI*2.5*t)':eval=frame,afade=t=in:d=0.15,afade=t=out:st=1.2:d=0.3", 2.65, 0.22))  # knuckle rubbing skin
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
subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", f"{TMP}/raw.wav", "-af", lf + ",volume=1.6dB,alimiter=limit=0.84:level=false", "-ar", "48000", f"{TMP}/mix.wav"])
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
def overlay(fr, t):
    for txt, a, b, x, y in LABELS:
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
