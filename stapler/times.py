# every cut sits on its word
import json, os
W = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/words.json')); _w = [x[2].strip('.,?!:') for x in W]; HEAD = .06
def at(w, k=0): return HEAD + W[[i for i, x in enumerate(_w) if x == w][k]][0]
T = lambda v: v + HEAD
CIN = T(W[-1][1]) + .30; END = CIN + 2.4; SPL, INS = 999.0, 0.0
_c = [('a01', 0, .66), ('a02', at('אבל'), .80), ('a03', at('כשאתה'), .75), ('a04', at('להב'), .74), ('a05', at('ודוחף'), .80), ('a06', at('בצד'), .55), ('a07', at('הרגליים'), .72), ('a08', at('אבל', 1), .70), ('a09', at('תסובב'), .30), ('a10', at('ועכשיו'), .75), ('a11', at('נראה'), .60), ('a12', at('ואפשר'), .65), ('a13', at('אז'), .60)]
_c = [(n, a - (.06 if a else 0), u) for n, a, u in _c]; S = [(n, a, (_c[i + 1][1] if i + 1 < len(_c) else END), u) for i, (n, a, u) in enumerate(_c)]
def rel(n, w, k=0): return at(w, k) - next(q[1] for q in S if q[0] == n)
