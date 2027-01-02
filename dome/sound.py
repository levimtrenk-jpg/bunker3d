# every sound is made here from noise and waves, plus a few CC0 recordings (sfxlib). no siren on purpose.
import numpy as np, subprocess, os
from scipy.signal import butter, sosfilt
D = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.dirname(D) + '/sfxlib/cc0/'; SR = 48000; G = np.random.default_rng(7)
T = lambda d: np.arange(int(d * SR)) / SR
def flt(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, 'high', fs=SR, output='sos'), x, axis=-1)
    if hi: x = sosfilt(butter(o, hi, 'low', fs=SR, output='sos'), x, axis=-1)
    return x
def nz(d): return G.normal(size=(2, int(d * SR))).astype(float)
def norm(x): return x / (np.abs(x).max() + 1e-9)
def sweep(d, f0, f1, c=3.): t = T(d); f = f1 + (f0 - f1) * np.exp(-c * t); return np.sin(2 * np.pi * np.cumsum(f) / SR)
def lib(f, a, d, lo=None, hi=None): x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(d), '-i', LIB + f, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).T.astype(float); return norm(flt(x, lo, hi)) * fade(x.shape[1])
def fade(n, a=.004, b=.06): t = np.arange(n) / SR; return np.clip(t / a, 0, 1) * np.clip((n / SR - t) / b, 0, 1)
def boom(d=3., big=1., far=0.):
    """crack, chest hit, rolling tail, falling debris"""
    t = T(d); x = nz(d); crack = flt(x, 900, 9000) * np.exp(-t * 26) * .9 * (1 - far); body = flt(nz(d), 35, 700 - 400 * far) * np.exp(-t * 3.2 / big) * 2.6; tail = flt(nz(d), 40, 240) * np.exp(-t * 1.15 / big) * 2.8 * (1 + .5 * np.sin(2 * np.pi * 3.1 * t + np.sin(5 * t))); sub = np.stack([sweep(d, 95, 27, 5.)] * 2) * np.exp(-t * 2.2 / big) * 1.25; cr = flt(nz(d) * (G.random((1, len(t))) > .9965) * 9, 500, 6000) * np.exp(-t * 1.7) * .5; return norm(np.tanh(1.5 * (crack + body + tail + sub + cr))) * fade(len(t), .001, .3)
def roar(d, rise=.25, hi=2600, lo=45):
    """rocket engine: torn, crackling noise"""
    t = T(d); x = flt(nz(d), lo, hi); k = np.maximum(0, flt(G.normal(size=len(t)), None, 60)); x = np.tanh(2.2 * norm(x) * (1 + 9 * k)); return norm(x + .7 * norm(flt(nz(d), 30, 170))) * np.clip(t / rise, 0, 1) ** 1.5 * fade(len(t), .004, .25)
def whoosh(d=.7, hi=3800, peak=.55, pan=1):
    t = T(d) / d; env = np.exp(-((t - peak) / .17) ** 2); x = np.zeros((2, len(t)));
    for i, c in enumerate((350, 900, 2000, hi)): x += flt(nz(d), c * .6, c * 1.5) * np.exp(-((t - peak + .09 * (i - 1.5)) / .16) ** 2)
    L = .5 + .5 * pan * (t - .5) * 2; return norm(x * np.stack([np.sqrt(np.clip(1 - L, 0, 1)) + .2, np.sqrt(np.clip(L, 0, 1)) + .2])) * fade(len(t), .01, .05)
def passby(d=1., f0=420, f1=150): t = T(d); u = t / d; f = f1 + (f0 - f1) / (1 + np.exp(14 * (u - .5))); tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * .25; x = flt(nz(d), 120, 5200) + tone; env = 1 / (1 + ((u - .5) / .14) ** 2); return norm(x * env * np.stack([1.1 - u, .1 + u])) * fade(len(t), .02, .1)
def riser(d=1.): t = T(d); u = t / d; f = 120 * 2 ** (3.2 * u); return norm(np.stack([np.sin(2 * np.pi * np.cumsum(f * k) / SR) for k in (1, 1.006)]) * .5 + norm(flt(nz(d), 1500, 9000)) * .8 * u) * u ** 2.2 * fade(len(t), .01, .01)
def hit(d=1.1, f=52): t = T(d); return norm(np.tanh(2 * (np.stack([sweep(d, 180, f, 16)] * 2) * np.exp(-t * 4.5) + flt(nz(d), 200, 3000) * np.exp(-t * 38) * .5))) * fade(len(t), .001, .1)
def ticks(d, n, f=2400, up=1.25):
    x = np.zeros((2, int(d * SR)))
    for i in range(n): u = i / n; a = int(d * SR * (1 - (1 - u) ** 1.6)); t = T(.03); b = np.sin(2 * np.pi * f * up ** (2 * u) * t) * np.exp(-t * 190); m = min(len(b), x.shape[1] - a); x[:, a:a + m] += b[:m] * (.5 + .5 * u)
    return x * .8
def beam(d): t = T(d); f = 92; w = sum(np.sign(np.sin(2 * np.pi * f * k * t + k)) / k for k in (1, 2.01, 3.02, 5.03)); hz = np.sin(2 * np.pi * (1750 + 40 * np.sin(2 * np.pi * 31 * t)) * t) * .16; x = np.stack([flt(w, 80, 2600), flt(np.roll(w, 90), 80, 2600)]) * (.8 + .2 * np.sin(2 * np.pi * 47 * t)) + hz + flt(nz(d), 3000, 9000) * .18; z = np.exp(-t * 22) * np.sin(2 * np.pi * np.cumsum(300 + 4200 * np.exp(-t * 16)) / SR) * 1.6; return norm(x + z) * fade(len(t), .002, .08)
def rattle(d, f=3200): t = T(d); g = (np.sin(2 * np.pi * 27 * t) > .55) * 1.; x = flt(nz(d) * g, f * .5, f * 2.4) + .8 * flt(nz(d) * np.roll(g, 400), 180, 700); return norm(x) * np.exp(-t * 2.1) * fade(len(t), .002, .1)
def sizzle(d): t = T(d); x = flt(nz(d), 2500, 11000) * (.5 + .5 * G.random(len(t)).cumsum() % 1) + flt(nz(d) * (G.random((1, len(t))) > .996) * 8, 900, 9000); return norm(x) * fade(len(t), .03, .1)
def drone(d, f=46): t = T(d); return norm(np.stack([sum(np.sin(2 * np.pi * f * k * (1 + .0015 * c) * t + c * k) / k ** 1.4 for k in (1, 1.5, 2, 3.01)) for c in (-1, 1)]) * (.75 + .25 * np.sin(2 * np.pi * .35 * t)) + .25 * norm(flt(nz(d), 50, 320))) * fade(len(t), .05, .15)
def paper(d): x = np.zeros((2, int(d * SR))); [x.__setitem__((slice(None), slice(a, a + 2400)), x[:, a:a + 2400] + flt(nz(.05), 1800, 9000) * np.hanning(2400) * G.uniform(.3, 1)) for a in G.integers(0, x.shape[1] - 2400, int(26 * d))]; return norm(x) * fade(x.shape[1])
def steps(d, r=2.6):
    x = np.zeros((2, int(d * SR)))
    for i in range(int(d * r * 2)): a = int(i / (2 * r) * SR); t = T(.16); b = flt(nz(.16), 60, 900) * np.exp(-t * 34) + flt(nz(.16), 1500, 6000) * np.exp(-t * 80) * .3; m = min(b.shape[1], x.shape[1] - a); x[:, a:a + m] += b[:, :m]
    return norm(x)
def build(DUR, S):
    S = {q[0]: (q[1], q[2]) for q in S}; out = np.zeros((2, int(DUR * SR) + SR)); 
    def at(nm, t, x, a): i = int((S[nm][0] + t) * SR); i0 = max(0, -i); i = max(0, i); m = min(x.shape[1] - i0, out.shape[1] - i); out[:, i:i + m] += a * x[:, i0:i0 + m]
    d = lambda n: S[n][1] - S[n][0]
    at('a1', 0, drone(3.4, 41), .30); at('a1', 0, steps(1.15), .42); at('a1', .02, boom(1.4, .7, .8), .42); at('a1', .88, boom(1.5, .8, .7), .5); at('a1', .95, whoosh(.9, 4200, .5), .55)
    [at('a2', .12 + .42 * i, passby(1., 520 - 60 * i, 190 - 20 * i), .30) for i in range(4)]; at('a2', .45, boom(2.2, 1., .6), .62); at('a2', 1.05, boom(2.2, 1.1, .5), .62)
    at('b1', 0, drone(d('b1'), 55), .28); at('b1', -.1, whoosh(.8), .4); at('b1', .05, roar(d('b1'), .1, 1100), .30); at('b1', .35, passby(1.1, 300, 90), .5)
    at('b2', -.15, whoosh(.7, 5000), .42); at('b2', 0, drone(d('b2'), 62), .24); at('b2', .15, ticks(2.3, 34), .15); [at('b2', .1 + .33 * i, passby(.9, 800, 320), .12) for i in range(6)]
    at('c1', -.12, whoosh(.6), .5); at('c1', 0, roar(d('c1'), .04, 4200), .62); at('c1', .1, ticks(1.25, 30, 1700), .12); at('c1', 1.0, hit(), .5)
    at('c2', 0, roar(d('c2'), .04, 3000), .42); at('c2', .35, passby(1.0, 1500, 420), .5); at('c2', 1.0, whoosh(.9, 3000, .6), .45)
    at('d1', -.25, riser(.66), .34); at('d1', .42, boom(4.6, 1.9), 1.15); at('d1', .42, hit(1.5, 34), .7)
    at('d2', .36, boom(2.6, 1.3, .6), .85); at('d2', .38, rattle(1.5), .62); at('d2', .40, rattle(1.3, 5200), .32); at('d2', .36, whoosh(.9, 2000, .25), .4)
    at('e1', 0, lib('motors/MOTRSrvo_Spaceship_servo_motors_from_2010_CS_USC.mp3', .3, 1.0, 120, 6000), .36); at('e1', .74, lib('metal/METLCrsh_Heavy_metal_objets_crashing_on_stone_floor__CS_USC.mp3', .2, .8, 90, 5000), .30); at('e1', 0, drone(d('e1') + d('e2'), 49), .22); at('e1', 1.0, hit(), .42)
    at('e2', -.05, whoosh(.55), .4); at('e2', .12, roar(.55, .2, 700), .35); at('e2', .55, hit(1.4, 38), .75)
    at('f1', 0, lib('mechanical/MECHLock_Lock_opens__could_be_door__gun_or_other_small_CS_USC.mp3', 0, .4), .4); at('f1', .20, boom(1.6, 1.1), .8); at('f1', .22, roar(2.3, .03, 5200), .85); at('f2', 0, roar(1.6, .02, 2200), .55); at('f2', .1, whoosh(1.1, 2600, .5), .5); at('f2', .2, ticks(1.35, 30, 1500), .13); at('f2', 1.2, drone(1.4, 72), .30)
    at('f3', 0, drone(.9, 72), .24); at('f3', .18, riser(.66), .36); at('f3', .92, hit(1.8, 30), 1.0); at('f3', .92, boom(3.2, 1.6), 1.1); at('f3', .92, lib('metal/METLCrsh_Car_crash__no_motor_sound__metallic_CS_USC.mp3', .1, 1.5, 150, 9000), .55)
    at('g1', -.1, whoosh(.6), .4); at('g1', .1, paper(d('g1') - .1), .22); at('g1', .28, ticks(1.5, 44, 1200), .17); at('g1', 1.72, hit(1.4, 40), .8); at('g1', 0, drone(d('g1'), 46), .2)
    [(at('h1', .15 + .40 * i, boom(.9, .5), .62), at('h1', .16 + .40 * i, roar(1.1, .02, 6000), .48), at('h1', .2 + .40 * i, whoosh(.7, 5200, .25, 1 if i % 2 else -1), .36)) for i in range(5)]
    at('h2', 0, passby(1.1, 620, 240), .45); at('h2', .1, roar(.85, .2, 3600), .35); at('h2', .95, boom(3.0, 1.35), 1.1); at('h2', .95, hit(1.2, 36), .6)
    at('i1', .1, lib('motors/MOTRSrvo_Spaceship_servo_motors_from_2010_CS_USC.mp3', .3, 1.0, 120, 6000), .40); at('i1', 0, drone(d('i1'), 58), .24); at('i1', 1.1, riser(.62), .28); at('i1', 1.72, beam(d('i1') - 1.72), .62); at('i1', 1.72, hit(1., 60), .5)
    at('i2', -.08, whoosh(.5), .35); at('i2', 0, drone(d('i2'), 58), .24); at('i2', .1, lib('motors/MOTRSrvo_Spaceship_servo_motors_from_2010_CS_USC.mp3', .5, 1.1, 120, 6000), .30); at('i2', 1.72, whoosh(.5), .35); [at('i2', 2.88 + .52 * i, beam(.34), .55) for i in range(3)]
    at('i3', -.05, whoosh(.5), .35); at('i3', 0, lib('motors/MOTRTurb_Engine_room__high_whine_from_turbines_CS_USC.mp3', 1, 2.3, 200, 5000), .18); at('i3', .3, beam(1.13), .55); at('i3', .45, sizzle(1.5), .40); at('i3', 1.28, boom(1.6, .8), .8); at('i3', 1.3, passby(1.0, 700, 160), .4)
    at('j1', -.1, whoosh(1.7, 4200, .8), .75); at('j1', .1, passby(1.5, 420, 80), .5); at('j1', .9, riser(.68), .25)
    at('j2', 0, lib('doors/DOORPrisn_Jail_door_squeak__could_be_other_large_door_CS_USC.mp3', .2, .7, 120, 7000), .35); at('j2', .70, hit(1.2, 44), 1.0); at('j2', .70, lib('metal/METLCrsh_Heavy_metal_objets_crashing_on_stone_floor__CS_USC.mp3', .0, .9, 80, 3500), .55); at('j2', .86, lib('mechanical/MECHLock_Lock_opens__could_be_door__gun_or_other_small_CS_USC.mp3', 0, .5), .6)
    return out[:, :int(DUR * SR)]
