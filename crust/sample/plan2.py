# 10 s sample v3 (Levi 23.12 11:05: real action, not zoom): the frame plan, split into groups for GitHub Actions or local runs.
# usage: python3 plan2.py OUTDIR G NG   -> renders group G of NG (RES/SMP/FAST from env)
import os, sys, math, subprocess
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
K = {}
for line in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "camkeys.sh")):
    if "=" in line: k, v = line.strip().split("=", 1); K[k] = v.strip("'")
def ease(x): return x * x * (3 - 2 * x)
# (shot, start s, end s, kind, frames)  anim = one keyframed scene (30 fps, every frame); macro = cshot rebuild per frame
SHOTS = [("1a", 0.0, 1.3, "macro", 20), ("yawn", 1.3, 2.9, "anim", list(range(1, 49))), ("openeye", 2.9, 4.4, "anim", list(range(1, 46))),
         ("rub", 4.4, 5.3, "anim", list(range(6, 33))), ("dry", 5.3, 8.5, "macro", 38), ("12", 8.5, 10.4, "macro", 23)]
def macro_env(sh, i, n):
    u = i / max(1, n - 1)
    if sh == "1a": return dict(SHOT="1a", T="0.0", CAMT=str(ease(u)), CAMK=K["K1A"])
    if sh == "dry": return dict(SHOT="dry", T=str(u), CAMT="0.5", CAMK="")
    if sh == "12":   # the eye glances to the side and back ("the weird part")
        lx = -8 + 26 * math.sin(math.pi * min(1, u / 0.8)) ** 2
        return dict(SHOT="12", T="0.5", CAMT=str(ease(u)), CAMK=K["K12"], LOOKX=str(lx), LOOKY=str(3 * math.sin(math.pi * u)))
jobs = []
for sh, a, b, kind, fr in SHOTS:
    if kind == "anim":
        for c in range(0, len(fr), 8): jobs.append(("anim", sh, fr[c:c + 8]))
    else:
        for c in range(0, fr, 3): jobs.append(("macro", sh, list(range(c, min(fr, c + 3))), fr))
def run(job, out):
    if job[0] == "anim":
        _, sh, frs = job; base = SHOTS[[s[0] for s in SHOTS].index(sh)][4][0]
        todo = [f for f in frs if not os.path.exists(f"{out}/{sh}_{f - base:03d}.png")]
        if not todo: return
        tmp = f"{out}/_{sh}_raw_%03d.png"
        env = dict(os.environ, SHOT=sh, ONLY=",".join(map(str, todo)), OUT=tmp)
        subprocess.run(["python3", os.path.join(here, "anim.py")], env=env, cwd=here)
        for f in todo:
            if os.path.exists(tmp % f): os.replace(tmp % f, f"{out}/{sh}_{f - base:03d}.png")
    else:
        _, sh, idx, n = job
        for i in idx:
            o = f"{out}/{sh}_{i:03d}.png"
            if os.path.exists(o): continue
            env = dict(os.environ, OUT=o, **macro_env(sh, i, n))
            subprocess.run(["python3", os.path.join(here, "cshot.py")], env=env, cwd=here, stdout=subprocess.DEVNULL)
if __name__ == "__main__":
    out, g, ng = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); os.makedirs(out, exist_ok=True)
    mine = jobs[g::ng]
    print("group", g, "of", ng, "jobs", len(mine), "total", len(jobs))
    for j in mine: run(j, out)
