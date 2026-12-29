# every action on screen has its own sound; no music. loader and master: shalom/sound.py
import os, sys, importlib.util, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); sys.path.insert(0, D)
_s = importlib.util.spec_from_file_location('ssound', R + '/shalom/sound.py'); B = importlib.util.module_from_spec(_s); _s.loader.exec_module(B)
from times import S as SH_, T, at, HEAD, W as W_, END, rel
S = {q[0]: (q[1], q[2]) for q in SH_}; fx, noise, swoosh, env, filt, SR, tone = B.fx, B.noise, B.swoosh, B.env, B.filt, B.SR, B.tone
def build(DUR, FULL):
    mix = np.zeros(int((DUR + 3) * SR), np.float32); g = np.random.default_rng(5)
    def add(t, a, v): i = max(0, int(t * SR)); a = a[:max(0, len(mix) - i)]; mix[i:i + len(a)] += a * v * 3.0
    def rub(n, hz, v, f=1700, t0=0.0):          # rubber on paper: one scrape per stroke, in step with the picture
        a, b = S[n]; d = b - a - t0; x = noise(d, f, f * .25); t = np.arange(len(x)) / SR + t0; x = x * np.abs(np.cos(2 * np.pi * hz * t)) ** 1.6; add(a + t0, env(x / (np.abs(x).max() + 1e-6), .03, .12), v)
    add(0, env(noise(DUR + 1, 380, 50), .02, .6), .045)
    rub('s1', 1.9, .11); rub('s1b', 2.6, .14, 2000)
    for k in range(6): add(S['s1b'][0] + .35 + .38 * k, fx('paper_03', 1.5 + .1 * (k % 3), dur=.22), .045)          # the page creases
    rub('s2', 2.6, .10)
    add(S['s3'][0] - .12, swoosh(.3, 900), .10)
    for k in range(34): t = S['s3'][0] + .2 + g.random() * 1.5; add(t, env(noise(.03, 5200, 1800), .001, .02), .05 + .05 * g.random())          # grains land
    a, b = S['s4']; x = noise(b - a, 700, 90); add(a, env(x / np.abs(x).max(), .25, .2), .12)
    for k in range(9): add(a + .3 + .25 * k + .05 * g.random(), env(noise(.05, 2600, 600), .002, .03), .07)
    a, b = S['s5']; add(a + .05, fx('plop_01', .85, dur=.45), .20); add(a + .4, fx('sfx100v2_loop_water_01', .6, dur=2.6), .06); add(a + 1.1, fx('plop_02', 1.3, dur=.25), .07)
    add(S['s6'][0] - .12, swoosh(.3, 900), .09); rub('s6', 2.2, .17, 2600); t = S['s6'][0] + rel('s6', 'ולפעמים'); add(t - .03, fx('paper_01', 1.25, dur=.7), .30); add(t + .02, fx('paper_04', .9, dur=.5), .16)
    rub('s7', 2.4, .09, 1500); a, b = S['s7']; add(a + .5, env(noise(b - a - .6, 6500, 3000), .9, .5), .018)
    a, b = S['s8']; add(a - .15, swoosh(.35, 700), .12); add(a, fx('door_open', 1.0, dur=.6), .09); h = tone(b - a, 58, 58, 0, ((2, .5), (3, .2))); add(a, env(h, .2, .25), .035); add(a, env(noise(b - a, 3200, 900), .3, .3), .035)
    for k in range(16): add(a + .5 + g.random() * (b - a - .9), env(noise(.018, 8000, 3500), .001, .012), .08)          # frost crackles
    a, b = S['s9']; add(a + .1, fx('paper_02', 1.2, dur=.5), .08); add(a + b * 0 + 1.55, fx('sfx100v2_hit_01', 1.2, dur=.25), .11)
    return mix[:int(DUR * SR)]
def _v(DUR, trial=None):
    mix = np.zeros(int((DUR + 5) * SR), np.float32); v = B.load(D + '/voice_fast.wav'); i = int(HEAD * SR); v = v[:len(mix) - i]; mix[i:i + len(v)] += env(v, .002, .01); return mix[:int(DUR * SR)]
B.voice = _v; B.build = build; B.TRIAL = False
def master(DUR, out):
    import subprocess; B.master(DUR, out + '.m.wav', True, 1.0); subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', out + '.m.wav', '-af', 'aresample=192000,alimiter=limit=0.76:attack=2:release=40:level=false,aresample=48000', out])
