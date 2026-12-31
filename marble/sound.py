# sound of the marbles: real CC0 recordings (MANIFEST.tsv, sfx2/MANIFEST.tsv), each one only where the picture makes it. no music, nothing from ElevenLabs
import os, glob, subprocess, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); SR = 44100
def load(name, a=0, d=None, lp=None, hp=70, rate=1.0):
    f = [q for q in glob.glob(D + '/**/*.mp3', recursive=True) if os.path.basename(q).startswith(name)][0]; af = f'highpass=f={hp}' + (f',lowpass=f={lp}' if lp else ''); x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a)] + (['-t', str(d)] if d else []) + ['-i', f, '-af', af, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).copy()
    if rate != 1: x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x)
    return x / (np.abs(x).max() + 1e-6)
def env(x, i=.005, o=.05): n = len(x); a, b = min(n // 2, int(i * SR)), min(n // 2, int(o * SR)); e = np.ones(n); e[:a] = np.linspace(0, 1, a); e[n - b:] = np.linspace(1, 0, b); return x * e
def even(x): e = np.sqrt(np.convolve(x ** 2, np.ones(4000) / 4000, 'same')) + .02; x = x / e ** .7; return np.tanh(x / np.percentile(np.abs(x), 99.5))
def build(DUR, SHOTS, to=lambda t: t):
    mix = np.zeros(int((DUR + 4) * SR)); S = {q[0]: q[1] for q in SHOTS}; E = {q[0]: q[2] for q in SHOTS}; pk = lambda a: int(np.argmax(np.abs(a)))
    def put(i, a, v): i = max(0, int(i)); a = a[:max(0, len(mix) - i)]; mix[i:i + len(a)] += a * v
    def hit(sh, t, a, v): put(to(S[sh] + t) * SR - pk(a), env(a, .002, .06), v)          # the strike itself sits on the frame
    def bed(t0, t1, a, v, i=.08, o=.12, shape=None):
        n = int((to(t1) - to(t0)) * SR); q = np.resize(np.r_[a, a[::-1]], n); q = q * (np.interp(np.linspace(0, 1, n), *shape) if shape else 1); put(to(t0) * SR, env(q, i, o), v)
    roll = even(load('marble_roll_0', 1.35, 1.6)); clk = [load('marble_rolling_wood_2', a, .3, None, 400, r) for a, r in ((.38, 1), (1.48, 1.1), (3.0, .94))]; clank = [load('metal_clank_impact_1', 0, .5, 6500, 70, r) for r in (.80, .88, .96)]; fire = even(load('fire_crackling_2', 3, 9, 5000, 60)); lava = even(load('lava_bubbling_0', 6, 12, 3500, 50)); goo = even(load('syrup_1', 16.8, 4.6, 3500, 60)); hiss = even(load('air_hiss_0', 2, 4, 7000, 300)); mach = even(load('conveyor_2', 1, 10, 3000, 45)); siz = even(load('sizzling_1', 2, 9, 9000, 500)); plop = [load('water_drop_plop_%d' % i, 0, None, 7000) for i in range(3)]; sq = [load('squish_jelly_1', 0, None, 6000), load('squish_jelly_0', .0, .4, 6000)]; sm = [load('glass_bottle_smash_0'), load('glass_bottle_smash_2'), load('glass_bottle_smash_1', 1.9, 1.2)]; por = even(load('marbles_pouring_0', 0, 2.6, None, 200)); tick = load('scissors_2', 1.0, .12, None, 1500); sc = [load('scissors_1', a, .32, None, 150) for a in (.30, .70, 1.25, 1.75, 2.45)]; sha = even(load('shards_2', 0, 9, None, 300))
    e = lambda q: E[q]; s = lambda q, t=0: S[q] + t
    bed(0, 1.15, roll, .26, .02, .35); [hit('m1', t, clk[i], v) for i, (t, v) in enumerate(((.22, .42), (.34, .30), (.46, .34)))]          # rolls in, knocks the others
    for i, t in enumerate((.10, .62, 1.18)): hit('m4', t, sm[i], .52); bed(s('m4', t + .1), s('m4', min(2.1, t + .75)), sha, .13, .03, .3)          # three bottles
    bed(s('m5'), e('m5'), sha, .30, .04, .1); bed(s('m5'), e('m5'), fire, .13); bed(s('m6'), e('m6'), fire, .07)          # glass down the chute into the fire
    for u in np.linspace(0, 1, 22): hit('m6', .04 + .60 * (1 - (1 - u) ** (1 / 3)), tick, .12)          # the needle runs past the marks
    bed(s('m6', .5), e('m6'), hiss, .05, .1, .1); bed(s('m7'), e('m8'), lava, .15); bed(s('m7'), e('m7'), siz, .07); g = np.random.default_rng(6)
    [hit('m7', t, plop[i % 3], v) for i, (t, v) in enumerate(((.06, .22), (.22, .20), (.38, .26), (.68, .46), (.86, .22), (1.05, .20), (1.22, .20)))]
    bed(s('m8', .02), e('m8') - .05, goo, .18, .1, .2); hit('m8', .12, sq[0], .34)          # the iron lifts the rope
    bed(s('m9'), s('m9', .5), goo, .15); hit('m9', .52, plop[0], .5); bed(s('m9', .5), e('m10'), lava, .12, .1, .2)          # the drop lets go, the stream runs
    bed(s('m11'), e('m11'), lava, .09)
    for i in range(3): t = .55 + .42 * i; bed(s('m11', t - .05), s('m11', t + .30), hiss, .13, .03, .06); hit('m11', t + .27, clank[i], .60); bed(s('m11', t + .30), s('m11', t + .80), siz, .13, .01, .3)          # tube in, clank, sizzle
    bed(s('m12', .1), e('m12') - .05, goo, .22, .15, .25)          # colour pressed into the stream
    hit('m13', .20, sq[1], .55); bed(s('m13', .30), s('m13', 1.25), goo, .30, .05, .2); hit('m13', 1.42, sq[0], .40)          # doughnut
    bed(s('m14'), e('m14'), lava, .13)
    for n in range(5): hit('m15', max(.03, .52 * n), sc[n], .60); (hit('m15', .52 * n + .11, plop[n % 3], .20) if n < 5 else 0)          # snip, the piece drops
    bed(s('m17'), e('m19'), mach, .15, .10, .15, ([0, .05, .33, .36, .62, .66, 1], [.9, .9, .9, 1.25, 1.25, 1, 1])); bed(s('m20'), e('m20'), mach, .05)
    [hit('m17', .22 + k / 1.55, clank[k % 3] * .5 + 0, .42) for k in range(4)]; [bed(s('m17', .22 + k / 1.55), s('m17', .55 + k / 1.55), siz, .11, .01, .2) for k in range(4)]
    bed(s('m18'), e('m19'), roll, .06); bed(s('m20'), e('m20'), roll, .26, .06, .12); hit('m20', .24, clk[1], .30)          # off the screws on to the rails
    bed(s('m21'), e('m21'), por, .30, .05, .15); r2 = even(load('marble_roll_1', 1.3, 1.2)); bed(s('m21'), e('m21'), r2, .16, .1, .15)          # the storm of marbles
    [hit('m22', .44 + .05 * i, plop[i % 3], .34 - .05 * i) for i in range(4)]          # the glass falls apart in drops
    [hit('m23', .30 + .11 * i, plop[(i + 1) % 3], .16 + .015 * i) for i in range(8)]; hit('m23', 1.82, clk[0], .55); hit('m23', 1.84, clank[0], .12)          # drops close round the colour, it lands
    return mix
