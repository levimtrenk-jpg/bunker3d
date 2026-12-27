# sounds of scenes 6-19 (27.12). every sound sits on a visible event; low room tone under all of it; one near-silence before "רגע. זה מקרר"
import numpy as np
def build(add, S, rel, G, g):
    fx, tone, noise, swoosh, env, nz, drip, wind, SR = G['fx'], G['tone'], G['noise'], G['swoosh'], G['env'], G['nz'], G['drip'], G['wind'], G['SR']
    cloth = lambda d=.35, hi=2600: nz(d, 420, hi, .06, .2); crunch = lambda r=1.0, d=.25: fx('sfx100v2_stones_02', r, dur=d, hp=300)
    tick = lambda r=1.0: fx('sfx100v2_glass_03', r, dur=.06, hp=2500); clank = lambda r=1.0, d=.4: fx('sfx100v2_metal_hit_01', r, dur=d)
    fizz = lambda d: nz(d, 3800, 9500, .1, .2); bub = lambda d: sum(np.roll(env(tone(.06, 260 + 260 * g.random(), 520 + 300 * g.random(), k=40), .003, .03), 0) * 0 for _ in range(1)) if False else None
    def bubbles(t0, d, v=.08, rate=14):
        for i in range(int(d * rate)): add(t0 + d * g.random(), env(tone(.05, 300 + 400 * g.random(), 700 + 500 * g.random(), k=45), .002, .03), v * (.5 + .5 * g.random()))
    def frost(t0, d, v=.06):
        for i in range(int(d * 30)): u = (i / (d * 30)); add(t0 + d * u + .02 * g.random(), tick(1.2 + .9 * g.random()), v * (.4 + .6 * g.random()))
        add(t0, fizz(d) * .5, v * .6)
    # 6: the pool: water drips off the boy, a gust, he shivers and grabs the towel
    s, e = S['s06'], S['s07']; add(s - .06, swoosh(.4, 700), .18); add(s, fx('splash_02', 1.0, dur=.6), .16); [add(s + .25 + .17 * i, drip(.7 + .3 * g.random()), .07) for i in range(8)]
    k = s + rel('s06', 'קר'); add(k - .2, wind(1.4, 7, 200, 900), .22); add(k + .3, cloth(.25, 1800), .10); add(e - .7, cloth(.55, 3200), .14); add(s, nz(e - s, 120, 600, .2, .3), .03)
    # 7: the small jar goes down into the big one, sand pours into the gap, water darkens it
    s, e = S['s07'], S['s08']; a, b, c = s + rel('s07', 'לתוך'), s + rel('s07', 'וביניהם'), s + rel('s07', 'רטוב')
    add(s, wind(e - s, 9), .07); add(a - .25, swoosh(.3, 500), .10); add(a + .05, fx('pot_01', .9, dur=.5), .30); add(a + .05, tone(.2, 110, 70, 14), .22)
    add(b, env(nz(1.1, 900, 5500, .1, .3) * (.7 + .3 * np.sin(np.arange(int(1.1 * SR)) / SR * 23)), .1, .3), .16); [add(b + 1.1 * g.random(), crunch(1.6 + .5 * g.random(), .06), .05) for _ in range(14)]
    add(c - .1, fx('sfx100v2_loop_water_01', 1.0, dur=1.0), .12); [add(c + .1 + .1 * i, drip(.6 + .2 * g.random()), .05) for i in range(5)]
    # 8: two days rush past; outside the eggplant rots with a fly, inside it stays shiny (a small bright click for the win)
    s, e = S['s08'], S['s09']; [add(s + .05 + .7 * i, swoosh(.6, 560 + 200 * i), .18) for i in range(2)]
    for i in range(7): add(s + .3 + i * .2 + .05 * g.random(), fx('paper_01', .7 + .3 * g.random(), dur=.12, hp=500), .03)
    add(s + 1.4, env(np.sign(tone(1.2, 180, 205)) * .3, .08, .1), .04); w = s + rel('s08', 'משבועיים'); add(w + .1, fx('sfx100v2_glass_01', 1.6, dur=.25), .10); add(w + .1, tone(.3, 880, k=10), .03)
    FC, B, CIN, CTAP = G['FC'], G['B'], G['CIN'], G['CTAP']; [add(a_, B.load(p), v * .16) for a_, p, v in FC.sfx(CIN, CTAP)]
    # 9: milk glugs out of the jar in lumps; he pulls his face away
    s, e = S['s09'], S['s10']; add(s - .05, swoosh(.4, 650), .16); add(s, wind(e - s, 11), .07); k = s + rel('s09', 'יתקלקל')
    for i in range(6): add(s + .25 + .26 * i, fx('plop_01', .55 + .1 * g.random(), dur=.25), .14)
    add(k + .05, fx('splash_01', .7, dur=.4), .12); add(k + .4, cloth(.45), .12); add(k + .45, env(tone(.25, 180, 120, h=((2, .3),)), .02, .1), .04)
    # 10: from desert to snow; the bowl is set down, the liquid boils with no fire
    s, e = S['s10'], S['s11']; add(s - .08, swoosh(.6, 900), .24); add(s, nz(e - s, 150, 900, .2, .3) * .8, .05); add(s + .35, crunch(.9, .35), .26)
    k = s + rel('s10', 'שרותח'); bubbles(k - .1, e - k + .2, .07, 22); add(k, fizz(e - k) * .6, .05)
    # 11: frost races over the bowl, the table and a leaf
    s, e = S['s11'], S['s12']; bubbles(s, 1.0, .05, 18); frost(s + rel('s11', 'סביבו') - .1, e - s - rel('s11', 'סביבו'), .07); add(s + rel('s11', 'חוטף'), env(tone(.6, 520, 260), .05, .3), .03)
    # 12: the bowl empties, the vapour is sucked away, he grabs at it
    s, e = S['s12'], S['s13']; k = s + rel('s12', 'ובורח'); add(s + rel('s12', 'רגע'), env(noise(1.2, 6000, 1200) * np.linspace(.3, 1, int(1.2 * SR)), .1, .3), .10); add(k - .2, swoosh(.7, 1100), .22); add(k + .1, cloth(.3, 3000), .12); add(k + .3, cloth(.3, 3000), .10)
    # 13: a copper pipe bends round into a closed snake; the camera dives in
    s, e = S['s13'], S['s14']
    for i in range(4): add(s + .1 + .22 * i, fx('sfx100v2_metal_0%d' % (2 + i % 3), 1.2 + .1 * i, dur=.25, hp=300), .09)
    add(e - .45, clank(1.3, .3), .14); add(e - .35, swoosh(.45, 800), .16)
    # 14: the pump in section: the piston rams the gas, it glows red
    s, e = S['s14'], S['s15']; m = s + rel('s14', 'מועכים'); h = s + rel('s14', 'חזק')
    add(s, env(nz(e - s, 60, 300), .1, .2), .06); add(m - .1, env(tone(h - m + .4, 90, 160, h=((2, .4), (3, .2))), .1, .05), .10)
    for t in (m, h): add(t + .05, clank(.6, .45), .30); add(t + .05, tone(.22, 70, 45, 12), .40); add(t + .07, fx('sfx100v2_air_01', 1.0, dur=.3), .10)
    # 15: riding inside the pipe: hot and red, the heat streams out, drops gather, frost again
    s, e = S['s15'], S['s16']; add(s - .06, swoosh(.6, 600), .20); add(s, env(noise(e - s, 700, 90), .1, .2), .08); add(s + rel('s15', 'מתחמם'), fizz(1.0), .06)
    k = s + rel('s15', 'החוצה'); add(k - .1, swoosh(.8, 450), .18); [add(s + rel('s15', 'וחוזר') + .1 + .15 * i, drip(.9 + .2 * i), .07) for i in range(5)]; frost(s + rel('s15', 'נוזל', 2) + .7, max(.3, e - s - rel('s15', 'נוזל', 2) - .7), .06)
    # 16: walls close round the pipe, a shelf slides in, the light comes on
    s, e = S['s16'], S['s17']; a, b, c = s + .15, s + rel('s16', 'מדפים'), s + rel('s16', 'ודלת')
    for t, r in ((a, .9), (a + .32, 1.0)): add(t, fx('door_close_02', r, dur=.4), .18); add(t, tone(.15, 95, 60, 18), .16)
    add(b, fx('sfx100v2_metal_04', 1.1, dur=.4), .14); add(c + .1, fx('sfx100v2_switch_02', 1.0, dur=.15), .18); add(c + .12, env(tone(e - c, 100, h=((2, .5), (3, .25))), .1, .1), .015)
    # silence, then the slam: the desert turns into a kitchen
    s, e = S['s17'], S['s19']; add(s + .25, fx('slam_02', 1.0, dur=.6), .42); add(s + .25, tone(.4, 62, 38, 7), .40); add(s + .2, swoosh(.6, 380), .18); add(s + .55, nz(e - s, 90, 500, .2, .2), .035)
    # 19: the fridge door opens on the jar; it hums; one drop squeezes out (the first frame again)
    s = S['s19']; add(s + .05, fx('door_open', 1.0, dur=.8), .20); add(s, env(tone(4.4, 98, h=((2, .4), (3, .2))), .3, .3), .018); add(s + .1, nz(4.3, 80, 400, .2, .5), .03)
    k = s + rel('s19', 'שאף'); [add(k + .4 + .35 * i, drip(.9 + .15 * i), .09) for i in range(3)]
