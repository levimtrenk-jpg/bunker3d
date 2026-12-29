# "you invented the fridge" (copy of a viral build video): all shots.   python3 film.py OUTDIR WIDTH SAMPLES JOB/NJOBS "shots" [still]      env STEP FRM LIMIT THR FAST
import os, sys, time, importlib.util
FD = os.path.dirname(os.path.abspath(__file__)); R1 = os.path.dirname(FD); sys.path[:0] = [FD]
import times4 as FT; from times4 import S as TIMES, rel as frel, at as _at
sp = importlib.util.spec_from_file_location('jarfilm', R1 + '/jar/film.py'); JF = importlib.util.module_from_spec(sp); sys.modules['jarfilm'] = JF; sp.loader.exec_module(JF)
G = JF.__dict__; JD = R1 + '/jar'
for q in ('s05.py', 'scenes_b.py', 'scenes_c.py'): exec(compile(open(f'{JD}/{q}').read(), q, 'exec'), G)
G['rel'] = lambda n, w, k=0: frel({'f07': 'w07'}.get(n, n), w, k); G['JD'] = R1 + '/jar'; G['TIMES'] = TIMES; G['FT'] = FT
exec(compile(open(f'{FD}/shots.py').read(), 'shots.py', 'exec'), G)
exec(compile(open(f'{FD}/shots3.py').read(), 'shots3.py', 'exec'), G)
G['at'] = _at; exec(compile(open(f'{FD}/shots4.py').read(), 'shots4.py', 'exec'), G)
if __name__ == '__main__':
    REG, Shot, FPS, look, render = G['REG'], G['Shot'], G['FPS'], G['look'], G['render']
    O, WD, SMP, job, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5].split() or [s[0] for s in TIMES]; still = len(sys.argv) > 6; os.makedirs(O, exist_ok=True); k, n = map(int, job.split('/')); Shot.WD, Shot.SMP = WD, SMP; LIM = float(os.environ.get('LIMIT', 999)); todo = []
    for nm in names:
        nm, *at_ = nm.split('@'); q = next((x for x in TIMES if x[0] == nm), (nm, 0, 4.0, .5)); f0, f1 = round(q[1] * FPS), round(min(q[2], LIM) * FPS)
        if still: u = float(at_[0]) if at_ else q[3]; todo.append((nm, f0 + round((f1 - f0 - 1) * u), f'{nm}{"_" + at_[0] if at_ else ""}.png'))
        else: R_ = [int(x) for x in os.environ.get('FRM', '0-99999').split('-')]; todo += [(nm, f, f'f{f:04d}.png') for f in range(f0, f1) if f % int(os.environ.get('STEP', 1)) == 0 and R_[0] <= f <= R_[1]]
    if still: todo = todo[k::n]
    elif os.environ.get('INTER'): todo = todo[k::n]
    else: q = -(-len(todo) // n); todo = todo[k * q:(k + 1) * q]
    cur = None
    def quick():
        c = look.S.cycles; c.use_light_tree = os.environ.get('LT', '0') == '1'; c.max_bounces = 6; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 5; look.S.render.use_persistent_data = True
    for nm, f, fn in todo:
        if os.path.exists(f'{O}/{fn}') and os.environ.get('SKIP'): continue
        t0 = time.time()
        if nm != cur: SH = REG[nm](); cur = nm; quick() if os.environ.get('FAST') else 0; print(nm, 'built', f'{time.time() - t0:.1f}s', flush=True); t0 = time.time()
        q = next((x for x in TIMES if x[0] == nm), (nm, 0, 4.0, .5)); look.S.render.use_motion_blur = False; SH.frame(f / FPS - q[1], q[2] - q[1]); render(f'{O}/{fn}'); print(nm, f, f'{time.time() - t0:.1f}s', flush=True)
