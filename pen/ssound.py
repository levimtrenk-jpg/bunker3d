# frozen copy of shalom/sound.py (commit 809c39d): the loader, voice placement and master. It lives here so that a change in the other film can never swap the narration of this one
# sound: every action on screen makes its own sound, at its own moment; no music. python3 -> build(DUR, path, FULL)
import os, subprocess, json, numpy as np, wave, sys
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); SR = 44100; SX = R + '/sfxlib/'; OG = SX + 'cc0/oga/'
sys.path.insert(0, D)
W_ = json.load(open(D + '/words.json')); HEAD, INS, SPL = .10, 2.30, 15.75
T = lambda v: v + HEAD + (INS if v > SPL else 0); at = lambda w, k=0: T([x for x in W_ if x[2].strip('.,?!') == w][k][0])
SHOTS = [('s01', 0, 1.62), ('s02', 1.62, 5.08), ('s03', 5.08, T(7.50)), ('s04', T(7.50), T(9.56)), ('s05', T(9.56), T(11.72)), ('s06', T(11.72), T(15.95)), ('s07', T(15.95), T(20.38)), ('s08', T(20.38), T(22.43)), ('s09', T(22.43), T(24.52)), ('s10', T(24.52), T(27.18)), ('s11', T(27.18), T(29.40)), ('s12', T(29.40), T(31.28)), ('s13', T(31.28), T(33.67) + .75)]
_c = {}; rg = np.random.default_rng(2)
def load(p, ss=0, d=None):
    k = (p, ss, d)
    if k not in _c: _c[k] = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', str(ss)] + (['-t', str(d)] if d else []) + ['-i', p, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-']), np.int16).astype(np.float32) / 32768
    return _c[k]
def fx(name, rate=1.0, cut=None, lp=None, hp=None, dur=None):
    """library sound from its onset, peak 1, pitched, optionally shortened / filtered"""
    a = load((OG if os.path.exists(OG + name + '.mp3') else SX) + name + '.mp3'); e = np.abs(a); i = max(0, int(np.argmax(e > e.max() * .16)) - 60); a = a[i:] / e.max()
    if rate != 1: a = np.interp(np.arange(0, len(a) - 1, rate), np.arange(len(a)), a)
    if dur: a = a[:int(dur * SR)].copy(); n = int(.4 * len(a)); a[-n:] *= np.linspace(1, 0, n)
    return filt(a, lp, hp)
def filt(a, lp=None, hp=None):
    from scipy.signal import butter, sosfilt
    if lp: a = sosfilt(butter(2, lp, 'low', fs=SR, output='sos'), a)
    if hp: a = sosfilt(butter(2, hp, 'high', fs=SR, output='sos'), a)
    return np.asarray(a, np.float32)
t_ = lambda d: np.arange(int(d * SR)) / SR
def env(a, i=.01, o=.1): n, m = int(i * SR), int(o * SR); a = a.copy(); a[:n] *= np.linspace(0, 1, n); a[-m:] *= np.linspace(1, 0, m); return a
def noise(d, lp, hp=None): return filt(rg.normal(0, .3, int(d * SR)), lp, hp)
def tone(d, f0, f1=None, k=0, h=()): t = t_(d); f = f0 + ((f1 or f0) - f0) * t / d; p = 2 * np.pi * np.cumsum(f) / SR; a = np.sin(p) + sum(g * np.sin(n * p) for n, g in h); return a * np.exp(-k * t)
def swoosh(d=.35, f=900, q=.7): a = noise(d, f * 2.2, f * .4); n = len(a); return a / np.abs(a).max() * np.sin(np.linspace(0, np.pi, n)) ** 1.6
def build(DUR, FULL):
    mix = np.zeros(int((DUR + 3) * SR), np.float32)
    def add(t, a, v): i = max(0, int(t * SR)); a = a[:max(0, len(mix) - i)]; mix[i:i + len(a)] += a * v
    clunk = fx('sfx100v2_metal_hit_01', .62, dur=.42); tick = fx('switch_02', 1.0); key = fx('sfx100v2_switch_02', .9); wood = fx('sfx100v2_wood_hit_03', .8); pap = fx('paper_02', 1.5, hp=900); pop = fx('pop', 1.0); click = fx('click', 1.0); hit = fx('hit_01', .7)
    # ---- 1: a dark room, the cursor blinks, gathers itself and goes
    add(0, env(noise(1.6, 180) * 1.0, .02, .3), .16); add(0, tone(1.3, 118, h=((2, .3), (3, .15))) * .3, .035)
    for t in (.50, .72): add(t, fx('sfx100v2_switch_02', 1.35), .20)
    [add(1.16 + i * .03, fx('sfx100v2_switch_02', .8 + .1 * i), .12) for i in range(5)]
    add(1.00, env(tone(.22, 180, 420), .05, .05), .06); add(1.18, swoosh(.42, 1500), .34); add(1.20, tone(.30, 420, 1500, 5), .06)
    # ---- 2: the press
    s = 1.62; add(s + .06, env(tone(.36, 1400, 380), .05, .04), .045); add(s + .42, clunk, .34); add(s + .42, tone(.35, 62, 48, 9), .35); add(s + .45, fx('spring_02', .9, dur=.5), .06)
    for i in range(4): add(s + .66 + i * .10, fx('metal_09', 1.15 + .07 * i, dur=.3), .11)
    H = [at('מנקבים') + .05, at('לו') + .06, at('בכרטיס') + .12]
    def punch(t, v=1.0): add(t - .035, tick, .16 * v); add(t, clunk, .36 * v); add(t, tone(.22, 74, 50, 13), .42 * v); add(t + .004, fx('sfx100v2_wood_04', 1.3), .20 * v); add(t + .07, pap, .12 * v); [add(t + .22 + .05 * k + .03 * rg.random(), fx('paper_01', 2.6, dur=.06, hp=1500), .05 * v) for k in range(5)]
    for h in H: punch(h)
    for h in H[:2]: add(h + .17, fx('tools_05', 1.5, dur=.18), .10)
    # ---- 3: from above
    add(4.98, swoosh(.35, 700), .12)
    for i in range(3): h = at('חור', i) + .10; add(h - .20, swoosh(.22, 2200), .10); punch(h, .95); add(h, env(tone(.5, (520, 620, 780)[i], k=7), .003, .1), .05)
    e3 = T(7.50); add(e3 - .46, swoosh(.62, 520), .34); add(e3 - .30, env(tone(.34, 300, 90), .05, .05), .10)
    # ---- 4: 1977, the tube hums, keys
    hum = lambda d: tone(d, 60, h=((2, .8), (4, .35), (6, .2))) * .3 + noise(d, 5200, 2500) * .05
    add(e3 - .02, env(hum(4.2), .15, .4), .05); add(e3 + .02, tone(.18, 48, 40, 12), .30)
    for i in range(4): add(e3 + .13 + i * .07, fx('sfx100v2_wood_04', 1.5 + .1 * i), .10)
    for i in range(6): k = at('הקלדתם') - .04 + i * .112; add(k - .015, key, .30); add(k + .055, fx('sfx100v2_switch_02', 1.25), .12); add(k, tone(.05, 980, k=30), .03)
    # ---- 5: it did not get it
    s = T(9.56); e = at('לא') - .02; add(s + .20, key, .34); add(s + .20, tick, .14); bz = np.sign(tone(.34, 196)) * .5 + np.sign(tone(.34, 147)) * .5; add(e, env(filt(bz, 1800), .004, .05), .16); add(e, tone(.2, 58, k=12), .25); add(e + .30, tone(.07, 720, k=18), .05)
    f0 = e + .40; g = np.random.default_rng(3); add(f0 - .02, env(tone(.45, 700, 180), .02, .1), .05)
    for i in range(6): h = f0 + i * .045 + .50; add(h, fx('sfx100v2_wood_04', 1.0 + .14 * (i % 3)), .20); add(h + .11, fx('sfx100v2_wood_04', 1.5), .07); add(h + .01, key, .10)
    if FULL or DUR > T(11.8):
        # ---- 6: click
        s = T(11.72); add(s - .10, swoosh(.4, 900), .16); add(s + .02, env(noise(4.0, 260) * .8, .2, .5), .06)
        for i in range(4): add(s + .13 + i * .07, fx('sfx100v2_wood_04', 1.2 + .08 * i), .10)
        C = [at('לחצתם') + .16, at('ולחצתם') + .16, at('ולחצתם', 1) + .16]; add(s + .38, pop, .10)
        for i, c in enumerate(C): add(c - .02, click, .55); add(c + .10, fx('click', 1.3), .20); add(c + .03, fx('pop', 1.0 + .14 * i), .26); add(c, tone(.16, 330 * 1.19 ** i, k=16), .05)
        add(C[2] + .10, swoosh(.8, 1300), .16); [add(C[2] + .12 + j * .055, fx('pop', 1.1 + .055 * j), .11) for j in range(12)]
        import follow_card12 as FC
        [add(a, load(p), v * .16) for a, p, v in FC.sfx(CIN, CTAP)]
        # ---- 7: the modem sings, the page arrives in pieces, the letters turn over
        s = T(15.95); add(s - .10, swoosh(.4, 800), .16); m = np.concatenate([tone(.10, a) * .5 + tone(.10, b) * .5 for a, b in ((697, 1209), (852, 1336), (770, 1477), (941, 1336))] + [tone(.28, 2100) * .5] + [env(tone(.55, 1200, 1650) * .25 + tone(.55, 2250, 2400) * .25 + noise(.55, 3400, 900) * .8, .02, .1)]); add(s + .10, filt(m, 3300, 320), .085); [add(s + .6 + k * .13 + .05 * rg.random(), fx('sfx100v2_switch_02', .55, lp=900), .10) for k in range(9)]; [add(s + .13 + i * .07, fx('sfx100v2_wood_04', 1.1 + .08 * i), .09) for i in range(4)]
        w0 = at('השלום'); [add(w0 - .22 + i * .08, fx('pop', .9 + .08 * i), .20) for i in range(4)]; h = at('הפוך') - .44; [add(h + i * .04, swoosh(.32, 900 + 160 * i), .13) for i in range(4)]; [add(h + .34 + i * .04, wood, .16) for i in range(4)]; add(h + .06, env(tone(.40, 300, 620), .02, .1) * (1 + .5 * np.sin(2 * np.pi * 17 * t_(.40))), .05)
        # ---- 8: glass
        s = T(20.38); add(s - .10, swoosh(.4, 1100), .16); K = at('נגעתם') - .10; [add(s + .09 + i * .07, fx('glass_01', 1.3 + .1 * i, dur=.2), .08) for i in range(4)]
        for i in range(4): add(K + i * .145, fx('glass_01', 1.7, dur=.07), .13); add(K + i * .145, tone(.09, 880 * 1.122 ** i, k=30), .10); add(K + i * .145, tone(.05, 150, k=40), .20)
        b = K + .435 + .20; add(b, swoosh(.25, 1800), .13); add(b + .10, fx('pop', .75), .34); add(b + .12, tone(.35, 660, 990, 9), .07)
        # ---- 9: past all of them
        s, e = T(22.43), T(24.52); add(s - .05, env(swoosh(e - s, 600), .1, .3), .16)
        for u, (n, r, v) in zip((.13, .36, .52, .68, .88), (('sfx100v2_metal_hit_01', .7, .14), ('sfx100v2_switch_02', .9, .22), ('click', 1.0, .30), ('pop', .9, .16), ('glass_01', 1.4, .14))): add(s + u * (e - s), fx(n, r, dur=.3), v)
        # ---- 10: four posts turn
        s = T(24.52)
        for w in ('ובכל', 'אנחנו', 'השפה'):
            h = max(s + .12, at(w)); [(add(h + i * .06, swoosh(.26, 700), .07), add(h + i * .06 + .30, fx('wooden_02', .9 + .06 * i, dur=.25), .15)) for i in range(4)]
        [add(s + .1 + k * .224 * 2, fx('sfx100v2_switch_02', 1.6), .05) for k in range(5)]
        # ---- 11: silence, then sunrise
        s = T(27.18); h = at('הוא') - .12; add(s - .05, tone(.4, 60, 34, 6), .30); [add(s + x, fx('sfx100v2_switch_02', 1.35), .18) for x in (.55, .78)]
        d = 4.6; sw = sum(tone(d, f) * g for f, g in ((130.8, .5), (196, .4), (261.6, .35), (329.6, .28), (392, .18))) * np.minimum(1, t_(d) / 1.4) ** 2; add(h, env(sw, .3, 1.6), .055); add(h, env(noise(1.3, 1500, 200) * np.linspace(0, 1, int(1.3 * SR)) ** 2, .1, .3), .10); add(h + .85, fx('sparkle', .8), .10)
        # ---- 12: a voice
        s = T(29.40); add(s + .10, tone(.16, 587, k=8), .09); add(s + .22, tone(.28, 880, k=7), .09); w = at('שלום', 2); [add(w - .05 + i * .08, tone(.07, 700 + 90 * i, k=24), .05) for i in range(4)]
        # ---- 13: they all answer
        w = at('שלום', 3); s = T(31.28); add(s - .06, swoosh(.45, 700), .13); H = [w - .42, w - .32, w - .22, w - .10, w]
        for h, q in zip(H, (fx('sfx100v2_switch_02', .8), fx('click', .9), fx('pop', .8), fx('glass_01', 1.3, dur=.2), fx('sparkle', 1.0))): add(h, q, .24)
        [add(h, tone(.8, f, k=3.2), .055) for h, f in zip(H, (261.6, 329.6, 392, 523.2, 659.2))]; add(w, tone(.5, 65, 50, 6), .30); add(H[0], env(hum(.9), .1, .3), .05)
        o = T(33.67) + .75 - .72; [add(o + i * .035, fx('sfx100v2_switch_02', .8 + .1 * i), .16) for i in range(5)]; add(o, tone(.45, 220, 48, 6), .14); [add(T(33.67) + .75 - x, fx('sfx100v2_switch_02', 1.35), .18) for x in (.40, .16)]; [add(T(33.67) + .75 - .34 + i * .03, fx('pop', 1.1 + .08 * i), .08) for i in range(5)]
    return mix[:int(DUR * SR)]
CIN = T(SPL) + .06; CTAP = CIN + 1.75; FOL = R + '/common/follow3s_v12.mp3'
def voice(DUR, trial=None):
    mix = np.zeros(int((DUR + 5) * SR), np.float32); v = load(D + '/voice_fast.wav'); k = int(SPL * SR)
    def put(t, a): i = int(t * SR); a = a[:max(0, len(mix) - i)]; mix[i:i + len(a)] += a
    put(HEAD, env(v[:k], .002, .01)); f = load(FOL)[:int(2.25 * SR)]; r = lambda a: np.sqrt(np.mean(a[np.abs(a) > .02] ** 2)); put(CIN, f * r(v) / r(f)); put(T(SPL + .001) - .001, env(v[k:], .002, .01)); return mix[:int(DUR * SR)]
def master(DUR, out, FULL, sv=.85):
    vo = voice(DUR); vo = vo / np.percentile(np.abs(vo[np.abs(vo) > .02]), 95) * .42; s = build(DUR, FULL)[:len(vo)] * sv; vo = vo[:len(s)]
    e = np.sqrt(np.convolve(vo ** 2, np.ones(2205) / 2205, 'same')); dk = 1 - .45 * np.clip(e / .12, 0, 1); a = vo + s * dk; t = out + '.raw.wav'; w = wave.open(t, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a * .6, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    def loud(f): o = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; return json.loads(o[o.rindex('{'):o.rindex('}') + 1])
    g = -14 - float(loud(t)['input_i'])
    for _ in range(8):
        subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', t, '-af', f'volume={g:.2f}dB,alimiter=limit=0.775:level=false', '-ar', '48000', out]); q = loud(out)
        if abs(float(q['input_i']) + 14) < .15: break
        g += -14 - float(q['input_i'])
    print('LUFS', q['input_i'], 'TP', q['input_tp']); r = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9); print('voice dB %.1f  effects dB %.1f' % (r(vo), r(s * dk)))
