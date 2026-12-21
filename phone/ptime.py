# Edit plan for the phone (charging all night) video: raw narration time -> final time, shot table, frame -> (scene, T).
# Same rules as monster/mtime.py: pauses longer than 0.30 s are cut to 0.22 s, tempo 1.12, follow pop-up over the picture.
import json, os
D=os.path.dirname(os.path.abspath(__file__))
W=[[w["s"],w["e"],w["w"]] for w in json.load(open(os.path.join(D,os.environ.get('FW','words.json'))))]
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
RPOP=22.75 if os.environ.get('FW','words.json')!='words_v2.json' else 23.04                                    # the pop-up after "...זה עוד יותר גרוע."
POP=fin(RPOP)
VEND=fin(W[-1][1])+TAIL
STARTS=[0.0,4.32,8.0,13.76,18.8,23.2,28.04,37.28]
# scene 3 splits at "כמו אנשים" (battery -> train carriage); scene 7 splits at "וממלא" (80% hold -> fill before the alarm)
SH=[(0.0,1,0,1),(4.32,2,0,1),(8.0,3,0,0.42),(10.84,3,0.42,1),(13.76,4,0,1),(18.8,5,0,1),(23.2,6,0,1),(28.04,7,0,0.78),(34.16,7,0.78,1),(37.28,8,0,1)]
# v2 narration: the follow line ('כל יום מסבירים פה משהו חדש. תעקבו!') is spliced in at raw 22.85 s, 2.90 s long; later shots move with it
V2=os.environ.get('FW','words.json')=='words_v2.json'; INSAT,INS=22.85,2.90
if V2: SH=[(r+(INS if r>INSAT else 0.0),s,a,b) for r,s,a,b in SH]
FOLLOW=[fin(w[0]) for w in W if w[2]=='כל' and V2 and abs(w[0]-23.04)<0.2]   # card in on 'כל'
TAPW=[fin(w[0]) for w in W if w[2].startswith('תעקבו')]                     # press on 'תעקבו'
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
    def sh(scn,u,k=0):
        x=[q for q in shots if q[1]==scn][k]; return x[0]+(x[4]-x[0])*u
    LAB=[["שכבות דקות בתוך הסוללה",sh(2,0.355),sh(2,0.615),540,330],      # cut cell phase of S2
         ["מוגדל פי אלפי מונים",sh(2,0.625),sh(2,1.0)-0.03,540,300],       # particle stack phase
         ["הנקודות הזוהרות הן ליתיום",sh(2,0.66),sh(2,1.0)-0.03,540,470],
         ["הליתיום עובר לצד השני",wt('עוברים'),sh(3,1.0)-0.05,540,330],
         ["הצד מלא עד הסוף",wt('מלא'),wt('מהר.')+0.1,540,330]]
    json.dump(LAB,open(os.path.join(D,'labels.json'),'w'),ensure_ascii=False)
    json.dump({'tempo':TEMPO,'cuts':cuts,'head':HEAD,'pop_at':POP,'card_in':(FOLLOW[0]-0.12 if FOLLOW else None),'tap':(TAPW[0]+0.05 if TAPW else None),'end':VEND,'fps':FPS,'nfr':NFR,
               'shots':shots,'words':[[fin(a),fin(b),w] for a,b,w in W]},open(os.path.join(D,'edit.json'),'w'),ensure_ascii=False,indent=0)
