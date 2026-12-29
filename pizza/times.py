# pizza short: every cut sits on its word
import json, os
W = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/words.json')); _w = [x[2].strip('.,?!:') for x in W]; HEAD = .10
def raw(w, k=0): return W[[i for i, x in enumerate(_w) if x == w][k]][0]
T = lambda v: v + HEAD
at = lambda w, k=0: T(raw(w, k))
CIN = T(W[-1][1]) + .30; END = CIN + 2.4
_c = [('k01', 0, .80), ('k02', at('העיגול'), .80), ('k03', at('אבל'), .6), ('k04', at('חותכים'), .85), ('k05', at('רק'), .80), ('k06', at('אז'), .7), ('k07', at('יש'), .75), ('k08', at('אבל', 1), .65), ('k09', at('קופסה', 1), .80), ('k10', at('ולעגולה'), .75), ('k11', at('ולכן'), .65)]
_c = [(n, a - (.07 if a else 0), u) for n, a, u in _c]; S = [(n, a, (_c[i + 1][1] if i + 1 < len(_c) else END), u) for i, (n, a, u) in enumerate(_c)]
def rel(n, w, k=0): return at(w, k) - next(q[1] for q in S if q[0] == n)
SPL, INS = 999.0, 0.0
if __name__ == '__main__':
    for q in S: print(q[0], round(q[1], 2), round(q[2] - q[1], 2))
    print('END', END)
