# sound for the flamingo film: every action makes its own sound at its own moment; no music. loader, voice placement and master: ssound.py (own frozen copy)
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
    wind = lambda a, b, k=.03: add(a, nz(b - a, 120, 900, .3, .4), k)
    lap = lambda a, b, k=.05: add(a, B.load(B.OG + 'sfx100v2_loop_water_02.mp3')[:int((b - a) * SR)] if os.path.exists(B.OG + 'sfx100v2_loop_water_02.mp3') else nz(b - a, 300, 2500), k)
    # pond shots: soft wind and lapping water; a wet step; the bill clacks
    for n in ('f01', 'f03', 'f07', 'f12'): s = S[n]; e = next(q[2] for q in SH_ if q[0] == n); wind(s, e); lap(s, e)
    s = S['f01']; add(s + .3, fx('sfx100v2_footstep_wet_01', 1.0, dur=.4), .08); kb = s + rel('f01', 'לכחול'); add(kb - .15, fx('whoosh-short', 1.0), .18); add(kb, fx('sparkle', 1.0), .12)
    s = S['f02']; wind(s, S['f03'], .025); add(s + .6, tone(.18, 2400, 1900) * np.exp(-np.arange(int(.18 * SR)) / SR * 12) , .03); add(s + 1.4, tone(.16, 2600, 2100) * np.exp(-np.arange(int(.16 * SR)) / SR * 12), .025); add(s + rel('f02', 'ורוד') - .3, swoosh(.8, 600), .06)
    s = S['f03']; add(s + .1, swoosh(1.2, 400), .06); [add(s + 1.6 + .55 * i, fx('sfx100v2_footstep_wet_0%d' % (1 + i % 3), 1.1, dur=.35), .05) for i in range(4)]
    if FULL or DUR > S['f04'] + .1:
        s = S['f04']; add(s, nz(S['f05'] - s, 80, 500, .2, .3), .08); add(s + .05, fx('plop_01', .7, dur=.5), .10); [add(s + .3 + .4 * i, nz(.25, 600, 2400, .02, .2), .02) for i in range(5)]
        s = S['f05']; add(s, fx('riser', 1.0, dur=S['f06'] - s), .07); add(s + .3, fx('sparkle', 1.1), .07)
        s = S['f06']; wind(s, S['f07'], .025); add(s + rel('f06', 'מוסיפים'), fx('sfx100v2_stones_01', 1.4, dur=.6), .08); add(s + rel('f06', 'דוהה') - .2, swoosh(1.3, 500), .06)
        s = S['f07']; [add(s + .7 + .3 * i, fx('plop_0%d' % (1 + i % 2), 1.5 + .2 * g.random(), dur=.15), .06) for i in range(4)]; [add(s + .8 + .3 * i, fx('sfx100v2_wood_hit_01', 2.0, dur=.08), .04) for i in range(4)]
        s = S['f08']; add(s, nz(S['f09'] - s, 60, 300, .2, .3), .10); add(s + .1, fx('plop_02', .6, dur=.6), .12); add(s + .4, swoosh(2.2, 300), .05)
        s = S['f09']; add(s, B.load(B.OG + 'sfx100v2_loop_water_01.mp3')[:int((S['f10'] - s) * SR)] if os.path.exists(B.OG + 'sfx100v2_loop_water_01.mp3') else nz(S['f10'] - s, 400, 3000), .06); [add(s + .5 + .9 * i, tone(.12, 4200 - 300 * i, 3600 - 300 * i) * np.exp(-np.arange(int(.12 * SR)) / SR * 20), .03) for i in range(3)]
        s = S['f10']; add(s, nz(S['f11'] - s, 400, 3000, .2, .3), .04); add(s + rel('f10', 'אור') - .1, fx('sparkle', .9), .10)
        s = S['f11']; add(s + .1, fx('whoosh-short', 1.2), .10); add(s + .7, fx('chime', 1.0, dur=1.2), .07)
        s = S['f12']; add(s + rel('f12', 'לבן') - .5, swoosh(1.4, 500), .06); add(s + rel('f12', 'לבן'), fx('pop', .8), .05)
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
