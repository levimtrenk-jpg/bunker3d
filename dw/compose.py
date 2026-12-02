from PIL import Image, ImageDraw, ImageFont
import os
W,H=1080,1920; FPS=24
FP='/tmp/fnt/package/files/heebo-hebrew-900-normal.woff'
F=ImageFont.truetype(FP,68); FS=ImageFont.truetype(FP,58)
CH=[(0.0,1.1,"שטיפת כלים ביד","ביד"),(1.1,2.2,"כמעט 100 ליטר","100"),(2.2,3.3,"מדיח עושה אותו דבר","מדיח"),
(3.3,4.2,"בערך 13 ליטר איך ?","13"),(4.2,5.6,"המים לא נשפכים החוצה","לא"),(5.6,7.2,"הם יושבים בבריכה בתחתית","בריכה"),
(7.2,8.6,"משאבה דוחפת אותם למעלה","משאבה"),(8.6,10.0,"מתיזים וחוזרים למטה","חוזרים")]
import re as _re
FLC=ImageFont.truetype('/tmp/fnt/package/files/heebo-latin-900-normal.woff',68)
def isheb(w): return bool(_re.search('[\u0590-\u05ff]',w))
def wsize(w,f):
    if not isheb(w) and f is F: return int(FLC.getlength(w))
    b=f.getbbox(w,direction='rtl'); return b[2]-b[0]
def caption(d,text,key,cy):
    words=text.split(); sp=26; pad=18
    ws=[wsize(w,F) for w in words]; total=sum(ws)+sp*(len(words)-1)
    assert total<=900, (text,total)
    x=(W+total)//2   # RTL: start at the right edge
    for w,wd in zip(words,ws):
        x-=wd
        if w==key:
            d.rounded_rectangle((x-pad,cy-12,x+wd+pad,cy+112),22,fill=(255,214,0)); fill=(20,20,20); st=0
        else: fill=(255,255,255); st=10
        if isheb(w): d.text((x,cy),w,font=F,fill=fill,direction='rtl',stroke_width=st,stroke_fill=(0,0,0))
        else: d.text((x,cy),w,font=FLC,fill=fill,stroke_width=st,stroke_fill=(0,0,0))
        x-=sp
FL=ImageFont.truetype('/tmp/fnt/package/files/heebo-latin-900-normal.woff',96)
def counters(d,t):
    if t>4.6: return
    a=1.0 if t<4.2 else max(0,(4.6-t)/0.4); A=int(255*a)
    tap=int(min(100,t/2.4*100)) if t<2.4 else 100
    ov=Image.new('RGBA',(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    od.rounded_rectangle((50,190,600,520 if t>=2.2 else 380),28,fill=(0,0,0,int(175*a)))
    od.text((570-wsize("ברז פתוח",FS),210),"ברז פתוח",font=FS,fill=(255,255,255,A),direction='rtl')
    od.text((80,200),str(tap),font=FL,fill=(255,120,90,A))
    od.text((80,300),"ליטר",font=FS,fill=(255,120,90,A),direction="rtl")
    if t>=2.2:
        od.text((570-wsize("מדיח",FS),400),"מדיח",font=FS,fill=(255,255,255,A),direction='rtl')
        od.text((80,390),"13",font=FL,fill=(120,255,160,A))
        od.text((80,440),"ליטר",font=FS,fill=(120,255,160,A),direction="rtl")
    return ov
os.makedirs('out',exist_ok=True)
for i in range(240):
    t=i/FPS
    im=Image.open(f'frames/f{i:04d}.png').convert('RGB').resize((W,H),Image.LANCZOS)
    # slight sharpen
    from PIL import ImageFilter
    im=im.filter(ImageFilter.UnsharpMask(radius=2,percent=80,threshold=2))
    ov=counters(ImageDraw.Draw(im),t)
    if ov: im=Image.alpha_composite(im.convert('RGBA'),ov).convert('RGB')
    d=ImageDraw.Draw(im)
    for a,b,tx,k in CH:
        if a<=t<b: caption(d,tx,k,1380)
    im.save(f'out/c{i:04d}.png')
print('COMPOSED')
