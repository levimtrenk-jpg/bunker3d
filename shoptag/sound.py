# sound: every action makes its own sound at its own moment; no music. loader, voice placement and master: shalom/sound.py
import os, sys, json, importlib.util, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); sys.path.insert(0, D)
_s = importlib.util.spec_from_file_location('ssound', R + '/shalom/sound.py'); B = importlib.util.module_from_spec(_s); _s.loader.exec_module(B)
from times import S as SH_, T, at, SPL, HEAD, INS, W as W_, END, rel
S = {q[0]: q[1] for q in SH_}; B.D = D; B.W_ = W_; B.HEAD, B.INS, B.SPL = HEAD, INS, SPL; B.T = T; B.at = at; sys.path[:0] = [R + '/common']; import follow_card12 as FC; B.FOL = FC.VOICE; CIN = B.CIN = SPL + HEAD + .05; CTAP = B.CTAP = CIN + FC.TAP
fx, tone, noise, swoosh, env, filt, SR = B.fx, B.tone, B.noise, B.swoosh, B.env, B.filt, B.SR
BEEP = S['s01'] + .20          # the lamp comes on here (film.py s01)
def beep(f=1): a = tone(.17, 1480 * f, h=((2, .35), (3, .22), (5, .08))); return env(filt(a, 5200, 500), .004, .02)
def chirp(d, f0, f1): return env(tone(d, f0, f1), .02, .05)
def build(DUR, FULL):
    mix = np.zeros(int((DUR + 3) * SR), np.float32)
    def add(t, a, v): i = max(0, int(t * SR)); a = a[:max(0, len(mix) - i)]; mix[i:i + len(a)] += a * v
    g = np.random.default_rng(4); wood = [f'sfx100v2_footstep_wood_0{i}' for i in (1, 2, 3, 4)]; pap = lambda r=1.0, d=.3: fx('paper_02', r, dur=d)
    # the shop: air, a far murmur, hangers now and then
    e5 = S['s05'] + .5; add(0, env(noise(e5 + .8, 420, 60) * .9, .02, .6), .050); mur = noise(e5 + .8, 900, 220) * (.6 + .4 * np.sin(np.arange(int((e5 + .8) * SR)) / SR * 5.3) * np.sin(np.arange(int((e5 + .8) * SR)) / SR * 2.1)); add(0, env(mur, .02, .6), .030)
    # 1: he is already stepping out; the alarm goes off at his face, he jolts, the bag swings, his hand flies up; then we fall back and see the shop
    add(.03, fx(wood[0], .95, dur=.25), .22); add(.02, pap(1.25, .22), .08)
    k, n = BEEP, 0          # two tones, in step with the lamps; under the voice, and it sinks behind the paper once we are inside the bag
    while k < S['s06'] - .1:
        v = .27 if k < S['s02'] else .25 if k < S['s03'] else .14 if k < S['s04'] else .18 if k < S['s05'] else .18 * max(0, 1 - (k - S['s05']) / 1.6); b = beep(1.0 if n % 2 == 0 else .84); b = filt(b, 5200 if k < S['s05'] + .4 else 900); add(k, b, v); k += 1 / 3.4; n += 1
    add(BEEP, tone(.16, 95, 60, 18), .34); add(BEEP + .03, fx(wood[1], .8, dur=.25), .26); add(BEEP + .27, fx(wood[2], .9, dur=.25), .28); add(BEEP + .06, pap(.9, .5), .26); add(BEEP + .10, swoosh(.22, 1100), .10); add(BEEP + .62, pap(1.2, .35), .13); add(BEEP + .55, swoosh(1.0, 480), .16); add(BEEP + 1.38, pap(1.35, .25), .07)
    # 2: he looks round; the hand lands on his chest: me?
    s = S['s02']; add(s + .22, env(noise(.28, 2400, 500), .05, .2), .10); add(s + .14, swoosh(.32, 900), .10); add(s + .47, env(tone(.10, 120, 78, 26), .002, .03), .30); add(s + .47, env(noise(.10, 1500, 200), .002, .07), .22); add(s + .84, env(tone(.09, 115, 76, 28), .002, .03), .20); add(s + .84, env(noise(.09, 1500, 200), .002, .06), .13); add(s + .92, pap(1.3, .3), .08)
    # 3: heads turn, a hanger clicks, cloth
    s = S['s03']; add(s - .03, swoosh(.36, 700), .20); add(s + .22, fx('sfx100v2_metal_hit_01', 1.9, dur=.15), .09); add(s + .30, env(noise(.30, 2600, 500), .05, .2), .10); add(s + .42, env(noise(.26, 2200, 500), .05, .18), .07)
    # 4: the receipt comes up and shakes
    s = S['s04']; add(s + .05, swoosh(.45, 1200), .14); [add(s + .30 + i * .24, fx('paper_01', 1.7 + .1 * (i % 3), dur=.20, hp=900), .16 - .015 * i) for i in range(6)]
    # 5: down into the bag: air, paper on both sides, then muffled quiet and a soft touch on the cloth
    s = S['s05']; add(s - .06, swoosh(1.05, 520), .34); add(s + .30, pap(.8, .7), .26); add(s + .62, pap(1.05, .4), .16); add(s + .95, tone(.30, 70, 48, 9), .26); add(s + .98, env(noise(.35, 700, 90), .02, .25), .12)
    if DUR > S['s06']:
        # 6: the lid lifts; battery and chip fly off
        s = S['s06']; add(s - .02, env(noise(DUR - s + 1, 260) * .7, .1, .3), .045); add(s + .03, fx('sfx100v2_switch_02', .75, dur=.14), .24); add(s + .05, swoosh(.4, 850), .15)
        b = s + rel('s06', 'סוללה') + .10; add(b - .30, swoosh(.26, 1400), .10); add(b, fx('sfx100v2_metal_hit_01', 1.35, dur=.22), .26); add(b, tone(.09, 210, 120, 28), .22); add(b + .04, env(noise(.45, 3800, 900) * (.6 + .4 * np.sign(np.sin(np.arange(int(.45 * SR)) / SR * 190))), .01, .3), .10); [add(b + .50 + d, fx('metal_09', 1.6 + .1 * i, dur=.16), .10 / (i + 1)) for i, d in enumerate((0, .09, .15, .19))]
        c = s + rel('s06', 'מחשב') + .06; add(c - .30, swoosh(.26, 1300), .10); add(c, fx('sfx100v2_wood_04', 1.35, dur=.12), .30); add(c, tone(.08, 190, 110, 30), .20); add(c + .03, env(noise(.40, 2600, 500), .01, .28), .16); [add(c + .02 + .045 * i, fx('sfx100v2_wood_04', 1.8 + .1 * i, dur=.05), .07) for i in range(6)]
        # 7: two ribbons rise: thin metal, a shimmer each
        s = S['s07']
        for t0, f in ((.10, 2350), (.34, 1980)): add(s + t0 - .04, swoosh(.42, 1900), .12); add(s + t0 + .10, env(tone(.9, f, f * 1.012, 4.5, ((2.76, .5), (5.4, .22))), .02, .2), .055); add(s + t0 + .02, fx('metal_09', 1.9, dur=.25), .08); add(s + t0 + .50, env(tone(.5, f * 1.5, k=8), .004, .1), .03)
    if DUR > S['s08']:
        nz = lambda d, lo, hi, i=.02, o=.1: env(noise(d, hi, lo), min(i, d / 3), min(o, d / 2)); step = lambda t, i, v: add(t, fx(wood[i % 4], .90 + .05 * (i % 3), dur=.25), v)
        def bell(t, v, r=1.0, d=2.4): add(t, env(tone(d, 1180 * r, k=1.5, h=((2.0, .5), (2.76, .42), (4.1, .18), (5.4, .10))), .003, .3), v); add(t, fx('metal_09', 1.5, dur=.10), v * .6)
        def ring(t0, t1, v, f=2350, fade=0): d = t1 - t0; w = np.arange(int(d * SR)) / SR; a = tone(d, f, h=((2.76, .30),)) * (.62 + .38 * np.sin(2 * np.pi * 27 * w)) * np.exp(-fade * w); add(t0, env(a, .06, .12), v)
        def pulse(t, v, up=1): add(t, env(tone(.30, 300, 560 if up else 210), .05, .16), v); add(t, swoosh(.30, 700), v * .8)
        room = lambda n, v: (add(S[n], nz(S_[n] - S[n], 60, 420, .08, .12), v * 1.6), add(S[n], nz(S_[n] - S[n], 220, 900, .08, .12) * (.7 + .3 * np.sin(np.arange(int((S_[n] - S[n]) * SR)) / SR * 5.1)), v)); S_ = {q[0]: q[2] for q in SH_}
        # 8: the bell is lifted, swings, rings; the ribbon answers higher and thinner
        s = S['s08']; h = s + rel('s08', 'לצלצל'); add(h - .47, swoosh(.32, 800), .10); bell(h, .17); bell(h + .33, .11, 1.0, 1.8); bell(h + .66, .07, 1.0, 1.4); ring(h + .02, S['s09'], .035, 2350, 1.0)
        # 9: the gate sends: a soft low pulse for every wave, the bag stirs
        s = S['s09']; room('s09', .028); q = s
        while q < S['s10'] - .3: pulse(q, .11 if q < s + 1.6 else .08); q += 1 / 1.35 / 2
        add(s + .9, pap(1.1, .35), .07)
        # 10: the ribbon starts to shiver; the hum climbs with it
        s = S['s10']; h = s + rel('s10', 'לרעוד') - .1; ring(s, h, .012); [ring(h, S['s11'], v, f) for v, f in ((.050, 2350), (.022, 3120))]; add(h, env(tone(.6, 120, 240, h=((2, .4),)), .05, .2), .08); add(h, env(tone(S['s11'] - h, 118, h=((2, .5), (3, .3))) * (.6 + .4 * np.sin(np.arange(int((S['s11'] - h) * SR)) / SR * 170)), .3, .1), .045); add(s - .05, swoosh(.35, 900), .10)
        # 11: pulses, then nothing: the gate leans in with a small creak
        s = S['s11']; room('s11', .020); q = s; z = s + rel('s11', 'משתתק') + .05
        while q < z - .1: pulse(q, .10); q += 1 / 1.35 / 2
        pulse(z - .02, .10, 0); l = s + rel('s11', 'ומקשיב') - .12; add(l, fx('door_01', 1.5, dur=.5), .10); add(l + .02, swoosh(.45, 420), .10); add(l + .44, fx('sfx100v2_metal_hit_01', 1.5, dur=.18), .07)
        # 12: quiet all round, only the ribbon rings on
        s = S['s12']; ring(s, min(CIN, S['s13']), .080, 2350, .30); q = s + .02
        while q < CIN - .2: add(q, env(tone(.5, 1760, k=7), .01, .1), .030); q += .8
        add(CTAP, fx('click', 1.0), .22); add(CTAP + FC.HOLD - .10, swoosh(.25, 1300), .08); ring(CTAP + FC.HOLD, S['s13'], .030) if CTAP + FC.HOLD < S['s13'] - .2 else 0
    if DUR > S['s13']:
        # 13: she walks out past him, heels, her bag; the gate says nothing
        s = S['s13']; room('s13', .030); [step(s + .10 + i * .50, i, .16 + .03 * i) for i in range(4)]; [add(s + .20 + i * .50, pap(1.35, .22), .05) for i in range(4)]; add(s + .45, nz(.3, 500, 2400), .06)
        # 14: the tag drops onto the others in the wooden box, cloth is folded over
        s = S['s14']; room('s14', .024); h = s + rel('s14', 'מורידים') + .12 + .21; add(h - .20, swoosh(.18, 1600), .05); [add(h + d, fx('sfx100v2_wood_04', r, dur=.12), v) for d, r, v in ((0, 1.25, .30), (.012, 1.7, .16), (.15, 1.55, .13), (.23, 1.9, .06))]; add(h, tone(.08, 240, 140, 32), .14); add(h + .30, nz(.45, 400, 2600, .08, .25), .10)
        # 15: the ticket slides in on the pad, rests; a low hum, and the ringing dies
        s = S['s15']; m = s + rel('s15', 'משטח') + .05; k = s + rel('s15', 'משתיק'); add(s + .05, fx('paper_01', 1.0, dur=.5, hp=500), .13); add(m, fx('paper_01', .9, dur=.5, hp=400), .16); add(m + .62, tone(.09, 150, 95, 28), .20); add(m + .5, env(tone(k + .5 - m - .5, 100, h=((2, .5), (4, .2))), .1, .15), .045); ring(s, k + .02, .040); ring(k, k + .5, .040, 2350, 7); add(k + .42, fx('sfx100v2_switch_02', .8, dur=.12), .14)
        # 16: at home: the hanger slides along the rail and swings, the door creaks a little
        s = S['s16']; add(s, nz(S['s17'] - s, 60, 300, .1, .15), .035); add(s + .08, swoosh(.5, 700), .09); add(s + .60, fx('sfx100v2_metal_hit_01', 1.9, dur=.16), .16); [add(s + .60 + d, fx('metal_09', 1.9, dur=.09), v) for d, v in ((.39, .05), (.78, .03))]; add(s + .66, nz(.5, 400, 2400, .06, .3), .09); add(s + 1.2, fx('door_01', 1.2, dur=.5), .05)
        # 17: the shirt with the tag still on slides down into the paper bag
        s = S['s17']; room('s17', .024); add(s + .30, nz(.35, 400, 2400, .08, .2), .08); add(s + .66, pap(.9, .7), .24); add(s + .80, nz(.6, 300, 1900, .1, .25), .12); add(s + 1.42, tone(.12, 120, 75, 22), .20); add(s + 1.46, pap(1.2, .4), .12)
        # 18: into the school bag: zip, cloth, keys; the forgotten tag rings very softly
        s = S['s18']; add(s + .02, env(noise(.42, 5200, 1500) * (.55 + .45 * np.sign(np.sin(np.arange(int(.42 * SR)) / SR * 520))), .03, .1), .12); add(s + .10, swoosh(1.1, 420), .22); add(s + .72, fx('metal_09', 1.7, dur=.22), .10); add(s + .80, fx('metal_09', 2.1, dur=.16), .07); add(s + .5, nz(S['s19'] - s - .5, 60, 320, .2, .2), .06); ring(s + 1.1, S['s19'], .034)
        # 19: what the gate senses: a dark hollow room, soft steps, the bell comes nearer
        s = S['s19']; dk = lambda t, i, v: add(t, filt(fx(wood[i % 4], .7, dur=.3), 900), v); add(s, nz(S['s21'] - s, 40, 200, .1, .2), .11); add(s, env(tone(S['s21'] - s, 55, h=((2, .4),)), .2, .3), .05); add(s - .05, swoosh(.5, 380), .16); [dk(s + .15 + i * .29, i, .16) for i in range(7)]; [bell(s + .1 + i * .39, .022 + .004 * i, 1.35, .9) for i in range(5)]
        # 20: only the bell nobody silenced; on its word the lamps and the alarm answer
        s = S['s20']; h = s + rel('s20', 'פעמון', 1); q = s + .1; i = 0
        while q < h: bell(q, .05 + .006 * i, 1.35, .9); q += .39; i += 1
        bell(h, .13, 1.35, 1.6); add(h, tone(.16, 95, 60, 18), .22); k, n = h, 0
        while k < S['s21'] - .12: add(k, beep(1.0 if n % 2 == 0 else .84), .20); k += 1 / 3.4; n += 1
        [dk(s + .2 + i * .5, i, .12) for i in range(4)]
        # 21: silence in the shop; his hand on his chest, her palm goes up: well, who?
        s = S['s21']; room('s21', .030); ta, tk = s + rel('s21', 'אתם'), s + rel('s21', 'הקופה'); add(s + .10, pap(1.2, .3), .08); add(ta - .22, swoosh(.26, 1000), .07); add(ta, tone(.10, 118, 78, 26), .20); add(ta, nz(.10, 200, 1500, .002, .06), .14); add(tk - .02, nz(.35, 500, 2600, .05, .2), .11); add(tk + .05, swoosh(.30, 900), .08); add(END - .42, bell_ := env(tone(.4, 1180 * 1.35, k=6, h=((2.76, .4),)), .003, .1), .05)
    return mix[:int(DUR * SR)]
def _v(DUR):          # OUR take (voice_fast.wav), split at the follow card. Never shalom's voice(): it reads shalom's own take and clock
    mix = np.zeros(int((DUR + 5) * SR), np.float32); v = B.load(D + '/voice_fast.wav'); k = int(SPL * SR); r = lambda a: np.sqrt(np.mean(a[np.abs(a) > .02] ** 2))
    def put(t, a): i = int(t * SR); a = a[:max(0, len(mix) - i)]; mix[i:i + len(a)] += a
    put(HEAD, env(v[:k], .002, .01)); f = B.load(FC.VOICE)[:int(FC.LEN * SR)]; put(CIN, f * r(v) / r(f)); put(T(SPL + .001) - .001, env(v[k:], .002, .01)); return mix[:int(DUR * SR)]
def voice(DUR, trial=None):
    v = _v(max(DUR, 56))[:int(DUR * SR)]
    if os.environ.get('STRIAL'):          # trial: its own first line over shots 1-2, the rest as it is
        c = int((at('כולם') - .06) * SR); v[:c] = 0; tv = B.load(D + '/trial.wav'); r = lambda a: np.sqrt(np.mean(a[np.abs(a) > .02] ** 2)); i = int(HEAD * SR); tv = tv[:c - i] * r(v[c:]) / r(tv); v[i:i + len(tv)] += env(tv, .002, .01)
    return v
def sfx_only(DUR, out):          # clean picture for the English version: every sound but the voice
    import subprocess, wave; s = B.build(DUR, True)[:int(DUR * SR)] * .85; w = wave.open(out + '.raw.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(s * .6, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', out + '.raw.wav', '-af', 'loudnorm=I=-20:TP=-2', '-ar', '48000', out])
B.voice = voice; B.build = build
def master(DUR, out, FULL, sv=1.0):
    import subprocess; B.master(DUR, out + '.m.wav', FULL, sv); subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', out + '.m.wav', '-af', 'aresample=192000,alimiter=limit=0.76:attack=2:release=40:level=false,aresample=48000', out])
