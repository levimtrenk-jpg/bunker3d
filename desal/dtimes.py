# cuts from the recorded take (speed x1.08): shots 1-3 follow its real pauses; 4-10 follow lines 4-10 (d05 also holds the 2.2 s follow card)
_D = [('d01', 3.07), ('d02', 4.30), ('d03', 4.73), ('d04', 4.06), ('d05', 8.54), ('d06', 4.63), ('d07', 6.02), ('d08', 6.76), ('d09', 5.93), ('d10', 6.08)]
S, _t = [], 0.0
for _n, _d in _D: S.append((_n, _t, _t + _d, .6)); _t += _d
