# the whole film: shots on the film clock (seconds), source time, camera variant, cost.  python3 plan_full.py OUT G NG      env ONLY=tags STEP=8 (motion preview)
import os, sys, json, subprocess; D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
SPL, INS = 22.38, 2.30; T = lambda v: v + (INS if v > SPL else 0); r_ = lambda v: round(v * 30) / 30
K = dict(trialA=[[0.2, [-6.0, -12.5, 4.6], [.8, 1, 1.4], 50, 4.5, [.3, -1.2, 1.9]], [1.9, [-2.4, -7.6, 3.6], [.5, .6, 1.5], 52, 4.5, [.2, -1.2, 1.9]]],
    trialB=[[2.2, [6.2, -9.8, 5.6], [3.2, 1.4, .5], 34, 5.0, [3.0, -.8, .6]], [4.1, [5.0, -5.8, 3.0], [3.0, 1.2, .6], 34, 5.0, [3.2, -.6, .7]]],          # other angles of a scene: [t, camera, aim, lens, f, focus]
    glandc=[[0, [6.4, -15.0, -1.4], [3.4, 0, -4.2], 40, 4.5, [2.6, 0, -4.4]], [1.3, [5.4, -11.5, 2.6], [2.6, .2, -.8], 40, 4.5, [1.8, -.2, -1.0]], [2.1, [4.9, -8.6, 4.4], [2.7, .9, .7], 38, 4.5, [2.6, .3, .9]]],
    splitr=[[0, [2.2, -11.0, 7.2], [2.2, 1.6, .6], 34, 5.6, [2.0, -.6, .5]], [2.6, [3.4, -7.0, 4.6], [3.2, 1.0, .5], 34, 5.0, [3.2, -1.0, .6]], [5.8, [4.3, -6.35, 3.9], [3.0, 1.2, .5], 34, 5.0, [3.2, -.8, .6]]],
    flake=[[0, [1.2, -7.2, 5.4], [.7, .3, 1.5], 55, 4.0, [.3, -1.2, 1.9]], [3.0, [2.6, -19.5, 12.6], [.9, 1.2, .9], 47, 5.0, [.3, -.6, 1.6]]],
    layersr=[[0, [2.6, -13.0, 7.0], [4.0, .5, 6.6], 38, 5.0, [4.0, -.9, 6.8]], [2.9, [3.6, -12.0, 13.2], [4.4, .6, 10.8], 38, 5.0, [4.4, -.7, 11.2]]],
    washc=[[1.4, [-.40, -.62, 1.98], [-.02, -.02, 1.80], 50, 3.6, [-.05, -.08, 1.82]], [4.0, [-.26, -.60, 1.96], [-.02, -.02, 1.79], 50, 3.6, [-.05, -.08, 1.82]]],
    headout=[[0, [.123, -.258, 1.979], [.032, -.087, 1.82], 45, 4.0, [.032, -.087, 1.82]], [1.1, [.222, -.442, 2.15], [.02, -.087, 1.79], 45, 8.0, [.032, -.087, 1.82]], [3.0, [.44, -.70, 2.03], [.045, -.08, 1.755], 46, 11.0, [.03, -.13, 1.79]]])
_ = [  # tag, scene, local end, src start, src end, cost
    ("head", "head", .8667, 0, .86, 60), ("hook", "hook", 2.1333, .10, 1.6, 62), ("shirt", "shirt", 4.2333, .25, 2.35, 60), ("fabric", "fabric", 5.3667, 0, 1.15, 40), ("lift", "lift", 8.7333, 0, 3.6, 120), ("eat", "eat", 10.80, 0, 2.2, 57),
    ("gland", "gland", 13.27, 0, 2.9, 57), ("glandc", "gland", 15.14, 2.0, 4.0, 60), ("acid", "acid", 17.63, 0, 2.3, 109), ("split", "split", 19.67, 0, 1.9, 109), ("splitr", "split", 22.50 + INS, 1.9, 6.95, 150),
    ("layersr", "layers", 25.22 + INS, 0, 2.75, 91), ("layers", "layers", 28.72 + INS, .6, 4.0, 47), ("clump", "clump", 32.08 + INS, 0, 3.4, 130), ("flake", "flake", 35.18 + INS, 0, 3.0, 70), ("wash", "wash", 37.84 + INS, 0, 2.6, 78), ("washc", "wash", 39.98 + INS, 1.5, 3.8, 80),
    ("rinse", "rinse", 41.44 + INS, .3, 1.8, 170), ("less", "less", 43.55 + INS, 0, 2.1, 157), ("home", "home", 46.70 + INS, 0, 3.6, 157), ("headout", "head", 49.05 + INS, .35, 2.8, 54)]
SHOTS, a = [], 0.0
for tag, sc, e, s0, s1, c in _: b = r_(e); SHOTS.append((tag, a, b, s0, s1, c, sc)); a = b
END = a; LENS = ("lens", 0, 1.6, 0.0, 1.6, 20, "lens"); EXTRA = [LENS, ("trialA", 0, 1.6333, 0.2, 1.9, 60, "flake"), ("trialB", 0, 1.8333, 2.2, 4.1, 140, "split")]; STEP = int(os.environ.get("STEP", "1"))
if "splitr" in K: K["splitr"] = [[k[0] * .88 + 1.9] + k[1:] for k in K["splitr"]]
K["glandc"] = [[k[0] * .95 + 2.0] + k[1:] for k in K["glandc"]]; K["headout"] = [[k[0] * .8 + .35] + k[1:] for k in K["headout"]]
nf = lambda s: int(round((s[2] - s[1]) * 30))
def WIN(s):          # env WIN=a:b only these frames of every shot (test windows)
    w = os.environ.get("WIN", ""); a, b = map(int, w.split(":")) if w else (0, 9999); return a, min(b, nf(s))
def jobs(ng):
    if os.environ.get("GROUPS20", ""):          # only the frames of these shards of the 20-way split, split again
        want = {int(x) for x in os.environ["GROUPS20"].split(",")}; gs = os.environ.pop("GROUPS20"); J = [(s, i, s[5]) for g, s, i in jobs(20) if g in want]; os.environ["GROUPS20"] = gs; tot = sum(j[2] for j in J); out, acc = [], 0
        for s, i, c in J: out.append((min(ng - 1, int(acc / tot * ng)), s, i)); acc += c
        return out
    only = [x for x in os.environ.get("ONLY", "").split(",") if x]; J = [(s, i, s[5]) for s in SHOTS + EXTRA if not only or s[0] in only for i in range(*WIN(s), STEP)]; tot = sum(j[2] for j in J); out, acc = [], 0
    for s, i, c in J: out.append((min(ng - 1, int(acc / tot * ng)), s, i)); acc += c
    return out
if __name__ == "__main__":
    if len(sys.argv) < 2: [print(f"{s[0]:8} {s[1]:6.2f} {s[2]:6.2f} n={nf(s):4} speed={(s[4] - s[3]) / (s[2] - s[1]):.2f}") for s in SHOTS]; print(END, sum(map(nf, SHOTS)), sum(nf(s) * s[5] for s in SHOTS) / 3600, "h"); sys.exit()
    out, G, NG = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); mine = [(s, i) for g, s, i in jobs(NG) if g == G]
    for s in SHOTS + EXTRA:
        ix = [i for t, i in mine if t is s]
        if not ix: continue
        env = dict(os.environ, SHOT=s[6], TAG=s[0], FR=f"{min(ix)}:{max(ix) + 1}:{STEP}", TA=str(s[3]), TS=str((s[4] - s[3]) / (s[2] - s[1])), OUT=out)
        if s[6] in ('head', 'shirt', 'lift', 'wash', 'rinse'): env.setdefault("LTREE", "0")          # same noise, faster
        if s[0] == "lift": env["RES"] = str(round(int(env.get("RES", "40")) * 1.06))          # the compose crops this shot by 6%, so it is rendered 6% bigger
        if s[0] in K: env["CAMK"] = json.dumps(K[s[0]])
        subprocess.call([sys.executable, f"{D}/{'scenes_h' if s[6] in ('head', 'shirt', 'lift', 'wash') else 'scenes2' if s[6] in ('gland', 'acid', 'split', 'layers', 'clump', 'flake', 'rinse', 'home', 'less') else 'scenes'}.py"], env=env)
