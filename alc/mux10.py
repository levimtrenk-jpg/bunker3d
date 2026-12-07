import subprocess
from PIL import Image, ImageDraw, ImageFont
W,H=540,960
F=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",44)
CAPS=[(0,1.45,"כולנו עשינו את זה","עשינו"),(1.48,3.0,"חומר חיטוי עם אלכוהול","אלכוהול"),(3.05,4.7,"על חתך קטן","חתך"),
(4.75,6.3,"כאב כמו אש","אש."),(6.4,7.6,"אבל אין שם אש","אין"),(7.7,9.0,"אז מה שורף?","שורף?"),(9.0,10.5,"בתוך העור יש חיישני כאב","כאב")]
inp=["-framerate","15","-i","fr/f%03d.png"]
for i,(a,b,t,k) in enumerate(CAPS):
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    ws=t.split(" "); sp=d.textlength(" ",font=F); wd=[d.textlength(w,font=F) for w in ws]
    x=(W+sum(wd)+sp*(len(ws)-1))/2
    for w,l in zip(ws,wd):
        x-=l; col=(255,224,40,255) if k.strip(".,!?:") in w else (255,255,255,255)
        d.text((x,770),w,font=F,fill=col,stroke_width=6,stroke_fill=(0,0,0,255)); x-=sp
    im.save(f"cap{i}.png"); inp+=["-i",f"cap{i}.png"]
fc="[0:v]minterpolate=fps=30:mi_mode=blend[b0];";prev="b0"
for i,(a,b,t,k) in enumerate(CAPS):
    fc+=f"[{prev}][{i+1}:v]overlay=enable='between(t,{a},{b})'[v{i}];"; prev=f"v{i}"
n=len(CAPS)
inp+=["-i","voice.mp3","-f","lavfi","-t","4","-i","anoisesrc=d=4:c=white:a=0.9:r=44100"]
fc+=f"[{n+2}:a]highpass=f=2500,lowpass=f=9000,tremolo=f=29:d=1.0,tremolo=f=11:d=0.9,aecho=0.6:0.5:35:0.4,volume=0.14,adelay=3400|3400,afade=t=in:d=0.6,afade=t=out:st=2.4:d=1.4[sz];[{n+1}:a]atrim=0:10.5,apad[v0a];[v0a][sz]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5[au]"
subprocess.check_call(["ffmpeg","-y","-v","error"]+inp+["-filter_complex",fc,"-map",f"[{prev}]","-map","[au]","-t","10.5","-c:v","libx264","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","final.mp4"])
