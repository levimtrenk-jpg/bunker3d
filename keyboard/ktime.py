# Edit plan for the keyboard video: raw narration time -> final time, shot table, frame -> (scene, T).
# Same rules as monster/mtime.py: pauses longer than 0.30 s are cut to 0.22 s, tempo 1.12, follow pop-up over the picture.
import json, os
D=os.path.dirname(os.path.abspath(__file__))
W=[[w["s"],w["e"],w["w"]] for w in json.load(open(os.path.join(D,os.environ.get('FW','words_v3.json'))))]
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
SHOTS=["1a","1b","2a","2b","3b","3c","4c","4a","4b","6a","6b","7c","7b","8a","8d","8b","8c"]   # SCN index -> shot id in kfilm.py
RAW=[0.0,1.6,3.6,6.2,9.28,12.0,14.0,15.4,17.0,18.52,21.1,24.92,27.64,31.4,None,34.8,37.8]   # None = shot 8d, set after the splices
SH=[(r if r is not None else 0.0,i,0,1) for i,r in enumerate(RAW)]
# v2 narration: the follow line (from the phone take, same voice) spliced in at raw 18.45 s, 2.90 s long
V2=os.environ.get('FW','words_v3.json') in ('words_v2.json','words_v3.json'); INSAT,INS=18.45,2.90
if V2: SH=[(r+(INS if r>INSAT else 0.0),s,a,b) for r,s,a,b in SH]
# v3: 'ואף אחד לא רצה ללמוד מחדש' spliced in at v2 raw 37.585 s, 2.23 s long
INS2AT,INS2=37.585,2.23
if os.environ.get('FW','words_v3.json')=='words_v3.json': SH=[(r+(INS2 if r>INS2AT else 0.0),s,a,b) for r,s,a,b in SH]
SH=[((INS2AT+0.05) if RAW[s] is None else r,s,a,b) for r,s,a,b in SH]   # 8d starts with the new line
if os.environ.get('FW','words_v3.json')!='words_v3.json': SH=[x for x in SH if RAW[x[1]] is not None]
RPOP=INSAT+0.1
POP=fin(RPOP)
VEND=fin(W[-1][1])+TAIL
FOLLOW=[fin(w[0]) for w in W if w[2]=='כל' and V2 and abs(w[0]-INSAT)<0.6]
TAPW=[fin(w[0]) for w in W if w[2].startswith('תעקבו')]
shots=[]
for k,(r,s,t0,t1) in enumerate(SH): shots.append([0.0 if k==0 else fin(r),s,t0,t1])
# never cut inside a word (Levi review 23.12): a start that lands inside a word moves to that word's end
FW_=[(fin(a),fin(b)) for a,b,w in W]
for k in range(1,len(shots)):
    for a,b in FW_:
        if a+0.03<shots[k][0]<b-0.03: shots[k][0]=(a-0.04) if shots[k][0]-a<b-shots[k][0] else (b+0.03); break   # to the nearer edge of the word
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
    LAB=[]   # 1874 label dropped (Levi review 23.12): the plate already says PATENTED 1874 and the caption says it too
    json.dump(LAB,open(os.path.join(D,'labels.json'),'w'),ensure_ascii=False)
    json.dump({'tempo':TEMPO,'cuts':cuts,'head':HEAD,'pop_at':POP,'card_in':(FOLLOW[0]-0.12 if FOLLOW else None),'tap':(TAPW[0]+0.05 if TAPW else None),'end':VEND,'fps':FPS,'nfr':NFR,
               'shots':shots,'words':[[fin(a),fin(b),w] for a,b,w in W]},open(os.path.join(D,'edit.json'),'w'),ensure_ascii=False,indent=0)
