"""usage: cloop.py OUTDIR RES SMP F1 F2 ... -- renders many frames in ONE Blender process (saves per-frame startup/import)."""
import sys, os
outd, res, smp = sys.argv[1], sys.argv[2], sys.argv[3]; frames = sys.argv[4:]
here = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(here, "cscene3.py")).read()
for F in frames:
    out = os.path.join(outd, "f_%04d.png" % int(F))
    sys.argv = ["cscene3.py", F, out, res, smp]
    exec(compile(src, os.path.join(here, "cscene3.py"), "exec"), {"__file__": os.path.join(here, "cscene3.py"), "__name__": "__main__"})
    if not os.path.exists(out): print("MISSING", F); sys.exit(1)
    print("done", F, flush=True)
