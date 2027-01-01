import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/common'); from sfxkit import *
def build(DUR, SHOTS, to=lambda t: t):
    m = Mix(DUR, SHOTS, to); hit, at, bed = m.hit, m.at, m.bed; L = load
    knot = L('rope_stretch_0', 0, .55, 5000); hb = L('heartbeat_0', .1, .9, 900, 35); crk = even(L('crickets_night_1', 2, 6, None, 1500)); tick = L('clock_ticking_0', 0, .12); creak = L('bed_creak_0', .3, .7, 5000); rust = L('blanket_rustle_0', 1.6, 1.1); rust2 = L('blanket_rustle_1', 1.6, 1.0); sw = L('light_switch_0', .3, .3); lock = L('padlock_0', 1.6, .4); ch = L('chain_rattle_1', 2.4, .5); spill = L('pills_pour_0', 0, 1.2); pills = even(L('pills_bottle_1', .2, 1.8)); hum = even(L('electric_spark_0', 2, 6, 6000, 120)); zap = L('electric_spark_2', 0, .4, None, 200); goo = even(L('syrup_1', 16.8, 4.6, 3500, 60)); step = L('barefoot_step_wood_0', 0, .5, 3000); ting = L('glass_marbles_clink_0', .9, .5); str_ = even(L('rope_stretch_1', .1, 1.1, 4000)); thud = L('plastic_bottle_drop_1_581278', 1.86, .26, 3800, 70, .85)
    hit('k1', .66, knot, .60); hit('k1', .68, hb, .75)
    bed('k2', 0, None, crk, .07); [at('k2', t, tick, .22) for t in (.2, 1.0)]
    [hit('k3', t, hb, .30) for t in (.2, .95)]; hit('k3', 1.66, knot, .70); hit('k3', 1.68, hb, .90); at('k3', .75, str_[:int(.85 * SR)], .12, .5, .03); [hit('k3', t, hb, .65) for t in (2.18, 2.62)]; bed('k3', 1.7, None, goo, .16)
    at('k4', .02, rust, .50); hit('k4', .22, creak, .45)
    for k in range(6): hit('k5', .25 + .20 * k, sw, .48)
    for i in range(3): hit('k6', .36 + .28 * i, thud, .28)
    hit('k7', .52, thud, .60); at('k7', .52, spill, .55)
    bed('k8', .05, 1.5, pills, .34, .03, .2); hit('k8', 1.42, ting, .40)
    hit('k9', .30, ch, .50); hit('k9', .85, lock, .75)
    bed('k10', 0, None, hum, .11)
    [hit('k11', i / 2.6 + .04, knot, .30) for i in range(1, 7)]; [at('k11', i / 2.6, zap[:int(.18 * SR)], .28) for i in range(7)]
    [hit('k12', .35 + .8 * i, hb, .34) for i in range(5)]
    at('k13', .10, rust2, .34); at('k13', 1.38, rust, .40)
    hit('k14', .35, step, .20); bed('k14', .55, 1.5, str_, .26); hit('k15', .1, hb, .4); bed('k15', .15, 1.2, str_, .24); bed('k15', 1.05, 1.7, goo, .15)
    for q in ('k16', 'k17'): hit(q, .30, step, .28); bed(q, .8, 1.9, str_, .10); bed(q, 3.0, 3.4 if q == 'k17' else 4.2, str_, .10)
    bed('k19', 0, None, crk, .07); at('k19', 1.5, rust2, .26); return m.mix
