# every cut sits on its word
import json, os
W = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/words.json')); _w = [x[2].strip('.,?!:') for x in W]; HEAD = .10
def raw(w, k=0): return W[[i for i, x in enumerate(_w) if x == w][k]][0]
T = lambda v: v + HEAD
at = lambda w, k=0: T(raw(w, k))
END = T(W[-1][1]) + 1.10                   # a short tail: the hand covers the secret, the follow pop sits on it
_c = [('s1', 0, .55), ('s1b', at('משפשפים'), .7), ('s2', at('עם'), .6), ('s3', at('הוא', 1), .8), ('s4', at('והגומי'), .55), ('s5', at('אבל'), .85), ('s6', at('והצד'), .7), ('s7', at('ובכל'), .55), ('s8', at('רק', 1), .8), ('s9', at('אז'), .8)]
_c = [(n, a - (.07 if a else 0), u) for n, a, u in _c]; S = [(n, a, (_c[i + 1][1] if i + 1 < len(_c) else END), u) for i, (n, a, u) in enumerate(_c)]
def rel(n, w, k=0): return at(w, k) - next(q[1] for q in S if q[0] == n)
