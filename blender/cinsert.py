"""usage: cinsert.py OLD_DIR NEW_DIR OUT.mp4 — old frames (30fps timeline, even frames) + inserted scene frames (466..598 even)."""
import sys, os, json, subprocess
import numpy as np
from PIL import Image
import ccompose as C, cfilm
od,nd,out=sys.argv[1],sys.argv[2],sys.argv[3]; W,H=C.W,C.H
pr=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","%dx%d"%(W,H),"-r",str(C.FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","17","-pix_fmt","yuv420p","-movflags","+faststart",out],stdin=subprocess.PIPE)
def pick(f):
    if f<465:
        g=f//2*2; q=os.path.join(nd,"f_%04d.png"%g)
        return (q if os.path.exists(q) else os.path.join(od,"f_%04d.png"%g)), f/30.0
    if f<600:
        g=f//2*2; return os.path.join(od if g<=464 else nd,"f_%04d.png"%g), (f/30.0 if g<=464 else -1.0)
    of=f-135; g=min((of+1)//2*2,1582); return os.path.join(od,"f_%04d.png"%g), of/30.0
for f in range(cfilm.FRAMES):
    p,to=pick(f); meta=json.load(open(p.replace(".png",".json")))
    base=Image.open(p).convert("RGB").resize((W,H),Image.LANCZOS)
    arr=C.grade(np.asarray(base,dtype=np.float32)); base=Image.fromarray(arr.astype(np.uint8)).convert("RGBA")
    base.alpha_composite(C.overlay(f,meta,to if to>=0 or f>=465 else None)); pr.stdin.write(np.asarray(base.convert("RGB")).tobytes())
pr.stdin.close(); pr.wait()
