# Compose the keyboard video (from monster/mcompose.py): voice edit (pause cuts), one-word captions, hook titles,
# labels, follow pop-up v5 over the running picture (common/follow_pop.py), quiet SFX on visible events, loudness.
# usage: python3 fcompose.py clean.mp4 out.mp4 [seconds]
import json,subprocess,math,os,sys,re
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(D)
E=json.load(open(os.path.join(D,os.environ.get('FE','edit.json')))); FPS=30; W,H=1080,1920
SRC,OUTF=sys.argv[1],sys.argv[2]; DUR=float(sys.argv[3]) if len(sys.argv)>3 else E['end']
TMP='/tmp/fcomp'; os.makedirs(TMP,exist_ok=True)
PD=os.path.join(R,'popcorn'); FHE=os.path.join(PD,'rubik-he.ttf'); FLA=os.path.join(PD,'rubik-la.ttf')
def heb(t): return t.replace("'","\u05f3")   # the Hebrew font has geresh but no ASCII apostrophe
def fnt(txt,s): return ImageFont.truetype(FLA if re.match(r'^[\dA-Za-z,.°]+$',txt) else FHE,s)
# ---------------- audio ----------------
VO=os.path.join(D,os.environ.get('VO','voice_v3.mp3')); FOL=os.path.join(R,'common',os.environ.get('FOLA','follow3s_v4.mp3'))
vd=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',VO]))
kept=[]; s0=0.0
for a,b in E['cuts']: kept.append((s0,a)); s0=b
kept.append((s0,vd))
fc=''; la=[]
for i,(a,b) in enumerate(kept): fc+=f'[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,areverse,afade=t=in:d=0.012,areverse[a{i}];'; la.append(f'[a{i}]')
T=E['tempo']
fc+=''.join(la)+f'concat=n={len(la)}:v=0:a=1,atempo={T}[A];'
fc+=f'anullsrc=r=44100:cl=mono,atrim=0:{E["head"]:.4f}[s0];[A]aresample=44100,aformat=channel_layouts=mono[A2];[s0][A2]concat=n=2:v=0:a=1,apad,atrim=0:{DUR:.3f}[voice]'
subprocess.check_call(['ffmpeg','-y','-v','error','-i',VO,'-filter_complex',fc,'-map','[voice]','-ar','44100',f'{TMP}/voice.wav'])
# sfx: (source, time, gain). Placed on visible events, in gaps after the cue word, very quiet.
WD=E['words']
def wend(prefix):
    for a,b,w in WD:
        if w.startswith(prefix): return b
SX=os.path.join(R,'sfxlib')
SH={s[1]:s for s in E['shots']}
def shot_at(scn,u,k=0):
    s=[x for x in E['shots'] if x[1]==scn][k]; return s[0]+(s[4]-s[0])*u
WSH=os.path.join(SX,'whoosh-short.mp3')
sys.path.insert(0,os.path.join(R,'common')); import follow_card11 as FC   # follow card v11 (Levi 21.12), replaces follow_pop v6
CIN,CTAP=E.get('card_in'),E.get('tap')
THUD="aevalsrc='0.8*sin(2*PI*(120-60*t)*t)*exp(-16*t)':d=0.3:s=44100"
POP="aevalsrc='0.5*sin(2*PI*(600+900*t)*t)*exp(-14*t)':d=0.25:s=44100"
SHIM="aevalsrc='0.25*sin(2*PI*880*t)*sin(2*PI*6*t)':d=1.0:s=44100,afade=t=in:d=0.2,afade=t=out:st=0.7:d=0.3"
HUMB="aevalsrc='0.2*sin(2*PI*140*t)+0.1*sin(2*PI*210*t)':d=1.2:s=44100,afade=t=in:d=0.2,afade=t=out:st=0.9:d=0.3"
ev=[]
for st_,s_,a_,b_,en_ in E['shots'][1:]: ev.append((WSH,st_-0.08,0.04))
RING="aevalsrc='0.35*sin(2*PI*1800*t)*gt(sin(2*PI*14*t),0)':d=0.9:s=44100,afade=t=out:st=0.6:d=0.3"
CLACK="anoisesrc=d=0.09:c=white:a=0.9:r=44100,highpass=f=1800,afade=t=out:st=0.01:d=0.08"
CLASH="aevalsrc='0.5*(sin(2*PI*1320*t)+0.7*sin(2*PI*2093*t)+0.5*sin(2*PI*3170*t))*exp(-9*t)':d=0.7:s=44100"
KNOCK="aevalsrc='0.7*sin(2*PI*(220-80*t)*t)*exp(-22*t)':d=0.2:s=44100"
BELL="aevalsrc='0.4*(sin(2*PI*2400*t)+0.5*sin(2*PI*4800*t))*exp(-4*t)':d=1.2:s=44100"
ROOM="anoisesrc=d=60:c=brown:a=0.5:r=44100,lowpass=f=500"
KP=os.path.join(SX,'key-press.mp3'); TYP=os.path.join(SX,'typing.mp3'); CLS=os.path.join(SX,'click-soft.mp3'); SPK=os.path.join(SX,'sparkle.mp3')
ev+=[(ROOM,0.0,0.012)]
ev+=[(KP,shot_at(0,u),0.05) for u in (0.1,0.35,0.6,0.85)]+[(KP,shot_at(1,u),0.04) for u in (0.2,0.6)]
ev+=[(KNOCK,shot_at(2,0.1),0.06)]+[(KP,wend(x)-0.15,0.06) for x in ('A,','B,','C,','D,')]
ev+=[(WSH,shot_at(4,0.45),0.04),(CLACK,shot_at(4,0.92),0.10),(CLACK,shot_at(5,0.08),0.10)]
ev+=[(KP,shot_at(6,0.2),0.06),(KP,shot_at(6,0.32),0.06),(CLACK,shot_at(7,0.85),0.08),(CLACK,shot_at(7,0.9),0.08),(CLASH,shot_at(8,0.04),0.07)]
ev+=[(WSH,shot_at(9,u),0.03) for u in (0.1,0.3,0.5)]+[(KP,shot_at(9,u),0.05) for u in (0.6,0.8)]+[(WSH,shot_at(10,0.2),0.03),(KP,shot_at(10,0.7),0.05)]
ev+=[(BELL,shot_at(11,0.25),0.05),(SPK,shot_at(12,0.1),0.03)]
ev+=[(KP,shot_at(14,0.3),0.03),(TYP,shot_at(15,0.1),0.04),(CLS,shot_at(16,0.3),0.05)]
SFXONLY=os.environ.get('SFXONLY')          # English versions: the effects track alone (no narration, no card sounds)
if CIN is not None and not SFXONLY: ev+=[(p_,t_,v_*0.12) for t_,p_,v_ in FC.sfx(CIN,CTAP)]
ev=[e for e in ev if e[1]<DUR-0.2]
inp=['-i',f'{TMP}/voice.wav']; fc='[0:a]volume=0[v0];' if SFXONLY else ''; labs='[v0]' if SFXONLY else '[0:a]'
for j,(src,at,g) in enumerate(ev):
    if src.startswith('a') and not os.path.exists(src): inp+=['-f','lavfi','-i',src]
    else: inp+=['-i',src]
    ms=int(at*1000); fc+=f'[{j+1}:a]aformat=channel_layouts=mono,aresample=44100,volume={g},adelay={ms}|{ms}[e{j}];'; labs+=f'[e{j}]'
fc+=f'{labs}amix=inputs={len(ev)+1}:duration=first:normalize=0,atrim=0:{DUR:.3f}[au]'
subprocess.check_call(['ffmpeg','-y','-v','error']+inp+['-filter_complex',fc,'-map','[au]','-ar','48000',f'{TMP}/raw.wav'])
if SFXONLY:
    import shutil; shutil.copy(f'{TMP}/raw.wav',OUTF); print('sfx track',OUTF); sys.exit()
# two-pass loudness: -15 LUFS integrated, true peak under -1.5 dBTP
o=subprocess.run(['ffmpeg','-hide_banner','-i',f'{TMP}/raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
J=json.loads(o[o.rindex('{'):o.rindex('}')+1])
lf=f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={J['input_i']}:measured_TP={J['input_tp']}:measured_LRA={J['input_lra']}:measured_thresh={J['input_thresh']}:offset={J['target_offset']}:linear=true"
subprocess.check_call(['ffmpeg','-y','-v','error','-i',f'{TMP}/raw.wav','-af',lf+',alimiter=limit=0.89:level=false','-ar','48000',f'{TMP}/mix0.wav'])
# second pass: lift to -14 LUFS (Levi 21.12), true peak held under -1 dBTP by the limiter
o2=subprocess.run(['ffmpeg','-hide_banner','-i',f'{TMP}/mix0.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
I0=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o2)[-1]); g=-13.8-I0
subprocess.check_call(['ffmpeg','-y','-v','error','-i',f'{TMP}/mix0.wav','-af',f'volume={g:.2f}dB,alimiter=limit=0.84:level=false:attack=2:release=60','-ar','48000',f'{TMP}/mix.wav'])
# ---------------- captions ----------------
YEL=(255,217,61,255); WH=(255,255,255,255)
KEY=('הסדר','פסנתר','התנגשו','ונתקעו','1874','150','הטלפון')
caps=[]
for a,b,w in WD:
    if w=='@': caps[-1][1]=b; continue
    t=re.sub(r'[.,?!:]+$','',w)
    t=t.replace('\u05bc','').replace('\u05b0','').replace('\u05b5','').replace('\u05b8','').replace('\u05b7','').replace('\u05b9','').replace('\u05b4','')
    caps.append([a,b,t])
for i in range(len(caps)):
    nx=caps[i+1][0] if i+1<len(caps) else caps[i][1]+0.5
    caps[i][1]=min(nx,caps[i][1]+0.45)
cache={}
def word_layer(t,size=124):
    t=heb(t)
    k=(t,size)
    if k in cache: return cache[k]
    f=fnt(t,size); d0=ImageDraw.Draw(Image.new('RGBA',(8,8))); bb=d0.textbbox((0,0),t,font=f,stroke_width=11)
    w_,h_=bb[2]-bb[0]+60,bb[3]-bb[1]+60
    col=YEL if t in KEY else WH
    sh=Image.new('RGBA',(w_,h_),(0,0,0,0)); ImageDraw.Draw(sh).text((30-bb[0]+6,30-bb[1]+10),t,font=f,fill=(0,0,0,150),stroke_width=11,stroke_fill=(0,0,0,150)); sh=sh.filter(ImageFilter.GaussianBlur(9))
    im=Image.new('RGBA',(w_,h_),(0,0,0,0)); ImageDraw.Draw(im).text((30-bb[0],30-bb[1]),t,font=f,fill=col,stroke_width=11,stroke_fill=(12,12,12,255))
    sh.alpha_composite(im); cache[k]=sh; return sh
def paste(fr,l,cx,cy,sc=1.0,al=1.0):
    if sc!=1.0: l=l.resize((max(1,int(l.width*sc)),max(1,int(l.height*sc))),Image.LANCZOS)
    if al<1: l=l.copy(); l.putalpha(l.getchannel('A').point(lambda p:int(p*al)))
    fr.alpha_composite(l,(int(cx-l.width/2),int(cy-l.height/2)))
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def back(x): x=max(0,min(1,x)); c=1.4; return 1+(c+1)*(x-1)**3+c*(x-1)**2
CAPY=1235
CAPY_SHOT={s:1440 for s in range(0,17)}   # lowest safe spot (rule: never below 1450, platform UI under ~1520); subject sits above it
def capy(t):
    for st,s,t0,t1,en in E['shots']:
        if st<=t<en: return CAPY_SHOT.get(s,CAPY)
    return CAPY
# hook title + channel tag
FT=ImageFont.truetype(FHE,96)
def tl(t,col,s=96,ff=None):
    t=heb(t)
    f=ImageFont.truetype(ff or FHE,s); d0=ImageDraw.Draw(Image.new('RGBA',(8,8))); bb=d0.textbbox((0,0),t,font=f,stroke_width=10)
    im=Image.new('RGBA',(bb[2]-bb[0]+40,bb[3]-bb[1]+40),(0,0,0,0)); ImageDraw.Draw(im).text((20-bb[0],20-bb[1]),t,font=f,fill=col,stroke_width=10,stroke_fill=(12,12,12,255)); return im
def mixed(num,word,col,s):
    # RTL: the number is read first, so it sits on the right; digits come from the Latin font
    a=tl(num,col,s,FLA); b=tl(word,col,s); im=Image.new('RGBA',(a.width+b.width-10,max(a.height,b.height)),(0,0,0,0))
    im.alpha_composite(b,(0,im.height-b.height)); im.alpha_composite(a,(b.width-10,im.height-a.height-int(s*0.04))); return im
H1=tl(os.environ.get('H1T','למה המקלדת'),WH,104)
HA=0.02; HB=[w for w in WD if w[2].startswith(os.environ.get('HBW','היו'))][0][0]-0.05
HE=[w for w in WD if w[2].startswith(os.environ.get('HEW','הסדר.'))][0][1]+0.2   # both titles stay up until the hairs snap
CHANNEL=os.environ.get('CHANNEL','the.dan.studio')
TAGT=tl(CHANNEL,WH,58,FLA if re.match(r'^[\x00-\x7f]+$',CHANNEL) else None)
def tag():
    w_=TAGT.width+110; im=Image.new('RGBA',(w_,120),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((4,14,w_-4,106),46,fill=(10,70,52,225),outline=(255,255,255,200),width=4)
    d.rounded_rectangle((w_-92,36,w_-44,84),8,fill=(214,150,70,255)); d.polygon([(w_-98,38),(w_-68,22),(w_-38,38)],fill=(240,185,100,255))
    im.alpha_composite(TAGT,(18,60-TAGT.height//2)); return im
TAG=tag()
LAB=json.load(open(os.path.join(D,os.environ.get('LABELS','labels.json'))))
def runs_img(t_,size,col):
    """mixed Hebrew + numbers: the Hebrew font has no digits, so each run gets its own font, laid out right to left"""
    t_=heb(t_)
    parts=[r for r in re.findall(r'[\dA-Za-z,.°+":]+|[^\dA-Za-z,.°+":]+',t_) if r]
    ims=[]
    for r in parts:
        f=ImageFont.truetype(FLA if re.match(r'^[\dA-Za-z,.°+":]+$',r) else FHE,size); d0=ImageDraw.Draw(Image.new('RGBA',(8,8)))
        bb=d0.textbbox((0,0),r,font=f); asc,desc=f.getmetrics(); im=Image.new('RGBA',(max(1,bb[2]-bb[0])+(int(size*0.14)*(r.endswith(' ')+r.startswith(' '))),asc+desc),(0,0,0,0))
        ImageDraw.Draw(im).text((-bb[0]+(int(size*0.14) if r.endswith(' ') else 0),0),r.strip(),font=f,fill=col); ims.append(im)
    W_=sum(i.width for i in ims)+3*(len(ims)-1); H_=max(i.height for i in ims); out=Image.new('RGBA',(W_,H_),(0,0,0,0)); x=W_
    for i in ims: x-=i.width; out.alpha_composite(i,(x,H_-i.height)); x-=3
    return out
def label(t_,col=YEL,ptr=True):
    ti=runs_img(t_,74,col); bb=ti.getbbox() or (0,0,ti.width,ti.height); ti=ti.crop(bb)
    w_,h_=ti.width+64,ti.height+44; im=Image.new('RGBA',(w_,h_+34),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,w_-1,h_),26,fill=(12,12,12,215),outline=col,width=5)
    if ptr: d.polygon([(w_//2-20,h_-2),(w_//2+20,h_-2),(w_//2,h_+30)],fill=col)
    im.alpha_composite(ti,(32,22)); return im
LABI={}
NPROF=os.environ.get('NPROF','')                  # the real number of videos in the profile on upload day
ENDL=label(f'עוד {NPROF} סרטונים כאלה בפרופיל',ptr=False) if NPROF else None
H2=tl(os.environ.get('H2T','לא לפי הסדר'),YEL,104)
def overlay(fr,t,raw):
    if HA<=t<HE+0.2:      # hook: two lines, the second lands on "הוא"
        a=ease((t-HA)/0.2)*(1-ease((t-HE)/0.2))
        paste(fr,H1,540,260,back((t-HA)/0.3),a)
        if t>=HB: paste(fr,H2,540,400,back((t-HB)/0.3),a)
    if os.environ.get('TAGON') and 1.8<=t<3.5:                 # channel tag at the start: off by default (Levi 13.12)
        a=ease((t-1.8)/0.25)*(1-ease((t-3.25)/0.25)); paste(fr,TAG,540,300-40*(1-ease((t-1.8)/0.3)),1.0,a)
    for txt_,a_,b_,x_,y_ in LAB:
        if a_<=t<b_:
            if txt_ not in LABI: LABI[txt_]=label(txt_)
            al=ease((t-a_)/0.15)*(1-ease((t-(b_-0.15))/0.15)); paste(fr,LABI[txt_],x_,y_-30*(1-ease((t-a_)/0.25)),back((t-a_)/0.25)*0.2+0.8,al)
    if CIN is not None: FC.draw(fr,t,CIN,CTAP)
    if NPROF and t>=E['end']-1.0:                  # profile-entry line in the last second (Levi 21.12 04:29)
        a=ease((t-(E['end']-1.0))/0.2); paste(fr,ENDL,540,330,back((t-(E['end']-1.0))/0.3)*0.2+0.8,a)
    if CIN is not None and FC.visible(t,CIN,CTAP): return fr   # the card carries the line, no captions under it
    for a,b,w in caps:
        if a<=t<b:
            txt=w
            l=word_layer(txt); k=(t-a)/0.10; sc=0.90+0.10*ease(k)
            paste(fr,l,540,capy(t),sc,min(1,0.4+0.6*ease(k))); break
    return fr
pr=subprocess.Popen(['ffmpeg','-v','error','-i',SRC,'-t',f'{DUR:.3f}','-vf','fps=30,scale=1080:1920','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
pw=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',f'{TMP}/mix.wav',
    '-c:v','libx264','-preset','medium','-crf','18','-maxrate','15M','-bufsize','30M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-t',f'{DUR:.3f}',OUTF],stdin=subprocess.PIPE)
n=0; last=None
while True:
    buf=pr.stdout.read(W*H*3)
    if len(buf)<W*H*3: break
    raw=np.frombuffer(buf,np.uint8).reshape(H,W,3); last=raw
    fr=overlay(Image.fromarray(raw).convert('RGBA'),n/FPS,raw)
    pw.stdin.write(fr.convert('RGB').tobytes()); n+=1
while n<int(round(DUR*FPS)) and last is not None:      # pad if the picture is a frame short
    fr=overlay(Image.fromarray(last).convert('RGBA'),n/FPS,last); pw.stdin.write(fr.convert('RGB').tobytes()); n+=1
pw.stdin.close(); pw.wait(); print('frames',n)
