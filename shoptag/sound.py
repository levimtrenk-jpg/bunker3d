# sound: every action makes its own sound at its own moment; no music. loader, voice placement and master: shalom/sound.py
import os, sys, json, importlib.util, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); sys.path.insert(0, D)
_s = importlib.util.spec_from_file_location('ssound', R + '/shalom/sound.py'); B = importlib.util.module_from_spec(_s); _s.loader.exec_module(B)
from times import S as SH_, T, at, SPL, HEAD, INS, W as W_, END, rel
S = {q[0]: q[1] for q in SH_}; B.D = D; B.W_ = W_; B.HEAD, B.INS, B.SPL = HEAD, INS, SPL; B.T = T; B.at = at; sys.path[:0] = [R + '/common']; import follow_card12 as FC; B.FOL = FC.VOICE; CIN = B.CIN = SPL + HEAD + .05; CTAP = B.CTAP = CIN + FC.TAP
fx, tone, noise, swoosh, env, filt, SR = B.fx, B.tone, B.noise, B.swoosh, B.env, B.filt, B.SR
BEEP = S['s02'] + rel('s02', 'מצפצף') - .06; STEPS = (.42, 1.02, 1.58, 2.17, S['s02'] + .30)          # heel strikes measured on the walking feet
def beep(f=1): a = tone(.17, 1480 * f, h=((2, .35), (3, .22), (5, .08))); return env(filt(a, 5200, 500), .004, .02)
def chirp(d, f0, f1): return env(tone(d, f0, f1), .02, .05)
def build(DUR, FULL):
    mix = np.zeros(int((DUR + 3) * SR), np.float32)
    def add(t, a, v): i = max(0, int(t * SR)); a = a[:max(0, len(mix) - i)]; mix[i:i + len(a)] += a * v
    g = np.random.default_rng(4); wood = [f'sfx100v2_footstep_wood_0{i}' for i in (1, 2, 3, 4)]; pap = lambda r=1.0, d=.3: fx('paper_02', r, dur=d)
    # the shop: air, a far murmur, hangers now and then
    e5 = S['s05'] + .5; add(0, env(noise(e5 + .8, 420, 60) * .9, .02, .6), .050); mur = noise(e5 + .8, 900, 220) * (.6 + .4 * np.sin(np.arange(int((e5 + .8) * SR)) / SR * 5.3) * np.sin(np.arange(int((e5 + .8) * SR)) / SR * 2.1)); add(0, env(mur, .02, .6), .030)
    # 1: steps toward us, the paper bag rubs his leg
    for i, t in enumerate(STEPS): add(t, fx(wood[i % 4], .92 + .05 * (i % 3), dur=.25), .17 + .05 * i); add(t + .10, pap(1.25 + .1 * (i % 2), .26), .05 + .018 * i)
    # 2: the alarm: two tones, in step with the lamps; he jumps, the bag swings; it goes on through the next shots and sinks behind the wall of the bag
    k, n = BEEP, 0
    while k < S['s06'] - .1:
        v = .30 if k < S['s03'] else .15 if k < S['s04'] else .19 if k < S['s05'] else .19 * max(0, 1 - (k - S['s05']) / 1.6); b = beep(1.0 if n % 2 == 0 else .84); b = filt(b, 5200 if k < S['s05'] + .4 else 900); add(k, b, v); k += 1 / 3.4; n += 1
    add(BEEP, tone(.16, 95, 60, 18), .30); add(BEEP + .10, fx(wood[1], .8, dur=.25), .30); add(BEEP + .24, fx(wood[2], .9, dur=.25), .22); add(BEEP + .08, pap(.9, .5), .24); add(BEEP + .55, pap(1.2, .35), .12)
    # 3: heads turn, a hanger clicks, cloth
    s = S['s03']; add(s - .03, swoosh(.36, 700), .20); add(s + .22, fx('sfx100v2_metal_hit_01', 1.9, dur=.15), .09); add(s + .30, env(noise(.30, 2600, 500), .05, .2), .10); add(s + .42, env(noise(.26, 2200, 500), .05, .18), .07)
    # 4: the receipt comes up and shakes
    s = S['s04']; add(s + .05, swoosh(.45, 1200), .14); [add(s + .30 + i * .24, fx('paper_01', 1.7 + .1 * (i % 3), dur=.20, hp=900), .16 - .015 * i) for i in range(6)]
    # 5: down into the bag: air, paper on both sides, then muffled quiet and a soft touch on the cloth
    s = S['s05']; add(s - .06, swoosh(1.05, 520), .34); add(s + .30, pap(.8, .7), .26); add(s + .62, pap(1.05, .4), .16); add(s + .95, tone(.30, 70, 48, 9), .26); add(s + .98, env(noise(.35, 700, 90), .02, .25), .12)
    if DUR > S['s06']:
        # 6: the lid lifts; battery and chip fly off
        s = S['s06']; add(s - .02, env(noise(DUR - s + 1, 260) * .7, .1, .3), .045); add(s + .03, fx('sfx100v2_switch_02', .75, dur=.14), .24); add(s + .05, swoosh(.4, 850), .15)
        b = s + rel('s06', 'סוללה') + .10; add(b - .30, swoosh(.26, 1400), .10); add(b, fx('sfx100v2_metal_hit_01', 1.35, dur=.22), .26); add(b, tone(.09, 210, 120, 28), .22); add(b + .04, env(noise(.45, 3800, 900) * (.6 + .4 * np.sign(np.sin(np.arange(int(.45 * SR)) / SR * 190))), .01, .3), .10); [add(b + .50 + d, fx('metal_09', 1.6 + .1 * i, dur=.16), .10 / (i + 1)) for i, d in enumerate((0, .09, .15, .19))]
        c = s + rel('s06', 'מחשב') + .06; add(c - .30, swoosh(.26, 1300), .10); add(c, fx('sfx100v2_wood_04', 1.35, dur=.12), .30); add(c, tone(.08, 190, 110, 30), .20); add(c + .03, env(noise(.40, 2600, 500), .01, .28), .16); [add(c + .02 + .045 * i, fx('sfx100v2_wood_04', 1.8 + .1 * i, dur=.05), .07) for i in range(6)]
        # 7: two ribbons rise: thin metal, a shimmer each
        s = S['s07']
        for t0, f in ((.10, 2350), (.34, 1980)): add(s + t0 - .04, swoosh(.42, 1900), .12); add(s + t0 + .10, env(tone(.9, f, f * 1.012, 4.5, ((2.76, .5), (5.4, .22))), .02, .2), .055); add(s + t0 + .02, fx('metal_09', 1.9, dur=.25), .08); add(s + t0 + .50, env(tone(.5, f * 1.5, k=8), .004, .1), .03)
    return mix[:int(DUR * SR)]
_v = B.voice
def voice(DUR, trial=None): return _v(max(DUR, 56))[:int(DUR * SR)]
B.voice = voice; B.build = build
def master(DUR, out, FULL, sv=1.0):
    import subprocess; B.master(DUR, out + '.m.wav', FULL, sv); subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', out + '.m.wav', '-af', 'aresample=192000,alimiter=limit=0.76:attack=2:release=40:level=false,aresample=48000', out])
