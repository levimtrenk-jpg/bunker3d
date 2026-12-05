import os,sys,subprocess,math
a,b=int(sys.argv[1]),int(sys.argv[2]); RES=os.environ.get("RES","50"); SMP=os.environ.get("SMP","20"); OD=os.environ.get("OD","frames"); os.makedirs(OD,exist_ok=True)
def sm(t): t=min(1.0,max(0.0,t)); return t*t*(3-2*t)
SH=[(0,4.0,6,0,1,1),(4.0,5.7,7,0,1,0),(5.7,8.5,8,0,1,0),(8.5,10.5,9,0,1,0)]
for f in range(a,b):
    T=f/15.0
    for s,e_,scn,c0,c1,an in SH:
        if T<e_: break
    l=min(1,(T-s)/(e_-s)); ct=c0+(c1-c0)*l
    e=dict(os.environ,RES=RES,SMP=SMP,OUT=os.path.abspath(f"{OD}/f{f:04d}.png"),SCN=str(scn),CT=str(ct))
    if an: e.update(ANIM="1",KEYX=str(-0.30*(1-sm(l/0.7))))
    r=subprocess.run([sys.executable,"scene.py"],env=e,capture_output=True,text=True)
    if not os.path.exists(e["OUT"]): print("FAIL",f,r.stdout[-300:],r.stderr[-300:]); sys.exit(1)
