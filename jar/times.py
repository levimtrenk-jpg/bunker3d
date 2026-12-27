# every cut comes from the words of the narration (words.json, seconds in voice_fast.wav); the follow card pushes everything after SPL by INS
import json, os
HEAD = 0.0
W = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/words.json')); INS = 2.25; SPL = next(b for a, b, w in W if w == 'משבועיים.') + .08
T = lambda v: v + (INS if v > SPL else 0)
def at(word, n=0):
    """start of the n-th time the word is said (without punctuation), on the film's clock"""
    k = [a for a, b, w in W if w.strip('.,?!:') == word]; return T(k[n])
_C = [('s01', 0, .70), ('s02', at('אתם') - .05, .62), ('s03', at('החצילים') - .05, .80), ('s04', at('אבל') - .05, .55), ('s05', at('כי') - .08, .72), ('s06', at('בדיוק') - .05, .55), ('s07', at('ולכן') - .05, .60), ('s08', at('והחצילים') - .05, .62), ('s09', at('אבל', 1) - .05, .62), ('s10', at('אז', 0) - .05, .60), ('s11', at('הוא') - .05, .78), ('s12', at('אבל', 2) - .05, .60), ('s13', at('אז', 1) - .05, .60), ('s14', at('ואיך') - .05, .62), ('s15', at('הוא', 2) - .05, .40), ('s16', at('מוסיפים') - .05, .55), ('s17', at('רגע', 1) - .05, .60), ('s19', at('אז', 2) - .05, .45)]
END = T(W[-1][1]) + .35
S = [(n, a, (_C[i + 1][1] if i + 1 < len(_C) else END), k) for i, (n, a, k) in enumerate(_C)]
def rel(name, word, n=0): return at(word, n) - next(q[1] for q in S if q[0] == name)
if __name__ == '__main__':
    for q in S: print(q[0], f'{q[1]:.2f}-{q[2]:.2f}  {q[2] - q[1]:.2f}', ' '.join(f'{w}@{T(a) - q[1]:.2f}' for a, b, w in W if q[1] <= T(a) < q[2]))
