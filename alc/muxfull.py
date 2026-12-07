import subprocess
from PIL import Image, ImageDraw, ImageFont
W,H=540,960
F=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",44)
CAPS=[(0,1.4,"כולנו עשינו את זה","עשינו"),(1.44,3.0,"חומר חיטוי עם אלכוהול","אלכוהול"),(3.05,4.8,"על חתך קטן","חתך"),
(4.85,6.4,"כאב כמו אש","אש."),(6.45,7.95,"אבל אין שם אש","אין"),(8.0,9.2,"אז מה שורף?","שורף?"),
(9.3,11.1,"בתוך העור יש חיישני כאב","כאב"),(11.15,12.8,"שרגישים לחום","לחום,"),(12.85,14.3,"עצבים קטנים שצועקים","שצועקים"),
(14.35,15.6,"חם, תזוז!","חם,"),(15.65,17.4,"כשנוגעים בקומקום רותח","רותח."),(17.6,19.3,"כשהחום מגיע לבערך","החום"),
(19.35,20.5,"42 מעלות","42"),(20.55,21.7,"הם נדלקים","נדלקים."),(21.8,23.9,"איך אלכוהול מצליח להדליק","אלכוהול"),
(24.0,25.4,"את החיישן הזה גילה","גילה"),(25.45,27.2,"מדען דיוויד ג'וליוס","ג'וליוס,"),(27.25,29.0,"בעזרת פלפל צ'ילי","צ'ילי."),
(29.1,32.3,"פרס נובל ב-2021","נובל"),(32.35,34.4,"יחד עם ארדם פטאפוטיאן","פטאפוטיאן."),(34.5,37.3,"כשהוסיפו אלכוהול לתאים","אלכוהול"),
(37.35,39.1,"סף האזעקה ירד","ירד"),(39.15,42.0,"מ-42 ל-34 מעלות","34"),(42.05,43.5,"איפה החום של הגוף","החום"),
(43.55,44.7,"37 מעלות","37"),(44.8,46.1,"הם מקבלים הודעה","הודעה:"),(46.15,46.9,"שריפה!","שריפה!"),
(47.0,48.5,"אבל אין שריפה","אין"),(48.55,50.4,"בפעם הבאה שזה שורף","שורף,"),(50.45,53.1,"זו פשוט אזעקת שווא","שווא.")]
inp=["-framerate","15","-i","fr/f%03d.png"]
for i,(a,b,t,k) in enumerate(CAPS):
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    ws=t.split(" "); sp=d.textlength(" ",font=F); wd=[d.textlength(w,font=F) for w in ws]
    x=(W+sum(wd)+sp*(len(ws)-1))/2
    for w,l in zip(ws,wd):
        x-=l; col=(255,224,40,255) if k.strip(".,!?:") in w else (255,255,255,255)
        d.text((x,770),w,font=F,fill=col,stroke_width=6,stroke_fill=(0,0,0,255)); x-=sp
    im.save(f"cap{i}.png"); inp+=["-i",f"cap{i}.png"]
fc="[0:v]minterpolate=fps=30:mi_mode=blend[b0];";prev="b0"
for i,(a,b,t,k) in enumerate(CAPS):
    fc+=f"[{prev}][{i+1}:v]overlay=enable='between(t,{a},{b})'[v{i}];"; prev=f"v{i}"
n=len(CAPS)
inp+=["-i","voice.mp3","-f","lavfi","-t","7","-i","anoisesrc=d=7:c=white:a=0.9:r=44100"]
fc+=f"[{n+2}:a]highpass=f=2500,lowpass=f=9000,tremolo=f=29:d=1.0,tremolo=f=11:d=0.9,aecho=0.6:0.5:35:0.4,volume=0.14,adelay=3300|3300,afade=t=in:d=0.6,afade=t=out:st=5.4:d=1.4[sz];[{n+1}:a]apad[v0a];[v0a][sz]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5[au]"
subprocess.check_call(["ffmpeg","-y","-v","error"]+inp+["-filter_complex",fc,"-map",f"[{prev}]","-map","[au]","-t","53.1","-c:v","libx264","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","final.mp4"])
