# Compose the salty-sea video (copied from dig/dcompose.py): voice edit (pause cuts, follow line inserted), one-word captions,
# hook title, channel tag, follow card v3 over a blurred freeze, quiet SFX on visible events, loudness.
# usage: python3 fcompose.py clean.mp4 out.mp4 [seconds]
import json,subprocess,math,os,sys,re
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(D)
E=json.load(open(os.path.join(D,os.environ.get('FE','edit.json')))); FPS=30; W,H=1080,1920
SRC,OUTF=sys.argv[1],sys.argv[2]; DUR=float(sys.argv[3]) if len(sys.argv)>3 else E['end']
TMP='/tmp/fcomp'; os.makedirs(TMP,exist_ok=True)
PD=os.path.join(R,'popcorn'); FHE=os.path.join(PD,'rubik-he.ttf'); FLA=os.path.join(PD,'rubik-la.ttf')
def fnt(txt,s): return ImageFont.truetype(FLA if re.match(r'^[\d,.°]+$',txt) else FHE,s)
# ---------------- audio ----------------
VO=os.path.join(D,os.environ.get('VO','voice_v1.mp3')); FOL=os.path.join(R,'common',os.environ.get('FOLA','follow3s_v4.mp3'))
vd=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',VO]))
kept=[]; s0=0.0
for a,b in E['cuts']: kept.append((s0,a)); s0=b
kept.append((s0,vd)); RF=E['follow_raw']
A=[(a,min(b,RF)) for a,b in kept if a<RF]; B_=[(max(a,RF),b) for a,b in kept if b>RF]
fc=''; la=[]; lb=[]
for i,(a,b) in enumerate(A): fc+=f'[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,areverse,afade=t=in:d=0.012,areverse[a{i}];'; la.append(f'[a{i}]')
for i,(a,b) in enumerate(B_): fc+=f'[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,areverse,afade=t=in:d=0.012,areverse[b{i}];'; lb.append(f'[b{i}]')
T=E['tempo']
fc+=''.join(la)+f'concat=n={len(la)}:v=0:a=1,atempo={T}[A];'+''.join(lb)+f'concat=n={len(lb)}:v=0:a=1,atempo={T}[B];'
FS=3.55/E['follow_len']
fc+=f'[1:a]atempo={FS:.4f},apad,atrim=0:{E["follow_len"]:.3f},asetpts=PTS-STARTPTS[F];'
def sil(n,d): return f'anullsrc=r=44100:cl=mono,atrim=0:{d:.4f}[{n}];'
fc+=sil('s0',E['head'])+sil('s1',E['pad'])+sil('s2',E['pad'])
fc+='[A]aresample=44100,aformat=channel_layouts=mono[A2];[B]aresample=44100,aformat=channel_layouts=mono[B2];[F]aresample=44100,aformat=channel_layouts=mono[F2];'
fc+=f'[s0][A2][s1][F2][s2][B2]concat=n=6:v=0:a=1,apad,atrim=0:{DUR:.3f}[voice]'
subprocess.check_call(['ffmpeg','-y','-v','error','-i',VO,'-i',FOL,'-filter_complex',fc,'-map','[voice]','-ar','44100',f'{TMP}/voice.wav'])
# sfx: (source, time, gain). Placed on visible events, in gaps after the cue word, very quiet.
WD=E['words']
def wend(prefix):
    for a,b,w in WD:
        if w.startswith(prefix): return b
SX=os.path.join(R,'sfxlib')
FLOW="anoisesrc=d=4.0:c=pink:a=0.5:r=44100,bandpass=f=700:w=1.2,afade=t=in:d=0.8,afade=t=out:st=3.2:d=0.8"
GURGLE="anoisesrc=d=1.6:c=brown:a=0.6:r=44100,lowpass=f=500,tremolo=f=9:d=0.6,afade=t=in:d=0.2,afade=t=out:st=1.0:d=0.6"
SH={s[1]:s for s in E['shots']}
def shot_start(scn,k=0): return [s[0] for s in E['shots'] if s[1]==scn][k]
def shot_at(scn,u): s=SH[scn]; return s[0]+(s[4]-s[0])*u
WSH=os.path.join(SX,'whoosh-short.mp3')
SHOWER="anoisesrc=d=4.0:c=pink:a=0.5:r=44100,highpass=f=900,lowpass=f=6000,afade=t=in:d=0.3,afade=t=out:st=3.4:d=0.6"
ev=[(WSH,0.02,0.05),(os.path.join(SX,'pop.mp3'),shot_at(1,0.43),0.05)]
for st_,s_,a_,b_,en_ in E['shots'][1:]:
    if s_ is not None and abs(st_-(E['follow_at']+E['follow_len']+E['pad']))>0.05: ev.append((WSH,st_-0.08,0.045))
SIZZLE="anoisesrc=d=1.8:c=white:a=0.5:r=44100,highpass=f=2500,lowpass=f=9000,tremolo=f=13:d=0.5,afade=t=in:d=0.2,afade=t=out:st=1.3:d=0.5"
WHIRR="anoisesrc=d=2.9:c=pink:a=0.5:r=44100,bandpass=f=450:w=0.9,tremolo=f=40:d=0.4,afade=t=in:d=0.3,afade=t=out:st=2.3:d=0.6"
POURS="anoisesrc=d=2.6:c=brown:a=0.5:r=44100,lowpass=f=700,afade=t=in:d=0.3,afade=t=out:st=2.0:d=0.6"
WAVES="anoisesrc=d=3.0:c=pink:a=0.5:r=44100,lowpass=f=900,tremolo=f=0.6:d=0.7,afade=t=in:d=0.5,afade=t=out:st=2.2:d=0.8"
RAIN="anoisesrc=d=3.0:c=white:a=0.4:r=44100,highpass=f=3000,lowpass=f=9000,afade=t=in:d=0.4,afade=t=out:st=2.3:d=0.7"
BUBL="anoisesrc=d=2.5:c=brown:a=0.5:r=44100,lowpass=f=600,tremolo=f=7:d=0.8,afade=t=in:d=0.3,afade=t=out:st=1.8:d=0.7"
ev+=[(WAVES,0.1,0.04),(os.path.join(SX,'pop.mp3'),shot_at(2,0.35),0.04),(RAIN,shot_at(4,0.55),0.03),(os.path.join(SX,'pop.mp3'),shot_at(6,0.3),0.04),
     (BUBL,shot_start(8),0.04),(os.path.join(SX,'chime.mp3'),shot_at(9,0.6),0.03),(WAVES,shot_start(1,1),0.04)]
ev=[e for e in ev if e[1]<DUR-0.2]
inp=['-i',f'{TMP}/voice.wav']; fc=''; labs='[0:a]'
for j,(src,at,g) in enumerate(ev):
    if src.startswith('a') and not os.path.exists(src): inp+=['-f','lavfi','-i',src]
    else: inp+=['-i',src]
    ms=int(at*1000); fc+=f'[{j+1}:a]aformat=channel_layouts=mono,aresample=44100,volume={g},adelay={ms}|{ms}[e{j}];'; labs+=f'[e{j}]'
fc+=f'{labs}amix=inputs={len(ev)+1}:duration=first:normalize=0,atrim=0:{DUR:.3f}[au]'
subprocess.check_call(['ffmpeg','-y','-v','error']+inp+['-filter_complex',fc,'-map','[au]','-ar','48000',f'{TMP}/raw.wav'])
# two-pass loudness: -15 LUFS integrated, true peak under -1.5 dBTP
o=subprocess.run(['ffmpeg','-hide_banner','-i',f'{TMP}/raw.wav','-af','loudnorm=I=-15:TP=-2.0:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
J=json.loads(o[o.rindex('{'):o.rindex('}')+1])
lf=f"loudnorm=I=-15:TP=-2.0:LRA=11:measured_I={J['input_i']}:measured_TP={J['input_tp']}:measured_LRA={J['input_lra']}:measured_thresh={J['input_thresh']}:offset={J['target_offset']}:linear=true"
subprocess.check_call(['ffmpeg','-y','-v','error','-i',f'{TMP}/raw.wav','-af',lf+',alimiter=limit=0.80:level=false','-ar','48000',f'{TMP}/mix.wav'])
# ---------------- captions ----------------
YEL=(255,217,61,255); WH=(255,255,255,255)
KEY=('מלוח','הנהרות','מהנהרות','מתאדים','לעננים','כגשם','חומציות','מלחים','לנהרות','זוללים','נתרן','וכלור','מלח','קבוע','ליטר','יוצא')
caps=[]
for a,b,w in WD:
    if w=='@': caps[-1][1]=b; continue
    t=re.sub(r'[.,?!:]+$','',w)
    t=t.replace('\u05bc','').replace('\u05b0','').replace('\u05b5','').replace('\u05b8','').replace('\u05b7','').replace('\u05b9','').replace('\u05b4','')
    caps.append([a,b,t])
for i in range(len(caps)):
    nx=caps[i+1][0] if i+1<len(caps) else caps[i][1]+0.5
    caps[i][1]=min(nx,caps[i][1]+0.45)
FA,FB=E['follow_at']-E['pad'],E['follow_at']+E['follow_len']+E['pad']
cache={}
def word_layer(t,size=124):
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
CAPY_SHOT={1:1600,2:1600,3:1600,4:1640,5:1600,6:1600,7:1600,8:1600,9:1600,10:1600,11:1600}   # shots whose subject sits where the caption strip is: caption goes to the empty part of the frame
def capy(t):
    for st,s,t0,t1,en in E['shots']:
        if st<=t<en: return CAPY_SHOT.get(s,CAPY)
    return CAPY
# follow card v3 (approved) from common/follow_card.py, without its render-on-import tail
src=open(os.path.join(R,'common','follow_card.py')).read(); src=src[:src.index('\nN=105')]
os.makedirs(f'{TMP}/bg',exist_ok=True); Image.new('RGB',(8,8)).save(f'{TMP}/bg/b0001.jpg'); cwd=os.getcwd(); os.chdir(TMP)
G={}; exec(src,G); os.chdir(cwd)
# hook title + channel tag
FT=ImageFont.truetype(FHE,96)
def tl(t,col,s=96,ff=None):
    f=ImageFont.truetype(ff or FHE,s); d0=ImageDraw.Draw(Image.new('RGBA',(8,8))); bb=d0.textbbox((0,0),t,font=f,stroke_width=10)
    im=Image.new('RGBA',(bb[2]-bb[0]+40,bb[3]-bb[1]+40),(0,0,0,0)); ImageDraw.Draw(im).text((20-bb[0],20-bb[1]),t,font=f,fill=col,stroke_width=10,stroke_fill=(12,12,12,255)); return im
def mixed(num,word,col,s):
    # RTL: the number is read first, so it sits on the right; digits come from the Latin font
    a=tl(num,col,s,FLA); b=tl(word,col,s); im=Image.new('RGBA',(a.width+b.width-10,max(a.height,b.height)),(0,0,0,0))
    im.alpha_composite(b,(0,im.height-b.height)); im.alpha_composite(a,(b.width-10,im.height-a.height-int(s*0.04))); return im
H1=tl('למה הים מלוח',WH,104); H2=tl('והנהרות לא?',YEL,124)
HA=[w for w in WD if w[2].startswith('למה')][0][0]-0.08; HB=[w for w in WD if w[2].startswith('והנהרות')][0][0]-0.08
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
    parts=[r for r in re.findall(r'[\d,.°+"]+|[^\d,.°+"]+',t_) if r]
    ims=[]
    for r in parts:
        f=ImageFont.truetype(FLA if re.match(r'^[\d,.°+"]+$',r) else FHE,size); d0=ImageDraw.Draw(Image.new('RGBA',(8,8)))
        bb=d0.textbbox((0,0),r,font=f); asc,desc=f.getmetrics(); im=Image.new('RGBA',(max(1,bb[2]-bb[0])+(int(size*0.28) if r.endswith(' ') or r.startswith(' ') else 0),asc+desc),(0,0,0,0))
        ImageDraw.Draw(im).text((-bb[0]+(int(size*0.28) if r.endswith(' ') else 0),0),r.strip(),font=f,fill=col); ims.append(im)
    W_=sum(i.width for i in ims)+3*(len(ims)-1); H_=max(i.height for i in ims); out=Image.new('RGBA',(W_,H_),(0,0,0,0)); x=W_
    for i in ims: x-=i.width; out.alpha_composite(i,(x,H_-i.height)); x-=3
    return out
def label(t_,col=YEL):
    ti=runs_img(t_,74,col); bb=ti.getbbox() or (0,0,ti.width,ti.height); ti=ti.crop(bb)
    w_,h_=ti.width+64,ti.height+44; im=Image.new('RGBA',(w_,h_+34),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,w_-1,h_),26,fill=(12,12,12,215),outline=col,width=5)
    d.polygon([(w_//2-20,h_-2),(w_//2+20,h_-2),(w_//2,h_+30)],fill=col)
    im.alpha_composite(ti,(32,22)); return im
LABI={}
def overlay(fr,t,raw):
    # follow card window: blurred, darker freeze under the approved card
    if FA<=t<FB:
        k=ease((t-FA)/0.18)*(1-ease((t-(FB-0.15))/0.15))
        base=Image.fromarray(raw).filter(ImageFilter.GaussianBlur(2+16*k)).point(lambda p:int(p*(1-0.38*k))).convert('RGBA')
        i=int((t-(FA+E['pad']))*FPS*FS)
        if 0<=i<=106: base=G[os.environ.get('FCARD','v4')](i,base)
        return base
    if HA<=t<HB+1.2:      # hook: "4 months ... 2 minutes", each part lands on its word
        a=ease((t-HA)/0.2)*(1-ease((t-(HB+1.0))/0.2))
        paste(fr,H1,540,260,back((t-HA)/0.3),a)
        if t>=HB: paste(fr,H2,540,400,back((t-HB)/0.3),a)
    if os.environ.get('TAGON') and 1.8<=t<3.5:                 # channel tag at the start: off by default (Levi 13.12)
        a=ease((t-1.8)/0.25)*(1-ease((t-3.25)/0.25)); paste(fr,TAG,540,300-40*(1-ease((t-1.8)/0.3)),1.0,a)
    for txt_,a_,b_,x_,y_ in LAB:
        if a_<=t<b_:
            if txt_ not in LABI: LABI[txt_]=label(txt_)
            al=ease((t-a_)/0.15)*(1-ease((t-(b_-0.15))/0.15)); paste(fr,LABI[txt_],x_,y_-30*(1-ease((t-a_)/0.25)),back((t-a_)/0.25)*0.2+0.8,al)
    for a,b,w in caps:
        if a<=t<b:
            if a>=FA-0.05 and a<FB: break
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
