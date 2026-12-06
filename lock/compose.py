import json, math, subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from bidi.algorithm import get_display
SP=1.0276; W,H=1080,1920; SR=48000
words=json.load(open("words.json")); KEY={"וגנבים","בריח.","מנעול,","המפתח","הנכון.","סיכות","קפיצים.","הקו","מפתח.","קוד","סודי.","המספרים.","בטוח.","גנבים"}
FONT=None
for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
    if os.path.exists(p): FONT=p
F=ImageFont.truetype(FONT,156)
os.makedirs("caps",exist_ok=True)
ins=[];flt=["[0:v]scale=1080:1920:flags=lanczos[b0]"];last="b0";k=1
def capimg(t,col,name,y=700,size=78,f=None):
    f=f or F; im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); tx=t.strip(",.?")
    w=d.textlength(tx,font=f); x=(W-w)/2
    d.text((x+6,y+10),tx,font=f,fill=(0,0,0,150),stroke_width=12,stroke_fill=(0,0,0,150))
    d.text((x,y),tx,font=f,fill=col,stroke_width=12,stroke_fill=(18,14,10,255)); im.save(name)
KEYS={"גנבים","וגנבים","בריח.","מנעול,","המפתח","הנכון.","סיכות","קפיצים.","הקו","מפתח.","קוד","סודי.","המספרים.","בטוח.","חשמל."}
def phrases(ws):
    out=[];cur=[]
    for i,(t,a,b) in enumerate(ws):
        cur.append((t,a,b))
        end=t[-1] in ".,?:" or len(cur)>=3
        if end: out.append(cur);cur=[]
    if cur: out.append(cur)
    # merge dangling single short words into next phrase
    return out
FS=ImageFont.truetype(FONT,130)
def phrase_img(ph,name):
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    toks=[t.strip(",.?:") for t,_,_ in ph]
    wds=[d.textlength(t,font=FS) for t in toks]; sp=d.textlength(" ",font=FS)
    tot=sum(wds)+sp*(len(toks)-1)
    if tot>W-80:
        sc=(W-80)/tot; f2=ImageFont.truetype(FONT,int(130*sc)); wds=[d.textlength(t,font=f2) for t in toks]; sp=d.textlength(" ",font=f2); tot=sum(wds)+sp*(len(toks)-1)
    else: f2=FS
    x=(W+tot)/2; y=1000
    for (t0,_,_),tx,w_ in zip(ph,toks,wds):  # RTL: first word on the right
        x-=w_; col=(255,217,61,255) if t0 in KEYS else (255,255,255,255)
        d.text((x+6,y+10),tx,font=f2,fill=(0,0,0,150),stroke_width=14,stroke_fill=(0,0,0,150))
        d.text((x,y),tx,font=f2,fill=col,stroke_width=14,stroke_fill=(18,14,10,255)); x-=sp
    im.save(name)
PH=phrases(words)
for i,ph in enumerate(PH):
    fn=f"caps/w{i}.png"; phrase_img(ph,fn)
    a2=ph[0][1]/SP; b2=(PH[i+1][0][1]/SP if i+1<len(PH) else ph[-1][2]/SP+0.2)-0.01
    ins+=["-i",fn]; flt.append(f"[{last}][{k}:v]overlay=0:0:enable='between(t,{a2:.3f},{b2:.3f})'[v{k}]"); last=f"v{k}"; k+=1
# hook title
capimg("איך מנעול עוצר אותו?",(255,217,61,255),"caps/hook.png",y=300,size=104,f=ImageFont.truetype(FONT,104))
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
subprocess.check_call(["ffmpeg","-v","error","-y","-i","silent.mp4"]+ins+["-filter_complex",";".join(flt)+f";[{last}]vignette=PI/5,tpad=stop_mode=clone:stop_duration=0.5[vout]","-map","[vout]","-c:v","libx264","-crf","16","-preset","veryfast","-pix_fmt","yuv420p","cap.mp4"])
subprocess.check_call(["ffmpeg","-v","error","-y","-i","cap.mp4","-i","vo.mp3","-i","sfx.wav","-filter_complex",
 f"[1:a]atempo={SP},loudnorm=I=-14:TP=-1.5:LRA=7[v];[2:a]volume=0.8[s];[v][s]amix=inputs=2:duration=longest:normalize=0[a]","-map","0:v","-map","[a]","-t","70.7","-c:v","copy","-c:a","aac","-b:a","192k","final.mp4"])
print("ok")
