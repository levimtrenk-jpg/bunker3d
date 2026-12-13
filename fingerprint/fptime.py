# Edit plan for the fingerprint video: raw narration time -> final time, shot table, frame -> (scene, T).
# Pauses longer than 0.30 s are cut to 0.22 s, follow card (3.55 s) inserted after "...מפה חשמלית של האצבע."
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
iF=[i for i,w in enumerate(W) if w[2].startswith('האצבע.')][0]
RF=(W[iF][1]+W[iF+1][0])/2
def fin(r):
    t=HEAD+cutt(r)/TEMPO
    if r>=RF: t+=FOLLOW+2*PAD
    return t
F0=HEAD+cutt(RF)/TEMPO+PAD
VEND=fin(W[-1][1])+TAIL
SH=[(0.0,1,0,1),(6.16,2,0,1),(10.80,3,0,1),(18.16,4,0,1),(27.28,5,0,1),('F',None,0,0),(32.64,6,0,1),
    (35.44,7,0,1),(42.80,8,0,1),(45.12,9,0,1),(48.80,10,0,1),(54.00,11,0,1),(57.00,12,0,1)]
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
