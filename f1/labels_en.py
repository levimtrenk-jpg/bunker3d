import json,sys,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1080,1920; FPS=30
shots=json.load(open(sys.argv[1])); out=sys.argv[2]; fhe=sys.argv[3]; fla=sys.argv[4]; dur=float(sys.argv[5])
os.makedirs(out,exist_ok=True)
GOLD=(255,217,61); ORG=(255,140,70); WHITE=(255,255,255)
def S(i): return shots[i-1]            # start of shot i (1-based)
def E(i): return shots[i]              # end of shot i
# (id, start, end, y, size, color, runs, count) ; runs=[(text,'he'|'la')]; count=(num, secs) counts the first run
EV=[("w",S(3)+0.9,E(3)-0.1,0.2,190,GOLD,[("800 kg","la")],(800,0.8)),
    ("l",S(5)+0.4,E(5),0.2,170,WHITE,[("LIFT UP","la")],None),
    ("d",S(6)+0.3,E(6),0.2,170,GOLD,[("PUSH DOWN","la")],None),
    ("v",S(10)+0.4,E(10),0.16,150,WHITE,[("2x SPEED","la")],None),
    ("p",S(10)+1.1,E(10),0.23,190,GOLD,[("4x PUSH","la")],None),
    ("u",S(11)+0.4,E(11),0.16,160,GOLD,[("PUSH UP","la")],None),
    ("g",S(11)+1.0,E(11),0.255,160,ORG,[("GRAVITY","la")],None),
    ("s",S(12)+0.2,E(12),0.2,200,ORG,[("NEVER SLOW DOWN","la")],None)]
fonts={}
def F(kind,size):
    k=(kind,size)
    if k not in fonts: fonts[k]=ImageFont.truetype(fhe if kind=="he" else fla,size,layout_engine=ImageFont.Layout.RAQM)
    return fonts[k]
def draw(items):
    im=Image.new("RGBA",(W,H),(0,0,0,0)); sh=Image.new("RGBA",(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sh); d=ImageDraw.Draw(im)
    for (runs,y,size,col,a) in items:
        # runs are laid out RTL: first run is rightmost
        while sum(F(k,size).getlength(t) for t,k in runs)>940: size-=6
        ws=[F(k,size).getlength(t) for t,k in runs]; tot=sum(ws); x=W/2-tot/2
        for (t,k),w_ in zip(runs,ws):
            pass
            kw=dict(font=F(k,size),anchor="lm",language="en"); 
            sd.text((x+6,y*H+10),t,fill=(0,0,0,int(190*a)),stroke_width=14,stroke_fill=(0,0,0,int(190*a)),**kw)
            d.text((x,y*H),t,fill=(*col,int(255*a)),stroke_width=12,stroke_fill=(20,12,8,int(255*a)),**kw); x+=w_
    sh=sh.filter(ImageFilter.GaussianBlur(9)); sh.alpha_composite(im); return sh
lst=[]; prev=None; n=0; cnt=0
N=int(dur*FPS)+1
for k in range(N):
    t=k/FPS; items=[]; key=[]
    for (i,a,b,y,size,col,runs,cn) in EV:
        if a<=t<b:
            al=min(1,(t-a)/0.2,(b-t)/0.2); al=round(al*5)/5
            r=list(runs)
            if cn: v=int(cn[0]*min(1,(t-a)/cn[1])); r[0]=(str(v)+" kg","la"); 
            if al>0: items.append((r,y,size,col,al)); key.append((i,r[0][0],al))
    key=tuple(key)
    if key!=prev:
        p="l%04d.png"%n; (draw(items) if items else Image.new("RGBA",(W,H),(0,0,0,0))).save(out+"/"+p); n+=1; lst.append([p,0.0]); prev=key
    lst[-1][1]+=1.0/FPS
with open(out+"/list.txt","w") as f:
    for p,dd in lst: f.write("file '%s'\nduration %.4f\n"%(p,dd))
    f.write("file '%s'\n"%lst[-1][0])
print(n,"label states")
