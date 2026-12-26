#!/usr/bin/env python3
"""קאבר קבוע לערוץ the.dan.studio.
שימוש: make_cover.py FRAME OUT.jpg "שורה עליונה|שורה תחתונה" [--video IN.mp4 --out-video OUT.mp4]
FRAME = jpg/png או וידאו (ואז --t שניות). השורה השנייה צהובה. 1080x1920, טקסט בתוך אזור הגריד 3:4."""
import sys, os, argparse, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__))
F900 = os.path.join(D, "fonts", "Rubik-900-he-latin.ttf")
W, H = 1080, 1920
GRID_TOP, GRID_BOT = 240, 1680          # מה שהגריד באינסטגרם מראה (3:4 מהמרכז)
PANEL = (7, 58, 40)                      # ירוק כהה של הרקע
BLUE = (36, 72, 200)                     # כחול רויאל של דן
YEL = (255, 207, 51)
CY = 1400                                # מרכז הכותרת: שליש תחתון של אזור הגריד

def fnt(s): return ImageFont.truetype(F900, s, layout_engine=ImageFont.Layout.RAQM)

def load_frame(src, t):
    if src.lower().endswith((".mp4", ".mov", ".mkv")):
        tmp = tempfile.mktemp(suffix=".png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", src, "-frames:v", "1", tmp], check=True)
        src = tmp
    im = Image.open(src).convert("RGB")
    r = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    x0, y0 = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((x0, y0, x0 + W, y0 + H))

def cover(im, title, cy=None):
    cy = cy or CY
    lines = [l.strip() for l in title.split("|") if l.strip()][:2]
    d = ImageDraw.Draw(im)
    sizes = []
    for l in lines:
        s = 150
        while s > 80 and d.textbbox((0, 0), l, font=fnt(s))[2] > W - 190: s -= 4
        sizes.append(s)
    s = min(sizes); sizes = [s] * len(lines)   # אותו גודל לשתי השורות = אחידות
    gap = 18; hs = [d.textbbox((0, 0), l, font=fnt(s)) for l in lines]
    th = sum(b[3] - b[1] for b in hs) + gap * (len(lines) - 1)
    pad = 54; top = cy - th / 2 - pad; bot = cy + th / 2 + pad
    # צל רך + פאנל מעוגל + פס כחול עליון
    sh = Image.new("L", (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle((50, top + 14, W - 50, bot + 22), 46, fill=150)
    im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(22)))
    pl = Image.new("L", (W, H), 0); ImageDraw.Draw(pl).rounded_rectangle((44, top, W - 44, bot), 44, fill=238)
    im.paste(PANEL, (0, 0), pl)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((W / 2 - 130, top - 11, W / 2 + 130, top + 11), 11, fill=BLUE)
    y = cy - th / 2
    for i, (l, b) in enumerate(zip(lines, hs)):
        x = (W - (b[2] - b[0])) / 2 - b[0]
        d.text((x + 5, y - b[1] + 7), l, font=fnt(s), fill=(0, 0, 0))
        d.text((x, y - b[1]), l, font=fnt(s), fill=(255, 255, 255) if (i == 0 and len(lines) > 1) else YEL)
        y += (b[3] - b[1]) + gap
    assert GRID_TOP < top and bot < GRID_BOT, "הכותרת יוצאת מאזור הגריד"
    return im

def save(im, out):
    q = 92
    while True:
        im.save(out, quality=q, optimize=True, progressive=True)
        if os.path.getsize(out) <= 1_000_000 or q < 60: break
        q -= 4

def append_to_video(cover_jpg, vin, vout):
    """מוסיף את הקאבר כ-3 פריימים אחרונים (0.1 ש') כדי שאפשר יהיה לבחור אותו ב-Buffer (thumbnailOffset)."""
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", vin], capture_output=True, text=True).stdout.strip()
    n, dd = p.split("/"); fps = float(n) / float(dd)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", vin], capture_output=True, text=True).stdout)
    tail = 3 / fps
    fc = (f"[1:v]scale=1080:1920,setsar=1,fps={fps},format=yuv420p,trim=duration={tail}[c];"
          f"[0:v]scale=1080:1920,setsar=1,format=yuv420p[v];[v][c]concat=n=2:v=1:a=0[vv];"
          f"[0:a]apad=pad_dur={tail}[aa]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vin, "-loop", "1", "-i", cover_jpg, "-filter_complex", fc,
                    "-map", "[vv]", "-map", "[aa]", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", vout], check=True)
    off = int((dur + tail / 2) * 1000)
    print("thumbnailOffset_ms", off)
    return off

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("frame"); a.add_argument("out"); a.add_argument("title")
    a.add_argument("--t", type=float, default=1.0); a.add_argument("--cy", type=int, help="מרכז הכותרת בפיקסלים, 1150-1480"); a.add_argument("--video"); a.add_argument("--out-video")
    o = a.parse_args()
    im = cover(load_frame(o.frame, o.t), o.title, o.cy); save(im, o.out); print(o.out, os.path.getsize(o.out))
    if o.video and o.out_video: append_to_video(o.out, o.video, o.out_video)
