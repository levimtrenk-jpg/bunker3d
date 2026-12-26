# is it the right recording, in the right order? For repeated, clipped or missing words use narration.py gate (this file cannot see them)
# does a finished video carry its own narration? every sentence of the recording is searched in the sound of the video: python3 common/voicecheck.py VIDEO.mp4 RECORDING words.json   ("NOT THERE" = cut out on purpose, or the wrong voice; "ORDER!" = sentences changed places). after 24.12, when one film went out with the voice of another
import subprocess, numpy as np, json, sys
from scipy.signal import fftconvolve, butter, sosfilt
SR=8000; so=butter(4,[250,3000],'band',fs=SR,output='sos')
def L(p): return sosfilt(so,np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float))
def words(p): w=json.load(open(p)); return w.get('words',w) if isinstance(w,dict) else w
def find(x,q):
    q=q-q.mean(); c=fftconvolve(x,q[::-1],'valid'); e=np.sqrt(np.maximum(1e-9,fftconvolve(x**2,np.ones(len(q)),'valid'))*(q**2).sum()); r=c/e; i=int(np.argmax(r)); return i/SR,r[i]
def sents(w):
    o=[];cur=[]
    for a in w:
        t,a0,b0=(a[0],a[1],a[2]); cur.append(a)
        if t[-1] in '.,:?!': o.append((cur[0][1],cur[-1][2],' '.join(c[0] for c in cur))); cur=[]
    if cur: o.append((cur[0][1],cur[-1][2],' '.join(c[0] for c in cur)))
    return o
def run(final,src,wj):
    x=L(final); s=L(src); print('##',final.split('/')[-1],round(len(x)/SR,2),'s'); last=-1
    for a,b,t in sents(words(wj)):
        q=s[int(a*SR):int(min(b,a+3)*SR)]; p,r=find(x,q); print(f'{a:6.2f} -> {p:6.2f} shift {p-a:+6.2f} match {r:.2f} {"" if r>.45 else "NOT THERE"} {"ORDER!" if r>.45 and p<last else ""} {t}'); last=p if r>.45 else last
if __name__=='__main__': run(*sys.argv[1:4])
