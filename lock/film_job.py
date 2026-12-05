import os, sys, subprocess, math
a,b=int(sys.argv[1]),int(sys.argv[2]); RES=os.environ.get("RES","50"); SMP=os.environ.get("SMP","24"); OD=os.environ.get("OD","frames")
os.makedirs(OD,exist_ok=True)
def sm(t): t=min(1.0,max(0.0,t)); return t*t*(3-2*t)
for f in range(a,b):
    T=f/30.0; e=dict(os.environ,RES=RES,SMP=SMP,OUT=os.path.abspath(f"{OD}/f{f:04d}.png"))
    if T<2.8: e.update(SCN="1",CT=str(T/2.8),DOOR="55")
    elif T<4.6: e.update(SCN="3",CT=str((T-2.8)/1.8))
    elif T<6.3: e.update(SCN="5",CT=str((T-4.6)/1.7))
    else: e.update(SCN="6",ANIM="1",CT=str(min(1,(T-6.3)/3.7)),KEYX=str(-0.30*(1-sm((T-6.6)/2.6))))
    r=subprocess.run([sys.executable,"scene.py"],env=e,capture_output=True,text=True)
    if not os.path.exists(e["OUT"]): print("FAIL",f,r.stdout[-300:],r.stderr[-300:]); sys.exit(1)
print("done",a,b)
