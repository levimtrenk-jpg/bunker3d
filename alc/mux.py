# frames -> mp4 with burned Hebrew captions + ElevenLabs narration (words timing from the generation)
import subprocess, sys, re
from PIL import Image, ImageDraw, ImageFont
W,H=540,960
F=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",44)
CAPS=[(0.0,1.4,"כולנו עשינו את זה","עשינו"),(1.4,3.7,"אלכוהול על חתך שורף","שורף"),(3.8,5.8,"למה? חיישני חום","חום"),
      (5.9,7.7,"נדלקים ב-42","42"),(7.7,11.0,"אלכוהול מוריד ל-34","34")]
inp=["-framerate","12","-i","fr/f%03d.png"]
cmds=[]
for i,(a,b,t,k) in enumerate(CAPS):
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    ws=t.split(" "); sp=d.textlength(" ",font=F); wd=[d.textlength(w,font=F) for w in ws]
    x=(W+sum(wd)+sp*(len(ws)-1))/2
    for w,l in zip(ws,wd):
        x-=l; col=(255,224,40,255) if k in w else (255,255,255,255)
        d.text((x,770),w,font=F,fill=col,stroke_width=6,stroke_fill=(0,0,0,255)); x-=sp
    im.save(f"cap{i}.png")
    inp+=["-i",f"cap{i}.png"]
fc="[0:v]minterpolate=fps=30:mi_mode=blend[b0];";prev="b0"
for i,(a,b,t,k) in enumerate(CAPS):
    fc+=f"[{prev}][{i+1}:v]overlay=enable='between(t,{a},{b})'[v{i}];"; prev=f"v{i}"
n=len(CAPS)
inp+=["-i","voice.mp3","-f","lavfi","-t","4","-i","aevalsrc=(random(0)>0.9965)*(random(1)-0.5)*1.6+(random(2)-0.5)*0.015:s=44100"]
fc+=f"[{n+2}:a]highpass=f=1500,lowpass=f=9000,aecho=0.6:0.5:35:0.4,volume=0.16,adelay=1600|1600,afade=t=in:d=0.6,afade=t=out:st=2.6:d=1.2[sz];[{n+1}:a]apad[v0a];[v0a][sz]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5[au]"
subprocess.check_call(["ffmpeg","-y","-v","error"]+inp+["-filter_complex",fc,"-map",f"[{prev}]","-map","[au]","-t","10.95","-c:v","libx264","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","final.mp4"])
