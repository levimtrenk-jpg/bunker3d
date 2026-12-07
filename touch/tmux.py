import subprocess
from PIL import Image, ImageDraw, ImageFont
W,H=540,960; DURV=10.9
F=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",44)
CAPS=[(0.0,1.15,"נקניקייה יכולה","נקניקייה"),(1.2,2.75,"להפעיל את הטלפון שלך","להפעיל"),
(3.0,3.7,"עט","עט"),(3.74,4.65,"לא יכול","יכול"),(4.6,6.4,"לא משנה כמה חזק תלחץ","חזק"),(6.62,7.4,"למה?","למה?"),
(7.55,8.55,"המסך שלך","המסך"),(8.55,9.95,"לא מודד לחץ","לחץ,"),(9.95,10.9,"מודד חשמל","חשמל.")]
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
# SFX: tap(hotdog) pens x3, glass whoosh, zap
sfx=[("aevalsrc=0.9*sin(2*PI*140*t)*exp(-t*28)+0.35*sin(2*PI*420*t)*exp(-t*45):d=0.5:s=44100",1.34,0.9),
("aevalsrc=0.8*sin(2*PI*1100*t)*exp(-t*70)+0.3*sin(2*PI*2300*t)*exp(-t*90):d=0.3:s=44100",4.64,0.9),
("aevalsrc=0.8*sin(2*PI*1100*t)*exp(-t*70)+0.3*sin(2*PI*2300*t)*exp(-t*90):d=0.3:s=44100",5.44,0.9),
("aevalsrc=0.8*sin(2*PI*1100*t)*exp(-t*70)+0.3*sin(2*PI*2300*t)*exp(-t*90):d=0.3:s=44100",6.24,0.9),
("anoisesrc=d=1.4:c=pink:a=0.6:r=44100,bandpass=f=1800:w=1.2,afade=t=in:d=0.5,afade=t=out:st=0.7:d=0.7",7.5,0.55),
("anoisesrc=d=0.9:c=white:a=0.8:r=44100,highpass=f=3000,tremolo=f=40:d=1.0,afade=t=out:st=0.4:d=0.5",10.15,0.5)]
inp+=["-i","voice.mp3"]
for e,at,v in sfx: inp+=["-f","lavfi","-i",e]
fc+=f"[{n+1}:a]atrim=0:{DURV},apad[va];"
labs="[va]"
for j,(e,at,v) in enumerate(sfx):
    fc+=f"[{n+2+j}:a]volume={v},adelay={int(at*1000)}|{int(at*1000)}[s{j}];"; labs+=f"[s{j}]"
fc+=f"{labs}amix=inputs={len(sfx)+1}:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5[au]"
subprocess.check_call(["ffmpeg","-y","-v","error"]+inp+["-filter_complex",fc,"-map",f"[{prev}]","-map","[au]","-t",str(DURV),"-c:v","libx264","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","final.mp4"])
