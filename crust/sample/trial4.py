# IG trial version of the eye-crust video: a different opening (the two tiny holes in the corner of the eye), then the full video.
# usage: python3 trial4.py FRAMES MAIN.mp4 POS.json OUT.mp4
import json, subprocess, os, sys, re, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(D))
FR, MAIN, POSF, OUTF = sys.argv[1:5]; POS = json.load(open(POSF)); W, H = 1080, 1920; TMP = "/tmp/trial4"; os.makedirs(TMP, exist_ok=True)
FHE = os.path.join(R, "popcorn", "rubik-he.ttf"); TEMPO = 1.18; CUT = 4.40; DUR = round(CUT / TEMPO + 0.12, 2)
WD = [[a / TEMPO, b / TEMPO, w] for a, b, w in json.load(open(os.path.join(D, "trial_words.json")))]
subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(D, "trial_hook_raw.mp3"), "-af", f"atrim=0:{CUT},atempo={TEMPO},apad,atrim=0:{DUR}", "-ar", "48000", "-ac", "1", f"{TMP}/v.wav"])
ev = [("anoisesrc=c=brown:d=%s:a=0.5:r=48000,lowpass=f=500,highpass=f=60" % DUR, 0.0, 0.03)]
for k, t in enumerate((WD[6][0], WD[6][0] + 0.25)): ev.append(("aevalsrc='0.4*sin(2*PI*1200*t)*exp(-30*t)':d=0.2:s=48000", t, 0.06))
inp = ["-i", f"{TMP}/v.wav"]; fc = ""; labs = "[0:a]"
for j, (src, t0, g) in enumerate(ev):
    inp += ["-f", "lavfi", "-i", src]; ms = int(t0 * 1000); fc += f"[{j+1}:a]aformat=channel_layouts=mono,aresample=48000,volume={g},adelay={ms}|{ms}[e{j}];"; labs += f"[e{j}]"
fc += f"{labs}amix=inputs={len(ev)+1}:duration=first:normalize=0[au]"
subprocess.check_call(["ffmpeg", "-y", "-v", "error"] + inp + ["-filter_complex", fc, "-map", "[au]", "-ar", "48000", f"{TMP}/raw.wav"])
o = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{TMP}/raw.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
J = json.loads(o[o.rindex("{"):o.rindex("}") + 1])
subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", f"{TMP}/raw.wav", "-af", f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={J['input_i']}:measured_TP={J['input_tp']}:measured_LRA={J['input_lra']}:measured_thresh={J['input_thresh']}:offset={J['target_offset']}:linear=true,alimiter=limit=0.84:level=false", "-ar", "48000", f"{TMP}/mix.wav"])
n = len([f for f in os.listdir(FR) if re.match(r"13t_\d{3}\.png$", f)])
subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-framerate", f"{n / DUR:.4f}", "-i", f"{FR}/13t_%03d.png", "-vf",
    f"scale={W}:{H}:flags=lanczos,eq=gamma=1.12:saturation=0.86,colorbalance=rm=0.03:bm=0.015,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,tpad=stop_mode=clone:stop_duration=2,fps=30",
    "-frames:v", str(int(round(DUR * 30))), "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", f"{TMP}/pic.mp4"])
YEL = (255, 217, 61, 255); WH = (255, 255, 255, 255); GRN = (64, 220, 120, 255)
KEY = ("חורים", "קטנטנים.", "בפינה")
def word_layer(raw, size=124):
    t = re.sub(r"[.,?!:]+$", "", raw); f = ImageFont.truetype(FHE, size); bb = ImageDraw.Draw(Image.new("RGBA", (8, 8))).textbbox((0, 0), t, font=f, stroke_width=11)
    w_, h_ = bb[2] - bb[0] + 60, bb[3] - bb[1] + 60
    sh = Image.new("RGBA", (w_, h_), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((36 - bb[0], 40 - bb[1]), t, font=f, fill=(0, 0, 0, 150), stroke_width=11, stroke_fill=(0, 0, 0, 150)); sh = sh.filter(ImageFilter.GaussianBlur(9))
    im = Image.new("RGBA", (w_, h_), (0, 0, 0, 0)); ImageDraw.Draw(im).text((30 - bb[0], 30 - bb[1]), t, font=f, fill=YEL if raw in KEY else WH, stroke_width=11, stroke_fill=(12, 12, 12, 255))
    sh.alpha_composite(im); return sh
def label(t, size=70):
    f = ImageFont.truetype(FHE, size); bb = ImageDraw.Draw(Image.new("RGBA", (8, 8))).textbbox((0, 0), t, font=f)
    w_, h_ = bb[2] - bb[0] + 64, bb[3] - bb[1] + 44; im = Image.new("RGBA", (w_, h_ + 34), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w_ - 1, h_), 26, fill=(12, 12, 12, 215), outline=YEL, width=5); d.polygon([(w_ // 2 - 20, h_ - 2), (w_ // 2 + 20, h_ - 2), (w_ // 2, h_ + 30)], fill=YEL)
    d.text((32 - bb[0], 22 - bb[1]), t, font=f, fill=YEL); return im
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def paste(fr, l, cx, cy, sc=1.0, al=1.0):
    if sc != 1.0: l = l.resize((max(1, int(l.width * sc)), max(1, int(l.height * sc))), Image.LANCZOS)
    if al < 1: l = l.copy(); l.putalpha(l.getchannel("A").point(lambda p: int(p * al)))
    fr.alpha_composite(l, (int(cx - l.width / 2), int(cy - l.height / 2)))
WL = {w: word_layer(w) for _, _, w in WD}; LB = label("שני חורים קטנטנים")
def overlay(fr, t):
    d = ImageDraw.Draw(fr); t0 = WD[6][0]
    for i, (x, y) in enumerate(POS["holes"]):
        a = t0 + 0.25 * i
        if t >= a:
            k = ease((t - a) / 0.4); pul = 0.5 + 0.5 * math.sin((t - a) * 6)
            d.arc((x - 70, y - 70, x + 70, y + 70), -90, -90 + 360 * k, fill=GRN[:3] + (int(200 + 55 * pul),), width=11)
    if t >= t0: x, y = POS["holes_lab"]; paste(fr, LB, x, y - 30 * (1 - ease((t - t0) / 0.25)), 0.85 + 0.15 * ease((t - t0) / 0.25), ease((t - t0) / 0.15))
    for i, (a, b, w) in enumerate(WD):
        nb = WD[i + 1][0] if i + 1 < len(WD) else DUR
        if a <= t < nb: k = (t - a) / 0.10; paste(fr, WL[w], 540, 1440, 0.90 + 0.10 * ease(k), min(1, 0.4 + 0.6 * ease(k))); break
    return fr
pr = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f"{TMP}/pic.mp4", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
pw = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-i", f"{TMP}/mix.wav",
    "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{DUR:.3f}", f"{TMP}/intro.mp4"], stdin=subprocess.PIPE)
i = 0
while True:
    buf = pr.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    pw.stdin.write(overlay(Image.fromarray(np.frombuffer(buf, np.uint8).reshape(H, W, 3)).convert("RGBA"), i / 30).convert("RGB").tobytes()); i += 1
pw.stdin.close(); pw.wait()
subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", f"{TMP}/intro.mp4", "-i", MAIN, "-filter_complex", "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]",
    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUTF])
print("trial", DUR, "+ main")
