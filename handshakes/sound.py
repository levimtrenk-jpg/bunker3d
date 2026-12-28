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
    """every shot gets its place's air and the noise of what happens in it; times come from film67 SHOTS (voice v3)"""
    import re as _r; _f = open(D1 + '/film67.py').read(); S = {q[0]: q[1] for q in eval(_r.search(r'SHOTS = (\[.*?\)\])', _f, _r.S).group(1))}; E = {q[0]: q[2] for q in eval(_r.search(r'SHOTS = (\[.*?\)\])', _f, _r.S).group(1))}
    m = Mix(dur); A = lambda *a, **k: m.add(*a, **k); L = lambda k: E[k] - S[k]
    # s01: the hand-over, the gust
    street(A, 0, S['s02']); A(.02, cloth(.45), .05, .02, .1); A(.36, rub(.16, 1200, 8000), .10); A(.44, lib('cc0/oga/paper_02.mp3', .35), .10); A(.50, sweep(.95, 170, 1500, .7, .3), .30, .02, .2); A(.56, paper(1.25, 19), .20, .01, .25); A(.62, norm(bp(white(1.6), 1800, 7000)) * np.clip(np.sin(np.linspace(0, 9, int(1.6 * SR))), .1, 1), .022, .2, .5); A(1.75, paper(.75, 30), .13, .06, .3); A(1.80, sweep(1.15, 1400, 260, .7, .3), .17, .05, .5)
    # s02: the street full of people, the golden thread
    a = S['s02']; d = L('s02'); street(A, a, d, .8); A(a, bp(lib('cc0/ambience/AMBAmus_large_agitated_crowd_in_tent_before_performance_CS_USC.mp3', d), 220, 1500), .030, .15, .10); A(a, paper(1.5, 17), .07, .02, .7)
    for i in range(int(d / .108)): A(a + .02 + i * .108 + g.uniform(-.03, .03), step(), g.uniform(.02, .055))
    A(a + 1.50, sweep(1.0, 700, 3400, .5, .3), .045, .1, .3); A(a + 1.55, shimmer(min(1.30, d - 1.5)), .050, .15, .5); [A(a + 1.56 + q, space(tone(.5, f, 7, (1, .3)), 1.0, .5, 6000), .035, .003, .2) for q, f in ((0, 1318), (.10, 1568), (.34, 1976), (.50, 2349), (.72, 2637))]
    # s03: his office
    a = S['s03']; room(A, a, L('s03'), .12); A(a + .04, rub(.28, 900, 8000), .13); A(a + .14, lib('cc0/oga/paper_01.mp3', .5), .07); A(a + .22, cloth(.7), .05, .1, .2); A(a + 1.17, cloth(.35), .04); A(a + 1.62, bp(lib('cc0/oga/paper_03.mp3', .12), 200, 5000), .10); A(a + 2.05, bp(lib('cc0/oga/paper_03.mp3', .10), 200, 4500), .06)
    # s04: into the hand of a farmer
    a = S['s04']; street(A, a, L('s04')); A(a + .02, cloth(.4), .05); A(a + .40, rub(.20, 1000, 8000), .12); A(a + .52, lib('cc0/oga/paper_04.mp3', .4), .09); A(a + .85, cloth(.5), .04); A(a + 1.12, rub(.3, 1000, 7000), .05); [A(a + .1 + .42 * i, step(), .025) for i in range(4)]
    # s05: the pin
    a = S['s05']; room(A, a, L('s05'), .2); A(a + .02, cloth(.5), .06); t = np.arange(int(.14 * SR)) / SR; A(a + .59, norm(np.sin(2 * np.pi * (150 - 300 * t) * t) * np.exp(-t * 42) + .5 * norm(bp(white(.14), 1500, 7000)) * np.exp(-t * 120)), .30, .001, .03); A(a + .60, rub(.10, 1500, 8000), .08); A(a + .68, sweep(.75, 900, 220, .7, .3), .10, .05, .3)
    # s06: macro, the finger on the name
    a = S['s06']; room(A, a, L('s06')); A(a + .3, rub(1.4, 700, 6000), .06, .1, .3); A(a + .1, lib('cc0/oga/paper_01.mp3', .5), .05)
    # s07: the man in Boston comes out of his house
    a = S['s07']; street(A, a, L('s07')); A(a + .1, bp(lib('cc0/oga/paper_04.mp3', .3), 120, 2500), .05); [A(a + .45 + .5 * i, step(), .035) for i in range(int((L('s07') - .5) / .5))]
    # s08: the mail box, the letter goes back
    a = S['s08']; street(A, a, L('s08')); A(a + .25, cloth(.4), .05); A(a + .55, rub(.25, 1200, 7000), .10); t = np.arange(int(.12 * SR)) / SR; A(a + .75, norm(bp(white(.12), 400, 4000)) * np.exp(-t * 60), .08); A(a + 1.05, rub(.3, 1000, 7000), .08)
    # s09 s11 s12: hand to hand
    for k in ('s09', 's11', 's12'):
        a = S[k]; street(A, a, L(k)); A(a + .1, cloth(.5), .05); A(a + .45, rub(.18, 1200, 8000), .11); A(a + .55, lib('cc0/oga/paper_02.mp3', .3), .08); A(a + .9, cloth(.4), .04); [A(a + .2 + .45 * i, step(), .02) for i in range(3)]
    # s10: the red thread on the map
    a = S['s10']; room(A, a, L('s10')); A(a + .2, sweep(L('s10') - .4, 500, 2200, .4, .3), .05, .1, .3); [A(a + .25 + .32 * i, tick(), .05) for i in range(int((L('s10') - .4) / .32))]
    # s13: lost in the gutter
    a = S['s13']; street(A, a, L('s13'), .9); A(a + .1, paper(1.2, 16), .09, .05, .3); A(a + 1.4, bp(lib('cc0/oga/paper_03.mp3', .2), 150, 3000), .10); A(a + 1.55, sweep(.6, 900, 200, .6, .3), .06, .05, .3)
    # s14: six people, hand to hand to the man in the hat
    a = S['s14']; street(A, a, L('s14')); [(A(a + .25 + .5 * i, rub(.16, 1200, 8000), .08), A(a + .3 + .5 * i, cloth(.3), .035)) for i in range(6)]; A(a + L('s14') - .45, shimmer(.5), .05, .05, .2)
    # s15 s16: you, a hundred, ten thousand
    for k, q in (('s15', .6), ('s16', 1.0)):
        a = S[k]; A(a, bp(lib('cc0/ambience/AMBAmus_large_agitated_crowd_in_tent_before_performance_CS_USC.mp3', L(k)), 200, 1800), .028 * q + .01, .2, .2); A(a + .3, sweep(min(1.6, L(k) - .4), 400, 3000, .5, .3), .05, .1, .3); A(a + .5, shimmer(L(k) - .7), .035, .3, .3)
    # s23: the friend who knows everybody
    a = S['s23']; street(A, a, L('s23'), .8); A(a, bp(lib('cc0/ambience/AMBAmus_large_agitated_crowd_in_tent_before_performance_CS_USC.mp3', L('s23')), 220, 1500), .025, .15, .2); A(a + .3, cloth(.6), .05); A(a + 1.0, shimmer(L('s23') - 1.2), .05, .2, .3); A(a + .95, sweep(1.2, 700, 3400, .5, .3), .04, .1, .3)
    # s22: he holds the letter out to you
    a = S['s22']; street(A, a, L('s22')); A(a + .15, cloth(.5), .06); A(a + .45, rub(.2, 1200, 8000), .10); A(a + .55, lib('cc0/oga/paper_02.mp3', .3), .08)
    # s18: the whole world (a short near-silence before it, then one low boom)
    a = S['s18']; A(a, bp(brown(L('s18')), 40, 300), .015, .3, .5); t = np.arange(int(1.4 * SR)) / SR; A(a + .05, norm(np.sin(2 * np.pi * (60 - 18 * t) * t) * np.exp(-t * 2.6)), .22, .005, .3); A(a + .1, shimmer(2.6), .045, .4, .8); A(a + .2, sweep(2.0, 300, 2400, .4, .4), .04, .3, .6)
    return m.y[:m.n]
def opening(d):
    """the trial's first seconds: the six people in the street"""
    m = Mix(d); A = lambda *a, **k: m.add(*a, **k); street(A, 0, d); [(A(.25 + .5 * i, rub(.16, 1200, 8000), .08), A(.3 + .5 * i, cloth(.3), .035)) for i in range(int(d / .5))]; return m.y[:m.n]
