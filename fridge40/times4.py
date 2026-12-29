# fridge v4 cut (30.12): the plank box gets built step by step; every cut sits on a word of the unchanged narration
from times import *
_A = [('w01', 0, .5), ('w02', at('אבל') - .05, .8), ('v03', at('אז') - .05, .6), ('v04', at('עם') - .05, .45), ('v05b', at('אז', 1) - .05, .8), ('w05', at('עם', 1) - .05, .7), ('w06', at('הנוזל') - .05, .75), ('w07', at('אבל', 2) - .05, .55),
      ('v05', at('אז', 2) - .05, .5), ('v07', at('הגז') - .05, .5), ('w08', at('שם', 1) - .05, .5), ('v08', at('צינור', 1) - .05, .8), ('v09', at('אבל', 3) - .05, .55), ('v10', at('אז', 3) - .05, .7), ('v11', at('אבל', 4) - .05, .9), ('v12', at('אז', 4) - .05, .6), ('w13', at('ועכשיו', 1) - .05, .6), ('v13', at('מזל') - .05, .9)]
S = [(n, a, (_A[i + 1][1] if i + 1 < len(_A) else END), k) for i, (n, a, k) in enumerate(_A)]
def rel(name, word, n=0): return at(word, n) - next(q[1] for q in S if q[0] == name)
if __name__ == '__main__':
    for q in S: print(q[0], f'{q[1]:.2f}-{q[2]:.2f}  {q[2] - q[1]:.2f}')
