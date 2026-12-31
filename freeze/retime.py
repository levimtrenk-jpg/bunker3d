_W = json.load(open(D + '/words_en.json')); _k = [w[2].strip('.,?!:').lower() for w in _W]
def en(word, k=0): return _W[[i for i, x in enumerate(_k) if x == word][k]][0]
END = _W[-1][1] + .45
_P = [(0, 0), (1.97, en('and') - .06), (3.51, en('one') - .06), (5.48, en('like') - .06), (7.87, en('except') - .06), (10.05, en('it') - .06), (11.50, en('it', 1) - .06), (13.26, en('the', 1) - .06), (14.40, en('the', 2) - .06), (16.10, en('and', 2) - .06), (17.97, en('so') - .06), (20.31, en('because') - .06), (24.17, en('brain', 2) - .32), (27.49, en('at', 2) - .06), (31.32, en('and', 6) - .06), (34.66, en('press') - .06), (37.49, en('next') - .22), (39.78, en('just', 1) - .06), (HEND, END)]
_h, _e = zip(*_P); assert all(b > a for a, b in zip(_e, _e[1:])), _P
def to_en(t): return float(np.interp(t, _h, _e))
def to_he(t): return float(np.interp(t, _e, _h))
