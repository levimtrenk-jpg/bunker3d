# Cover image for a finished video: strongest frame + 3-5 word Hebrew title in the caption style
# (white, dark outline, key word yellow), centred inside the safe zone (below the top 20%, above the bottom 25%).
# usage: python3 cover.py frame.png out.jpg "line one|line two" keyword [center_y]
import sys,re,os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PD=os.path.join(R,'popcorn')
FHE,FLA=os.path.join(PD,'rubik-he.ttf'),os.path.join(PD,'rubik-la.ttf')
YEL=(255,217,61,255); WH=(255,255,255,255)
src,out,title,key=sys.argv[1:5]; cy=int(sys.argv[5]) if len(sys.argv)>5 else 560
im=Image.open(src).convert('RGB').resize((1080,1920),Image.LANCZOS)
im=ImageEnhance.Contrast(im).enhance(1.06); im=ImageEnhance.Color(im).enhance(1.08)
base=im.convert('RGBA')
def run(txt,size,col):
    """one word: Hebrew letters in the Hebrew font, punctuation and digits in the Latin one (the Hebrew font lacks them), laid out RTL"""
    parts=[p for p in re.findall(r'[\d,.?!°+"]+|[^\d,.?!°+"]+',txt) if p]; ims=[]
    for p in parts:
        f=ImageFont.truetype(FLA if re.match(r'^[\d,.?!°+"]+$',p) else FHE,size); d0=ImageDraw.Draw(Image.new('RGBA',(8,8)))
        bb=d0.textbbox((0,0),p,font=f,stroke_width=14); asc,desc=f.getmetrics(); l=Image.new('RGBA',(bb[2]-bb[0]+8,asc+desc+30),(0,0,0,0))
        ImageDraw.Draw(l).text((4-bb[0],6),p,font=f,fill=col,stroke_width=14,stroke_fill=(12,12,12,255)); ims.append(l)
    ims=[i.crop((i.getbbox()[0],0,i.getbbox()[2],i.height)) for i in ims]      # tight: no empty side bearing between a word and its '?'
    ov=int(size*0.02); W=sum(i.width for i in ims)-ov*(len(ims)-1); H=max(i.height for i in ims); o=Image.new('RGBA',(W,H),(0,0,0,0)); x=W
    for i in ims: x-=i.width; o.alpha_composite(i,(x,H-i.height)); x+=ov
    return o
lines=title.split('|'); size=150; LIM=1000
def build(size):
    rows=[]
    for ln in lines:
        ws=[run(w,size,YEL if re.sub(r'[?!.,]','',w)==key else WH) for w in ln.split()]
        gap=int(size*0.20); W=sum(w.width for w in ws)+gap*(len(ws)-1); H=max(w.height for w in ws)
        r=Image.new('RGBA',(W,H),(0,0,0,0)); x=W
        for w in ws: x-=w.width; r.alpha_composite(w,(x,H-w.height)); x-=gap
        rows.append(r)
    return rows
rows=build(size)
while max(r.width for r in rows)>LIM: size-=8; rows=build(size)
H=sum(r.height for r in rows)-int(size*0.25)*(len(rows)-1); y=cy-H//2
assert y>=384 and y+H<=1440, ('title outside the safe zone',y,y+H)
for r in rows:
    sh=Image.new('RGBA',base.size,(0,0,0,0)); sh.alpha_composite(r,((1080-r.width)//2+6,y+12))
    a=sh.getchannel('A').filter(ImageFilter.GaussianBlur(14)).point(lambda p:int(p*0.55)); blk=Image.new('RGBA',base.size,(0,0,0,255)); blk.putalpha(a)
    base.alpha_composite(blk); base.alpha_composite(r,((1080-r.width)//2,y)); y+=r.height-int(size*0.25)
q=92
while True:
    base.convert('RGB').save(out,quality=q,optimize=True,progressive=True)
    if os.path.getsize(out)<=1_000_000 or q<=60: break
    q-=6
print(out,os.path.getsize(out),'q',q,'size',size)
