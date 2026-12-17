# Edit plan for the hot dog video: raw narration time -> final time, shot table, frame -> (scene, T).
# Pauses longer than 0.30 s are cut to 0.22 s. The follow pop-up (common/follow_pop.py) sits over the picture, nothing is inserted.
import json, os
D=os.path.dirname(os.path.abspath(__file__))
W=[[w["s"],w["e"],w["w"]] for w in json.load(open(os.path.join(D,os.environ.get('FW','words.json'))))]
SIL=[(W[i][1],W[i+1][0]) for i in range(len(W)-1) if W[i+1][0]-W[i][1]>0.30]
TEMPO=float(os.environ.get('TEMPO','1.12')); FPS=15; HEAD=0.08; TAIL=0.6
cuts=[(a+0.11,b-0.11) for a,b in SIL]
def cutt(r):
    s=r
    for a,b in cuts:
        if r>=b: s-=(b-a)
        elif r>a: s-=(r-a)
    return s
def fin(r): return HEAD+cutt(r)/TEMPO
RPOP=37.80                                    # the pop-up starts after "...זה סנדוויץ'."
POP=fin(RPOP)
VEND=fin(W[-1][1])+TAIL
SH=[(0.0,1),(3.9,2),(7.2,3),(15.1,4),(23.3,5),(30.1,6),(37.8,7),(43.3,8),(48.0,9),(52.1,10)]
shots=[]
for k,(r,s) in enumerate(SH): shots.append([0.0 if k==0 else fin(r),s,0.0,1.0])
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
    LAB=[["הרוזן מסנדוויץ'",wt('הרוזן'),wt('הרוזן')+1.8,540,330],["הלל הזקן",wt('הלל'),wt('הלל')+1.6,540,330],["Merriam-Webster",wt('המילון'),wt('המילון')+2.0,540,330],
         ["מועצת הנקניקיות",wt('מועצת'),wt('מועצת')+1.8,540,330],["מדינת ניו יורק",wt('מדינת'),wt('מדינת')+1.8,540,330],["פלאפל בפיתה",wt('פלאפל'),wt('פלאפל')+1.5,540,330]]
    json.dump(LAB,open(os.path.join(D,'labels.json'),'w'),ensure_ascii=False)
    json.dump({'tempo':TEMPO,'cuts':cuts,'head':HEAD,'pop_at':POP,'end':VEND,'fps':FPS,'nfr':NFR,
               'shots':shots,'words':[[fin(a),fin(b),w] for a,b,w in W]},open(os.path.join(D,'edit.json'),'w'),ensure_ascii=False,indent=0)
