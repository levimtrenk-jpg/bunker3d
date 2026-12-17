# Follow pop-up v5 (proposal 17.12): the real Instagram Follow button (blue #0095F6, rounded corners, white semibold text),
# animated like motion design: spring in with squash and stretch, a touch dot taps it, it squashes, turns to a tick
# with a burst of confetti, then springs out. 1.6 s over the running video, the narration does not stop.
# use: from follow_pop import draw_pop, DUR, SFX ; draw_pop(frame_rgba, t) for 0 <= t < DUR ; SFX = [(offset_s, file, volume)]
import math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FHE=os.path.join(R,'popcorn','rubik-he.ttf')
DUR=1.6; TAP=0.62
SFX=[(0.0,os.path.join(R,'sfxlib','whoosh-short.mp3'),0.35),(0.12,os.path.join(R,'sfxlib','pop.mp3'),0.5),(TAP,os.path.join(R,'sfxlib','click-soft.mp3'),0.75),(TAP+0.05,os.path.join(R,'sfxlib','sparkle.mp3'),0.30)]
BLUE=(0,149,246,255); WH=(255,255,255,255)
def _clamp(x): return max(0.0,min(1.0,x))
def _spring(t,f=2.2,z=0.32):
    """damped spring 0 -> 1 with overshoot (t in seconds)"""
    if t<=0: return 0.0
    return 1-math.exp(-z*2*math.pi*f*t)*math.cos(2*math.pi*f*math.sqrt(1-z*z)*t)
def _ease(t): t=_clamp(t); return t*t*(3-2*t)
_cache={}
def _button(state):
    """state 0: Follow (blue + text), 1: done (blue + white tick)"""
    if state in _cache: return _cache[state]
    S=3; w,h=430*S,124*S; pad=40*S
    im=Image.new('RGBA',(w+2*pad,h+2*pad),(0,0,0,0))
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((pad,pad+10*S,pad+w,pad+h+10*S),24*S,fill=(0,0,0,110))
    sh=sh.filter(ImageFilter.GaussianBlur(14*S)); im.alpha_composite(sh)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((pad,pad,pad+w,pad+h),24*S,fill=BLUE)
    hl=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(hl).rounded_rectangle((pad+4*S,pad+4*S,pad+w-4*S,int(pad+h*0.48)),20*S,fill=(255,255,255,34)); im.alpha_composite(hl)
    cx,cy=pad+w//2,pad+h//2
    if state==0:
        f=ImageFont.truetype(FHE,66*S); d.text((cx,cy+2*S),'תעקבו',font=f,fill=WH,anchor='mm')
    else:
        d.line([(cx-34*S,cy+2*S),(cx-10*S,cy+26*S),(cx+36*S,cy-24*S)],fill=WH,width=15*S,joint='curve')
        for p in ((cx-34*S,cy+2*S),(cx+36*S,cy-24*S)): d.ellipse((p[0]-7*S,p[1]-7*S,p[0]+7*S,p[1]+7*S),fill=WH)
    im=im.resize((im.width//S,im.height//S),Image.LANCZOS); _cache[state]=im; return im
def _put(fr,l,cx,cy,sx,sy,al=1.0,rot=0.0):
    if sx<=0.02 or sy<=0.02 or al<=0.02: return
    l=l.resize((max(1,int(l.width*sx)),max(1,int(l.height*sy))),Image.BICUBIC)
    if rot: l=l.rotate(rot,expand=True,resample=Image.BICUBIC)
    if al<1.0: l=l.copy(); l.putalpha(l.getchannel('A').point(lambda p:int(p*al)))
    fr.alpha_composite(l,(int(cx-l.width/2),int(cy-l.height/2)))
_rd=random.Random(7); CONF=[(_rd.uniform(0,2*math.pi),_rd.uniform(260,520),_rd.choice([(255,214,10),(255,64,129),(0,149,246),(255,255,255),(124,77,255)]),_rd.uniform(10,18)) for _ in range(22)]
def draw_pop(fr,t,cx=540,cy=1080):
    """draw the follow pop-up into an RGBA 1080x1920 frame at time t (s) since it started"""
    if t<0 or t>=DUR: return
    s_in=_spring(t); vel=(_spring(t+0.01)-_spring(max(0,t-0.01)))/0.02
    stretch=max(-0.18,min(0.25,vel*0.05))                     # squash and stretch from the spring's speed
    y=cy+260*(1-s_in); sx=s_in*(1-stretch); sy=s_in*(1+stretch)
    if t>=TAP-0.08:                                           # the tap squashes it
        k=t-(TAP-0.08); sq=0.16*math.exp(-k*14)*math.sin(min(k*30,math.pi)) if k<0.25 else 0.0
        sx*=1+sq*0.6; sy*=1-sq
    if t>1.30:                                                # out: a little swell, then shrink away
        u=(t-1.30)/0.30; g=(1+0.12*math.sin(u*math.pi))*(1-_ease(u)); sx*=g; sy*=g
    rot=4.0*math.exp(-t*5)*math.sin(t*25)
    done=t>=TAP+0.02
    _put(fr,_button(1 if done else 0),cx,y,sx,sy,1.0,rot)
    if done and t<TAP+0.55:                                   # confetti burst out of the button
        u=(t-TAP)/0.55
        for an,sp,col,sz in CONF:
            r=sp*(1-(1-u)**3); px=cx+r*math.cos(an); py=y+r*math.sin(an)*0.75+240*u*u; a=int(255*(1-u))
            lay=Image.new('RGBA',(int(sz*2),int(sz*2)),(0,0,0,0)); ImageDraw.Draw(lay).rounded_rectangle((0,sz*0.6,sz*2,sz*1.4),3,fill=col+(a,))
            lay=lay.rotate(math.degrees(an)+u*400,resample=Image.BICUBIC); fr.alpha_composite(lay,(int(px-sz),int(py-sz)))
    if 0.38<t<TAP+0.30:                                       # touch dot like a screen recording: glides in, presses, lifts
        k=_ease((t-0.38)/0.20); up=_ease((t-TAP-0.06)/0.24)
        tx=cx+95+120*(1-k); ty=y+30+160*(1-k)
        r=34*(1-0.25*math.exp(-((t-TAP)/0.05)**2))*(1+0.5*up); a=int(150*min(k,1)*(1-up))
        lay=Image.new('RGBA',fr.size,(0,0,0,0)); dl=ImageDraw.Draw(lay)
        dl.ellipse((tx-r,ty-r,tx+r,ty+r),fill=(255,255,255,a),outline=(255,255,255,min(255,a+60)),width=3)
        if abs(t-TAP)<0.22:
            v=(t-TAP+0.22)/0.44; rr=r+90*v; dl.ellipse((tx-rr,ty-rr,tx+rr,ty+rr),outline=(255,255,255,int(120*(1-v))),width=5)
        fr.alpha_composite(lay)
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
