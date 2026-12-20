# Edit plan for the hearing-cells video: raw narration time -> final time, shot table, frame -> (scene, T).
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
RPOP=13.45                                    # the pop-up runs over the calm field right after "...זה סימן אזהרה."
POP=fin(RPOP)
VEND=fin(W[-1][1])+TAIL
# (raw start, scene, T from, T to): one shot per beat of the original, our scenes
SH=[(0.0,1,0.0,1.0),      # the teen, earbud, loud music rings, push to the ear
    (1.84,10,0.0,1.0),    # "לכופף שערות זעירות": the whole ear, slow orbit
    (3.12,11,0.0,1.0),    # "בתוך האוזן שלכם": dive down the canal
    (4.32,2,0.0,1.0),     # "עד שהן נשברות": bundles bend hard and snap
    (5.76,9,0.0,0.74),     # "אבל בעזרת השערות האלה": the cochlea model, dive into the spiral
    (7.20,12,0.0,1.0),    # "אתם שומעים": top view over the rows, music sweeps
    (8.32,3,0.0,1.0),     # "כשהמוזיקה נעצרת": gentle sway, signals
    (9.84,4,0.0,1.0),     # "הצפצוף העמום": one bundle bent hard, close
    (12.16,13,0.0,1.0),   # "זה סימן אזהרה": low between the bundles
    (13.68,5,0.0,1.0),    # "עד למחרת...": calm warm field
    (17.44,6,0.0,1.0),    # "שערות שנשברו": the bolt breaks bundles
    (20.40,7,0.0,1.0),    # "15,000 ... בכל אוזן": wide, the number rolls up
    (24.75,13,1.0,0.3),   # "צריכים להספיק לכל החיים": low glide back between the hairs
    (27.04,8,0.0,1.0),    # "ככל שהאוזניות שוברות": the dead patch spreads
    (30.08,1,1.0,0.0)]    # "לשמוע את המוזיקה. לתמיד.": back out to the teen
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
    LAB=[["צרור שערות",wt('השערות'),wt('השערות')+1.6,540,560],["צפצוף: סימן לנזק",wt('הצפצוף'),wt('הצפצוף')+2.0,540,560]]
    json.dump(LAB,open(os.path.join(D,'labels.json'),'w'),ensure_ascii=False)
    json.dump({'tempo':TEMPO,'cuts':cuts,'head':HEAD,'pop_at':POP,'end':VEND,'fps':FPS,'nfr':NFR,
               'shots':shots,'words':[[fin(a),fin(b),w] for a,b,w in W]},open(os.path.join(D,'edit.json'),'w'),ensure_ascii=False,indent=0)
