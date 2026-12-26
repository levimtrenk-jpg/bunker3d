# sound: every action makes its own sound at its own moment; no music. loader and master: ssound.py (own frozen copy)
import os, sys, json, importlib.util, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D)
_s = importlib.util.spec_from_file_location('ssound', D + '/ssound.py'); B = importlib.util.module_from_spec(_s); _s.loader.exec_module(B)
EN = bool(os.environ.get('EN')); LD = D; W_ = json.load(open(D + '/words.json')); _w = [x[2].strip('.,?!') for x in W_]; HEAD, INS = .10, 0.0; SPL = W_[_w.index('וכל')][0] - .06          # one clock for both languages: the Hebrew words
T = lambda v: v + HEAD
def at(w, k=0): return T(W_[[i for i, x in enumerate(_w) if x == w][k]][0])
sys.path[:0] = [R + '/common']; import follow_card12 as FC, narration as NR
CIN = T(W_[_w.index('למטה')][1]) + .06; CTAP = CIN + .42; CLEN = 1.05          # test of 27.12: a short card, the narration does not stop for it
A0 = lambda w, k=0: at(w, k) - .07
S_ = [('s01', 0), ('s02', A0('אבל')), ('s03', A0('כי')), ('s04', A0('הם', 0)), ('s05', A0('הממציא')), ('s06', A0('וחיפש')), ('s07', A0('ולמה')), ('s08', A0('לפי')), ('s09', T(SPL) + INS), ('s10', A0('וביחד')), ('s11', A0('אבל', 1)), ('s12', A0('תקראו')), ('s13', A0('גם')), ('s14', A0('כי', 1)), ('s15', A0('אז', 1)), ('s16', A0('נוכלים')), ('s17', A0('אז', 2)), ('s18', A0('קוד', 2))]; S = dict(S_)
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
    h = at('פינה', 1); add(h - .55, swoosh(.45, 1100), .12); add(h - .30, pap(1.6, .25), .12); add(h - .02, pap(.95, .22), .34); add(h, tone(.09, 170, 110, 30), .28); add(h + .14, env(noise(.22, 3800, 900), .02, .08), .16); add(h + .58, swoosh(.35, 1300), .07)
    b = at('לא') + .02; [add(b + d, env(np.sign(tone(.11, f)) * .5, .004, .03), .055) for d, f in ((0, 233), (.15, 185))]; add(b, tone(.16, 92, 70, 14), .20); [add(b + .62 + i * .52, tone(.05, 640, k=40), .035) for i in range(2)]; add(at('למה') - .05, swoosh(.55, 520), .16)
    # ---- 3: three heavy squares come up, the rest goes down
    s = S['s03']; add(s - .04, swoosh(.40, 900), .18)
    for i, w in enumerate((at('בפינות') + .02, at('שלושה') - .06, at('ריבועים') - .08)): r = .86 + .10 * i; add(w, env(noise(.26, 700, 90), .03, .08), .24); add(w + .02, fx('wooden_02', .8 * r, dur=.3), .16); add(w + .24, knock(.8 * r), .36); add(w + .24, tone(.14, 105 * r, 62, 18), .38); [add(w + .10 + .035 * j, fx('sfx100v2_wood_04', 1.1 + .1 * j, dur=.08), .07) for j in range(4)]
    q = at('שבכלל') - .05; g = np.random.default_rng(6); [add(q + .012 * 14 * g.random() + .05 + .22 * g.random(), fx('sfx100v2_wood_04', g.uniform(1.2, 2.2), dur=.07), g.uniform(.03, .08)) for _ in range(34)]; add(q, env(tone(.5, 150, 70), .05, .2), .12); add(q + .36, tone(.12, 80, 55, 20), .22)
    # ---- 4: the phone glides over, a frame snaps around each square
    s = S['s04']; add(s - .05, swoosh(.55, 480), .18); add(s, env(tone(1.75, 176, 208, h=((2, .4), (3, .2))) * (.8 + .2 * np.sin(np.arange(int(1.75 * SR)) / SR * 40)), .15, .3), .022)
    for i, w in enumerate((at('הסימן') - .02, at('שהטלפון') + .05, at('מחפש') + .02)): add(w - .02, swoosh(.16, 1700), .14); add(w + .10, fx('sfx100v2_metal_hit_01', 1.5 + .12 * i, dur=.16), .16); add(w + .10, knock(1.5), .20); add(w + .11, tone(.20, 784 * 1.189 ** i, k=13), .085)
    if not FULL: return mix[:int(DUR * SR)]
    g = np.random.default_rng(11); cube = lambda r=1.0: fx('sfx100v2_wood_04', r, dur=.08); thud = lambda r=1.0: fx('sfx100v2_wood_hit_03', r, dur=.25); yes = lambda t, v=1.0: (add(t, tone(.10, 988, k=16), .13 * v), add(t + .09, tone(.26, 1319, k=11), .14 * v), add(t, pop(1.3), .10 * v)); scan = lambda a, b, v=.022: add(a, env(tone(max(.2, b - a), 420, 560, h=((2, .3),)) * (.7 + .3 * np.sin(np.arange(int(max(.2, b - a) * SR)) / SR * 55)), .06, .08), v)
    # ---- 5: newspapers under the glass, then the cartons
    s = S['s05']; k = at('וקרטונים'); add(s - .05, swoosh(.4, 700), .14); add(s + .05, rip(.9, 5) * .35, .10); [add(s + .12 + i * .42, pap(g.uniform(.8, 1.25), .3), .16) for i in range(int((k - s) / .42))]; add(k - .05, swoosh(.45, 850), .16); add(k + .30, thud(.55), .26); add(k + .30, tone(.16, 95, 60, 18), .20)
    # ---- 6: the stamp comes down; five bars pop up 1-1-3-1-1
    k = at('צורה') + .02; q = at('שכמעט') - .05; add(k - .30, swoosh(.32, 620), .20); add(k, thud(.62), .50); add(k, tone(.22, 82, 48, 13), .46); add(k + .02, pap(.7, .2), .14); add(k + .17, env(noise(.18, 3200, 700), .02, .08), .12); add(k + .30, swoosh(.35, 900), .10)
    for i, w in enumerate((1, 1, 3, 1, 1)): add(q + .13 * i + .10, cube((1.5, 1.7, .95, 1.7, 1.5)[i]), .26 if w == 3 else .18); add(q + .13 * i + .10, tone(.16, (660, 740, 494, 740, 660)[i], k=16), .07)
    # ---- 7: a fourth square tries to land and is thrown away
    s, k = S['s07'], at('שלושה', 1); add(s, env(tone(max(.2, k - s), 420, 240), .05, .05), .035); add(k + .02, thud(.7), .36); add(k + .02, tone(.16, 98, 62, 16), .34); [add(k + .06 + .09 * i, cube(.8 + .1 * i), .13 - .03 * i) for i in range(4)]; [add(k + d + .10, env(np.sign(tone(.10, f)) * .5, .004, .03), .045) for d, f in ((0, 220), (.14, 175))]; add(k + .30, swoosh(.55, 1000), .24)
    # ---- 8: the board turns over and back; the frame lands in the empty corner; the arrow flips
    s, a, u, d = S['s08'], at('הריקה'), at('למעלה'), at('למטה'); add(s, swoosh(max(.4, a - s + .2), 420), .26); add(s + .04, env(noise(max(.4, a - s), 420, 80), .1, .2), .12); add(a - .30, swoosh(.2, 1700), .12); add(a - .06, fx('sfx100v2_metal_hit_01', 1.4, dur=.16), .16); add(a - .06, thud(1.4), .20); add(u - .42, swoosh(.6, 520), .24); add(u + .12, thud(1.1), .26); add(u + .12, tone(.14, 523, k=14), .09); add(d - .05, swoosh(.32, 1300), .18); add(d + .24, thud(.95), .24); add(d + .24, tone(.14, 392, k=14), .09)
    [add(a_, B.load(p), v * .16) for a_, p, v in FC.sfx(CIN, CTAP)]
    # ---- 9: a wave of cubes turns over, twice
    for w, r0 in ((at('אחת') - .10, .9), (at('אפס') - .10, 1.25)): add(w - .05, swoosh(.55, 750 * r0), .13); [add(w + .20 + .42 * (i / 34) ** .8 + g.uniform(0, .03), cube(r0 * g.uniform(.85, 1.3)), g.uniform(.05, .13)) for i in range(34)]
    # ---- 10: ripples, then six letters stand up one by one
    s, a = S['s10'], at('הודעה'); [add(s + .10 + i * .055, cube(g.uniform(.8, 1.4)), .05) for i in range(int((a - s - .1) / .055))]; [(add(a - .34 + .085 * i + .20, thud(1.0 + .09 * i), .22), add(a - .34 + .085 * i + .20, tone(.20, 523 * 1.122 ** i, k=12), .055)) for i in range(6)]
    # ---- 11: the corner breaks off, dozens of cubes fly; the question mark bounces
    a, w = at('תלשנו'), at('איך'); add(a + .06, rip(.30, 8), .30); add(a + .08, thud(.6), .42); add(a + .08, tone(.20, 90, 52, 14), .36); [add(a + .14 + .75 * g.random() ** 1.3, cube(g.uniform(.7, 1.9)), g.uniform(.05, .17)) for _ in range(46)]; add(a + .10, swoosh(.6, 800), .20); add(w - .14, swoosh(.26, 900), .14)
    for i, v in enumerate((.34, .20, .11)): add(w + .16 + i * .45, thud(1.15 + .1 * i), v); add(w + .16 + i * .45, tone(.12, 130, 90, 20), v * .7)
    # ---- 12: chocolate foil, the letter clicks into the hole
    s, k = S['s12'], at('השלמתם') + .10; [add(s + .05 + i * .11 + g.uniform(0, .05), fx('paper_01', g.uniform(1.8, 2.6), dur=.08, hp=1800), .09) for i in range(5)]; add(k - .02, swoosh(.24, 1500), .14); add(k + .24, thud(1.35), .32); add(k + .24, tone(.12, 160, 100, 22), .20); yes(k + .30, .8)
    # ---- 13: yellow cubes rain into the hole
    a = at('הטלפון', 1) - .25; [add(a + .28 + .036 * i + g.uniform(0, .02), cube(.85 + .022 * i), .08 + .10 * g.random()) for i in range(17)]; [add(a + .28 + .072 * i, tone(.07, 440 * 1.06 ** i, k=30), .035) for i in range(9)]
    # ---- 14: the message rises as one block; the hints turn yellow in a wave; the strip breaks off
    a, b, c = at('שליש') - .05, at('השאר', 1) - .10, at('ייקרע') - .12; add(a, env(noise(.35, 620, 80), .05, .1), .20); add(a + .28, thud(.7), .34); add(a + .28, tone(.18, 100, 62, 15), .30); add(b - .02, swoosh(.7, 900), .16); [add(b + .18 + .46 * i / 40 + g.uniform(0, .02), cube(1.0 + .012 * i), g.uniform(.05, .11)) for i in range(40)]; add(c, rip(.28, 9), .34); add(c + .04, thud(.6), .30); [add(c + .10 + .6 * g.random(), cube(g.uniform(.8, 1.8)), g.uniform(.04, .12)) for _ in range(24)]
    # ---- 15: the corner goes again, the phone shrugs; then the sticker
    s, n, w, a, b = S['s15'], at('לתלוש'), at('לא', 3), at('מדבקה'), at('עובדת'); add(s - .02, knock(.9), .20); add(n, rip(.42, 10), .40); add(n + .40, swoosh(.4, 850), .16); scan(s + .05, w); yes(w); add(a - .45, swoosh(.6, 700), .18); add(a - .10, pap(1.2, .3), .14); add(b + .16, pap(.8, .25), .36); add(b + .16, tone(.10, 165, 105, 26), .28); add(b + .24, env(noise(.26, 3600, 900), .02, .1), .15); yes(b + .22, .7)
    # ---- 16: the crook smooths his sticker; the phone slides in and says yes
    a, b, k = at('מדביקים'), at('מעל'), at('והטלפון', 1); add(S['s16'], swoosh(.3, 800), .10); add(a - .12, pap(.75, .25), .30); add(a + .02, tone(.10, 150, 95, 26), .22); add(a + .05, env(noise(max(.3, b - a + .35), 3400, 800) * (.6 + .4 * np.sin(np.arange(int(max(.3, b - a + .35) * SR)) / SR * 14)), .06, .15), .18); add(b + .5, swoosh(.35, 1200), .08); add(k - .35, swoosh(.45, 520), .20); add(k + .10, knock(1.0), .20); scan(k + .12, k + .55); yes(k + .55)
    # ---- 17: torn, scanned, a nod
    s, k = S['s17'], at('בסדר'); add(s - .04, swoosh(.4, 700), .14); scan(s + .02, k); yes(k - .05, 1.1); [add(k + x, knock(.95 + .1 * i), .14 - .04 * i) for i, x in enumerate((.26, .50))]
    # ---- 18: a nail under the corner, then the long peel
    s, a = S['s18'], at('קודם') - .10; [add(s + .16 + i * .16, fx('paper_01', 1.7 + .2 * i, dur=.10, hp=900), .13) for i in range(4)]; pe = env(noise(1.0, 5200, 1400), .05, .15); n_ = len(pe); pe = pe * (.35 + .65 * np.abs(np.sin(np.linspace(0, 60, n_) + 3 * np.sin(np.linspace(0, 9, n_))))); add(a, pe, .26); add(a, rip(.95, 12) * .5, .20); add(a + .85, swoosh(.4, 700), .18); add(a + .98, tone(.30, 659, k=9), .06)
    return mix[:int(DUR * SR)]
VO = {}          # EN: [(sound, time)] on the film clock, placed by en_fit()
def en_fit():
    """the English take over the pictures: every line may start up to .45 s after its Hebrew line, never before"""
    LN = json.load(open(D + '/en/lines.json')); hs = [i for i, x in enumerate(W_) if i == 0 or W_[i - 1][2][-1] in '.?!']; F = [(T(W_[a][0]), T(W_[b][0]) - .02 if b < len(W_) else T(W_[-1][1]) + .3, t) for (a, t), b in zip(LN, [q[0] for q in LN[1:]] + [len(W_)])]
    return NR.fit(NR.load(D + '/en/take.mp3'), D + '/en/take.json', F)
def voice(DUR, trial=None):
    m = np.zeros(int((DUR + 3) * SR), np.float32)
    if EN: P = en_fit()[0]; src = D + '/en/take.mp3'; P = [(np.interp(np.arange(int(len(x) * SR / NR.SR)) * NR.SR / SR, np.arange(len(x)), x), t) for x, t in P]; NR.no_overlap([(np.interp(np.arange(int(len(x) * NR.SR / SR)) * SR / NR.SR, np.arange(len(x)), x), t) for x, t in P])
    else: src = D + '/voice_fast.wav'; P = [(B.load(src), HEAD)]
    print('voice file:', src)
    for x, t in P: i = int(t * SR); x = x[:len(m) - i]; m[i:i + len(x)] += x
    return m[:int(DUR * SR)]
B.voice = voice; B.build = build
def master(DUR, out, FULL, sv=1.0):
    import subprocess; B.master(DUR, out + '.m.wav', FULL, sv); subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', out + '.m.wav', '-af', 'aresample=192000,alimiter=limit=0.80:attack=2:release=40:level=false,aresample=48000', out])

def trial(out):
    """sound of the other opening: the line, the nail, the long peel, a soft bell when the real code shows"""
    import subprocess; TR = json.load(open(LD + '/trial.json')); a = TR[4][0]; d = TR[-1][1] + .12; keep = B.voice, B.build, B.SHOTS
    def bd(DUR, FULL):
        mix = np.zeros(int((DUR + 2) * SR), np.float32)
        def add(t, x, v): i = max(0, int(t * SR)); x = x[:len(mix) - i]; mix[i:i + len(x)] += x * v
        add(0, env(noise(DUR + .3, 240) * .7, .02, .2), .045); [add(.05 + i * .20, fx('paper_01', 1.6 + .15 * i, dur=.11, hp=900), .16) for i in range(max(2, int((a - .1) / .20)))]; pe = env(noise(1.0, 5200, 1400), .05, .15); n = len(pe); pe = pe * (.35 + .65 * np.abs(np.sin(np.linspace(0, 60, n) + 3 * np.sin(np.linspace(0, 9, n))))); add(a, pe, .28); add(a, rip(.95, 12) * .5, .22); add(a + .80, swoosh(.4, 700), .20); add(a + .95, tone(.30, 659, k=9), .07); return mix[:int(DUR * SR)]
    def vo(DUR, trial=None):
        m = np.zeros(int(DUR * SR), np.float32); src = D + ('/en/take.mp3' if EN else '/trial.wav'); print('voice file, trial opening:', src)
        P = [(np.interp(np.arange(int(len(x) * SR / NR.SR)) * NR.SR / SR, np.arange(len(x)), x), t) for x, t in NR.fit(NR._ff(['-i', src, '-af', 'atempo=1.10', '-ar', str(NR.SR)]), [(a / 1.1, b / 1.1, w) for a, b, w in NR.words_of(D + '/en/take.json')], [(.04, TR[5][0] - .02, 'This code steals your money.'), (TR[5][0], TR[-1][1], 'The real one is hiding underneath.')])[0]] if EN else [(B.load(src), 0)]
        for x, t in P: i = int(t * SR); x = x[:len(m) - i]; m[i:i + len(x)] += x
        return m
    B.voice, B.build = vo, bd; master(d, out, False); B.voice, B.build = keep[0], keep[1]; return d
