_W = json.load(open(D + '/words_en.json')); _k = [w[2].strip('.,?!:').lower() for w in _W]
def en(word, k=0): return _W[[i for i, x in enumerate(_k) if x == word][k]][0]
END = _W[-1][1] + .45
_P = [(0, 0), (2.47, en('but') - .06), (5.95, en('so') - .06), (7.85, en('it', 1) - .06), (9.97, en("they're") - .06), (11.44, en('more') - .1), (12.98, en('and', 1) - .06), (14.38, en('until') - .06), (16.19, en('it', 2) - .06), (18.41, en('but', 1) - .06), (20.04, en('and', 2) - .06), (23.11, en('thin') - .1), (27.28, en('like', 2) - .06), (29.16, en('but', 2) - .06), (31.42, en('so', 1) - .06), (34.02, en('into', 2) - .06), (35.32, en('each') - .06), (37.92, en('that') - .06), (39.62, en('rolls') - .38), (42.33, en('until', 1) - .06), (43.52, en('one', 1) - .06), (47.23, en('so', 2) - .06), (49.86, en('was') - .75), (HEND, END)]
_h, _e = zip(*_P); assert all(b > a for a, b in zip(_e, _e[1:])), _P
def to_en(t): return float(np.interp(t, _h, _e))
def to_he(t): return float(np.interp(t, _e, _h))
