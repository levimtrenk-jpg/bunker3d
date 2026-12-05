import sys,json,math,shutil,os,re
import numpy as np
kind=sys.argv[1]
from faster_whisper import WhisperModel
m=WhisperModel("small.en",compute_type="int8")
import subprocess
aud=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","voice.mp3","-f","f32le","-ac","1","-ar","16000","-"],capture_output=True).stdout,dtype=np.float32)
segs,_=m.transcribe(aud,word_timestamps=True,language="en")
W=[[w.word.strip(),round(w.start,3),round(w.end,3)] for s in segs for w in s.words]
spec=json.load(open(("f1" if kind=="f1" else "cloud")+"/en_spec.json"))
keys={re.sub(r"[^a-z']","",k.lower()) for c in spec for k in c["keys"]}
WK=[[w,a,b,re.sub(r"[^a-z']","",w.lower()) in keys] for w,a,b in W]
json.dump(WK,open("words_en.json","w"),ensure_ascii=False)
S=[];cur=[]
for x in W:
    cur.append(x)
    if x[0][-1] in ".?!": S.append(cur);cur=[]
if cur: S.append(cur)
print(len(S),"sentences", [round(c[0][1],2) for c in S])
if kind=="cloud":
    EN=[(0,2.72),(2.88,6.08),(6.32,8.0),(8.48,11.0),(11.2,14.52),(14.72,18.0),(18.16,20.64),(20.96,24.24),(24.32,27.52),(27.72,31.24),(31.52,33.44),(33.84,36.08),(36.24,39.76),(39.88,42.76),(43.04,49.52)]
    S=[[["",a,a],["",b,b]] for a,b in EN]
assert len(S)==len(spec),(len(S),len(spec))
if kind=="f1":
    HE=[(0,5.12),(5.52,9.44),(9.84,15.44),(15.84,19.28),(19.76,22.08),(22.16,25.16),(25.44,28.48),(28.56,30.0),(30.4,36.24),(36.72,41.6),(42.08,44.88),(45.28,50.16),(50.48,52.72),(53.2,56.16)]; DS=56.43; FPS=30; NS=1693
else:
    HE=[(0,2.4),(2.56,5.44),(5.84,7.2),(7.6,9.36),(9.68,12.56),(12.96,16.16),(16.56,19.04),(19.28,22.0),(22.48,26.08),(26.48,31.52),(31.84,33.76),(33.92,36.08),(36.48,40.4),(40.8,43.76),(44.16,52.0)]; DS=52.0; FPS=12; NS=624
ep=[0.0];hp=[0.0]
def add(e,h):
    if e>ep[-1]+0.01 and h>hp[-1]+0.01: ep.append(round(e,3)); hp.append(round(h,3))
for c,(hs,he) in zip(S,HE):
    add(c[0][1],hs); add(c[-1][2],he)
DO=round(S[-1][-1][2]+0.3,2); add(DO,DS)
print("anchors",list(zip(ep,hp)))
for i in range(1,len(ep)): print("seg",i,"stretch %.2f"%((ep[i]-ep[i-1])/(hp[i]-hp[i-1])))
OF=30 if kind=="f1" else 12
NO=int(math.ceil(DO*OF))
os.makedirs("seq",exist_ok=True)
for j in range(NO):
    st=float(np.interp(j/OF,ep,hp))
    if kind=="f1": src="fr/f_%04d.png"%min(NS-1,round(st*30))
    else: src="fr/f_%05d.png"%round(min(NS-1,round(st*12))*2.5)
    if not os.path.exists(src): src=last
    shutil.copy(src,"seq/%04d.png"%j); last=src
if kind=="f1":
    sh=json.load(open("f1/shots.json")); json.dump([round(float(np.interp(t,hp,ep)),3) for t in sh],open("shots_en.json","w"))
open("dur.txt","w").write(str(DO))
print("DO",DO,"frames",NO)
