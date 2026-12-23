# Full eye-crust video (Levi 23.12 13:37): every shot, split into render jobs for GitHub Actions + local workers.
# usage: python3 plan3.py OUTDIR G NG [SHOT,SHOT]   -> renders group G of NG (RES/SMP/FAST from env); optional shot filter
import os, sys, math, subprocess
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
# (shot, start s, end s, kind, spec, fps)
#  anim:   spec (first src frame, last src frame)  -> one keyframed scene, rendered every output frame
#  macro:  spec dict of extra env               -> cshot rebuilt per frame with T = 0..1
#  frames: spec (SHOT, CAMK)                    -> cshot static scene, built once, camera keys
#  reuse:  frames already rendered (sample v4)
K11 = "0.04,-1.60,0.03,0.04,-0.10,0.0,100;0.10,-0.78,0.00,0.095,-0.12,-0.012,100"
SIDE5 = "0.72,-0.16,0.07,0.0,-0.045,0.0,50;0.30,-0.165,0.035,0.0,-0.105,0.0,100"
LAYA = "0.084,-0.1404,0.012,0.003,-0.1302,0.003,100;0.078,-0.1402,0.010,0.0,-0.1301,0.002,100;0.073,-0.1400,0.008,-0.003,-0.1300,0.001,100"
LAYB = "0.078,-0.1400,0.000,0.0,-0.1300,-0.006,100;0.078,-0.1402,0.010,0.0,-0.1301,0.002,100;0.077,-0.1403,0.019,0.0,-0.1302,0.010,100"
SHOTS = [("1a", 0.0, 1.2, "macro", dict(SHOT="1a", K1A=1, SMP=40), 30),
         ("yawn", 1.2, 2.5, "reuse", None, 30), ("rub", 2.5, 3.3, "reuse", None, 30),
         ("openeye", 3.3, 5.3, "anim", (1, 60), 30), ("drycheek", 5.3, 8.6, "anim", (1, 99), 30),
         ("glance", 8.6, 10.4, "reuse", None, 30),
         ("day", 10.4, 13.9, "anim", (1, 110), 15),
         ("8d", 13.9, 15.75, "macro", dict(SHOT="8d"), 15),
         ("dive", 15.75, 17.45, "frames", ("side5", SIDE5), 15),
         ("layA", 17.45, 20.0, "frames", ("side6", LAYA), 15),
         ("layB", 20.0, 22.7, "frames", ("side6", LAYB), 15),
         ("dust", 22.7, 26.3, "macro", dict(SHOT="side7t"), 15),
         ("blink", 26.3, 30.0, "macro", dict(SHOT="blink"), 15),
         ("sleepW", 30.0, 33.7, "anim", (1, 112), 15),
         ("sleepC", 33.7, 36.9, "anim", (1, 96), 15),
         ("11", 36.9, 40.8, "macro", dict(SHOT="11", CAMK=K11), 15),
         ("whyday", 40.8, 43.0, "anim", (1, 66), 15),
         ("13t", 43.0, 46.1, "macro", dict(SHOT="13t"), 15),
         ("14t", 46.1, 49.8, "macro", dict(SHOT="14t"), 15),
         ("15t", 49.8, 53.7, "macro", dict(SHOT="15t"), 15),
         ("15b", 53.7, 57.0, "macro", dict(SHOT="15b", CAMPUSH="0.15"), 15),
         ("cry", 57.0, 60.2, "anim", (1, 96), 15),
         ("sleepend", 60.2, 64.6, "anim", (1, 132), 15)]
END = 64.6
K11 = "0.04,-1.60,0.03,0.04,-0.10,0.0,100;0.10,-0.78,0.00,0.095,-0.12,-0.012,100"
K1A = "0.150,-0.300,0.020,0.098,-0.128,-0.012,100;0.140,-0.280,0.014,0.098,-0.128,-0.012,100"
def nframes(sh): s = [x for x in SHOTS if x[0] == sh][0]; return int(round((s[2] - s[1]) * s[5]))
def macro_env(spec, i, n):
    u = i / max(1, n - 1); e = {k: str(v) for k, v in spec.items() if k != "K1A"}
    e["T"] = str(u); e["CAMT"] = str(ease(u))
    if spec.get("K1A"): e["T"] = "0.0"; e["CAMK"] = K1A
    if spec.get("SHOT") == "15b": e["T"] = str(0.15 + 0.85 * u)
    return e
jobs = []
for sh, a, b, kind, spec, fps in SHOTS:
    n = nframes(sh)
    if kind == "anim":
        s0, s1 = spec; src = [s0 + (s1 - s0) * i / max(1, n - 1) for i in range(n)]
        for c in range(0, n, 8): jobs.append(("anim", sh, [(round(src[i], 3), i) for i in range(c, min(n, c + 8))]))
    elif kind == "macro":
        for c in range(0, n, 3): jobs.append(("macro", sh, list(range(c, min(n, c + 3))), n, spec))
    elif kind == "frames":
        for c in range(0, n, 10): jobs.append(("frames", sh, c, min(n, c + 10), n, spec))
jobs.sort(key=lambda j: {"frames": 0, "macro": 1, "anim": 2}[j[0]])
def run(job, out):
    if job[0] == "anim":
        _, sh, pairs = job
        todo = [(f, i) for f, i in pairs if not os.path.exists(f"{out}/{sh}_{i:03d}.png")]
        if not todo: return
        env = dict(os.environ, SHOT=sh, MAP=",".join(f"{f}:{i}" for f, i in todo), OUT=f"{out}/{sh}_%03d.png")
        subprocess.run(["python3", os.path.join(here, "anim.py")], env=env, cwd=here, stdout=subprocess.DEVNULL)
    elif job[0] == "macro":
        _, sh, idx, n, spec = job
        for i in idx:
            o = f"{out}/{sh}_{i:03d}.png"
            if os.path.exists(o): continue
            env = dict(os.environ, OUT=o, **macro_env(spec, i, n))
            subprocess.run(["python3", os.path.join(here, "cshot.py")], env=env, cwd=here, stdout=subprocess.DEVNULL)
    else:
        _, sh, a, b, n, (shot, camk) = job
        if all(os.path.exists(f"{out}/{sh}_{i:03d}.png") for i in range(a, b)): return
        env = dict(os.environ, SHOT=shot, CAMK=camk, FRAMES=str(n), FSTART=str(a), FEND=str(b), OUT=f"{out}/{sh}_%03d.png")
        subprocess.run(["python3", os.path.join(here, "cshot.py")], env=env, cwd=here, stdout=subprocess.DEVNULL)
if __name__ == "__main__":
    out, g, ng = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); os.makedirs(out, exist_ok=True)
    only = sys.argv[4].split(",") if len(sys.argv) > 4 and sys.argv[4] else None
    js = [j for j in jobs if not only or j[1] in only]
    if os.environ.get("SUB"):     # re-split the jobs of some groups (of 24) over NG machines
        sub = [int(x) for x in os.environ["SUB"].split(",")]; js = [j for q in sub for j in js[q::24]]
    mine = js[g::ng]
    print("group", g, "of", ng, "jobs", len(mine), "total", len(js), "frames", sum(nframes(s[0]) for s in SHOTS if s[3] != "reuse"))
    for j in mine: run(j, out)
