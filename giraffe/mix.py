import act, math, numpy as np, subprocess, sys; from act import DUR, SR, FD, SEG, LAUGH, voice; from scipy.signal import resample, butter, sosfilt, fftconvolve
def load(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{FD}/{f}', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
N = int(DUR * SR); g = np.random.default_rng(3); L = [load(f) for f in ('laugh_f1.mp3', 'laugh_f2.mp3', 'laugh_m1.mp3', 'laugh_m2.mp3')]
def crowd(at, dur, n, tail=.9):
    y = np.zeros((N + SR * 9, 2), np.float32)
    for i in range(n):
        x = L[g.integers(4)]; p = g.uniform(.80, 1.24); x = resample(x, int(len(x) / p)).astype(np.float32); x /= np.abs(x).max() + 1e-6; s0 = int(g.uniform(.1, .6) * SR); x = x[s0:]; d = int((at + abs(g.normal(0, .16)) + (g.uniform(.2, .8) if i > n * .6 else 0)) * SR); ln = int(dur * g.uniform(.55, 1.) * SR); x = x[:ln].copy(); f = int(tail * SR * .6); f = min(f, len(x) // 2); x[-f:] *= np.linspace(1, 0, f) ** 1.5; x = sosfilt(butter(2, g.uniform(1800, 4200), 'low', fs=SR, output='sos'), x); a = g.uniform(.25, 1); pn = g.uniform(.15, .85); m = min(len(x), len(y) - d); y[d:d + m, 0] += x[:m] * a * (1 - pn); y[d:d + m, 1] += x[:m] * a * pn
    return y[:N] / math.sqrt(n)
t = np.arange(int(1.1 * SR)) / SR; ir = np.stack([g.normal(0, 1, len(t)) * np.exp(-t / .20) for _ in range(2)], 1); ir[:int(.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)); rv = lambda x: np.stack([fftconvolve(x[:, k], ir[:, k])[:N] for k in range(2)], 1)
c = crowd(5.62, 1.7, 22, .6) * .55 + crowd(9.86, 2.6, 46, .5) * 1.0 + crowd(1.05, .7, 6, .5) * .30; c = c * .55 + rv(c) * .75; v = voice(); v = v / np.percentile(np.abs(v[np.abs(v) > .01]), 97) * .5; vs = np.stack([v, v], 1); v2 = vs + rv(vs) * .11
amb = load('../sfxlib/cc0/ambience/AMBAmus_large_agitated_crowd_in_tent_before_performance_CS_USC.mp3')[:N]; amb = np.pad(amb, (0, N - len(amb))); amb = sosfilt(butter(2, 900, 'low', fs=SR, output='sos'), amb); amb = amb / (np.abs(amb).max() + 1e-6) * .035
y = v2 + c * 2.1 + amb[:, None]; e = int(.25 * SR); y[-e:] *= np.linspace(1, 0, e)[:, None]; print('voice/laugh rms', np.sqrt((v2[int(2 * SR):int(4 * SR)] ** 2).mean()), np.sqrt((c[int(10.2 * SR):int(11.6 * SR)] ** 2).mean()) * 2.1); y /= np.abs(y).max() / .9
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.2:LRA=11', '-ar', str(SR), sys.argv[1]], input=y.astype(np.float32).tobytes(), check=True)
