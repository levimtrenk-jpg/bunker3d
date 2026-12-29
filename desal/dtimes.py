# cuts from the recorded take (speed x1.08): shots 1-3 follow its real pauses; 4-10 are placeholders until the full film
_D = [('d01', 3.07), ('d02', 4.30), ('d03', 4.73), ('d04', 3.6), ('d05', 4.0), ('d06', 3.8), ('d07', 4.0), ('d08', 4.4), ('d09', 4.4), ('d10', 4.0)]
S, _t = [], 0.0
for _n, _d in _D: S.append((_n, _t, _t + _d, .6)); _t += _d
