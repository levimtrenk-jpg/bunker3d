# every cut comes from the words of the narration (words.json, seconds in voice_fast.wav). the follow card comes at the very end
import json, os
W = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/words.json')); INS = 0.0; SPL = 999.0; HEAD = 0.0
T = lambda v: v
def at(word, n=0):
    """start of the n-th time the word is said (without punctuation)"""
    k = [a for a, b, w in W if w.strip('.,?!:') == word]; return k[n]
_C = [('f01', 0, .30), ('f02', at('הרי') - .05, .5), ('f03', at('בבריכות') - .05, .5), ('f04', at('יש') - .05, .5), ('f05', at('והכבד') - .05, .5), ('f06', at('ולכן') - .05, .5), ('f07', at('רק', 2) - .05, .4),
      ('f08', at('כי') - .05, .5), ('f09', at('ובכלל') - .05, .5), ('f10', at('הכחול') - .05, .5), ('f11', at('הנוצה') - .05, .5), ('f12', at('ולכן', 1) - .05, .6)]
CIN = W[-1][1] + .25; CTAP = CIN + 1.75; END = CTAP + .35 + .05
S = [(n, a, (_C[i + 1][1] if i + 1 < len(_C) else END), k) for i, (n, a, k) in enumerate(_C)]
def rel(name, word, n=0): return at(word, n) - next(q[1] for q in S if q[0] == name)
if __name__ == '__main__':
    for q in S: print(q[0], f'{q[1]:.2f}-{q[2]:.2f}  {q[2] - q[1]:.2f}', ' '.join(f'{w}@{a - q[1]:.2f}' for a, b, w in W if q[1] <= a < q[2]))
