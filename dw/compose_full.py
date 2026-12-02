import json, os, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1080,1920; FPS=int(os.environ.get('FPS','24')); NF=int(os.environ.get('NF','1070')); STEP=int(os.environ.get('STEP','2'))
FD='/tmp/fnt/package/files/'
FH=ImageFont.truetype(FD+'heebo-hebrew-900-normal.woff',130)
FHs=ImageFont.truetype(FD+'heebo-hebrew-900-normal.woff',78)
FL=ImageFont.truetype(FD+'heebo-latin-900-normal.woff',180)
FLs=ImageFont.truetype(FD+'heebo-latin-900-normal.woff',64)
WORDS=json.load(open('words.json'))
KEYS={'מאה','ליטר.','עשר.','בבריכה','משאבה','פילטר','שישים','ושמונה','מעלות,','והסבון?','חמים,','מים','בדלת','שוב','ושוב.','לא','שומן.','מאה.','עשר','החוצה.'}
LABELS=[(12.5,15.5,"בריכה בתחתית"),(15.5,18.5,"משאבה וזרועות התזה"),(18.5,21.7,"אותם מים, שוב ושוב"),(21.7,25.3,"פילטר"),(25.3,29.7,"חימום"),(29.7,37.4,"תא סבון בדלת")]
def sh(d,xy,t,f,fill,anchor=None,rtl=True):
    x,y=xy
    for dx,dy,a in [(0,10,90),(0,6,120),(4,6,120),(-4,6,120)]:
        d.text((x+dx,y+dy),t,font=f,fill=(0,0,0,a),anchor=anchor,direction='rtl' if rtl else None)
    d.text((x,y),t,font=f,fill=fill,anchor=anchor,direction='rtl' if rtl else None,stroke_width=3,stroke_fill=(0,0,0,255))
def ease(u): return 1-(1-u)**3
def counter(d,x,y,val,label,col,A):
    sh(d,(x,y),str(int(val)),FL,col+(A,),anchor='lm',rtl=False)
    wd=d.textlength(str(int(val)),font=FL)
    sh(d,(x+wd+20,y+22),"ליטר",FHs,col+(A,),anchor='lm')
    sh(d,(x,y-95),label,FHs,(255,255,255,A),anchor='lm')
def overlay(t):
    ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    # tap counter 0..100
    if t<9.6 or t>=37.4:
        v=100 if (t>=5.3) else min(100,t/4.3*100)
        counter(d,70,380,v,"ברז פתוח",(255,120,90),255)
    if 7.6<=t<9.6 or t>=37.4:
        u=ease(min(1,(t-7.6)/1.0)) if t<37.4 else ease(min(1,(t-37.4)/1.0))
        counter(d,70,650,13*u,"מדיח",(120,255,160),255)
    if 25.3<=t<29.7:
        v=20+48*ease(min(1,(t-25.3)/3.6))
        sh(d,(W-70,380),str(int(v)),FL,(255,160,60,255),anchor='rm',rtl=False)
        sh(d,(W-70,270),"מעלות",FHs,(255,255,255,255),anchor='rm')
    for a,b,tx in LABELS:
        if a<=t<b:
            al=int(255*min(1,(t-a)/0.25))
            sh(d,(W//2,200),tx,FHs,(255,255,255,al),anchor='mm')
    return ov
def caption(d,t):
    cur=None
    for i,(w,a,b) in enumerate(WORDS):
        nxt=WORDS[i+1][1] if i+1<len(WORDS) else b+0.3
        if a<=t<max(b+0.12,nxt) and t<nxt+0.0001: cur=w; break
        if a<=t<nxt: cur=w; break
    if cur:
        w=cur; col=(255,214,0,255) if w in KEYS else (255,255,255,255)
        sh(d,(W//2,1400),w.strip('.,?'),FH,col,anchor='mm')
os.makedirs('out',exist_ok=True)
from multiprocessing import Pool
def work(i):
    t=i/FPS; src=(i//STEP)*STEP
    im=Image.open(f'frames/f{src:04d}.png').convert('RGB').resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2,percent=70,threshold=2)).convert('RGBA')
    im=Image.alpha_composite(im,overlay(t))
    caption(ImageDraw.Draw(im),t)
    im.convert('RGB').save(f'out/c{i:04d}.png',compress_level=1)
if __name__=='__main__':
    with Pool(os.cpu_count()) as p: p.map(work,range(NF),chunksize=20)
    print('COMPOSED',NF)
