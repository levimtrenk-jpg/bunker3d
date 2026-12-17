# Follow pop-up v6 (18.12, his words): almost like the earlier one: a small red follow button pops in, gets pressed,
# turns grey with 'עוקב' and a tick, then fades away. Same two sounds as before (pop + soft click), no confetti, no house.
# use: from follow_pop import draw_pop, DUR, SFX ; draw_pop(frame_rgba, t) for 0 <= t < DUR ; SFX = [(offset_s, file, volume)]
import math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FHE=os.path.join(R,'popcorn','rubik-he.ttf')
DUR=1.5; TAP=0.62
SFX=[(0.0,os.path.join(R,'sfxlib','pop.mp3'),0.55),(TAP,os.path.join(R,'sfxlib','click-soft.mp3'),0.7)]   # the same two sounds as before
RED=(254,44,85,255); GREY=(58,58,62,255); WH=(255,255,255,255)
def _clamp(x): return max(0.0,min(1.0,x))
def _back(t): t=_clamp(t); c=1.70158; return 1+(c+1)*(t-1)**3+c*(t-1)**2
def _ease(t): t=_clamp(t); return t*t*(3-2*t)
_cache={}
def _button(done):
    """done False: red 'תעקבו' with a plus; True: dark grey 'עוקב' with a tick (like the platform's button after you follow)"""
    if done in _cache: return _cache[done]
    S=3; w,h=400*S,112*S; pad=30*S
    im=Image.new('RGBA',(w+2*pad,h+2*pad),(0,0,0,0))
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((pad,pad+8*S,pad+w,pad+h+8*S),h//2,fill=(0,0,0,100))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10*S))); d=ImageDraw.Draw(im)
    d.rounded_rectangle((pad,pad,pad+w,pad+h),h//2,fill=GREY if done else RED)
    cy=pad+h//2; f=ImageFont.truetype(FHE,58*S); txt='עוקב' if done else 'תעקבו'
    tw=d.textlength(txt,font=f); gap=22*S; icon=36*S; x0=pad+(w-(tw+gap+icon))/2   # icon on the left, text on the right (RTL)
    ix=x0+icon/2; d.text((x0+icon+gap+tw/2,cy+2*S),txt,font=f,fill=WH,anchor='mm')
    if done: d.line([(ix-17*S,cy+1*S),(ix-5*S,cy+13*S),(ix+18*S,cy-13*S)],fill=WH,width=9*S,joint='curve')
    else:
        for a_,b_ in (((-17,0),(17,0)),((0,-17),(0,17))): d.line([(ix+a_[0]*S,cy+a_[1]*S),(ix+b_[0]*S,cy+b_[1]*S)],fill=WH,width=9*S)
    im=im.resize((im.width//S,im.height//S),Image.LANCZOS); _cache[done]=im; return im
def _put(fr,l,cx,cy,sx,sy,al=1.0):
    if sx<=0.02 or sy<=0.02 or al<=0.02: return
    l=l.resize((max(1,int(l.width*sx)),max(1,int(l.height*sy))),Image.BICUBIC)
    if al<1.0: l=l.copy(); l.putalpha(l.getchannel('A').point(lambda p:int(p*al)))
    fr.alpha_composite(l,(int(cx-l.width/2),int(cy-l.height/2)))
def draw_pop(fr,t,cx=540,cy=1080):
    """v6 (his words 18.12: almost like before, a small red follow button, pressed, shows 'עוקב', appears and disappears)"""
    if t<0 or t>=DUR: return
    sc=_back(t/0.30)                                          # pops in with a small overshoot
    if TAP-0.06<=t<TAP+0.20:                                  # pressed: dips in and comes back
        k=(t-(TAP-0.06))/0.26; sc*=1-0.10*math.sin(k*math.pi)
    al=1.0
    if t>DUR-0.28: u=(t-(DUR-0.28))/0.28; sc*=1-0.35*_ease(u); al=1-_ease(u)   # fades and shrinks away
    _put(fr,_button(t>=TAP),cx,cy,sc,sc,al)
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
    fl=[]
    for k,(o,p,v) in enumerate(SFX):
        ins+=['-i',p]; fl.append(f'[{k+2}:a]volume={v},adelay={int((P0+o)*1000)}|{int((P0+o)*1000)}[s{k}]')
    fl.append('[1:a]'+''.join(f'[s{k}]' for k in range(len(SFX)))+f'amix=inputs={len(SFX)+1}:normalize=0[a]')
    subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(fl),'-map','0:v','-map','[a]','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t',str(L),outp],check=True)
    print('ok',outp)
