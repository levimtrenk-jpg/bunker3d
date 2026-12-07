import subprocess
from PIL import Image, ImageDraw, ImageFont
W,H=540,960
F=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",44)
CAPS=[(0,1.45,"כולנו עשינו את זה","עשינו"),(1.5,3.1,"חומר חיטוי עם אלכוהול","אלכוהול"),(3.15,4.9,"על חתך קטן","חתך"),
(4.95,6.25,"כאב כמו אש","אש."),(6.3,7.8,"אבל אין שם אש","אין"),(7.9,9.2,"אז מה שורף?","שורף?"),
(9.3,11.4,"בתוך העור יש חיישני חום","חיישני"),(11.45,12.95,"עצבים קטנים שצועקים","שצועקים"),(13.0,14.2,"חם, תזוז!","חם,"),
(14.25,15.95,"כשנוגעים בקומקום רותח","רותח."),(16.2,17.7,"הם נדלקים בערך","נדלקים"),(17.75,19.2,"מעל 42 מעלות","42"),
(19.3,21.85,"איך אלכוהול מצליח להדליק","אלכוהול"),(21.9,23.8,"את החיישן הזה גילה","גילה"),(23.85,25.25,"מדען דיוויד ג'וליוס","ג'וליוס,"),
(25.3,26.9,"בעזרת פלפל צ'ילי","צ'ילי."),(27.0,29.5,"פרס נובל ב-2021","נובל"),(29.55,32.0,"יחד עם ארדם פטאפוטיאן","פטאפוטיאן."),
(32.2,34.95,"כשהוסיפו אלכוהול לתאים","אלכוהול"),(35.0,36.95,"סף האזעקה ירד","ירד"),(37.0,39.5,"מ-42 ל-34 מעלות","34"),
(39.7,41.3,"איפה החום של הגוף","החום"),(41.4,42.8,"37 מעלות","37"),(42.85,44.1,"הם מקבלים הודעה","הודעה:"),
(44.15,45.0,"שריפה!","שריפה!"),(45.1,46.6,"אבל אין שריפה","אין"),(46.8,48.5,"בפעם הבאה שזה שורף","שורף,"),
(48.55,51.65,"זו בערך אזעקת שווא","שווא."),(51.7,53.45,"ואתם, נושפים על החתך","נושפים"),(53.5,55.4,"או מחזיקים מעמד?","מעמד?")]
inp=["-framerate","8","-i","fr/f%03d.png"]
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
subprocess.check_call(["ffmpeg","-y","-v","error"]+inp+["-filter_complex",fc,"-map",f"[{prev}]","-map","[au]","-t","55.4","-c:v","libx264","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","final.mp4"])
