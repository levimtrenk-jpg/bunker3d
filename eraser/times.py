# shot times. estimated until the voice is recorded; then words.json replaces the estimates
import json, os
_D = [('s1', 2.6), ('s2', 3.4), ('s3', 3.6), ('s4', 3.8), ('s5', 3.6), ('s6', 3.8), ('s7', 3.6), ('s8', 2.8), ('s9', 2.2)]
_STILL = dict(s1=.55, s2=.6, s3=.8, s4=.55, s5=.85, s6=.7, s7=.55, s8=.8, s9=.8)
S = []; _a = 0.0
for n, d in _D: S.append((n, _a, _a + d, _STILL[n])); _a += d
END = _a
def rel(n, w, k=0): return 0.0
