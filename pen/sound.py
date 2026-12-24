# sound: every action on screen makes its own sound at its own moment; no music. The library loader, voice placement and master come from ssound.py, a frozen copy
import os, sys, json, importlib.util, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D)
_s = importlib.util.spec_from_file_location('ssound', D + '/ssound.py'); B = importlib.util.module_from_spec(_s); _s.loader.exec_module(B)
B.D = D; B.W_ = W_ = json.load(open(D + '/words.json')); B.HEAD, B.INS, B.SPL = HEAD, INS, SPL = .10, 3.95, 24.55
T = lambda v: v + HEAD + (INS if v > SPL else 0); B.T = T; B.at = at = lambda w, k=0: T([x for x in W_ if x[2].strip('.,?!') == w][k][0]); CIN = B.CIN = T(SPL) + .10; sys.path.insert(0, D); import follow12; CTAP = B.CTAP = CIN + follow12.TAP + .04; B.FOL = D + '/follow12.wav'; DROPS = ((540, 622), (812, 926)); gone = lambda t: any(a / 30 - .03 <= t < b / 30 + .02 - (.03 if a == 812 else 0) for a, b in DROPS); EN, TRIAL = bool(os.environ.get('EN')), bool(os.environ.get('TRIAL')); OPEN, CUT0 = 4.5, 170 / 30
if EN: CTAP = B.CTAP = next(a for a, b, w, f in json.load(open(D + '/words_en.json'))['words'] if w == 'Follow!') + .12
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
    if DUR < 14: return mix[:int(DUR * SR)]
    def rub(t, d, v, lo=700, hi=3200, wob=0.0, up=False):          # plastic sliding on plastic: a dry hiss with a grain, swells and dies with the move
        a = noise(d, hi, lo); g = 1 + .5 * np.sin(2 * np.pi * 34 * np.arange(len(a)) / SR + 3 * np.sin(np.arange(len(a)) / SR * 21)); q = np.linspace(0, 1, len(a)); e = np.sin(np.pi * (q ** 1.8 if up else q ** .8)) ** .8; add(t, a / np.abs(a).max() * g * e, v)
    def lock(t, v=1.0, p=1.0): add(t, fx('sfx100v2_switch_02', .95 * p, dur=.16), .46 * v); add(t + .003, fx('switch_02', 1.05 * p, dur=.14), .26 * v); add(t, tone(.09, 165 * p, 95, 26), .30 * v); add(t + .006, tin, .10 * v); add(t + .01, tone(.16, 1320 * p, k=26), .030 * v)
    def ratchet(t, n, d, v): [add(t + d * i / n, fx('sfx100v2_wood_04', 2.2 + .06 * i, dur=.05), v * (.7 + .3 * ((i * 7) % 3) / 2)) for i in range(n)]
    coil = lambda t, n, d, v: [add(t + d * i / n, fx('metal_09', 2.2 + .07 * i, dur=.05, hp=2500), v) for i in range(n)]
    # ---- 6: the finger lands, the crown pushes the wheel along the rails
    s = 13.45; add(s - .08, swoosh(.30, 800), .10); add(s + .55, fx('sfx100v2_wood_04', 1.7, dur=.10), .16); add(s + .92, fx('sfx100v2_wood_04', 1.25, dur=.12), .20); rub(s + 1.0, 1.35, .10); coil(s + 1.15, 12, 1.1, .030)
    # ---- 7: close by: the last bit of the rail, then the wing is free
    s = 15.90; rub(s + .10, .85, .15, 500, 2600, up=True); coil(s + .1, 6, .8, .03); add(s + .98, fx('switch_02', .92, dur=.16), .34); add(s + .98, tone(.12, 240, 130, 20), .24); add(s + 1.0, fx('sfx100v2_wood_04', 1.9, dur=.08), .18); add(s + 1.28, fx('sfx100v2_switch_02', .85, dur=.14), .22)
    # ---- 8: under the slanted teeth: air, a glint for each tooth, a little slide on the word
    s = 18.0; add(s - .06, swoosh(.50, 420), .16); add(s, env(tone(2.6, 84, h=((2, .3),)) * .3, .4, .6), .05); w = at('שיניים'); [add(w + .02 + i * .085, tone(.14, 880 * 1.122 ** i, k=24), .028) for i in range(4)]; add(at('מגלשה'), env(tone(.42, 900, 330), .03, .15), .030); rub(at('מגלשה') + .02, .42, .05, 1200, 5000)
    # ---- 9: it slides, turns, locks
    s = 21.40; add(20.75, swoosh(.34, 700), .10); rub(s - .15, 1.35, .17, 600, 3400, up=True); ratchet(s, 9, 1.15, .075); coil(s - .1, 8, 1.1, .022); lock(22.65, 1.15)
    # ---- 10: click; the ball rolls on the paper, loop after loop
    press(23.36, 1.0); s = 23.63; n = int(4.6 * SR); t = np.arange(n) / SR; a = noise(4.6, 6500, 1700); a = a / np.abs(a).max() * (.35 + .65 * np.abs(np.sin(np.pi * 1.72 * t + .4)) ** 1.5) * (1 + .3 * np.sin(2 * np.pi * 47 * t)); add(s, env(a, .08, .4), .085); add(s, env(noise(4.6, 420, 120), .1, .5), .06); add(23.40, fx('paper_02', 1.2, dur=.30, hp=700), .07)
    # ---- 11: the same finger on the open pen
    add(28.60, swoosh(.40, 650), .14); press(28.65 + 1.02, 1.05, 1.03)
    # ---- 12: the second press from inside
    s = 30.85; add(s - .06, swoosh(.32, 900), .12); add(s + .34, fx('sfx100v2_wood_04', 1.5, dur=.10), .20); rub(s + .42, .36, .13); coil(s + .42, 6, .3, .035); add(s + .66, fx('switch_02', .92, dur=.16), .32); add(s + .66, tone(.10, 230, 130, 20), .22); add(s + .80, fx('sfx100v2_switch_02', .85, dur=.14), .24); rub(s + 1.15, .55, .17, 600, 3400, up=True); ratchet(s + 1.2, 6, .42, .08); lock(s + 1.62, .7, 1.12); rub(s + 1.66, .46, .10, 900, 4200); add(s + 2.14, fx('sfx100v2_switch_02', 1.1, dur=.14), .26)
    # ---- 13: from inside the barrel: hollow, then four wings in line with four rails
    s = 33.40; add(s - .06, swoosh(.55, 380), .18); add(s, env(tone(3.0, 72, h=((2, .4), (3, .15))) * .3, .4, .7), .06); rub(s + .40, 1.2, .13, 450, 2200, up=True); ratchet(s + .5, 7, 1.0, .06); add(s + 1.60, fx('sfx100v2_wood_04', 1.4, dur=.12), .22); [add(s + 1.78 + i * .07, tone(.18, 660 * 1.19 ** i, k=18), .035) for i in range(4)]
    # ---- 14: the spring lets go: a breath of silence before it
    s = 36.50; coil(s + .10, 7, .42, .035); add(s + .60, spr(.95, .7), .34); add(s + .60, swoosh(.20, 1500), .16); lock(s + .72, 1.1, .92); add(s + .73, fx('hit_01', 1.3, dur=.18), .10); add(s + .82, fx('switch_02', 1.5, dur=.10), .16); add(s + .90, fx('metal_09', 1.8, dur=.20, hp=1800), .05)
    # ---- 15: steady clicks; the wheel answers each one
    for i, p in enumerate((.55, 1.42, 2.05, 2.62, 3.40)): press(39.0 + p, .62 if i % 2 else .70, 1 + .025 * i); ratchet(39.0 + p + .20, 3, .07, .05)
    # ---- 16: a classroom: far murmur, a chair, clicks that bounce off the walls
    s = 43.13; am = fx('sfx100v2_loop_ambient_02', 1.0, lp=1400)[:int(2.1 * SR)]; add(s - .05, env(am, .15, .25), .05); add(s, env(noise(2.05, 320), .1, .2), .07); add(s + .30, fx('door_01', 1.9, dur=.22, lp=1500), .05)
    for i, c in enumerate((.04, .34, .62, .94, 1.20, 1.50, 1.78)):
        for dt, g, lp in ((0, .50, None), (.031, .10, 2600), (.058, .07, 1900), (.097, .045, 1400), (.15, .025, 1100)): a = fx('sfx100v2_switch_02', 1.32 + .05 * (i % 2), dur=.11); add(s + c + dt, filt(a, lp) if lp else a, g * .72)
        add(s + c + .055, fx('switch_02', 1.6, dur=.08), .12)
    # ---- 17: eight clicks up the scale, one whole turn; the camera shoots back up to the button
    s = 45.15
    for i in range(8): press(s + .22 + .34 * i, .62 + .045 * i, 1 + .045 * i, .07, .04, .08); ratchet(s + .22 + .34 * i + .14, 3, .06, .06); add(s + .30 + .34 * i, tone(.12, 392 * 2 ** (i / 7), k=20), .024)
    add(s + .30 + .34 * 7.6, tone(.40, 784, k=8), .030); add(s + 3.36, swoosh(.42, 1000), .24)
    return mix[:int(DUR * SR)]
_b0 = build
def cardfx(mix):          # the follow card's own little sounds
    sys.path.insert(0, R + '/common'); from follow12 import FC
    for t_, p_, v_ in FC.sfx(CIN, CTAP): x = B.load(p_); x = x / np.abs(x).max() * v_ * .20; o = int(t_ * SR); mix[o:o + len(x)] += x[:len(mix) - o]
    return mix
def opening(d):          # the trial: classroom, a pen that never rests
    mix = np.zeros(int(d * SR), np.float32); am = fx('sfx100v2_loop_ambient_02', 1.0, lp=1400)[:len(mix)]; am = np.resize(am, len(mix)); mix += env(am, .02, .15) * .05 + env(noise(d + .01, 320)[:len(mix)], .02, .1) * .07
    def add(t, a, v): i = max(0, int(t * SR)); a = a[:len(mix) - i]; mix[i:i + len(a)] += a * v
    for i, c in enumerate((.04, .34, .62, .94, 1.20, 1.50, 1.78, 2.10, 2.38, 2.74, 3.02, 3.30, 3.62, 3.90, 4.24)):
        g0 = 1.0 if c < 2.3 else .62          # the second shot is further away
        for dt, g, lp in ((0, .50, None), (.031, .10, 2600), (.058, .07, 1900), (.097, .045, 1400), (.15, .025, 1100)): a = fx('sfx100v2_switch_02', 1.32 + .05 * (i % 2), dur=.11); add(c + dt, filt(a, lp) if lp else a, g * .72 * g0)
        add(c + .055, fx('switch_02', 1.6, dur=.08), .14 * g0)
    add(2.28, swoosh(.20, 1100), .06); add(d - .22, swoosh(.22, 1000), .16); return mix
def build(DUR, FULL):
    if TRIAL: return np.concatenate([opening(OPEN), cardfx(_b0(DUR - OPEN + CUT0, FULL))[int(CUT0 * SR):]])
    m = _b0(DUR, FULL); return cardfx(m) if FULL else m
_b1 = build
def snip(a, off, DUR, pre):          # the film clock keeps every shot; the video skips DROPS: the slide, the end of the writing and the repeated question
    a = a.copy()
    if len(a) <= (DROPS[-1][1] / 30 + off) * SR: return a[:int(DUR * SR)]
    if pre:
        for x, y in reversed(DROPS): p, q = int((x / 30 + off) * SR), int((y / 30 + off) * SR); f = int(.03 * SR); r = np.linspace(0, 1, f); m = np.concatenate([a[:p], a[q:]]); m[p - f:p] = a[p - f:p] * (1 - r) + a[q - f:q] * r; a = m
        return a[:int(DUR * SR)]
    B_ = ((17.90, 20.77), (27.00, 30.85)) if EN else ((17.86, 20.77), (27.00, 30.77)); out = np.zeros(int(DUR * SR), np.float32); t0 = 0.0; sh = 0.0          # the narration is cut between words
    for (p, q), (x, y) in zip(B_ + ((1e3, 1e3),), DROPS + ((0, 0),)):
        g = a[int(max(0, (t0 + off) if t0 else 0) * SR):int(min(len(a) / SR, p + off) * SR)].copy(); f = int(.006 * SR); g[:f] *= np.linspace(0, 1, f); g[-f:] *= np.linspace(1, 0, f); o = int(max(0, (t0 + off - sh) if t0 else 0) * SR); g = g[:len(out) - o]; out[o:o + len(g)] += g; t0 = q; sh += (y - x) / 30
    return out
OFF = OPEN - CUT0 if TRIAL else 0.0; X = sum(b - a for a, b in DROPS) / 30
def build(DUR, FULL): return snip(_b1(DUR + X if FULL else DUR, FULL), OFF, DUR, True)
def trial_words(): return [[a, b, w] for a, b, w in json.load(open(D + '/words_en.json'))['trial']] if EN else [[.02 + (a - .08) / 1.12, .02 + (b - .08) / 1.12, w] for a, b, w in json.load(open(D + '/words_trial.json'))]
_v = B.voice
def voice(DUR, trial=None):
    v = B.load(D + '/voice_en.wav').copy() if EN else _v(50); v = np.concatenate([v, np.zeros(5 * SR, np.float32)])
    if TRIAL: a = B.load(D + ('/voice_en_trial.wav' if EN else '/voice_trial.wav')); q = np.zeros(int(OPEN * SR), np.float32); o = 0 if EN else int(.02 * SR); a = a[:len(q) - o]; q[o:o + len(a)] = a * np.sqrt(np.mean(v[np.abs(v) > .02] ** 2)) / np.sqrt(np.mean(a[np.abs(a) > .02] ** 2)); v = np.concatenate([q, v[int(CUT0 * SR):]])
    return snip(v, OFF, DUR, False)
B.voice = voice; B.build = build; 
def master(DUR, out, FULL, sv=1.0):
    """same master, then a last ceiling so that the encoded file stays under -1 dBTP"""
    import subprocess; B.master(DUR, out + '.m.wav', FULL, sv); subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', out + '.m.wav', '-af', 'aresample=192000,alimiter=limit=0.80:attack=2:release=40:level=false,aresample=48000', out])
