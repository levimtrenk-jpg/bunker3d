import numpy as np, wave
from numpy.fft import rfft, irfft
sr=48000; d=10; n=sr*d; t=np.arange(n)/sr
rng=np.random.default_rng(3); noise=rng.standard_normal(n)
F=rfft(noise); f=np.fft.rfftfreq(n,1/sr); F[(f<800)|(f>6000)]=0; water=irfft(F,n)
water*=np.clip(t/1.5,0,1)*0.12*(0.7+0.3*np.sin(2*np.pi*1.1*t))
hum=0.05*np.sin(2*np.pi*55*t)*np.clip(t/1,0,1)
whoosh=irfft(np.where((f>200)&(f<2500),F,0),n)*np.exp(-((t-0.4)/0.35)**2)*0.5
x=water+hum+whoosh; x/=max(1e-6,np.abs(x).max())/0.8
w=wave.open('sfx.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x*32767).astype(np.int16).tobytes()); w.close()
