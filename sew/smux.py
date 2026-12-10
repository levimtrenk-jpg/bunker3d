import json,subprocess,re,sys
from PIL import Image, ImageDraw, ImageFont
DURV=float(sys.argv[1]) if len(sys.argv)>1 else 10.0
W,H=1080,1920; K=W/540
F=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",int(44*K))
words=[w for w in json.load(open("swords.json")) if w[0]<DURV-0.2]
chunks=[];cur=[]
for w in words:
    cur.append(w)
    if len(cur)>=3 or sum(len(x[2]) for x in cur)>=13 or re.search(r"[.,?!:]$",w[2]): chunks.append(cur);cur=[]
if cur: chunks.append(cur)
CAPS=[]
for i,c in enumerate(chunks):
    a_=c[0][0]; b_=min(chunks[i+1][0][0] if i+1<len(chunks) else c[-1][1]+0.4, c[-1][1]+0.5)
    CAPS.append((a_,b_," ".join(x[2] for x in c),max((x[2] for x in c),key=lambda s:len(s.strip(".,?!:")))))
inp=["-framerate","15","-i","fr/f%04d.jpg"]
for i,(a,b,t,k) in enumerate(CAPS):
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    ws=t.split(" "); sp=d.textlength(" ",font=F); wd=[d.textlength(w,font=F) for w in ws]
    x=(W+sum(wd)+sp*(len(ws)-1))/2
    for w,l in zip(ws,wd):
        x-=l; col=(255,224,40,255) if w==k else (255,255,255,255)
        d.text((x,int(1540*K/2)),w,font=F,fill=col,stroke_width=int(6*K),stroke_fill=(0,0,0,255)); x-=sp
    im.save(f"cap{i}.png"); inp+=["-i",f"cap{i}.png"]
fc="[0:v]scale=1080:1920:flags=lanczos,minterpolate=fps=30:mi_mode=blend[b0];";prev="b0"
for i,(a,b,t,k) in enumerate(CAPS):
    fc+=f"[{prev}][{i+1}:v]overlay=enable='between(t,{a:.2f},{b:.2f})'[v{i}];"; prev=f"v{i}"
n=len(CAPS)
WHS="anoisesrc=d=0.6:c=pink:a=0.5:r=44100,bandpass=f=1600:w=1.2,afade=t=in:d=0.2,afade=t=out:st=0.3:d=0.3"
TAP="aevalsrc=0.9*sin(2*PI*140*t)*exp(-t*28)+0.5*random(0)*exp(-t*40):d=0.3:s=44100"
HISS="anoisesrc=d=3.0:c=white:a=0.3:r=44100,highpass=f=4000,afade=t=in:d=0.8,afade=t=out:st=1.8:d=1.2"
SHIM="aevalsrc=0.4*sin(2*PI*(500+900*t)*t)*exp(-t*1.2):d=1.6:s=44100"
ROOM="anoisesrc=d=%s:c=brown:a=0.25:r=44100,lowpass=f=220"%DURV
TICK="aevalsrc=0.8*sin(2*PI*900*t)*exp(-t*60)+0.4*random(0)*exp(-t*90):d=0.12:s=44100"
ALL=[(ROOM,0.0,0.05)]+[(TICK,0.1+0.26*i,0.05) for i in range(24)]+[(WHS,c-0.1,0.05) for c in [7.08, 14.22, 23.51, 28.95, 32.27, 43.0, 46.89, 50.47]]+[(SHIM,26.51,0.04),(SHIM,50.769999999999996,0.04)]
sfx=[x for x in ALL if x[1]<DURV-0.5]
inp+=["-f","lavfi","-t",str(DURV),"-i","anullsrc=r=44100:cl=mono"]
for e,at,v in sfx: inp+=["-f","lavfi","-i",e]
fc+=f"[{n+1}:a]atrim=0:{DURV},apad[va];"
labs="[va]"
for j,(e,at,v) in enumerate(sfx):
    fc+=f"[{n+2+j}:a]volume={v},adelay={int(at*1000)}|{int(at*1000)}[s{j}];"; labs+=f"[s{j}]"
fc+=f"{labs}amix=inputs={len(sfx)+1}:duration=first:normalize=0,volume=0.6[au]"
open("fc.txt","w").write(fc)
subprocess.check_call(["ffmpeg","-y","-v","error"]+inp+["-filter_complex_script","fc.txt","-map",f"[{prev}]","-map","[au]","-t",str(DURV),"-c:v","libx264","-crf","22","-maxrate","14M","-bufsize","28M","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","final.mp4"])
