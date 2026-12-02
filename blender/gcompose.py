"""Final assembly for the gum short: frames -> grade + word captions + label pills + numbers
+ mini-map -> mp4 (video only, piped to ffmpeg).
usage: gcompose.py FRAMES_DIR OUT.mp4
"""
import sys, os, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, features
import gfilm
import gvo as VOMOD

FPS, STEP = gfilm.FPS, gfilm.STEP
W, H = 1080, 1920
RAQM = features.check("raqm")
try:
    from bidi.algorithm import get_display as _gd
except Exception:
    _gd = lambda x: x
fix = (lambda x: x) if RAQM else _gd

YEL = (255, 207, 51, 255)
RED = (228, 42, 46, 255)
GRN = (42, 196, 112, 255)
WHT = (255, 255, 255, 255)
INK = (18, 18, 20, 255)
PINKC = (242, 86, 136, 255)

FONTP = ["/tmp/Heebo.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
_fcache = {}


def font(sz):
    if sz in _fcache:
        return _fcache[sz]
    for p in FONTP:
        if os.path.exists(p):
            f = ImageFont.truetype(p, sz)
            try:
                f.set_variation_by_name("Black")
            except Exception:
                pass
            _fcache[sz] = f
            return f
    f = ImageFont.load_default()
    _fcache[sz] = f
    return f


def tdraw(txt, sz, fill, stroke=0, sfill=(0, 0, 0, 255), rtl=True):
    f = font(sz)
    t = fix(txt) if rtl else txt
    tmp = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    l, tp, r, b = tmp.textbbox((0, 0), t, font=f, stroke_width=stroke)
    im = Image.new("RGBA", (r - l + 2 * stroke + 10, b - tp + 2 * stroke + 10), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((5 + stroke - l, 5 + stroke - tp), t, font=f, fill=fill,
                            stroke_width=stroke, stroke_fill=sfill)
    return im


def pill(txt, sz, bg, fg=INK, pad=(34, 16), radius=28, rot=0.0, rtl=True):
    ch = tdraw(txt, sz, fg, rtl=rtl)
    p = Image.new("RGBA", (ch.width + 2 * pad[0], ch.height + 2 * pad[1]), (0, 0, 0, 0))
    ImageDraw.Draw(p).rounded_rectangle((0, 0, p.width - 1, p.height - 1), radius=radius, fill=bg)
    p.alpha_composite(ch, (pad[0], pad[1]))
    return p.rotate(rot, expand=True, resample=Image.BICUBIC) if rot else p


def paste_c(base, im, cx, cy, scale=1.0, alpha=1.0, rot=0):
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    if rot:
        im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    if alpha < 1.0:
        a = im.getchannel("A").point(lambda v: int(v * alpha))
        im = im.copy()
        im.putalpha(a)
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


# ------------------------------------------------------------------ timeline
S, TOTAL = gfilm.starts()
# windows keyed by the shot key ("class", "slice", ...)
seg_t, scene_t, _acc = {}, {}, 0
for _sc, _n, _k, _m in gfilm.SEGS:
    t0, t1 = _acc / FPS, (_acc + _k) / FPS
    seg_t[_m] = (t0, t1)
    scene_t[_sc] = (scene_t[_sc][0], t1) if _sc in scene_t else (t0, t1)
    _acc += _k

ease = lambda u: u * u * (3 - 2 * u)
clamp = lambda v, a=0.0, b=1.0: max(a, min(b, v))


def u_of(name, t):
    a, b = seg_t[name]
    return clamp((t - a) / max(1e-6, b - a))


def words_timed(t0, t1, text, key):
    raw = text.split()
    ws = [w.strip(".,:?") for w in raw]
    wts = [len(w) + 3 + (3 if r[-1] in ".,:?" else 0) for w, r in zip(ws, raw)]
    tot = sum(wts)
    out, t = [], t0
    for w, wt in zip(ws, wts):
        d = (t1 - t0) * wt / tot
        out.append((t, t + d, w, w == key))
        t += d
    return out


CAPS = []
for idx, st0, txt, kw in VOMOD.VO:
    x = VOMOD.load(idx)
    if x is None:
        s0, s1 = 0.0, 2.5
    else:
        s0, s1 = VOMOD.span(x)
    CAPS += words_timed(st0, st0 + (s1 - s0) + 0.05, txt, kw)

# label pills: shot -> (text, screen x, screen y, window inside the shot)
LABELS = {
    "stretch":   ("בסיס סינטטי", W // 2, 470, (0.22, 1.0)),
    "stomach":   ("קיבה", 300, 560, (0.10, 1.0)),
    "intestine": ("מעיים", 300, 990, (0.10, 1.0)),
    "jam":       ("חסימה", W // 2, 470, (0.30, 1.0)),
    "pile":      ("הרבה מסטיק, שוב ושוב", W // 2, 470, (0.25, 1.0)),
    "mud":       ("דנמרק, לפני 5,700 שנה", W // 2, 470, (0.30, 1.0)),
    "dna":       ("כנראה", 740, 760, (0.70, 1.0)),
}
ACID_LABEL = ("חומצה", 760, 690, (0.25, 1.0))


# ------------------------------------------------------------------ mini-map
def minimap(dot_s, lit=True):
    """small body silhouette with the gum's position as a dot. dot_s: 0 = mouth, 1 = exit"""
    m = Image.new("RGBA", (150, 250), (0, 0, 0, 0))
    d = ImageDraw.Draw(m)
    d.rounded_rectangle((6, 6, 144, 244), radius=30, fill=(12, 18, 30, 150))
    body = (120, 140, 166, 255)
    d.ellipse((56, 28, 94, 66), fill=body)                      # head
    d.rounded_rectangle((44, 72, 106, 176), radius=28, fill=body)  # torso
    d.rounded_rectangle((56, 172, 70, 222), radius=7, fill=body)   # legs
    d.rounded_rectangle((80, 172, 94, 222), radius=7, fill=body)
    if lit:
        path = [(75, 60), (75, 92), (68, 112), (86, 126), (60, 140), (88, 154), (66, 166), (78, 176)]
        k = clamp(dot_s) * (len(path) - 1)
        i = int(k)
        f = k - i
        p0 = path[i]
        p1 = path[min(i + 1, len(path) - 1)]
        x = p0[0] + (p1[0] - p0[0]) * f
        y = p0[1] + (p1[1] - p0[1]) * f
        d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=(242, 86, 136, 90))
        d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=PINKC)
    return m


MAP_S = {"slice": (0.02, 0.14), "stomach": (0.16, 0.26), "intestine": (0.30, 0.92), "jam": (0.62, 0.70)}
_mapcache = {}


def minimap_cached(s):
    k = round(s, 2)
    if k not in _mapcache:
        _mapcache[k] = minimap(k)
        if len(_mapcache) > 160:
            _mapcache.clear()
    return _mapcache[k]


# ------------------------------------------------------------------ overlay
_bottom = Image.new("RGBA", (W, H), (0, 0, 0, 0))
_bp = _bottom.load()
for _y in range(int(H * 0.60), H):
    _a = int(110 * min(1.0, (_y - H * 0.60) / (H * 0.20)))
    for _x in range(W):
        _bp[_x, _y] = (0, 0, 0, _a)

_cache = {}


def word_img(w, key, sz):
    k = (w, key, sz)
    if k not in _cache:
        if key:
            _cache[k] = pill(w, sz, YEL, INK, (46, 18), 30, rot=3)
        else:
            _cache[k] = tdraw(w, sz, WHT, stroke=max(6, sz // 9))
    return _cache[k]


def big(txt, sz, fill, stroke=12, rtl=True):
    k = ("B", txt, sz, fill, stroke, rtl)
    if k not in _cache:
        _cache[k] = tdraw(txt, sz, fill, stroke=stroke, rtl=rtl)
    return _cache[k]


def pill_cached(key, *a, **kw):
    if key not in _cache:
        _cache[key] = pill(*a, **kw)
    return _cache[key]


def pop(u, over=0.34):
    """scale that overshoots then settles"""
    if u <= 0:
        return 0.0
    if u >= 1:
        return 1.0
    return 1 + over * math.sin(math.pi * u) * (1 - u) ** 0.5 if u > 0.45 else ease(u / 0.45) * (1 + over)


def overlay(frame_i, name, shot):
    t = frame_i / FPS
    ov = _bottom.copy()
    d = ImageDraw.Draw(ov)

    # ---- scene 1: the myth slams in
    if shot == "class":
        u = u_of("class", t)
        if u > 0.52:
            k = clamp((u - 0.52) / 0.10)
            sc = 2.2 - 1.2 * ease(k) + (0.05 * math.sin(k * 40) if k > 0.9 else 0)
            im = big("7 שנים", 190, RED, 14)
            paste_c(ov, im, W / 2, 640, sc, min(1.0, k * 2.2), rot=-5)
            if k > 0.95:
                q = pill_cached("myth", "מיתוס", 54, RED, WHT)
                paste_c(ov, q, W / 2, 790, 1.0, clamp((u - 0.62) / 0.08))

    # ---- scene 5: the clock runs to 40
    if shot == "intestine":
        u = u_of("intestine", t)
        hrs = int(40 * ease(clamp(u / 0.88)))
        im = big("%d שעות" % hrs, 120, YEL, 10)
        paste_c(ov, im, W / 2, 610, 1.0, clamp(u / 0.06))

    # ---- scene 6: 40 inflates, 7 years struck out
    if shot == "numbers":
        u = u_of("numbers", t)
        g = big("40 שעות", 180, GRN, 13)
        paste_c(ov, g, W / 2, 560, pop(clamp(u / 0.42)), 1.0)
        if u > 0.44:
            k = clamp((u - 0.44) / 0.30)
            r = big("7 שנים", 120, RED, 10)
            paste_c(ov, r, W / 2, 790, 1.0, 0.85)
            x0, x1 = W / 2 - r.width / 2 - 20, W / 2 + r.width / 2 + 20
            d.line((x0, 790, x0 + (x1 - x0) * ease(k), 790), fill=RED, width=14)

    # ---- scene 7: warning
    if shot == "pile":
        u = u_of("pile", t)
        if u > 0.30:
            k = clamp((u - 0.30) / 0.14)
            s_ = 150 * (0.6 + 0.4 * ease(k))
            cx, cy = W / 2, 660
            pts = [(cx, cy - s_ * 0.52), (cx - s_ * 0.56, cy + s_ * 0.40), (cx + s_ * 0.56, cy + s_ * 0.40)]
            d.polygon(pts, fill=(228, 42, 46, int(235 * k)), outline=WHT, width=8)
            ex = big("!", 92, WHT, 0)
            paste_c(ov, ex, cx, cy + s_ * 0.10, 1.0, k)

    # ---- scene 9: the green tick
    if shot == "shrug":
        u = u_of("shrug", t)
        if u > 0.34:
            k = ease(clamp((u - 0.34) / 0.22))
            cx, cy, s_ = W / 2, 600, 130
            d.ellipse((cx - s_, cy - s_, cx + s_, cy + s_), fill=(42, 196, 112, int(230 * k)))
            a = (cx - s_ * 0.42, cy + s_ * 0.02)
            b = (cx - s_ * 0.10, cy + s_ * 0.36)
            c = (cx + s_ * 0.46, cy - s_ * 0.34)
            k1 = clamp(k * 2)
            d.line([a, (a[0] + (b[0] - a[0]) * k1, a[1] + (b[1] - a[1]) * k1)], fill=WHT, width=22)
            if k > 0.5:
                k2 = clamp((k - 0.5) * 2)
                d.line([b, (b[0] + (c[0] - b[0]) * k2, b[1] + (c[1] - b[1]) * k2)], fill=WHT, width=22)

    # ---- scene 10b: the years pile up
    if shot == "lapse":
        u = u_of("lapse", t)
        n = int(5700 * ease(clamp(u / 0.86)))
        im = big("{:,}".format(n), 170, YEL, 12, rtl=False)
        paste_c(ov, im, W / 2, 580, 1.0, clamp(u / 0.06))
        ys = big("שנה", 76, WHT, 7)
        paste_c(ov, ys, W / 2, 712, 1.0, clamp(u / 0.06))

    # ---- scene 10d: 5,700 against two days
    if shot == "split":
        u = u_of("split", t)
        a = big("5,700 שנה", 112, YEL, 10)
        paste_c(ov, a, W / 2, 430, pop(clamp(u / 0.30)), 1.0)
        if u > 0.26:
            b = big("יומיים", 150, GRN, 12)
            paste_c(ov, b, W / 2, 1245, pop(clamp((u - 0.26) / 0.30)), 1.0)

    # ---- scene 11: the end card
    if shot == "endcard":
        u = u_of("endcard", t)
        k = ease(clamp(u / 0.22))
        card = pill_cached("end", "שלח את זה למי שעדיין מפחד", 72, (18, 20, 26, 236), WHT, (52, 34), 40)
        paste_c(ov, card, W / 2, 1150, 0.86 + 0.14 * k, k)

    # ---- label pills
    lab = LABELS.get(shot)
    if lab:
        txt, lx, ly, (w0, w1) = lab
        u = u_of(shot, t)
        if w0 <= u <= w1:
            al = min(clamp((u - w0) / 0.07), clamp((w1 - u) / 0.07) if w1 < 1 else 1.0)
            p = pill_cached("L" + shot, txt, 46, YEL, INK, (30, 14), 24)
            paste_c(ov, p, lx, ly, 1.0, al)
    if shot == "stomach":
        txt, lx, ly, (w0, w1) = ACID_LABEL
        u = u_of("stomach", t)
        if u >= w0:
            p = pill_cached("Lacid", txt, 40, (178, 206, 48, 240), INK, (26, 12), 22)
            paste_c(ov, p, lx, ly, 1.0, clamp((u - w0) / 0.08))

    # ---- mini-map on the inside shots
    if shot in MAP_S:
        a, b = MAP_S[shot]
        u = u_of(shot, t)
        paste_c(ov, minimap_cached(a + (b - a) * u), W - 115, 320, 1.0, 0.95)

    # ---- word-by-word caption
    for (a, b, w, key) in CAPS:
        if a <= t < b:
            sz = 140 if len(w) <= 5 else (118 if len(w) <= 8 else 96)
            im = word_img(w, key, sz)
            age = (t - a) * FPS
            p = min(1.0, age / 4.0)
            sc = 1.0 + 0.32 * (1 - p) ** 2
            paste_c(ov, im, W / 2, 1430, sc, min(1.0, age / 2.2))
            break
    return ov


if __name__ == "__main__":
    fd, out = sys.argv[1], sys.argv[2]
    n = int(os.environ.get("LIMIT", gfilm.TOTAL))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", "%dx%d" % (W, H), "-framerate", str(FPS), "-i", "-",
           "-vf", "colorchannelmixer=rr=1.05:bb=0.96,eq=contrast=1.10:saturation=1.10,vignette=PI/5",
           "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
           "-pix_fmt", "yuv420p", out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    last, cache_img = None, None
    for i in range(n):
        name, shot, _t, _g = gfilm.locate(i)
        src = i - i % STEP
        if src != last:
            p = os.path.join(fd, "f_%04d.png" % src)
            cache_img = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS).filter(
                ImageFilter.UnsharpMask(radius=2, percent=55, threshold=2))
            last = src
        fr = cache_img.convert("RGBA")
        fr.alpha_composite(overlay(i, name, shot))
        pr.stdin.write(fr.convert("RGB").tobytes())
    pr.stdin.close()
    pr.wait()
    sys.exit(pr.returncode)
