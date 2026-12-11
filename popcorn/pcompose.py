# Compose the popcorn video: voice edit (pause cuts, x1.07, follow line inserted), one-word captions,
# hook title, channel tag, follow card v3 over a blurred freeze, 6,700 counter, quiet SFX, loudness.
# usage: python3 pcompose.py clean.mp4 out.mp4 [seconds]
import json,subprocess,math,os,sys,re
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(D)
E=json.load(open(os.path.join(D,'edit.json'))); FPS=30; W,H=1080,1920
SRC,OUTF=sys.argv[1],sys.argv[2]; DUR=float(sys.argv[3]) if len(sys.argv)>3 else E['end']
TMP='/tmp/pcomp'; os.makedirs(TMP,exist_ok=True)
FHE=os.path.join(D,'rubik-he.ttf'); FLA=os.path.join(D,'rubik-la.ttf')
def fnt(txt,s): return ImageFont.truetype(FLA if re.match(r'^[\d,.°]+$',txt) else FHE,s)
# ---------------- audio ----------------
VO=os.path.join(D,'voice_short.mp3'); FOL=os.path.join(R,'common','follow3s.mp3')
vd=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',VO]))
kept=[]; s0=0.0
for a,b in E['cuts']: kept.append((s0,a)); s0=b
kept.append((s0,vd)); RF=E['follow_raw']
A=[(a,min(b,RF)) for a,b in kept if a<RF]; B_=[(max(a,RF),b) for a,b in kept if b>RF]
fc=''; la=[]; lb=[]
for i,(a,b) in enumerate(A): fc+=f'[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS[a{i}];'; la.append(f'[a{i}]')
for i,(a,b) in enumerate(B_): fc+=f'[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS[b{i}];'; lb.append(f'[b{i}]')
T=E['tempo']
fc+=''.join(la)+f'concat=n={len(la)}:v=0:a=1,atempo={T}[A];'+''.join(lb)+f'concat=n={len(lb)}:v=0:a=1,atempo={T}[B];'
fc+=f'[1:a]atrim=0:3.55,asetpts=PTS-STARTPTS[F];'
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
GAS="anoisesrc=d=1.2:c=pink:a=0.6:r=44100,bandpass=f=900:w=1.5,afade=t=in:d=0.25,afade=t=out:st=0.8:d=0.4"
LEAK="anoisesrc=d=3.6:c=white:a=0.4:r=44100,highpass=f=3500,lowpass=f=9000,afade=t=in:d=0.6,afade=t=out:st=2.6:d=1.0"
CRACK="aevalsrc=0.8*random(0)*exp(-t*60)+0.6*sin(2*PI*320*t)*exp(-t*35):d=0.25:s=44100"
STEAM="anoisesrc=d=2.2:c=white:a=0.5:r=44100,highpass=f=2500,afade=t=in:d=0.08,afade=t=out:st=0.6:d=1.5"
TICK="aevalsrc=0.6*sin(2*PI*1800*t)*exp(-t*90):d=0.06:s=44100"
SH={s[1]:s for s in E['shots']}
def shot_start(scn,k=0): return [s[0] for s in E['shots'] if s[1]==scn][k]
ev=[(os.path.join(SX,'pop.mp3'),0.05,0.16),(os.path.join(SX,'whoosh-short.mp3'),shot_start(2)-0.12,0.07),
    (GAS,shot_start(13)+0.05,0.05),(os.path.join(SX,'riser.mp3'),shot_start(4,1),0.05),(LEAK,shot_start(5)+0.2,0.035),
    (CRACK,wend('נכנעת')+0.04,0.10),(os.path.join(SX,'pop.mp3'),shot_start(7,1)+0.35,0.13),
    (os.path.join(SX,'pop.mp3'),wend('הפופ')+0.05,0.20),(STEAM,shot_start(18)+0.1,0.06),
    (os.path.join(SX,'pop.mp3'),wend('לברוח')+0.12,0.14)]
a6=[w for w in WD if w[2].startswith('6,700')][0][0]; b6=[w for w in WD if w[2].startswith('שנה')][0][0]
for k in range(8): ev.append((TICK,a6+(b6-a6)*k/8,0.035))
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
KEY=('גרעיני','תירס','קפוץ','לקפוץ','הפופ','מים','טיפת','קליפה','קשה','ואטומה','סיר','לחץ','לאדים','10','דולפת','בורחים','180°','נכנעת','קצף','החוצה','קופץ','רגל','שבועטת','מהירה','הצליל','נקרעה','השבר','האדים','6,700','לברוח','מתעמל')
caps=[]
for a,b,w in WD:
    if w=='@': caps[-1][1]=b; continue
    t=re.sub(r'[.,?!:]+$','',w)
    if t=='עשרה': t='10'
    if t.startswith('ב-180'): t='180°'
    caps.append([a,b,t])
for i in range(len(caps)):
    nx=caps[i+1][0] if i+1<len(caps) else caps[i][1]+0.5
    caps[i][1]=min(nx,caps[i][1]+0.45)
FA,FB=E['follow_at']-E['pad'],E['follow_at']+3.55+E['pad']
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
CAPY_SHOT={5:640,3:1540,4:540,21:1480,6:1520,7:1520,15:1520,11:1520,16:1460,18:430,14:1520}   # shots whose subject sits where the caption strip is: caption goes to the empty part of the frame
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
def tl(t,col,s=96):
    f=ImageFont.truetype(FHE,s); d0=ImageDraw.Draw(Image.new('RGBA',(8,8))); bb=d0.textbbox((0,0),t,font=f,stroke_width=10)
    im=Image.new('RGBA',(bb[2]-bb[0]+40,bb[3]-bb[1]+40),(0,0,0,0)); ImageDraw.Draw(im).text((20-bb[0],20-bb[1]),t,font=f,fill=col,stroke_width=10,stroke_fill=(12,12,12,255)); return im
H1=tl('אותה מחבת',WH); H2=tl('רק אחד יקפוץ',YEL)
TAGT=tl('מחוץ לקופסה',WH,58)
def tag():
    w_=TAGT.width+110; im=Image.new('RGBA',(w_,120),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((4,14,w_-4,106),46,fill=(10,70,52,225),outline=(255,255,255,200),width=4)
    d.rounded_rectangle((w_-92,36,w_-44,84),8,fill=(214,150,70,255)); d.polygon([(w_-98,38),(w_-68,22),(w_-38,38)],fill=(240,185,100,255))
    im.alpha_composite(TAGT,(18,60-TAGT.height//2)); return im
TAG=tag()
def overlay(fr,t,raw):
    # follow card window: blurred, darker freeze under the approved card
    if FA<=t<FB:
        k=ease((t-FA)/0.18)*(1-ease((t-(FB-0.15))/0.15))
        base=Image.fromarray(raw).filter(ImageFilter.GaussianBlur(2+16*k)).point(lambda p:int(p*(1-0.38*k))).convert('RGBA')
        i=int((t-(FA+E['pad']))*FPS)
        if 0<=i<=106: base=G['v3'](i,base)
        return base
    if 0.12<=t<1.70:
        a=ease((t-0.12)/0.2)*(1-ease((t-1.5)/0.2))
        paste(fr,H1,540,235,back((t-0.12)/0.3),a); paste(fr,H2,540,350,back((t-0.32)/0.3),a)
    if 1.8<=t<3.5:
        a=ease((t-1.8)/0.25)*(1-ease((t-3.25)/0.25)); paste(fr,TAG,540,300-40*(1-ease((t-1.8)/0.3)),1.0,a)
    for a,b,w in caps:
        if a<=t<b:
            if a>=FA-0.05 and a<FB: break
            txt=w
            if w=='6,700':
                v=6700*ease((t-a)/max(0.3,b-a-0.15)); txt='{:,}'.format(int(round(v/100.0))*100)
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
