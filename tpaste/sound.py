# sound of the pizza short: the box, the dough, the wheel, the ruler, cardboard folding; no music. loader and master: shalom/sound.py
import os, sys, importlib.util, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); sys.path.insert(0, D)
_s = importlib.util.spec_from_file_location('ssound', R + '/shalom/sound.py'); B = importlib.util.module_from_spec(_s); _s.loader.exec_module(B)
from times import S as SH_, T, at, SPL, HEAD, INS, W as W_, END, rel, CIN as CIN_
S = {q[0]: q[1] for q in SH_}; EN = bool(os.environ.get('EN')); B.D = D; B.W_ = W_; B.HEAD, B.INS, B.SPL = HEAD, INS, SPL; B.T = T; B.at = at; sys.path[:0] = [R + '/common']; import follow_card12 as FC; B.FOL = FC.VOICE; CIN = B.CIN = CIN_; CTAP = B.CTAP = CIN + FC.TAP
if EN: import retime as RT; FC.english(); CIN = B.CIN = RT.CIN; CTAP = B.CTAP = RT.CTAP; B.FOL = R + '/qr/en/follow12.wav'
fx, noise, swoosh, env, tone, SR = B.fx, B.noise, B.swoosh, B.env, B.tone, B.SR
P_ = R + '/sfxlib/cc0/paste/'          # real recordings, CC0 (Freesound), list in MANIFEST.tsv
def clip(f, a, d, lp=None, hp=60, rate=1.0, i=.004, o=.05):
    x = B.load(P_ + f + '.mp3')[int(a * SR):int((a + d) * SR)]; x = B.filt(x, lp, hp); x = x / (np.abs(x).max() + 1e-6)
    if rate != 1: x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x).astype(np.float32)
    return env(x, i, o)
def bed(f, a, d, lp, rate=1.0):
    """a stretch of a recording, evened out: clicks held back so it can lie under a move of any length"""
    x = clip(f, a, d, lp, 90, rate, .01, .01); e = np.sqrt(np.convolve(x ** 2, np.ones(3000) / 3000, 'same')) + .02; x = x / e ** .7; return np.tanh(x / np.percentile(np.abs(x), 99.5) * 1.1)
def build(DUR, FULL):
    """a sound only where something on screen makes one. times are the ones of film2.py"""
    mix = np.zeros(int((DUR + 3) * SR), np.float32); m_ = lambda t: RT.to_en(t) if EN else t
    def put(t, a, v): i = max(0, int(t * SR)); a = a[:max(0, len(mix) - i)]; mix[i:i + len(a)] += a * v
    def add(t, a, v): put(m_(t), a, v)
    gel = bed('plastic_bottle_squeeze_3_567896', 10.3, 4.6, 6500, .85); wet = bed('slime_0_711416', 3.4, 2.1, 5000, .9)
    def flow(t0, t1, v, k=0, pulse=0):          # paste on the move, from t0 to t1, breathing with the squeeze
        a, b = m_(t0), m_(t1); n = int((b - a) * SR); q = np.resize(np.r_[gel, gel[::-1]], n + k * 9000)[k * 9000:][:n] * .75 + np.resize(np.r_[wet, wet[::-1]], n + k * 7000)[k * 7000:][:n] * .5; x = np.arange(n) / SR; q = q * (1 if not pulse else .55 + .45 * np.abs(np.sin(np.pi * pulse * x))); put(a, 1.2 * env(q.astype(np.float32), min(.06, n / SR / 4), min(.22, n / SR / 3)), v)
    w = lambda n, x, k=0: S[n] + rel(n, x, k); s = S
    thud = clip('plastic_bottle_drop_1_581278', 1.86, .26, 3800, 70, .85); thud2 = clip('plastic_bottle_drop_1_581278', 3.42, .2, 3000, 70, .9); pop = clip('plastic_bottle_squeeze_0_445973', .205, .26, 7000); sq = [clip('squelch_3_837367', a, d, 7500, 70, r) for a, d, r in ((.18, .62, .9), (1.68, .42, .85), (3.05, .6, .8))]; spl = clip('splat_0_684877', 5.80, .5, 7000, 60); slap = clip('paper_slap_2_272496', .93, .3); poke = [clip('plastic_drop_table_0_505963', a - .02, .14, 8000, 120) for a in (3.33, 5.48, 7.41, 9.39, 10.96, 12.91)]
    pk = lambda a: int(np.argmax(np.abs(a))) / SR          # so the hit itself, not the start of the file, sits on the frame
    hit = lambda t, a, v: put(m_(t) - pk(a), a, v)
    flow(.0, 2.15, .34)          # 1 the paste rolls on to the brush
    hit(s['b02'] + .26, thud, .75); hit(s['b02'] + .60, pop, .42); a = w('b02', '\u05d0\u05d6') + .1; flow(a, a + .75, .30, 1)          # 2 lands, the front half jumps off, the red is pushed up
    hit(s['b03'] + .28, thud, .75); f = w('b03', '\u05de\u05de\u05dc\u05d0'); k = w('b03', '\u05e9\u05dd') - .1; flow(f - .1, f + 1.45, .34, 2); flow(k, k + .82, .36, 3)          # 3 lands, white, red
    k = w('b04', '\u05dc\u05d5\u05d7\u05e5') - .1; hit(k + .16, sq[0], .60); flow(k + .1, s['b05'] - .1, .36, 1, 1.3)          # 4 squeezed, it bursts out
    m = w('b05', '\u05de\u05db\u05e0\u05d9\u05e1'); [hit(m + x, a, .72) for x, a in zip((.06, .70, 1.36), sq)]          # 5 the pipe goes in, three pushes
    flow(s['b06'] + .3, s['b06'] + 3.1, .32, 2, 1.35)          # 6 the white leaves
    dd = (s['b08'] - s['b07']) / 6; [hit(s['b07'] + (i + .44) * dd, a, .60) for i, a in enumerate(poke)]          # 7 six pokes
    k = w('b08', '\u05d5\u05d4\u05d9\u05d0'); flow(k + .02, s['b09'] - .06, .36, 3, 1.3); hit(k + .25, sq[1], .50); hit(k + .72, sq[2], .55)          # 8 red through the holes, then out with the stripes
    flow(s['b09'] + .02, s['b10'] - .15, .36, 1); hit(s['b10'] + .32, slap, .70)          # 9 the rope rises  10 the sheet hits the table
    c = w('b11', '\u05ea\u05e1\u05e4\u05d5\u05e8'); a, b = m_(s['b11'] + .12), m_(c - .15); br = bed('toothbrush_3_378629', 6.15, 1.9, 9000); n = int((b - a) * SR); x = np.arange(n) / SR; put(a, env((np.resize(br, n) * (.35 + .65 * np.abs(np.cos(11.5 * (x * (c - .15 - s['b11'] - .12) / (b - a) + .12))))).astype(np.float32), .05, .25), .42)          # 11 brushing, one stroke of sound for one stroke on screen
    if FULL: [put(a, B.load(p), v * .16) for a, p, v in FC.sfx(CIN, CTAP)]
    return mix[:int(DUR * SR)]
def _v(DUR):          # our one take, in one piece, the follow line after it
    mix = np.zeros(int((DUR + 5) * SR), np.float32); v = B.load(D + ('/voice_fast_en.wav' if EN else '/voice_fast.wav')); r = lambda a: np.sqrt(np.mean(a[np.abs(a) > .02] ** 2))
    def put(t, a): i = int(t * SR); a = a[:max(0, len(mix) - i)]; mix[i:i + len(a)] += a
    put(HEAD, env(v, .002, .01)); f = B.load(B.FOL)[:int(FC.LEN * SR)]; put(CIN, f * r(v) / r(f)); return mix[:int(DUR * SR)]
B.voice = lambda DUR, trial=None: _v(DUR); B.build = build
def master(DUR, out):
    import subprocess; B.master(DUR, out + '.m.wav', True, 1.0); subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', out + '.m.wav', '-af', 'aresample=192000,alimiter=limit=0.76:attack=2:release=40:level=false,aresample=48000', out])
if __name__ == '__main__': master(RT.END if EN else END, sys.argv[1])
