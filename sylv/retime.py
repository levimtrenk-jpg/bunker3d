_W = json.load(open(D + '/words_en.json')); _k = [w[2].strip('.,?!:').lower() for w in _W]
def en(word, k=0): return _W[[i for i, x in enumerate(_k) if x == word][k]][0]
END = _W[-1][1] + .45
_P = [(0, 0), (2.15, en('but') - .06), (3.52, en('sylvester', 1) - .06), (5.95, en('about') - .06), (8.15, en('legend') - .06), (9.15, en('dragon') - .35), (10.55, en('that', 1) - .06), (12.30, en('but', 1) - .06), (13.30, en('named') - .05), (14.9, en('pope', 1) - .06), (16.40, en('died') + .10), (17.8, en('december') + .3), (18.45, en('and') - .06), (20.55, en('latin') - .05), (21.25, en('ten') - .05), (22.75, en('because') - .06), (25.7, en('march') - .25), (27.0, en('then') - .06), (29.35, en('and', 2) - .06), (33.35, en('so') - .06), (35.05, en('january') - .10), (35.95, en('and', 3) - .06), (38.0, en('the', len([x for x in _k[:_k.index('germany')] if x == 'the']) - 1) - .06), (38.6, en('stuck')), (41.4, en('so', 1) - .06), (44.6, en('ask') - .06), (HEND, END)]
_h, _e = zip(*_P); assert all(b > a for a, b in zip(_e, _e[1:])), _P
def to_en(t): return float(np.interp(t, _h, _e))
def to_he(t): return float(np.interp(t, _e, _h))
