# every cut sits on its word
import json, os
W = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/words.json')); _w = [x[2].strip('.,?!:') for x in W]; HEAD = .06
def at(w, k=0): return HEAD + W[[i for i, x in enumerate(_w) if x == w][k]][0]
T = lambda v: v + HEAD
CIN = T(W[-1][1]) + .30; END = CIN + 2.4; SPL, INS = 999.0, 0.0
_c = [('b01', 0, .75), ('b02', at('אבל'), .42), ('b03', at('בוא'), .93), ('b04', at('אבל', 1), .72), ('b05', at('אז', 1), .70), ('b06', at('עכשיו'), .70), ('b07', at('אז', 2), .44), ('b08', at('אתה', 3), .75), ('b09', at('וכל'), .60), ('b10', at('באלף'), .60), ('b11', at('אז', 3), .60)]
_c = [(n, a - (.06 if a else 0), u) for n, a, u in _c]; S = [(n, a, (_c[i + 1][1] if i + 1 < len(_c) else END), u) for i, (n, a, u) in enumerate(_c)]
def rel(n, w, k=0): return at(w, k) - next(q[1] for q in S if q[0] == n)
