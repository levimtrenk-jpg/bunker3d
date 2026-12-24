# sound: every action makes its own sound at its own moment; no music. loader, voice placement and master: shalom/sound.py
import os, sys, json, importlib.util, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D)
_s = importlib.util.spec_from_file_location('ssound', R + '/shalom/sound.py'); B = importlib.util.module_from_spec(_s); _s.loader.exec_module(B)
W_ = json.load(open(D + '/words.json')); _w = [x[2].strip('.,?!') for x in W_]; HEAD, INS = .10, 3.95; SPL = W_[_w.index('וכל')][0] - .06; B.D = D; B.W_ = W_; B.HEAD, B.INS, B.SPL = HEAD, INS, SPL
T = lambda v: v + HEAD + (INS if v > SPL else 0); B.T = T
def at(w, k=0): return T(W_[[i for i, x in enumerate(_w) if x == w][k]][0])
B.at = at; CIN = B.CIN = T(SPL) + .10; CTAP = B.CTAP = CIN + 2.36; A0 = lambda w, k=0: at(w, k) - .07
S_ = [('s01', 0), ('s02', A0('אבל')), ('s03', A0('כי')), ('s04', A0('הם', 0)), ('s05', A0('הממציא'))]; S = dict(S_)
fx, tone, noise, swoosh, env, filt, SR = B.fx, B.tone, B.noise, B.swoosh, B.env, B.filt, B.SR
def rip(d, seed=3):
    """tearing paper: hundreds of tiny fibre cracks that get denser, over a dry hiss that climbs"""
    g = np.random.default_rng(seed); n = int(d * SR); a = np.zeros(n + 2000, np.float32)
    for _ in range(int(900 * d)): i = int(n * g.random() ** .85); m = int(g.uniform(20, 130)); a[i:i + m] += g.normal(0, 1, m) * np.exp(-np.arange(m) / (m * .25)) * g.uniform(.15, 1) ** 2
    a = filt(a, 9000, 700)[:n]; h = filt(g.normal(0, .3, n), 7000, 1800) * np.linspace(.5, 1, n); x = a / np.abs(a).max() * .8 + h * .45; return x * np.minimum(1, np.linspace(0, 14, n)) * (.65 + .35 * np.sin(np.linspace(0, 9, n)) ** 2)
def build(DUR, FULL):
    mix = np.zeros(int((DUR + 3) * SR), np.float32)
    def add(t, a, v): i = max(0, int(t * SR)); a = a[:len(mix) - i]; mix[i:i + len(a)] += a * v
    pap = lambda r=1.0, d=.3: fx('paper_02', r, dur=d); knock = lambda r=1.0: fx('sfx100v2_wood_hit_03', r, dur=.2); pop = lambda r=1.0: fx('pop', r)
    add(0, env(noise(DUR + .5, 240) * .7, .02, .4), .045)                                    # the room
    # ---- 1: the rip; the loose corner flaps away; the phone is put down; it reads
    add(.05, rip(.60), .62); add(.06, tone(.10, 150, 90, 24), .14); add(.62, fx('paper_01', 1.0, dur=.35), .26); add(.70, swoosh(.65, 800), .24); add(.80, pap(1.3, .35), .14)
    add(1.02, knock(.75), .16); add(1.30, knock(1.05), .34); add(1.31, fx('sfx100v2_switch_02', .7, dur=.12), .20); add(1.31, tone(.12, 120, 80, 26), .22)
    k = at('נסרק') + .10; add(k, tone(.10, 988, k=16), .13); add(k + .09, tone(.26, 1319, k=11), .14); add(k, pop(1.3), .10)
    # ---- 2: the note is stuck on; the phone goes blind
    h = at('הפינה'); add(h - .55, swoosh(.45, 1100), .12); add(h - .30, pap(1.6, .25), .12); add(h - .02, pap(.95, .22), .34); add(h, tone(.09, 170, 110, 30), .28); add(h + .14, env(noise(.22, 3800, 900), .02, .08), .16); add(h + .58, swoosh(.35, 1300), .07)
    b = at('לא') + .02; [add(b + d, env(np.sign(tone(.11, f)) * .5, .004, .03), .055) for d, f in ((0, 233), (.15, 185))]; add(b, tone(.16, 92, 70, 14), .20); [add(b + .62 + i * .52, tone(.05, 640, k=40), .035) for i in range(2)]; add(at('למה') - .05, swoosh(.55, 520), .16)
    # ---- 3: three heavy squares come up, the rest goes down
    s = S['s03']; add(s - .04, swoosh(.40, 900), .18)
    for i, w in enumerate((at('בפינות') + .02, at('שלושה') - .06, at('ריבועים') - .08)): r = .86 + .10 * i; add(w, env(noise(.26, 700, 90), .03, .08), .24); add(w + .02, fx('wooden_02', .8 * r, dur=.3), .16); add(w + .24, knock(.8 * r), .36); add(w + .24, tone(.14, 105 * r, 62, 18), .38); [add(w + .10 + .035 * j, fx('sfx100v2_wood_04', 1.1 + .1 * j, dur=.08), .07) for j in range(4)]
    q = at('שבכלל') - .05; g = np.random.default_rng(6); [add(q + .012 * 14 * g.random() + .05 + .22 * g.random(), fx('sfx100v2_wood_04', g.uniform(1.2, 2.2), dur=.07), g.uniform(.03, .08)) for _ in range(34)]; add(q, env(tone(.5, 150, 70), .05, .2), .12); add(q + .36, tone(.12, 80, 55, 20), .22)
    # ---- 4: the phone glides over, a frame snaps around each square
    s = S['s04']; add(s - .05, swoosh(.55, 480), .18); add(s, env(tone(1.75, 176, 208, h=((2, .4), (3, .2))) * (.8 + .2 * np.sin(np.arange(int(1.75 * SR)) / SR * 40)), .15, .3), .022)
    for i, w in enumerate((at('הסימן') - .02, at('שהטלפון') + .05, at('מחפש') + .02)): add(w - .02, swoosh(.16, 1700), .14); add(w + .10, fx('sfx100v2_metal_hit_01', 1.5 + .12 * i, dur=.16), .16); add(w + .10, knock(1.5), .20); add(w + .11, tone(.20, 784 * 1.189 ** i, k=13), .085)
    return mix[:int(DUR * SR)]
_v = B.voice
def voice(DUR, trial=None): return _v(max(DUR, 56))[:int(DUR * SR)]
B.voice = voice; B.build = build
def master(DUR, out, FULL, sv=1.0):
    import subprocess; B.master(DUR, out + '.m.wav', FULL, sv); subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', out + '.m.wav', '-af', 'aresample=192000,alimiter=limit=0.80:attack=2:release=40:level=false,aresample=48000', out])
