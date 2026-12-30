# "achoo": all shots.   python3 film.py OUTDIR WIDTH SAMPLES JOB/NJOBS "shots" [still]      env STEP FRM LIMIT THR INTER
import os, sys, time
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from base import *; import base
for q in ('anatomy.py', 'shots_a.py', 'shots_b.py', 'shots_c.py', 'shots_d.py'):
    if os.path.exists(f'{FD}/{q}'): exec(compile(open(f'{FD}/{q}').read(), q, 'exec'), globals())
if __name__ == '__main__':
    O, WD, SMP, job, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5].split() or [s[0] for s in TIMES]; still = len(sys.argv) > 6; os.makedirs(O, exist_ok=True); k, n = map(int, job.split('/')); Shot.WD, Shot.SMP = WD, SMP; LIM = float(os.environ.get('LIMIT', 999)); todo = []
    for nm in names:
        nm, *at_ = nm.split('@'); q = next(x for x in TIMES if x[0] == nm); f0, f1 = round(q[1] * FPS), round(min(q[2], LIM) * FPS)
        if still: u = float(at_[0]) if at_ else q[3]; todo.append((nm, f0 + round((f1 - f0 - 1) * u), f'{nm}{"_" + at_[0] if at_ else ""}.png'))
        else: R_ = [int(x) for x in os.environ.get('FRM', '0-99999').split('-')]; todo += [(nm, f, f'f{f:04d}.png') for f in range(f0, f1) if f % int(os.environ.get('STEP', 1)) == 0 and R_[0] <= f <= R_[1]]
    todo = todo[k::n]; cur = None
    def quick(sh):
        c = look.S.cycles; c.use_light_tree = False; c.max_bounces = 6; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 4; c.transparent_max_bounces = getattr(sh, 'tb', 32); look.S.render.use_persistent_data = True
    for nm, f, fn in todo:
        if os.path.exists(f'{O}/{fn}') and not still: continue
        t0 = time.time()
        if nm != cur: SH = REG[nm](); cur = nm; quick(SH); print(nm, 'built', f'{time.time() - t0:.1f}s', flush=True); t0 = time.time()
        q = next(x for x in TIMES if x[0] == nm); look.S.render.use_motion_blur = False; SH.frame(max(0.0, f / FPS - q[1]), q[2] - q[1]); render(f'{O}/{fn}'); print(nm, f, f'{time.time() - t0:.1f}s', flush=True)
