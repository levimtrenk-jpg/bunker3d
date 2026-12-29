# sound for the 30 s fridge: every action makes its own sound at its own moment; no music. loader, voice placement and master: ssound.py (own frozen copy)
import os, sys, importlib.util, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); sys.path.insert(0, D)
_s = importlib.util.spec_from_file_location('ssound', D + '/ssound.py'); B = importlib.util.module_from_spec(_s); _s.loader.exec_module(B)
from times4 import S as SH_, T, at, SPL, HEAD, INS, W as W_, END, rel, CIN as CIN_
S = {q[0]: q[1] for q in SH_}; B.D = D; B.W_ = W_; B.HEAD, B.INS, B.SPL = HEAD, INS, SPL; B.T = T; B.at = at; sys.path[:0] = [R + '/common']; import follow_card12 as FC; B.VOICE = D + '/voice_fast.wav'; B.FOL = FC.VOICE; B.CARD_END = True; B.FLEN = 2.6; CIN = B.CIN = CIN_; CTAP = B.CTAP = CIN + FC.TAP
fx, tone, noise, swoosh, env, filt, SR = B.fx, B.tone, B.noise, B.swoosh, B.env, B.filt, B.SR
nz = lambda d, lo, hi, i=.02, o=.1: env(noise(d, hi, lo), min(i, d / 3), min(o, d / 2))
def hum(d, f=98, k=1.0): t = np.arange(int(d * SR)) / SR; return env((np.sin(2 * np.pi * f * t) * .6 + np.sin(4 * np.pi * f * t) * (0 if os.environ.get('EN') else .25) + noise(d, 900, 120)[:len(t)] * .5) * k, .08, .12)
def build(DUR, FULL):
    mix = np.zeros(int((DUR + 3) * SR), np.float32); g = np.random.default_rng(5)
    def add(t, a, v): i = max(0, int(t * SR)); a = a[int(max(0, -t) * SR):]; a = a[:max(0, len(mix) - i)]; mix[i:i + len(a)] += a * v
    room = lambda a, b: add(a, nz(b - a, 90, 700, .3, .4), .025)
    room(0, DUR)
    C = lambda n: S[n] < DUR + .05
    thud = lambda t, v=1.0: (add(t, fx('sfx100v2_wood_hit_0%d' % (1 + int(t * 7) % 3), 1.0 + .08 * (int(t * 13) % 3), dur=.35), .22 * v), add(t, fx('metal_0%d' % (1 + int(t * 11) % 9), 1.7, dur=.10), .06 * v), add(t + .04, nz(.12, 1500, 6000, .002, .09), .025 * v))
    # 1: the camera rushes up the pile, a crunchy bite, chewing
    add(0, swoosh(.8, 500), .12)
    for t in (.52, 1.47): add(t, fx('paper_02', 1.6, dur=.18, hp=900), .13); add(t, nz(.10, 1800, 7000, .003, .06), .06)
    for t in np.arange(.75, 1.45, .22): add(t, nz(.07, 400, 2400, .005, .05), .04)
    # 2: flies, a sniff, then he throws his head back
    s = S['w02']; bz = lambda d, f0, f1: env(filt(np.sign(tone(d, f0, f1)) * .4 + tone(d, f0 * 2, f1 * 2) * .2, 2600, 180), .08, .1); ts = rel('w02', 'מסריחים')
    add(s + .05, bz(1.0, 168, 205), .05); add(s + 1.0, bz(1.1, 205, 176), .04); [add(s + .55 + .24 * i, nz(.15, 1500, 5200, .05, .06), .045) for i in range(2)]; add(s + ts + .05, swoosh(.4, 900), .13)
    # 3: hammer blows, sawdust
    s = S['v03']; [thud(s + (h - .25) / 1.45) for h in (.55, 1.15, 1.75) if 0 <= (h - .25) / 1.45 < .93]
    # 4: ice pours in and rattles, then drips
    s = S['v04']; [add(s + .12 + .035 * i + .02 * g.random(), fx('glass_0%d' % (1 + i % 5), 1.3 + .7 * g.random(), dur=.16), .055 * (1 - i / 34)) for i in range(26)]; [add(s + 1.12 + .10 * i + .04 * g.random(), fx('plop_0%d' % (1 + i % 2), 1.3 + .4 * g.random(), dur=.18), .055) for i in range(9)]
    # 5: tapping the copper clips
    s = S['v05b']; [(thud(s + (h - .30) / 1.55, .7), add(s + (h - .30) / 1.55, fx('metal_0%d' % (2 + int(h * 3) % 7), 1.1, dur=.35), .08)) for h in (.7, 1.45, 2.2) if (h - .30) / 1.55 < 1.5]; add(s, nz(1.4, 700, 2600, .2, .4), .018)
    # 6: the cold liquid races round the pipe
    s = S['w05']; add(s, swoosh(1.0, 900), .10); add(s, nz(2.1, 300, 2600, .15, .5), .05); [add(s + .15 + .09 * i + .04 * g.random(), fx('plop_0%d' % (1 + i % 2), 1.7 + .7 * g.random(), dur=.12), .032) for i in range(20)]
    if C('w06'): s = S['w06']; add(s + rel('w06', 'שואב') - .1, swoosh(1.2, 700), .10); add(s + .4, nz(2.3, 2500, 9000, .5, .8), .028); [add(s + .6 + .13 * i, fx('glass_0%d' % (1 + i % 5), 2.2, dur=.08), .012) for i in range(14)]
    if C('w07'): s = S['w07']; tb = s + rel('w07', 'לבעבע'); tg = s + rel('w07', 'לגז'); [add(tb + .07 * i + .04 * g.random(), fx('plop_0%d' % (1 + i % 2), 1.4 + .8 * g.random(), dur=.15), .042) for i in range(int((S['v05'] - tb) / .07))]; add(tg - .2, fx('sfx100v2_air_01', 1.0, dur=1.6), .13)
    chug = lambda a, b, v: [(add(t, tone(.12, 78, 52, 4), v), add(t + .06, nz(.07, 500, 2600, .01, .05), v * .35)) for t in np.arange(a, b, .2)]
    if C('v05'): chug(S['v05'], S['w08'], .10); add(S['v05'], swoosh(.6, 600), .10); add(S['v07'], fx('machine_01', 1.0, dur=1.5), .10)
    if C('w08'): add(S['w08'], nz(S['v08'] - S['w08'], 200, 3000, .3, .5), .05); add(S['w08'] + rel('w08', 'נוזל', 1), fx('plop_02', .9, dur=.3), .06)
    if C('v08'): add(S['v08'] + .1, nz(1.9, 3000, 11000, .05, .5), .06)
    if C('v09'): add(S['v09'], nz(S['v10'] - S['v09'], 1200, 4500, .4, .5), .03)
    if C('v10'): s = S['v10']; add(s + .18, nz(2.75, 1200, 7500, .06, .3), .08); [add(s + .5 + .2 * i, fx('plop_01', .7 + .25 * g.random(), dur=.22), .045) for i in range(12)]
    if C('v11'): chug(S['v11'], S['v12'], .11); [add(S['v11'] + .1 + .07 * i, fx('glass_0%d' % (1 + i % 5), 2.0 + .3 * g.random(), dur=.07), .02) for i in range(24)]
    if C('v12'): s = S['v12']; chug(s, s + 2.4, .09); [add(s + .95 + .09 * i, fx('click-soft', 1.1 + .05 * i, dur=.05), .07) for i in range(8)]; add(s + 2.4, fx('switch_02', 1.0, dur=.2), .18)
    if C('w13'): add(S['w13'], nz(1.7, 400, 2200, .4, .6), .035)
    if C('v13'): s = S['v13']; add(s + .55, fx('door_close_01', 1.0, dur=.7), .20); add(s + .2, swoosh(.5, 500), .10); [add(s + t, fx('paper_02', 1.6, dur=.18, hp=900), .12) for t in (1.4, 1.9)]
    return mix[:int(DUR * SR)]
_v = B.voice
def voice(DUR, trial=None): return _v(max(DUR, 52))[:int(DUR * SR)]
EN = bool(os.environ.get('EN'))
def voice_en(DUR, trial=None):
    import en, narration as NR
    m = np.zeros(int((DUR + 3) * SR), np.float32); P = en.fit(CIN)[0]; print('voice file:', D + '/en/take.mp3')
    for x, t in P:
        x = np.interp(np.arange(int(len(x) * SR / NR.SR)) * NR.SR / SR, np.arange(len(x)), x)
        x = x.astype(np.float32); i = int(t * SR)
        if i < len(m): x = x[:len(m) - i]; m[i:i + len(x)] += x
    return m[:int(DUR * SR)]
B.voice = voice_en if EN else voice; B.build = build
def master(DUR, out, FULL, sv=2.2):
    import subprocess; B.master(DUR, out + '.m.wav', FULL, sv); subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', out + '.m.wav', '-af', 'aresample=192000,alimiter=limit=0.76:attack=2:release=40:level=false,aresample=48000', out])
