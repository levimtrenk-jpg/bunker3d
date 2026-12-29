# fridge v2 (29.12): every cut comes from the words of the narration (words.json, seconds in voice_fast.wav). no follow card
import json, os
W = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/words.json')); INS = 0.0; SPL = 999.0; HEAD = 0.0
T = lambda v: v
def at(word, n=0):
    """start of the n-th time the word is said (without punctuation)"""
    k = [a for a, b, w in W if w.strip('.,?!:') == word]; return k[n]
_C = [('f01', 0, .55), ('f02', at('אבל') - .05, .55), ('f03', at('אז') - .05, .55), ('f04', at('אבל', 1) - .05, .55), ('f05', at('אז', 1) - .05, .55), ('f06', at('הנוזל') - .05, .6), ('f07', at('אבל', 2) - .05, .55),
      ('f08', at('אז', 2) - .05, .6), ('f09', at('שם', 1) - .05, .55), ('f10', at('אבל', 3) - .05, .55), ('f11', at('אז', 3) - .05, .55), ('f12', at('אבל', 4) - .05, .55), ('f13', at('אז', 4) - .05, .55),
      ('f14', at('ועכשיו', 1) - .05, .5), ('f15', at('מזל') - .05, .5)]
CIN = W[-1][1] + .25; CTAP = CIN; END = W[-1][1] + .65                  # no follow card in this one (Levi 29.12)
S = [(n, a, (_C[i + 1][1] if i + 1 < len(_C) else END), k) for i, (n, a, k) in enumerate(_C)]
def rel(name, word, n=0): return at(word, n) - next(q[1] for q in S if q[0] == name)
if __name__ == '__main__':
    for q in S: print(q[0], f'{q[1]:.2f}-{q[2]:.2f}  {q[2] - q[1]:.2f}', ' '.join(f'{w}@{a - q[1]:.2f}' for a, b, w in W if q[1] <= a < q[2]))
