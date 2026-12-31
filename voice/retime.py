_W = json.load(open(D + '/words_en.json')); _k = [w[2].strip('.,?!:').lower() for w in _W]
def en(word, k=0): return _W[[i for i, x in enumerate(_k) if x == word][k]][0] - .06
END = _W[-1][1] + .45
_T = [q[1] for q in json.load(open(D + '/shots.json'))]; _P = list(zip(_T, [0, en('then'), en('and'), en('wait'), en('and', 1), en('because'), en('once'), en('and', 2), en('bones') - .24, en('ear') + .02, en('boosts'), en('so', 1), en('in'), en('so', 2), en('and', 5)])) + [(HEND, END)]
_h, _e = zip(*_P); assert all(b > a for a, b in zip(_e, _e[1:])), _P
def to_en(t): return float(np.interp(t, _h, _e))
def to_he(t): return float(np.interp(t, _e, _h))
