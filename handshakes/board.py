# one page with every scene and its narration line.  python3 board.py OUT.jpg DIR [DIR2 ...]   (later folders win)
import sys, os, glob, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = lambda z: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', int(z * .82)); N = lambda z: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', z)
L = [('s01', '0:00', 'מכתב נעלם ב-1967,', ('',)), ('s02', '0:03', 'והוכיח משהו מטורף על כולנו.', ('',)), ('s03', '0:06', 'חוקר אמריקאי בשם סטנלי מילגרם', ('',)), ('s04', '0:08', 'נתן מכתבים לאנשים רגילים', ('',)), ('s05', '0:10', 'באמצע אמריקה.', ('',)), ('s06', '0:12', 'על כל מכתב היה כתוב רק שם של איש אחד,', ('',)), ('s07', '0:15', 'שגר בעיר רחוקה. בלי כתובת.', ('',)), ('s08', '0:18', 'החוק: אסור לשלוח בדואר.', ('',)), ('s09', '0:20', 'מותר רק להעביר ביד לחבר שאתה מכיר,', ('',)), ('s10', '0:23', 'שאולי קרוב יותר לאיש הזה.', ('',)), ('s11', '0:26', 'והחבר מעביר לחבר שלו,', ('',)), ('s12', '0:28', 'ועוד חבר, ועוד חבר.', ('',)), ('s13', '0:30', 'רוב המכתבים נעלמו בדרך.', ('',)), ('s14', '0:33', 'אבל אלה שהגיעו, עברו בממוצע רק דרך שישה אנשים.', ('',)), ('s15', '0:37', 'אתם מכירים בערך מאה אנשים, וכל אחד מהם מכיר עוד מאה.', ('',)), ('s16', '0:42', 'מאה כפול מאה זה עשרת אלפים.', ('',)), ('s17', '0:44', 'עוד צעד: מיליון. עוד צעד: מאה מיליון.', ('',)), ('s18', '0:48', 'כבר בשישה צעדים עוברים את מספר האנשים בכל העולם.', ('',)), ('s19', '0:53', 'ב-2016 בדקו את זה בפייסבוק:', ('',)), ('s20', '0:56', 'היום יש בין כל שני אנשים רק שלושה וחצי אנשים באמצע.', ('',)), ('s21', '1:00', 'אז גם לכוכב הכי מפורסם בעולם, אתם רחוקים רק כמה חברים.', ('',)), ('s22', '1:05', 'שלחו את זה לחבר הכי טוב שלכם.', ('',))]
IW, IH, TW, P, C = 324, 576, 330, 22, 4; cards = [(k, tm, tx, sh, j) for k, tm, tx, shs in L for j, sh in enumerate(shs)]; ok = [c for c in cards]
def find(k, sh):
    for d in reversed(sys.argv[2:]):
        for p in sorted(glob.glob(f'{d}/{k}[_.]*png')): return p
rows = -(-len(ok) // C); W = C * (IW + TW + P) + P; H = rows * (IH + P) + P + 130; im = Image.new('RGB', (W, H), (20, 18, 17)); d = ImageDraw.Draw(im); d.text((W - P - 6, 66), 'שש לחיצות ידיים: כל הסצנות והקריינות', font=F(58), fill=(255, 217, 61), anchor='rm')
def wrap(t, f, w):
    o = ['']
    for q in t.split():
        if d.textlength((o[-1] + ' ' + q).strip(), font=f) <= w: o[-1] = (o[-1] + ' ' + q).strip()
        else: o.append(q)
    return o
for i, (k, tm, tx, sh, j) in enumerate(ok):
    r, c = divmod(i, C); x1 = W - P - c * (IW + TW + P); y = 130 + P + r * (IH + P); d.rounded_rectangle((x1 - IW - TW, y, x1, y + IH), 18, fill=(38, 34, 32)); p = find(k, sh)
    if p: q = Image.open(p).convert('RGB').resize((IW, IH), Image.LANCZOS); m = Image.new('L', (IW, IH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, IW - 1, IH - 1), 18, fill=255); im.paste(q, (x1 - IW, y), m)
    else: print('missing', k, sh)
    tx_ = x1 - IW - 22; d.text((tx_, y + 44), str(int(k[1:])), font=N(46), fill=(255, 217, 61), anchor='rm'); d.text((x1 - IW - TW + 20, y + 44), tm, font=N(26), fill=(170, 160, 150), anchor='lm'); f = F(37)
    for n, l in enumerate(wrap(re.sub(r'[.,!:]', lambda m: m.group(), tx) if j == 0 else 'המשך הסצנה', f, TW - 44)): d.text((tx_, y + 120 + n * 52), l, font=f, fill=(245, 240, 232) if j == 0 else (150, 142, 134), anchor='rm')
im.save(sys.argv[1], quality=90); print(im.size)
