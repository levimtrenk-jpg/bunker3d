# Edit plan for the cranes video: raw narration time -> final time, shot table, frame -> (scene, T).
# Same rules as monster/mtime.py: pauses longer than 0.30 s are cut to 0.22 s, tempo 1.12, follow pop-up over the picture.
import json, os
D=os.path.dirname(os.path.abspath(__file__))
W=[[w["s"],w["e"],w["w"]] for w in json.load(open(os.path.join(D,os.environ.get('FW','words_v2.json'))))]
SIL=[(W[i][1],W[i+1][0]) for i in range(len(W)-1) if W[i+1][0]-W[i][1]>0.30]
TEMPO=float(os.environ.get('TEMPO','1.12')); FPS=15; HEAD=0.08; TAIL=0.7
cuts=[(a+0.11,b-0.11) for a,b in SIL]
def cutt(r):
    s=r
    for a,b in cuts:
        if r>=b: s-=(b-a)
        elif r>a: s-=(r-a)
    return s
def fin(r): return HEAD+cutt(r)/TEMPO
RPOP=23.40                                    # the pop-up after "...זה קורה שוב." (v2 narration, fact-fixed 20.12)
POP=fin(RPOP)
VEND=fin(W[-1][1])+TAIL
STARTS=[0.0,2.56,5.92,9.36,14.4,19.84,23.52,30.08,33.52,38.4,42.8,47.36]
SH=[(r,k+1,0.0,1.0) for k,r in enumerate(STARTS)]
shots=[]
for k,(r,s,t0,t1) in enumerate(SH): shots.append([0.0 if k==0 else fin(r),s,t0,t1])
for k in range(len(shots)): shots[k].append(shots[k+1][0] if k+1<len(shots) else VEND)
NFR=int(round(VEND*FPS))
def frame(f):
    t=(f+0.5)/FPS
    for st,s,t0,t1,en in shots:
        if st<=t<en: u=(t-st)/max(1e-6,en-st); return s,t0+(t1-t0)*u
    return shots[-1][1],shots[-1][3]
def wt(prefix,k=0):
    hits=[fin(a) for a,b,w in W if w.startswith(prefix)]; return hits[k]
if __name__=='__main__':
    print('end %.2f s, frames %d, pop %.2f'%(VEND,NFR,POP))
    for st,s,t0,t1,en in shots: print('%6.2f %6.2f %4.2fs  S%s'%(st,en,en-st,s))
    LAB=[["בוכנה הידראולית",wt("בוכנות"),wt("בוכנות")+2.0,600,560],["עגורן מטפס",wt("ננעל",1),wt("ננעל",1)+1.8,600,560]]
    json.dump(LAB,open(os.path.join(D,'labels.json'),'w'),ensure_ascii=False)
    json.dump({'tempo':TEMPO,'cuts':cuts,'head':HEAD,'pop_at':POP,'end':VEND,'fps':FPS,'nfr':NFR,
               'shots':shots,'words':[[fin(a),fin(b),w] for a,b,w in W]},open(os.path.join(D,'edit.json'),'w'),ensure_ascii=False,indent=0)
