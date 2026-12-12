import json,subprocess,math,random,os
from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920; NF=len(os.listdir("bg"))
FP="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(s): return ImageFont.truetype(FP,s)
def text_layer(txt,size,fill,stroke=0,pad=30):
    f=font(size); d0=ImageDraw.Draw(Image.new("RGBA",(10,10))); ws=txt.split(" "); sp=d0.textlength(" ",font=f); wd=[d0.textlength(x,font=f) for x in ws]
    tw=int(sum(wd)+sp*(len(ws)-1)); im=Image.new("RGBA",(tw+pad*2,int(size*1.5)+pad*2),(0,0,0,0)); d=ImageDraw.Draw(im); x=pad+tw
    for x_,l in zip(ws,wd):
        x-=l; d.text((x,pad),x_,font=f,fill=fill,stroke_width=stroke,stroke_fill=(0,0,0,255)); x-=sp
    return im
def back(t): t=max(0,min(1,t)); c=1.70158; return 1+(c+1)*(t-1)**3+c*(t-1)**2
def ease(t): t=max(0,min(1,t)); return 1-(1-t)**3
def paste(fr,layer,cx,cy,scale=1.0,alpha=1.0,rot=0):
    if scale<=0.01 or alpha<=0.01: return
    l=layer if scale==1 else layer.resize((max(1,int(layer.width*scale)),max(1,int(layer.height*scale))),Image.LANCZOS)
    if rot: l=l.rotate(rot,expand=True,resample=Image.BICUBIC)
    if alpha<1: l=l.copy(); l.putalpha(l.getchannel("A").point(lambda p:int(p*alpha)))
    fr.alpha_composite(l,(int(cx-l.width/2),int(cy-l.height/2)))
def pill(wd,ht,col):
    im=Image.new("RGBA",(wd+8,ht+8),(0,0,0,0)); ImageDraw.Draw(im).rounded_rectangle((4,4,wd+4,ht+4),ht//2,fill=col); return im
def stroke(d,pts,frac,col,width):
    """partial polyline with round caps and round joins"""
    if frac<=0: return
    L=[math.dist(pts[i],pts[i+1]) for i in range(len(pts)-1)]; tot=sum(L)*min(1,frac); acc=0; r=width/2
    dot=lambda p: d.ellipse((p[0]-r,p[1]-r,p[0]+r,p[1]+r),fill=col)
    dot(pts[0])
    for i in range(len(pts)-1):
        if acc+L[i]<=tot: d.line([pts[i],pts[i+1]],fill=col,width=width); dot(pts[i+1])
        else:
            k=(tot-acc)/L[i]; q=(pts[i][0]+(pts[i+1][0]-pts[i][0])*k,pts[i][1]+(pts[i+1][1]-pts[i][1])*k); d.line([pts[i],q],fill=col,width=width); dot(q); break
        acc+=L[i]
def check(cx,cy,s=1.0):
    """small rounded tick as a smooth curve: short down-stroke, soft corner, long up-stroke"""
    P=[(-17,1),(-11,8),(-6,13),(-3,14),(0,12),(6,4),(13,-7),(19,-15)]
    return [(cx+x*s,cy+y*s) for x,y in P]
def bg(i): return Image.open(f"bg/b{min(i+1,NF):04d}.jpg").convert("RGBA").resize((W,H),Image.BILINEAR)
YEL=(255,224,40,255); RED=(235,45,60,255); WH=(255,255,255,255)
L_p=pill(580,92,YEL); L_pt=text_layer("רגע לפני שממשיכים",52,(20,20,20,255))
L1=text_layer("כל יום דבר אחד",86,WH,8); L2=text_layer("שלא ידעת איך",86,WH,8); L3=text_layer("משהו חדש",86,YEL,8)
L_btn=pill(440,116,RED); L_bt=text_layer("עקבו",68,WH)
random.seed(4); conf=[(random.uniform(0,6.28),random.uniform(260,620),random.choice([YEL,WH,RED,(90,220,160,255)]),random.uniform(10,22)) for _ in range(34)]
def arrow(d,t,x0,y0,x1,y1):
    k=ease(t)
    if k<=0: return
    xe=x0+(x1-x0)*k; ye=y0+(y1-y0)*k; stroke(d,[(x0,y0),(xe,ye)],1,YEL,24)
    if k>0.85:
        a=math.atan2(y1-y0,x1-x0); d.polygon([(xe+60*math.cos(a),ye+60*math.sin(a)),(xe+55*math.cos(a+2.3),ye+55*math.sin(a+2.3)),(xe+55*math.cos(a-2.3),ye+55*math.sin(a-2.3))],fill=YEL)
def v1(i):
    t=i/30; fr=bg(i)
    yy=610-260*(1-back((t-0.05)/0.35)); paste(fr,L_p,540,yy,1.0,ease((t-0.05)/0.2)); paste(fr,L_pt,540,yy+2,1.0,ease((t-0.05)/0.2))
    for k,(L,y) in enumerate(((L1,780),(L2,890),(L3,1000))): paste(fr,L,540,y,back((t-0.45-0.18*k)/0.3),1.0,(1-ease((t-0.45-0.18*k)/0.3))*-6)
    s=back((t-1.2)/0.35)*(1+0.04*math.sin(t*9)); paste(fr,L_btn,540,1190,s); paste(fr,L_bt,575,1190,s)
    d=ImageDraw.Draw(fr); stroke(d,check(418,1190,1.25),(t-1.55)/0.25,WH,9)
    bt=t-1.75
    if 0<bt<0.9:
        for a,r,c,sz in conf:
            rr=r*ease(bt/0.6); al=max(0,1-bt/0.9); x=540+math.cos(a)*rr; y=1190+math.sin(a)*rr*0.6+260*bt*bt; d.ellipse((x-sz*al,y-sz*al,x+sz*al,y+sz*al),fill=c)
    bo=14*abs(math.sin(9*t)) if t>2.3 else 0; arrow(d,(t-1.95)/0.3,470-bo,1300+bo,170-bo,1650+bo); return fr
L_name=text_layer("מחוץ לקופסה",64,WH,6); L_sub=text_layer("כל יום דבר אחד שלא ידעת",50,(230,230,230,255),5); L_sub2=text_layer("איך הוא באמת עובד",50,YEL,5)
L_f1=pill(420,110,RED); L_f1t=text_layer("עקוב +",62,WH); L_f2=pill(420,110,WH); L_f2t=text_layer("עוקב",62,(20,20,20,255))
def avatar():
    im=Image.new("RGBA",(260,260),(0,0,0,0)); d=ImageDraw.Draw(im); d.ellipse((4,4,256,256),fill=(12,95,70,255),outline=WH,width=8)
    d.rounded_rectangle((78,96,182,186),12,fill=(200,140,70,255)); d.polygon([(70,96),(130,60),(190,96)],fill=(230,170,90,255)); return im
L_av=avatar()
def v2(i):
    t=i/30; fr=bg(i)
    paste(fr,L_p,540,560,back((t-0.05)/0.3)); paste(fr,L_pt,540,562,back((t-0.05)/0.3))
    paste(fr,L_av,540,790,back((t-0.3)/0.35)); paste(fr,L_name,540,975+40*(1-ease((t-0.5)/0.3)),1.0,ease((t-0.5)/0.3))
    paste(fr,L_sub,540,1075+40*(1-ease((t-0.7)/0.3)),1.0,ease((t-0.7)/0.3)); paste(fr,L_sub2,540,1150+40*(1-ease((t-0.85)/0.3)),1.0,ease((t-0.85)/0.3))
    tap=2.0; pressed=t>=tap; sq=1-0.08*max(0,1-abs(t-tap)/0.12); s=back((t-1.2)/0.3)*sq
    if not pressed: paste(fr,L_f1,540,1320,s); paste(fr,L_f1t,540,1320,s)
    else: paste(fr,L_f2,540,1320,s); paste(fr,L_f2t,572,1320,s)
    d=ImageDraw.Draw(fr)
    if pressed: stroke(d,check(432,1320,1.2),(t-tap-0.05)/0.22,(20,150,95,255),9)
    if 1.6<t<tap+0.4:
        k=ease((t-1.6)/0.35); cx=540+220*(1-k); cy=1320+260*(1-k); r=46*(1-0.25*max(0,1-abs(t-tap)/0.12)); d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=WH,width=8); d.ellipse((cx-r*0.5,cy-r*0.5,cx+r*0.5,cy+r*0.5),fill=(255,255,255,170))
    if tap<t<tap+0.5:
        rr=80+420*ease((t-tap)/0.5); al=int(255*(1-(t-tap)/0.5)); d.ellipse((540-rr,1320-rr*0.5,540+rr,1320+rr*0.5),outline=(255,255,255,al),width=6)
    bo=14*abs(math.sin(9*t)) if t>2.9 else 0; arrow(d,(t-2.55)/0.3,440-bo,1420+bo,170-bo,1660+bo); return fr
B1=text_layer("כל יום",86,WH,8); B2=text_layer("מסבירים פה",86,WH,8); LAB=text_layer("רגע לפני שממשיכים",56,YEL,6)
B3a=text_layer("משהו חדש",86,WH,8); B3b=text_layer("משהו חדש",86,(20,20,20,255),0)
S=1.9
PT=[(0,0.3),(0.2,0.6),(0.6,0.75),(1.5,0.85),(2.0,1.3),(2.72,1.4),(3.4,2.9),(9,8.5)]
def tm(rt):
    for (a,b),(c,d) in zip(PT,PT[1:]):
        if rt<=c: return b+(d-b)*(rt-a)/(c-a)
def v3(i,base=None):
    rt=i/30; t=tm(rt); fr=base if base is not None else bg(i); d=ImageDraw.Draw(fr)
    paste(fr,LAB,540+500*(1-ease((t-0.05)/0.3)),600,1.0,ease((t-0.05)/0.25)); d=ImageDraw.Draw(fr); stroke(d,[(250,655),(830,655)],(t-0.3)/0.25,YEL,8)
    for k,(L,y) in enumerate(((B1,780),(B2,890))): paste(fr,L,540,y+30*(1-ease((t-0.5-0.15*k)/0.25)),1.0,ease((t-0.5-0.15*k)/0.25))
    hk=ease((t-1.05)/0.3)
    if hk>0: d=ImageDraw.Draw(fr); d.rounded_rectangle((780-480*hk,952,780,1052),18,fill=(255,224,40,235))
    paste(fr,B3b if t>1.2 else B3a,540,1000,1.0,ease((t-0.8)/0.25))
    paste(fr,L_btn,540,1210,back((t-1.4)/0.3)); paste(fr,L_bt,575,1210,back((t-1.4)/0.3)); d=ImageDraw.Draw(fr)
    stroke(d,check(418,1210,1.25),(t-1.7)/0.22,WH,9)
    ring=[(540+300*math.cos(a)+10*math.sin(3*a),1210+100*math.sin(a)+6*math.cos(5*a)) for a in [(-2.2+k*0.13) for k in range(56)]]
    stroke(d,ring,(t-1.9)/0.45,YEL,9)
    bo=14*abs(math.sin(9*rt)) if t>2.7 else 0; arrow(d,(t-2.35)/0.3,470-bo,1340+bo,170-bo,1660+bo); return fr

# v4 (Levi 12.12.2026): no arrow, no scribbled ring. The follow button is the hero:
# soft shadow, pop-in with a little overshoot, a light sweep, then a press -> it turns into "עוקבים" with a tick that draws itself.
def _btn(wd,ht,col,shadow=True):
    from PIL import ImageFilter
    im=Image.new("RGBA",(wd+80,ht+90),(0,0,0,0))
    if shadow:
        from PIL import ImageFilter
        sh=Image.new("RGBA",im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((40,52,wd+40,ht+52),ht//2,fill=(0,0,0,120))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d=ImageDraw.Draw(im); d.rounded_rectangle((40,36,wd+40,ht+36),ht//2,fill=col)
    # top highlight band for a soft 3D feel
    hl=Image.new("RGBA",im.size,(0,0,0,0)); ImageDraw.Draw(hl).rounded_rectangle((52,42,wd+28,36+ht*0.46),ht//3,fill=(255,255,255,40)); im.alpha_composite(hl.filter(ImageFilter.GaussianBlur(5)))
    return im
BW,BH=470,124
V4_RED=_btn(BW,BH,RED); V4_WHT=_btn(BW,BH,(250,250,250,255))
V4_T1=text_layer("עקבו",70,WH); V4_T2=text_layer("עוקבים",70,(25,25,25,255))
def _sweep(fr,cx,cy,k):
    if not 0<k<1: return
    from PIL import ImageFilter
    m=Image.new("L",(BW,BH),0); ImageDraw.Draw(m).rounded_rectangle((0,0,BW-1,BH-1),BH//2,fill=255)
    g=Image.new("L",(BW,BH),0); x=-160+(BW+320)*k; ImageDraw.Draw(g).polygon([(x,0),(x+70,0),(x+20,BH),(x-50,BH)],fill=150)
    g=g.filter(ImageFilter.GaussianBlur(10)); from PIL import ImageChops; a=ImageChops.multiply(g,m)
    l=Image.new("RGBA",(BW,BH),(255,255,255,0)); l.putalpha(a); fr.alpha_composite(l,(int(cx-BW/2),int(cy-BH/2)))
def v4(i,base=None):
    rt=i/30; t=tm(rt); fr=base if base is not None else bg(i); d=ImageDraw.Draw(fr)
    paste(fr,LAB,540+500*(1-ease((t-0.05)/0.3)),600,1.0,ease((t-0.05)/0.25)); d=ImageDraw.Draw(fr); stroke(d,[(250,655),(830,655)],(t-0.3)/0.25,YEL,8)
    for k,(L,y) in enumerate(((B1,780),(B2,890))): paste(fr,L,540,y+30*(1-ease((t-0.5-0.15*k)/0.25)),1.0,ease((t-0.5-0.15*k)/0.25))
    hk=ease((t-1.05)/0.3)
    if hk>0: d=ImageDraw.Draw(fr); d.rounded_rectangle((780-480*hk,952,780,1052),18,fill=(255,224,40,235))
    paste(fr,B3b if t>1.2 else B3a,540,1000,1.0,ease((t-0.8)/0.25))
    CY=1250; pop=back((rt-1.55)/0.32); pr=rt-2.45          # times in real seconds: pop at 1.55 s, press at 2.45 s (on the word 'תעקבו')
    press=1-0.07*math.sin(math.pi*max(0,min(1,pr/0.18))) if 0<pr<0.18 else 1.0
    sc=pop*press; done=pr>=0.09
    if sc>0.01:
        paste(fr,V4_WHT if done else V4_RED,540,CY+5,sc)
        if not done:
            paste(fr,V4_T1,555,CY,sc)
            d=ImageDraw.Draw(fr); pl=ease((rt-1.8)/0.2)
            if pl>0: d.line((420-18*pl,CY,420+18*pl,CY),fill=WH,width=10); d.line((420,CY-18*pl,420,CY+18*pl),fill=WH,width=10)
            _sweep(fr,540,CY,(rt-1.95)/0.4)
        else:
            paste(fr,V4_T2,575,CY,sc); d=ImageDraw.Draw(fr); stroke(d,check(410,CY,1.35),(pr-0.09)/0.22,(30,170,90,255),10)
    if 0<pr<0.55:  # soft glow ring expanding from the button after the press
        k=pr/0.55; d=ImageDraw.Draw(fr); al=int(170*(1-k)); w2=BW/2+60*k; h2=BH/2+40*k
        d.rounded_rectangle((540-w2,CY+5-h2,540+w2,CY+5+h2),int(h2),outline=(255,224,40,al),width=5)
    return fr


N=105
os.makedirs("s5",exist_ok=True)
for i in range(N): v3(i).convert("RGB").save(f"s5/f{i:04d}.jpg",quality=92)
subprocess.check_call(["ffmpeg","-y","-v","error","-framerate","30","-i","s5/f%04d.jpg","-i","fin.wav","-filter_complex","[1:a]loudnorm=I=-16:TP=-1.5,aresample=44100,apad[a]","-map","0:v","-map","[a]","-t","3.5","-c:v","libx264","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","follow_final.mp4"])
st=Image.new("RGB",(270*6,480))
for k,i in enumerate((3,22,48,66,86,103)): st.paste(Image.open(f"s5/f{i:04d}.jpg").resize((270,480)),(270*k,0))
st.save("strip_final.jpg")
