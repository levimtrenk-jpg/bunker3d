"""frames + json -> grade + word captions + label pills + question marks -> mp4 (video only).
usage: ccompose.py FRAMES_DIR OUT.mp4"""
import sys, os, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, features
import cvo, cfilm
W, H, FPS = 1080, 1920, cfilm.FPS
try:
    from bidi.algorithm import get_display as _gd
except Exception:
    _gd = lambda x: x
fix = (lambda x: x) if features.check("raqm") else _gd
YEL=(255,207,51,255); WHT=(255,255,255,255); INK=(18,18,20,255)
FONTP=["/tmp/Heebo.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
_fc={}; _ic={}
def font(sz):
    if sz not in _fc:
        for p in FONTP:
            if os.path.exists(p):
                f=ImageFont.truetype(p,sz)
                try: f.set_variation_by_name("Black")
                except Exception: pass
                _fc[sz]=f; break
        else: _fc[sz]=ImageFont.load_default()
    return _fc[sz]
def tdraw(txt,sz,fill,stroke=0,sfill=(0,0,0,255)):
    f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',sz) if txt=='?' else font(sz); t=fix(txt); tmp=ImageDraw.Draw(Image.new("RGBA",(4,4)))
    l,tp,r,b=tmp.textbbox((0,0),t,font=f,stroke_width=stroke)
    im=Image.new("RGBA",(r-l+2*stroke+10,b-tp+2*stroke+10),(0,0,0,0))
    ImageDraw.Draw(im).text((5+stroke-l,5+stroke-tp),t,font=f,fill=fill,stroke_width=stroke,stroke_fill=sfill); return im
def pill(txt,sz,bg,fg=INK,pad=(40,18),radius=30,rot=0):
    ch=tdraw(txt,sz,fg); p=Image.new("RGBA",(ch.width+2*pad[0],ch.height+2*pad[1]),(0,0,0,0))
    sh=Image.new("RGBA",p.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((0,0,p.width-1,p.height-1),radius=radius,fill=(0,0,0,70))
    ImageDraw.Draw(p).rounded_rectangle((0,0,p.width-1,p.height-1),radius=radius,fill=bg); p.alpha_composite(ch,(pad[0],pad[1]))
    return p.rotate(rot,expand=True,resample=Image.BICUBIC) if rot else p
def letters(w,key,sz=100):
    """plain big letters, no box: white (key word yellow), thin dark outline and a soft drop shadow"""
    col=YEL if key else WHT
    t=tdraw(w,sz,col,stroke=4,sfill=(15,25,40,255))
    pad=40; im=Image.new("RGBA",(t.width+2*pad,t.height+2*pad),(0,0,0,0))
    sh=Image.new("RGBA",im.size,(0,0,0,0)); a=t.getchannel("A").point(lambda v:int(v*0.65))
    blk=Image.new("RGBA",t.size,(0,0,0,255)); blk.putalpha(a); sh.alpha_composite(blk,(pad,pad+10))
    sh=sh.filter(ImageFilter.GaussianBlur(9)); im.alpha_composite(sh); im.alpha_composite(t,(pad,pad)); return im
def cached(k,fn):
    if k not in _ic: _ic[k]=fn()
    return _ic[k]
def paste_c(base,im,cx,cy,scale=1.0,alpha=1.0):
    if scale!=1.0: im=im.resize((max(1,int(im.width*scale)),max(1,int(im.height*scale))),Image.LANCZOS)
    if alpha<1.0:
        a=im.getchannel("A").point(lambda v:int(v*alpha)); im=im.copy(); im.putalpha(a)
    base.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
def clamp(v,a=0.0,b=1.0): return max(a,min(b,v))
def pop(u,over=0.3):
    if u<=0: return 0.0
    if u>=1: return 1.0
    return 1+over*math.sin(math.pi*u)*(1-u)**0.5 if u>0.45 else (3*(u/0.45)**2-2*(u/0.45)**3)*(1+over)
WS=cvo.words()
EN=bool(os.environ.get("EN"))
LABELS=[(("WATER" if EN else "מים"),cvo.PILL1[0],(86,164,255,255),WHT),(("FAT" if EN else "שומן"),cvo.PILL1[1],YEL,INK),(("PROTEIN" if EN else "חלבון"),cvo.PILL1[2],(236,68,92,255),WHT)]
def overlay(f,meta,to=None):
    tw=f/FPS; t=tw if to is None else to; im=Image.new("RGBA",(W,H),(0,0,0,0))
    # question marks
    if 3.0<=t<6.0:
        hx,hy=meta["head"]; u=clamp((t-3.0)/0.45)
        q=cached(("q",1),lambda:tdraw("?",200,YEL,stroke=12))
        paste_c(im,q,hx*W+120,hy*H-30+8*math.sin(t*5),pop(u),1.0)
    for (t0,t1) in ((6.3,9.0),(17.3,22.2)):
        if t0<=t<t1:
            bx,by=meta["belly"]; u2=clamp((t-t0)/0.5)
            q=cached(("q",2),lambda:tdraw("?",150,(255,255,255,235),stroke=10,sfill=(40,60,90,255)))
            paste_c(im,q,bx*W,by*H+6*math.sin(t*4),pop(u2),clamp((t1-t)/0.4))
    if 39.8<=t<48.3:
        for i,(px,py) in enumerate(meta["crowd"]):
            u=clamp((t-39.8-0.12*i)/0.4)
            if u>0:
                q=cached(("q",3),lambda:tdraw("?",110,YEL,stroke=8))
                paste_c(im,q,px*W,py*H-60+5*math.sin(t*5+i),pop(u),clamp((48.3-t)/0.4))
    if 19.0<=t<22.6:
        v=int(38e12*min(1,(t-19.0)/2.2)**2.2)
        txt="{:,}".format(v); n=cached(("n",txt),lambda:tdraw(txt,74,(190,255,90,255),stroke=7))
        paste_c(im,n,W//2,330,1.0,clamp((22.6-t)/0.4))
    if t>=50.0:
        e=cached(("end",),lambda:tdraw(("SEND SOMEONE CHEESE" if EN else "שלח למישהו גבינה"),84,YEL,stroke=8))
        paste_c(im,e,W//2,300,pop(clamp((t-50.0)/0.5)),1.0)
    # label pills over the cheese
    cx,cy=meta["cheese"]
    for i,(txt,t0,bg,fg) in enumerate(LABELS):
        if t>=t0 and t<15.4:
            u=clamp((t-t0)/0.34); p=cached(("L",txt),lambda:pill(txt,84,bg,fg,rot=-2+2*i))
            paste_c(im,p,cx*W+(-18+18*i),cy*H-150-i*105,pop(u,0.35),clamp((15.4-t)/0.3))
    if to is not None and to<0 and 15.2<=tw<20.0:
        hx,hy=meta["head"]
        for i,(txt,_,bg,fg) in enumerate(LABELS):
            t0=cvo.PILL2[i]
            if tw>=t0:
                u=clamp((tw-t0)/0.34); p=cached(("L",txt),lambda:pill(txt,84,bg,fg,rot=-2+2*i))
                paste_c(im,p,hx*W+(-10+10*i),hy*H-60-i*105,pop(u,0.35),1.0)
    # word-by-word caption
    cur=None
    for i,(a,b,w,key) in enumerate(WS):
        nxt=WS[i+1][0] if i+1<len(WS) else 99
        if a-0.02<=tw<max(b+0.18,min(nxt,b+0.6)): cur=(a,w,key)
    if cur:
        a,w,key=cur; u=clamp((tw-a)/0.08); sc=0.8+0.2*pop(u,0.22)
        sz=100 if len(w)<=8 else 84
        c=cached(("w",w,key),lambda:letters(w,key,sz))
        paste_c(im,c,W//2,1385,sc,1.0)
    for tc in (9.2,15.5,22.9,31.2,35.0,39.2,48.8):
        d=t-tc
        if 0<=d<0.12: im.alpha_composite(Image.new('RGBA',(W,H),(255,255,255,int(150*(1-d/0.12)))))
    return im
def grade(arr):
    # soft vignette
    yy,xx=np.mgrid[0:H,0:W]; d=((xx-W/2)/(W*0.75))**2+((yy-H/2)/(H*0.7))**2
    v=1-0.28*np.clip(d-0.25,0,1); return (arr*v[...,None]).clip(0,255)
if __name__=="__main__":
    fd,out=sys.argv[1],sys.argv[2]
    pr=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","%dx%d"%(W,H),"-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","17","-pix_fmt","yuv420p","-movflags","+faststart",out],stdin=subprocess.PIPE)
    for f in range(cfilm.FRAMES):
        g=min(f//2*2,(cfilm.FRAMES-1)//2*2); p=os.path.join(fd,"f_%04d.png"%g); meta=json.load(open(p.replace(".png",".json")))
        base=Image.open(p).convert("RGB").resize((W,H),Image.LANCZOS)
        arr=grade(np.asarray(base,dtype=np.float32)); base=Image.fromarray(arr.astype(np.uint8)).convert("RGBA")
        base.alpha_composite(overlay(f,meta)); pr.stdin.write(np.asarray(base.convert("RGB")).tobytes())
    pr.stdin.close(); pr.wait()
