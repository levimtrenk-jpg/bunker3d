# sound of the ink-tag short: cloth strain, the clutch, the glass, the ink; no music. loader and master: shalom/sound.py
import os, sys, json, importlib.util, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); sys.path.insert(0, D)
_s = importlib.util.spec_from_file_location('ssound', R + '/shalom/sound.py'); B = importlib.util.module_from_spec(_s); _s.loader.exec_module(B)
from times import S as SH_, T, at, SPL, HEAD, INS, W as W_, END, rel, CIN as CIN_
S = {q[0]: q[1] for q in SH_}; B.D = D; B.W_ = W_; B.HEAD, B.INS, B.SPL = HEAD, INS, SPL; B.T = T; B.at = at; sys.path[:0] = [R + '/common']; import follow_card12 as FC; B.FOL = FC.VOICE; CIN = B.CIN = CIN_; CTAP = B.CTAP = CIN + FC.TAP
fx, tone, noise, swoosh, env, filt, SR = B.fx, B.tone, B.noise, B.swoosh, B.env, B.filt, B.SR
def build(DUR, FULL):
    mix = np.zeros(int((DUR + 3) * SR), np.float32)
    def add(t, a, v): i = max(0, int(t * SR)); a = a[:max(0, len(mix) - i)]; mix[i:i + len(a)] += a * v * 3.2          # library sounds peak at 1: lift them to the voice
    add(0, env(noise(DUR + 1, 380, 50), .02, .6), .045)          # a quiet room
    def strain(t0, d, v):          # cloth fibres creak while they stretch
        n = noise(d, 2600, 700) * (.5 + .5 * np.sin(np.linspace(0, 40 * d, int(d * SR))) ** 2); add(t0, env(n, .08, .25), v)
    strain(.15, 2.4, .09); add(.12, fx('paper_03', 1.4, dur=.4), .10); strain(S['i02'], 1.2, .07); add(S['i02'] + .2, fx('sfx100v2_metal_02', 2.2, dur=.15), .05)
    t = S['i03'] + rel('i03', 'וככל')
    for k in range(3): add(t + .25 * k, fx('sfx100v2_metal_hit_01', 2.6, dur=.12), .07)          # the balls bite
    strain(S['i04'], 3.0, .12); tb = at('נשבר'); add(tb - .03, fx('sfx100v2_glass_03', 1.0, dur=1.0), .38); add(tb, fx('hit_02', .8, dur=.3), .16); add(tb + .05, swoosh(.25, 1300), .08)
    tg = S['i06'] + rel('i06', 'אמפולות') + .45; add(tg, fx('glass_02', 1.25, dur=.8), .28); add(tg + .25, fx('plop_01', .8, dur=.4), .10)
    add(S['i07'] + .05, fx('sfx100v2_loop_water_01', .65, dur=3.2), .07)          # the ink soaks in
    if FULL: [add(a, B.load(p), v * .16) for a, p, v in FC.sfx(CIN, CTAP)]
    return mix[:int(DUR * SR)]
def _v(DUR):          # our one take, in one piece, the follow line after it
    mix = np.zeros(int((DUR + 5) * SR), np.float32); v = B.load(D + '/voice_fast.wav'); r = lambda a: np.sqrt(np.mean(a[np.abs(a) > .02] ** 2))
    def put(t, a): i = int(t * SR); a = a[:max(0, len(mix) - i)]; mix[i:i + len(a)] += a
    put(HEAD, env(v, .002, .01)); f = B.load(FC.VOICE)[:int(FC.LEN * SR)]; put(CIN, f * r(v) / r(f)); return mix[:int(DUR * SR)]
def voice(DUR, trial=None): return _v(DUR)
B.voice = voice; B.build = build
def master(DUR, out, FULL, sv=1.0):
    import subprocess; B.master(DUR, out + '.m.wav', FULL, sv); subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', out + '.m.wav', '-af', 'aresample=192000,alimiter=limit=0.76:attack=2:release=40:level=false,aresample=48000', out])
def sfx_only(DUR, out):
    import subprocess, wave; s = build(DUR, True) * .85; w = wave.open(out + '.raw.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(s * .6, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', out + '.raw.wav', '-af', 'loudnorm=I=-20:TP=-2', '-ar', '48000', out])
