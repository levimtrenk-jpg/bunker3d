# Follow card v11 (Levi's yes 21.12 04:20, replaces follow_pop v6 in every new video):
# a card like the real profile: Dan's drawing with a red '+', the.dan.studio, the line 'כל יום מסבירים פה משהו חדש.',
# a flat red 'תעקבו' button with a soft dark shadow (no gloss, no white line). The narrator says the line, the button is
# pressed on the word 'תעקבו', turns into a flat grey 'עוקב', the '+' turns into a tick, and the card leaves ~1.5 s later.
# use: import follow_card11 as FC ; FC.draw(frame_rgba, t, t_in, t_tap) ; FC.sfx(t_in, t_tap) -> [(time_s, file, volume)]
# PIL here has raqm, so Hebrew is passed in logical order (never reversed).
import os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FHE=os.path.join(R,'popcorn','rubik-he.ttf'); FLA=os.path.join(R,'popcorn','rubik-la.ttf')
AV=os.path.join(R,'common','follow-card-v11','avatar.png')
RED=(254,44,85,255); GREY=(58,58,62,255); WH=(255,255,255,255); YEL=(255,214,10,255); SUB=(200,200,205,255)
LINE='כל יום מסבירים פה משהו חדש'; TOP='שאלות שכולם חשבו עליהן'; NAME='the.dan.studio'   # no full stop: the Hebrew font has none (the approved mock shows none)
HOLD=1.5; OUT=0.28
BTN=('תעקבו','עוקב'); LANG=['he']
def english():
    """English versions: same card, English words, Latin font"""
    global LINE,TOP,BTN
    LINE='Something new every day'; TOP='Questions everyone wonders about'; BTN=('Follow','Following'); LANG[0]='en'; _cache.clear()
W,H=940,410; X0=(1080-W)//2; Y0=1140
def _c(x): return max(0.0,min(1.0,x))
def _ease(x): x=_c(x); return 1-(1-x)**3
def _circ(img,size):
    img=img.resize((size,size),Image.LANCZOS)
    m=Image.new('L',(size*4,size*4),0); ImageDraw.Draw(m).ellipse((0,0,size*4-1,size*4-1),fill=255)
    m=m.resize((size,size),Image.LANCZOS); o=Image.new('RGBA',(size,size),(0,0,0,0)); o.paste(img,(0,0),m); return o
_cache={}
def _panel(state):
    """state 0: red button, '+' badge; 1: pressed (button slightly smaller, shadow closer); 2: grey 'עוקב', tick badge"""
    if state in _cache: return _cache[state]
    P=40; im=Image.new('RGBA',(W+2*P,H+2*P),(0,0,0,0))
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((P,P+14,P+W,P+H+14),40,fill=(0,0,0,160))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).rounded_rectangle((0,0,W-1,H-1),40,fill=255)
    im.paste(Image.new('RGBA',(W,H),(18,18,20,236)),(P,P),m)
    d=ImageDraw.Draw(im)
    A=150; ax=P+W-60-A; ay=P+40
    d.ellipse((ax-4,ay-4,ax+A+4,ay+A+4),fill=WH); im.alpha_composite(_circ(Image.open(AV).convert('RGBA'),A),(ax,ay))
    bx,by,br=ax+A/2,ay+A,26
    d.ellipse((bx-br,by-br,bx+br,by+br),fill=WH if state==2 else RED)
    if state==2: d.line([(bx-11,by+1),(bx-3,by+9),(bx+12,by-9)],fill=RED,width=6,joint='curve')
    else: d.line([(bx-11,by),(bx+11,by)],fill=WH,width=6); d.line([(bx,by-11),(bx,by+11)],fill=WH,width=6)
    tx=ax-36
    d.text((tx,P+78),NAME,font=ImageFont.truetype(FLA,54),fill=WH,anchor='rm')
    d.text((tx,P+140),TOP,font=ImageFont.truetype(FLA if LANG[0]=='en' else FHE,36),fill=SUB,anchor='rm')
    sz=50
    FL_=FLA if LANG[0]=='en' else FHE
    while d.textlength(LINE,font=ImageFont.truetype(FL_,sz))>W-80: sz-=1
    d.text((P+W/2,P+250),LINE,font=ImageFont.truetype(FL_,sz),fill=YEL,anchor='mm')
    bw,bh=420,92; cx,cy=P+W/2,P+345; s=0.93 if state==1 else 1.0; w2,h2=bw*s/2,bh*s/2
    lift=6 if state!=1 else 2
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((cx-w2+8,cy-h2+lift+4,cx+w2-8,cy+h2+lift+4),16,fill=(0,0,0,140))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8))); d=ImageDraw.Draw(im)
    d.rounded_rectangle((cx-w2,cy-h2,cx+w2,cy+h2),16,fill=GREY if state==2 else RED)
    d.text((cx,cy+2),BTN[1] if state==2 else BTN[0],font=ImageFont.truetype(FLA if LANG[0]=='en' else FHE,48),fill=WH,anchor='mm')
    _cache[state]=(im,P); return _cache[state]
def visible(t,t_in,t_tap): return t_in<=t<t_tap+HOLD
def draw(fr,t,t_in,t_tap):
    if t_in is None or not visible(t,t_in,t_tap): return
    k_in=_ease((t-t_in)/0.30); k_out=_ease((t-(t_tap+HOLD-OUT))/OUT)
    a=k_in*(1-k_out)
    if a<=0.01: return
    dim=Image.new('RGBA',fr.size,(0,0,0,int(55*a))); fr.alpha_composite(dim)
    st=0 if t<t_tap else (1 if t<t_tap+0.16 else 2)
    im,P=_panel(st)
    if a<1: im=im.copy(); im.putalpha(im.getchannel('A').point(lambda p:int(p*a)))
    dy=int(60*(1-k_in)+40*k_out)
    fr.alpha_composite(im,(X0-P,Y0-P+dy))
def sfx(t_in,t_tap):
    return [(t_in,os.path.join(R,'sfxlib','pop.mp3'),0.55),(t_tap,os.path.join(R,'sfxlib','click-soft.mp3'),0.7)]
