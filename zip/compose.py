import json, math, subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from bidi.algorithm import get_display
S2=2 if os.environ.get('HI') else 1; SP=1.0; W,H=540*S2,960*S2; SR=48000
words=json.load(open("words.json")); SAMPLE=os.environ.get("SAMPLE")
if SAMPLE: words=[w for w in words if w[1]<10.7]
KEY={"עשרות","שנים","לעבוד.","למכור","אותה.","מעיל,","מההתחלה.","1851","1893","סאנדבק,","מארבע","לכעשר","זיפר.","עובד.","נעלם.","קונה.","רוכסן,"}
FONT=None
for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
    if os.path.exists(p): FONT=p
F=ImageFont.truetype(FONT,78*S2)
os.makedirs("caps",exist_ok=True)
ins=[];flt=[];last="0:v";k=1
def capimg(t,col,name,y=590,size=78,f=None):
    y=y*S2
    f=f or F; im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); tx=t.strip(",.?")
    w=d.textlength(tx,font=f); x=(W-w)/2
    d.text((x+3*S2,y+5*S2),tx,font=f,fill=(0,0,0,150),stroke_width=6*S2,stroke_fill=(0,0,0,150))
    d.text((x,y),tx,font=f,fill=col,stroke_width=6*S2,stroke_fill=(18,14,10,255)); im.save(name)
for i,(t,a,b) in enumerate(words):
    fn=f"caps/w{i}.png"; capimg(t,(255,217,61,255) if t in KEY else (255,255,255,255),fn)
    a2=a/SP; b2=(words[i+1][1]/SP if i+1<len(words) else b/SP+0.2)-0.01
    ins+=["-i",fn]; flt.append(f"[{last}][{k}:v]overlay=0:0:enable='between(t,{a2:.3f},{b2:.3f})'[v{k}]"); last=f"v{k}"; k+=1
# hook title
capimg("המצאה שכמעט נעלמה",(255,217,61,255),"caps/hook.png",y=150,size=50,f=ImageFont.truetype(FONT,38*S2))
ins+=["-i","caps/hook.png"]; flt.append(f"[{last}][{k}:v]overlay=0:0:enable='between(t,0.2,3.6)'[v{k}]"); last=f"v{k}"; k+=1
# sfx
DUR=10.6 if SAMPLE else 74.5; n=int(DUR*SR); sfx=np.zeros(n,dtype=np.float32); rng=np.random.default_rng(1)
def add(t,x):
    i=int(t*SR); sfx[i:i+len(x)]+=x[:max(0,n-i)]
def whoosh(t,d=0.4):
    m=int(d*SR); x=rng.standard_normal(m).astype(np.float32); env=np.sin(np.linspace(0,math.pi,m))**2
    x=np.convolve(x,np.ones(40)/40,mode="same"); add(max(0,t-d*0.5),x*env*0.35)
def click(t,f=2400,v=0.6):
    m=int(0.06*SR); tt=np.arange(m)/SR; x=np.sin(2*math.pi*f*tt)*np.exp(-tt*90)+0.4*rng.standard_normal(m)*np.exp(-tt*200); add(t,(x*v).astype(np.float32))
for t in ((4.3,7.6) if SAMPLE else (4.3,7.6,15.2,27.1,40.4,46.3,52.1,56.2,62.1,70.9)): whoosh(t)
if not SAMPLE:
    for i in range(10): click(52.4+i*0.09,1400+i*160,0.25)
    click(55.2,900,0.4)
def sm(t): t=min(1,max(0,t)); return t*t*(3-2*t)
sfx=np.clip(sfx*0.55,-1,1)
np.save("sfx.npy",sfx)
import wave
with wave.open("sfx.wav","wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((sfx*32767).astype(np.int16).tobytes())
subprocess.check_call(["ffmpeg","-v","error","-y","-i","silent.mp4"]+ins+["-filter_complex",";".join(flt)+f";[{last}]scale=1080:1920:flags=lanczos,vignette=PI/5,tpad=stop_mode=clone:stop_duration=0.5[vout]","-map","[vout]","-c:v","libx264","-crf","16","-preset","veryfast","-pix_fmt","yuv420p","cap.mp4"])
subprocess.check_call(["ffmpeg","-v","error","-y","-i","cap.mp4","-i","vo.mp3","-i","sfx.wav","-filter_complex",
 f"[1:a]atempo={SP},loudnorm=I=-14:TP=-1.5:LRA=7[v];[2:a]volume=0.8[s];[v][s]amix=inputs=2:duration=longest:normalize=0[a]","-map","0:v","-map","[a]","-t","10.6" if SAMPLE else "74.5","-c:v","copy","-c:a","aac","-b:a","192k","final.mp4"])
print("ok")
