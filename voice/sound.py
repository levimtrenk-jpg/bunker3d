import sys, os, json; D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(D) + '/common'); import sfxkit; from sfxkit import *; sfxkit.DIRS.append(os.path.dirname(D) + '/sfxlib/cc0/voice'); sfxkit.DIRS.append(os.path.dirname(D) + '/sfxlib/cc0/laugh')
from scipy.signal import butter, sosfilt
S = {q[0]: (q[1], q[2]) for q in json.load(open(D + '/shots.json'))}
def bp(x, a, b): return sosfilt(butter(3, (a, b), 'band', fs=SR, output='sos'), x)
def raw(a, d):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(d), '-i', D + '/voice_fast.wav', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).copy(); return x
def phone(a, d): x = np.tanh(5 * bp(raw(a, d)[::-1], 500, 3000)); return x / (np.abs(x).max() + 1e-6)          # a voice through a phone, no words
def colour(v, to):
    """the narrator himself: full and deep as the radio host, thin as the recording"""
    n = len(v); t = np.arange(n) / SR; q = lambda a, b: np.interp(t, [to(a) - .06, to(a) + .06, to(b) - .06, to(b) + .06], [0, 1, 1, 0])
    lo = sosfilt(butter(2, 210, 'low', fs=SR, output='sos'), v); w = q(29.9, 33.2); u = q(34.3, 35.15); return v + 1.1 * w * lo + u * (1.5 * bp(v, 420, 3200) - v)
def build(DUR, SHOTS, to=lambda t: t):
    m = Mix(DUR, SHOTS, to); hit, at, bed = m.hit, m.at, m.bed; L = load
    tap = L('button_click_ui_0', 0, .5, None, 150); drum = L('low_rumble_sub_0', 0, .42, 900, 30); sand = L('sand_falling_1', 1.0, 2.0, None, 700); rum = even(bp(raw(12.6, 9)[::-1], 70, 330)); off = L('light_switch_off_1', 0, .6, None, 150); laugh = even(L('laughter_group_0', .3, 6, 7000, 200)); goo = even(L('syrup_1', 16.8, 4.6, 3500, 60)); flow = even(L('hand_splash_0', 2, 8, 2600, 60)); zap = L('electric_spark_2', 0, .5, None, 200)
    hit('v1', .12, tap, .30); hit('v2', .52, tap, .60); at('v2', .56, phone(8.9, .85), .26)
    at('v3', .02, phone(4.0, 1.5), .22); at('v4', .1, phone(6.4, .8), .12); at('v4', 1.6, phone(9.4, 1.2), .12)
    [at('v5', a, phone(b, c), .13) for a, b, c in ((.1, 10.0, 1.4), (1.72, 14.0, .9), (2.75, 18.2, .95))]; bed('v5', 1.7, None, laugh, .05)
    bed('v6', 1.25, None, rum, .20); at('v7', .1, phone(22, 2.2), .07)
    bed('v8', .35, None, rum, .34, .4); bed('v9', 0, None, rum, .40)
    bed('v10', 0, None, flow, .26); bed('v10', 0, None, goo, .10)
    [(hit('v11', .44 * i + .03, drum, .85), at('v11', .44 * i + .18, sand[int(.1 * i * SR):][:int(.26 * SR)], .16)) for i in range(5)]
    bed('v12', 0, None, rum, .10, .2, .3); bed('v13', 0, 1.2, rum, .34, .05, .06); hit('v13', 1.25, off, .60); [at('v13', .98 + .08 * i, zap[:int(.05 * SR)], .10) for i in range(3)]
    at('v13', 1.95, phone(30.5, 1.7), .13); at('v14', .05, phone(33.5, 1.4), .16); bed('v15', 0, None, laugh, .17, .1, .3); return m.mix
