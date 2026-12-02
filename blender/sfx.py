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
def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def nz(d): return rng.standard_normal(int(d * SR))
def click():            # soft mechanical click: filtered noise + tiny body knock
    n = int(0.05 * SR); t = np.arange(n) / SR
    x = bp(nz(0.05), 1500, 6000) * np.exp(-t * 110) * 0.9 + np.sin(2 * np.pi * 220 * t) * np.exp(-t * 70) * 0.3
    return x * 0.8
def tick(f=1800, d=0.025):
    n = int(0.018 * SR); t = np.arange(n) / SR
    return bp(nz(0.018), 2500, 7000) * np.exp(-t * 220) * 0.55
def whoosh(d=0.45):
    n = int(d * SR); x = bp(nz(d), 300, 3500); e = np.sin(np.linspace(0, np.pi, n)) ** 3
    return x / (np.abs(x).max() + 1e-9) * e * 0.5
def pop():
    n = int(0.1 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * (520 - 700 * t) * t) * np.exp(-t * 38) * 0.7
def riser(d):
    n = int(d * SR); x = bp(nz(d), 500, 5000); e = np.linspace(0.05, 1, n) ** 2.2
    return x / (np.abs(x).max() + 1e-9) * e * 0.45
def ding():
    n = int(1.2 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1318 * t) + 0.35 * np.sin(2 * np.pi * 2637 * t)) * np.exp(-t * 4.5) * 0.28
def chime():
    n = int(1.4 * SR); t = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * 3.5) for f in (784, 988, 1175)) * 0.16
def glass_clink():
    n = int(0.8 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 2960 * t) + 0.4 * np.sin(2 * np.pi * 4470 * t)) * np.exp(-t * 7) * 0.3
def thud():
    n = int(0.55 * SR); t = np.arange(n) / SR
    low = np.sin(2 * np.pi * (70 - 25 * t) * t) * np.exp(-t * 9)
    ring = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) * a for f, k, a in ((410, 16, 0.22), (980, 24, 0.12)))
    return (low + ring + bp(nz(0.55), 200, 2500) * np.exp(-t * 60) * 0.4) * 0.8
def pierce():
    n = int(0.1 * SR); t = np.arange(n) / SR
    return bp(nz(0.1), 1200, 6000) * np.exp(-t * 60) * 0.7
def swell(d, f=500):
    n = int(d * SR); x = bp(nz(d), 200, 1800)
    return x / (np.abs(x).max() + 1e-9) * np.sin(np.linspace(0, np.pi, n)) ** 2 * 0.22
def focus_whirr(d):
    n = int(d * SR); t = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(500 + 600 * (t / d)) / SR
    return np.sin(ph) * 0.07 * np.sin(np.linspace(0, np.pi, n))
def shutter_click():
    a = click(); b = np.zeros(int(0.08 * SR)); c = click() * 0.7
    return np.concatenate([a, b, c])
st = {n: a / FPS for b, n, a, k in S}
dur_of = {n: k / FPS for b, n, a, k in S}
for t0 in (1.0, st["dim"], st["swap"]): add(t0, whoosh(0.3), 0.6)            # yellow scan lines
add(st["wide"] + 0.15, pop(), 0.7)                               # box pops into view
add(st["pencil"] + 0.52 * dur_of["pencil"], pierce(), 0.9)        # pencil tip pierces the wall
add(st["pencil"] + 0.6 * dur_of["pencil"], swell(0.9), 0.5)       # light starts to glow through the hole
add(st["holeopen"] + 0.1, swell(1.2), 0.6)                        # light fills the open box
add(st["outside"] + 0.2, swell(1.6), 0.5)                         # rays crossing from the bike
add(st["lens"] + 0.6, glass_clink(), 0.7)                         # lens appears
add(st["lens"] + 0.9, focus_whirr(2.4), 0.8)                      # image sharpening
add(st["plate"] + 0.2, whoosh(0.5), 0.5)                          # plate starts to slide down
for i, tt in enumerate(np.linspace(st["plate"] + 0.4, st["plate"] + 3.6, 14)): add(tt, tick(1200 + 80 * i), 0.5)   # counter 1000 -> 1826
add(st["plate"] + 0.833 * dur_of["plate"], thud(), 0.8)           # plate lands in place
add(st["burn"] + 0.3, riser(1.5), 0.3)                            # image burns in
for c in (0.20, 0.55): add(st["shutter"] + c * dur_of["shutter"] - 0.05, shutter_click(), 0.9)   # two shutter openings
for tt in np.arange(st["film"] + 0.3, st["film"] + 3.2, 0.2): add(tt, tick(900, 0.02), 0.45)   # film ratchet
add(st["swap"] + 0.3, whoosh(0.5), 0.5)                           # film slides out
add(st["swap"] + 1.9, pop(), 0.5)                                 # sensor grid appears
for i, tt in enumerate(np.linspace(st["macro_grid"] + 0.2, st["macro_grid"] + 3.2, 45)): add(tt, tick(1500 + 40 * i, 0.015), 0.35)   # numbers counting
add(st["macro_grid"] + 0.2, riser(3.0), 0.35)
add(st["macro_color"] + 0.35, chime(), 0.7)                       # colours appear
add(st["shrink"] + 0.1, down_whoosh(0.7), 0.7)                    # shrinking
add(st["phone"] + 1.2, shutter_click(), 0.9); add(st["phone"] + 1.6, ding(), 0.4)   # phone takes a photo
ir_n = int(0.45 * SR); ir = rng.standard_normal(ir_n) * np.exp(-np.arange(ir_n) / SR * 9); ir[0] = 0
from numpy.fft import rfft, irfft
nfft = 1 << int(np.ceil(np.log2(len(buf) + ir_n)))
wet = irfft(rfft(buf, nfft) * rfft(ir, nfft), nfft)[:len(buf)]
wet = wet / (np.abs(wet).max() + 1e-9) * np.abs(buf).max()
buf = buf + 0.22 * wet
buf = bp(buf, 60, 11000)
buf = buf / max(1e-9, np.abs(buf).max()) * 0.6
import os
VOMOD = __import__('vo_en' if os.environ.get('EN') else 'vo')
vbuf = np.zeros(len(buf))
for idx, st0, txt, kw in VOMOD.VO:
    x = VOMOD.load(idx)
    if x is None: continue
    i0 = int(st0 * SR); x = x[: max(0, len(vbuf) - i0)]; vbuf[i0:i0 + len(x)] += x
if len(sys.argv) > 2:
    with wave.open(sys.argv[2], "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(vbuf, -1, 1) * 32767).astype("<i2").tobytes())
with wave.open(sys.argv[1], "w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((buf * 32767).astype("<i2").tobytes())
