import os, sys, subprocess
FPS = 30
STEP = int(os.environ.get('STEP', '1'))   # 1 = every frame (final); 2 = draft
# (beat, name, seconds, shot)
SEGS = [
 (1, "wide", 1.4, "wide"), (1, "pencil", 2.0, "pencil"), (2, "holeopen", 1.2, "holeopen"),
 (2, "outside", 3.5, "outside"), (2, "inside", 4.2, "inside"), (3, "dim", 4.2, "dim"),
 (4, "lens", 4.5, "lens"), (5, "plate", 6.2, "plate"), (6, "burn", 6.0, "burn"),
 (7, "shutter", 3.8, "shutter"), (7, "film", 3.6, "film"), (8, "swap", 3.8, "swap"),
 (9, "macro_grid", 4.0, "macro_grid"), (10, "macro_color", 5.3, "macro_color"),
 (11, "shrink", 2.0, "shrink"), (12, "phone", 2.3, "phone"), (12, "end", 2.0, "end"),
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
