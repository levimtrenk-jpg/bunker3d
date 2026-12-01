"""Final assembly: frames (every STEP-th rendered) -> grade + word-by-word captions + labels + counters -> mp4 (video only, piped).
usage: compose.py FRAMES_DIR OUT.mp4"""
import sys, os, subprocess, textwrap
import numpy as np
from PIL import Image, ImageDraw, ImageFont, features
import film2
FPS, STEP = film2.FPS, film2.STEP
RAQM = features.check("raqm")
try:
    from bidi.algorithm import get_display as _gd
except Exception:
    _gd = lambda x: x
fix = (lambda x: x) if RAQM else _gd
W, H = 1080, 1920
PH = [  # (start, end, text, keyword) -- windows follow the reference video's phrase timing
 (0.3, 3.4, "קח קופסת קרטון, חורר בה חור קטן אחד, ויש לך תמונה", "חור"),
 (3.6, 9.7, "האור מהאופניים בחוץ נכנס דרך החור ומצייר אותן על הקיר שבפנים. הפוך", "הפוך"),
 (10.0, 14.2, "זו קמרה אובסקורה. אבל התמונה עמומה ומטושטשת. אז מוסיפים עדשה", "עדשה"),
 (14.6, 17.6, "היא אוספת עוד אור, והתמונה חדה", "חדה"),
 (18.0, 22.8, "ב-1826 מישהו שם לוח מתכת מצופה בזפת רגישה לאור בצד האחורי", "1826"),
 (23.4, 25.6, "האור מקשיח אותה, והתמונה נשארת", "נשארת"),
 (25.8, 27.2, "התמונה הראשונה אי פעם", "הראשונה"),
 (27.4, 29.0, "זה לקח שעות", "שעות"),
 (29.2, 34.0, "מוסיפים תריס, כדי שאור ייכנס רק לרגע, וגליל פילם, כדי לצלם תמונה אחרי תמונה", "תריס"),
 (34.3, 37.0, "אחר כך מחליפים את הפילם ברשת של דליי אור זעירים", "דליי"),
 (37.5, 40.9, "כל אחד סופר את האור שפוגע בו והופך אותו למספר", "למספר"),
 (41.2, 44.6, "מניחים מעליהם פילטרים אדום, ירוק וכחול, ועכשיו למספרים יש צבע", "צבע"),
 (45.0, 49.4, "מכווצים הכול לגודל כיס, ומזל טוב, בנית מצלמה", "מזל"),
]
FONTP = ["/tmp/Heebo.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
def font(sz):
    for p in FONTP:
        if os.path.exists(p):
            f = ImageFont.truetype(p, sz)
            try: f.set_variation_by_name("Black")
            except Exception: pass
            return f
    return ImageFont.load_default()
def tdraw(txt, sz, fill, stroke=0, sfill=(0, 0, 0, 255)):
    f = font(sz); t = fix(txt)
    tmp = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    l, tp, r, b = tmp.textbbox((0, 0), t, font=f, stroke_width=stroke)
    im = Image.new("RGBA", (r - l + 2 * stroke + 8, b - tp + 2 * stroke + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 + stroke - l, 4 + stroke - tp), t, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)
    return im
def paste_c(base, im, cx, cy, scale=1.0, alpha=1.0, rot=0):
    if scale != 1.0: im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    if alpha < 1.0:
        a = im.getchannel("A").point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def words_timed(t0, t1, text, key):
    ws = [w.strip(".,") for w in text.split()]
    wts = [len(w) + 3 for w in ws]; tot = sum(wts); out = []; t = t0
    for w, wt in zip(ws, wts):
        d = (t1 - t0) * wt / tot; out.append((t, t + d, w, w == key)); t += d
    return out
S, total = film2.starts()
beat_t0, beat_t1 = {}, {}
for b, n, a, k in S:
    beat_t0.setdefault(b, a / FPS); beat_t1[b] = (a + k) / FPS
seg_t = {n: (a / FPS, (a + k) / FPS) for b, n, a, k in S}
CAPS = []
for t0, t1, tx, kw in PH: CAPS += words_timed(t0, t1, tx, kw)
def counter(t):
    if 18.6 <= t <= 22.0:
        u = min(1.0, (t - 18.6) / 1.6); return "{:d}".format(int(1000 + 826 * (1 - (1 - u) ** 3)))
    a, _ = seg_t["macro_grid"]
    if a + 0.2 <= t <= a + 3.4:
        u = min(1.0, (t - a - 0.2) / 2.4); return "{:,}".format(int(12_000_000 * (1 - (1 - u) ** 3)))
    return None
fcache = {}
def word_img(w, key, sz=92):
    k = (w, key, sz)
    if k in fcache: return fcache[k]
    if key:
        im = tdraw(w, sz, (20, 20, 20, 255))
        pill = Image.new("RGBA", (im.width + 56, im.height + 24), (0, 0, 0, 0))
        ImageDraw.Draw(pill).rounded_rectangle((0, 0, pill.width - 1, pill.height - 1), radius=26, fill=(255, 207, 51, 255))
        pill.alpha_composite(im, (28, 12)); out = pill.rotate(3, expand=True, resample=Image.BICUBIC)
    else:
        out = tdraw(w, sz, (255, 255, 255, 255), stroke=max(5, sz // 10))
    fcache[k] = out; return out
SCANS = (1.0, 12.0, 36.0)
LABELS = {"outside": "האור נכנס דרך החור", "inside": "התמונה על הקיר — הפוכה", "lens": "עדשה", "plate": "1826 · הצילום הראשון", "shutter": "תריס", "film": "גליל פילם", "swap": "חיישן", "macro_grid": "דליי אור שסופרים", "macro_color": "פילטרים: אדום · ירוק · כחול", "phone": "מצלמה!"}
def overlay(frame_i):
    t = frame_i / FPS
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for (a, b_, w, key) in CAPS:
        if a <= t < b_:
            sz = 150 if len(w) <= 6 else 120
            im = word_img(w, key, sz)
            age = (t - a) * FPS; p = min(1.0, age / 4.0); sc = 1.0 + 0.30 * (1 - p) ** 2; al = min(1.0, age / 2.0)
            paste_c(ov, im, W / 2, 1400, sc, al); break
    for n, lab in LABELS.items():
        a, b_ = seg_t[n]
        if a <= t < b_:
            ch = fcache.get(("L", lab)) or tdraw(lab, 46, (20, 20, 20, 255)); fcache[("L", lab)] = ch
            pill = Image.new("RGBA", (ch.width + 48, ch.height + 22), (0, 0, 0, 0))
            ImageDraw.Draw(pill).rounded_rectangle((0, 0, pill.width - 1, pill.height - 1), radius=24, fill=(255, 207, 51, 235)); pill.alpha_composite(ch, (24, 11))
            al = min(1.0, (t - a) * FPS / 5) if t < b_ - 0.3 else max(0.0, (b_ - t) / 0.3)
            paste_c(ov, pill, W / 2, 270, 1.0, max(0.0, al)); break
    c = counter(t)
    if c: paste_c(ov, tdraw(c, 130, (255, 207, 51, 255), stroke=10), W / 2, 560)
    for s0 in SCANS:
        if s0 <= t < s0 + 0.28:
            y = int(H * (t - s0) / 0.28); d.rectangle((0, max(0, y - 5), W, y + 5), fill=(255, 207, 51, 255))
            if y - 5 > 0: d.rectangle((0, max(0, y - 60), W, y - 5), fill=(255, 207, 51, 50))
    es = film2.TOTAL / FPS - 2.7
    if t >= es:
        u = min(1.0, (t - es) / 0.4); ov.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(150 * u))))
        pill = tdraw("✓ עוקב", 90, (20, 20, 20, 255)); pl = Image.new("RGBA", (pill.width + 90, pill.height + 40), (0, 0, 0, 0))
        ImageDraw.Draw(pl).rounded_rectangle((0, 0, pl.width - 1, pl.height - 1), radius=44, fill=(255, 207, 51, 255)); pl.alpha_composite(pill, (45, 20))
        paste_c(ov, pl, W / 2, 900, 1.0 + 0.25 * (1 - min(1, (t - es) / 0.3)) ** 2, u)
        paste_c(ov, tdraw("לבנייה הבאה", 80, (255, 255, 255, 255), stroke=7), W / 2, 1060, 1.0, u)
    mk = fcache.get("mark") or tdraw("מחוץ לקופסה", 38, (255, 255, 255, 255), stroke=4)
    fcache["mark"] = mk; paste_c(ov, mk, W - 160 - mk.width / 2, 200, 1.0, 0.7)
    return ov
if __name__ == "__main__":
    fd, out = sys.argv[1], sys.argv[2]
    n = int(os.environ.get("LIMIT", film2.TOTAL))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-framerate", str(FPS), "-i", "-",
           "-vf", "colorchannelmixer=rr=1.07:bb=0.91,eq=contrast=1.12:saturation=1.08,vignette=PI/5", "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    last, cache_img = None, None
    for i in range(n):
        src = i - i % STEP
        if src != last:
            p = os.path.join(fd, "f_%04d.png" % src)
            cache_img = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS); last = src
        fr = cache_img.convert("RGBA"); fr.alpha_composite(overlay(i))
        pr.stdin.write(fr.convert("RGB").tobytes())
    pr.stdin.close(); pr.wait()
    sys.exit(pr.returncode)
