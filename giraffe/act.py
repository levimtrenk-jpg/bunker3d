"""the bit: timing, mouth, gestures (seconds on the clip's clock)"""
import os, sys, math, json, subprocess, numpy as np
FD = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, FD + '/../humans'); SR = 48000; DUR = 12.2; FPS = 30
SEG = [(.10, 4.14, .25), (5.86, 6.74, 4.95), (7.92, 10.48, 7.45)]            # voice take: from, to, where it plays
WR = [(.16, .48, 'שלום'), (.56, 1.32, 'לכולם'), (1.867, 1.96, 'אתם'), (2.0, 2.24, 'יודעים'), (2.32, 2.4, 'מה'), (2.48, 2.72, 'הכי'), (2.88, 3.04, 'קשה'), (3.12, 3.44, 'בלהיות'), (3.467, 4.04, "ג'ירפה"), (5.947, 6.0, 'כאב'), (6.08, 6.58, 'גרון'), (8.0, 8.48, 'שלושה'), (8.56, 9.16, 'ימים'), (9.28, 9.36, 'עד'), (9.44, 9.76, 'שהתה'), (9.84, 10.46, 'מגיע')]
def onclip(t):
    for a, b, p in SEG:
        if a - .1 <= t <= b + .1: return t - a + p
W = [(onclip(a), onclip(b), w) for a, b, w in WR]
def load(f):                                                   # wav only: the render runners have no ffmpeg
    from scipy.io import wavfile
    sr, x = wavfile.read(f'{FD}/{f}'); assert sr == SR
    return x.astype(np.float32) / 32768
def voice():
    x = load('voice.wav'); y = np.zeros(int(DUR * SR), np.float32); f = int(.02 * SR); r = np.linspace(0, 1, f)
    for a, b, p in SEG: s = x[int(a * SR):int(b * SR)].copy(); s[:f] *= r; s[-f:] *= r[::-1]; i = int(p * SR); y[i:i + len(s)] += s
    return y
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
def K(keys, t):
    """eased keys: [(time, value or tuple)]"""
    if t <= keys[0][0]: return np.array(keys[0][1], float)
    for (a, u), (b, v) in zip(keys, keys[1:]):
        if t <= b: k = ss(t, a, b); return np.array(u, float) * (1 - k) + np.array(v, float) * k
    return np.array(keys[-1][1], float)
# real spoken sounds of each word (the unvoweled guesser gets Hebrew vowels wrong)
SAY = {'שלום': 'S a L O M', 'לכולם': 'L E k U L a M', 'אתם': 'a D E M', 'יודעים': 'y O D I M', 'מה': 'M a', 'הכי': 'a k I', 'קשה': 'k a S E', 'בלהיות': 'M I L I y O D', "ג'ירפה": 'S I R a F a', 'כאב': 'k E E F', 'גרון': 'k a R O N', 'שלושה': 'S L O S a', 'ימים': 'y a M I M', 'עד': 'a D', 'שהתה': 'S E a D E', 'מגיע': 'M a k I a'}
#        jaw open, lip width (-1 round .. 1 spread), lips pressed, lip on teeth, share of the word
SH = dict(a=(1., .15, 0, 0, 1.7), E=(.62, .65, 0, 0, 1.5), I=(.34, 1., 0, 0, 1.4), O=(.62, -1., 0, 0, 1.6), U=(.34, -1., 0, 0, 1.5), M=(0., -.05, 1, 0, 1.0), F=(.14, .1, 0, 1, .9), L=(.52, .15, 0, 0, .8), D=(.26, .25, 0, 0, .7), k=(.46, .05, 0, 0, .7), R=(.40, -.25, 0, 0, .8), S=(.20, -.60, 0, 0, 1.0), N=(.24, .15, 0, 0, .8), y=(.26, .75, 0, 0, .7))
class Mouth:
    def __init__(s):
        x = voice(); n = int(DUR * 120); h = SR // 120; e = np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)); k = np.hanning(9); k /= k.sum(); e = np.convolve(e, k, 'same'); s.e = np.clip(e / np.percentile(e[e > 1e-3], 88), 0, 1.15)
        s.c = np.tile((.12, 0., 0., 0.), (n, 1))
        for a, b, w in W:
            v = SAY[w].split(); d = np.array([SH[q][4] for q in v]); t0, t1 = a - .04, max(b, a + .075 * len(v)) + .02; ed = t0 + (t1 - t0) * np.r_[0, np.cumsum(d)] / d.sum()
            for q, u0, u1 in zip(v, ed, ed[1:]): i, j = int(u0 * 120), max(int(u1 * 120), int(u0 * 120) + 1); s.c[i:j] = SH[q][:4]
        for i, m in enumerate((9, 9, 5, 7)): k = np.hanning(m); k /= k.sum(); s.c[:, i] = np.convolve(s.c[:, i], k, 'same')
        s.c[:, 2] = np.clip(s.c[:, 2] * 1.8, 0, 1)
        for a, b, w in W:                                    # m / b lips must really meet, however short the sound
            v = SAY[w].split(); d = np.array([SH[q][4] for q in v]); t0, t1 = a - .04, max(b, a + .075 * len(v)) + .02; ed = t0 + (t1 - t0) * np.r_[0, np.cumsum(d)] / d.sum()
            for q, u0, u1 in zip(v, ed, ed[1:]):
                if q == 'M': c = int((u0 + u1) * 60); s.c[max(0, c - 5):c + 6, 2] = 1
    def __call__(s, t): i = min(max(int((t + .02) * 120), 0), len(s.e) - 1); return (s.e[i], *s.c[i])
LAUGH = [(5.75, 7.35, .55), (9.75, 12.2, 1.)]
def pose(m, t):
    e, o, w, p, fv = m(t); L = max([l * ss(t, a, a + .35) * (1 - ss(t, b - .3, b + .1)) for a, b, l in LAUGH]); n = lambda f, q: math.sin(2 * math.pi * f * t + q) + .5 * math.sin(2 * math.pi * f * 2.3 * t + q * 2.1)
    sp = min(1, sum(1 for a, b, _ in W if a - .12 < t < b + .12)); jaw = .8 + 18.5 * o * (.55 + .5 * e ** .7) * (1 - p); jaw = jaw * sp + (1 - sp) * (1.2 + L * (6 + 3.5 * abs(math.sin(t * 13)) * (t > 9.9)))
    d = dict(press=p * sp, fv=fv * sp, jaw=jaw, wide=w * sp + .5 * L * (1 - sp), lift=.35 + .2 * e * sp + .45 * L, smile=.45 + .5 * L + .15 * n(.21, 1))
    # hooves: (time, target) for each front leg. rest = one on the stand, the other low
    R = K([(0, (-.60, -.42, 1.62)), (.35, (-.62, -.46, 1.74)), (.62, (-.72, -.40, 1.70)), (.88, (-.58, -.46, 1.76)), (1.3, (-.70, -.42, 1.62)), (1.75, (-.46, -.44, 1.18)), (2.25, (-.44, -.56, 1.36)), (2.75, (-.50, -.50, 1.20)), (3.25, (-.46, -.58, 1.42)), (3.75, (-.30, -.52, 1.58)), (4.4, (-.30, -.50, 1.55)), (4.95, (-.20, -.36, 1.66)), (5.35, (-.15, -.34, 1.74)), (6.5, (-.20, -.36, 1.66)), (7.1, (-.48, -.46, 1.16)), (7.55, (-.42, -.60, 1.44)), (7.95, (-.46, -.54, 1.28)), (8.35, (-.42, -.62, 1.50)), (8.9, (-.52, -.50, 1.30)), (9.45, (-.62, -.46, 1.50)), (9.9, (-.70, -.40, 1.48)), (11., (-.68, -.42, 1.40)), (12.2, (-.60, -.44, 1.26))], t)
    Q = K([(0, (.255, -.60, 1.22)), (1.55, (.255, -.60, 1.22)), (2.1, (.46, -.44, 1.26)), (2.6, (.50, -.48, 1.42)), (3.1, (.46, -.44, 1.24)), (3.8, (.56, -.42, 1.46)), (4.5, (.54, -.42, 1.40)), (5.2, (.44, -.44, 1.18)), (6.9, (.42, -.46, 1.16)), (7.5, (.46, -.50, 1.36)), (8.1, (.44, -.46, 1.22)), (8.8, (.50, -.48, 1.40)), (9.4, (.60, -.44, 1.50)), (9.9, (.68, -.38, 1.50)), (11., (.66, -.40, 1.40)), (12.2, (.50, -.44, 1.22))], t)
    b = lambda q: np.array([.012 * n(.7, q), .010 * n(.9, q + 1), .016 * n(.8, q + 2)]); d.update(hr_=tuple(R + b(0)), hl=tuple(Q + b(3) * ss(t, 1.4, 2)), el=(.7, .45, -.6), er=(-.7, .45, -.6))
    hy, hp, hr, np_, ny = K([(0, (0, -10, -4, 6, 2)), (.45, (3, -16, -7, 9, 4)), (1.4, (-6, -9, 5, 6, -4)), (2.2, (-3, -13, 6, 8, -2)), (3.0, (7, -9, -5, 6, 5)), (3.75, (2, -15, -12, 10, 2)), (4.6, (1, -14, -11, 10, 1)), (5.0, (0, -5, 0, 3, 0)), (5.6, (0, -7, 0, 4, 0)), (6.3, (-9, -9, 5, 5, -5)), (7.2, (8, -9, -5, 6, 5)), (7.8, (2, -14, -4, 9, 1)), (8.5, (-4, -8, 6, 6, -2)), (9.2, (2, -14, -4, 10, 0)), (9.85, (0, -18, 9, 13, 0)), (10.6, (-10, -12, 6, 9, -5)), (11.5, (9, -13, -7, 9, 5)), (12.2, (3, -11, -4, 7, 2))], t)
    d.update(hy=hy + .8 * n(.45, 0), hp=hp - 3.2 * e * sp + 1.6 * L * math.sin(t * 13), hr=hr + .8 * n(.35, 2), np_=np_ + .8 * n(.3, 1), ny=ny, nr=1.2 * n(.28, 4)); d.update(sway=1.6 * math.sin(t * 2.1) + 1.2 * L * math.sin(t * 6.5), turn=-4 + 3 * n(.17, 1), lean=2 + 2 * e * sp - 3 * ss(t, 4.7, 5) * (1 - ss(t, 6, 7)), hip=.018 * math.sin(t * 2.1 + .6))
    bl = max(max(0, 1 - abs(t - c) / .085) for c in (1.52, 3.05, 4.72, 6.9, 8.62, 11.15)); slow = .55 * ss(t, 4.85, 5.1) * (1 - ss(t, 5.8, 6.2)); d['blink'] = min(1, max(bl, slow)); d['brow'] = K([(0, .9), (1.5, .5), (3.4, 1.3), (4.6, 1.1), (4.95, -.6), (5.9, -.4), (6.6, .8), (8.3, .4), (9.5, 1.2), (12.2, .8)], t).item(); d['ear'] = (6 * n(.5, 0) + 16 * L * math.sin(t * 9), -6 + 6 * n(.43, 2) - 16 * L * math.sin(t * 9 + 1)); d['look'] = tuple(K([(0, (0, 0)), (1.5, (-5, 0)), (2.8, (6, 0)), (4.5, (0, 2)), (6.2, (-10, 0)), (7., (9, 0)), (8, (0, 0)), (10.4, (-11, -1)), (11.4, (10, -1)), (12.2, (0, 0))], t)); return d
def camera(t):
    """location, target, lens, focus"""
    if t < 1.55: k = t / 1.55; return (-.35, -6.4 + .35 * k, 1.5), (.02, .1, 1.46), 58, 6.1 - .35 * k
    if t < 4.72: k = (t - 1.55) / 3.17; return (-.42, -3.75 + .20 * k, 1.95), (.05, -.15, 1.90), 55, 3.35 - .20 * k
    if t < 7.35: k = (t - 4.72) / 2.6; return (.30, -3.05 + .16 * k, 2.10), (.02, -.15, 2.08), 66, 2.62 - .16 * k
    if t < 9.72: k = (t - 7.35) / 2.4; return (-.42, -3.70 + .22 * k, 1.95), (.05, -.15, 1.90), 55, 3.30 - .22 * k
    k = (t - 9.72) / 2.5; return (-.55, -5.4 - .5 * k, 1.55), (.02, .0, 1.56), 58, 5.15 + .5 * k
