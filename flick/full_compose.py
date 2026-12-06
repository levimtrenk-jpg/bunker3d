import json,glob,subprocess,sys,os
from PIL import Image,ImageDraw,ImageFont,features
RAQM=features.check("raqm")
def heb(s): return s if RAQM else s[::-1]
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
for f in ("/usr/share/fonts/truetype/noto/NotoSansHebrew-Bold.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
    if os.path.exists(f): FONT=f; break
F=ImageFont.truetype(FONT,104)
W=json.load(open("words_full.json",encoding="utf-8"))
pages=[];cur=[]
for k,w in enumerate(W):
    cur.append(k)
    if len(cur)>=3 or w[0][-1] in ".?!," or (len(cur)==2 and k+1<len(W) and W[k+1][1]-w[2]>0.3):
        pages.append(cur);cur=[]
if cur: pages.append(cur)
FPS=30; N=1482
fr=sorted(glob.glob("fr/f*.png"))
assert len(fr)==N,(len(fr))
os.makedirs("out",exist_ok=True)
for i,fp in enumerate(fr):
    t=i/FPS
    im=Image.open(fp).convert("RGB").resize((1080,1920),Image.LANCZOS)
    cur=None
    for pi,pg in enumerate(pages):
        s0=W[pg[0]][1]; e0=(W[pages[pi+1][0]][1] if pi+1<len(pages) else W[pg[-1]][2]+0.35)
        if s0-0.05<=t<e0: cur=pg; break
    if cur:
        d=ImageDraw.Draw(im,"RGBA"); words=[heb(W[k][0].strip(".,?!")) for k in cur]
        gap=56; wd=[d.textlength(w,font=F) for w in words]; tot=sum(wd)+gap*(len(words)-1)
        x=(1080+tot)/2; y=1480
        act=max([j for j,k in enumerate(cur) if W[k][1]<=t+0.02] or [0])
        for j,w in enumerate(words):
            x-=wd[j]; col=(255,255,255,255) if j==act else (150,155,170,255)
            d.text((x+4,y+7),w,font=F,fill=(0,0,0,150),stroke_width=10,stroke_fill=(0,0,0,150))
            d.text((x,y),w,font=F,fill=col,stroke_width=10,stroke_fill=(8,10,20,255))
            x-=gap
    im.save("out/%04d.png"%i)
