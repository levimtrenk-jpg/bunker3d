# render the 10 s sample frames in parallel: python3 frames.py OUTDIR RES SMP
# per shot: (shot, start, end, fps, T range, camera keys, dynamic). Dynamic shots rebuild per frame (lids/hand move),
# static shots build once and only the camera moves (FRAMES mode in cshot.py).
import os, sys, subprocess
from concurrent.futures import ThreadPoolExecutor
OUT, RES, SMP = sys.argv[1], sys.argv[2], sys.argv[3]
K = {}
for line in open("/tmp/camkeys.sh"):
    if "=" in line: k, v = line.strip().split("=", 1); K[k] = v.strip("'")
SHOTS = [("1a", 0.0, 1.5, 15, (0.0, 0.0), K["K1A"], True), ("1b", 1.5, 2.6, 12, (0.0, 1.0), "", True),
         ("1c", 2.6, 4.0, 12, (0.0, 1.0), "", True),
         ("2", 4.0, 5.3, 12, (0.5, 0.5), K["K2"], False), ("3h", 5.3, 8.5, 12, (1.0, 1.0), "", True),
         ("12", 8.5, 10.4, 12, (0.5, 0.5), K["K12"], False)]
def ease(x): return x * x * (3 - 2 * x)
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(OUT, exist_ok=True)
dyn, sta = [], []
for sh, a, b, fps, (t0, t1), keys, d in SHOTS:
    n = int(round((b - a) * fps))
    if not d:
        for f0 in range(0, n, 8): sta.append((sh, n, keys, f0, min(n, f0 + 8)))
        continue
    for i in range(n):
        u = i / max(1, n - 1)
        if sh == "1a":      # hold on the crust macro, slow push (lids stay shut)
            cu = ease(u); T = 0.0
        elif sh == "1b":    # her real face: the eyes open after a beat
            cu = u; T = ease(min(1, max(0, (u - 0.25) / 0.65)))
        else: cu = u; T = t0 + (t1 - t0) * u
        dyn.append((sh, i, T, cu, keys))
def run(j):
    sh, i, T, cu, keys = j; f = f"{OUT}/{sh}_{i:03d}.png"
    if os.path.exists(f): return
    env = dict(os.environ, SHOT=sh, T=str(T), RES=RES, SMP=SMP, OUT=f, CAMT=str(cu), CAMK=keys)
    subprocess.run(["python3", os.path.join(here, "cshot.py")], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=here)
def run_static(j):
    sh, n, keys, f0, f1 = j
    env = dict(os.environ, SHOT=sh, T="0.5", RES=RES, SMP=SMP, OUT=f"{OUT}/{sh}_%03d.png", FRAMES=str(n), CAMK=keys, FSTART=str(f0), FEND=str(f1))
    subprocess.run(["python3", os.path.join(here, "cshot.py")], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=here)
with ThreadPoolExecutor(int(os.environ.get("PAR", "4"))) as ex:
    fs = [ex.submit(run_static, j) for j in sta] + [ex.submit(run, j) for j in dyn]
    for f in fs: f.result()
print("frames", len(dyn), len(sta))
