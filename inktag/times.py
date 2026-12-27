# shot times of the ink-tag short: every cut sits on its word
import json, os
W = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/words.json')); _w = [x[2].strip('.,?!:') for x in W]; HEAD, INS = .10, 0.0
def raw(w, k=0): return W[[i for i, x in enumerate(_w) if x == w][k]][0]
SPL = 999.0                                   # the follow card comes at the end, the narration is one piece
T = lambda v: v + HEAD
at = lambda w, k=0: T(raw(w, k))
CIN = T(W[-1][1]) + .30; END = CIN + 2.45
_c = [('i01', 0, .6), ('i02', at('והוא'), .6), ('i03', at('בפנים'), .7), ('i04', at('אז'), .7), ('i05', at('אבל'), .6), ('i06', at('בתוך'), .7), ('i07', at('הדיו'), .7), ('i08', at('התג', 2), .5)]
_c = [(n, a - (.07 if a else 0), u) for n, a, u in _c]; S = [(n, a, (_c[i + 1][1] if i + 1 < len(_c) else END), u) for i, (n, a, u) in enumerate(_c)]
def rel(n, w, k=0): return at(w, k) - next(q[1] for q in S if q[0] == n)
