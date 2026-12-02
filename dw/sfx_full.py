import numpy as np, wave, os
sr=48000; D=float(os.environ.get('DUR','44.6')); n=int(sr*D); t=np.arange(n)/sr
rng=np.random.default_rng(5); f=np.fft.rfftfreq(n,1/sr)
def band(lo,hi,seed):
    r=np.random.default_rng(seed).standard_normal(n); F=np.fft.rfft(r); F[(f<lo)|(f>hi)]=0; x=np.fft.irfft(F,n); return x/np.abs(x).max()
def env(a,b,fi=0.3,fo=0.3): return np.clip((t-a)/fi,0,1)*np.clip((b-t)/fo,0,1)
x=np.zeros(n)
x+=band(900,7000,1)*env(0.1,5.3)*0.35                    # tap water
x+=band(300,4000,2)*env(9.6,37.4,1,1)*0.16*(0.8+0.2*np.sin(2*np.pi*1.3*t))   # machine sprays
x+=0.05*np.sin(2*np.pi*55*t)*env(5.3,44.6,0.5,1)          # hum
x+=band(2000,9000,3)*env(25.3,29.7,0.2,0.4)*(0.1+0.25*np.clip((t-25.3)/4,0,1))   # heater hiss rising
def sweep(a,b,f0,f1,amp):
    m=(t>=a)&(t<b); u=(t[m]-a)/(b-a); ph=2*np.pi*np.cumsum(f0+(f1-f0)*u)/sr
    y=np.zeros(n); y[m]=np.sin(ph)*amp*(0.3+0.7*u); return y
x+=sweep(0.1,4.4,300,1500,0.12)                           # number counting up
x+=sweep(7.6,8.6,500,1400,0.12)
x+=sweep(25.3,28.9,400,1300,0.10)
for c in [5.3,9.6,12.5,15.5,18.5,21.7,25.3,29.7,37.4]:   # whoosh at each cut
    m=band(200,3500,int(c*10))*np.exp(-((t-c)/0.18)**2)*0.5; x+=m
m=(t>=33.0)&(t<33.12); x[m]+=0.3*np.sin(2*np.pi*1800*t[m])*np.hanning(m.sum())  # dispenser click
x/=np.abs(x).max()/0.8
w=wave.open('sfx.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x*32767).astype(np.int16).tobytes()); w.close()
