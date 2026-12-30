# English cut: the same rendered frames, re-timed so every picture lands on the English word
import json, os, numpy as np
from times import W as HW, at, T, HEAD, CIN as HCIN, END as HEND
W = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/words_en.json')); _w = [x[2].strip('.,?!:').lower() for x in W]
def en(word, k=0): return T(W[[i for i, x in enumerate(_w) if x == word][k]][0])
CIN = T(W[-1][1]) + .30; END = CIN + 2.4; CTAP = CIN + 1.554
# (Hebrew word, which one) -> (English word, which one)
P = [(('והוא', 0), ('and', 0)), (('אבל', 0), ('but', 0)), (('נסגרת', 0), ('close', 0)), (('כשאתה', 0), ('when', 0)), (('לוחץ', 0), ('press', 0)), (('להב', 0), ('steel', 0)), (('מנתק', 0), ('snaps', 0)), (('ודוחף', 0), ('pushes', 0)), (('בצד', 0), ('on', 0)), (('הרגליים', 0), ('legs', 0)), (('מתקפלות', 0), ('curl', 0)), (('ונועלות', 0), ('lock', 0)), (('אבל', 1), ('but', 1)), (('עוד', 0), ('two', 1)), (('תסובב', 0), ('turn', 0)), (('ועכשיו', 0), ('now', 0)), (('החוצה', 0), ('outward', 0)), (('נראה', 0), ('looks', 0)), (('אבל', 2), ('but', 2)), (('ואפשר', 0), ('you', 1)), (('לשלוף', 0), ('pull', 0)), (('אז', 0), ('so', 0)), (('תסובב', 1), ('turn', 1))]
if __name__ == '__main__':
    for h, e in P: print(h, round(at(*h), 2), e, round(en(*e), 2))
HX = [0.0] + [at(*h) for h, _ in P] + [T(HW[-1][1]), HCIN, HEND]; EX = [0.0] + [en(*e) for _, e in P] + [T(W[-1][1]), CIN, END]
def to_he(t): return float(np.interp(t, EX, HX))
def to_en(t): return float(np.interp(t, HX, EX))
