# placeholder cuts for the stills (name, start, end, key moment); replaced by the word times once the voice is recorded
_D = [('d01', 3.2), ('d02', 3.6), ('d03', 3.6), ('d04', 3.6), ('d05', 4.0), ('d06', 3.8), ('d07', 4.0), ('d08', 4.4), ('d09', 4.4), ('d10', 4.0)]
S, _t = [], 0.0
for _n, _d in _D: S.append((_n, _t, _t + _d, .6)); _t += _d
