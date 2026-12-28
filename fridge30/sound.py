# sound for the 30 s fridge: every action makes its own sound at its own moment; no music. loader, voice placement and master: ssound.py (own frozen copy)
import os, sys, importlib.util, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); sys.path.insert(0, D)
_s = importlib.util.spec_from_file_location('ssound', D + '/ssound.py'); B = importlib.util.module_from_spec(_s); _s.loader.exec_module(B)
from times import S as SH_, T, at, SPL, HEAD, INS, W as W_, END, rel, CIN as CIN_
S = {q[0]: q[1] for q in SH_}; B.D = D; B.W_ = W_; B.HEAD, B.INS, B.SPL = HEAD, INS, SPL; B.T = T; B.at = at; sys.path[:0] = [R + '/common']; import follow_card12 as FC; B.VOICE = D + '/voice_fast.wav'; B.FOL = FC.VOICE; B.CARD_END = True; B.FLEN = 2.6; CIN = B.CIN = CIN_; CTAP = B.CTAP = CIN + FC.TAP
fx, tone, noise, swoosh, env, filt, SR = B.fx, B.tone, B.noise, B.swoosh, B.env, B.filt, B.SR
nz = lambda d, lo, hi, i=.02, o=.1: env(noise(d, hi, lo), min(i, d / 3), min(o, d / 2))
def hum(d, f=98, k=1.0): t = np.arange(int(d * SR)) / SR; return env((np.sin(2 * np.pi * f * t) * .6 + np.sin(4 * np.pi * f * t) * (0 if os.environ.get('EN') else .25) + noise(d, 900, 120)[:len(t)] * .5) * k, .08, .12)
def build(DUR, FULL):
    mix = np.zeros(int((DUR + 3) * SR), np.float32); g = np.random.default_rng(5)
    def add(t, a, v): i = max(0, int(t * SR)); a = a[int(max(0, -t) * SR):]; a = a[:max(0, len(mix) - i)]; mix[i:i + len(a)] += a * v
    room = lambda a, b: add(a, nz(b - a, 90, 700, .3, .4), .025)
    room(0, DUR)
    # 1: the friend on the cutlet mountain: crunchy bites, chewing
    for t in (.52, 1.47): add(t, fx('paper_02', 1.6, dur=.18, hp=900), .10); add(t, nz(.10, 1800, 7000, .003, .06), .05)
    for t in np.arange(.75, 2.0, .22): add(t, nz(.07, 400, 2400, .005, .05), .04)
    # 2: the plate in the sun: a fly buzzes in, the smell rises
    s = S['f02']; bz = lambda d, f0, f1: env(filt(np.sign(tone(d, f0, f1)) * .4 + tone(d, f0 * 2, f1 * 2) * .2, 2600, 180), .08, .1); add(s + .25, bz(1.2, 168, 212), .07); add(s + rel('f02', 'מסריחים') - .1, nz(.9, 200, 1200, .2, .5), .04)
    # 3: the icebox door creaks open, the plate slides onto the zinc shelf, ice clinks
    s = S['f03']; add(s + .05, fx('door_open', 1.0, dur=1.0), .16); add(s + 1.55, fx('dishes_01', 1.1, dur=.3), .14); [add(s + .9 + .12 * i, fx('glass_0%d' % (1 + i % 5), 1.4, dur=.2), .04) for i in range(4)]
    # 4: time-lapse melting: drips; then a bag of ice thumps in
    s = S['f04']; [add(s + .2 + .23 * i + .05 * g.random(), fx('plop_0%d' % (1 + i % 2), 1.3 + .3 * g.random(), dur=.2), .05) for i in range(int((rel('f04', 'נמאס')) / .23))]; tb = s + rel('f04', 'נמאס'); add(tb + .25, fx('sfx100v2_hit_02', .7, dur=.4), .15); add(tb + .25, fx('glass_03', .9, dur=.4), .07)
    if FULL or DUR > S['f05'] + .1:
        s = S['f05']; [add(s + .05 + .18 * i, fx('metal_0%d' % (1 + i % 9), 1.6, dur=.15), .035) for i in range(8)]; tp = s + rel('f05', 'נוזל'); add(tp + .15, nz(1.4, 300, 2500, .1, .4), .05)
        s = S['f06']; tw = s + rel('f06', 'שואב'); add(tw - .1, swoosh(1.2, 700), .10); add(tw + .4, nz(1.6, 2500, 9000, .3, .6), .03)
        s = S['f07']; tg = s + rel('f07', 'לגז'); add(tg - .2, fx('sfx100v2_air_01', 1.0, dur=1.6), .12)
        s = S['f08']; t1 = s + rel('f08', 'שדוחס'); add(s + .35, fx('sfx100v2_hit_01', .8, dur=.3), .14); add(t1, fx('machine_01', 1.0, dur=1.4), .10); add(t1 + .3, tone(.6, 80, 55, 4), .10)
        s = S['f09']; add(s, nz(S['f10'] - s, 200, 3000, .3, .5), .05); add(s + rel('f09', 'נוזל', 1), fx('plop_02', .9, dur=.3), .06)
        s = S['f10']; add(s, nz(S['f11'] - s, 1500, 6000, .3, .5), .025)
        s = S['f11']; [add(s + q, fx('door_close_0%d' % (1 + i % 4), 1.0, dur=.5), .14) for i, q in enumerate((.1, rel('f11', 'הקירות') - .1, rel('f11', 'הקירות') + .1))]; add(s + rel('f11', 'הדלת') - .1, fx('door_close_02', .9, dur=.6), .18)
        s = S['f12']; add(s, hum(S['f13'] - s, 110, 1.0), .04); [add(s + .3 + .18 * i * (1 - i / 30), (nz(.03, 1800 + 300 * (i % 4), 6000, .002, .02) if EN else (fx('click-soft', (1.05, 1.32, 1.18, 1.45, 1.1, 1.27, 1.39)[i % 7], dur=.06) * (.6 + .4 * ((i * 7) % 5) / 4) if os.path.exists(B.SX + 'click-soft.mp3') else nz(.03, 2000, 6000, .002, .02))), .03) for i in range(14)]
        s = S['f13']; ts = s + rel('f13', 'שמכבה'); add(s, hum(ts - s + .3, 98, 1.0), .05); add(ts, fx('switch_02', 1.0, dur=.2), .18)
        s = S['f14']; [add(s + t, fx('paper_02', 1.6, dur=.18, hp=900), .09) for t in (.55, 1.45)]
        s = S['f15']; add(s + .1, fx('door_close_01', 1.0, dur=.6), .10); add(s + .4, swoosh(1.0, 500), .08)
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
    f = B.load(D + '/en/follow.wav'); r = lambda a: np.sqrt(np.mean(a[np.abs(a) > .02] ** 2)); i = int(CIN * SR)
    if i < len(m): f = f[:len(m) - i] * r(m) / r(f); m[i:i + len(f)] += f
    return m[:int(DUR * SR)]
B.voice = voice_en if EN else voice; B.build = build
def master(DUR, out, FULL, sv=2.2):
    import subprocess; B.master(DUR, out + '.m.wav', FULL, sv); subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', out + '.m.wav', '-af', 'aresample=192000,alimiter=limit=0.76:attack=2:release=40:level=false,aresample=48000', out])
