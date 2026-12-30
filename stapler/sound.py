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
    clack = fx('sfx100v2_metal_hit_01', .8, dur=.35, lp=6000); snap = fx('tools_05', 1.3, dur=.2); tick = fx('switch_02', 1.3, dur=.08); page_ = fx('paper_04', .8, hp=300, dur=.9); punch = fx('paper_01', 1.4, dur=.22, hp=300); wood = fx('sfx100v2_wood_hit_03', .7, lp=900, dur=.3); spr = fx('spring_02', 1.0, dur=.4); scr = lambda d, v=1: env(noise(d, 7000, 2200), .05, d * .4) * v
    s = lambda n: S[n]; w = lambda n, x, k=0: S[n] + rel(n, x, k)
    # 1 the arm snaps down and up, the page slides out
    add(.18, clack, .16); add(.20, wood, .14); add(.30, spr, .04); add(w('a01', 'והוא') - .22, page_, .12)
    # 2 the big staple drops on the table, folds
    add(s('a02') + .15, fx('metal_09', .8, dur=.5), .10); add(s('a02') + .15, wood, .12); t = w('a02', 'נסגרת') - .1; add(t, scr(.8), .035); add(t + .55, snap, .07); add(t + .1, tone(.6, 240, 420, 1, ((2, .3),)), .02)
    # 3 the press
    t = w('a03', 'לוחץ') - .10; add(s('a03') + .1, swoosh(.3, 700), .04); add(t + .12, clack, .26); add(t + .12, wood, .24); add(t + .20, spr, .05)
    # 4 the blade comes down, the staple snaps off the row
    t = w('a04', 'מנתק') + .05; add(s('a04'), scr(max(.3, t - s('a04'))), .04); add(t, snap, .22); add(t, fx('sfx100v2_metal_hit_01', 1.8, dur=.25), .14); add(t + .08, scr(.7), .03)
    # 5 through the sheets, one after the other
    d = s('a06') - s('a05') - .35
    for i in range(5): add(s('a05') + d * (.30 + .16 * i), punch, .13); add(s('a05') + d * (.30 + .16 * i), tick, .04)
    # 6 the plate, 7 the legs fold and lock
    add(s('a06') - .10, swoosh(.4, 900), .05); add(w('a06', 'שתי'), tick, .10); add(w('a06', 'תעלות'), tick, .10); t = w('a07', 'ונועלות'); add(s('a07'), scr(max(.4, t - s('a07'))), .045); add(t + .06, clack, .20); add(t + .06, wood, .14)
    # 8 the second pair, 9 the turn, 10 outward
    k = w('a08', 'עוד'); add(k, tick, .10); add(k + .22, tick, .10); add(s('a09') + .15, scr(.9), .05); add(s('a09') + 1.02, snap, .16); t = w('a10', 'החוצה'); add(s('a10'), scr(max(.4, t - s('a10'))), .045); add(t + .10, clack, .20); add(t + .10, wood, .14)
    # 11 the back of the page, 12 pulled out, 13 the plate once more
    add(s('a11') - .05, page_, .08); t = w('a12', 'לשלוף'); add(t, scr(.45), .05); add(t + .42, fx('pop', 1.3, lp=3000), .08); t = w('a13', 'תסובב'); add(t, scr(.65), .05); add(t + .66, snap, .16); add(END - 3.1, page_, .09)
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
