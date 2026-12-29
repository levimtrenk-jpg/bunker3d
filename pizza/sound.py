# sound of the pizza short: the box, the dough, the wheel, the ruler, cardboard folding; no music. loader and master: shalom/sound.py
import os, sys, importlib.util, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); sys.path.insert(0, D)
_s = importlib.util.spec_from_file_location('ssound', R + '/shalom/sound.py'); B = importlib.util.module_from_spec(_s); _s.loader.exec_module(B)
from times import S as SH_, T, at, SPL, HEAD, INS, W as W_, END, rel, CIN as CIN_
S = {q[0]: q[1] for q in SH_}; EN = bool(os.environ.get('EN')); B.D = D; B.W_ = W_; B.HEAD, B.INS, B.SPL = HEAD, INS, SPL; B.T = T; B.at = at; sys.path[:0] = [R + '/common']; import follow_card12 as FC; B.FOL = FC.VOICE; CIN = B.CIN = CIN_; CTAP = B.CTAP = CIN + FC.TAP
if EN: import retime as RT; FC.english(); CIN = B.CIN = RT.CIN; CTAP = B.CTAP = RT.CTAP; B.FOL = R + '/qr/en/follow12.wav'
fx, noise, swoosh, env, tone, SR = B.fx, B.noise, B.swoosh, B.env, B.tone, B.SR
def build(DUR, FULL):
    mix = np.zeros(int((DUR + 3) * SR), np.float32)
    def add(t, a, v, raw=False): t = RT.to_en(t) if EN and not raw else t; i = max(0, int(t * SR)); a = a[:max(0, len(mix) - i)]; mix[i:i + len(a)] += a * v * 4.3
    add(0, env(noise(DUR + 1, 380, 80), .02, .6), .035)          # a quiet room
    thud = fx('sfx100v2_wood_hit_03', .55, lp=700, dur=.3, hp=90); card = fx('paper_02', .75, hp=200, lp=5000, dur=.45); tap = fx('sfx100v2_wood_04', 1.1, lp=3000, hp=150, dur=.2)
    wet = fx('plop_01', .62, lp=2200, hp=120, dur=.4); cut = fx('paper_03', .8, hp=700, dur=.36); coin = fx('sfx100v2_metal_hit_01', 2.9, hp=1500, dur=.14); tick = fx('switch_02', 1.6, hp=900, dur=.06)
    # 1 the pizza lands in the box, one slice is pulled
    add(.42, thud, .26); add(.43, card, .09); g = S['k01'] + rel('k01', 'ואוכלים'); add(g - .15, tap, .07); add(g + .20, wet, .12); add(g + .35, fx('paper_04', .7, hp=400, dur=.7), .05)
    # 2 the dough: three presses, the throw, two turns in the air, the landing
    t1 = rel('k02', 'מסובבים') - .10; t2 = rel('k02', 'הצדדים') + .25
    for i in range(3): add(S['k02'] + t1 * (i + .5) / 3, thud, .10); add(S['k02'] + t1 * (i + .5) / 3, wet, .05)
    add(S['k02'] + t1, swoosh(.45, 800), .08)
    for i in range(1, 4): add(S['k02'] + t1 + (t2 - t1) * i / 4, swoosh(.30, 600), .045)
    add(S['k02'] + t2 - .03, thud, .18); add(S['k02'] + t2, fx('sfx100v2_footstep_wet_01', .8, lp=1800, dur=.3), .10)
    # 3 the tug of war
    for i in range(4): add(S['k03'] + .25 + i * .50, tap, .08); add(S['k03'] + .30 + i * .50, card, .035)
    # 4 four cuts, then the slices part
    for i in range(4): add(S['k04'] + .08 + i * .50, cut, .15)
    add(S['k04'] + rel('k04', 'אותה') - .1, swoosh(.45, 900), .06); add(S['k04'] + rel('k04', 'אותה'), wet, .07)
    # 5 the steel ruler slides up to the crust
    r0 = S['k05'] + rel('k05', 'תסתכלו') - .05; add(S['k05'] + .05, card, .06); add(r0, fx('sfx100v2_metal_02', 1.5, hp=600, dur=.5), .05); add(r0 + .52, coin, .08)
    add(S['k06'] - .14, swoosh(.34, 900), .08)
    # 7 the tray, the lid opens
    o = S['k07'] + rel('k07', 'אפילו') - .35; add(S['k07'] + .05, fx('dishes_02', 1.0, hp=300, dur=.3), .05); add(o, card, .13); add(o + .55, tap, .08)
    # 8 the pizzeria: the clock races, coins pile up
    for i in range(int(2.5 / .16)): add(S['k08'] + .05 + i * .16, tick, .06)
    for i in range(16): add(S['k08'] + .34 + i * .12, coin, .05 + .02 * (i % 3))
    # 9 the board folds: two pairs of walls, the lid, the flap
    f = S['k09'] + rel('k09', 'מקפלים') - .10
    for dt, v in ((.02, .11), (.24, .11), (.66, .13)): add(f + dt, card, v); add(f + dt + .36, tap, .11)
    add(f + 1.30, thud, .14)
    # 10 the round box comes apart
    add(S['k10'] + .15, swoosh(.5, 1100), .07)
    for i in range(3): add(S['k10'] + .30 + i * .14, fx('pop', .7 + .12 * i, lp=2500), .07); add(S['k10'] + .30 + i * .14, card, .04)
    # 11 the slice is pulled from the square, then everything goes back
    g = S['k11'] + rel('k11', 'שולפים'); add(g - .05, tap, .07); add(g + .30, wet, .13); add(g + .45, fx('paper_04', .65, hp=400, dur=1.0), .05)
    add(END - 2.0, swoosh(.55, 700), .05); add(END - .75, swoosh(.6, 900), .06)
    if FULL: [add(a, B.load(p), v * .16 / 4.3, True) for a, p, v in FC.sfx(CIN, CTAP)]
    return mix[:int(DUR * SR)]
def _v(DUR):          # our one take, in one piece, the follow line after it
    mix = np.zeros(int((DUR + 5) * SR), np.float32); v = B.load(D + ('/voice_fast_en.wav' if EN else '/voice_fast.wav')); r = lambda a: np.sqrt(np.mean(a[np.abs(a) > .02] ** 2))
    def put(t, a): i = int(t * SR); a = a[:max(0, len(mix) - i)]; mix[i:i + len(a)] += a
    put(HEAD, env(v, .002, .01)); f = B.load(B.FOL)[:int(FC.LEN * SR)]; put(CIN, f * r(v) / r(f)); return mix[:int(DUR * SR)]
B.voice = lambda DUR, trial=None: _v(DUR); B.build = build
def master(DUR, out):
    import subprocess; B.master(DUR, out + '.m.wav', True, 1.0); subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', out + '.m.wav', '-af', 'aresample=192000,alimiter=limit=0.76:attack=2:release=40:level=false,aresample=48000', out])
if __name__ == '__main__': master(RT.END if EN else END, sys.argv[1])
