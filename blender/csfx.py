"""usage: csfx.py VODIR SFX.wav VOICE.wav  — voice clips placed at their offsets + soft synthesized effects"""
import sys, os, subprocess, wave
import numpy as np
import cvo, cfilm
SR=48000; N=int(SR*(cvo.DUR+0.3))
def save(x,p):
    w=wave.open(p,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes()); w.close()
def load(p):
    r=subprocess.run(["ffmpeg","-v","error","-i",p,"-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True); return np.frombuffer(r.stdout,dtype=np.float32)
def put(buf,x,t,g=1.0):
    i=int(t*SR); x=x[:max(0,N-i)]; buf[i:i+len(x)]+=x*g
def pop(f=900,d=0.09):
    t=np.arange(int(SR*d))/SR; return np.sin(2*np.pi*(f*(1-0.3*t/d))*t)*np.exp(-t*38)*0.9
def whoosh(d=0.6):
    t=np.arange(int(SR*d))/SR; n=np.random.RandomState(3).randn(len(t)); k=np.ones(40)/40
    y=np.convolve(n,k,"same"); env=np.sin(np.pi*t/d)**2; return y*env*0.5
def boing(d=0.35):
    t=np.arange(int(SR*d))/SR; return np.sin(2*np.pi*(380+260*np.exp(-t*14))*t)*np.exp(-t*9)*0.6
voice=np.zeros(N,np.float32); fx=np.zeros(N,np.float32)
for c,o in cvo.OFFS.items():
    p=os.path.join(sys.argv[1],"v%02d.mp3"%c)
    if os.path.exists(p): put(voice,load(p),o)
for t in (12.61,13.13,13.65): put(fx,pop(),t-0.02,0.7)
put(fx,boing(),3.0,0.5); put(fx,boing(),6.3,0.45)
put(fx,whoosh(),5.8,0.6); put(fx,whoosh(0.7),9.3,0.6)
save(fx,sys.argv[2]); save(voice,sys.argv[3])
