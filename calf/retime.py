_W = json.load(open(D + '/words_en.json')); _k = [w[2].strip('.,?!:').lower() for w in _W]
def en(word, k=0): return _W[[i for i, x in enumerate(_k) if x == word][k]][0]
END = _W[-1][1] + .45
_P = [(0, 0), (1.80, en('two') - .06), (3.48, en('and') - .06), (6.36, en('and', 1) - .06), (7.97, en('up', 1) - .06), (10.57, en('but') - .06), (13.18, en('low') - .28), (14.40, en('except') - .06), (16.87, en('so') - .06), (18.37, en('main') - .21), (20.94, en('nerve') - .42), (23.59, en('and', 2) - .06), (28.14, en("don't") - .06), (30.25, en('grab') - .06), (33.75, en('stretches') - .49), (36.10, en("there's") - .06), (40.47, en('over') - .53), (43.90, en('if') - .06), (45.79, en('next') - .22), (HEND, END)]
_h, _e = zip(*_P); assert all(b > a for a, b in zip(_e, _e[1:])), _P
def to_en(t): return float(np.interp(t, _h, _e))
def to_he(t): return float(np.interp(t, _e, _h))
