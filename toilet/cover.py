import sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
src,out,font,size,key=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),sys.argv[5]
lines=sys.argv[6:]; key={int(k) for k in key.split(',') if k!=''}
im=Image.open(src).convert('RGB').resize((1080,1920),Image.LANCZOS)
g=Image.new('L',(1,1920))
for y in range(1920):
    g.putpixel((0,y),int(200*(1-y/820)) if y<820 else (int(150*((y-1560)/360)) if y>1560 else 0))
im=Image.composite(Image.new('RGB',(1080,1920),(25,12,5)),im,g.resize((1080,1920)))
d=ImageDraw.Draw(im)
def fit(t):
    s=size
    while True:
        F=ImageFont.truetype(font,s,layout_engine=ImageFont.Layout.RAQM)
        if d.textlength(t,font=F)<=940 or s<60: return F,s
        s-=6
y=190
for i,t in enumerate(lines):
    F,s=fit(t); w=d.textlength(t,font=F); x=(1080-w)/2
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).text((x+6,y+10),t,font=F,fill=(0,0,0,210))
    sh=sh.filter(ImageFilter.GaussianBlur(10)); im.paste(sh,(0,0),sh)
    d=ImageDraw.Draw(im)
    d.text((x,y),t,font=F,fill=(255,217,61) if i in key else (255,255,255),stroke_width=14,stroke_fill=(30,15,5))
    y+=int(s*1.22)
im.save(out)
