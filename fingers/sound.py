import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/common'); from sfxkit import *
def build(DUR, SHOTS, to=lambda t: t):
    m = Mix(DUR, SHOTS, to); hit, at, bed = m.hit, m.at, m.bed; L = load
    out_ = L('hand_splash_2', .2, 1.3); sp = [L('water_splash_1', .4, .9), L('water_splash_2', 1.2, .7), L('hand_splash_1', .4, .5)]; tr = even(L('hand_splash_0', 2, 8, 7000)); drip = [L('water_drop_plop_%d' % i, 0, None, 7000) for i in range(3)]; stretch = L('balloon_stretch_1', 0, 1.35); defl = L('balloon_deflate_2', .15, .8); hum = even(L('electric_spark_0', 2, 6, 6000, 120)); zap = L('electric_spark_2', .0, .55, None, 200); goo = even(L('syrup_1', 16.8, 4.6, 3500, 60)); hb = L('heartbeat_0', .1, .9, 900, 35); clk = [L('marble_rolling_wood_2', a, .3, None, 400, r) for a, r in ((.38, 1), (1.48, 1.1), (3.0, .94))]; rain = even(L('water_drip_1', 1.5, 7, 8000, 200)); car = even(L('car_wet_road_0', 4.0, 3, 8000, 60)); snow = even(L('snow_footsteps_1', 1.9, 1.6, 7000, 90)); clank = L('metal_clank_impact_1', 0, .5, 5500, 70, .8); sq = L('squish_jelly_1', 0, None, 6000)
    at('f1', .0, out_, .75); bed('f1', .5, None, tr, .16); bed('f2', 0, None, tr, .10); [hit('f2', t, drip[i % 3], .24) for i, t in enumerate((.35, .8, 1.25))]
    hit('f3', .12, sp[1], .5); at('f3', .80, stretch, .34); at('f3', 2.10, stretch[::1], .30)          # in the glass, the finger swells
    hit('f4', .24, sp[0], .62); at('f4', .20, defl, .42); [hit('f4', t, drip[i % 3], .2) for i, t in enumerate((.9, 1.15, 1.5))]
    bed('f5', 0, .76, hum, .10); at('f5', .76, zap, .42); bed('f5', 1.2, 2.2, hum, .05)          # signals, the cut
    bed('f6', 0, None, tr, .11); hit('f6', .05, sp[2], .22)
    bed('f7', 0, None, hum, .13); bed('f7', 0, None, goo, .07); bed('f8', 0, None, hum, .15); at('f8', .05, zap, .32)
    hit('f9', .15, hb, .55); bed('f9', .30, 1.25, goo, .22); at('f9', .55, stretch, .14); hit('f9', 1.35, hb, .40)          # the vessels clench
    bed('f10', .15, 1.8, goo, .24); at('f10', .3, stretch, .10)
    hit('f11', .12, sp[0], .5); hit('f11', .26, sp[2], .35); bed('f11', .3, 2.2, tr, .08); hit('f11', 2.33, sp[0], .6); bed('f11', 2.5, None, tr, .12)
    hit('f12', .33, clank, .50); hit('f12', .36, sp[2], .40); [hit('f12', t, drip[i % 3], .2) for i, t in enumerate((.75, 1.05, 1.3))]
    hit('f13', .25, L('foot_stomp_wet_0', .1, .7), .80)
    hit('f14', .42, sp[1], .48); hit('f14', 1.10, clk[0], .34); hit('f14', 1.25, clk[1], .28); hit('f14', 1.54, sp[2], .42); bed('f14', 1.6, 2.6, tr, .16); [hit('f14', t, drip[i % 3], .2) for i, t in enumerate((2.4, 2.75))]
    for sh, P, w in (('f15', (.52, .92), 1), ('f16', (.80, .80), 0)):
        for j, p in enumerate(P):
            for i in range(6):
                a, b = (i + .28) * p, (i + .74) * p + .10; E = m.E[sh] - m.S[sh]
                if a < E: hit(sh, a, clk[(i + j) % 3], .24); (hit(sh, i * p + .20, sp[1], .20) if w else 0)
                if b < E: hit(sh, b, clk[(i + j + 1) % 3], .40)
    bed('f17', 0, None, rain, .17); hit('f17', .98, sq, .34); hit('f18', .05, sp[2], .40); bed('f18', .1, 1.1, tr, .12); hit('f18', 1.16, sq, .55); hit('f18', 1.74, sp[0], .62); hit('f18', 1.76, clk[1], .25); hit('f22', .05, sp[2], .40); bed('f22', .1, 1.0, tr, .12); hit('f22', .97, sq, .30); [hit('f22', t, drip[i % 3], .22) for i, t in enumerate((.6, 1.1, 1.7))]
    bed('f19', 0, None, car, .32, .04); bed('f20', 0, None, tr, .10); hit('f20', .62, sp[0], .60); hit('f20', 1.42, sp[0], .60); hit('f20', 1.46, sp[2], .3)
    bed('f21', 0, None, snow, .30, .04, .2); return m.mix
