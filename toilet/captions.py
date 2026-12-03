import json,sys,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1080,1920; FPS=30
words=json.load(open(sys.argv[1])); out=sys.argv[2]; ttf=sys.argv[3]; dur=float(sys.argv[4])
KEY={"חור","צריף","מסריח","זבובים","מתמלא","ביוב","החרא","נתקע","בצינור","דלי","מים","הריח","S","כיפוף","בכיפוף","סיפון","גרגור","מיכל","פקק","ידית","מצוף","אוויר","גג","נושמים","מושב","מכסה","שירותים","שאיבה","ושואבים","חוסמים","בנית"}
os.makedirs(out,exist_ok=True)
font=ImageFont.truetype(ttf,170,layout_engine=ImageFont.Layout.RAQM)
def img(w,key):
    im=Image.new("RGBA",(W,H),(0,0,0,0))
    sh=Image.new("RGBA",(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sh)
    c=(W//2,int(H*0.62))
    kw=dict(font=font,anchor="mm",direction="rtl",language="he")
    sd.text((c[0]+6,c[1]+12),w,fill=(0,0,0,200),stroke_width=16,stroke_fill=(0,0,0,200),**kw)
    sh=sh.filter(ImageFilter.GaussianBlur(10)); im.alpha_composite(sh)
    d=ImageDraw.Draw(im)
    d.text(c,w,fill=(255,217,61,255) if key else (255,255,255,255),stroke_width=14,stroke_fill=(20,12,8,255),**kw)
    return im
blank=Image.new("RGBA",(W,H),(0,0,0,0)); blank.save(out+"/blank.png")
lst=[]; t=0.0
for i,(w,a,b) in enumerate(words):
    w=w.strip('.,!?:;"')
    nxt=words[i+1][1] if i+1<len(words) else dur
    end=min(nxt,b+0.12) if nxt-b<0.35 else b+0.05
    if a>t+0.001: lst.append(("blank.png",a-t))
    start=max(a,t); 
    p="w%03d.png"%i; img(w,w in KEY).save(out+"/"+p)
    lst.append((p,max(0.04,end-start))); t=max(end,start+0.04)
if t<dur: lst.append(("blank.png",dur-t))
with open(out+"/list.txt","w") as f:
    for p,d in lst: f.write("file '%s'\nduration %.3f\n"%(p,d))
    f.write("file '%s'\n"%lst[-1][0])
print(len(lst))
