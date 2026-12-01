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
st = {n: a / FPS for b, n, a, k in S}; bt = {}
for b, n, a, k in S: bt.setdefault(b, a / FPS)
for n in ("hook1", "hook2", "hook3"): add(st[n], pop(), 0.8)
for b in range(2, 10): add(bt[b] - 0.12, whoosh(), 0.5)
add(bt[4], ding(), 0.5)
# shutter clicks: pulses at T=0.18, 0.38, 0.58 of the 5.8 s shutter beat (shutA+shutB)
for c in (0.18, 0.38, 0.58): add(st["shutA"] + c * 5.8, click(), 0.9)
add(st["plateA"] + 0.3, riser(1.3), 0.5)
add(st["senA"] + 0.3, riser(2.4), 0.5)
add(st["phone"] + 3.1, ding(), 0.5)
add(st["phone"] + 3.1, boom(), 0.3)
buf = buf / max(1e-9, np.abs(buf).max()) * 0.7
with wave.open(sys.argv[1], "w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((buf * 32767).astype("<i2").tobytes())
