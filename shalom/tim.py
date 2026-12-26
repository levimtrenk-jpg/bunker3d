# all the times and words of the film, Hebrew (default) or English (VLANG=en); the trial version has another first shot, s00
import json, os
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); EN = os.environ.get('VLANG', 'he') == 'en'; HEAD = .10; _t = json.load(open(D + ('/en/words.json' if EN else '/trial_he.json')))
if EN: W_ = _t['words']; CAPW = _t['cap']; B = _t['B']; SPL, INS, GAP, TAP = B['spl'], 2.85, .55, _t['tap']; VOICE, FOL, FLEN, TVOICE, ENV = D + '/en/voice_fast.wav', D + '/en/follow.wav', 1.93, D + '/trial_en.wav', D + '/en/env.npy'; WORD, HI = 'HELLO', 'hello'
else: W_ = CAPW = json.load(open(D + '/words.json')); B = dict(e1=1.52, e2=4.98); SPL, INS, GAP, TAP = 15.75, 2.30, .06, 1.75; VOICE, FOL, FLEN, TVOICE, ENV = D + '/voice_fast.wav', R + '/common/follow3s_v12.mp3', 2.25, D + '/trial_he.wav', D + '/env.npy'; WORD, HI = 'SHALOM', 'שלום'
NH = len(HI); NL = len(WORD); N2 = NL - 3          # letters; how many of them are punched in s02 (the last three in s03)
CARD_END = os.environ.get('CARDMID') is None          # 26.12 follow-card test: this film shows the card at the end (3-5 s before it ends), the narration is one piece
if CARD_END: INS = 0
T = lambda v: v + HEAD + (INS if v > SPL else 0)
at = lambda w, k=0: T([x for x in W_ if x[2].strip('.,?!') == w][k][0])
b = lambda v: T(B.get(f'{v:g}', v))          # a shot border, named by its place in the Hebrew take
SHOTS = [('s01', 0, T(B['e1']), .30), ('s02', T(B['e1']), T(B['e2']), .62), ('s03', T(B['e2']), b(7.50), .80), ('s04', b(7.50), b(9.56), .86), ('s05', b(9.56), b(11.72), .62), ('s06', b(11.72), b(15.95), .47),
         ('s07', b(15.95), b(20.38), .55), ('s08', b(20.38), b(22.43), .92), ('s09', b(22.43), b(24.52), .5), ('s10', b(24.52), b(27.18), .75), ('s11', b(27.18), b(29.40), .85), ('s12', b(29.40), b(31.28), .85), ('s13', b(31.28), b(33.67) + .75, .62)]
S13D = SHOTS[12][2] - SHOTS[12][1]          # the length the last shot was made for; with the card at the end it holds on the blinking cursor after that
if CARD_END: CIN = b(33.67) + .35; SHOTS[12] = ('s13', SHOTS[12][1], CIN + 3.3, .62)
else: CIN = T(SPL) + GAP
END = SHOTS[-1][2]; CTAP = CIN + TAP; SPLT = T(SPL); TRW = _t['trial']; LT = round((_t['trial_len'] + HEAD + .06) * 30) / 30          # the trial shot
S0 = ('s00', 0, LT, .9); _w = lambda n: next(HEAD + a for a, _, w in TRW if w.strip(',.') == n)
if EN: TH = [_w("Once") - .06, _w('say') + .02, _w('hello') + .16, _w('computer') + .20, _w('punch') + .04]; TF = _w('holes') + .05
else: TH = [_w("פעם") + .02, _w('כדי') + .05, _w('שלום') + .04, _w('למחשב') + .24, _w('הייתם') + .10, _w('לנקב') + .06]; TF = _w('חורים') + .08
S2 = {'typ': (.12, .112), 'tch': (.28, .10, .12)} if EN else {'typ': (.04, .112), 'tch': (.10, .145, .20)}          # typing starts before the word, step; touches: before, step, wait for the bubble
if __name__ == '__main__': print([(s[0], round(s[1], 2), round(s[2], 2)) for s in SHOTS], END, 'card', CIN, CTAP, 'trial', LT, [round(x, 2) for x in TH], TF); [print(w[2], round(at(w[2].strip('.,?!'), [q[2] for q in W_[:i]].count(w[2])), 2), end='  ') for i, w in enumerate(W_)] if EN else 0
