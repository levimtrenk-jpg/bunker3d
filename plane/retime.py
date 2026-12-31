_W = json.load(open(D + '/words_en.json')); _k = [w[2].strip('.,?!:').lower() for w in _W]
def en(word, k=0): return _W[[i for i, x in enumerate(_k) if x == word][k]][0]
END = _W[-1][1] + .45
_P = [(0, 0), (SC(1.355), en('so') - .06), (SC(3.017), en("let's") - .06), (SC(5.872), en("there's") - .06), (SC(7.02), en("there's", 1) - .06), (SC(8.887), en('behind') - .06), (SC(10.27), en('and') - .06), (SC(12.79), en('then') - .06), (SC(13.86), en('and', 1) - .06), (SC(14.86), en('right') - .06), (SC(16.07), en('but') - .06), (SC(17.69), en('disappear') - .35), (SC(18.97), en('there', 1) - .06), (SC(20.84), en('and', 2) - .06), (SC(22.27), en("doesn't") - .3), (SC(23.97), en('but', 1) - .06), (SC(25.33), en('folded') - .06), (SC(26.74), en('after') - .06), (SC(28.80), en('without') - .06), (SC(31.32), en('and', 3) - .06), (SC(32.82), en('hidden') - .2), (SC(34.04), en('it', len([x for x in _k[:_k.index('push')] if x == 'it']) - 1) - .06), (SC(34.97), en('makes') - .2), (SC(36.21), en('so', 1) - .06), (SC(37.72), en("you'll") - .06), (HEND, END)]
_h, _e = zip(*_P); assert all(b > a for a, b in zip(_e, _e[1:])), _P
def to_en(t): return float(np.interp(t, _h, _e))
def to_he(t): return float(np.interp(t, _e, _h))
