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
    wet = lambda r=.62, d=.4: fx('plop_01', r, lp=2200, hp=120, dur=d); wood = fx('sfx100v2_wood_hit_03', .7, lp=900, dur=.3); tick = fx('switch_02', 1.3, dur=.08); snap = fx('tools_05', 1.3, dur=.2); page_ = fx('paper_04', .8, hp=300, dur=.9); pop = lambda r=1.0: fx('pop', r, lp=2600)
    def ooze(d): e = env(noise(d, 1100, 180), .1, min(.3, d * .4)); t = np.arange(len(e)) / SR; return e * (.65 + .35 * np.sin(2 * np.pi * 7 * t + 2 * np.sin(2 * np.pi * 1.3 * t)))
    s = lambda n: S[n]; w = lambda n, x, k=0: S[n] + rel(n, x, k)
    add(0, ooze(2.3), .13); add(.05, wet(.7), .05); add(1.3, wet(.8), .04)          # 1 paste rolls on to the brush
    add(s('b02') + .05, swoosh(.6, 700), .07); add(s('b02') + .08, snap, .07); add(s('b02') + 1.0, wood, .07)          # 2 the front half slides away
    t = w('b03', 'ממלא') - .1; add(t - .05, tick, .10); add(t, ooze(1.75), .16); add(t, env(tone(1.7, 92, 138, 0, ((2, .3),)), .2, .2), .03); k = w('b03', 'שם') - .1; add(k, tick, .10); add(k, ooze(.85), .16); add(k + .85, wet(.8), .08); add(k + .9, swoosh(.5, 900), .05)
    for n in ('b04', 'b06', 'b08'):          # squeezing
        t = w(n, 'לוחץ') - .1 if n != 'b06' else s(n) + .15; add(t, fx('plop_02', .5, lp=900, dur=.4), .12); d = {'b04': s('b05'), 'b06': s('b07'), 'b08': s('b09')}[n] - t - .1; add(t + .15, ooze(d), .11)
    add(w('b04', 'ואחריה'), wet(.75), .06); t = w('b05', 'מכניס') - .1; add(t, env(noise(1.7, 2600, 500), .1, .4), .05); add(t + .75, wet(.55, .5), .12); add(t + 1.68, tick, .12); add(w('b06', 'תקועה'), wet(.5), .08)
    dd = (s('b08') - s('b07')) / 6
    for i in range(6): add(s('b07') + (i + .40) * dd, pop(.8 + .07 * i), .11); add(s('b07') + (i + .40) * dd, tick, .08); add(s('b07') + (i + .75) * dd, env(noise(.14, 5000, 1500), .03, .08), .025)
    thud = fx('sfx100v2_wood_hit_03', .55, lp=700, dur=.35)          # action cut: landings, splashes, the pipe rammed in three blows
    for n, h in (('b02', .26), ('b03', .28)): add(s(n) + h, thud, .13); add(s(n) + h + .33, thud, .05); add(s(n) + .02, swoosh(.26, 900), .05)
    add(s('b10') + .32, thud, .08); m = w('b05', 'מכניס'); add(s('b05'), swoosh(.4, 1100), .05)
    for x in (.18, .80, 1.46): add(m + x, thud, .09); add(m + x + .02, wet(.6, .3), .09)
    spl = lambda t0: [add(t0 + q, wet(.9 + .15 * i, .18), .045) for i, q in enumerate((0, .07, .16, .30, .41))]; [spl(q) for q in (1.80, w('b02', 'אז') - 1.2, w('b03', 'ממלא') + .1, w('b03', 'שם') + .1, w('b04', 'לוחץ') + .1, w('b04', 'ואחריה'), s('b06') + .6, w('b08', 'והיא') + .75, s('b09') + .2)]
    for i in range(5): add(s('b11') + .15 + i * .273, env(noise(.2, 4200, 1200), .04, .1), .035)          # brushing strokes
    t = w('b08', 'והיא'); [add(t + .10 * i, wet(.8 + .06 * i, .25), .06) for i in range(6)]
    add(s('b09'), ooze(s('b10') - s('b09')), .11); add(s('b10') - .12, page_, .13); add(s('b10') + .32, wood, .08); add(s('b11') - .08, swoosh(.35, 900), .06)
    for i in range(3): add(w('b11', 'תספור') + .1 + .25 * i, pop(1.2 + .12 * i), .06)
    add(END - 3.2, swoosh(.5, 800), .05)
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
