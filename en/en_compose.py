import json, math, subprocess, os, re, difflib, wave, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
P=os.environ["PROJ"]; W,H=1080,1920; SR=48000
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
CFG={
"lock":dict(
 old=[0,3.2,7.1,11.6,13.8,24.8,30.2,36.0,41.7,51.7,59.4,65.6],
 chunks=["You've got a door, and thieves can walk right into your house.",
 "So you add a bolt. But anyone can open it.",
 "So you add a lock, one that only turns with the right key.",
 "But how does it know what's right?",
 "Inside, there are small pairs of pins with springs. The springs push the pins down, and they block the cylinder, so it can't turn. Now the key goes in.",
 "Each tooth has a different height, and pushes every pin exactly to the right line.",
 "All the pins line up, nothing blocks, the cylinder turns, and the bolt moves.",
 "Wrong key? At least one pin stays at the wrong height, and the lock stays closed.",
 "But skilled thieves push the pins one by one, and open it without a key. So we add special pins that get stuck and confuse them.",
 "And now the interesting part: the key in your pocket is actually a secret code.",
 "Its teeth are the numbers. And every time you lock the door, you enter the code, and the lock checks it with no electricity at all.",
 "A few tiny pins and springs, and your home is safe."],
 key={"thieves","bolt","lock","key","pins","springs","secret","code","numbers","safe","electricity"},
 hook="HOW DOES A LOCK STOP HIM?", style="phrase", fps=15, scale_up=True),
"zip":dict(
 old=[0,4.3,7.6,15.2,27.1,40.4,46.3,52.1,56.2,62.1,70.9],
 chunks=["Every day you use an invention that took decades to work.",
 "And the first person who invented it didn't even try to sell it.",
 "So let's build it from scratch. You've got a coat, and no way to close it. Buttons take time, and the wind gets in.",
 "In 1851, Elias Howe, one of the inventors of the sewing machine, patented a clothing closure. But he never tried to market it, and the idea faded away.",
 "Then, forty years later, Whitcomb Judson tried again. He showed his clasp at the 1893 World's Fair in Chicago. But it jammed, popped open, and nobody bought it.",
 "Then a Swedish engineer named Gideon Sundback stepped in, and solved what everyone else had failed at.",
 "He increased the number of teeth from four to about ten per inch, so they grip tightly.",
 "And he added a slider that presses them together precisely. And it works.",
 "Then the Goodrich company used it on rubber boots, and that's where the name \"zipper\" was born.",
 "That's how an idea that was abandoned twice became something you do without thinking, every morning. So the next time you zip up, remember:",
 "someone almost gave up on it."],
 key={"decades","sell","scratch","1851","1893","sundback","ten","slider","zipper","abandoned","almost","howe","judson"},
 hook="THE INVENTION THAT ALMOST VANISHED", style="word", fps=30, scale_up=False),
"flick":dict(
 old=[0,3.57,6.5,9.03,12.07,14.63,19.5,24.1,26.57,34.67,39.4,41.63,45.87],
 chunks=["Your screen is flickering right now, and you can't see it.",
 "You turned the brightness down to rest your eyes.",
 "But the screen didn't really get dimmer.",
 "Inside it are thousands of tiny lights,",
 "and they only know two states: on and off.",
 "To dim them, the screen switches them off and on hundreds of times a second.",
 "The lower you dim, the longer the dark gaps last. But that's not all.",
 "Here's the part nobody tells you.",
 "Your eye can't see the flicker. Yet for some people, it's enough to tire the eyes and cause headaches.",
 "And not every screen does this. Some dim smoothly.",
 "Want to know which one you have?",
 "Film it in slow motion. If dark bands run across it, it flickers.",
 "And if so, dim it less, and switch on a lamp in the room."],
 key={"flickering","dimmer","lights","off","hundreds","headaches","smoothly","slow","bands","lamp","brightness"},
 hook="YOUR SCREEN IS FLICKERING", style="phrase", fps=30, scale_up=True, capy=1500, caps=104),
"rice":dict(
 old=[0,2.708,4.5,6.875,11.167,17.25,22.458,25.125,28.125,32.0],
 chunks=["You bury your wet phone in rice,","and while you wait,","the water inside is eating it.",
 "But rice pulls moisture out more slowly than plain air.",
 "And if you didn't turn it off, the water eats the tiny metal parts even faster.",
 "Rice dust gets in through the openings and dirties the wet parts.",
 "So take it out, and turn it off.","Tap it gently, port facing down,","and stand it in front of a fan.",
 "The fan dries. But what the water already ate never comes back."],
 key={"wet","rice","water","eating","slowly","off","metal","faster","dust","fan","never"},
 hook="THE RICE TRICK IS A MYTH", style="phrase", fps=24, scale_up=True, capy=1500, caps=104),
"alc":dict(
 old=[0,3.4,6.0,9.0,12.5,21.2,24.0,34.5,42.0,45.0,48.6],
 chunks=["We've all done it: alcohol disinfectant","on a small cut. It burns like fire.","But there's no fire. So what's burning?",
 "Inside your skin are pain sensors that are sensitive to heat.",
 "Tiny nerves that scream: hot, move! Like when you touch a boiling kettle. When the heat reaches about 42 degrees, they switch on.",
 "So how does alcohol manage to trigger this sensor?",
 "It was discovered by the scientist David Julius, using chili pepper. A Nobel Prize in 2021, together with Ardem Patapoutian.",
 "When alcohol was added to the cells, the alarm threshold dropped from 42 to 34 degrees.",
 "And your body's heat? 37 degrees.","They get a message: fire! But there's no fire.",
 "So next time it burns, it's just a false alarm."],
 key={"alcohol","fire","burning","heat","scream","42","nobel","34","37","alarm","false","chili"},
 hook="WHY ALCOHOL BURNS", style="phrase", fps=15, scale_up=True, capy=1500, caps=104),
"tch":dict(
 old=[0,3.0,6.5,11.3,17.9,24.2,28.0,33.0,36.5,41.4,48.7,56.5,64.5],
 chunks=["A hot dog can operate your phone.","A pen can't, no matter how hard you press.",
 "Why? Your screen doesn't measure pressure, it measures electricity.",
 "Under the glass are wires so thin you can't see them, in rows and columns.",
 "At every crossing, your phone holds a tiny charge and checks it hundreds of times a second.",
 "Your finger is mostly salt water, and that conducts electricity.",
 "Bring it close, and it pulls a bit of charge from the crossings beneath it.",
 "The phone sees it drop there, and knows where you touched.",
 "A hot dog is salt water too. To your phone, it's a finger.",
 "In Korea, this even made the news. In winter, people used hot dogs to avoid taking off their gloves.",
 "A pen is made of plastic, and your fingernail doesn't conduct either. They take nothing. Try it: tap with your fingernail. Nothing.",
 "That's why, when the screen is wet, things get pressed by themselves. Every drop pulls charge like a finger.",
 "Your phone has never felt your finger. It only notices when something steals its electricity."],
 key={"hot","dog","pressure","electricity","wires","charge","salt","finger","korea","plastic","nothing","wet","steals"},
 hook="A HOT DOG RUNS YOUR PHONE", style="phrase", fps=15, scale_up=True, capy=1500, caps=104),
}[P]
nz=lambda s: re.sub(r"[^a-z0-9]","",s.lower())
# script words
SW=[];CH=[]
for ci,c in enumerate(CFG["chunks"]):
    for w in c.split(): SW.append(w); CH.append(ci)
# whisper
from faster_whisper import WhisperModel
m=WhisperModel("small.en",compute_type="int8")
raw=subprocess.check_output(["ffmpeg","-v","error","-i","vo_en.mp3","-f","f32le","-ac","1","-ar","16000","-"])
aud=np.frombuffer(raw,dtype=np.float32)
segs,_=m.transcribe(aud,word_timestamps=True,language="en")
WW=[(w.word.strip(),w.start,w.end) for s in segs for w in s.words]
print("whisper words",len(WW),"script words",len(SW))
sm_=difflib.SequenceMatcher(None,[nz(x) for x in SW],[nz(x[0]) for x in WW],autojunk=False)
st=[None]*len(SW)
for a,b,n in sm_.get_matching_blocks():
    for i in range(n): st[a+i]=WW[b+i][1]
# interpolate
idx=[i for i,v in enumerate(st) if v is not None]
if not idx: sys.exit("no alignment")
for i in range(len(st)):
    if st[i] is None:
        lo=max([j for j in idx if j<i],default=None); hi=min([j for j in idx if j>i],default=None)
        if lo is None: st[i]=max(0,st[hi]-0.28*(hi-i))
        elif hi is None: st[i]=st[lo]+0.28*(i-lo)
        else: st[i]=st[lo]+(st[hi]-st[lo])*(i-lo)/(hi-lo)
for i in range(1,len(st)):
    if st[i]<=st[i-1]: st[i]=st[i-1]+0.05
aend=WW[-1][2]
en=[(st[i+1]-0.02 if i+1<len(st) else aend) for i in range(len(st))]
# anchors
fc=[CH.index(c) for c in range(len(CFG["chunks"]))]
new=[0.0]+[max(0.3,st[fc[c]]-0.12) for c in range(1,len(fc))]
for i in range(1,len(new)):
    if new[i]<=new[i-1]+0.8: new[i]=new[i-1]+0.8
old=CFG["old"]
dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0","silent.mp4"]).decode())
old=old+[dur]; new=new+[aend+0.7]
print("old",old);print("new",[round(x,2) for x in new])
def mapt(t):
    for i in range(len(old)-1):
        if t<old[i+1] or i==len(old)-2:
            return new[i]+(t-old[i])*(new[i+1]-new[i])/(old[i+1]-old[i])
parts=[];labs=""
for i in range(len(old)-1):
    f=(new[i+1]-new[i])/(old[i+1]-old[i])
    parts.append(f"[0:v]trim=start={old[i]:.3f}:end={old[i+1]:.3f},setpts=(PTS-STARTPTS)*{f:.5f},fps=30[s{i}]"); labs+=f"[s{i}]"
sc="scale=1080:1920:flags=lanczos," if CFG["scale_up"] else ""
subprocess.check_call(["ffmpeg","-v","error","-y","-i","silent.mp4","-filter_complex",";".join(parts)+f";{labs}concat=n={len(old)-1}:v=1:a=0,{sc}format=yuv420p[o]","-map","[o]","-c:v","libx264","-crf","14","-preset","veryfast","retimed.mp4"])
# captions
os.makedirs("caps",exist_ok=True)
KEY=CFG["key"]
def drawline(ph,name,size,y):
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    toks=[t.strip(",.?:\"'!").upper() for t in ph]; f2=ImageFont.truetype(FONT,size)
    wds=[d.textlength(t,font=f2) for t in toks]; sp=d.textlength(" ",font=f2); tot=sum(wds)+sp*(len(toks)-1)
    if tot>W-80:
        f2=ImageFont.truetype(FONT,int(size*(W-80)/tot)); wds=[d.textlength(t,font=f2) for t in toks]; sp=d.textlength(" ",font=f2); tot=sum(wds)+sp*(len(toks)-1)
    x=(W-tot)/2
    for raw,tx,w_ in zip(ph,toks,wds):
        col=(255,217,61,255) if nz(raw) in KEY else (255,255,255,255)
        d.text((x+6,y+10),tx,font=f2,fill=(0,0,0,150),stroke_width=14,stroke_fill=(0,0,0,150))
        d.text((x,y),tx,font=f2,fill=col,stroke_width=14,stroke_fill=(18,14,10,255)); x+=w_+sp
    im.save(name)
groups=[]
if CFG["style"]=="word": groups=[[i] for i in range(len(SW))]
else:
    cur=[]
    for i,w in enumerate(SW):
        cur.append(i)
        if w[-1] in ".,?:" or len(cur)>=3 or (i+1<len(SW) and CH[i+1]!=CH[i]): groups.append(cur);cur=[]
    if cur: groups.append(cur)
ins=[];flt=[];last="0:v";k=1
for gi,g in enumerate(groups):
    fn=f"caps/g{gi}.png"
    if CFG["style"]=="word": drawline([SW[g[0]]],fn,156,1180)
    else: drawline([SW[i] for i in g],fn,CFG.get("caps",130),CFG.get("capy",1000))
    a=st[g[0]]; b=(st[groups[gi+1][0]] if gi+1<len(groups) else aend+0.2)-0.01
    ins+=["-i",fn]; flt.append(f"[{last}][{k}:v]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[v{k}]"); last=f"v{k}"; k+=1
drawline(CFG["hook"].split(),"caps/hook.png",104 if P in("lock","flick","rice","alc","tch") else 76,300 if P=="lock" else 300)
ins+=["-i","caps/hook.png"]; flt.append(f"[{last}][{k}:v]overlay=0:0:enable='between(t,0.2,{min(3.4,new[1]-0.2):.2f})'[v{k}]"); last=f"v{k}"; k+=1
# sfx
T=new[-1]+1.0; n=int(T*SR); sfx=np.zeros(n,dtype=np.float32); rng=np.random.default_rng(1)
def add(t,x):
    i=int(t*SR)
    if i<n: sfx[i:i+len(x)]+=x[:max(0,n-i)]
def whoosh(t,d=0.4):
    mm=int(d*SR); x=rng.standard_normal(mm).astype(np.float32); env=np.sin(np.linspace(0,math.pi,mm))**2
    x=np.convolve(x,np.ones(40)/40,mode="same"); add(max(0,t-d*0.5),x*env*0.35)
def click(t,f=2400,v=0.6):
    mm=int(0.06*SR); tt=np.arange(mm)/SR; x=np.sin(2*math.pi*f*tt)*np.exp(-tt*90)+0.4*rng.standard_normal(mm)*np.exp(-tt*200); add(t,(x*v).astype(np.float32))
for t in new[1:-1]: whoosh(t)
def smt(t): t=min(1,max(0,t)); return t*t*(3-2*t)
if P=="lock":
    YP=[-0.09,-0.045,0.0,0.045,0.09]
    for t0 in (24.8,59.4):
        for y in YP:
            for j in range(2000):
                Tq=t0+j*0.003; l=(Tq-t0)/5.4
                if 0.115-0.30*(1-smt(l/0.6))-y+0.012>=0.5*0.035: click(mapt(Tq),2000+300*YP.index(y)); break
    for i in range(14): click(mapt(51.7+i*0.16),1200+i*180,0.35)
    click(mapt(7.0),900,0.5)
elif P=="zip":
    for i in range(10): click(mapt(52.4+i*0.09),1400+i*160,0.25)
    click(mapt(55.2),900,0.4)
sfx=np.clip(sfx*0.55,-1,1)
with wave.open("sfx.wav","wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((sfx*32767).astype(np.int16).tobytes())
enc=["-b:v","9M","-maxrate","11M","-bufsize","18M"] if P=="zip" else ["-crf","20","-maxrate","8M","-bufsize","16M"]
subprocess.check_call(["ffmpeg","-v","error","-y","-i","retimed.mp4"]+ins+["-filter_complex",";".join(flt)+f";[{last}]vignette=PI/5,tpad=stop_mode=clone:stop_duration=0.8[vout]","-map","[vout]","-c:v","libx264"]+enc+["-preset","veryfast","-pix_fmt","yuv420p","cap.mp4"])
subprocess.check_call(["ffmpeg","-v","error","-y","-i","cap.mp4","-i","vo_en.mp3","-i","sfx.wav","-filter_complex",
 "[1:a]loudnorm=I=-14:TP=-1.5:LRA=7[v];[2:a]volume=0.8[s];[v][s]amix=inputs=2:duration=longest:normalize=0[a]","-map","0:v","-map","[a]","-t",f"{new[-1]+0.6:.2f}","-c:v","copy","-c:a","aac","-b:a","192k",f"final_{P}_en.mp4"])
print("ok")
