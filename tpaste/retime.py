# English cut: the same rendered frames, re-timed so every picture lands on the English word
import json, os, numpy as np
from times import W as HW, at, T, HEAD, CIN as HCIN, END as HEND
W = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/words_en.json')); _w = [x[2].strip('.,?!:').lower() for x in W]
def en(word, k=0): return T(W[[i for i, x in enumerate(_w) if x == word][k]][0])
CIN = T(W[-1][1]) + .30; END = CIN + 2.4; CTAP = CIN + 1.554
# (Hebrew word, which one) -> (English word, which one)
P = [(('אבל', 0), ('but', 0)), (('אז', 0), ('so', 0)), (('בוא', 0), ("let's", 0)), (('ממלא', 0), ('fill', 0)), (('ולמעלה', 0), ('on', 0)), (('שם', 0), ('add', 0)), (('אבל', 1), ('but', 1)), (('לוחץ', 0), ('squeeze', 0)), (('ואחריה', 0), ('and', 1)), (('אז', 1), ('so', 1)), (('מכניס', 0), ('push', 0)), (('עכשיו', 0), ('now', 0)), (('אבל', 2), ('but', 2)), (('תקועה', 0), ('stuck', 0)), (('אז', 2), ('so', 2)), (('אתה', 3), ('squeeze', 1)), (('דוחפת', 0), ('pushes', 0)), (('והיא', 0), ('and', 2)), (('וכל', 0), ('and', 3)), (('באלף', 0), ('in', 2)), (('אז', 3), ('so', 3)), (('תספור', 0), ('count', 0)), (('ותדע', 0), ('and', 4))]
if __name__ == '__main__':
    for h, e in P: print(h, round(at(*h), 2), e, round(en(*e), 2))
HX = [0.0] + [at(*h) for h, _ in P] + [T(HW[-1][1]), HCIN, HEND]; EX = [0.0] + [en(*e) for _, e in P] + [T(W[-1][1]), CIN, END]
def to_he(t): return float(np.interp(t, EX, HX))
def to_en(t): return float(np.interp(t, HX, EX))
