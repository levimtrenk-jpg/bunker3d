# frames of film.py -> finished clip. python3 compose.py FRAMES OUT.mp4 [full=1] [trial=1] [en=1] [sheet=N] [keep=1]
# full: the follow card sits in a gap of INS seconds after the squares and triangles; trial: other opening line over the falling square, the usual first question is left out
import sys, os, json; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE) + '/common']
import numpy as np, post as P, film, narration as NR, follow_card12 as FC
HERE = os.path.dirname(os.path.abspath(__file__)); kw = dict(a.split('=') for a in sys.argv if '=' in a)
FULL = 'full' in kw; A1, B0, B1 = 11.26, 17.541, 28.26; NA = sum(n in ('hook', 'hero', 'lift', 'jam', 'sit') for _, n, _ in film.frames()); FR = film.frames(FULL); NF = len(FR); OFFB = NA / 30; EN, TRIAL = 'en' in kw, 'trial' in kw; INS = film.INS if FULL else 0
CIN = 17.50; CTAP = CIN + FC.TAP; TA, TB, T0 = 11.50, 14.10, 1.50          # trial: film seconds TA..TB of the falling square come first, then the film from T0 on
OFF = TB - TA - T0 if TRIAL else 0; NF += round(OFF * 30); f = lambda t: (t if t < B0 else t + INS) + OFF if FULL else t if t < A1 + .01 else OFFB + t - B0; DUR = NF / 30
def src(k): return k if not TRIAL else k + round(TA * 30) if k < round((TB - TA) * 30) else k - round(OFF * 30)          # output frame -> film frame
full = P.load(f'{HERE}/full-take1.mp3'); cut = lambda a, b: full[int(a * P.SR):int(b * P.SR)]; rms = lambda x: np.sqrt((x[np.abs(x) > .02] ** 2).mean())
def lay(parts):
    """[(sound, at)] -> one voice track, every piece at the same speech level"""
    NR.no_overlap(parts); v = np.zeros(int((DUR + 1) * P.SR)); ref = rms(parts[0][0])
    for x, t in parts: x = x * ref / rms(x); n = min(480, len(x) // 4); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); i = max(0, int(t * P.SR)); v[i:i + len(x)] += x[:len(v) - i]
    return v[:int(DUR * P.SR)]
CUTS = [] if not FULL or 'long' in kw else [(round(f(a) * 30) / 30, round(f(b) * 30) / 30) for a, b in ((11.27, 11.40), (33.20, 39.60))]          # Levi 24.12: 30-40 s. the coins leave the short version
SH, UN = NR.short_clock(CUTS); EW = []          # the voice is laid on the clock of the short film, the cuts never touch it
if FULL and EN:          # the English take: vo/en.mp3 with its word times vo/en-words.json [[from, to, word]]; each line sits in its Hebrew slot, so the picture is untouched
    LN = [(0.02, 1.52, 'Why is everything round?'), (1.60, 4.92, 'Why is a manhole cover a circle? A few reasons.'), (4.98, 7.55, "One: it can't fall through the hole."), (7.64, 11.40, 'Two: it fits perfectly, no matter how you put it down.'), (11.46, 14.24, 'A square one can fall through the hole, just like that.'), (14.28, 15.50, 'So can a triangle.'), (15.52, 17.50, 'And you have to line them up exactly.'), (17.66, 22.02, "And there's another reason: push on a square, and the stress piles up in the corners."), (22.08, 22.68, 'Here,'), (22.68, 23.32, 'here,'), (23.32, 23.90, 'here,'), (23.90, 24.86, 'and here.'), (24.92, 28.24, 'In a circle, the stress spreads evenly around the whole rim.'), (28.28, 33.18, "That's why pressure tanks and pipes are round, with no corners for things to get stuck in."), (33.24, 36.98, 'Coins are round: no corners to wear down or snag in your pocket,'), (37.02, 39.62, 'and they roll through machines without jamming.'), (39.68, 40.86, 'And wheels are round,'), (40.88, 42.84, 'because only a circle rolls smoothly.'), (42.90, 45.10, "That's why you see circles everywhere.")]
    HOOK = 'What happens if a manhole cover is square?'; x_, W_ = NR.load(f'{HERE}/vo/en.mp3'), json.load(open(f'{HERE}/vo/en-words.json')); L2 = [(f(a), f(b) if b < B0 else b + INS + OFF, w) for a, b, w in LN] + [(.05, TB - TA - .05, HOOK)]
    L3 = sorted((SH(a), SH(b), w) for i, (a, b, w) in enumerate(L2) if (i == len(LN)) == TRIAL and i in (0, len(LN)) or 0 < i < len(LN) and not any(x - .05 <= a < y - .05 for x, y in CUTS)); fv = P.load(os.path.dirname(HERE) + '/qr/en/follow12.wav'); CTAP = CIN + 1.554; FC.english()
    pt, EW, _ = NR.fit(x_, W_, L3[1:] if TRIAL else L3, busy=[SH(CIN + OFF)]); EW = [(UN(a), UN(b), w) for a, b, w in EW]
    if TRIAL: h_, w_, _ = NR.fit(x_, W_, L3[:1]); pt += h_; EW = w_ + EW
    voice = lay(pt + [(fv, SH(CIN + OFF))])
elif FULL:          # Hebrew: pieces of the one take, every joint in the middle of a real pause
    V0 = NR.cut_points(full, T0)[0] if TRIAL else 0; q0, q1, q2, q3 = NR.cut_points(full, 11.20, B0, 33.12, 39.46); voice = lay([(cut(V0, q0), V0 + OFF), (cut(q0 + .13 * bool(CUTS), q1), SH(f(q0))), (P.load(FC.VOICE), SH(CIN + OFF)), (cut(q1, q2 if CUTS else 99), SH(f(B0 + .02)) - B0 - .02 + q1)] + ([(cut(q3, 99), SH(f(39.60)) - 39.60 + q3)] if CUTS else []) + ([(P.load(f'{HERE}/vo/trial.wav'), .05)] if TRIAL else []))
else: voice = np.concatenate([cut(0, A1), np.zeros(max(0, int(OFFB * P.SR) - int(A1 * P.SR))), cut(B0, B1)])
ev = []; add = lambda t, x, g: None if TRIAL and t < T0 and len(x) < 3 * P.SR else ev.append((f(t), x, g)); ev += [(0, P.street(DUR), .055), (0, P.birds(DUR, 16), .008)]
if TRIAL: ev += [(0, P.chain(1.2, 24, 9), .08), (13.52 - TA, P.chain(.12, 60, 5), .20), (13.56 - TA, P.swish(.45, 160, 900), .14), (13.60 - TA, P.grind(.16, 300, 2200, 80), .16), (14.02 - TA, P.thud(1.0, 44), .34)]
if FULL: ev += [(CIN + OFF + .2, P.chain(1.7, 20, 13), .05)] + [(t, P.norm(P.load(p)), g * .24) for t, p, g in FC.sfx(CIN + OFF, CTAP + OFF)]
g = P.grind(.95); add(0, g * np.linspace(.55, 1, len(g)) * P.env(.95, .04, .08), .30)                                # the lid rolls in
add(1.24, P.iron(1.3, 300, 26, 8, 1.0, 1), .62); add(1.24, P.rattle([.10, .19, .27, .335, .39, .435, .47, .50, .525], [.5, .42, .36, .3, .25, .2, .16, .12, .08]), .42)
add(1.35, P.carby(2.6), .16); add(1.9, P.swish(.5, 1500, 5200), .035)                                               # a car behind, the leaf skids
add(3.40, P.chain(.45, 60, 2), .16); add(3.47, P.iron(.7, 380, 18, 16, .8, 7), .24); add(3.50, P.grind(.55, 250, 2400, 90) * P.env(.55, .05, .3), .16); add(3.9, P.chain(1.0, 30, 3), .09)       # chain goes tight, the lid scrapes out
add(4.9, P.chain(.9, 22, 4), .07); add(5.80, P.chain(.12, 60, 5), .20); add(5.84, P.swish(.24, 200, 900), .10)
add(6.08, P.iron(1.2, 340, 26, 9, 1.05, 3), .70); add(6.10, P.rattle([.07, .20, .33], [.5, .3, .16], 470, 9), .34); add(6.12, P.creak(.45, 260), .10)          # it jams on both sides
add(6.60, P.grind(.5, 300, 2200, 80) * P.env(.5, .2, .1), .14); add(7.16, P.iron(1.3, 290, 26, 8, .95, 4), .62); add(7.16, P.rattle([.11, .20, .275, .335, .385, .425, .46], [.45, .36, .28, .22, .16, .12, .08], 430, 20), .36)
add(7.55, P.chain(1.3, 26, 6), .07); add(8.98, P.iron(1.1, 320, 24, 10, .95, 5), .55); add(8.98, P.rattle([.09, .165, .225, .275, .315], [.35, .26, .2, .14, .09], 440, 30), .30)
add(9.40, P.chain(.3, 50, 7), .12); add(9.5, P.chain(1.1, 26, 8), .07); add(9.6, P.swish(.9, 180, 700), .05); add(10.72, P.iron(1.1, 312, 24, 10, .95, 6), .55); add(10.72, P.rattle([.09, .165, .225, .275], [.35, .26, .18, .1], 440, 40), .28)
add(17.70, P.ram(1.25), .085); add(18.95, P.thud(.9, 50), .50); add(18.96, P.iron(.8, 260, 16, 18, .6, 12), .30); add(19.05, P.creak(1.2, 190), .10)                      # the ram meets the square lid
add(20.2, P.hum(2.4, 70, 150), .075)
for i, t in enumerate((22.12, 22.72, 23.36, 24.02)): add(t - .02, P.pulse(88 + 6 * i), .34); add(t, P.creak(.35, 300 + 30 * i, i), .07)                              # each corner takes its load on its own word
add(24.62, P.ram(.55), .07); add(25.18, P.thud(.9, 50), .46); add(25.19, P.iron(.8, 280, 16, 18, .6, 14), .26); add(25.9, P.hum(1.45, 120, 330), .085); add(27.15, P.pulse(110, .9), .20)
if FULL:          # the shots that are not in the sample
    add(11.3, P.chain(1.6, 24, 9), .07); add(12.2, P.creak(.7, 230, 5), .05); add(13.52, P.chain(.12, 60, 5), .20); add(13.56, P.swish(.45, 160, 900), .14); add(13.60, P.grind(.16, 300, 2200, 80), .16); add(14.02, P.thud(1.0, 44), .34)          # the square slips through and lands far below
    add(14.12, P.chain(.8, 24, 10), .07); add(15.05, P.chain(.12, 60, 5), .18); add(15.08, P.swish(.4, 180, 1000), .13)
    add(15.52, P.chain(1.1, 26, 11), .07); add(15.92, P.iron(1.0, 270, 20, 13, .8, 15), .44); add(15.93, P.rattle([.07, .14, .20], [.4, .28, .16], 400, 41), .22); add(16.12, P.grind(.42, 260, 2100, 80) * P.env(.42, .08, .1), .12); add(16.80, P.iron(1.2, 255, 22, 9, .85, 16), .58); add(16.81, P.thud(.8, 55), .34)          # corners on the frame, a turn, and in
    add(28.28, P.norm(P.hp(P.noise(1.35), 3200)) * P.env(1.35, .15, .3), .030); add(28.45, P.creak(.5, 420, 8), .05); add(28.9, P.iron(.7, 520, 14, 12, .5, 17), .06)          # gas under pressure
    w_ = P.norm(P.bp(P.noise(3.7), 260, 1500) * (.35 + P.smooth(3.7, 7))) * P.env(3.7, .15, .25); add(29.58, w_, .10); [add(29.6 + t, P.norm(np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f0 * 1.7, int(.07 * P.SR))) / P.SR) * P.env(.07, .006, .05)), g_) for t, f0, g_ in ((.35, 620, .08), (.8, 840, .05), (1.3, 560, .08), (1.9, 960, .05), (2.35, 700, .07), (2.9, 610, .06))]; add(31.35, P.swish(.7, 160, 700), .04); add(31.80, P.hum(1.4, 46, 55) * P.env(1.4, .5, .5), .07); add(29.6, P.hum(3.6, 70, 82) * P.env(3.6, .3, .4), .03)          # water running through a pipe
    n_ = int(1.05 * P.SR); rl = P.norm(P.bp(P.noise(1.05), 1800, 6500) * (.4 + .6 * abs(np.sin(np.linspace(0, 40, n_))))) * np.linspace(.4, 1, n_); add(33.20, rl, .09); T_ = np.cumsum(.105 * .84 ** np.arange(17)); add(34.56, P.iron(.35, 2600, 10, 26, 1.0, 21), .20); [add(34.56 + a, P.iron(.16, 2750 + 25 * i, 7, 40, 1.0, 22 + i), .17 * .90 ** i) for i, a in enumerate(T_)]          # a coin rolls, topples and rings down
    [(add(35.62 + a - .02, P.swish(.10, 900, 3800), .05), add(35.62 + a + .05, P.iron(.22, 2500 + 180 * i, 8, 34, .9, 50 + i), .11 + .03 * i)) for i, a in enumerate((.17, .45, .73, 1.03))]          # into the pocket, each one on the last
    add(37.0, rl[:int(.9 * P.SR)], .08); add(38.32, P.iron(.4, 2300, 10, 22, 1.0, 60), .22); add(38.42, P.rattle([.0, .10, .19, .30, .38], [.5, .4, .4, .3, .3], 1500, 61), .24); add(38.95, P.thud(.4, 95), .18); add(39.02, P.iron(.5, 900, 14, 16, .7, 62), .16)          # through the machine
    add(40.86, P.grind(1.9, 200, 1500, 70) * P.env(1.9, .1, .3), .13); [(add(40.86 + q, P.iron(1.0, 262 - 14 * i, 20, 11, .85, 80 + i), .52), add(40.86 + q, P.thud(.8, 52), .36)) for i, q in enumerate((.62, 1.34))]; add(42.24, P.rattle([.12, .24, .34, .42], [.4, .25, .15, .08], 400, 83), .22)          # the square thumps, the round one rolls
    add(39.55, P.carby(1.6), .24); add(39.6, P.norm(P.bp(P.noise(1.5), 120, 900) * (.6 + .3 * P.smooth(1.5, 5))) * P.env(1.5, .2, .4), .07)          # tyre on asphalt
    add(42.80, P.iron(.8, 2500, 12, 10, 1.0, 70), .16); add(43.44, P.swish(.3, 200, 1400), .08); add(43.46, P.norm(P.bp(P.noise(.7), 120, 900)) * P.env(.7, .05, .1), .09); add(44.10, P.swish(.3, 200, 1200), .07); add(44.50, P.iron(1.2, 290, 26, 8, .95, 71), .60); add(44.50, P.rattle([.10, .19, .27, .33], [.4, .3, .2, .1], 430, 72), .30)          # coin, wheel, cover
VAR = '_full' * FULL + '_trial' * TRIAL + '_en' * EN; wav = f'/tmp/mh_mix{VAR}.wav'; os.path.exists(wav) and 'keep' in kw or P.master(voice, ev, DUR, wav, '/tmp/post_mh' + VAR, cuts=CUTS, voice_ready=FULL); NR.gate('/tmp/post_mh' + VAR + '/v.wav') or sys.exit('narration fault')
WD = [(f(a), f(b), w) for w, a, b in json.load(open(f'{HERE}/words.json')) if FULL and a >= (T0 if TRIAL else 0) or not FULL and (a < A1 or B0 <= a < B1)]; KEY = {'עגול', 'סיבות', 'ליפול', 'החור', 'מתיישב', 'מושלם', 'כשלוחצים', 'מרובע', 'מתרכז', 'בפינות', 'כאן', 'וכאן', 'בעיגול', 'שווה', 'ההיקף', 'ככה', 'משולש', 'ליישר', 'בדיוק', 'לחץ', 'וצינורות', 'פינות', 'להיתקע', 'מטבעות', 'בכיס', 'מתגלגלים', 'וגלגלים', 'עיגול', 'חלק', 'עיגולים', 'מקום'}
CAP = P.pages(WD, 1.5, solo=('כאן', 'וכאן', 'בעיגול')); T1, T2 = P.text(['למה', 'הכול'], 150, 15), P.text(['עגול?'], 190, 17, KEY); CY = 1440
if EN: FC.english(); WD = EW; KEY = set('round circle fall hole perfectly square triangle exactly stress corners here evenly pressure stuck coins pocket jamming wheels smoothly circles everywhere'.split()); CAP = [q for q in P.pages(WD, 0 if TRIAL else f(1.55), cmax=15, solo=())]; T1, T2 = P.text(['Why', 'is', 'everything'], 118, 14, ltr=True), P.text(['round?'], 190, 17, {'round'}, ltr=True)
elif TRIAL: WD = [(a + .05, b + .05, w) for w, a, b in json.load(open(f'{HERE}/vo/trial.json'))] + WD; CAP = P.pages(WD, 0, solo=('כאן', 'וכאן', 'בעיגול'))
def overlay(fr, t):
    if FULL and FC.visible(t, CIN + OFF, CTAP + OFF): FC.draw(fr, t, CIN + OFF, CTAP + OFF); return
    if t < 1.5 and not TRIAL:
        o = 1 - P.ease((t - 1.36) / .14)
        for l, y, t0 in ((T1, 300, -.1), (T2, 470, .60)):
            if t >= t0: k = P.ease((t - t0) / .15); P.paste(fr, l, 540, y, .84 + .16 * k, min(1, k * 1.3) * o)
        return
    for a, b, w in CAP:
        if a <= t < b: k = P.ease((t - a) / .09); P.paste(fr, P.text(w, 104 if EN else 116, 13, KEY, ltr=EN), 540, CY, .90 + .10 * k, min(1, .4 + .6 * k)); break
if CUTS: NF, src, CAP, un = P.shorten(CUTS, NF, src, CAP); d_ = sum(b - a for a, b in CUTS if b <= CIN + OFF); CIN -= d_; CTAP -= d_
if __name__ == '__main__': [print('%.2f-%.2f %s' % (a, b, ' '.join(w))) for a, b, w in CAP]; P.encode(sys.argv[1], NF, overlay, wav, sys.argv[2], int(kw.get('sheet', 0)), crf=int(kw.get('crf', 16)), src=src)
