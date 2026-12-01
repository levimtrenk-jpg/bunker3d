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
BEATS = ["קח קופסת קרטון, חורר בה חור קטן אחד. זהו — יש לך תמונה.",
 "האור מהאופניים נכנס דרך החור ומצייר אותן על הקיר שבפנים. הפוך.",
 "קוראים לזה קמרה אובסקורה — חדר חשוך. אבל התמונה עמומה. אז מוסיפים עדשה.",
 "היא אוספת הרבה יותר אור — ועכשיו זה חד.",
 "ב-1826 מישהו שם לוח מתכת עם ציפוי שמתקשה באור. התמונה נשארה — התמונה הראשונה בהיסטוריה.",
 "רק שזה לקח שעות ארוכות. אז מוסיפים תריס, וגליל פילם.",
 "מחליפים את הפילם ברשת של מיליוני דליים קטנטנים. כל אחד סופר אור והופך אותו למספר.",
 "מעליהם פילטרים — אדום, ירוק וכחול — ופתאום למספרים יש צבע.",
 "מכווצים הכול לגודל של כיס. מזל טוב — בנית מצלמה. מקרטון."]
HOOK = "בונים מצלמה. מקרטון."
KEYS = {0: "חור", 1: "הפוך", 2: "עדשה", 3: "חד", 4: "1826", 5: "תריס", 6: "דליים", 7: "צבע", 8: "מזל טוב"}
LABELS = {"wide": "קופסת קרטון", "pencil": "מנקבים חור", "side": "האור נכנס דרך החור", "image": "התמונה על הקיר — הפוכה", "lens": "מוסיפים עדשה", "sharp": "עכשיו התמונה חדה", "plateA": "1826 · הצילום הראשון", "shutA": "תריס", "shutB": "סרט צילום", "senA": "חיישן", "colA": "פילטרים: אדום · ירוק · כחול", "phone": "מצלמה!"}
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
def pages(words, times_t0, t1):
    """split into pages of 2-4 words; time proportional to characters"""
    P, i = [], 0
    while i < len(words):
        n = 3 if len(words) - i != 4 else 2
        if len(words) - i == 1 and P: P[-1].append(words[i]); break
        P.append(words[i:i + n]); i += n
    wts = [sum(len(w) + 2 for w in p) for p in P]; tot = sum(wts); out = []; t = times_t0
    for p, w in zip(P, wts):
        d = (t1 - times_t0) * w / tot; out.append((t, t + d, p)); t += d
    return out
S, total = film2.starts()
beat_t0, beat_t1 = {}, {}
for b, n, a, k in S:
    beat_t0.setdefault(b, a / FPS); beat_t1[b] = (a + k) / FPS
seg_t = {n: (a / FPS, (a + k) / FPS) for b, n, a, k in S}
CAPS = []
for b in range(1, 10):
    CAPS += pages(BEATS[b - 1].replace("—", "").split(), beat_t0[b] + 0.05, beat_t1[b] - 0.15)
CAPS.insert(0, (0.0, beat_t1[0], HOOK.split()))
def keyword(page, b):
    k = KEYS.get(b)
    for w in page:
        if k and w.strip(".,!?").replace("ב-", "") in (k, k.split()[0]): return w
    cand = [w for w in page if len(w.strip(".,")) >= 5]
    return max(cand, key=len) if cand else None
def beat_of(t):
    for b in beat_t0:
        if beat_t0[b] <= t < beat_t1[b] + 1e-6: return b
    return 9
def counter(t):
    if "plateA" in seg_t:
        a, _ = seg_t["plateA"]
        if a + 0.3 <= t <= a + 2.7:
            u = min(1.0, (t - a - 0.3) / 1.3); return "{:d}".format(int(1000 + 826 * (1 - (1 - u) ** 3)))
    a, _ = seg_t["senA"]
    if a + 0.3 <= t <= a + 4.2:
        u = min(1.0, (t - a - 0.3) / 2.4); return "{:,}".format(int(12_000_000 * (1 - (1 - u) ** 3)))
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
def overlay(frame_i):
    t = frame_i / FPS
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # captions: word by word, RTL, pop-in (5 frames, 3-frame stagger)
    for (a, b_, page) in CAPS:
        if a <= t < b_:
            b = beat_of(t); kw = keyword(page, b)
            sz = 92
            while True:
                ims = [word_img(w, w == kw, sz) for w in page]
                gap = 22; tw = sum(i.width for i in ims) + gap * (len(ims) - 1)
                if tw <= 940 or sz <= 50: break
                sz -= 8
            x = W / 2 + tw / 2
            for j, (w, im) in enumerate(zip(page, ims)):
                age = (t - a) * FPS - j * 3
                if age < 0: x -= im.width + gap; continue
                p = min(1.0, age / 5.0); sc = 1.0 + 0.35 * (1 - p) ** 2; al = min(1.0, age / 3.0)
                paste_c(ov, im, x - im.width / 2, 1380, sc, al)
                x -= im.width + gap
            break
    # label chip (top)
    for n, lab in LABELS.items():
        a, b_ = seg_t[n]
        if a <= t < b_ + (2.0 if n in ("plateA", "shutA", "senA", "colA") else 0):
            ch = fcache.get(("L", lab)) or tdraw(lab, 46, (20, 20, 20, 255))
            fcache[("L", lab)] = ch
            pill = Image.new("RGBA", (ch.width + 48, ch.height + 22), (0, 0, 0, 0))
            ImageDraw.Draw(pill).rounded_rectangle((0, 0, pill.width - 1, pill.height - 1), radius=24, fill=(255, 207, 51, 235)); pill.alpha_composite(ch, (24, 11))
            al = min(1.0, (t - a) * FPS / 5) if t < b_ else max(0.0, 1 - (t - b_) / 0.3)
            paste_c(ov, pill, W / 2, 270, 1.0, max(0.0, al)); break
    c = counter(t)
    if c:
        paste_c(ov, tdraw(c, 130, (255, 207, 51, 255), stroke=10), W / 2, 520)
    mk = fcache.get("mark") or tdraw("מחוץ לקופסה", 38, (255, 255, 255, 255), stroke=4)
    fcache["mark"] = mk; paste_c(ov, mk, W - 60 - mk.width / 2 - 100, 200, 1.0, 0.7)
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
