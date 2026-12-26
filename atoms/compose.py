# frames of film.py -> finished clip. python3 compose.py FRAMES OUT.mp4 [full=1] [trial=1] [sheet=N] [keep=1]
import sys, os, json; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'manhole'), os.path.join(HERE, '..', 'common')]
import numpy as np, post as P, narration as NR
kw = dict(a.split('=') for a in sys.argv if '=' in a); TM = json.load(open(f'{HERE}/times.json')); FULL = 'full' in kw
EN, TRIAL = 'en' in kw, 'trial' in kw; OFF = 0; src = lambda k: k
if FULL:
    import warp, follow_card12 as FC; INS, SP = warp.INS, warp.SP; CIN = SP - .06; CTAP = CIN + FC.TAP; tk = lambda c: (c if c < SP - .02 else c + INS) + OFF; tm = lambda o: tk(warp.tight(o))
    if TRIAL:          # the sneeze first (film frames TA..TB), then the film with its own first line
        NT = 100; TA = round((warp.DUR + INS) * 30) - NT; OFF = NT / 30; src = lambda k: k + TA if k < NT else k - NT
    END = warp.DUR + INS + OFF; rms = lambda x: np.sqrt((x[np.abs(x) > .02] ** 2).mean()); voice = np.zeros(int((END + 1) * P.SR)); EW = []
    CUTS = [] if 'long' in kw else [(round(a * 30) / 30, round(b * 30) / 30) for a, b in ((tm(6.14), tm(10.30)), (SP + INS + OFF, tm(45.72)), (tm(61.6), tm(66.6)))]          # Levi 24.12: 30-40 s. tweezers, chamber and map, salt leave the short version
    SH, UN = NR.short_clock(CUTS); live = lambda a: not any(x - .05 <= a < y - .05 for x, y in CUTS)          # the voice is laid on the clock of the short film
    if EN:          # the English take vo/en.mp3 with word times vo/en-words.json, every line inside its Hebrew slot
        LN = [(0.02, 3.36, 'With the sharpest needle in the world, you can pick up a single atom.'), (3.42, 5.24, 'And write your name in atoms.'), (5.28, 8.82, 'Even the finest tweezers are tens of thousands of atoms wide.'), (8.88, 12.72, "So you sharpen a needle, until there's just one atom left at the tip."), (12.78, 16.92, 'But at room temperature, atoms shake, and run away before you catch them.'), (16.94, 21.52, 'So you cool everything with liquid helium, to minus 269 degrees Celsius.'), (21.55, 23.30, 'Now they barely move.'), (23.40, 26.94, 'But the air gets in the way too. It sticks, and buries your atoms.'), (26.99, 31.14, 'So you close it all in a steel chamber, and pump out almost all the air.'), (31.20, 32.62, 'But how do you see in there?'), (32.67, 34.36, 'One atom is too small for light.'), (34.41, 36.86, 'So you run a weak current through the needle.'), (36.91, 39.32, 'It jumps over every atom, and draws a map.'), (39.36, 42.42, 'Now you lower the needle, until an atom sticks to it.'), (42.46, 44.50, 'You drag it into place, and let go.'), (44.54, 45.64, 'Then the next one.'), (45.70, 49.04, 'In 1989, IBM did exactly that:'), (49.09, 50.10, 'three letters,'), (50.12, 51.42, '35 atoms,'), (51.44, 52.90, '22 hours.'), (52.96, 57.32, 'At that pace, building one grain of salt would take thousands of times the age of the universe.'), (57.38, 59.54, 'But your name is finally ready.'), (59.58, 60.60, 'And then...'), (60.68, 61.90, 'you sneeze.')]
        L2 = [(tk(a), tk(a) + b - a, w) for a, b, w in LN] + [(.05, 2.0, 'Twenty two hours of work.'), (2.30, 3.30, 'One sneeze.')]; L3 = [(SH(a), SH(b), w) for a, b, w in L2[:-2] if live(a)]; pt, EW, _ = NR.fit(NR.load(f'{HERE}/vo/en.mp3'), f'{HERE}/vo/en-words.json', L3, busy=[SH(CIN + OFF)]); EW = [(UN(a), UN(b), w) for a, b, w in EW]
        if TRIAL: h_, w_, _ = NR.fit(NR.load(f'{HERE}/vo/en.mp3'), f'{HERE}/vo/en-words.json', L2[-2:]); pt += h_; EW = w_ + EW
        CTAP = CIN + 1.554; FC.english(); PT = pt + [(P.load(os.path.join(HERE, '..', 'qr/en/follow12.wav')), SH(CIN + OFF))]; ref = rms(np.concatenate([x for x, _ in pt]))
    else: f_ = P.load(f'{HERE}/full-tight.mp3'); ref = rms(f_); PT = [(f_[:int((SP - .02) * P.SR)], OFF), (P.load(FC.VOICE), CIN + OFF), (f_[int((SP - .02) * P.SR):], SP - .02 + INS + OFF)] + ([(P.load(f'{HERE}/vo/trial.wav'), .05)] if TRIAL else [])
    NR.no_overlap(PT)
    for x, t in PT: x = x * ref / rms(x); n = min(480, len(x) // 4); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); i = int(t * P.SR); voice[i:i + len(x)] += x[:len(voice) - i]
else: END = float(kw.get('end', TM['etch'][1])); tm = lambda t: t; voice = P.load(f'{HERE}/full-take1.mp3')
NF = round(END * 30); DUR = NF / 30; voice = voice[:int((END + .02) * P.SR)]
SR = P.SR; t_ = P.tt; ev = []; add = lambda t, x, g: ev.append((tm(t), x, g)); r = np.random.default_rng(7)
def drone(d, f=46):
    """the empty hum of a vacuum chamber: low beating tones and a breath of air far away"""
    t = t_(d); return P.norm(np.sin(2 * np.pi * f * t) + .7 * np.sin(2 * np.pi * (f + .7) * t) + .35 * np.sin(2 * np.pi * f * 1.5 * t + np.sin(.6 * t)) + .5 * P.lp(P.noise(d), 160) * (.4 + P.smooth(d, .5)) * 4 + .06 * P.bp(P.noise(d), 900, 2600) * P.smooth(d, .8))
def glass(f, d=1.2, a=5): t = t_(d); return P.norm(sum(np.sin(2 * np.pi * f * k * t + i) * np.exp(-t * a * (1 + .5 * i)) / (1 + i) for i, k in enumerate((1, 2.76, 5.40, 8.93)))) * np.clip(t / .002, 0, 1)
def bead(seed, f=900):
    """one hard little ball knocking on others"""
    q = np.random.default_rng(seed); t = t_(.16); fr = f * q.uniform(.8, 1.35); return P.norm(np.sin(2 * np.pi * fr * t) * np.exp(-t * 60) + .6 * np.sin(2 * np.pi * fr * 2.4 * t) * np.exp(-t * 90) + .5 * P.bp(P.noise(.16), 1500, 7000) * np.exp(-t * 300))
def rumble(d, lo=30, hi=140): return P.norm(P.bp(P.noise(d), lo, hi) * (.5 + P.smooth(d, 14)))
def steel(d=1.4, f=1650): t = t_(d); return P.norm(sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (3.4 + 2.2 * i)) / (1 + .6 * i) for i, k in enumerate((1, 1.52, 2.71, 4.13, 5.8)))) * np.clip(t / .001, 0, 1)
ev.append((0, drone(DUR), .10))
if FULL: ev += [(t, P.norm(P.load(p)), g * .24) for t, p, g in FC.sfx(CIN + OFF, CTAP + OFF)] + [(CIN + OFF + .1, glass(990, 2.0, 1.8), .03)]
b = TM['lift'][0]; add(b, P.swish(.62, 120, 900), .26); add(b + .42, P.thud(.7, 44), .30); add(b + .6, rumble(1.8) * P.env(1.8, .3, .4), .10)                      # a mountain of atoms falls into frame, brakes, creeps down
add(b + 2.33, bead(1, 1100), .34); add(b + 2.36, glass(1240, .9, 6), .16); add(b + 2.36, P.pulse(74, .5), .26); add(b + 2.72, P.hum(1.1, 150, 420) * P.env(1.1, .2, .5), .055); add(b + 2.75, P.swish(.9, 260, 1500), .07)          # contact: it jumps to the tip and rises
b = TM['name'][0]; add(b - .06, P.swish(.4, 200, 1100), .09); add(b + .1, rumble(1.0) * P.env(1.0, .2, .3), .08); add(b + 1.20, bead(2, 950), .36); add(b + 1.22, P.pulse(58, .9), .46)
[add(b + 1.22 + .05 * i, glass(f, 1.6, 2.6), .085) for i, f in enumerate((523, 659, 784, 1047))]; add(b + 1.26, P.swish(1.0, 500, 3200), .07)                                             # the last atom drops in, the word lights, a ring runs over the crystal
b = TM['real'][0]; room = P.lp(P.noise(2.13), 420) * P.env(2.13, .06, .06); add(b, P.norm(room), .035); add(b + .02, steel(.5, 2300), .035); add(b + 1.18, bead(5, 2600), .16); add(b + 1.19, steel(1.0, 2050), .085); add(b + 1.3, P.swish(.85, 160, 1200) * np.linspace(.3, 1, int(.85 * SR)), .18)      # real steel tips touch, then we fall in
b = TM['tweez'][0]; add(b - .02, P.thud(1.1, 34), .52); add(b, rumble(2.0, 26, 120) * P.env(2.0, .1, .4), .36); add(b + .1, P.grind(1.7, 60, 420, 30) * P.env(1.7, .2, .5), .14); add(b + 1.62, P.thud(.6, 40), .22)          # two cliffs of steel close in
b = TM['etch'][0]; add(b - .05, P.swish(.5, 120, 700), .12); add(b + .05, rumble(3.0, 40, 200) * P.env(3.0, .3, 1.2), .13)
for i in range(120): t = .15 + 3.0 * r.beta(1.6, 1.5); add(b + t, bead(20 + i, r.uniform(650, 1700)), r.uniform(.015, .075))                                                       # hundreds of atoms rattle away
add(b + 2.9, P.hum(.55, 180, 520), .05); add(b + 3.36, P.pulse(62, .9), .40); add(b + 3.38, glass(1320, 1.5, 3.2), .12); add(b + 3.40, glass(1980, 1.2, 4), .05)                                    # one atom is left
if FULL: import sounds; sounds.rest(add, TM, dict(P=P, r=r, glass=glass, bead=bead, rumble=rumble, steel=steel, SR=SR, t_=t_))
CUTS = CUTS if FULL else []
VAR = '_full' * FULL + '_trial' * TRIAL + '_en' * EN; wav = f'/tmp/at_mix{VAR}.wav'; os.path.exists(wav) and 'keep' in kw or P.master(voice, ev, DUR, wav, '/tmp/post_at' + VAR, cuts=CUTS, voice_ready=FULL and EN); NR.gate('/tmp/post_at' + VAR + '/v.wav') or sys.exit('narration fault')
def spoken(W):
    """numbers and names are written the short way: 269, 1989, 35, 22, IBM"""
    M_ = {('מאתיים', 'שישים', 'ותשע'): '269', ('שלושים', 'וחמישה'): '35', ('עשרים', 'ושתיים'): '22', ('איי', 'בי', 'אם:'): 'IBM:'}; o = []; i = 0
    while i < len(W):
        for k, v in M_.items():
            if tuple(w[2] for w in W[i:i + len(k)]) == k: o.append((W[i][0], W[i + len(k) - 1][1], v)); i += len(k); break
        else: o.append(W[i]); i += 1
    return o
WD = spoken([(tk(a), tk(a) + b - a, w) for w, a, b in json.load(open(f'{HERE}/words-tight.json'))] if FULL else [(a, b, w) for w, a, b in json.load(open(f'{HERE}/words.json')) if a < END]); KEY = {'אטום', 'אחד', 'באטומים', 'השם', 'שלך', 'הפינצטה', 'עשרות', 'אלפי', 'מחדדים', 'נשאר', 'רועדים', 'ובורחים', 'הליום', 'בהליום', 'נוזלי', '269', 'האוויר', 'נדבק', 'וקובר', 'פלדה', 'ושואבים', 'אור', 'זרם', 'קופץ', 'מפה', 'גוררים', 'ומשחררים', 'ב-1989', 'IBM', '35', '22', 'מלח', 'אלפים', 'היקום', 'מוכן', 'מתעטש'}; CAP = P.pages(WD, tm(1.84)); T1, T2 = P.text(['המחט', 'הכי', 'חדה'], 128, 14), P.text(['בעולם'], 170, 16, {'בעולם'}); CY = 1450
if EN: FC.english(); KEY = set('atom atoms needle name tweezers thousands sharpen one shake away helium 269 barely air sticks buries steel light current map ibm 35 22 hours salt universe ready sneeze'.split()); CAP = P.pages(EW, 0 if TRIAL else tm(1.84), cmax=15); T1, T2 = P.text(['The', 'sharpest'], 128, 14, ltr=True), P.text(['needle'], 170, 16, {'needle'}, ltr=True)
TW = [(a + .05, b + .05, w) for w, a, b in json.load(open(f'{HERE}/vo/trial.json'))] if TRIAL and not EN else []
if TRIAL and not EN: CAP = P.pages(TW, 0) + CAP
def overlay(fr, t):
    if FULL and FC.visible(t, CIN + OFF, CTAP + OFF): FC.draw(fr, t, CIN + OFF, CTAP + OFF); return
    if OFF <= t < tm(1.84):
        o = 1 - P.ease((t - tm(1.84) + .16) / .16)
        for l, y, t0 in ((T1, 1300, OFF - .1), (T2, 1440, tm(.95) - .1)):
            if t >= t0: k = P.ease((t - t0) / .15); P.paste(fr, l, 540, y, .84 + .16 * k, min(1, k * 1.3) * o)
        return
    for a, b, w in CAP:
        if a <= t < b: k = P.ease((t - a) / .09); P.paste(fr, P.text(w, 104 if EN else 116, 13, KEY, ltr=EN), 540, CY, .90 + .10 * k, min(1, .4 + .6 * k)); break
if CUTS: NF, src, CAP, un = P.shorten(CUTS, NF, src, CAP); d_ = sum(b - a for a, b in CUTS if b <= CIN + OFF); CIN -= d_; CTAP -= d_
if __name__ == '__main__': [print('%.2f-%.2f %s' % (a, b, ' '.join(w))) for a, b, w in CAP]; P.encode(sys.argv[1], NF, overlay, wav, sys.argv[2], int(kw.get('sheet', 0)), crf=int(kw.get('crf', 16)), src=src)
