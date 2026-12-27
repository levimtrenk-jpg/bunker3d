# shot times: every cut sits on its word, every action asks for its word here
import json, os
W = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/words.json')); _w = [x[2].strip('.,?!:') for x in W]; HEAD, INS = .10, 2.24
def raw(w, k=0): return W[[i for i, x in enumerate(_w) if x == w][k]][0]
SPL = raw('אז') - .05                       # the follow card goes in here
T = lambda v: v + HEAD + (INS if v > SPL else 0)
at = lambda w, k=0: T(raw(w, k))
END = T(W[-1][1]) + .45
_c = [('s01', 0, .7), ('s02', at('והשער'), .6), ('s03', at('כולם'), .85), ('s04', at('איך'), .6), ('s05', at('בהרבה'), .85), ('s06', at('אין'), .22), ('s07', at('רק'), .7), ('s08', at('ואחד'), .62), ('s09', at('השער'), .6), ('s10', at('והפס'), .4), ('s11', at('ואז'), .85), ('s12', at('הכול'), .30),
      ('s13', at('אז'), .5), ('s14', at('כי'), .55), ('s15', at('ומדבקה'), .72), ('s16', at('והיא'), .6), ('s17', at('אבל', 1), .45), ('s18', at('או'), .7), ('s19', at('השער', 2), .5), ('s20', at('הוא', 3), .6), ('s21', at('אז', 1), .6)]
_c = [(n, a - (.07 if a else 0), u) for n, a, u in _c]; S = [(n, a, (_c[i + 1][1] if i + 1 < len(_c) else END), u) for i, (n, a, u) in enumerate(_c)]
def rel(n, w, k=0): return at(w, k) - next(q[1] for q in S if q[0] == n)
