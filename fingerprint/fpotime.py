# Edit plan for the in-display (optical) fingerprint film, scenes 101-113, on voice_opt.mp3 (one take, 53.7 s raw).
# Pauses longer than 0.30 s are cut to 0.22 s; the phone unlocks first and the voice starts ~0.1 s after (HEAD);
# follow card (3.55 s) after "...הטביעה שלכם." Every cut sits on the word that names the new thing (shot list with reasons).
import json, os
D=os.path.dirname(os.path.abspath(__file__))
W=[[w["s"],w["e"],w["w"]] for w in json.load(open(os.path.join(D,os.environ.get('FW','words_opt.json'))))]
TEMPO=1.0; FPS=int(os.environ.get("FPSO","15")); FOLLOW=3.55; PAD=0.12; HEAD=float(os.environ.get("HEADT","0.55")); TAIL=0.60
UNLOCK=0.45                       # unlock click (101 T~0.25: sensor ring + screen wake) -> voice 0.1 s later (Levi: start sooner)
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
iF=[i for i,w in enumerate(W) if w[2].startswith('שלכם.')][0]       # "...תמונה של הטביעה שלכם."
RF=(W[iF][1]+W[iF+1][0])/2
def fin(r):
    t=HEAD+cutt(r)/TEMPO
    if r>=RF: t+=FOLLOW+2*PAD
    return t
F0=HEAD+cutt(RF)/TEMPO+PAD
VEND=fin(W[-1][1])+TAIL
def w(word,k=0):
    hits=[x for x in W if x[2].startswith(word)]; return hits[k][0]
# (raw time the shot starts, scene, T0, T1)
SH=[(0.0,101,0,1),(w('שזאת'),102,0,1),(w('תסתכלו'),103,0,1),(w('הקווים',1),104,0,1),(w('כשאתם'),105,0,1),
    (w('ומתחת'),106,0,1),(w('איפה'),107,0,1),(w('ככה'),108,0,1),('F',None,0,0),(w('אבל'),109,0,1),
    (w('הטלפון',1),110,0,0.42),(w('נגמר')-0.4,110,0.42,0.66),(w('מתפצל')-0.2,110,0.66,1.0),
    (w('ושומר'),111,0.25,1),(w('מעכשיו'),112,0,1),(w('ככה',1),113,0,1)]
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
    json.dump({'tempo':TEMPO,'cuts':cuts,'head':HEAD,'unlock':UNLOCK,'follow_raw':RF,'follow_at':F0,'pad':PAD,'end':VEND,'fps':FPS,'nfr':NFR,
               'shots':shots,'words':[[fin(a),fin(b),w_] for a,b,w_ in W]},open(os.path.join(D,os.environ.get('FE','edit_opt.json')),'w'),ensure_ascii=False,indent=0)
