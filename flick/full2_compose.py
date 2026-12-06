import json,glob,subprocess,sys,os
from PIL import Image,ImageDraw,ImageFont,features
RAQM=features.check("raqm")
def heb(s): return s if RAQM else s[::-1]
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
for f in ("/usr/share/fonts/truetype/noto/NotoSansHebrew-Bold.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
    if os.path.exists(f): FONT=f; break
F=ImageFont.truetype(FONT,104)
W=json.load(open("words_full2.json",encoding="utf-8"))
pages=[[0, 1, 2], [3, 4, 5], [6, 7, 8], [9, 10, 11], [12, 13, 14], [15, 16, 17], [18, 19], [20, 21, 22], [23, 24, 25], [26, 27], [28, 29, 30], [31, 32, 33], [34, 35], [36, 37], [38, 39, 40], [41, 42], [43, 44, 45], [46, 47], [48, 49], [50, 51], [52, 53], [54, 55], [56, 57, 58], [59, 60], [61, 62, 63], [64, 65], [66, 67], [68, 69], [70, 71], [72, 73], [74, 75, 76], [77, 78, 79], [80, 81], [82, 83, 84], [85, 86], [87, 88], [89, 90], [91, 92], [93, 94], [95, 96], [97, 98], [99, 100], [101, 102], [103, 104], [105, 106, 107]]

FPS=30; N=1479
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
        x=(1080+tot)/2; y=1500
        act=max([j for j,k in enumerate(cur) if W[k][1]<=t+0.02] or [0])
        for j,w in enumerate(words):
            x-=wd[j]; col=(255,255,255,255) if j==act else (150,155,170,255)
            d.text((x+4,y+7),w,font=F,fill=(0,0,0,150),stroke_width=10,stroke_fill=(0,0,0,150))
            d.text((x,y),w,font=F,fill=col,stroke_width=10,stroke_fill=(8,10,20,255))
            x-=gap
    im.save("out/%04d.png"%i)
