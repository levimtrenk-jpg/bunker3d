import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/common'); from sfxkit import *
def build(DUR, SHOTS, to=lambda t: t):
    m = Mix(DUR, SHOTS, to); hit, at, bed = m.hit, m.at, m.bed; L = load
    bite = L('bite_crunch_0', .05, .6, 5000); bite2 = L('bite_crunch_2', 0, .6, 4500); crk = [L('ice_crack_1', a, .5, None, 200) for a in (2.0, 4.65, 7.4)]; iced = L('ice_crack_2', 2.6, .5, None, 200); nail = L('hammer_nail_0', 1.55, .4); zap = L('electric_spark_2', 0, .5, None, 200); hum = even(L('electric_spark_0', 2, 6, 6000, 120)); sh_ = even(L('shards_2', 0, 9, None, 300)); goo = even(L('syrup_1', 16.8, 4.6, 3500, 60)); hb = L('heartbeat_0', .1, .9, 900, 35); sq = [L('squish_jelly_1', 0, None, 6000), L('squish_jelly_0', 0, .4, 6000)]; bell = L('bell_alarm_0', 1.0, 2.6, 7000, 250); drip = [L('water_drop_plop_%d' % i, 0, None, 7000) for i in range(3)]; gulp = L('gulp_0'); slurp = L('slurp_1', 2.1, 1.3); ting = L('glass_marbles_clink_0', .9, .5); stretch = L('balloon_stretch_1', 0, 1.3); flow = even(L('hand_splash_0', 2, 8, 2600, 60)); siz = even(L('sizzling_1', 2, 9, 9000, 500))
    hit('z1', 1.15, bite, .55); hit('z1', 1.5, sq[0], .22)
    [hit('z2', t, crk[i % 3], v) for i, (t, v) in enumerate(((.15, .45), (.42, .38), (.70, .50), (.98, .34)))]; bed('z2', .3, None, hum, .07)
    hit('z3', .50, bite2, .65); hit('z3', .66, bite, .40); hit('z3', 1.13, hb, .95); at('z3', 1.12, crk[1], .30)
    for t in (.42, 1.02, 1.56): hit('z4', t, nail, .70); at('z4', t, zap[:int(.25 * SR)], .16)
    [hit('z5', t, crk[i], .30) for i, t in enumerate((.2, .42))]; hit('z5', .63, iced, .60); bed('z5', .63, 1.5, sh_, .26, .02, .4, ([0, 1], [1, .2])); hit('z5', 1.5, hb, .28)
    hit('z6', .36, ting, .36); hit('z6', .8, hb, .24)
    at('z7', .35, L('slurp_0', .2, .5), .22); hit('z8', .30, sq[1], .50); [hit('z8', t, crk[i], .36) for i, t in enumerate((.45, .66, .85))]
    hit('z9', .12, hb, .5); bed('z9', .3, 1.2, goo, .20); [hit('z9', t, crk[i], .22) for i, t in enumerate((.5, .85, 1.2))]
    hit('z10', .57, hb, .95); hit('z10', .58, sq[0], .45); bed('z10', .58, None, flow, .34, .02)
    [hit('z11', t, hb, .5) for t in (.14, .71, 1.28)]; bed('z11', 1.4, None, hum, .06)
    bed('z12', .3, 1.2, hum, .10, .1, .2); bed('z12', 1.80, 2.5, hum, .13, .1, .2); bed('z12', 2.62, 3.3, hum, .13, .1, .2)
    bed('z13', 0, .55, hum, .12); at('z13', .55, bell[:int(1.35 * SR)], .20, .02, .2); [at('z13', 1.90 + i / 5.5, zap[:int(.14 * SR)], .20) for i in range(4)]
    [hit('z15', t, sq[0], .0) for t in (0,)]; hit('z16', .55, sq[1], .50); bed('z16', .1, .9, goo, .16); bed('z16', 1.0, 2.5, siz, .07, .2, .5); [hit('z16', t, drip[i % 3], .30) for i, t in enumerate((1.25, 1.5, 1.72, 1.95, 2.2, 2.45))]
    at('z17', 1.05, slurp[:int(.6 * SR)], .30)
    [hit('z18', .55 + .26 * i, (bite, bite2)[i % 2], .55) for i in range(4)]; hit('z18', 1.66, gulp, .5); hit('z18', 1.95, hb, .85); at('z18', 1.95, crk[1], .30); return m.mix
