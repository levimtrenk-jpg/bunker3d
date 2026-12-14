# Edit plan for the cotton-swab video: raw narration time -> final time, shot table, frame -> (scene, T).
# Measured pauses longer than 0.30 s are cut to 0.22 s, voice sped up (TEMPO), follow card inserted after "...מדלקות."
import json, os
D=os.path.dirname(os.path.abspath(__file__))
W=[[w["s"],w["e"],w["w"]] for w in json.load(open(os.path.join(D,'words.json')))]
SIL=json.load(open(os.path.join(D,'sil.json')))
TEMPO=float(os.environ.get('TEMPO','1.0')); FPS=15; FOLLOW=3.2; PAD=0.10; HEAD=0.08; TAIL=0.5
cuts=[(a+0.11,b-0.11) for a,b in SIL if b-a>0.30]
def cutt(r):
    s=r
    for a,b in cuts:
        if r>=b: s-=(b-a)
        elif r>a: s-=(r-a)
    return s
RF=21.25                                     # the measured pause after "מדלקות." (voice_v2)
def fin(r):
    t=HEAD+cutt(r)/TEMPO
    if r>=RF: t+=FOLLOW+2*PAD
    return t
F0=HEAD+cutt(RF)/TEMPO+PAD
VEND=fin(W[-1][1])+TAIL
# raw shot starts (narration time), scene, T from, T to
SH=[(0.0,1,0.0,1.0),(4.62,2,0.0,1.0),(8.67,11,0.05,0.45),(10.96,3,0.0,1.0),(13.5,4,0.0,1.0),('F',None,0,0),
    (21.44,5,0.0,1.0),(26.52,6,0.0,1.0),(30.85,7,0.0,1.0),(35.8,8,0.0,1.0),(40.9,9,0.0,1.0),(44.9,10,0.0,1.0),(50.16,11,0.3,1.0),(52.08,12,0.0,1.0)]
shots=[]
for k,(r,s,t0,t1) in enumerate(SH):
    st=F0-PAD if r=='F' else (0.0 if k==0 else fin(r))
    shots.append([st,s,t0,t1])
for k in range(len(shots)):
    shots[k].append(shots[k+1][0] if k+1<len(shots) else VEND)
for k,s in enumerate(shots):
    if s[1] is None: shots[k-1][4]=F0-PAD; s[4]=F0+FOLLOW+PAD; shots[k+1][0]=s[4]
NFR=int(round(VEND*FPS))
def frame(f):
    t=(f+0.5)/FPS
    for st,s,t0,t1,en in shots:
        if st<=t<en:
            if s is None: return None,0
            u=(t-st)/max(1e-6,en-st); return s,t0+(t1-t0)*u
    return shots[-1][1],shots[-1][3]
def wt(prefix,k=0):
    hits=[fin(a) for a,b,w in W if w.startswith(prefix)]; return hits[k]
if __name__=='__main__':
    print('end %.2f s, frames %d, follow %.2f-%.2f'%(VEND,NFR,F0,F0+FOLLOW))
    for st,s,t0,t1,en in shots: print('%6.2f %6.2f %4.2fs  S%s T %.2f->%.2f'%(st,en,en-st,s,t0,t1))
    LAB=[["שעווה",wt('השעווה',1),wt('השעווה',1)+1.8,560,760],["עור התוף",wt('עור',0),wt('עור',0)+1.8,720,620],
         ["מפרק הלסת",wt('לועס')-1.4,wt('לועס')+0.75,540,930],["שמן מינרלי",wt('שמן'),wt('שמן')+1.6,620,520]]
    json.dump(LAB,open(os.path.join(D,'labels.json'),'w'),ensure_ascii=False)
    json.dump({'tempo':TEMPO,'cuts':cuts,'head':HEAD,'follow_raw':RF,'follow_at':F0,'follow_len':FOLLOW,'pad':PAD,'end':VEND,'fps':FPS,'nfr':NFR,
               'shots':shots,'words':[[fin(a),fin(b),w] for a,b,w in W]},open(os.path.join(D,'edit.json'),'w'),ensure_ascii=False,indent=0)
