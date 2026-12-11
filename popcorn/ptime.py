# Edit plan for the popcorn video: raw narration time -> final time, shot table, frame -> (scene, T).
# Pauses longer than 0.30 s are cut to 0.22 s, voice sped x1.07, follow card (3.55 s) inserted after "בורחים."
import json, os
D=os.path.dirname(os.path.abspath(__file__))
W=json.load(open(os.path.join(D,'pwords.json')))
TEMPO=1.07; FPS=15; FOLLOW=3.55; PAD=0.12; HEAD=0.10; TAIL=0.45
cuts=[]
for i in range(1,len(W)):
    a,b=W[i-1][1],W[i][0]
    if b-a>0.30: cuts.append((a+0.11,b-0.11))
def cutt(r):  # raw -> after pause cuts
    s=r
    for a,b in cuts:
        if r>=b: s-=(b-a)
        elif r>a: s-=(r-a)
    return s
iF=[i for i,w in enumerate(W) if w[2].startswith('בורחים')][0]
RF=(W[iF][1]+W[iF+1][0])/2          # raw time of the follow insert (middle of the gap)
def fin(r):   # raw narration time -> final video time
    t=HEAD+cutt(r)/TEMPO
    if r>=RF: t+=FOLLOW+2*PAD
    return t
F0=HEAD+cutt(RF)/TEMPO+PAD          # follow card start (final)
VEND=fin(W[-1][1])+TAIL
# shot list in RAW narration seconds: (raw start, scene, T0, T1)
SH=[(0.0,1,0.5,1.0),(1.75,2,0,1),(3.85,10,0,1),(5.9,11,0,1),(9.45,3,0,1),(12.65,12,0,1),(15.3,4,0,0.08),
    (17.2,13,0,1),(18.45,4,0.1,0.55),(20.6,21,0.55,1),(22.95,5,0,1),('F',None,0,0),(27.2,6,0,1),(29.7,14,0,1),
    (33.3,7,0,0.1),(35.25,15,0,1),(38.1,7,0.1,1),(40.5,8,0,1),(42.7,16,0,1),(46.0,17,0,1),(48.75,18,0,1),
    (52.6,9,0,0.5),(55.2,20,0,1),(57.6,19,0,1),(60.35,1,0.0,0.5)]
shots=[]
for k,(r,s,t0,t1) in enumerate(SH):
    if r=='F': st=F0-PAD
    else: st=0.0 if k==0 else fin(r)
    shots.append([st,s,t0,t1])
for k in range(len(shots)):
    shots[k].append(shots[k+1][0] if k+1<len(shots) else VEND)
for k,s in enumerate(shots):      # the shot before the follow card ends where the card starts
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
               'shots':shots,'words':[[fin(a),fin(b),w] for a,b,w in W]},open(os.path.join(D,'edit.json'),'w'),ensure_ascii=False,indent=0)
