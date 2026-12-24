# manhole sample: frames of film.py -> finished clip. python3 compose.py FRAMES OUT.mp4 [sheet=N]
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, post as P, film
HERE = os.path.dirname(os.path.abspath(__file__)); kw = dict(a.split('=') for a in sys.argv if '=' in a)
A1, B0, B1 = 11.26, 17.541, 28.26; NA = sum(n in ('hook', 'hero', 'lift', 'jam', 'sit') for _, n, _ in film.frames()); FR = film.frames(); NF = len(FR); OFFB = NA / 30; f = lambda t: t if t < A1 + .01 else OFFB + t - B0; DUR = NF / 30
full = P.load(f'{HERE}/full-take1.mp3'); cut = lambda a, b: full[int(a * P.SR):int(b * P.SR)]; voice = np.concatenate([cut(0, A1), np.zeros(max(0, int(OFFB * P.SR) - int(A1 * P.SR))), cut(B0, B1)])
ev = []; add = lambda t, x, g: ev.append((f(t), x, g))
add(0, P.street(DUR), .055); add(0, P.birds(DUR, 16), .008)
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
for i, t in enumerate((22.71, 23.35, 23.87, 24.58)): add(t - .02, P.pulse(88 + 6 * i), .34); add(t, P.creak(.35, 300 + 30 * i, i), .07)                              # each corner takes its load on its own word
add(24.62, P.ram(.55), .07); add(25.18, P.thud(.9, 50), .46); add(25.19, P.iron(.8, 280, 16, 18, .6, 14), .26); add(25.9, P.hum(1.45, 120, 330), .085); add(27.15, P.pulse(110, .9), .20)
wav = '/tmp/mh_mix.wav'; os.path.exists(wav) and 'keep' in kw or P.master(voice, ev, DUR, wav, '/tmp/post_mh')
WD = [(f(a), f(b), w) for w, a, b in json.load(open(f'{HERE}/words.json')) if a < A1 or B0 <= a < B1]; KEY = {'עגול', 'סיבות', 'ליפול', 'החור', 'מתיישב', 'מושלם', 'כשלוחצים', 'מרובע', 'מתרכז', 'בפינות', 'כאן', 'וכאן', 'בעיגול', 'שווה', 'ההיקף'}
CAP = P.pages(WD, 1.5, solo=('כאן', 'וכאן', 'בעיגול')); T1, T2 = P.text(['למה', 'הכול'], 150, 15), P.text(['עגול?'], 190, 17, KEY); CY = 1440
def overlay(fr, t):
    if t < 1.5:
        o = 1 - P.ease((t - 1.36) / .14)
        for l, y, t0 in ((T1, 300, -.1), (T2, 470, .60)):
            if t >= t0: k = P.ease((t - t0) / .15); P.paste(fr, l, 540, y, .84 + .16 * k, min(1, k * 1.3) * o)
        return
    for a, b, w in CAP:
        if a <= t < b: k = P.ease((t - a) / .09); P.paste(fr, P.text(w, 116, 13, KEY), 540, CY, .90 + .10 * k, min(1, .4 + .6 * k)); break
if __name__ == '__main__': [print('%.2f-%.2f %s' % (a, b, ' '.join(w))) for a, b, w in CAP]; P.encode(sys.argv[1], NF, overlay, wav, sys.argv[2], int(kw.get('sheet', 0)))
