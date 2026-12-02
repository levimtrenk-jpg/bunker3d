"""Synthesised sound effects for the gum short, plus the voice track.
usage: gsfx.py OUT_SFX.wav [OUT_VOICE.wav]
Effects land on visible events only, and sit in the gaps around the words.
"""
import sys, wave
import numpy as np
import gfilm
import gvo as VOMOD

SR = 48000
S, total = gfilm.starts()
FPS = gfilm.FPS
dur = total / FPS + 0.6
buf = np.zeros(int(SR * dur))
rng = np.random.default_rng(11)
# key the cues by the shot key ("class", "slice", ...), not the scene label
_acc = 0
st, dr = {}, {}
for _sc, _n, _k, _m in gfilm.SEGS:
    st[_m] = _acc / FPS
    dr[_m] = _k / FPS
    _acc += _k


def add(t, x, g=1.0):
    i = int(t * SR)
    if i < 0:
        x, i = x[-i:], 0
    x = x[: max(0, len(buf) - i)]
    buf[i:i + len(x)] += x * g


def nz(d):
    return rng.standard_normal(int(d * SR))


def bp(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))


def env(n, a=0.005, r=0.2):
    e = np.ones(n)
    na = max(1, int(a * SR))
    e[:na] = np.linspace(0, 1, na)
    nr = max(1, int(r * SR))
    e[-nr:] *= np.linspace(1, 0, nr)
    return e


def whoosh(d=0.45, lo=300, hi=3500):
    n = int(d * SR)
    x = bp(nz(d), lo, hi)
    return x / (np.abs(x).max() + 1e-9) * np.sin(np.linspace(0, np.pi, n)) ** 3 * 0.5


def pop(f=520):
    n = int(0.1 * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * (f - 700 * t) * t) * np.exp(-t * 38) * 0.7


def tick(d=0.018):
    n = int(d * SR)
    t = np.arange(n) / SR
    return bp(nz(d), 2500, 7000) * np.exp(-t * 220) * 0.55


def thud():
    n = int(0.55 * SR)
    t = np.arange(n) / SR
    low = np.sin(2 * np.pi * (70 - 25 * t) * t) * np.exp(-t * 9)
    ring = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) * a for f, k, a in ((410, 16, 0.22), (980, 24, 0.12)))
    return (low + ring + bp(nz(0.55), 200, 2500) * np.exp(-t * 60) * 0.4) * 0.8


def boom():
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * (62 - 22 * t) * t) * np.exp(-t * 5.5) * 0.95


def riser(d):
    n = int(d * SR)
    x = bp(nz(d), 500, 5000)
    return x / (np.abs(x).max() + 1e-9) * np.linspace(0.05, 1, n) ** 2.2 * 0.45


def chime():
    n = int(1.4 * SR)
    t = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * 3.5) for f in (784, 988, 1175)) * 0.16


def ding():
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1318 * t) + 0.35 * np.sin(2 * np.pi * 2637 * t)) * np.exp(-t * 4.5) * 0.28


def gulp():
    """a swallow: two soft descending blips with a wet edge"""
    out = []
    for f, g in ((330, 1.0), (240, 0.8)):
        n = int(0.13 * SR)
        t = np.arange(n) / SR
        x = np.sin(2 * np.pi * (f - 420 * t) * t) * np.exp(-t * 26)
        x += bp(nz(0.13), 400, 2200) * np.exp(-t * 40) * 0.25
        out.append(x * 0.55 * g)
        out.append(np.zeros(int(0.055 * SR)))
    return np.concatenate(out)


def stretch_rub(d=1.1):
    """rubbery stretch: a pitch-rising filtered tone with a creak"""
    n = int(d * SR)
    t = np.arange(n) / SR
    f = 180 * (3.1 ** (t / d))
    ph = 2 * np.pi * np.cumsum(f) / SR
    creak = np.sin(ph) * 0.35 + np.sin(2 * ph) * 0.12
    creak *= 0.6 + 0.4 * np.sin(2 * np.pi * 11 * t)
    return creak * np.sin(np.linspace(0, np.pi, n)) ** 1.5 * 0.33


def fizz(d=2.0):
    """acid: fine bubbles"""
    n = int(d * SR)
    out = np.zeros(n)
    for _ in range(int(d * 26)):
        i = rng.integers(0, max(1, n - 2000))
        m = int(rng.integers(300, 1400))
        t = np.arange(m) / SR
        f = rng.uniform(700, 2600)
        out[i:i + m] += np.sin(2 * np.pi * f * t) * np.exp(-t * 90) * rng.uniform(0.12, 0.35)
    return out * 0.45


def squelch(d=0.5):
    """wet, soft movement through the gut"""
    n = int(d * SR)
    t = np.arange(n) / SR
    x = bp(nz(d), 150, 1400)
    x = x / (np.abs(x).max() + 1e-9)
    wob = 0.6 + 0.4 * np.sin(2 * np.pi * 3.5 * t)
    return x * wob * np.sin(np.linspace(0, np.pi, n)) ** 2 * 0.38


def splat():
    """the lump hits the mud"""
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    low = np.sin(2 * np.pi * (120 - 70 * t) * t) * np.exp(-t * 18)
    wet = bp(nz(0.45), 200, 2600) * np.exp(-t * 26)
    return (low * 0.8 + wet * 0.7) * 0.85


def scrape(d=0.34):
    n = int(d * SR)
    t = np.arange(n) / SR
    return bp(nz(d), 900, 4200) * (0.4 + 0.6 * t / d) * np.exp(-t * 3) * 0.5


def shimmer(d=1.6):
    n = int(d * SR)
    t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) for f in (1568, 2093, 2637, 3136))
    return x * np.sin(np.linspace(0, np.pi, n)) ** 2 * 0.055


def low_drone(d, f=58):
    n = int(d * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 1.5 * t)) * env(n, 0.5, 0.8) * 0.16


# ------------------------------------------------------------------ the cues
# 1 classroom: the swallow, then the myth slams in
add(st["class"] + 0.30 * dr["class"], gulp(), 0.9)
add(st["class"] + 0.52 * dr["class"], thud(), 1.0)
add(st["class"] + 0.52 * dr["class"], boom(), 0.55)
# 2 the slice
add(st["slice"] + 0.05, whoosh(0.34, 600, 7000), 0.85)
add(st["slice"] + 0.22, riser(0.5), 0.35)
# 3 stretching the gum
add(st["stretch"] + 0.25, stretch_rub(1.5), 1.0)
# 4 acid at work
add(st["stomach"] + 0.10, fizz(dr["stomach"] - 0.2), 0.8)
add(st["stomach"] + 0.35, squelch(0.5), 0.35)
# 5 the trip through the gut, with the clock
add(st["intestine"] + 0.05, squelch(1.0), 0.5)
add(st["intestine"] + 2.60, squelch(0.9), 0.45)
add(st["intestine"] + 4.60, squelch(0.9), 0.45)
for i in range(16):
    add(st["intestine"] + 0.40 + i * 0.33, tick(), 0.40)
# 6 the two numbers
add(st["numbers"] + 0.12, pop(620), 0.9)
add(st["numbers"] + 0.12, ding(), 0.45)
add(st["numbers"] + 0.44 * dr["numbers"], scrape(0.40), 0.75)
# 7 the heap, then the warning
for i in range(5):
    add(st["pile"] + 0.15 + i * 0.13, pop(430 + 40 * i), 0.5)
add(st["pile"] + 0.30 * dr["pile"], low_drone(1.6, 62), 1.0)
add(st["pile"] + 0.30 * dr["pile"], thud(), 0.5)
# 8 the blockage
add(st["jam"] + 0.20, squelch(0.7), 0.45)
add(st["jam"] + 0.30 * dr["jam"], thud(), 0.7)
add(st["jam"] + 0.30 * dr["jam"], low_drone(2.4, 55), 0.9)
add(st["jam"] + 0.74 * dr["jam"], pop(360), 0.4)
# 9 relief
add(st["shrug"] + 0.34 * dr["shrug"], chime(), 0.95)
add(st["shrug"] + 0.34 * dr["shrug"], pop(700), 0.4)
# 10a the lump lands in the mud
add(st["mud"] + 0.46 * dr["mud"] - 0.03, splat(), 1.0)
add(st["mud"] + 0.46 * dr["mud"] + 0.10, whoosh(0.3, 150, 1200), 0.3)
# 10b millennia stacking
add(st["lapse"] + 0.05, low_drone(dr["lapse"] - 0.1, 48), 0.9)
for i in range(9):
    add(st["lapse"] + 0.25 + i * (dr["lapse"] - 0.6) / 9.0, thud(), 0.28)
# 10c the DNA is read
add(st["dna"] + 0.10, shimmer(1.8), 1.0)
add(st["dna"] + 0.42 * dr["dna"], riser(1.1), 0.4)
add(st["dna"] + 0.66 * dr["dna"], ding(), 0.6)
# 10d the comparison
add(st["split"] + 0.08, pop(500), 0.6)
add(st["split"] + 0.30 * dr["split"], pop(760), 0.7)
add(st["split"] + 0.30 * dr["split"], chime(), 0.35)
# 11 the end card
add(st["endcard"] + 0.10, whoosh(0.4), 0.45)
add(st["endcard"] + 0.22, boom(), 0.5)
add(st["endcard"] + 0.30, chime(), 0.5)

# a short room reverb so nothing sounds bone dry
ir_n = int(0.38 * SR)
ir = rng.standard_normal(ir_n) * np.exp(-np.arange(ir_n) / SR * 11)
ir[0] = 0
nfft = 1 << int(np.ceil(np.log2(len(buf) + ir_n)))
wet = np.fft.irfft(np.fft.rfft(buf, nfft) * np.fft.rfft(ir, nfft), nfft)[:len(buf)]
wet = wet / (np.abs(wet).max() + 1e-9) * (np.abs(buf).max() + 1e-9)
buf = buf + 0.18 * wet
buf = bp(buf, 45, 12000)
buf = buf / max(1e-9, np.abs(buf).max()) * 0.6

# ------------------------------------------------------------------ the voice
vbuf = np.zeros(len(buf))
for idx, st0, txt, kw in VOMOD.VO:
    x = VOMOD.load(idx)
    if x is None:
        continue
    s0, s1 = VOMOD.span(x)
    x = x[max(0, int((s0 - 0.04) * SR)): int((s1 + 0.12) * SR)]   # trim the padding
    i0 = int(st0 * SR)
    x = x[: max(0, len(vbuf) - i0)]
    vbuf[i0:i0 + len(x)] += x

if len(sys.argv) > 2:
    with wave.open(sys.argv[2], "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(vbuf, -1, 1) * 32767).astype("<i2").tobytes())
with wave.open(sys.argv[1], "w") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.clip(buf, -1, 1) * 32767).astype("<i2").tobytes())
