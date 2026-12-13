# Edit plan for the fuel nozzle video: raw narration time -> final time, shot table, frame -> (scene, T).
# Pauses longer than 0.30 s are cut to 0.22 s, follow card (3.55 s) inserted after "...דרך החור."
import json, os
D=os.path.dirname(os.path.abspath(__file__))
W=[[w["s"],w["e"],w["w"]] for w in json.load(open(os.path.join(D,os.environ.get('FW','words.json'))))]
TEMPO=1.0; FPS=15; FOLLOW=3.55; PAD=0.12; HEAD=0.10; TAIL=0.45
cuts=[]
for i in range(1,len(W)):
    a,b=W[i-1][1],W[i][0]
    if b-a>0.30: cuts.append((a+0.11,b-0.11))
def cutt(r):
    s=r
    for a,b in cuts:
        if r>=b: s-=(b-a)
        elif r>a: s-=(r-a)
    return s
iF=[i for i,w in enumerate(W) if w[2].startswith(os.environ.get('FOLW','לזרום' if os.environ.get('FW')=='words_v6.json' else 'החור.'))][0]
RF=(W[iF][1]+W[iF+1][0])/2
def fin(r):
    t=HEAD+cutt(r)/TEMPO
    if r>=RF: t+=FOLLOW+2*PAD
    return t
F0=HEAD+cutt(RF)/TEMPO+PAD
VEND=fin(W[-1][1])+TAIL
SH=[(0.0,1,0,1),(5.36,2,0,1),(9.28,3,0,1),(12.2,4,0,1),(16.14,5,0,1),('F',None,0,0),(18.76,6,0,1),
    (21.08,7,0,0.55),(24.1,12,0.55,1),(25.78,8,0,1),(28.66,9,0,0.45),(30.44,13,0.45,1),(33.56,11,0,1),(35.7,14,0,1),(37.8,10,0,1)]
# version A ("the gun breathes", Dec 13): its own shot list on words_v6.json
if os.environ.get('FW')=='words_v6.json':
    SH=[(0.0,1,0,1),(5.64,2,0,1),(11.16,15,0,1),(13.1,6,0,0.45),('F',None,0,0),(15.98,6,0.45,1),(17.66,7,0,1),
        (20.3,12,0.6,1),(21.44,3,0.25,1),(23.32,8,0.1,1),(25.34,13,0,0.97),(29.9,14,0,1)]
# map the raw shot times (set on words.json) onto another take by word index
elif os.environ.get('FW','words.json')!='words.json':
    W0=[[w["s"],w["e"],w["w"]] for w in json.load(open(os.path.join(D,'words.json')))]
    def remap(r):
        i=min(range(len(W0)),key=lambda k:abs(W0[k][0]-r) if W0[k][0]>=r-0.05 else 99)
        return W[i][0]+(r-W0[i][0])
    SH=[(remap(r) if r!='F' and r>0 else r,s,t0,t1) for r,s,t0,t1 in SH]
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
if __name__=='__main__':
    print('end %.2f s, frames %d, follow %.2f-%.2f'%(VEND,NFR,F0,F0+FOLLOW))
    for st,s,t0,t1,en in shots: print('%6.2f %6.2f %4.2fs  S%s T %.2f->%.2f'%(st,en,en-st,s,t0,t1))
    rf=[f for f in range(NFR) if frame(f)[0] is not None]; print('render frames',len(rf))
    json.dump({'tempo':TEMPO,'cuts':cuts,'head':HEAD,'follow_raw':RF,'follow_at':F0,'pad':PAD,'end':VEND,'fps':FPS,'nfr':NFR,
               'shots':shots,'words':[[fin(a),fin(b),w] for a,b,w in W]},open(os.path.join(D,os.environ.get('FE','edit.json')),'w'),ensure_ascii=False,indent=0)
