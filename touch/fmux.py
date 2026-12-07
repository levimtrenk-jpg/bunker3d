import json,subprocess,re
from PIL import Image, ImageDraw, ImageFont
W,H=540,960; DURV=70.88
FIX={3.04:"עט",20.36:"מטען",20.84:"זעיר",25.94:"מלוחים",30.48:"מטען",37.78:"מלוחים",48.74:"העט",62.82:"מטען",25.72:"מים"}
words=json.load(open("words.json"))
for w in words:
    if w[0] in FIX: w[2]=FIX[w[0]]
F=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",44)
chunks=[];cur=[]
for w in words:
    cur.append(w)
    if len(cur)>=3 or re.search(r"[.,?!]$",w[2]): chunks.append(cur);cur=[]
if cur: chunks.append(cur)
CAPS=[]
for i,c in enumerate(chunks):
    a=c[0][0]; b=chunks[i+1][0][0] if i+1<len(chunks) else c[-1][1]+0.3
    b=min(b,c[-1][1]+0.8)
    CAPS.append((a,b," ".join(x[2] for x in c),max((x[2] for x in c),key=lambda s:len(s.strip('.,?!')))))
inp=["-framerate","15","-i","fr/f%04d.png"]
for i,(a,b,t,k) in enumerate(CAPS):
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    ws=t.split(" "); sp=d.textlength(" ",font=F); wd=[d.textlength(w,font=F) for w in ws]
    x=(W+sum(wd)+sp*(len(ws)-1))/2
    for w,l in zip(ws,wd):
        x-=l; col=(255,224,40,255) if w==k else (255,255,255,255)
        d.text((x,770),w,font=F,fill=col,stroke_width=6,stroke_fill=(0,0,0,255)); x-=sp
    im.save(f"cap{i}.png"); inp+=["-i",f"cap{i}.png"]
fc="[0:v]minterpolate=fps=30:mi_mode=blend[b0];";prev="b0"
for i,(a,b,t,k) in enumerate(CAPS):
    fc+=f"[{prev}][{i+1}:v]overlay=enable='between(t,{a:.2f},{b:.2f})'[v{i}];"; prev=f"v{i}"
n=len(CAPS)
TAP="aevalsrc=0.9*sin(2*PI*140*t)*exp(-t*28)+0.35*sin(2*PI*420*t)*exp(-t*45):d=0.5:s=44100"
CLK="aevalsrc=0.8*sin(2*PI*1100*t)*exp(-t*70)+0.3*sin(2*PI*2300*t)*exp(-t*90):d=0.3:s=44100"
WHO="anoisesrc=d=0.9:c=pink:a=0.6:r=44100,bandpass=f=1800:w=1.2,afade=t=in:d=0.35,afade=t=out:st=0.45:d=0.45"
ZAP="anoisesrc=d=0.9:c=white:a=0.8:r=44100,highpass=f=3000,tremolo=f=40:d=1.0,afade=t=out:st=0.4:d=0.5"
sfx=[(TAP,1.34,0.9)]+[(CLK,3.0+3.5*a+0.2,0.9) for a in (0.36,0.56,0.76)]
for b in (6.5,11.3,17.9,24.2,28.0,33.0,36.5,41.4,48.7,56.5,64.5): sfx.append((WHO,b-0.3,0.35))
sfx+=[(TAP,41.4+(k+0.5)/0.9,0.7) for k in range(6)]
sfx+=[(CLK,48.7+(k+0.5)/0.8,0.8) for k in range(6)]
sfx+=[(ZAP,64.5+6.38*0.62,0.5),(ZAP,68.2,0.45)]
inp+=["-i","voice.mp3"]
for e,at,v in sfx: inp+=["-f","lavfi","-i",e]
fc+=f"[{n+1}:a]atrim=0:{DURV},apad[va];"
labs="[va]"
for j,(e,at,v) in enumerate(sfx):
    fc+=f"[{n+2+j}:a]volume={v},adelay={int(at*1000)}|{int(at*1000)}[s{j}];"; labs+=f"[s{j}]"
fc+=f"{labs}amix=inputs={len(sfx)+1}:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5[au]"
open("fc.txt","w").write(fc)
subprocess.check_call(["ffmpeg","-y","-v","error"]+inp+["-filter_complex_script","fc.txt","-map",f"[{prev}]","-map","[au]","-t",str(DURV),"-c:v","libx264","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","final.mp4"])
