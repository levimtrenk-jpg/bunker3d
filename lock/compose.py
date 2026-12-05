import json, math, subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from bidi.algorithm import get_display
SP=1.0115; W,H=540,960; SR=48000
words=json.load(open("words.json")); KEY={"וגנבים","בריח.","מנעול,","המפתח","הנכון.","סיכות","קפיצים.","הקו","מפתח.","קוד","סודי.","המספרים.","בטוח.","גנבים"}
FONT=None
for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
    if os.path.exists(p): FONT=p
F=ImageFont.truetype(FONT,78)
os.makedirs("caps",exist_ok=True)
ins=[];flt=[];last="0:v";k=1
def capimg(t,col,name,y=700,size=78,f=None):
    f=f or F; im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); tx=t.strip(",.?")
    w=d.textlength(tx,font=f); x=(W-w)/2
    d.text((x+3,y+5),tx,font=f,fill=(0,0,0,150),stroke_width=6,stroke_fill=(0,0,0,150))
    d.text((x,y),tx,font=f,fill=col,stroke_width=6,stroke_fill=(18,14,10,255)); im.save(name)
for i,(t,a,b) in enumerate(words):
    fn=f"caps/w{i}.png"; capimg(t,(255,217,61,255) if t in KEY else (255,255,255,255),fn)
    a2=a/SP; b2=(words[i+1][1]/SP if i+1<len(words) else b/SP+0.2)-0.01
    ins+=["-i",fn]; flt.append(f"[{last}][{k}:v]overlay=0:0:enable='between(t,{a2:.3f},{b2:.3f})'[v{k}]"); last=f"v{k}"; k+=1
# hook title
capimg("איך מנעול עוצר אותו?",(255,217,61,255),"caps/hook.png",y=150,size=50,f=ImageFont.truetype(FONT,52))
ins+=["-i","caps/hook.png"]; flt.append(f"[{last}][{k}:v]overlay=0:0:enable='between(t,0.2,1.6)'[v{k}]"); last=f"v{k}"; k+=1
# sfx
n=int(10.6*SR); sfx=np.zeros(n,dtype=np.float32); rng=np.random.default_rng(1)
def add(t,x):
    i=int(t*SR); sfx[i:i+len(x)]+=x[:max(0,n-i)]
def whoosh(t,d=0.4):
    m=int(d*SR); x=rng.standard_normal(m).astype(np.float32); env=np.sin(np.linspace(0,math.pi,m))**2
    x=np.convolve(x,np.ones(40)/40,mode="same"); add(t-d*0.5,x*env*0.5)
def click(t,f=2400,v=0.6):
    m=int(0.06*SR); tt=np.arange(m)/SR; x=np.sin(2*math.pi*f*tt)*np.exp(-tt*90)+0.4*rng.standard_normal(m)*np.exp(-tt*200); add(t,(x*v).astype(np.float32))
for t in (3.2,7.1,11.6,13.8,24.8,30.2,36.0,41.7,51.7,59.4,65.6): whoosh(t)
def sm(t): t=min(1,max(0,t)); return t*t*(3-2*t)
YP=[-0.09,-0.045,0.0,0.045,0.09]
for t0 in (24.8,59.4):
    for y in YP:
        for j in range(2000):
            T=t0+j*0.003; l=(T-t0)/5.4
            if 0.115-0.30*(1-sm(l/0.6))-y+0.012>=0.5*0.035: click(T,2000+300*YP.index(y)); break
for i in range(14):
    click(51.7+i*0.16,1200+i*180,0.35)
click(7.0,900,0.5)

sfx=np.clip(sfx*0.55,-1,1)
np.save("sfx.npy",sfx)
import wave
with wave.open("sfx.wav","wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((sfx*32767).astype(np.int16).tobytes())
subprocess.check_call(["ffmpeg","-v","error","-y","-i","silent.mp4"]+ins+["-filter_complex",";".join(flt)+f";[{last}]scale=1080:1920:flags=lanczos,vignette=PI/5,tpad=stop_mode=clone:stop_duration=0.5[vout]","-map","[vout]","-c:v","libx264","-crf","16","-preset","veryfast","-pix_fmt","yuv420p","cap.mp4"])
subprocess.check_call(["ffmpeg","-v","error","-y","-i","cap.mp4","-i","vo.mp3","-i","sfx.wav","-filter_complex",
 f"[1:a]atempo={SP},loudnorm=I=-14:TP=-1.5:LRA=7[v];[2:a]volume=0.8[s];[v][s]amix=inputs=2:duration=longest:normalize=0[a]","-map","0:v","-map","[a]","-t","70.2","-c:v","copy","-c:a","aac","-b:a","192k","final.mp4"])
print("ok")
