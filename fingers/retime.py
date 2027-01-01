_W = json.load(open(D + '/words_en.json')); _k = [w[2].strip('.,?!:').lower() for w in _W]
def en(word, k=0): return _W[[i for i, x in enumerate(_k) if x == word][k]][0]
END = _W[-1][1] + .45
_P = [(0, 0), (1.72, en("they're") - .06), (3.30, en('most') - .06), (6.72, en('but') - .06), (8.58, en('because') - .06), (11.65, en('even') - .06), (13.80, en('so') - .06), (15.98, en('brain') - .38), (17.05, en('squeezes') - .22), (19.0, en('and', 1) - .06), (21.55, en('and', 3) - .06), (25.08, en('exactly') - .06), (26.66, en('and', 5) - .10), (27.52, en('so', 1) - .06), (30.55, en('with') - .06), (32.67, en('and', 6) - .06), (35.08, en('the', len([x for x in _k[:_k.index('help')] if x == 'the']) - 1) - .06), (37.34, en('because', 1) - .06), (39.27, en('so', 2) - .06), (41.45, en('like') - .06), (42.98, en('so', 3) - .06), (45.41, en('switched') - .26), (HEND, END)]
_h, _e = zip(*_P); assert all(b > a for a, b in zip(_e, _e[1:])), _P
def to_en(t): return float(np.interp(t, _h, _e))
def to_he(t): return float(np.interp(t, _e, _h))
