# Follow pop-up v4 (proposal 17.12): a short animated follow button over the running video, no pause in the narration.
# 1.6 s: the button pops in, a finger taps it, the plus turns into a tick, the button shrinks away.
# use: from follow_pop import draw_pop, DUR, SFX ; draw_pop(frame_rgba, t) for 0 <= t < DUR ; SFX = [(offset_s, file, volume)]
import math, os
from PIL import Image, ImageDraw, ImageFont
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FHE=os.path.join(R,'popcorn','rubik-he.ttf'); FLA=os.path.join(R,'popcorn','rubik-la.ttf')
DUR=1.6; TAP=0.62
SFX=[(0.0,os.path.join(R,'sfxlib','pop.mp3'),0.55),(TAP,os.path.join(R,'sfxlib','click-soft.mp3'),0.7)]
RED=(254,44,85,255); GREY=(62,62,66,255); WH=(255,255,255,255); GREEN=(10,70,52,255); ORANGE=(214,150,70,255)
def _back(t): t=max(0,min(1,t)); c=1.70158; return 1+(c+1)*(t-1)**3+c*(t-1)**2
def _ease(t): t=max(0,min(1,t)); return t*t*(3-2*t)
_cache={}
def _button(done):
    if done in _cache: return _cache[done]
    S=2; w,h=470*S,128*S; im=Image.new('RGBA',(w+20*S,h+20*S),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((10*S,14*S,w+10*S,h+14*S),h//2,fill=(0,0,0,90))                      # soft shadow
    d.rounded_rectangle((10*S,10*S,w+10*S,h+10*S),h//2,fill=GREY if done else RED)
    # channel avatar on the right (RTL: read first), the little house of the channel tag
    ax,ay,ar=w+10*S-h//2,10*S+h//2,h//2-10*S
    d.ellipse((ax-ar,ay-ar,ax+ar,ay+ar),fill=GREEN,outline=WH,width=4*S)
    d.rounded_rectangle((ax-20*S,ay-6*S,ax+20*S,ay+26*S),5*S,fill=ORANGE); d.polygon([(ax-27*S,ay-4*S),(ax,ay-26*S),(ax+27*S,ay-4*S)],fill=(240,185,100,255))
    f=ImageFont.truetype(FHE,64*S); d.text((ax-ar-26*S,ay),'תעקבו',font=f,fill=WH,anchor='rm')
    tx=10*S+h//2; ty=ay
    if done:
        P=[(-17,1),(-6,12),(17,-13)]; d.line([(tx+x*2.0*S,ty+y*2.0*S) for x,y in P],fill=WH,width=10*S,joint='curve')
    else:
        for a,b in (((-20,0),(20,0)),((0,-20),(0,20))): d.line([(tx+a[0]*S,ty+a[1]*S),(tx+b[0]*S,ty+b[1]*S)],fill=WH,width=10*S)
    im=im.resize((im.width//S,im.height//S),Image.LANCZOS); _cache[done]=im; return im
def _finger():
    if 'f' in _cache: return _cache['f']
    S=2; im=Image.new('RGBA',(120*S,150*S),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((40*S,10*S,74*S,100*S),17*S,fill=(250,220,196,255),outline=(60,40,30,255),width=4*S)    # index finger
    d.rounded_rectangle((22*S,70*S,104*S,146*S),30*S,fill=(250,220,196,255),outline=(60,40,30,255),width=4*S)  # hand
    d.rounded_rectangle((40*S,10*S,74*S,100*S),17*S,fill=(250,220,196,255))
    im=im.resize((im.width//S,im.height//S),Image.LANCZOS); _cache['f']=im; return im
def _paste(fr,l,cx,cy,sc=1.0,al=1.0):
    if sc<=0.02 or al<=0.02: return
    if sc!=1.0: l=l.resize((max(1,int(l.width*sc)),max(1,int(l.height*sc))),Image.LANCZOS)
    if al<1.0: l=l.copy(); l.putalpha(l.getchannel('A').point(lambda p:int(p*al)))
    fr.alpha_composite(l,(int(cx-l.width/2),int(cy-l.height/2)))
def draw_pop(fr,t,cx=540,cy=1150):
    """draw the follow pop-up into an RGBA 1080x1920 frame at time t (s) since it started"""
    if t<0 or t>=DUR: return
    inn=_back(t/0.30); out=1-_ease((t-1.30)/0.30)
    press=1-0.08*math.exp(-((t-TAP)/0.05)**2)                                   # the button dips when tapped
    sc=inn*out*press; done=t>=TAP+0.03
    _paste(fr,_button(done),cx,cy,sc,min(1,inn*1.2)*out)
    if done and t<TAP+0.40:                                                       # ripple from the tap
        u=(t-TAP)/0.40; d=ImageDraw.Draw(fr); r=40+150*u; a=int(170*(1-u))
        lay=Image.new('RGBA',fr.size,(0,0,0,0)); ImageDraw.Draw(lay).ellipse((cx-165-r,cy-r,cx-165+r,cy+r),outline=(255,255,255,a),width=8); fr.alpha_composite(lay)
    if 0.30<t<1.30:                                                               # finger slides in from below right, taps the plus
        k=_ease((t-0.30)/0.28); back=_ease((t-1.0)/0.3)
        fx=cx-165+150*(1-k)+120*back; fy=cy+62+180*(1-k)+200*back+(-14 if abs(t-TAP)<0.06 else 0)
        _paste(fr,_finger(),fx+30,fy+60,0.95,1-back)
if __name__=='__main__':
    # preview: python3 common/follow_pop.py <video.mp4> <start_s> <out.mp4>  (pop at 0.8 s into a 3.4 s clip, with its sounds)
    import sys, subprocess, tempfile, glob
    src,st,outp=sys.argv[1],float(sys.argv[2]),sys.argv[3]; L=3.4; P0=0.8; fps=30
    tmp=tempfile.mkdtemp()
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(st),'-i',src,'-t',str(L),'-vf','fps=%d'%fps,f'{tmp}/f%04d.png'],check=True)
    fs=sorted(glob.glob(f'{tmp}/f*.png'))
    for i,f in enumerate(fs):
        fr=Image.open(f).convert('RGBA'); draw_pop(fr,i/fps-P0); fr.convert('RGB').save(f)
    ins=['-framerate',str(fps),'-i',f'{tmp}/f%04d.png','-ss',str(st),'-t',str(L),'-i',src]
    fl=[];
    for k,(o,p,v) in enumerate(SFX):
        ins+=['-i',p]; fl.append(f'[{k+2}:a]volume={v},adelay={int((P0+o)*1000)}|{int((P0+o)*1000)}[s{k}]')
    fl.append('[1:a]'+''.join(f'[s{k}]' for k in range(len(SFX)))+f'amix=inputs={len(SFX)+1}:normalize=0[a]')
    subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(fl),'-map','0:v','-map','[a]','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t',str(L),outp],check=True)
    print('ok',outp)
