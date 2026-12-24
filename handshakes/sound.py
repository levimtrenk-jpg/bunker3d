# sound of "six handshakes": every action has its own small real noise; places have their own air. No music.
import sys, os, importlib.util, numpy as np
D1 = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('pgs', D1 + '/../pigeon/sound.py'); P = importlib.util.module_from_spec(_s); _s.loader.exec_module(P)
from scipy.signal import fftconvolve
SR, bp, white, brown, env, norm, sweep, space, wind, lib, Mix, tone = P.SR, P.bp, P.white, P.brown, P.env, P.norm, P.sweep, P.space, P.wind, P.lib, P.Mix, P.tone; g = np.random.default_rng(12)
def birds(d, n=5):
    y = np.zeros(int(d * SR) + SR)
    for _ in range(n):
        t0 = g.uniform(0, d - .3); f0 = g.uniform(3100, 4700)
        for k in range(int(g.integers(2, 5))): m = int(g.uniform(.05, .10) * SR); t = np.arange(m) / SR; f = f0 * (1 + g.uniform(-.12, .2) * np.sin(np.pi * t / t[-1])); s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / t[-1]) ** 2 * g.uniform(.4, 1); i = int((t0 + k * .13) * SR); y[i:i + m] += s[:max(0, len(y) - i)]
    return space(y[:int(d * SR)], 1.2, .5, 6000)[:int(d * SR)]
def paper(d, rate=22, lo=900, hi=9000):
    """paper that flutters: crisp slaps whose pace changes"""
    n = int(d * SR); t = np.arange(n) / SR; ph = np.cumsum(rate * (1 + .35 * np.sin(5 * t))) / SR; a = np.clip(np.sin(2 * np.pi * ph), 0, 1) ** 3; return norm(bp(white(d), lo, hi)) * (.12 + a) * .8 + norm(bp(brown(d), 120, 700)) * a * .35
def rub(d, lo=500, hi=5200): n = int(d * SR); m = bp(white(d), None, 24); return norm(bp(white(d), lo, hi)) * np.clip(.4 + m / np.abs(m).max(), 0, 2) * np.sin(np.pi * np.linspace(0, 1, n)) ** .8
def cloth(d): return rub(d, 180, 1700)
def step(v=1.0): k = ['cc0/oga/sfx100v2_footstep_01.mp3', 'cc0/oga/sfx100v2_footstep_02.mp3'][int(g.integers(2))]; return bp(lib(k, .3), 90, g.uniform(1800, 3800)) * v
def tick(): t = np.arange(int(.05 * SR)) / SR; return norm(bp(white(.05), 1800, 7000) * np.exp(-t * 260) + .4 * np.sin(2 * np.pi * 2300 * t) * np.exp(-t * 150))
def shimmer(d, f=(1320, 1760, 2217, 2637)):
    n = int(d * SR); t = np.arange(n) / SR; return norm(sum(np.sin(2 * np.pi * q * t + i) * (.6 + .4 * np.sin(2 * np.pi * (3 + i) * t)) for i, q in enumerate(f))) * .25 + norm(bp(white(d), 5000, 11000)) * .12
def street(A, a, d, v=1.0): A(a, wind(d, 420), .022 * v, .05, .06); A(a, birds(d, max(2, int(d * 1.6))), .020 * v, .05, .06); A(a, bp(lib('cc0/ambience/AMBAir_Night_noisy_urban_ambience__air_only__interior_CS_USC.mp3', d), 60, 1500), .030 * v, .05, .06)
def room(A, a, d, t0=0): A(a, bp(brown(d), 40, 260), .012, .05, .05); [A(a + q, tick(), .020 if i % 2 else .015) for i, q in enumerate(np.arange(t0, d, .5))]
def track(dur, T=lambda v: v):
    m = Mix(dur); A = lambda *a, **k: m.add(*a, **k)
    # s01: the hand-over, the gust
    street(A, 0, 3.0); A(.02, cloth(.45), .05, .02, .1); A(.36, rub(.16, 1200, 8000), .10); A(.44, lib('cc0/oga/paper_02.mp3', .35), .10); A(.50, sweep(.95, 170, 1500, .7, .3), .30, .02, .2); A(.56, paper(1.25, 19), .20, .01, .25); A(.62, norm(bp(white(1.6), 1800, 7000)) * np.clip(np.sin(np.linspace(0, 9, int(1.6 * SR))), .1, 1), .022, .2, .5); A(1.75, paper(.75, 30), .13, .06, .3); A(1.80, sweep(1.15, 1400, 260, .7, .3), .17, .05, .5)
    # s02: the street full of people, the golden thread
    street(A, 3.0, 2.88, .8); A(3.0, bp(lib('cc0/ambience/AMBAmus_large_agitated_crowd_in_tent_before_performance_CS_USC.mp3', 2.88), 220, 1500), .030, .15, .10); A(3.0, paper(1.5, 17), .07, .02, .7)
    for i in range(26): A(3.02 + i * .108 + g.uniform(-.03, .03), step(), g.uniform(.02, .055))
    A(4.50, sweep(1.0, 700, 3400, .5, .3), .045, .1, .3); A(4.55, shimmer(1.30), .050, .15, .5); [A(4.56 + q, space(tone(.5, f, 7, (1, .3)), 1.0, .5, 6000), .035, .003, .2) for q, f in ((0, 1318), (.10, 1568), (.34, 1976), (.50, 2349), (.72, 2637))]
    # s03: his office
    room(A, 5.88, 2.62, .12); A(5.92, rub(.28, 900, 8000), .13); A(6.02, lib('cc0/oga/paper_01.mp3', .5), .07); A(6.10, cloth(.7), .05, .1, .2); A(7.05, cloth(.35), .04); A(7.50, bp(lib('cc0/oga/paper_03.mp3', .12), 200, 5000), .10); A(7.93, bp(lib('cc0/oga/paper_03.mp3', .10), 200, 4500), .06)
    # s04: into the hand of a farmer
    street(A, 8.50, 1.92); A(8.52, cloth(.4), .05); A(8.90, rub(.20, 1000, 8000), .12); A(9.02, lib('cc0/oga/paper_04.mp3', .4), .09); A(9.35, cloth(.5), .04); A(9.62, rub(.3, 1000, 7000), .05); [A(8.6 + .42 * i, step(), .025) for i in range(4)]
    # s05: the pin
    room(A, 10.42, max(.2, dur - 10.42), .2); A(10.44, cloth(.5), .06); t = np.arange(int(.14 * SR)) / SR; A(11.01, norm(np.sin(2 * np.pi * (150 - 300 * t) * t) * np.exp(-t * 42) + .5 * norm(bp(white(.14), 1500, 7000)) * np.exp(-t * 120)), .30, .001, .03); A(11.02, rub(.10, 1500, 8000), .08); A(11.10, sweep(.75, 900, 220, .7, .3), .10, .05, .3)
    return m.y[:m.n]
