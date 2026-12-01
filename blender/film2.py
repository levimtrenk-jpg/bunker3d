import os, sys, subprocess, math
FPS = 20
ease = lambda u: u * u * (3 - 2 * u)
# (name, seconds, mode, env-builder(t))
SEGS = [
 ("wide",   2.0, "film", lambda t: dict(SHOT=0, T=t)),
 ("pencil", 2.4, "film", lambda t: dict(SHOT=1, T=t)),
 ("side",   3.5, "film", lambda t: dict(SHOT=3, T=t, F=1, BL=1)),
 ("image",  1.7, "film", lambda t: dict(SHOT=2, T=0.5 * t, F=ease(min(1, t / 0.9)), BL=10)),
 ("blur",   3.9, "film", lambda t: dict(SHOT=2, T=0.5 + 0.5 * t, F=1, BL=10)),
 ("lens",   1.7, "film", lambda t: dict(SHOT=4, T=0.5 * t, F=1, BL=10, LENS=ease(t))),
 ("sharp",  3.2, "film", lambda t: dict(SHOT=4, T=0.5 + 0.5 * t, F=1, BL=max(1.0, 10 - 9 * ease(t)), LENS=1)),
 ("plate",  8.4, "film", lambda t: dict(SHOT=5, T=t, F=ease(t), BL=2, SEPIA=1)),
 ("shutter",5.8, "f_shutter", lambda t: dict(T=t)),
 ("sensor", 5.8, "s3", lambda t: dict(TT=t, COLORF=0, FOCUS=1.6, CAMS="0.55,-2.05,0.82|0.15,-1.0,0.35|0,0.05,0.02|0,0.1,0.02")),
 ("colour", 3.6, "s3", lambda t: dict(TT=t, COLORF=ease(t), FOCUS=1.9, CAMS="0.15,-1.0,0.35|0.0,-0.7,0.25|0,0.1,0.02|0,0.1,0.02")),
 ("phone",  4.0, "s4", lambda t: dict(TT=t, FOCUS=1.0, CAMS="-0.555,-1.67,0.085|-0.1,-2.9,0.6|-0.604,-1.337,0.012|-0.6,-1.4,0.0")),
]
TOTAL = sum(int(round(d * FPS)) for _, d, _, _ in SEGS)
def locate(f):
    for name, d, mode, fn in SEGS:
        n = int(round(d * FPS))
        if f < n:
            return name, mode, fn(f / max(1, n - 1))
        f -= n
    return SEGS[-1][0], SEGS[-1][2], SEGS[-1][3](1.0)
if __name__ == "__main__":
    f, out, res, smp = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
    name, mode, env = locate(f)
    e = dict(os.environ, FRAME=str(f), **{k: str(v) for k, v in env.items()})
    here = os.path.dirname(os.path.abspath(__file__))
    r = subprocess.run([sys.executable, os.path.join(here, "cam_scene.py"), mode, out, res, smp], env=e, capture_output=True, text=True)
    sys.stdout.write("frame %d %s %s\n" % (f, name, "ok" if os.path.exists(out) else "FAIL " + r.stdout[-300:] + r.stderr[-300:]))
