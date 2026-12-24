# sound for "message without a phone": every action has its own noise, made here from scratch (numpy) or from sfxlib (CC0). No music.
import numpy as np, subprocess, os, json
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; D0 = os.path.dirname(os.path.abspath(__file__)); SX = D0 + '/../sfxlib'; g = np.random.default_rng(5)
def bp(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, 'highpass', fs=SR, output='sos'), x)
    if hi: x = sosfilt(butter(o, hi, 'lowpass', fs=SR, output='sos'), x)
    return x
def white(d): return g.normal(size=int(d * SR))
def brown(d): x = np.cumsum(white(d)); x = bp(x, 18); return x / np.abs(x).max()
def env(n, a, r, p=1.0): t = np.arange(n) / SR; T = n / SR; return np.clip(t / max(a, 1e-4), 0, 1) ** p * np.clip((T - t) / max(r, 1e-4), 0, 1) ** p
def norm(x): return x / (np.abs(x).max() + 1e-9)
def crackle(d, rate=16, bright=1.0):
    """snapping wood: tiny clicks in clusters, some with a woody knock"""
    y = np.zeros(int(d * SR) + SR); t = 0
    while t < d:
        t += g.exponential(1 / rate) * (1 if g.random() < .7 else .15); a = g.random() ** 3; n = int(SR * g.uniform(.002, .018)); f0 = g.uniform(900, 5200) * bright; k = np.arange(n) / SR; s = (g.normal(size=n) * .7 + np.sin(2 * np.pi * f0 * k)) * np.exp(-k * g.uniform(260, 900)); i = int(t * SR); y[i:i + n] += s[:max(0, len(y) - i)] * a * 1.1
        if g.random() < .10: n = int(.05 * SR); k = np.arange(n) / SR; i = int(t * SR); y[i:i + n] += np.sin(2 * np.pi * g.uniform(180, 420) * k) * np.exp(-k * 90) * .5 * a
    return bp(y[:int(d * SR)], 250, 9000)
def roar(d, depth=.5):
    """body of a big fire: low flutter that never repeats"""
    n = int(d * SR); m = bp(white(d), None, 7); m = .5 + depth * m / (np.abs(m).max() + 1e-9) * 1.4; m2 = bp(white(d), None, 16); m2 = 1 + .45 * m2 / (np.abs(m2).max() + 1e-9); return norm(bp(brown(d), 45, 420)) * np.clip(m, .05, 2) * m2 + .28 * norm(bp(white(d), 400, 2400)) * np.clip(m, .05, 2) ** 2
def whoomp(d=1.3, lo=60): n = int(d * SR); t = np.arange(n) / SR; e = np.clip(t / .13, 0, 1) ** 2 * np.exp(-np.clip(t - .13, 0, None) * 3.6); return norm(bp(brown(d), 40, 700) * e) + .55 * np.sin(2 * np.pi * (lo * t + 14 * (1 - np.exp(-6 * t)))) * e + .22 * norm(bp(white(d), 700, 5000) * np.clip(t / .10, 0, 1) ** 2 * np.exp(-np.clip(t - .10, 0, None) * 6))
def sweep(d, f0, f1, q=.6, a=.4):
    """air rushing by: noise through a gliding band"""
    n = int(d * SR); w = white(d); t = np.linspace(0, 1, n); y = np.zeros(n); N = 24; ed = np.linspace(0, n, N + 1).astype(int); 
    lay = [bp(w, f * (1 - q / 2), f * (1 + q / 2)) for f in np.geomspace(f0, f1, 8)]; p = t * 7
    for k in range(8): y += lay[k] * np.clip(1 - np.abs(p - k), 0, 1)
    return norm(y) * np.sin(np.pi * np.clip(t, 0, 1) ** (1 / (1 + a))) ** 1.6
def flutter(d, rate=9): n = int(d * SR); t = np.arange(n) / SR; return norm(bp(brown(d), 70, 900)) * (.45 + .55 * np.abs(np.sin(np.pi * rate * t + 1.2 * np.sin(3 * t)))) * env(n, .08, .25)
def space(x, d=1.6, wet=.35, lp=2400): n = int(d * SR); ir = bp(g.normal(size=n) * np.exp(-np.arange(n) / SR * 4.2 / d), 120, lp); ir /= np.sqrt((ir ** 2).sum()); y = fftconvolve(np.pad(x, (0, n)), ir)[:len(x) + n]; return np.pad(x, (0, n)) * (1 - wet) + y * wet
def crickets(d):
    n = int(d * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for f, r, ph in ((4150, 2.1, 0), (4480, 1.7, .4), (3900, 2.6, .8)): p = (t * r + ph) % 1.0; y += np.sin(2 * np.pi * f * t) * (np.sin(2 * np.pi * 31 * t) > 0) * np.exp(-((p - .2) / .11) ** 2)
    return bp(y, 2500, 6000) / 3
def wind(d, f=420): n = int(d * SR); m = bp(white(d), None, .6); m = .6 + .5 * m / (np.abs(m).max() + 1e-9); return norm(bp(white(d), 120, f)) * m
def lib(p, d=None): x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{SX}/{p}', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(float); return norm(x if d is None else x[:int(d * SR)])
class Mix:
    def __init__(s, dur): s.n = int(dur * SR); s.y = np.zeros(s.n + SR * 4)
    def add(s, t, x, v, fi=.005, fo=.02): i = int(max(0, t) * SR); x = x * env(len(x), fi, fo); m = min(len(x), len(s.y) - i); s.y[i:i + m] += x[:m] * v if m > 0 else 0
def track(dur, T):
    m = Mix(dur); A = lambda *a, **k: m.add(*a, **k)
    # --- 1: hill at dusk, torch, the burst
    A(0, wind(min(dur, 13), 380), .030, 1e-3, .5); A(0, crickets(min(dur, 13)), .010, .3, .4); A(0, flutter(.8, 11), .16); A(.0, crackle(1.0, 14, 1.2), .10); A(.24, lib('cc0/oga/hit_02.mp3', .25) if os.path.exists(SX + '/cc0/oga/hit_02.mp3') else crackle(.2), .05); A(.30, whoomp(1.5, 52), .42, .01, .4); A(.42, crackle(2.1, 34), .17, .1, .2); A(.40, roar(2.05), .42, .25, .15); A(.78, sweep(.35, 300, 1200), .05); A(.86, lib('cc0/oga/sfx100v2_footstep_01.mp3', .3), .06); A(.96, lib('cc0/oga/sfx100v2_footstep_02.mp3', .3), .05)
    # --- 2: from the town by the sea back to him
    A(2.32, wind(.7, 900), .05, .04, .3); A(2.30, bp(white(.95), 180, 1500) * (.35 + .65 * np.sin(np.pi * np.linspace(.12, 1, int(.95 * SR))) ** 2), .085, .08, .35); A(2.60, lib('cc0/oga/sfx100v2_footstep_02.mp3', .3), .055); A(2.36, bp(lib('cc0/oga/sfx100v2_air_01.mp3', .6), 200, 3000), .03, .05, .2); A(2.80, sweep(.80, 160, 2100), .24); A(3.34, roar(1.68), .32, .25, .12); A(3.34, crackle(1.7, 22), .12, .2, .1); A(4.10, flutter(.8, 9), .07)
    # --- 3: big fire, the torch goes up
    A(4.96, roar(1.36, .7), .42, .04, .10); A(4.96, crackle(1.36, 40), .18, .02, .08); A(5.12, flutter(.5, 12), .16); A(5.40, sweep(.4, 350, 1300), .06); A(5.68, space(whoomp(.9, 70), 1.4, .65, 1500), .13)
    # --- 4: the watchman lights his
    A(6.28, crackle(.8, 14), .08, .02, .1); A(6.28, flutter(.62, 10), .11); A(6.50, sweep(.35, 260, 900), .05); A(6.98, whoomp(1.2, 56), .36, .01, .3); A(7.05, roar(.82), .34, .15, .06); A(7.05, crackle(.8, 34), .15, .1, .06)
    # --- 5: hill after hill
    A(7.84, sweep(2.1, 160, 520, .8, .1), .10); A(7.84, wind(2.0, 700), .05, .1, .1)
    for q, v in ((-.10, .24), (.30, .24), (.68, .21), (1.02, .18), (1.32, .15), (1.56, .12)): A(7.84 + q, space(whoomp(1.0, 58 + 40 * q), 1.8, .35 + .25 * q, 2600 - 900 * q), v, .01, .3)
    # --- 6: over the city
    A(9.86, wind(2.8, 520), .055, .1, .2); A(9.86, bp(crackle(2.7, 9), None, 2200), .06, .1, .2); A(9.9, bp(lib('cc0/ambience/AMBAmus_large_agitated_crowd_in_tent_before_performance_CS_USC.mp3', 2.8), 200, 1300), .022, .5, .5); A(9.80, sweep(1.2, 220, 700), .05)
    for q, v in ((.12, .17), (.50, .15), (.88, .13), (1.26, .11), (1.62, .10), (2.10, .13)): A(9.86 + q, space(whoomp(1.0, 60 + 14 * q), 2.0, .5 + .15 * q, 2200 - 500 * q), v, .01, .3)
    return m.y[:m.n]
