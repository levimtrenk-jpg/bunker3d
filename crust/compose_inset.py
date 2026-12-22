# Zoom-box composite: real macro eye on top, a magnified textbook cut of the tear film in a box below,
# joined by dashed lines from a small square on the cornea. Labels are an overlay drawn here, never baked in
# the renders, so the English version only swaps the LABELS dict (LANG=en).
# usage: python3 compose_inset.py EYE.png SECTION.png STATE OUT.jpg [grow 0..1]
#   STATE: 5 (eye + marker only) | 6a (box opening, no labels) | 6b | 6c | 6 | 7a | 7b | 7
import sys, os, json, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

LANG = os.environ.get("LANG_UI", "he")
LABELS = {
    "he": {"oil": "שמן", "water": "דמעות", "mucus": "ריר", "cells": "פני העין", "dust": "אבק", "skin": "עור מת", "zoom": "x1000"},
    "en": {"oil": "OIL", "water": "TEARS", "mucus": "MUCUS", "cells": "EYE SURFACE", "dust": "DUST", "skin": "DEAD SKIN", "zoom": "x1000"},
}[LANG]
FONT = os.environ.get("FONT", "/tmp/rubik-he.ttf")
YEL = (255, 214, 0); W, H = 1080, 1920

def pill(d, xy, text, size=46, anchor="mm", font=None):
    f = ImageFont.truetype(font or FONT, size, layout_engine=ImageFont.Layout.RAQM)
    l, t, r, b = d.textbbox(xy, text, font=f, anchor=anchor); pad = 16
    d.rounded_rectangle((l - pad, t - pad * 0.7, r + pad, b + pad * 0.7), radius=(b - t) // 2 + pad, fill=(0, 0, 0, 230), outline=YEL, width=4)
    d.text(xy, text, font=f, fill=YEL, anchor=anchor); return (l - pad, t, r + pad, b)

def dashed(d, a, b, col=(255, 255, 255, 235), w=5, dash=22, gap=14):
    L = math.dist(a, b); n = int(L // (dash + gap)) + 1
    for i in range(n):
        s = i * (dash + gap) / L; e = min(1, (i * (dash + gap) + dash) / L)
        d.line((a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s, a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e), fill=col, width=w)

def main(eye_p, sec_p, state, out, grow=1.0):
    eye = Image.open(eye_p).convert("RGB").resize((W, H), Image.LANCZOS)
    lab_e = json.load(open(eye_p + ".labels.json"))
    mx, my = lab_e["marker"][0] * W, lab_e["marker"][1] * H
    base = eye.copy()
    if state != "5":   # soften and darken the face under the box so the box reads first
        blur = eye.filter(ImageFilter.GaussianBlur(6)); dark = Image.new("RGB", (W, H), (0, 0, 0))
        base = Image.blend(blur, dark, 0.35)
        top = eye.crop((0, 0, W, int(H * 0.40))); base.paste(top, (0, 0))
        mask = Image.linear_gradient("L").resize((W, 160))       # feather the seam
        base.paste(eye.crop((0, int(H * 0.40), W, int(H * 0.40) + 160)), (0, int(H * 0.40)), Image.eval(mask, lambda v: 255 - v))
    im = base.convert("RGBA"); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    m = 26     # marker square on the cornea
    d.rectangle((mx - m, my - m, mx + m, my + m), outline=(255, 255, 255, 255), width=5)
    if state == "5":     # tighter: the eye fills the frame, the square marks where we will zoom
        k = 1.35; cw, ch = W / k, H / k; ex, ey = lab_e["pupil"][0] * W, lab_e["pupil"][1] * H
        x0, y0 = (W - cw) / 2, (H - ch) / 2
        im = eye.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS).convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); X, Y, M = (mx - x0) * k, (my - y0) * k, int(m * k)
        d.rectangle((X - M, Y - M, X + M, Y + M), outline=(255, 255, 255, 255), width=7)
        im = Image.alpha_composite(im, ov); im.convert("RGB").save(out, quality=92); return
    S = int(900 * (0.25 + 0.75 * grow)); cx = W // 2; cy = int(H * 0.705 - (1 - grow) * 300)
    bx0, by0 = cx - S // 2, cy - S // 2
    dashed(d, (mx - m, my + m), (bx0, by0)); dashed(d, (mx + m, my + m), (bx0 + S, by0))
    sec = Image.open(sec_p).convert("RGB").resize((S, S), Image.LANCZOS)
    im = Image.alpha_composite(im, ov); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((bx0 + 10, by0 + 14, bx0 + S + 10, by0 + S + 14), fill=(0, 0, 0, 150))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(14)))
    im.paste(sec, (bx0, by0)); d.rectangle((bx0, by0, bx0 + S, by0 + S), outline=(255, 255, 255, 255), width=7)
    if state != "6a" and grow >= 0.99:
        lab = json.load(open(sec_p + ".labels.json"))
        P = lambda k: (bx0 + lab[k][0] * S, by0 + lab[k][1] * S)
        pill(d, (bx0 + S - 18, by0 + 18), LABELS["zoom"], size=34, anchor="rt", font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
        bands = {"6b": ["mucus", "cells"], "6c": ["water", "mucus"], "6": ["oil", "water", "mucus"],
                 "7a": [], "7b": ["water"], "7": ["mucus"]}[state]
        for k in bands:      # bracket on the right edge + pill, like a textbook figure
            yt, yb = P(k + "_top")[1], P(k + "_bot")[1]; xr = bx0 + S - 34
            if k == "oil": yt, yb = yt - 3, yb + 3
            d.line((xr, yt + 4, xr, yb - 4), fill=YEL, width=6); d.line((xr - 18, yt + 4, xr, yt + 4), fill=YEL, width=6); d.line((xr - 18, yb - 4, xr, yb - 4), fill=YEL, width=6)
            ty = (yt + yb) / 2 if k != "oil" else yt - 52
            pill(d, (xr - 30, ty), LABELS[k], anchor="rm")
        if state.startswith("7"):    # one label per debris kind, with a pointer line
            done = set()
            for key in sorted(k for k in lab if k.startswith("deb")):
                kind = key.split("_")[1]
                if kind in done: continue
                x, y = P(key)
                if not (bx0 + 120 < x < bx0 + S - 200): continue
                done.add(kind); ty = y - 150 if state != "7" else y - 210
                d.line((x, ty + 30, x, y - 30), fill=YEL, width=5); d.ellipse((x - 40, y - 40, x + 40, y + 40), outline=YEL, width=5)
                pill(d, (x, ty), LABELS[kind])
    im = Image.alpha_composite(im, ov); im.convert("RGB").save(out, quality=92)

if __name__ == "__main__":
    a = sys.argv; main(a[1], a[2], a[3], a[4], float(a[5]) if len(a) > 5 else 1.0)
