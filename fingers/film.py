# why do fingers wrinkle in water.  python3 film.py OUT WIDTH SAMPLES JOB/N "shots" [still]
import os, sys, math, json, importlib.util; D9 = os.path.dirname(os.path.abspath(__file__)); R9 = os.path.dirname(D9)
_s = importlib.util.spec_from_file_location('marb', R9 + '/marble/film.py'); MB = importlib.util.module_from_spec(_s); sys.modules['marb'] = MB; _s.loader.exec_module(MB)
_D = D9; globals().update({k: v for k, v in vars(MB).items() if not k.startswith('__')}); D9 = _D; R9 = os.path.dirname(D9); REG.clear()
sys.path.insert(0, D9); import hand as HN
Hand9 = HN.setup(globals())
SHOTS = [('t1', 0, 1, .5), ('t2', 1, 2, .5)]
@shot
class t1(Set):
    def build(s): s.table(); s.h = Hand9(d=(0, 0, 1), n=(0, -1, 0)); area((-4, -14, 10), (0, 0, 6), 6, 900, (1, .9, .8)); s.h.wrinkle(1)
    def frame(s, t, d): s.h.put(Matrix.Translation((0, 0, 7))); take([(0, (V(0, -30, 12), V(0, 0, 10), 40), (V(0, -30, 12), V(0, 0, 10), 40))], t, d, 11)
@shot
class t2(t1):
    def frame(s, t, d): p = s.h.tip('middle') + V(0, 0, 7); s.h.put(Matrix.Translation((0, 0, 7))); take([(0, (V(p[0] - 2, -13, p[2] + 1), V(p[0], p[1], p[2] - .3), 60), (V(p[0] - 2, -13, p[2] + 1), V(p[0], p[1], p[2] - .3), 60))], t, d, 16)
SY.SHOTS[:] = SHOTS
if __name__ == '__main__':
    src = open(R9 + '/sylv/film.py').read(); exec(compile(src[src.index("    O, WD, SMP, job"):].replace('\n    ', '\n')[4:], 'main', 'exec'))
