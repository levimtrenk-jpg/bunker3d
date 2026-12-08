import subprocess,json
from PIL import Image, ImageDraw, ImageFont
W,H=540,960; DURV=10.0
F=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",46)
ws=json.load(open("words_s.json"))
groups=[[0,1,2],[3],[4],[5,6,7,8],[9,10],[11,12]]
inp=["-framerate","10","-i","fr/f%03d.png"]; caps=[]
def draw(gi,hi):
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    idx=groups[gi]; wd=[d.textlength(ws[i][0],font=F) for i in idx]; sp=d.textlength(" ",font=F)
    x=(W+sum(wd)+sp*(len(idx)-1))/2
    for k,(i,l) in enumerate(zip(idx,wd)):
        x-=l; col=(255,255,255,255) if k==hi else (150,150,150,255)
        d.text((x,790),ws[i][0],font=F,fill=col,stroke_width=5,stroke_fill=(0,0,0,255)); x-=sp
    return im
for gi,g in enumerate(groups):
    for k,i in enumerate(g):
        a=ws[i][1]; b=ws[g[k+1]][1] if k+1<len(g) else ws[i][2]+0.15
        n=len(caps); draw(gi,k).save(f"cap{n}.png"); inp+=["-i",f"cap{n}.png"]; caps.append((a,b))
fc="[0:v]minterpolate=fps=30:mi_mode=blend[b0];";prev="b0"
for i,(a,b) in enumerate(caps):
    fc+=f"[{prev}][{i+1}:v]overlay=enable='between(t,{a},{b})'[v{i}];"; prev=f"v{i}"
n=len(caps)
sfx=[("anoisesrc=d=0.9:c=pink:a=0.5:r=44100,bandpass=f=900:w=1.5,afade=t=in:d=0.4,afade=t=out:st=0.4:d=0.5",3.1,0.5),
("aevalsrc=0.8*sin(2*PI*90*t)*exp(-t*9)+0.3*sin(2*PI*180*t)*exp(-t*14):d=1.0:s=44100",4.95,0.9),
("anoisesrc=d=1.6:c=white:a=0.5:r=44100,highpass=f=2500,afade=t=in:d=0.6,afade=t=out:st=0.8:d=0.8",6.1,0.4),
("aevalsrc=0.5*sin(2*PI*880*t)*exp(-t*3)+0.3*sin(2*PI*1320*t)*exp(-t*3.5):d=1.2:s=44100",6.2,0.5)]
inp+=["-i","voice.mp3"]
for e,at,v in sfx: inp+=["-f","lavfi","-i",e]
fc+=f"[{n+1}:a]apad[va];"; labs="[va]"
for j,(e,at,v) in enumerate(sfx):
    fc+=f"[{n+2+j}:a]volume={v},adelay={int(at*1000)}|{int(at*1000)}[s{j}];"; labs+=f"[s{j}]"
fc+=f"{labs}amix=inputs={len(sfx)+1}:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5[au]"
subprocess.check_call(["ffmpeg","-y","-v","error"]+inp+["-filter_complex",fc,"-map",f"[{prev}]","-map","[au]","-t",str(DURV),"-c:v","libx264","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","final.mp4"])
