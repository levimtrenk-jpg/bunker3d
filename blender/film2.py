import os, sys, subprocess, math
FPS = 30
STEP = 2   # draft: render every 2nd frame, duplicate in encode (final render uses STEP=1)
ease = lambda u: u * u * (3 - 2 * u)
S3 = lambda cams, focus, t, cf=0: dict(TT=t, COLORF=cf, FOCUS=focus, CAMS=cams)
# (beat, name, seconds, mode, env(t))
SEGS = [
 (0, "hook1", 0.35, "s3", lambda t: S3("0.2,-0.9,0.3|0.15,-0.8,0.25|0,0.05,0.02|0,0.1,0.02", 0.9, t, 1)),
 (0, "hook2", 0.35, "f_shutter", lambda t: dict(T=0.19, CAMV=0, UL=0.5)),
 (0, "hook3", 0.35, "film", lambda t: dict(SHOT=3, T=0.5, F=1, BL=1)),
 (1, "wide",   2.0, "film", lambda t: dict(SHOT=0, T=t)),
 (1, "pencil", 2.4, "film", lambda t: dict(SHOT=1, T=t)),
 (2, "side",   3.5, "film", lambda t: dict(SHOT=3, T=t, F=1, BL=1)),
 (2, "image",  1.7, "film", lambda t: dict(SHOT=2, T=0.5 * t, F=ease(min(1, t / 0.9)), BL=10)),
 (3, "blur",   3.9, "film", lambda t: dict(SHOT=2, T=0.5 + 0.5 * t, F=1, BL=10)),
 (3, "lens",   1.7, "film", lambda t: dict(SHOT=4, T=0.5 * t, F=1, BL=10, LENS=ease(t))),
 (4, "sharp",  3.2, "film", lambda t: dict(SHOT=4, T=0.5 + 0.5 * t, F=1, BL=max(1.0, 10 - 9 * ease(t)), LENS=1)),
 (5, "plateA", 2.8, "film", lambda t: dict(SHOT=5, T=t / 3, F=ease(t / 3), BL=2, SEPIA=1, CAMV=0, UL=t)),
 (5, "plateB", 2.8, "film", lambda t: dict(SHOT=5, T=(1 + t) / 3, F=ease((1 + t) / 3), BL=2, SEPIA=1, CAMV=1, UL=t)),
 (5, "plateC", 2.8, "film", lambda t: dict(SHOT=5, T=(2 + t) / 3, F=ease((2 + t) / 3), BL=2, SEPIA=1, CAMV=2, UL=t)),
 (6, "shutA", 2.9, "f_shutter", lambda t: dict(T=t / 2, CAMV=0, UL=t)),
 (6, "shutB", 2.9, "f_shutter", lambda t: dict(T=(1 + t) / 2, CAMV=1, UL=t)),
 (7, "senA",  2.9, "s3", lambda t: S3("0.9,-2.3,1.3|0.55,-1.5,0.7|0,0.1,0.02|0,0.1,0.02", 1.8, t, 0)),
 (7, "senB",  2.9, "s3", lambda t: S3("0.35,-1.0,0.35|0.15,-0.75,0.22|0,0.05,0.02|0,0.1,0.02", 0.95, (1 + t) / 2 * 0 + t, 0)),
 (8, "colA",  1.8, "s3", lambda t: S3("0.15,-0.9,0.30|0.40,-0.9,0.28|0,0.1,0.02|0,0.1,0.02", 0.95, t, ease(t / 2))),
 (8, "colB",  1.8, "s3", lambda t: S3("-0.20,-0.70,0.25|0.0,-0.55,0.2|0,0.1,0.02|0,0.1,0.02", 0.75, t, ease(0.5 + t / 2))),
 (9, "phone", 4.0, "s4", lambda t: dict(TT=t, FOCUS=0.5, CAMS="-0.555,-1.67,0.085|-0.30,-2.0,0.30|-0.604,-1.337,0.012|-0.5,-1.4,0.02")),
]
def starts():
    out, acc = [], 0
    for b, n, d, m, fn in SEGS:
        k = int(round(d * FPS)); out.append((b, n, acc, k)); acc += k
    return out, acc
TOTAL = starts()[1]
def locate(f):
    for b, name, d, mode, fn in SEGS:
        n = int(round(d * FPS))
        if f < n:
            return name, mode, fn(f / max(1, n - 1))
        f -= n
    b, name, d, mode, fn = SEGS[-1]
    return name, mode, fn(1.0)
if __name__ == "__main__":
    f, out, res, smp = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
    name, mode, env = locate(f)
    e = dict(os.environ, FRAME=str(f), **{k: str(v) for k, v in env.items()})
    here = os.path.dirname(os.path.abspath(__file__))
    r = subprocess.run([sys.executable, os.path.join(here, "cam_scene.py"), mode, out, res, smp], env=e, capture_output=True, text=True)
    sys.stdout.write("frame %d %s %s\n" % (f, name, "ok" if os.path.exists(out) else "FAIL " + r.stdout[-300:] + r.stderr[-300:]))
