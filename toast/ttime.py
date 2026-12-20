# Edit plan for the toast video: raw narration time -> final time, shot table, frame -> (scene, T).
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
RPOP=16.12                                    # the pop-up runs over the landing close-up, after "...חצי סיבוב."
POP=fin(RPOP)
VEND=fin(W[-1][1])+TAIL
SH=[(0.0,1,0.0,1.0),      # the teen, the toast slides off and lands butter-down
    (3.68,2,0.0,1.0),     # "מדענים הפילו 21,000": toasts all over the floor, counter
    (8.64,3,0.0,1.0),     # "למה? כשהטוסט מחליק מקצה השולחן": close on the edge
    (12.76,4,0.0,1.0),    # "עד שהוא מגיע לרצפה... חצי סיבוב": ghosts and the 180 gauge
    (16.12,5,0.0,1.0),    # "הצד שהיה למעלה... פוגש את הרצפה": the landing
    (19.80,6,0.0,1.0),    # "בשביל סיבוב שלם... שלושה מטרים": the 3 m tower
    (24.00,7,0.0,1.0)]    # "אל תאשימו את המזל. תאשימו את השולחן."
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
    LAB=[["2 מתוך 3 על החמאה",wt('וכמעט'),wt('החמאה',1)+0.8,540,560],["חצי סיבוב",wt('חצי'),wt('חצי')+0.95,540,560],["3 מטר: סיבוב שלם",wt('שלושה'),wt('שלושה')+1.8,540,560]]
    json.dump(LAB,open(os.path.join(D,'labels.json'),'w'),ensure_ascii=False)
    json.dump({'tempo':TEMPO,'cuts':cuts,'head':HEAD,'pop_at':POP,'end':VEND,'fps':FPS,'nfr':NFR,
               'shots':shots,'words':[[fin(a),fin(b),w] for a,b,w in W]},open(os.path.join(D,'edit.json'),'w'),ensure_ascii=False,indent=0)
