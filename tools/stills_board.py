from PIL import Image,ImageDraw,ImageFont
F='/home/claude/bunker3d/popcorn/rubik-he.ttf'
A={'/tmp/sf':('stapler_stills',['לשדכן שלך יש מצב סודי, והוא מתחבא מתחת לדף','איך סיכה ישרה בכלל נסגרת לבד?','כשאתה לוחץ','להב מפלדה יורד, מנתק סיכה אחת מהשורה','ודוחף אותה ישר דרך הדפים','מחכה לה פלטת מתכת עם שתי תעלות עגולות','הרגליים מתקפלות פנימה, ונועלות','בהרבה שדכנים יש עוד שתי תעלות','תסובב אותה, תשדך שוב','ועכשיו הרגליים נפתחות החוצה','נראה כמו תקלה? זה בכוונה','ואפשר לשלוף אותה בקלות','אז לפני שאתה נלחם, תסובב את הפלטה']),
'/tmp/tf':('toothpaste_stills',['יש משחות שיניים שיוצאות עם פסים','אבל בתוך השפופרת אין אף פס','אתה ממלא בלבנה, ולמעלה קצת אדומה','לוחץ: קודם כל האדומה, ואחריה רק לבנה','אז אתה מכניס צינור עמוק עד הלבנה','הלבנה יוצאת, האדומה נשארת תקועה','אז אתה עושה בצינור חורים קטנים','האדומה נדחסת דרך החורים','וכל חור מצייר פס אחד','ב-1955 איש מניו יורק ביקש פטנט','תספור את הפסים, ותדע כמה חורים'])}
import glob
f=ImageFont.truetype(F,25)
la=ImageFont.truetype('/home/claude/bunker3d/popcorn/rubik-la.ttf',25)
import subprocess
try:
    from PIL import features; RAQM=features.check('raqm')
except: RAQM=False
def rtl(s):
    import re
    pass
    return ''.join(x if re.match(r'[\d-]+$',x) else x[::-1] for x in reversed(re.findall(r'\d+|[^\d]+',s)))
for d,(n,T) in A.items():
    I=sorted(glob.glob(d+'/*.jpg')); assert len(I)==len(T),(len(I),len(T)); w,h,c=430,764,(5 if len(I)==13 else 4); r=(len(I)+c-1)//c; o=Image.new('RGB',(w*c,(h+96)*r),(16,18,20)); dr=ImageDraw.Draw(o)
    for k,(p,t) in enumerate(zip(I,T)):
        x=(c-1-k%c)*w; y=(k//c)*(h+96); o.paste(Image.open(p).resize((w-8,h)),(x+4,y)); L=[];cur=''
        for q in t.split():
            if dr.textlength(cur+' '+q,font=f)>w-30: L.append(cur);cur=q
            else: cur=(cur+' '+q).strip()
        L.append(cur)
        for i,l in enumerate(L[:3]):
            W=0; s=rtl(f'{k+1}. '+l if False else l); X=x+w/2-sum((f if c_==' ' or '\u0590'<=c_<='\u05ff' else la).getlength(c_) for c_ in s)/2
            for c_ in s: g=f if c_==' ' or '\u0590'<=c_<='\u05ff' else la; dr.text((X,y+h+10+i*29),c_,font=g,fill=(255,225,90) if k==0 else (240,240,240)); X+=g.getlength(c_)
    o.save(f'/mnt/user-data/outputs/{n}.jpg',quality=88); print(n,o.size)
