# sound: every action on screen makes its own sound at its own moment; no music. The library loader, voice placement and master come from shalom/sound.py
import os, sys, json, importlib.util, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D)
_s = importlib.util.spec_from_file_location('ssound', R + '/shalom/sound.py'); B = importlib.util.module_from_spec(_s); _s.loader.exec_module(B)
B.D = D; B.W_ = W_ = json.load(open(D + '/words.json')); B.HEAD, B.INS, B.SPL = HEAD, INS, SPL = .10, 3.95, 24.55
T = lambda v: v + HEAD + (INS if v > SPL else 0); B.T = T; B.at = at = lambda w, k=0: T([x for x in W_ if x[2].strip('.,?!') == w][k][0]); CIN = B.CIN = T(SPL) + .10; CTAP = B.CTAP = CIN + 2.36
fx, tone, noise, swoosh, env, filt, SR = B.fx, B.tone, B.noise, B.swoosh, B.env, B.filt, B.SR
SHOTS = [('s01', 0, 3.25), ('s03', 3.25, 5.66), ('s04', 5.66, 6.62), ('s05', 6.62, 10.55), ('s06', 10.55, 13.45), ('s07', 13.45, 15.90), ('s08', 15.90, 18.0), ('s09', 18.0, 20.75), ('s10', 20.75, 23.38), ('s11', 23.38, T(24.60)), ('s12', T(24.60), T(26.80)), ('s13', T(26.80), T(29.35)), ('s14', T(29.35), T(32.45)), ('s15', T(32.45), T(34.95)), ('s16', T(34.95), T(39.08)), ('s17', T(39.08), T(41.1)), ('s18', T(41.1), T(44.41) + .5)]
def build(DUR, FULL):
    mix = np.zeros(int((DUR + 3) * SR), np.float32)
    def add(t, a, v): i = max(0, int(t * SR)); a = a[:len(mix) - i]; mix[i:i + len(a)] += a * v
    sw = fx('sfx100v2_switch_02', 1.25, dur=.12); sw2 = fx('switch_02', 1.45, dur=.14); ck = fx('click', 1.15); tin = fx('metal_09', 2.1, dur=.10, hp=2500); spr = lambda r=1.0, d=.4: fx('spring_02', r, dur=d)
    def down(t, v=1.0, p=1.0): add(t, fx('sfx100v2_switch_02', 1.25 * p, dur=.12), .42 * v); add(t + .004, ck, .34 * v); add(t, tone(.05, 210 * p, 120, 40), .30 * v); add(t + .01, tin, .07 * v)          # the button bottoms out: dry plastic, a hint of steel
    def up(t, v=1.0, p=1.0): add(t, fx('switch_02', 1.45 * p, dur=.14), .34 * v); add(t + .003, fx('sfx100v2_switch_02', 1.7 * p, dur=.08), .24 * v); add(t, spr(1.7 * p, .22), .05 * v)          # it comes back: brighter, the spring rings
    def press(t, v=1.0, p=1.0, dn=.09, hold=.07, u=.10): add(t - .02, noise(.05, 900, 120), .10 * v); down(t + dn * .75, v, p); up(t + dn + hold + u * .75, v, p)
    add(0, env(noise(DUR + .5, 240) * .7, .02, .4), .045)          # the room
    # ---- 1: click, whip, the tip jumps out; whip, click, whip, it snaps back
    press(.13, 1.15); add(.36, swoosh(.42, 900), .20); add(.80, spr(1.25, .25), .07); add(.88, fx('switch_02', 1.2, dur=.14), .30); add(.88, tin, .16); add(.90, tone(.08, 1650, 1500, 28), .035)
    add(1.34, swoosh(.32, 1300), .17); press(1.66, 1.15, .97); add(1.92, swoosh(.42, 900), .20); add(2.38, spr(1.5, .3), .10); add(2.49, fx('sfx100v2_switch_02', 1.05, dur=.14), .34); add(2.50, tin, .10); add(2.49, tone(.06, 170, 110, 30), .22)
    # ---- 2: the same press, twice
    press(3.25 + .32, .95, .93); press(3.25 + 1.06, .95, .93)
    # ---- 3: the front of the barrel comes off, we fall in
    s = 5.66; add(s + .04, fx('sfx100v2_wood_hit_03', 1.9, dur=.12), .26); add(s + .06, fx('switch_02', .8, dur=.2), .28); add(s + .10, swoosh(.62, 620), .36); add(s + .20, env(tone(.70, 130, 52), .1, .2), .18); add(s + .74, tone(.16, 66, 50, 14), .30)
    # ---- 4: the spring gets squeezed and pushes back
    s = 6.62; sq = lambda d, a, b: env(np.interp(np.linspace(0, 1, int(d * SR)) ** 1.0 * .55 * SR, np.arange(int(.55 * SR)), fx('spring_04', a)[:int(.55 * SR)] if len(fx('spring_04', a)) >= .55 * SR else np.pad(fx('spring_04', a), (0, int(.55 * SR)))[:int(.55 * SR)]), .03, .08)
    add(s + .66, sq(.56, 1.3, 1), .12); [add(s + .72 + i * .052, fx('metal_09', 2.3 + .10 * i, dur=.05, hp=2500), .045) for i in range(10)]; add(s + 1.75, spr(1.0, .6), .26); add(s + 1.86, fx('sfx100v2_switch_02', .9, dur=.14), .30); add(s + 1.86, tone(.10, 150, 90, 22), .22)
    [add(s + 2.40 + i * .045, fx('metal_09', 2.5 + .10 * i, dur=.05, hp=2500), .04) for i in range(5)]; add(s + 2.72, spr(1.12, .5), .22); add(s + 2.81, fx('sfx100v2_switch_02', 1.0, dur=.14), .26); [add(s + 3.07 + i * .045, fx('metal_09', 2.6 + .10 * i, dur=.05, hp=2500), .035) for i in range(4)]; add(s + 3.24, spr(1.3, .4), .16); add(s + 3.31, sw, .20)
    # ---- 5: up the refill; the wheel lands on the finger, four wings
    s = 10.55; add(s, swoosh(.74, 760), .26); add(s + .74, tone(.10, 180, 120, 22), .12); add(s + 1.00, swoosh(.20, 1500), .10); add(s + 1.33, fx('sfx100v2_wood_04', 2.4, dur=.08), .09); add(s + 1.16, fx('sfx100v2_wood_04', 2.1, dur=.10), .16); w = at('ארבע'); [add(w + .0 + i * .085, fx('switch_02', 1.5 + .12 * i, dur=.10), .16) for i in range(4)]; [add(w + i * .085, tone(.10, 700 * 1.19 ** i, k=22), .030) for i in range(4)]
    return mix[:int(DUR * SR)]
_v = B.voice
def voice(DUR, trial=None): return _v(max(DUR, 50))[:int(DUR * SR)]
B.voice = voice; B.build = build; 
def master(DUR, out, FULL, sv=1.0):
    """same master, then a last ceiling so that the encoded file stays under -1 dBTP"""
    import subprocess; B.master(DUR, out + '.m.wav', FULL, sv); subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', out + '.m.wav', '-af', 'aresample=192000,alimiter=limit=0.80:attack=2:release=40:level=false,aresample=48000', out])
