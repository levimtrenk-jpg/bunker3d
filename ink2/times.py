# shot times of the new ink-tag short (story): every cut sits on its word
import json, os
W = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/words.json')); _w = [x[2].strip('.,?!:') for x in W]; HEAD = .10
def raw(w, k=0): return W[[i for i, x in enumerate(_w) if x == w][k]][0]
T = lambda v: v + HEAD
at = lambda w, k=0: T(raw(w, k))
CIN = T(W[-1][1]) + .30; END = CIN + 2.4
_c = [('k01', 0, .55), ('k02', at('הוא', 1), .6), ('k03', at('אבל'), .6), ('k04', at('כי'), .7), ('k04b', at('שתופסים'), .6), ('k05', at('ולכן'), .7), ('k06', at('ולכן', 1), .7), ('k07', at('הסיכה', 1), .55), ('k08', at('נראה'), .7),
      ('k09', at('אבל', 1), .75), ('k10', at('בתוכו'), .7), ('k11', at('הדיו'), .7), ('k12', at('וחולצה'), .7), ('k13', at('ועכשיו'), .6), ('k14', at('שמספר'), .5)]
_c = [(n, a - (.07 if a else 0), u) for n, a, u in _c]; S = [(n, a, (_c[i + 1][1] if i + 1 < len(_c) else END), u) for i, (n, a, u) in enumerate(_c)]
def rel(n, w, k=0): return at(w, k) - next(q[1] for q in S if q[0] == n)
if __name__ == '__main__':
    for q in S: print(q[0], round(q[1], 2), round(q[2] - q[1], 2))
SPL, INS = 999.0, 0.0
