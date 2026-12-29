# clock of the sneeze film: HEAD seconds of the sneeze itself, then the narration; the follow card stands between "the pressure rises" and "and out they shoot"
import json, os
W = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/words.json')); HEAD = 1.80; SPL = 20.40; INS = 2.05; TB = .86
T = lambda v: v + HEAD + (INS if v > SPL else 0)
def at(word, n=0): return T([a for a, b, w in W if w.strip('.,?!:') == word][n])
CIN = T(20.20) + .02; END = T(W[-1][1]) + .30
_A = [('b01', 0, .55), ('b02', at('השמש') - .05, .6), ('b03', at('בדרך') - .05, .75), ('b04', at('עצב') - .05, .8), ('b05', at('אבל') - .05, .6), ('b06', at('כנראה') - .05, .7), ('b07', at('והמוח') - .05, .7), ('b08', at('ואז') - .05, .8), ('b09', at('הגרון') - .05, .35),
      ('b10', at('ונורות') - .10, .6), ('b11', at('במהירות') - .05, .6), ('b12', at('לכן') - .05, .8), ('b13', at('שלושים') - .05, .8), ('b14', at('וקרע') - .05, .7), ('b15', at('ולתופעה') - .05, .97)]
S = [(n, a, (_A[i + 1][1] if i + 1 < len(_A) else END), k) for i, (n, a, k) in enumerate(_A)]
def rel(name, word, n=0): return at(word, n) - next(q[1] for q in S if q[0] == name)
if __name__ == '__main__':
    for q in S: print(q[0], f'{q[1]:.2f}-{q[2]:.2f}  {q[2] - q[1]:.2f}')
    print('card', CIN, 'end', END)
