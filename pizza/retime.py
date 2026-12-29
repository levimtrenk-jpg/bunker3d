# English cut: the same rendered frames, re-timed so every picture lands on the English word
import json, os, numpy as np
from times import W as HW, at, T, HEAD, CIN as HCIN, END as HEND
W = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/words_en.json')); _w = [x[2].strip('.,?!:').lower() for x in W]
def en(word, k=0): return T(W[[i for i, x in enumerate(_w) if x == word][k]][0])
CIN = T(W[-1][1]) + .30; END = CIN + 2.4; CTAP = CIN + 1.554
# (Hebrew word, which one) -> (English word, which one)
P = [(('ואוכלים', 0), ('and', 0)), (('העיגול', 0), ('the', 0)), (('מסובבים', 0), ('spin', 0)), (('אבל', 0), ('but', 0)), (('חותכים', 0), ('cut', 0)), (('אותה', 0), ('same', 0)), (('רק', 0), ('except', 0)), (('תסתכלו', 0), ('look', 0)), (('אז', 0), ('so', 0)), (('יש', 0), ('some', 0)), (('אפילו', 0), ('even', 0)), (('אבל', 1), ('but', 1)), (('קופסה', 1), ('a', 7)), (('מקפלים', 0), ('folds', 0)), (('ולעגולה', 0), ('a', 8)), (('ולכן', 0), ('so', 1)), (('משולש', 1), ('triangle', 1))]
if __name__ == '__main__':
    for h, e in P: print(h, round(at(*h), 2), e, round(en(*e), 2))
HX = [0.0] + [at(*h) for h, _ in P] + [T(HW[-1][1]), HCIN, HEND]; EX = [0.0] + [en(*e) for _, e in P] + [T(W[-1][1]), CIN, END]
def to_he(t): return float(np.interp(t, EX, HX))
def to_en(t): return float(np.interp(t, HX, EX))
