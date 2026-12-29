"""Ascent end card. usage: python3 endcard.py BG_VIDEO smart|scroll comment|link OUT.mp4 [APPEND]
BG is the video the card goes on; its frame at 25% is heavily blurred (no leftover captions).
With APPEND=1 the card is concatenated after BG_VIDEO."""
import sys,os,subprocess,tempfile
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
H=os.path.dirname(os.path.abspath(__file__)); R=H+'/..'
vid,hook,kind,out=sys.argv[1:5]; app=len(sys.argv)>5
F=lambda s,f='he':ImageFont.truetype(f'{R}/popcorn/rubik-{f}.ttf',s)
# word times (s): line1, line2, cta, highlight, tail
T={('smart','comment'):(0.0,0.8,2.32,2.96,3.44),('scroll','comment'):(0.0,0.72,1.6,2.24,2.64),
   ('smart','link'):(0.0,0.8,2.2,2.75,None),('scroll','link'):(0.0,0.72,1.6,2.32,None)}[hook,kind]
L1,L2=('רוצים להרגיש','חכמים בכל חדר') if hook=='smart' else ('נמאס לכם','לגלול')
tmp=tempfile.mkdtemp()
dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',vid]))
subprocess.run(['ffmpeg','-v','error','-y','-ss',str(dur*.25),'-i',vid,'-frames:v','1',tmp+'/bg.png'],check=True)
bg=Image.open(tmp+'/bg.png').convert('RGB').resize((1080,1920)).filter(ImageFilter.GaussianBlur(60))
bg=ImageEnhance.Brightness(bg).enhance(.38).convert('RGBA')
Y=(255,213,10,255);W=(255,255,255,255);K=(20,20,20,255)
def layer(draw):
    im=Image.new('RGBA',(1080,1920));draw(ImageDraw.Draw(im));return im
def text(d,x,y,s,sz,fill=W):
    d.text((x,y),s,font=F(sz),fill=fill,anchor='mm',direction='rtl',stroke_width=2,stroke_fill=fill)
def question(d,y,s,sz=118):
    f=F(sz);q=F(sz,'la');w=d.textlength(s,font=f,direction='rtl');qw=d.textlength('?',font=q);x0=540-(w+qw+6)/2
    d.text((x0,y),'?',font=q,fill=W,anchor='lm',stroke_width=2,stroke_fill=W);text(d,x0+qw+6+w/2,y,s,sz)
els=[]  # (start, layer)
els.append((T[0],layer(lambda d:text(d,540,620,L1,118) if hook=='smart' else text(d,540,620,L1,128))))
els.append((T[1],layer(lambda d:question(d,775,L2,118 if hook=='smart' else 128))))
if kind=='comment':
    f=F(118);d0=ImageDraw.Draw(bg.copy())
    a=d0.textlength('תגיבו',font=f,direction='rtl');b=d0.textlength('רוצה',font=f,direction='rtl');x0=540-(a+b+100)/2
    els.append((T[2],layer(lambda d:text(d,x0+100+b+a/2,1008,'תגיבו',118))))
    els.append((T[3],layer(lambda d:(d.rounded_rectangle((x0,930,x0+b+60,1085),28,fill=Y),text(d,x0+30+b/2,1008,'רוצה',118,K)))))
    els.append((T[4],layer(lambda d:text(d,540,1185,'ואשלח לכם קישור',72))))
else:
    els.append((T[2],layer(lambda d:text(d,540,1000,'מחכה לכם',100))))
    def box(d):
        b=d.textlength('קישור בפרופיל',font=F(100),direction='rtl')
        d.rounded_rectangle((540-b/2-40,1070,540+b/2+40,1210),28,fill=Y);text(d,540,1140,'קישור בפרופיל',100,K)
    els.append((T[3],layer(box)))
au=f'{H}/{hook}_{kind}.mp3'
adur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',au]))
length=adur+(0 if (hook,kind)==('smart','link') else .9)
n=int(round(length*30))
def ease(p):return 1-(1-p)**3
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',au,
    '-af','apad,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000','-t',str(n/30),'-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-ac','2','-b:a','192k',tmp+'/card.mp4'],stdin=subprocess.PIPE)
for i in range(n):
    t=i/30;im=bg.copy()
    for st,l in els:
        k=(t-st+.08)/.22
        if k<=0:continue
        e=ease(min(1,k));a=l.copy();a.putalpha(a.getchannel('A').point(lambda v:int(v*e)))
        im.alpha_composite(a,(0,0)) if e>=1 else im.alpha_composite(Image.new('RGBA',(1080,1920)) if False else a.transform(a.size,Image.AFFINE,(1,0,0,0,1,-int(40*(1-e)))),(0,0))
    p.stdin.write(im.convert('RGB').tobytes())
p.stdin.close();assert p.wait()==0
if app:
    subprocess.run(['ffmpeg','-v','error','-y','-i',vid,'-i',tmp+'/card.mp4','-filter_complex',
      '[0:v]fps=30,scale=1080:1920,setsar=1[a];[1:v]setsar=1[b];[0:a]aresample=48000,aformat=channel_layouts=stereo[c];[a][c][b][1:a]concat=n=2:v=1:a=1[v][o]',
      '-map','[v]','-map','[o]','-c:v','libx264','-crf','20','-maxrate','5M','-bufsize','10M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',out],check=True)
else:
    os.replace(tmp+'/card.mp4',out) if os.stat(tmp).st_dev==os.stat(os.path.dirname(os.path.abspath(out))).st_dev else __import__('shutil').move(tmp+'/card.mp4',out)
