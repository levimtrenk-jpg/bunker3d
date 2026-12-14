# Edit plan for the dig video: raw narration time -> final time, shot table, frame -> (scene, T).
# Measured pauses longer than 0.30 s are cut to 0.22 s, voice sped up (TEMPO), follow card inserted after "...והקידוח נעצר."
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
RF=28.25                                     # the pause after "והקידוח נעצר." (voice_v1)
def fin(r):
    t=HEAD+cutt(r)/TEMPO
    if r>=RF: t+=FOLLOW+2*PAD
    return t
F0=HEAD+cutt(RF)/TEMPO+PAD
VEND=fin(W[-1][1])+TAIL
# raw shot starts (narration time), scene, T from, T to
SH=[(0.0,1,0.0,1.0),(3.72,10,0.0,1.0),(6.52,2,0.0,1.0),(10.05,3,0.0,1.0),(14.36,4,0.0,1.0),(20.2,5,0.0,1.0),('F',None,0,0),
    (28.5,12,0.25,1.0),(30.4,6,0.0,1.0),(35.25,7,0.0,1.0),(39.0,11,0.0,1.0),(43.1,8,0.0,1.0),(47.15,9,0.0,1.0),(52.05,1,0.0,0.35)]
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
    LAB=[["12 ק\"מ",wt('קילומטר.')-0.2,wt('קילומטר.')+1.6,330,700],["180°+",wt('ממאה')-0.1,wt('ממאה')+1.8,330,1050],
         ["המעטפת",wt('למעטפת'),wt('למעטפת')+1.8,540,560],["6,000°",wt('שישה'),wt('שישה')+1.8,540,1120],["12,700 ק\"מ",wt('שנים')+0.2,wt('שנים')+2.0,540,520]]
    json.dump(LAB,open(os.path.join(D,'labels.json'),'w'),ensure_ascii=False)
    json.dump({'tempo':TEMPO,'cuts':cuts,'head':HEAD,'follow_raw':RF,'follow_at':F0,'follow_len':FOLLOW,'pad':PAD,'end':VEND,'fps':FPS,'nfr':NFR,
               'shots':shots,'words':[[fin(a),fin(b),w] for a,b,w in W]},open(os.path.join(D,'edit.json'),'w'),ensure_ascii=False,indent=0)
