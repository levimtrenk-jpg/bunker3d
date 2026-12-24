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
    if dur > 13: later(m, dur, T)
    return m.y[:m.n]
# ---------- helpers for the later scenes ----------
def tone(d, f, dec=0.0, h=(1.0,)): t = np.arange(int(d * SR)) / SR; return sum(a * np.sin(2 * np.pi * f * (k + 1) * t) for k, a in enumerate(h)) * np.exp(-dec * t)
def glide(d, f0, f1, h=(1.0,), vib=0): t = np.arange(int(d * SR)) / SR; f = f0 * (f1 / f0) ** (t / d) * (1 + vib * np.sin(2 * np.pi * 28 * t)); p = 2 * np.pi * np.cumsum(f) / SR; return sum(a * np.sin((k + 1) * p) for k, a in enumerate(h))
def coo(d=.55, f=430): """a pigeon's soft rolling coo"""; n = int(d * SR); t = np.arange(n) / SR; p = 2 * np.pi * np.cumsum(f * (1 + .10 * np.sin(np.pi * t / d)) + 9 * np.sin(2 * np.pi * 21 * t)) / SR; return (np.sin(p) + .22 * np.sin(2 * p) + .03 * g.normal(size=n)) * np.sin(np.pi * t / d) ** .7 * (.62 + .38 * np.sin(2 * np.pi * 21 * t))
def flap(d, rate, bright=2600):
    """wing beats: each stroke a soft push of air with a leathery snap at its top"""
    y = np.zeros(int(d * SR) + SR); t = 0
    while t < d: n = int(.085 * SR); k = np.arange(n) / SR; a = g.uniform(.75, 1.0); x = norm(bp(g.normal(size=n), 160, bright)) * np.sin(np.pi * k / .085) ** 2 + .35 * norm(bp(g.normal(size=n), 1800, 6500)) * np.exp(-((k - .055) / .008) ** 2); i = int(t * SR); y[i:i + n] += x * a; t += 1 / rate * g.uniform(.95, 1.05)
    return y[:int(d * SR)]
def step(gravel=1.0): n = int(.20 * SR); k = np.arange(n) / SR; x = norm(bp(g.normal(size=n), 60, 260)) * np.exp(-k * 45); y = crackle(.20, 160, .9)[:n] * np.exp(-((k - .05) / .05) ** 2); return x * .8 + gravel * norm(y) * .55
def birds(d):
    """small birds far off: a few short whistles, never a loop"""
    y = np.zeros(int(d * SR) + SR); t = g.uniform(.05, .3)
    while t < d:
        f = g.uniform(3000, 4700); v = g.uniform(.3, 1)
        for q in range(int(g.integers(2, 5))): x = glide(g.uniform(.05, .10), f, f * g.uniform(.8, 1.25)); x = x * np.hanning(len(x)) * v; i = int((t + q * .115) * SR); y[i:i + len(x)] += x[:max(0, len(y) - i)]
        t += g.uniform(.5, 1.1)
    return space(y[:int(d * SR)], 1.0, .5, 6000)[:int(d * SR)]
def clack(f=2300, body=420, dec=120): n = int(.09 * SR); k = np.arange(n) / SR; return norm(g.normal(size=n) * np.exp(-k * 900) + .8 * np.sin(2 * np.pi * f * k) * np.exp(-k * 260) + .5 * np.sin(2 * np.pi * f * 1.51 * k) * np.exp(-k * 320) + .7 * np.sin(2 * np.pi * body * k) * np.exp(-k * dec))
def zap(d=.10): n = int(d * SR); k = np.arange(n) / SR; x = bp(g.normal(size=n), 1800, 9000) * (np.sign(np.sin(2 * np.pi * 118 * k)) * .5 + .5) * (g.random(n) > .3); return norm(x) * np.exp(-k * 14)
def zing(d=.42, f0=2600, f1=700): """a pulse running away along a tight wire"""; x = glide(d, f0, f1, (1, .5, .3), .02); k = np.linspace(0, 1, len(x)); return (x * .5 + .5 * norm(bp(white(d), 900, 6000))[:len(x)]) * np.clip(k / .04, 0, 1) * (1 - k) ** 1.7
def bell(d, on=.98):
    """two brass gongs struck by a small hammer, inside a hard room"""
    n = int(d * SR); y = np.zeros(n + SR); k = np.arange(int(.35 * SR)) / SR; hit = lambda f: sum(a * np.sin(2 * np.pi * f * m_ * k) * np.exp(-k * de) for m_, a, de in ((1, 1, 11), (2.76, .6, 17), (5.4, .35, 28), (8.9, .15, 45))); A, B = hit(1180), hit(1490); t = 0; j = 0
    while t < min(on, d): x = (A if j % 2 else B) * g.uniform(.85, 1); i = int(t * SR); y[i:i + len(x)] += x[:len(y) - i]; t += .043; j += 1
    return space(norm(y), .5, .28, 5200)
def digital(d, rate): """streams of tiny ticks: light switching on and off"""; y = np.zeros(int(d * SR)); [y.__setitem__(slice(i, i + 60), y[i:i + 60] + (np.sin(2 * np.pi * g.uniform(3500, 8000) * np.arange(60) / SR) * np.hanning(60) * g.uniform(.3, 1))[:len(y) - i]) for i in g.integers(0, max(1, len(y) - 60), int(d * rate))]; return y
def deep(d): """under water: dull pressure, slow swell"""; n = int(d * SR); k = np.arange(n) / SR; return norm(bp(brown(d), 30, 240)) * (.7 + .3 * np.sin(2 * np.pi * .5 * k))
def bubbles(d, r=10): y = np.zeros(int(d * SR) + SR); [y.__setitem__(slice(i, i + len(x)), y[i:i + len(x)] + x) for i, x in ((int(g.uniform(0, d) * SR), (lambda q: q * np.hanning(len(q)) * g.uniform(.2, 1))(glide(g.uniform(.02, .06), g.uniform(500, 1100), g.uniform(1200, 2300)))) for _ in range(int(d * r)))]; return bp(y[:int(d * SR)], 200, 2600)
def later(m, dur, T):
    """scenes 7 to 26: t0 of each shot, then its own actions at the moments they happen on screen"""
    S = {f's{i + 7:02d}': a for i, a in enumerate((12.58, 14.83, 16.62, 17.78, 20.33, 21.77, 24.88, 26.22, 28.27, 31.08, 33.52, T(36.01), T(37.74), T(40.44), T(42.76), T(46.80), T(50.27), T(52.12), T(53.45), T(56.82)))}
    GN = dict(s09=1.6, s10=1.4, s12=1.9, s13=1.5, s15=1.1, s16=2.0, s17=1.7, s18=2.1, s19=1.15, s20=2.2, s23=1.15, s25=1.6)          # small rooms are quieter than a bonfire, but still have to be heard on a phone
    def at(k): return lambda t, x, v, *a, **q: m.add(S[k] + t, x, v * GN.get(k, 1), *a, **q)
    L = lambda p, d=None: lib('cc0/oga/' + p + '.mp3', d)
    A = at('s07'); A(0, crickets(2.2), .009, .2, .3); A(0, roar(2.3), .26, .04, .12); A(0, crackle(2.3, 26), .13, .02, .1); A(.40, flutter(.5, 7), .06); A(1.02, bp(white(.62), 2600, 7500) * np.linspace(1, .5, int(.62 * SR)), .045, .08, .22)          # shhh
    for i, q in enumerate((1.12, 1.30, 1.47, 1.62, 1.75, 1.86)): A(q, space(whoomp(.8, 66), 1.6, .6, 1800 - 160 * i), .15 - .013 * i, .01, .3)
    A = at('s08'); A(0, birds(1.8), .020, .1, .3); n = int(1.55 * SR); k = np.arange(n) / SR; A(.02, norm(bp(white(1.55), 1700, 6800)) * np.abs(np.sin(11.5 * k)) ** .6 * (.6 + .4 * np.sin(5 * k)), .070, .02, .06); A(.38, coo(.55), .055, .05, .15); A(1.10, coo(.38, 460), .040, .05, .12); A(.10, L('paper_01', .4), .030)
    A = at('s09'); A(0, birds(1.2), .012, .05, .2); A(.10, flutter(.45, 13), .05); A(.24, bp(L('sfx100v2_wood_01', .35), 500, 6000), .035); A(.24, norm(bp(white(.36), 900, 4200)) * np.linspace(.2, 1, int(.36 * SR)) ** 2, .075, .02, .02); A(.60, clack(900, 260, 90), .10); A(.72, coo(.40, 450), .055, .04, .12)
    A = at('s10'); A(0, wind(2.6, 620), .045, .1, .2); A(0, birds(2.5), .012, .1, .3); A(0, flap(1.55, 4.3), .19, .02, .3); A(1.00, sweep(.62, 380, 1700), .13); A(1.40, flap(1.0, 4.3, 1300), .06, .05, .5); A(1.42, step(), .10); A(1.66, step(), .08)
    A = at('s11'); A(0, birds(1.5), .016, .1, .2); A(0, flap(.85, 5.2), .20, .02, .06); A(.10, sweep(.7, 900, 260), .06); A(.82, L('sfx100v2_wood_hit_01', .3), .11); A(.86, flutter(.3, 14), .07); A(.92, coo(.45, 410), .070, .04, .12); A(1.10, coo(.34, 480), .040, .04, .1); A(.30, coo(.42, 455), .030, .05, .12)
    A = at('s12'); A(0, wind(3.1, 520), .035, .1, .2); A(0, birds(3.0), .020, .1, .3); [A(.18 + .54 * i, step(), .125 * g.uniform(.85, 1.1)) for i in range(6)]; [A(.40 + 1.08 * i, bp(L(('sfx100v2_wood_02', 'wooden_02', 'sfx100v2_wood_03')[i], .4), 500, 5000), .034, .02, .1) for i in range(3)]; A(1.25, coo(.5, 440), .055, .05, .15); A(2.35, coo(.42, 465), .045, .05, .15)
    A = at('s13'); [A(.335 * i, norm(bp(white(.36), 250, 2600)) * np.sin(np.pi * np.linspace(0, 1, int(.36 * SR))) ** 2, .10, .02, .04) for i in range(4)]; [A(.05 + .27 * i, step(.8), .085) for i in range(5)]; [A(.02 + .335 * i, crickets(.33), .012, .1, .1) for i in range(4)]
    A = at('s14'); A(0, wind(2.05, 700), .055, .1, .2); A(0, flap(.92, 4.6), .13, .02, .02); A(.18, sweep(.76, 420, 2700, .7, .1) * np.linspace(.2, 1, int(.76 * SR)) ** 1.5, .24, .05, .02); x = glide(.55, 2750, 1850, (1, .7, .5, .25), .035); A(.52, space(x * np.hanning(len(x)) ** .5 + .15 * bp(white(.55), 2000, 7000)[:len(x)], 1.3, .45, 6000), .060, .02, .2); A(.92, L('sfx100v2_hit_01', .3), .19); A(.92, norm(bp(brown(.25), 50, 380)) * np.exp(-np.arange(int(.25 * SR)) / SR * 16), .26); A(.93, flutter(.95, 17), .17); A(1.02, bp(white(.9), 2500, 8000) * np.linspace(1, 0, int(.9 * SR)) ** 2, .012, .02, .3); A(1.10, sweep(.8, 900, 240), .055)
    A = at('s15'); A(0, wind(2.85, 480), .040, .1, .2); A(0, birds(1.2), .012, .1, .4); k = np.linspace(0, 1, int(.62 * SR)); A(0, norm(bp(white(.62), 300, 1500)) * k ** 2 * (.5 + .5 * np.sin(2 * np.pi * 19 * k * .62)), .050); tw = sum(a * np.sin(2 * np.pi * f * (1 + .05 * np.exp(-9 * q)) * q) * np.exp(-de * q) for f, a, de in ((92, 1, 3.2), (187, .7, 4.2), (411, .5, 6), (905, .3, 9)) for q in [np.arange(int(1.1 * SR)) / SR]); A(.62, norm(tw), .17, .002, .3); A(.64, flutter(.45, 15), .10); A(.82, coo(.35, 480), .050, .03, .1)
    for i, q in enumerate((1.42, 1.80, 2.12, 2.40)): A(q, zap(.09), .10 - .012 * i); A(q + .01, space(zing(.45, 2900 - 150 * i, 620), .7, .3, 5000), .095 - .012 * i, .004, .1); A(q + .05, flutter(.16, 18), .05)
    A = at('s16'); hum = tone(2.44, 100, 0, (1, .5, .3, .2)); on = np.zeros(len(hum)); k = np.arange(len(hum)) / SR
    for a, b in ((.35, .85), (1.10, 1.28), (1.95, 2.2)): on = np.maximum(on, np.clip((k - a) / .02, 0, 1) * np.clip((b - k) / .03, 0, 1)); A(a - .01, clack(2500, 380, 90), .20); A(a, zap(.05), .11); A(b, clack(1900, 520, 130), .13); A(b + .005, zap(.03), .06)
    A(0, hum * on, .020); A(0, bp(white(2.44), 100, 900), .003, .1, .1)
    A = at('s17'); n = int(6.4 * SR); k = np.arange(n) / SR; w_ = bp(white(6.4), 700, 4200); w_ = norm(w_) * (.45 + .55 * np.abs(np.sin(2 * np.pi * 7.5 * k)) ** 6); A(0, w_, .022, .05, .3)          # brass wheels and paper
    for a, b in ((.87, .99), (1.44, 1.78), (1.90, 2.02)): A(a - .005, clack(3100, 640, 150), .20); A(a, norm(tone(b - a, 640, 0, (1, .2))), .060, .006, .01); A(b, clack(2300, 700, 180), .12)
    A(2.45, clack(420, 900, 60), .02)
    A = at('s18'); A(0, tone(1.75, 50, 0, (.5, 1, .3, .4)), .006, .1, .2); y = np.zeros(int(1.75 * SR)); k = np.arange(len(y)) / SR; amp = np.clip(np.sin(2 * np.pi * 4.3 * k) + .35 * np.sin(2 * np.pi * 2.7 * k + 1), 0, 1) ** .8; p = 2 * np.pi * np.cumsum(118 + 16 * np.sin(2 * np.pi * 1.1 * k) + 7 * np.sin(2 * np.pi * 3.1 * k)) / SR; src = sum(np.sin(j * p) / j ** .6 for j in range(1, 26)); f1, f2 = bp(src, 420, 760, 2), bp(src, 1050, 1900, 2); vo = norm(f1 * (.6 + .4 * np.sin(2 * np.pi * 3.7 * k)) + .8 * f2 * (.5 + .5 * np.sin(2 * np.pi * 5.1 * k + 2))) * amp; A(.05, bp(np.tanh(3 * vo), 450, 2600), .022, .05, .2); A(.05, bp(white(1.7), 600, 3000), .008, .1, .2)          # a thin voice inside the wire, no words
    A = at('s19'); A(0, bell(1.3), .14, .002, .15); A(1.35, bell(1.3), .115, .002, .2); [A(q, bp(L('sfx100v2_wood_04', .15), 200, 3000), .03) for q in (.02, 1.37)]
    A = at('s20'); A(0, crickets(2.4), .010, .1, .2); A(0, wind(2.35, 380), .022, .1, .2); [A(.02 + .155 * i, clack(g.uniform(2900, 3500), 800, 260), .060 * g.uniform(.8, 1.1)) for i in range(9)]; A(1.62, clack(2100, 520, 120), .10); A(1.68, sweep(.42, 420, 2300), .13); x = glide(.10, 700, 1250); A(1.70, x * np.hanning(len(x)), .06); A(2.08, clack(3600, 1500, 200), .045)
    A = at('s21'); A(0, tone(4.1, 58, 0, (1, .4)), .020, .3, .4); A(.10, L('sfx100v2_glass_02', .4), .035); A(.35, digital(1.5, 80), .085, .02, .1); [A(.35 + .125 * i, sweep(.20, 1500, 5200), .045) for i in range(9)]; A(1.7, digital(2.3, 120), .070, .1, .3); A(1.9, sweep(1.5, 300, 3400, .7, .2), .11); A(3.2, space(tone(.5, 1760, 7, (1, .3)), 1.2, .6, 6000), .035, .002, .3)
    A = at('s22'); A(0, deep(3.45), .11, .15, .3); A(.05, bubbles(3.2, 13), .050, .05, .3); A(.0, sweep(.9, 900, 160), .07); A(.5, digital(2.9, 150), .060, .3, .3); A(1.2, bp(L('metal_09', .6), 100, 1200), .025, .05, .3)
    A = at('s23'); A(0, tone(1.9, 55, 0, (1, .5)), .024, .2, .2); k = np.arange(int(1.35 * SR)) / SR; A(0, norm(bp(white(1.35), 2500, 7500)) * (np.sin(24 * k) > -.2), .010, .02, .05); [A(q, clack(4200, 1700, 300), .040) for q in np.arange(.02, 1.32, .262)]; A(1.35, space(tone(.5, 880, 6, (1, .3)), 1.4, .6, 5000), .040, .01, .3)
    A = at('s24'); A(0, wind(1.4, 520), .045, .05, .15); A(0, crickets(1.4), .010, .1, .2); [A(q, space(whoomp(.9, 60 + 5 * i), 1.8, .5, 2300 - 250 * i), .17 - .016 * i, .01, .3) for i, q in enumerate((.02, .25, .45, .62, .78, .92))]; A(.30, sweep(1.0, 700, 180), .10)
    A = at('s25'); A(0, bp(white(3.4), 90, 700), .006, .1, .2); [A(q, x * np.hanning(len(x)), .055) for q, x in ((.06, glide(.09, 900, 1350)), (.15, glide(.11, 1200, 1800)))]; A(1.05, clack(3300, 1400, 220), .055); A(2.42, flutter(.55, 6), .055); A(2.92, bp(L('sfx100v2_hit_02', .3), 60, 700), .085); A(2.9, bp(L('sfx100v2_wood_02', .4), 200, 2500), .022, .02, .1)
    A = at('s26'); A(0, wind(1.6, 380), .030, .05, .1); A(0, crickets(1.6), .010, .1, .1); A(0, flutter(1.5, 10), .13, .03, .02); A(0, crackle(1.5, 14, 1.2), .09, .02, .02); A(.40, flutter(.3, 7), .04); A(.98, flutter(.45, 14), .10); A(1.05, step(), .07)
def opening(d=3.0, hit=1.62):
    """trial version: we chase the pigeon, it rushes past the friend, he is left with his hands in the air"""
    m = Mix(d); A = m.add; A(0, wind(d, 720), .075, .02, .06); A(0, flap(hit + .25, 4.4), .26, .01, .3); A(hit - .45, sweep(.75, 360, 1900), .20); A(hit + .15, flap(.9, 4.4, 1200), .07, .05, .5); A(0, birds(d), .014, .1, .2); A(hit + .08, step(), .13); A(hit + .32, step(), .10); A(hit + .05, flutter(.4, 8), .06); return m.y[:m.n]
