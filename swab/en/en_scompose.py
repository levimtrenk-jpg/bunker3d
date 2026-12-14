# English version of the cotton-swab video, built from the same clean render (no 3D re-render).
# English narration lines are laid end to end, the picture is retimed sentence by sentence to them
# (anchor map English time -> Hebrew time), then English captions, labels, hook title and follow card go on top.
# usage: python3 en_scompose.py CLEAN.mp4 HE_EDIT.json VOICEDIR WORDS.json OUT.mp4
import json,subprocess,os,sys,re,math
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC,HEF,VD,WF,OUTF=sys.argv[1:6]; R=os.environ.get('REPO','/home/claude/bunker3d')
HE=json.load(open(HEF)); WJ=json.load(open(WF)); FPS=30; W,H=1080,1920; SR=44100
TMP='/tmp/encomp'; os.makedirs(TMP,exist_ok=True)
FLA=os.path.join(R,'popcorn','rubik-la.ttf')
# Hebrew sentence spans in the final Hebrew cut (from edit.json words), in the order of the English lines
HSP=[(0.16,4.42),(4.72,8.22),(8.50,10.04),(10.28,12.50),(12.86,20.28),(24.26,28.62),(29.26,33.06),(33.58,37.94),(38.54,42.96),(43.27,46.66),(47.08,55.98)]
FOLLOW_AFTER=4; HEAD=0.08; GAP=float(os.environ.get('GAP','0.20')); COMMA=0.10; PAD=0.10; FL=3.2; TAIL=0.45
HFA,HFB=HE['follow_at']-HE['pad'],HE['follow_at']+HE['follow_len']+HE['pad']
CLEAN_DUR=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',SRC]))
def load(p):
    a,sr=sf.read(p,dtype='float32')
    if a.ndim>1: a=a.mean(1)
    if sr!=SR:
        subprocess.check_call(['ffmpeg','-y','-v','error','-i',p,'-ar',str(SR),'-ac','1',f'{TMP}/rs.wav']); a,_=sf.read(f'{TMP}/rs.wav',dtype='float32')
    return a
lines=[load(f'{VD}/l{i:02d}.wav') for i in range(11)]
# follow line fitted to the card window, like the Hebrew one
subprocess.check_call(['ffmpeg','-y','-v','error','-i',f'{VD}/l11.wav','-ar',str(SR),'-ac','1',f'{TMP}/f0.wav'])
fd=len(sf.read(f'{TMP}/f0.wav')[0])/SR; FS=fd/FL
subprocess.check_call(['ffmpeg','-y','-v','error','-i',f'{TMP}/f0.wav','-af',f'atempo={max(0.5,FS):.4f},apad','-t',f'{FL}',f'{TMP}/f1.wav']); fol=sf.read(f'{TMP}/f1.wav',dtype='float32')[0]
# timeline
t=HEAD; ES=[]; ep=[0.0]; hp=[0.0]; FA=FB=None
for i,a in enumerate(lines):
    d=len(a)/SR; ES.append((t,t+d)); ep+= [t,t+d]; hp+=list(HSP[i]); t+=d
    if i==FOLLOW_AFTER: FA=t+PAD; ep+=[FA-PAD+0.02,FA+FL+PAD-0.02]; hp+=[HFA,HFB]; FB=FA+FL; t=FB+PAD
    elif i<len(lines)-1: t+= COMMA if i==0 else GAP
END=t+TAIL; ep.append(END); hp.append(CLEAN_DUR-0.02)
ep=np.array(ep); hp=np.array(hp); assert np.all(np.diff(ep)>0) and np.all(np.diff(hp)>0),(ep,hp)
def e2h(x): return float(np.interp(x,ep,hp))
def h2e(x): return float(np.interp(x,hp,ep))
for i,(a,b) in enumerate(ES): print('line %2d en %5.2f-%5.2f (%.2f)  he %.2f  speed x%.2f'%(i,a,b,b-a,HSP[i][1]-HSP[i][0],(HSP[i][1]-HSP[i][0])/(b-a)))
print('follow %.2f-%.2f  end %.2f (Hebrew %.2f)'%(FA,FB,END,HE['end']))
voice=np.zeros(int(END*SR)+SR,np.float32)
for (a,b),x in zip(ES,lines): i0=int(a*SR); voice[i0:i0+len(x)]+=x
i0=int(FA*SR); voice[i0:i0+len(fol)]+=fol
voice=voice[:int(END*SR)]; sf.write(f'{TMP}/voice.wav',voice,SR)
# words in final English time
WD=[]
for i,ws in enumerate(WJ['lines']):
    for a,b,w in ws: WD.append([ES[i][0]+a,ES[i][0]+b,w])
# shots mapped to English time
SHOTS=[[h2e(st),s,t0,t1,h2e(en)] for st,s,t0,t1,en in HE['shots']]
def shot_start(scn,k=0): return [s[0] for s in SHOTS if s[1]==scn][k]
def shot_at(scn,u): s=[x for x in SHOTS if x[1]==scn][0]; return s[0]+(s[4]-s[0])*u
SX=os.path.join(R,'sfxlib'); WSH=os.path.join(SX,'whoosh-short.mp3')
SHOWER="anoisesrc=d=4.0:c=pink:a=0.5:r=44100,highpass=f=900,lowpass=f=6000,afade=t=in:d=0.3,afade=t=out:st=3.4:d=0.6"
ev=[(WSH,0.02,0.05),(os.path.join(SX,'pop.mp3'),shot_at(1,0.55),0.05)]
for st_,s_,a_,b_,en_ in SHOTS[1:]:
    if s_ is not None and abs(st_-(FB+PAD))>0.05: ev.append((WSH,st_-0.08,0.045))
ev+=[(os.path.join(SX,'impact-bass-1.mp3'),shot_at(2,0.55),0.04),(SHOWER,shot_start(11,0),0.035),
     (os.path.join(SX,'chime.mp3'),shot_at(3,0.15),0.04),(os.path.join(SX,'pop.mp3'),shot_at(4,0.5),0.04),
     (os.path.join(SX,'impact-bass-2.mp3'),shot_at(6,0.6),0.05),(os.path.join(SX,'glitch-1.mp3'),shot_at(8,0.45),0.05),
     (os.path.join(SX,'impact-bass-1.mp3'),shot_at(8,0.45),0.05),(os.path.join(SX,'pop.mp3'),shot_at(10,0.4),0.04),
     (SHOWER,shot_start(11,1),0.035)]
ev=[e for e in ev if 0<=e[1]<END-0.2]
inp=['-i',f'{TMP}/voice.wav']; fc=''; labs='[0:a]'
for j,(src,at,g) in enumerate(ev):
    if src.startswith('a') and not os.path.exists(src): inp+=['-f','lavfi','-i',src]
    else: inp+=['-i',src]
    ms=int(at*1000); fc+=f'[{j+1}:a]aformat=channel_layouts=mono,aresample=44100,volume={g},adelay={ms}|{ms}[e{j}];'; labs+=f'[e{j}]'
fc+=f'{labs}amix=inputs={len(ev)+1}:duration=first:normalize=0,atrim=0:{END:.3f}[au]'
subprocess.check_call(['ffmpeg','-y','-v','error']+inp+['-filter_complex',fc,'-map','[au]','-ar','48000',f'{TMP}/raw.wav'])
o=subprocess.run(['ffmpeg','-hide_banner','-i',f'{TMP}/raw.wav','-af','loudnorm=I=-15:TP=-2.0:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
J=json.loads(o[o.rindex('{'):o.rindex('}')+1])
lf=f"loudnorm=I=-15:TP=-2.0:LRA=11:measured_I={J['input_i']}:measured_TP={J['input_tp']}:measured_LRA={J['input_lra']}:measured_thresh={J['input_thresh']}:offset={J['target_offset']}:linear=true"
subprocess.check_call(['ffmpeg','-y','-v','error','-i',f'{TMP}/raw.wav','-af',lf+',alimiter=limit=0.80:level=false','-ar','48000',f'{TMP}/mix.wav'])
# ---------------- captions (one word, caps) ----------------
YEL=(255,217,61,255); WH=(255,255,255,255)
KEY={'SWAB','SWABS','COTTON','WAX','EARWAX','DEEPER','HEARING','SHOWER','STICKY','OILY','GERMS','DUST','INFECTIONS','TROUBLE','DEEP','EARDRUM','HOLE','FOREVER','CHEW','MINERAL','OIL','WARM','TOWEL','NEVER'}
caps=[]
for a,b,w in WD:
    tx=re.sub(r"[^A-Za-z0-9'’-]","",w).upper()
    if tx: caps.append([a,b,tx])
for i in range(len(caps)):
    nx=caps[i+1][0] if i+1<len(caps) else caps[i][1]+0.5
    caps[i][1]=min(nx,caps[i][1]+0.45)
cache={}
def word_layer(t,size=118):
    k=(t,size)
    if k in cache: return cache[k]
    f=ImageFont.truetype(FLA,size); d0=ImageDraw.Draw(Image.new('RGBA',(8,8))); bb=d0.textbbox((0,0),t,font=f,stroke_width=11)
    while bb[2]-bb[0]>980: size-=6; f=ImageFont.truetype(FLA,size); bb=d0.textbbox((0,0),t,font=f,stroke_width=11)
    w_,h_=bb[2]-bb[0]+60,bb[3]-bb[1]+60; col=YEL if t.strip("'") in KEY else WH
    sh=Image.new('RGBA',(w_,h_),(0,0,0,0)); ImageDraw.Draw(sh).text((30-bb[0]+6,30-bb[1]+10),t,font=f,fill=(0,0,0,150),stroke_width=11,stroke_fill=(0,0,0,150)); sh=sh.filter(ImageFilter.GaussianBlur(9))
    im=Image.new('RGBA',(w_,h_),(0,0,0,0)); ImageDraw.Draw(im).text((30-bb[0],30-bb[1]),t,font=f,fill=col,stroke_width=11,stroke_fill=(12,12,12,255))
    sh.alpha_composite(im); cache[k]=sh; return sh
def paste(fr,l,cx,cy,sc=1.0,al=1.0):
    if sc!=1.0: l=l.resize((max(1,int(l.width*sc)),max(1,int(l.height*sc))),Image.LANCZOS)
    if al<1: l=l.copy(); l.putalpha(l.getchannel('A').point(lambda p:int(p*al)))
    fr.alpha_composite(l,(int(cx-l.width/2),int(cy-l.height/2)))
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def back(x): x=max(0,min(1,x)); c=1.4; return 1+(c+1)*(x-1)**3+c*(x-1)**2
CAPY=1235; CAPY_SHOT={1:1560,2:1600,3:1600,4:1600,5:1600,6:1600,7:1600,8:1640,9:1520,10:1620,11:1620,12:1660}
def capy(t):
    for st,s,t0,t1,en in SHOTS:
        if st<=t<en: return CAPY_SHOT.get(s,CAPY)
    return CAPY
# follow card v4 in English: same animation, English words, left-to-right text
src=open(os.path.join(R,'common','follow_card.py')).read(); src=src[:src.index('\nN=105')]
src=src.replace('FP="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"',f'FP="{FLA}"')
src=src.replace('x=pad+tw\n    for x_,l in zip(ws,wd):\n        x-=l; d.text((x,pad),x_,font=f,fill=fill,stroke_width=stroke,stroke_fill=(0,0,0,255)); x-=sp',
                'x=pad\n    for x_,l in zip(ws,wd):\n        d.text((x,pad),x_,font=f,fill=fill,stroke_width=stroke,stroke_fill=(0,0,0,255)); x+=l+sp')
for a_,b_ in (('"רגע לפני שממשיכים"','"Before we go on"'),('"כל יום"','"Every day"'),('"מסבירים פה"','"we explain"'),('"משהו חדש"','"something new"'),('"עקבו"','"Follow"'),('"עוקבים"','"Following"')): src=src.replace(a_,b_)
src=src.replace('d.rounded_rectangle((780-480*hk,952,780,1052),18','d.rounded_rectangle((540-HW/2-14,952,540-HW/2-14+(HW+28)*hk,1052),18')
src=src.replace('S=1.9\n','HW=B3a.width-60\nS=1.9\n')
src=src.replace('V4_T2=text_layer("Following",70','V4_T2=text_layer("Following",60').replace('paste(fr,V4_T1,555,CY,sc)','paste(fr,V4_T1,572,CY,sc)').replace('paste(fr,V4_T2,575,CY,sc)','paste(fr,V4_T2,606,CY,sc)')
assert 'x+=l+sp' in src and 'HW=B3a' in src and '540-HW/2' in src and '606,CY' in src
os.makedirs(f'{TMP}/bg',exist_ok=True); Image.new('RGB',(8,8)).save(f'{TMP}/bg/b0001.jpg'); cwd=os.getcwd(); os.chdir(TMP)
G={}; exec(src,G); os.chdir(cwd)
def tl(t,col,s=96):
    f=ImageFont.truetype(FLA,s); d0=ImageDraw.Draw(Image.new('RGBA',(8,8))); bb=d0.textbbox((0,0),t,font=f,stroke_width=10)
    im=Image.new('RGBA',(bb[2]-bb[0]+40,bb[3]-bb[1]+40),(0,0,0,0)); ImageDraw.Draw(im).text((20-bb[0],20-bb[1]),t,font=f,fill=col,stroke_width=10,stroke_fill=(12,12,12,255)); return im
H1=tl('NEVER USE',WH); H2=tl('A COTTON SWAB',YEL)
def wt(prefix,k=0):
    hits=[a for a,b,w in WD if re.sub(r'[^a-z]','',w.lower()).startswith(prefix)]; return hits[k]
# labels: (text, start, end, x, y) - same spots as the Hebrew ones; jaw joint on "chew" (the jaw cutaway)
LAB=[['Earwax',wt('earwax'),wt('earwax')+1.8,560,760],['Eardrum',wt('eardrum'),wt('eardrum')+1.8,720,620],
     ['Jaw joint',wt('chew')-0.9,shot_start(10)-0.05,540,860],['Mineral oil',wt('mineral'),wt('mineral')+1.6,620,520]]
def label(t_,col=YEL):
    f=ImageFont.truetype(FLA,72); d0=ImageDraw.Draw(Image.new('RGBA',(8,8))); bb=d0.textbbox((0,0),t_,font=f)
    w_,h_=bb[2]-bb[0]+64,bb[3]-bb[1]+44; im=Image.new('RGBA',(w_,h_+34),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,w_-1,h_),26,fill=(12,12,12,215),outline=col,width=5)
    d.polygon([(w_//2-20,h_-2),(w_//2+20,h_-2),(w_//2,h_+30)],fill=col)
    d.text((32-bb[0],22-bb[1]),t_,font=f,fill=col); return im
LABI={}
def overlay(fr,t,raw):
    if FA-PAD<=t<FB+PAD:
        k=ease((t-(FA-PAD))/0.18)*(1-ease((t-(FB+PAD-0.15))/0.15))
        base=Image.fromarray(raw).filter(ImageFilter.GaussianBlur(2+16*k)).point(lambda p:int(p*(1-0.38*k))).convert('RGBA')
        i=int((t-FA)*FPS*FS)
        if 0<=i<=106: base=G['v4'](i,base)
        return base
    if 0.12<=t<1.70:
        a=ease((t-0.12)/0.2)*(1-ease((t-1.5)/0.2))
        paste(fr,H1,540,235,back((t-0.12)/0.3),a); paste(fr,H2,540,350,back((t-0.32)/0.3),a)
    for txt_,a_,b_,x_,y_ in LAB:
        if a_<=t<b_:
            if txt_ not in LABI: LABI[txt_]=label(txt_)
            al=ease((t-a_)/0.15)*(1-ease((t-(b_-0.15))/0.15)); paste(fr,LABI[txt_],x_,y_-30*(1-ease((t-a_)/0.25)),back((t-a_)/0.25)*0.2+0.8,al)
    for a,b,w in caps:
        if a<=t<b:
            l=word_layer(w); k=(t-a)/0.10; sc=0.90+0.10*ease(k)
            paste(fr,l,540,capy(t),sc,min(1,0.4+0.6*ease(k))); break
    return fr
# picture: walk the clean render forward, pick the source frame for each English frame
NOUT=int(round(END*FPS))
pr=subprocess.Popen(['ffmpeg','-v','error','-i',SRC,'-vf','fps=30,scale=1080:1920','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
pw=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',f'{TMP}/mix.wav',
    '-c:v','libx264','-preset','medium','-crf','18','-maxrate','15M','-bufsize','30M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-t',f'{END:.3f}',OUTF],stdin=subprocess.PIPE)
cur=-1; raw=None
for n in range(NOUT):
    want=int(round(e2h((n+0.5)/FPS)*FPS-0.5))
    while cur<want:
        buf=pr.stdout.read(W*H*3)
        if len(buf)<W*H*3: break
        raw=np.frombuffer(buf,np.uint8).reshape(H,W,3); cur+=1
    fr=overlay(Image.fromarray(raw).convert('RGBA'),n/FPS,raw)
    pw.stdin.write(fr.convert('RGB').tobytes())
pr.kill(); pw.stdin.close(); pw.wait()
json.dump({'end':END,'follow':[FA,FB],'lines':ES,'words':WD,'shots':SHOTS,'labels':LAB},open(OUTF+'.json','w'),indent=0)
print('frames',NOUT,'end',END)
