# render the 10 s sample frames (12 fps) in parallel: python3 frames.py OUTDIR RES SMP
import os, sys, math, subprocess
from concurrent.futures import ThreadPoolExecutor
OUT, RES, SMP = sys.argv[1], sys.argv[2], sys.argv[3]; FPS = 12
SHOTS = [("1a", 0.0, 2.4, (0.15, 1.0), 0.10), ("1c", 2.4, 4.0, (0.0, 1.6), 0.06), ("2", 4.0, 5.3, (0.5, 0.5), 0.14),
         ("3", 5.3, 8.5, (0.5, 0.5), 0.10), ("12", 8.5, 10.4, (0.5, 0.5), 0.16)]
def ease(x): return x * x * (3 - 2 * x)
jobs = []
STATIC = []
for sh, a, b, (t0, t1), push in SHOTS:
    n = int(round((b - a) * FPS))
    if t0 == t1: STATIC.append((sh, n, push)); continue
    for i in range(n):
        u = i / max(1, n - 1); T = t0 + (t1 - t0) * (ease(u) if sh == "1a" else u)
        jobs.append((sh, i, T, ease(u), push))
os.makedirs(OUT, exist_ok=True)
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def run(j):
    sh, i, T, ct, push = j; f = f"{OUT}/{sh}_{i:03d}.png"
    if os.path.exists(f): return
    env = dict(os.environ, SHOT=sh, T=str(T), RES=RES, SMP=SMP, OUT=f, CAMPUSH=str(push), CAMT=str(ct))
    subprocess.run(["python3", os.path.join(here, "cshot.py")], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=here)
def run_static(j):
    sh, n, push = j
    env = dict(os.environ, SHOT=sh, T="0.5", RES=RES, SMP=SMP, OUT=f"{OUT}/{sh}_%03d.png", FRAMES=str(n), NPUSH=str(push))
    subprocess.run(["python3", os.path.join(here, "cshot.py")], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=here)
with ThreadPoolExecutor(int(os.environ.get("PAR", "4"))) as ex: list(ex.map(run_static, STATIC) if os.environ.get("ONLY") == "static" else ex.map(run, jobs))
print("frames", len(jobs))
