import json,sys,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1080,1920
raw=json.load(open(sys.argv[1])); out=sys.argv[2]; ttf=sys.argv[3]; dur=float(sys.argv[4]); sp=float(sys.argv[5])
ws=raw.get('words',raw) if isinstance(raw,dict) else raw
ws=[(w['text'],w['start']/sp,w['end']/sp) for w in ws if w.get('type','word')=='word']
KEY={"hole","shack","stinks","flies","fills","sewer","poop","stuck","pipe","bucket","water","smell","s","bend","siphon","gurgle","tank","stopper","handle","float","air","roof","breathes","seat","lid","toilet","congratulations","waste","sucks","chimney"}
SMALL={"a","the","in","to","of","it","and","you","an","at","up","on","is","so","but","with","that","it's","that's","your","you've","your"}
groups=[]; i=0
while i<len(ws):
    t,a,b=ws[i]
    if t.lower().strip('.,!?') in SMALL and i+1<len(ws) and ws[i+1][1]-b<0.35 and not t[-1] in '.,!?':
        t2,a2,b2=ws[i+1]; groups.append((t+" "+t2,a,b2)); i+=2
    else: groups.append((t,a,b)); i+=1
os.makedirs(out,exist_ok=True)
font=ImageFont.truetype(ttf,150,layout_engine=ImageFont.Layout.RAQM)
def img(w,key):
    im=Image.new("RGBA",(W,H),(0,0,0,0)); sh=Image.new("RGBA",(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sh)
    c=(W//2,int(H*0.62)); kw=dict(font=font,anchor="mm",language="en")
    sd.text((c[0]+6,c[1]+12),w,fill=(0,0,0,200),stroke_width=16,stroke_fill=(0,0,0,200),**kw)
    sh=sh.filter(ImageFilter.GaussianBlur(10)); im.alpha_composite(sh)
    ImageDraw.Draw(im).text(c,w,fill=(255,217,61,255) if key else (255,255,255,255),stroke_width=14,stroke_fill=(20,12,8,255),**kw)
    return im
Image.new("RGBA",(W,H),(0,0,0,0)).save(out+"/blank.png")
lst=[]; t=0.0
for i,(w,a,b) in enumerate(groups):
    clean=w.strip('.,!?:;"')
    key=any(x.strip('.,!?').lower().replace("’","'") in KEY for x in clean.split())
    nxt=groups[i+1][1] if i+1<len(groups) else dur
    end=min(nxt,b+0.12) if nxt-b<0.35 else b+0.05
    if a>t+0.001: lst.append(("blank.png",a-t))
    start=max(a,t); p="w%03d.png"%i; img(clean,key).save(out+"/"+p)
    lst.append((p,max(0.06,end-start))); t=max(end,start+0.06)
if t<dur: lst.append(("blank.png",dur-t))
with open(out+"/list.txt","w") as f:
    for p,d in lst: f.write("file '%s'\nduration %.3f\n"%(p,d))
    f.write("file '%s'\n"%lst[-1][0])
print(len(lst))
