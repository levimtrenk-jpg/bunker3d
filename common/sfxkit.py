# event sounds from real CC0 recordings. a sound only where the picture makes one; nothing from ElevenLabs, no music
import os, glob, subprocess, numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR = 44100; DIRS = [R + '/sfxlib/cc0/body', R + '/sfxlib/cc0/night', R + '/marble', R + '/marble/sfx2', R + '/sfxlib/cc0/paste']
def load(name, a=0, d=None, lp=None, hp=70, rate=1.0):
    f = [q for k in DIRS for q in glob.glob(k + '/' + name + '*.mp3')][0]; af = f'highpass=f={hp}' + (f',lowpass=f={lp}' if lp else ''); x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a)] + (['-t', str(d)] if d else []) + ['-i', f, '-af', af, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).copy()
    if rate != 1: x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x)
    return x / (np.abs(x).max() + 1e-6)
def env(x, i=.005, o=.05): n = len(x); a, b = min(n // 2, int(i * SR)), min(n // 2, int(o * SR)); e = np.ones(n); e[:a] = np.linspace(0, 1, a); e[n - b:] = np.linspace(1, 0, b); return x * e
def even(x): e = np.sqrt(np.convolve(x ** 2, np.ones(4000) / 4000, 'same')) + .02; x = x / e ** .7; return np.tanh(x / np.percentile(np.abs(x), 99.5))
class Mix:
    def __init__(s, DUR, SHOTS, to): s.mix = np.zeros(int((DUR + 4) * SR)); s.S = {q[0]: q[1] for q in SHOTS}; s.E = {q[0]: q[2] for q in SHOTS}; s.to = to
    def put(s, i, a, v): i = max(0, int(i)); a = a[:max(0, len(s.mix) - i)]; s.mix[i:i + len(a)] += a * v
    def hit(s, sh, t, a, v): s.put(s.to(s.S[sh] + t) * SR - int(np.argmax(np.abs(a))), env(a, .002, .06), v)          # the strike itself sits on the frame
    def at(s, sh, t, a, v, i=.01, o=.08): s.put(s.to(s.S[sh] + t) * SR, env(a, i, o), v)          # starts here
    def bed(s, sh, a, b, x, v, i=.08, o=.12, shape=None):
        """x under the shot from a to b (None = to its end)"""
        t0, t1 = s.to(s.S[sh] + a), s.to(s.E[sh] if b is None else s.S[sh] + b); n = max(1, int((t1 - t0) * SR)); q = np.resize(np.r_[x, x[::-1]], n); q = q * (np.interp(np.linspace(0, 1, n), *shape) if shape else 1); s.put(t0 * SR, env(q, i, o), v)
