import os, sys, subprocess
FPS = 30
STEP = 2   # draft: render every 2nd frame (duplicated at encode); final render uses STEP=1
# (beat, name, seconds, shot)
SEGS = [
 (1, "wide", 1.4, "wide"), (1, "pencil", 2.0, "pencil"), (2, "holeopen", 1.5, "holeopen"),
 (2, "outside", 2.7, "outside"), (2, "inside", 2.3, "inside"), (3, "dim", 4.5, "dim"),
 (4, "lens", 3.4, "lens"), (5, "plate", 5.6, "plate"), (6, "burn", 3.9, "burn"),
 (7, "shutter", 3.7, "shutter"), (7, "film", 3.1, "film"), (8, "swap", 3.3, "swap"),
 (9, "macro_grid", 3.6, "macro_grid"), (10, "macro_color", 3.8, "macro_color"),
 (11, "shrink", 1.8, "shrink"), (12, "phone", 2.4, "phone"), (12, "end", 2.7, "end"),
]
def starts():
    out, acc = [], 0
    for b, n, d, m in SEGS:
        k = int(round(d * FPS)); out.append((b, n, acc, k)); acc += k
    return out, acc
TOTAL = starts()[1]
def locate(f):
    acc = 0
    for b, n, d, m in SEGS:
        k = int(round(d * FPS))
        if f < acc + k: return n, m, (f - acc) / max(1, k - 1), (acc + (f - acc)) / FPS
        acc += k
    return SEGS[-1][1], SEGS[-1][3], 1.0, TOTAL / FPS
if __name__ == "__main__":
    f, out, res, smp = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
    name, shot, t, g = locate(f)
    e = dict(os.environ, FRAME=str(f), T=str(t), G=str(g))
    here = os.path.dirname(os.path.abspath(__file__))
    r = subprocess.run([sys.executable, os.path.join(here, "cam4.py"), shot, out, res, smp], env=e, capture_output=True, text=True)
    sys.stdout.write("frame %d %s %s\n" % (f, name, "ok" if os.path.exists(out) else "FAIL " + r.stdout[-300:] + r.stderr[-300:]))
