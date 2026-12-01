"""Synthesised sound effects only (no voice, no music bed). usage: sfx.py OUT.wav"""
import sys, wave
import numpy as np
import film2
SR = 48000
S, total = film2.starts(); FPS = film2.FPS
dur = total / FPS + 0.5
buf = np.zeros(int(SR * dur))
rng = np.random.default_rng(7)
def add(t, x, g=1.0):
    i = int(t * SR); x = x[: max(0, len(buf) - i)]; buf[i:i + len(x)] += x * g
def env(n, a=0.005, r=0.2):
    e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na); nr = max(1, int(r * SR)); e[-nr:] *= np.linspace(1, 0, nr); return e
def click():
    n = int(0.06 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 90) + 0.6 * rng.standard_normal(n) * np.exp(-t * 140)) * 0.8
def whoosh(d=0.45):
    n = int(d * SR); x = rng.standard_normal(n)
    k = np.cumsum(x); k -= np.convolve(k, np.ones(200) / 200, mode="same"); k /= np.abs(k).max() + 1e-9
    e = np.sin(np.linspace(0, np.pi, n)) ** 2
    return k * e * 0.55
def pop():
    n = int(0.09 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * (900 - 2500 * t) * t) * np.exp(-t * 45) * 0.9
def riser(d):
    n = int(d * SR); t = np.arange(n) / SR
    f = 300 * (1200 / 300) ** (t / d); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * 0.5 + 0.25 * np.sin(2 * ph)) * np.linspace(0.2, 1, n) * env(n, 0.02, 0.15) * 0.6
def ding():
    n = int(0.9 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1760 * t) + 0.6 * np.sin(2 * np.pi * 2637 * t)) * np.exp(-t * 5) * 0.5
def boom():
    n = int(0.7 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * (70 - 25 * t) * t) * np.exp(-t * 6) * 0.9
def tick(f=1800, d=0.025):
    n = int(d * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 160) * 0.6
def thud():
    n = int(0.6 * SR); t = np.arange(n) / SR
    low = np.sin(2 * np.pi * (95 - 40 * t) * t) * np.exp(-t * 9)
    ring = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) * a for f, k, a in ((620, 14, 0.35), (1430, 22, 0.2), (2310, 30, 0.12)))
    nz = rng.standard_normal(n) * np.exp(-t * 70) * 0.5
    return (low + ring + nz) * 0.9
def shutter_click():
    a = click(); b = np.zeros(int(0.09 * SR)); c = click() * 0.7
    return np.concatenate([a, b, c])
def pierce():
    n = int(0.12 * SR); t = np.arange(n) / SR
    return (rng.standard_normal(n) * np.exp(-t * 55) * 0.6 + np.sin(2 * np.pi * 3200 * t) * np.exp(-t * 120) * 0.3)
def swell(d, f=500):
    n = int(d * SR); x = rng.standard_normal(n)
    k = np.convolve(x, np.ones(40) / 40, mode="same"); k /= np.abs(k).max() + 1e-9
    return k * np.sin(np.linspace(0, np.pi, n)) ** 2 * 0.35
def focus_whirr(d):
    n = int(d * SR); t = np.arange(n) / SR
    f = 600 + 900 * (t / d); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * 0.18 * np.sin(np.linspace(0, np.pi, n))
def glass_clink():
    n = int(0.7 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 3520 * t) + 0.5 * np.sin(2 * np.pi * 5300 * t)) * np.exp(-t * 9) * 0.45
def chime():
    n = int(1.0 * SR); t = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * 4) for f in (1047, 1319, 1568)) * 0.22
def down_whoosh(d=0.6):
    w = whoosh(d); return w * np.linspace(1, 0.2, len(w))
st = {n: a / FPS for b, n, a, k in S}
# every sound is tied to something visible at that moment
for t0 in (1.0, 12.0, 36.0): add(t0, whoosh(0.3), 0.6)            # yellow scan lines
add(st["wide"] + 0.15, pop(), 0.7)                               # box pops into view
add(st["pencil"] + 1.04, pierce(), 0.9)                          # pencil tip pierces the wall (T=0.52)
add(st["pencil"] + 1.2, swell(0.9), 0.5)                          # light starts to glow through the hole
add(st["holeopen"] + 0.1, swell(1.2), 0.6)                        # light fills the open box
add(st["outside"] + 0.2, swell(1.6), 0.5)                         # rays crossing from the bike
add(st["lens"] + 0.5, glass_clink(), 0.7)                         # lens appears
add(st["lens"] + 0.8, focus_whirr(2.2), 0.8)                      # image sharpening
add(st["plate"] + 0.2, whoosh(0.5), 0.5)                          # plate starts to slide down
for i, tt in enumerate(np.linspace(18.7, 21.9, 14)): add(tt, tick(1200 + 80 * i), 0.5)   # counter 1000 -> 1826
add(st["plate"] + 4.6, thud(), 0.8)                               # plate lands in place
add(st["burn"] + 0.3, riser(1.5), 0.3)                            # image burns in
for c in (0.20, 0.55): add(st["shutter"] + c * 3.7 - 0.05, shutter_click(), 0.9)   # two shutter openings
for tt in np.arange(st["film"] + 0.3, st["film"] + 3.0, 0.2): add(tt, tick(900, 0.02), 0.45)   # film ratchet
add(st["swap"] + 0.2, whoosh(0.5), 0.5)                           # film slides out
add(st["swap"] + 1.9, thud(), 0.5)                                # board slots in
for i, tt in enumerate(np.linspace(st["macro_grid"] + 0.2, st["macro_grid"] + 2.6, 40)): add(tt, tick(1500 + 40 * i, 0.015), 0.35)   # numbers counting
add(st["macro_grid"] + 0.2, riser(2.4), 0.35)
add(st["macro_color"] + 0.35, chime(), 0.7)                       # colours appear
add(st["shrink"] + 0.1, down_whoosh(0.7), 0.7)                    # shrinking
add(st["phone"] + 1.2, shutter_click(), 0.9); add(st["phone"] + 1.6, ding(), 0.4)   # phone takes a photo
add(st["end"] + 0.25, pop(), 0.8)                                 # follow card
buf = buf / max(1e-9, np.abs(buf).max()) * 0.7
with wave.open(sys.argv[1], "w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((buf * 32767).astype("<i2").tobytes())
