# 10 s sample: shots, their source time, and an even split over render jobs.  python3 plan.py OUT G NG
import os, sys, subprocess; D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from vo import N
B = [0.0, N(0.90), N(2.24), N(4.44), N(5.62), N(9.42), N(11.42) + 0.42]; B = [round(b * 30) / 30 for b in B]
#        shot, start, end, source start, source end, cost per frame
SHOTS = [("head", B[0], B[1], 0.0, 0.86, 28), ("hook", B[1], B[2], 0.10, 1.6, 40), ("shirt", B[2], B[3], 0.25, 2.35, 24), ("fabric", B[3], B[4], 0.0, 1.15, 12), ("lift", B[4], B[5], 0.0, 3.6, 28), ("eat", B[5], B[6], 0.0, 2.3, 42), ("lens", 0, 1.6, 0.0, 1.6, 28)]
END = B[6]
def nf(s): return int(round((s[2] - s[1]) * 30))
def jobs(ng):
    only = [x for x in os.environ.get('ONLY', '').split(',') if x]; J = [(s, i, s[5]) for s in SHOTS if not only or s[0] in only for i in range(nf(s))]; tot = sum(j[2] for j in J) + 0.0; g = []; acc = 0
    for s, i, c in J: g.append((min(ng - 1, int(acc / tot * ng)), s, i)); acc += c
    return g
if __name__ == "__main__":
    out, G, NG = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); mine = [(s, i) for g, s, i in jobs(NG) if g == G]
    for s in SHOTS:
        ix = [i for t, i in mine if t is s]
        if not ix: continue
        env = dict(os.environ, SHOT=s[0], FR=f"{min(ix)}:{max(ix) + 1}", TA=str(s[3]), TS=str((s[4] - s[3]) / (s[2] - s[1])), OUT=out)
        subprocess.check_call([sys.executable, f"{D}/{'scenes_h' if s[0] in ('head', 'shirt', 'lift', 'wash') else 'scenes'}.py"], env=env)
