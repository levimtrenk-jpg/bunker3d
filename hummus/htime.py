# Edit plan for the hummus video: raw narration time -> final time, shot table, frame -> (scene, T).
# Pauses longer than 0.30 s are cut to 0.22 s; follow card inserted after "...נמעכים בלחיצה אחת."
import json, os
D=os.path.dirname(os.path.abspath(__file__))
W=[[w["s"],w["e"],w["w"]] for w in json.load(open(os.path.join(D,'words.json')))]
SIL=json.load(open(os.path.join(D,'sil.json'))) if os.path.exists(os.path.join(D,'sil.json')) else []
TEMPO=float(os.environ.get('TEMPO','1.0')); FPS=15; FOLLOW=3.2; PAD=0.10; HEAD=0.08; TAIL=0.5
cuts=[(a+0.11,b-0.11) for a,b in SIL if b-a>0.30]
def cutt(r):
    s=r
    for a,b in cuts:
        if r>=b: s-=(b-a)
        elif r>a: s-=(r-a)
    return s
RF=29.48                                      # the pause after "בלחיצה אחת."
def fin(r):
    t=HEAD+cutt(r)/TEMPO
    if r>=RF: t+=FOLLOW+2*PAD
    return t
F0=HEAD+cutt(RF)/TEMPO+PAD
VEND=fin(W[-1][1])+TAIL
SH=[(0.0,1,0.0,1.0),(5.74,2,0.0,1.0),(10.2,3,0.0,1.0),(15.55,4,0.0,1.0),(20.38,5,0.0,1.0),(25.3,6,0.0,1.0),(27.7,12,0.0,1.0),('F',None,0,0),
    (29.5,7,0.0,1.0),(33.3,13,0.0,1.0),(36.82,8,0.0,1.0),(38.6,14,0.0,1.0),(41.38,9,0.0,1.0),(44.36,10,0.0,1.0),(48.86,13,0.25,0.75),(52.05,1,0.0,0.6)]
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
    LAB=[["4 חודשים",wt('ארבעה')-0.1,wt('ונגמר')+0.1,540,560],["2 דקות",wt('בשתי')-0.1,wt('מתחילים')+0.2,540,760],
         ["תרמיל",wt('תרמיל'),wt('תרמיל')+2.0,540,520],["לילה שלם",wt('לילה'),wt('לילה')+1.7,540,460],["שעתיים",wt('שעתיים'),wt('שעתיים')+1.5,540,420],
         ["טחינה",wt('לממרח'),wt('לממרח')+1.6,540,520]]
    json.dump(LAB,open(os.path.join(D,'labels.json'),'w'),ensure_ascii=False)
    json.dump({'tempo':TEMPO,'cuts':cuts,'head':HEAD,'follow_raw':RF,'follow_at':F0,'follow_len':FOLLOW,'pad':PAD,'end':VEND,'fps':FPS,'nfr':NFR,
               'shots':shots,'words':[[fin(a),fin(b),w] for a,b,w in W]},open(os.path.join(D,'edit.json'),'w'),ensure_ascii=False,indent=0)
