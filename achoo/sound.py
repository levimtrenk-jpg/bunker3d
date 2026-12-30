# sound of the sneeze film: every action has its own sound at its own moment; no music
import os, sys, importlib.util, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); sys.path.insert(0, D)
_s = importlib.util.spec_from_file_location('ssound', D + '/ssound.py'); B = importlib.util.module_from_spec(_s); _s.loader.exec_module(B)
from times import S as SH_, T, at, SPL, HEAD, INS, W as W_, END, rel, CIN as CIN_, TB
S = {q[0]: q[1] for q in SH_}; B.D = D; B.W_ = W_; B.HEAD, B.INS, B.SPL = HEAD, INS, SPL; B.T = T; B.at = at; sys.path[:0] = [R + '/common']; import follow_card12 as FC; B.VOICE = D + '/voice_fast.wav'; B.FOL = FC.VOICE; B.FLEN = 2.2; CIN = B.CIN = CIN_; CTAP = B.CTAP = CIN + FC.TAP
fx, tone, noise, swoosh, env, filt, SR, load = B.fx, B.tone, B.noise, B.swoosh, B.env, B.filt, B.SR, B.load
nz = lambda d, lo, hi, i=.02, o=.1: env(noise(d, hi, lo), min(i, d / 3), min(o, d / 2))
def slow(a, r): return np.interp(np.arange(0, len(a) - 1, r), np.arange(len(a)), a).astype(np.float32)
def build(DUR, FULL):
    mix = np.zeros(int((DUR + 3) * SR), np.float32); g = np.random.default_rng(5)
    def add(t, a, v): i = max(0, int(t * SR)); a = a[int(max(0, -t) * SR):]; a = a[:max(0, len(mix) - i)]; mix[i:i + len(a)] += a * v
    s1 = load(D + '/sneeze1.mp3'); s1 = s1 / np.abs(s1).max(); cut = lambda a, b: env(s1[int(a * SR):int(b * SR)].copy(), .02, .06); ah, hh, boom = cut(0, .42), cut(2.42, 2.66), cut(2.66, 3.75)
    street = lambda a, b, v=1.0: (add(a, nz(b - a, 90, 500, .15, .25), .030 * v), [add(t, env(tone(.09, 3300 + 500 * g.random(), 4200 + 400 * g.random(), 6), .01, .04), .016 * v) for t in np.arange(a + .2, b - .2, .43)])
    plop = lambda t, r=1.4, v=.05: add(t, fx('plop_0%d' % (1 + int(t * 9) % 2), r, dur=.18), v); beat = lambda t, v: (add(t, tone(.16, 62, 44, 14), v), add(t + .17, tone(.13, 56, 40, 16), v * .7))
    # 1 the sneeze itself
    street(0, S['b03']); add(.03, ah, 1.1); add(TB - .32, slow(ah, .92), .9); add(TB - .02, boom, 2.0); add(TB, tone(.28, 70, 42, 9), .20); add(TB + .02, nz(.9, 2500, 10000, .02, .7), .08); [plop(TB + .35 + .10 * i, 1.6 + .5 * g.random(), .03) for i in range(8)]
    # 2 the sun
    s = S['b02']; add(s + .25, nz(.45, 400, 1800, .15, .2), .05); add(s + .5, env(tone(1.4, 1180, 1240, 0, ((2, .3), (3, .2))), .5, .6), .012)
    # 3 grains land inside the nose
    s = S['b03']; add(s - .1, swoosh(.5, 700), .12); add(s, nz(S['b04'] - s, 70, 260, .3, .4), .09)
    for w, n, k in (('באבק', 11, 0), ('פלפל', 9, 1), ('אבקת', 11, 2)):
        for i in range(n):
            t = at(w) - .28 + .085 * i + .55; add(t - .3, swoosh(.25, 1600 + 500 * k), .028)
            if k == 0: add(t, nz(.08, 900, 4200, .004, .06), .045)
            elif k == 1: add(t, fx('click-soft', .9 + .4 * g.random(), dur=.06), .10)
            else: plop(t, 1.0 + .5 * g.random(), .07)
    # 4 the nerve and the alarm
    s = S['b04']; zap = lambda t, d, v: add(t, env(filt(np.sign(tone(d, 90, 420)) * .25 * (g.random(int(d * SR)) > .35) + noise(d, 7000, 1800) * .8, 6500, 300), .02, .05), v); zap(s + .12, at('אזעקה') - s - .10, .055); add(s + .02, tone(.25, 700, 1500, 9), .06)
    for i in range(5): t = at('אזעקה') + .3125 * i; (add(t, env(tone(.15, 880, h=((2, .3), (3, .2))), .01, .04), .045), add(t + .156, env(tone(.14, 660, h=((2, .3), (3, .2))), .01, .04), .045)) if t < S['b05'] - .15 else 0
    # 5 one of five
    street(S['b05'], S['b06']); t1 = at('מכל'); add(t1 - .02, slow(boom, 1.06), .75); add(t1 - .35, slow(ah, 1.05), .35)
    # 6 crossed wires
    s = S['b06']; j = at('מתבלבלים') - .05; add(s, nz(S['b07'] - s, 80, 300, .2, .3), .08); zap(s + .05, j - s, .025); add(j, fx('glitch-1', 1.0, dur=.5), .16); add(j, nz(.30, 1500, 9000, .002, .25), .10); [zap(j + .15 + .16 * i, .07, .06) for i in range(4)]
    # 7 the sun gets into the wrong wire
    s = S['b07']; add(s, env(tone(1.0, 520, 760, 0, ((2, .3),)), .3, .4), .025); zap(s + .15, at('חושב') - s, .03); q = at('חושב') + .10; add(q, nz(.35, 1500, 9000, .002, .25), .07); zap(q, .5, .045); [add(at('גירוד') + .07 * i, env(tone(.06, 900 + 200 * (i % 2), k=20), .004, .03), .035) for i in range(9)]
    # 8 breath in, 9 the throat locks, pressure
    s = S['b08']; add(s + .1, nz(1.75, 500, 3800, 1.3, .25), .15); add(s + .1, env(tone(1.7, 90, 140), 1.0, .3), .06); c0 = at('ננעל') - .02; add(S['b09'], nz(c0 - S['b09'] + .1, 400, 2500, .05, .1), .06); add(c0 + .10, fx('plop_02', .55, dur=.35), .30); add(c0 + .10, tone(.25, 85, 48, 12), .30); e = S['b10']; add(c0 + .4, env(tone(e - c0 - .4, 52, 118, 0, ((2, .4), (3, .25))), 1.0, .05), .10); [beat(t, .16) for t in np.arange(c0 + .5, e - .3, .52)]; add(e - .9, env(noise(.9, 5000, 900) * np.linspace(0, 1, int(.9 * SR)) ** 2, .1, .01), .10)
    # 10 the blast in slow motion
    add(e, slow(boom, .62), 1.1); add(e, tone(.8, 58, 30, 4), .32); add(e + .05, nz(S['b11'] - e, 1800, 9000, .02, 1.6), .08); [add(e + .3 + .11 * i, fx('glass_0%d' % (1 + i % 5), 1.6 + .8 * g.random(), dur=.14), .018) for i in range(18)]
    # 11 the car
    s, f = S['b11'], S['b12']; d = f - s; eng = filt(np.sign(tone(d, 92, 128)) * .25 + tone(d, 46, 64) * .5, 700); add(s, env(eng, .12, .25), .15); add(s, nz(d, 250, 2600, .15, .3), .085); add(s + .6, swoosh(1.5, 1500), .16); add(s - .08, swoosh(.35, 800), .12)
    # 12-13 he holds it in
    s = S['b12']; street(s, S['b14'], .7); a = at('לעצור'); add(s + .05, slow(ah, .85), .55); add(a - .55, slow(ah, .78), .60); add(a - .18, swoosh(.25, 900), .12); add(a + .10, fx('plop_01', .8, dur=.2), .16); add(a + .14, env(filt(boom, 420), .003, .1), .9); s = S['b13']; add(a + .5, env(tone(S['b14'] - a - .5, 60, 150, 0, ((2, .4), (3, .3))), 1.2, .03), .10); [beat(t, .18) for t in np.arange(s, S['b14'] - .2, .40)]; [add(t, nz(.05, 300, 900, .01, .03), .05) for t in np.arange(s + .3, S['b14'] - .1, .13)]
    # 14 the tear
    s = S['b14'] + .22; add(s, nz(.30, 700, 6000, .002, .25), .22); add(s, fx('paper_02', .7, dur=.45), .34); add(s, tone(.35, 90, 38, 8), .34); [plop(s + .05 + .035 * i, .9 + 1.0 * g.random(), .07 * (1 - i / 30)) for i in range(26)]
    # 15 ACHOO
    s = S['b15']; street(s, DUR); tb = at("אצ'ו") - .06; add(tb - 1.05, slow(ah, .95), .30); add(tb - .42, slow(ah, .88), .42); add(tb - .02, boom, .62); [add(tb + .15 + .035 * i, fx('glass_0%d' % (1 + i % 5), 1.5 + .05 * i, dur=.12), .020) for i in range(16)]; add(tb + .62, fx('sparkle', 1.0, dur=.9), .10)
    add(CIN, fx('pop', 1.0), .16); add(CTAP, fx('click-soft', 1.0), .22); return mix[:int(DUR * SR)]
_v = B.voice
def voice(DUR, trial=None): return _v(max(DUR, 52))[:int(DUR * SR)]
EN = bool(os.environ.get('EN'))
def voice_en(DUR, trial=None):
    import en, narration as NR
    m = np.zeros(int((DUR + 3) * SR), np.float32)
    for x, t in en.fit(CIN_)[0]:
        x = np.interp(np.arange(int(len(x) * SR / NR.SR)) * NR.SR / SR, np.arange(len(x)), x).astype(np.float32); i = int(t * SR); x = x[:max(0, len(m) - i)]; m[i:i + len(x)] += x
    return m[:int(DUR * SR)]
B.voice = voice_en if EN else voice; B.build = build
def master(DUR, out, FULL, sv=2.0):
    import subprocess; B.master(DUR, out + '.m.wav', FULL, sv); subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', out + '.m.wav', '-af', 'aresample=192000,alimiter=limit=0.76:attack=2:release=40:level=false,aresample=48000', out])
