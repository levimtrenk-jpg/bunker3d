import os, sys, subprocess
a,b=int(sys.argv[1]),int(sys.argv[2]); RES=os.environ.get("RES","50"); SMP=os.environ.get("SMP","24"); OD=os.environ.get("OD","frames")
os.makedirs(OD,exist_ok=True)
def sm(t): t=min(1.0,max(0.0,t)); return t*t*(3-2*t)
# (start,end,scene,ct0,ct1,anim)
SH=[(0,3.2,1,0,1,0),(3.2,7.1,2,0,1,0),(7.1,11.6,3,0,1,0),(11.6,13.8,4,0,1,0),(13.8,19.3,5,0,.5,0),(19.3,24.8,5,.5,1,0),
(24.8,30.2,6,0,1,1),(30.2,36.0,7,0,1,0),(36.0,41.7,8,0,1,0),(41.7,46.8,9,0,.5,0),(46.8,51.7,9,.5,1,0),(51.7,59.4,10,0,1,0),(59.4,65.6,6,0,1,1),(65.6,69.7,11,0,1,0),(69.7,99,1,0,0.1,0)]
CY=[0,3,1,2]; SH2=[]; k=0
for s0,e0,scn,c0,c1,an in SH:
    if scn in (5,6,7,8,9,10) and e0-s0>3.0:
        n=max(2,round((e0-s0)/2.6)); 
        for i in range(n):
            SH2.append((s0+(e0-s0)*i/n,s0+(e0-s0)*(i+1)/n,scn,c0,c1,an,CY[k%4],s0,e0)); k+=1
    else: SH2.append((s0,e0,scn,c0,c1,an,0,s0,e0))
for f in range(a,b):
    T=f/15.0
    for s,e_,scn,c0,c1,an,cv,s0,e0 in SH2:
        if T<e_: break
    l=min(1,(T-s0)/(e0-s0)); ct=c0+(c1-c0)*l
    e=dict(os.environ,RES=RES,SMP=SMP,OUT=os.path.abspath(f"{OD}/f{f:04d}.png"),SCN=str(scn),CT=str(ct),CAMV=str(cv))
    if scn==1: e["DOOR"]="55"
    if an: e.update(ANIM="1",KEYX=str(-0.30*(1-sm(l/0.6))))
    r=subprocess.run([sys.executable,"scene.py"],env=e,capture_output=True,text=True)
    if not os.path.exists(e["OUT"]): print("FAIL",f,r.stdout[-300:],r.stderr[-300:]); sys.exit(1)
print("done",a,b)
