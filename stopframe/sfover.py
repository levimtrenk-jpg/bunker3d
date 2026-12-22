# Overlay texts on rendered frames. python3 sfover.py IN.png OUT.jpg KIND(N-2|N-1|N|N+1|N+2|plain) FONT
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
IN,OUT,KIND,F=sys.argv[1:5]
W,H=1080,1920
im=Image.open(IN).convert('RGB').resize((W,H),Image.LANCZOS).convert('RGBA')
import json, os
J=IN+'.json'
if os.path.exists(J):
    d=json.load(open(J)); P=[tuple(p) for p in d['pts']]; P=P+[P[0]]
    ol=Image.new('RGBA',(W,H),(0,0,0,0)); od=ImageDraw.Draw(ol)
    col=(0,215,70,255) if d['green'] else (255,255,255,255)
    od.line(P,fill=(0,0,0,150),width=11,joint='curve')
    od.line(P,fill=col,width=7,joint='curve')
    im=Image.alpha_composite(im,ol)
def font(s): return ImageFont.truetype(F,s,layout_engine=ImageFont.Layout.RAQM)
def text(im,t,size,center,angle,fg,box=None,shadow=True):
    f=font(size); lines=t.split('\n'); lh=size*1.2
    lw=max(f.getbbox(l)[2]-f.getbbox(l)[0] for l in lines); pad=28
    tw,th=int(lw+pad*2),int(lh*len(lines)+pad*1.2)
    L=Image.new('RGBA',(tw+60,th+60),(0,0,0,0)); d=ImageDraw.Draw(L)
    if box:
        sh=Image.new('RGBA',L.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([34,38,tw+34,th+38],radius=24,fill=(0,0,0,120))
        L=Image.alpha_composite(L,sh.filter(ImageFilter.GaussianBlur(9))); d=ImageDraw.Draw(L)
        d.rounded_rectangle([30,30,tw+30,th+30],radius=24,fill=box)
    elif shadow:
        sh=Image.new('RGBA',L.size,(0,0,0,0)); sd=ImageDraw.Draw(sh)
        for i,l in enumerate(lines): sd.text((30+tw/2+3,30+pad*0.6+lh*i+lh/2+5),l,font=f,fill=(0,0,0,210),anchor='mm',direction=('rtl' if any('\u0590'<=ch<='\u05ff' for ch in l) else 'ltr'))
        L=Image.alpha_composite(L,sh.filter(ImageFilter.GaussianBlur(7))); d=ImageDraw.Draw(L)
    for i,l in enumerate(lines):
        d.text((30+tw/2,30+pad*0.6+lh*i+lh/2),l,font=f,fill=fg,anchor='mm',direction=('rtl' if any('\u0590'<=ch<='\u05ff' for ch in l) else 'ltr'),stroke_width=0 if box else 3,stroke_fill=(20,20,20))
    L=L.rotate(angle,resample=Image.BICUBIC,expand=True)
    im.alpha_composite(L,(int(center[0]-L.width/2),int(center[1]-L.height/2)))
EN=os.environ.get('LANGV')=='en'
T=lambda he,en: en if EN else he
text(im,os.environ.get('TOPTEXT',T('רק 1% מצליחים','Only 1% can stop it in time')),(58 if EN else 84),(W/2,190),0,(255,255,255))
if KIND=='N':
    text(im,T('תפסתם!','Got it!'),96,(250,1380),-8,(90,235,120))
    text(im,T('מזל טוב, אתם במועדון ה-1%','Welcome to the 1% club'),58,(540,335),3,(255,214,60))
    text(im,T('אחרי כמה ניסיונות הצלחתם?','How many tries did it take?'),50,(540,520),-4,(255,255,255))
    text(im,T('הטוסטר הקופץ הומצא ב-1919,\nכי במפעל של הממציא\nתמיד שרפו את הטוסט','The pop-up toaster was invented\nin 1919 because the inventor\'s\nfactory kept burning the toast'),38,(560,740),3,(30,30,30),box=(250,246,236,240))
    text(im,T('תעקבו לעוד תוכן מעניין','Follow for more cool stuff'),56,(W/2,1700),-3,(255,255,255))
elif KIND!='plain':
    ENL={'E3':'Almost! A bit more','E2':'Getting warm...','N-1':'One frame early!','N+1':'One frame late!','L2':'Missed by a hair','L3':'So close...'}
    LBL={'E3':('כמעט! עוד רגע',64,(300,420),8),
         'E2':('חם, חם...',70,(800,600),-7),
         'N-1':('פריים אחד מוקדם!',62,(540,1450),-3),
         'N+1':('פריים אחד מאוחר!',62,(560,380),4),
         'L2':('פספסתם בנגיעה',64,(290,1280),6),
         'L3':('כל כך קרוב...',64,(780,1500),-6)}
    t,sz,pos,ang=LBL[KIND]
    if EN:
        t=ENL[KIND]; pos=(max(pos[0],380),pos[1]) if pos[0]<540 else (min(pos[0],700),pos[1])
    text(im,t,sz,pos,ang,(255,90,90))
im.convert('RGB').save(OUT,quality=92)
