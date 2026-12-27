# sound: every action makes its own sound at its own moment; no music. loader, voice placement and master: ssound.py (own frozen copy)
import os, sys, importlib.util, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); sys.path.insert(0, D)
_s = importlib.util.spec_from_file_location('ssound', D + '/ssound.py'); B = importlib.util.module_from_spec(_s); _s.loader.exec_module(B)
from times import S as SH_, T, at, SPL, HEAD, INS, W as W_, END, rel
S = {q[0]: q[1] for q in SH_}; B.D = D; B.W_ = W_; B.HEAD, B.INS, B.SPL = HEAD, INS, SPL; B.T = T; B.at = at; sys.path[:0] = [R + '/common']; import follow_card12 as FC; B.VOICE = D + '/voice_fast.wav'; B.FOL = FC.VOICE; CIN = B.CIN = T(SPL) + .05; CTAP = B.CTAP = CIN + FC.TAP
fx, tone, noise, swoosh, env, filt, SR = B.fx, B.tone, B.noise, B.swoosh, B.env, B.filt, B.SR
nz = lambda d, lo, hi, i=.02, o=.1: env(noise(d, hi, lo), min(i, d / 3), min(o, d / 2))
def drip(f=1.0, d=.09): t = np.arange(int(d * SR)) / SR; p = 2 * np.pi * np.cumsum(620 * f + 900 * f * (t / d) ** 2) / SR; return env(np.sin(p) * np.exp(-34 * t), .002, .02)          # one drop: a short tone that jumps up
def wind(d, seed=0, lo=140, hi=620): t = np.arange(int(d * SR)) / SR; return env(noise(d, hi, lo) * (.55 + .30 * np.sin(1.7 * t + seed) + .15 * np.sin(4.1 * t + 2 * seed)), .05, .25)
def build(DUR, FULL):
    mix = np.zeros(int((DUR + 3) * SR), np.float32); g = np.random.default_rng(5)
    def add(t, a, v): i = max(0, int(t * SR)); a = a[int(max(0, -t) * SR):]; a = a[:max(0, len(mix) - i)]; mix[i:i + len(a)] += a * v
    cloth = lambda d=.35, hi=2600: nz(d, 420, hi, .06, .2)
    # 1: drops squeeze out of the clay, one by one, a trickle runs down; then the camera flies back into the wind
    s = S['s01']; add(0, nz(1.6, 90, 400, .02, .3), .05)
    for i, t in enumerate((.02, .20, .33, .52, .70, .83, 1.02, 1.18, 1.34)): add(t, drip(.85 + .5 * g.random()), .10 + .05 * (i % 3 == 0)); add(t, nz(.05, 1500, 5000, .003, .03), .03)
    [add(t, nz(.42, 1800, 6500, .08, .22), .035) for t in (.26, .92)]
    add(1.36, swoosh(.70, 620), .34); add(1.42, tone(.5, 72, 46, 6), .16); add(1.55, wind(S['s03'] - 1.55, 1), .15);
    add(1.75, nz(1.0, 2600, 7000, .3, .5), .020)
    # 2: steps in the sand, the crate lands on the stone, dust, eggplants knock; he straightens up and wipes his forehead
    s = S['s02']; t0 = s + rel('s02', 'במדבר') + .05; add(s + .04, nz(.16, 300, 2200, .01, .12), .22); add(t0 - .22, cloth(.3), .08)
    add(t0, fx('sfx100v2_wood_hit_03', .72, dur=.35), .34); add(t0, tone(.18, 92, 56, 16), .34); add(t0 + .02, nz(.20, 700, 4200, .004, .16), .13); [add(t0 + .05 + .06 * i, fx('sfx100v2_wood_04', .8 + .12 * i, dur=.10), .10 - .02 * i) for i in range(4)]
    add(t0 + .34, cloth(.50), .09); add(t0 + .84, cloth(.55, 3600), .10); add(t0 + .95, nz(.55, 300, 1500, .15, .3), .05)
    # 3: three days in two seconds: each sweep of light is a gust, the nights chirp, the skin creases; a fly comes in and lands
    s = S['s03']; e = s + rel('s03', 'רקובים') + .10
    for k in (0, .34, .68): d0 = s + .10 + k * 2.2; add(d0, swoosh(.62, 520 + 300 * k), .22)
    for d0 in (s + .72, s + 1.42, s + 2.02): t = np.arange(int(.34 * SR)) / SR; add(d0, env(np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 31 * t) > .1), .04, .1), .022)
    for i in range(9): add(s + .45 + i * .20 + .05 * g.random(), fx('paper_01', .75 + .3 * g.random(), dur=.12, hp=500), .035 + .006 * i)
    bz = lambda d, f0, f1: env(filt(np.sign(tone(d, f0, f1)) * .4 + tone(d, f0 * 2, f1 * 2) * .2, 2600, 180), .08, .04); add(e - .62, bz(.68, 168, 212), .10); add(e + .06, bz(max(.1, S['s04'] - e - .1), 190, 180) * .5, .035)
    # 4: a swallow, he stops; the palm lands on the wet jar
    s = S['s04']; add(s, wind(S['s05'] - s, 3), .10); w = s + rel('s04', 'שבכד'); k = s + rel('s04', 'קרירים')
    for t in (.06, .30): add(s + t, env(tone(.10, 210, 120, 14, ((2, .3),)), .01, .04), .20); add(s + t + .03, drip(.45, .10), .10)
    add(s + .50, cloth(.35), .08); add(s + .62, nz(.30, 700, 2600, .10, .14), .06); add(s + .86, drip(.8), .07); add(k - .30, cloth(.32), .08); add(k + .02, nz(.10, 300, 2600, .003, .08), .20); add(k + .02, tone(.12, 150, 92, 22), .22); [add(k + .10 + .11 * i, drip(1.0 + .2 * i), .07) for i in range(3)]
    # 5: inside the wall: muffled, water creeps between the grains, beads pop out, dry with a fizz, and the heat goes with them
    s = S['s05']; L = S['s06'] - s; add(s - .08, swoosh(.45, 420), .26); add(s, nz(L, 40, 170, .1, .2), .12); c = s + rel('s05', 'החרס') + .10; d_ = s + rel('s05', 'מתייבשים'); h = s + rel('s05', 'לוקחים')
    for i in range(16): t = s + .06 + (c - s) * (i / 16) ** .9; add(t, filt(drip(.30 + .35 * g.random(), .10 + .05 * g.random()), 1500), .13)
    add(s + .05, nz(c - s, 300, 1300, .1, .1), .06); [add(c - .16 + .07 * i, drip(.8 + .12 * i), .10) for i in range(6)]
    add(d_, nz(S['s06'] - d_, 3800, 9000, .25, .25), .050); [add(d_ + .1 + 1.35 * g.random(), nz(.03, 4000, 10000, .002, .02), .05) for i in range(26)]; add(h, env(tone(.7, 430, 210, h=((2, .25),)), .12, .3), .045); add(h - .05, swoosh(.8, 760), .11)
    if FULL or DUR > S['s06'] + .1: import sound_b; sound_b.build(add, S, rel, {**globals(), 'FC': FC, 'B': B, 'CIN': CIN, 'CTAP': CTAP}, g)
    return mix[:int(DUR * SR)]
_v = B.voice
def voice(DUR, trial=None): return _v(max(DUR, 58))[:int(DUR * SR)]
EN = bool(os.environ.get('EN'))
def voice_en(DUR, trial=None):
    import en, narration as NR
    m = np.zeros(int((DUR + 3) * SR), np.float32); P = en.fit(CIN)[0]; print('voice file:', D + '/en/take.mp3')
    for x, t in P:
        x = np.interp(np.arange(int(len(x) * SR / NR.SR)) * NR.SR / SR, np.arange(len(x)), x)
        x = x.astype(np.float32); i = int(t * SR)
        if i < len(m): x = x[:len(m) - i]; m[i:i + len(x)] += x
    f = B.load(D + '/en/follow.wav'); r = lambda a: np.sqrt(np.mean(a[np.abs(a) > .02] ** 2)); i = int(CIN * SR)
    if i < len(m): f = f[:len(m) - i] * r(m) / r(f); m[i:i + len(f)] += f
    return m[:int(DUR * SR)]
B.voice = voice_en if EN else voice; B.build = build
def master(DUR, out, FULL, sv=1.0):
    import subprocess; B.master(DUR, out + '.m.wav', FULL, sv); subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', out + '.m.wav', '-af', 'aresample=192000,alimiter=limit=0.76:attack=2:release=40:level=false,aresample=48000', out])
