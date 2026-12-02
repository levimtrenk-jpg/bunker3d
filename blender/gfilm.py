"""Shot list for the swallowed-gum short. Frame counts are exact (30 fps)."""
import os, sys, subprocess
FPS = 30
STEP = int(os.environ.get('STEP', '1'))
# (scene number shown to the viewer, shot name, frames, shot key in gum.py)
SEGS = [
 (1,  "s1",    139, "class"),
 (2,  "s2",     56, "slice"),
 (3,  "s3",    124, "stretch"),
 (4,  "s4",    100, "stomach"),
 (5,  "s5",    196, "intestine"),
 (6,  "s6",     71, "numbers"),
 (7,  "s7",    174, "pile"),
 (8,  "s8",    260, "jam"),
 (9,  "s9",    157, "shrug"),
 (10, "s10a",  108, "mud"),
 (10, "s10b",  108, "lapse"),
 (10, "s10c",  162, "dna"),
 (10, "s10d",  115, "split"),
 (11, "s11",   108, "endcard"),
]
def starts():
    out, acc = [], 0
    for sc, n, k, m in SEGS:
        out.append((sc, n, acc, k)); acc += k
    return out, acc
TOTAL = starts()[1]
def locate(f):
    acc = 0
    for sc, n, k, m in SEGS:
        if f < acc + k: return n, m, (f - acc) / max(1, k - 1), acc / FPS
        acc += k
    return SEGS[-1][1], SEGS[-1][3], 1.0, TOTAL / FPS
if __name__ == "__main__":
    f, out, res, smp = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
    name, shot, t, g = locate(f)
    e = dict(os.environ, FRAME=str(f), T=str(t), G=str(g))
    here = os.path.dirname(os.path.abspath(__file__))
    r = subprocess.run([sys.executable, os.path.join(here, "gum.py"), shot, out, res, smp], env=e, capture_output=True, text=True)
    sys.stdout.write("frame %d %s %s\n" % (f, name, "ok" if os.path.exists(out) else "FAIL " + r.stdout[-400:] + r.stderr[-400:]))
