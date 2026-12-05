import os, sys, subprocess
a,b=int(sys.argv[1]),int(sys.argv[2]); RES=os.environ.get("RES","50"); SMP=os.environ.get("SMP","24"); OD=os.environ.get("OD","frames")
os.makedirs(OD,exist_ok=True)
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from post import old
from PIL import Image
SH=[(0,4.3,1),(4.3,7.6,3),(7.6,99,2)]   # start,end,scene
for f in range(a,b):
    T=f/15.0
    for s,e_,scn in SH:
        if T<e_: break
    l=min(1,(T-s)/(e_-s)); out=os.path.abspath(f"{OD}/f{f:04d}.png")
    env=dict(os.environ,RES=RES,SMP=SMP,OUT=out,SCN=str(scn),CT=str(l))
    r=subprocess.run([sys.executable,"zscene.py"],env=env,capture_output=True,text=True)
    if not os.path.exists(out): print("FAIL",f,r.stdout[-300:],r.stderr[-300:]); sys.exit(1)
    if scn==3: old(Image.open(out).convert("RGB"),f).save(out)
print("done",a,b)
