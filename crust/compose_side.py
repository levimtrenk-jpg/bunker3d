# Overlay for the half-cut side shots (side5 .. side7). Labels/markers drawn here, never in the render.
# usage: LANG_UI=he|en python3 compose_side.py RENDER.png STATE OUT.jpg   (STATE: 5 6a 6b 6c 6 7a 7b 7)
import sys, os, json
from PIL import Image, ImageDraw
from compose_inset import pill, LABELS, YEL

def main(src, state, out):
    im = Image.open(src).convert("RGB").resize((1080, 1920), Image.LANCZOS).convert("RGBA")
    W, H = im.size; lab = json.load(open(src + ".labels.json")); P = lambda k: (lab[k][0] * W, lab[k][1] * H)
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    if state in ("5", "6a"):          # white square where the camera is about to dive in
        x, y = P("apex"); m = 34 if state == "5" else 70
        d.rectangle((x - m, y - m, x + m, y + m), outline=(255, 255, 255, 255), width=6)
    else:
        bands = {"6b": ["mucus", "cells"], "6c": ["water", "mucus"], "6": ["oil", "water", "mucus"],
                 "7a": [], "7b": ["water"], "7": ["mucus"]}[state]
        for i, k in enumerate(bands):
            key = "%s_%.2f" % (k, (0.14, 0.10, 0.18)[i % 3])
            if key in lab: pill(d, P(key), LABELS[k], size=50)
        if state.startswith("7"):
            done = set()
            for key in sorted(k for k in lab if k.startswith("deb")):
                kind = key.split("_")[1]
                x, y = P(key)
                if kind in done or not (0 < x < W - 140 and 260 < y < H - 200): continue
                if (kind == "dust" and y > H * 0.48) or (kind == "skin" and y < H * 0.52): continue
                done.add(kind); r = 70; x = max(x, 40)
                d.ellipse((x - r, y - r, x + r, y + r), outline=YEL, width=6)
                ty = y + 190 if kind == "skin" else y - 190
                d.line((x, y + (r if ty > y else -r), x, ty + (-30 if ty > y else 30)), fill=YEL, width=6)
                px = max(x, 150); d.line((x, ty, px, ty), fill=YEL, width=6); pill(d, (px, ty), LABELS[kind], size=50)
    Image.alpha_composite(im, ov).convert("RGB").save(out, quality=92)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
